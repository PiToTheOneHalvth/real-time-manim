/*
 * Linux backend: an X11 window through XCB, plus the shape command lists the
 * renderer replays.  This is the third platform implementation of the same
 * contract platform.c (Win32) and platform_mac.m (Cocoa) provide:
 *
 *   Vulkan_Init/InitEx  create the window (hidden on request) and let
 *                       vulkan_init.c build the VkSurfaceKHR from it
 *   Vulkan_Tick         pump X events, rebuild the swapchain on resize, draw
 *   Vulkan_Shutdown     tear the window down
 *
 * Wayland is out of scope for this file: it is reached through XWayland, which
 * every desktop distribution ships.  A machine without DISPLAY (a headless
 * server / container) cannot open a window at all, and Vulkan_InitEx reports
 * that instead of guessing.
 */
#include "platform.h"
#include "readback_common.h"
#include "rtm_export.h"
#include "vulkan_core.h"
#include "vulkan_post.h"
#include "vulkan_render.h"
#include "vulkan_texture.h"
#include "shared_types.h"
#include "draw_common.h"
#include "draw_state.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <xcb/xcb.h>

#define RTM_WINDOW_TITLE "Real Time Manim"

static int g_hidden = 0;      /* created without mapping; see Vulkan_InitEx */
static int g_quit = 0;        /* WM_DELETE / DestroyNotify seen */
static xcb_atom_t g_wm_protocols = XCB_ATOM_NONE;
static xcb_atom_t g_wm_delete = XCB_ATOM_NONE;

/* ------------------------------------------------------------------ X11 bits */

static xcb_atom_t InternAtom(const char *name) {
    xcb_intern_atom_cookie_t cookie =
        xcb_intern_atom(g_xcb_conn, 0, (uint16_t)strlen(name), name);
    xcb_intern_atom_reply_t *reply =
        xcb_intern_atom_reply(g_xcb_conn, cookie, NULL);
    if (!reply) return XCB_ATOM_NONE;
    xcb_atom_t atom = reply->atom;
    free(reply);
    return atom;
}

static void SetStringProperty(xcb_atom_t prop, const char *value, int len) {
    xcb_change_property(g_xcb_conn, XCB_PROP_MODE_REPLACE, g_xcb_win, prop,
                        XCB_ATOM_STRING, 8, (uint32_t)len, value);
}

/* --------------------------------------------------------------- window life */

RTM_EXPORT int Vulkan_Init(int w, int h) {
    return Vulkan_InitEx(w, h, 0);
}

RTM_EXPORT int Vulkan_InitEx(int w, int h, int hidden) {
    if (Render_IsReady() || g_xcb_win) {
        Vulkan_Shutdown();
    }
    g_unpaced_present = hidden ? 1 : 0;
    g_hidden = hidden ? 1 : 0;
    g_quit = 0;

    g_xcb_conn = xcb_connect(NULL, NULL);
    if (!g_xcb_conn || xcb_connection_has_error(g_xcb_conn)) {
        fprintf(stderr,
                "[FATAL] cannot open an X11 display (DISPLAY=%s). real-time-manim "
                "needs a desktop session; on a headless machine run it under "
                "Xvfb or use a machine with a display.\n",
                getenv("DISPLAY") ? getenv("DISPLAY") : "(unset)");
        if (g_xcb_conn) { xcb_disconnect(g_xcb_conn); g_xcb_conn = NULL; }
        return 0;
    }

    xcb_screen_t *screen =
        xcb_setup_roots_iterator(xcb_get_setup(g_xcb_conn)).data;
    if (!screen) {
        fprintf(stderr, "[FATAL] X11 display has no screen\n");
        xcb_disconnect(g_xcb_conn);
        g_xcb_conn = NULL;
        return 0;
    }

    g_xcb_win = xcb_generate_id(g_xcb_conn);
    uint32_t mask = XCB_CW_BACK_PIXEL | XCB_CW_EVENT_MASK;
    uint32_t values[2] = {
        screen->black_pixel,
        XCB_EVENT_MASK_STRUCTURE_NOTIFY | XCB_EVENT_MASK_EXPOSURE |
            XCB_EVENT_MASK_KEY_PRESS,
    };
    xcb_create_window(g_xcb_conn, XCB_COPY_FROM_PARENT, g_xcb_win, screen->root,
                      0, 0, (uint16_t)w, (uint16_t)h, 0,
                      XCB_WINDOW_CLASS_INPUT_OUTPUT, screen->root_visual,
                      mask, values);

    SetStringProperty(XCB_ATOM_WM_NAME, RTM_WINDOW_TITLE,
                      (int)strlen(RTM_WINDOW_TITLE));
    /* WM_CLASS is "instance\0class\0"; window/win32.py's find_video_hwnd()
       equivalent on X11 matches this, and desktops group the window by it. */
    static const char wm_class[] = RTM_WINDOW_TITLE "\0" RTM_WINDOW_TITLE;
    SetStringProperty(XCB_ATOM_WM_CLASS, wm_class, (int)sizeof(wm_class) - 1);

    g_wm_protocols = InternAtom("WM_PROTOCOLS");
    g_wm_delete = InternAtom("WM_DELETE_WINDOW");
    if (g_wm_protocols != XCB_ATOM_NONE && g_wm_delete != XCB_ATOM_NONE) {
        xcb_change_property(g_xcb_conn, XCB_PROP_MODE_REPLACE, g_xcb_win,
                            g_wm_protocols, XCB_ATOM_ATOM, 32, 1, &g_wm_delete);
    }

    Render_Init(g_xcb_conn, g_xcb_win, w, h);
    if (!Render_IsReady()) {
        fprintf(stderr, "[ERROR] Vulkan renderer failed to initialize\n");
        xcb_destroy_window(g_xcb_conn, g_xcb_win);
        g_xcb_win = 0;
        xcb_disconnect(g_xcb_conn);
        g_xcb_conn = NULL;
        return 0;
    }

    g_xcb_w = w;
    g_xcb_h = h;
    if (!hidden) {
        xcb_map_window(g_xcb_conn, g_xcb_win);
    }
    xcb_flush(g_xcb_conn);
    return 1;
}

RTM_EXPORT void Vulkan_SetWindowVisible(int visible) {
    if (!g_xcb_conn || !g_xcb_win) return;
    if (visible) {
        xcb_map_window(g_xcb_conn, g_xcb_win);
        g_hidden = 0;
    } else {
        xcb_unmap_window(g_xcb_conn, g_xcb_win);
        g_hidden = 1;
    }
    xcb_flush(g_xcb_conn);
}

RTM_EXPORT void Vulkan_SetUnpaced(int unpaced) {
    int want = unpaced ? 1 : 0;
    if (g_unpaced_present == want) return;
    g_unpaced_present = want;
    if (g_is_ready && g_swapchain) g_framebuffer_resized = true;
}

RTM_EXPORT int Vulkan_Tick(void) {
    if (!g_xcb_conn || !g_xcb_win) return 0;

    xcb_generic_event_t *ev;
    while ((ev = xcb_poll_for_event(g_xcb_conn)) != NULL) {
        switch (ev->response_type & ~0x80) {
        case XCB_CLIENT_MESSAGE: {
            xcb_client_message_event_t *cm = (xcb_client_message_event_t *)ev;
            if (cm->data.data32[0] == g_wm_delete) g_quit = 1;
            break;
        }
        case XCB_DESTROY_NOTIFY:
            g_quit = 1;
            break;
        case XCB_CONFIGURE_NOTIFY: {
            xcb_configure_notify_event_t *ce = (xcb_configure_notify_event_t *)ev;
            if (ce->width > 0 && ce->height > 0 &&
                (ce->width != g_xcb_w || ce->height != g_xcb_h)) {
                g_xcb_w = ce->width;
                g_xcb_h = ce->height;
                g_framebuffer_resized = true;
            }
            break;
        }
        default:
            break;
        }
        free(ev);
    }
    if (g_quit) return 0;

    if (g_framebuffer_resized) {
        g_framebuffer_resized = false;
        RecreateSwapchain();
    }
    DrawState_Render();
    return (g_xcb_w << 16) | (g_xcb_h & 0xFFFF);
}

RTM_EXPORT void Vulkan_Shutdown(void) {
    Readback_Shutdown();
    Render_Cleanup();
    if (g_xcb_win && g_xcb_conn) {
        xcb_destroy_window(g_xcb_conn, g_xcb_win);
    }
    g_xcb_win = 0;
    if (g_xcb_conn) {
        xcb_flush(g_xcb_conn);
        xcb_disconnect(g_xcb_conn);
        g_xcb_conn = NULL;
    }
    g_quit = 0;
}
