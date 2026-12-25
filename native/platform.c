#include "platform.h"
#include "vulkan_render.h"
#include "vulkan_core.h"
#include "vulkan_texture.h"
#include "vulkan_post.h"
#include "shared_types.h"
#include "draw_common.h"
#include "draw_state.h"
#include "readback_common.h"
#include "rtm_export.h"
#include <stdio.h>
#include <string.h>
#include <windows.h>

extern int g_headless;

static double g_aspect_ratio = 16.0 / 9.0;
static int g_min_width = 320;
/* Hidden/offline windows must be able to be larger than the desktop: a small
   session (remote/headless/service desktop, 1024x768) otherwise clamps a
   requested 1920x1080 hidden window through WM_GETMINMAXINFO and fast_record
   silently records a smaller surface scaled back up. */
static int g_window_init_hidden = 0;
// Window icon loaded for the current window; destroyed in Vulkan_Shutdown so a
// long batch does not leak one GDI/USER handle per window.
static HICON g_win_icon = NULL;

BOOL WINAPI DllMain(HINSTANCE hinstDLL, DWORD fdwReason, LPVOID lpvReserved) {
    (void)lpvReserved;
    (void)hinstDLL;
    return TRUE;
}

static LRESULT CALLBACK WndProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam) {
    switch (msg) {
        case WM_CLOSE:
            DestroyWindow(hwnd);
            return 0;
        case WM_DESTROY:
            // Deliberately NO PostQuitMessage here: WM_QUIT is posted to the
            // *thread* queue, so a scene that closes one window and opens
            // another would have the stale quit consumed by the new window's
            // first Vulkan_Tick -- which then skips that frame's draw entirely
            // (observed as a black first frame).  Tick detects a dead window
            // through IsWindow(g_hwnd) instead.
            return 0;
        case WM_SIZE:
            if (wParam != SIZE_MINIMIZED && g_is_ready) {
                g_framebuffer_resized = true;
            }
            return DefWindowProcW(hwnd, msg, wParam, lParam);
        case WM_SIZING: {
            RECT *r = (RECT *)lParam;
            int w = r->right - r->left;
            int h = r->bottom - r->top;
            int border = (int)(GetSystemMetrics(SM_CXEDGE) * 2);
            int caption = (int)(GetSystemMetrics(SM_CYCAPTION) + GetSystemMetrics(SM_CYEDGE) * 2);
            int inner_w = w - border;
            int inner_h = h - caption;
            if (inner_w <= 0 || inner_h <= 0) return 0;
            int d = wParam;
            if (d == WMSZ_LEFT || d == WMSZ_RIGHT) {
                int new_h = (int)(inner_w / g_aspect_ratio + 0.5);
                if (d == WMSZ_LEFT) r->top = r->bottom - new_h - caption;
                else r->bottom = r->top + new_h + caption;
            } else if (d == WMSZ_TOP || d == WMSZ_BOTTOM) {
                int new_w = (int)(inner_h * g_aspect_ratio + 0.5);
                if (d == WMSZ_TOP) r->left = r->right - new_w - border;
                else r->right = r->left + new_w + border;
            } else {
                int new_h = (int)(inner_w / g_aspect_ratio + 0.5);
                r->bottom = r->top + new_h + caption;
            }
            return 0;
        }
        case WM_GETMINMAXINFO: {
            MINMAXINFO *mmi = (MINMAXINFO *)lParam;
            int border = (int)(GetSystemMetrics(SM_CXEDGE) * 2);
            int caption = (int)(GetSystemMetrics(SM_CYCAPTION) + GetSystemMetrics(SM_CYEDGE) * 2);
            mmi->ptMinTrackSize.x = g_min_width + border;
            mmi->ptMinTrackSize.y = (LONG)(g_min_width / g_aspect_ratio + 0.5) + caption;
            if (g_window_init_hidden) {
                mmi->ptMaxTrackSize.x = 16384;
                mmi->ptMaxTrackSize.y = 16384;
            }
            return 0;
        }
        default:
            return DefWindowProcW(hwnd, msg, wParam, lParam);
    }
}

// Load logo.ico from the DLL's directory (or its parent, the project root).
// Returns the icon, or NULL if it cannot be loaded.
static HICON LoadWindowIcon(void) {
    HMODULE hm = GetModuleHandleW(L"vulkan_core.dll");
    if (!hm) hm = g_hinst;
    wchar_t dll_path[MAX_PATH];
    DWORD len = GetModuleFileNameW(hm, dll_path, MAX_PATH);
    if (len == 0) return NULL;
    wchar_t *slash = wcsrchr(dll_path, L'\\');
    if (slash) *(slash + 1) = L'\0';
    for (int try_parent = 0; try_parent <= 1; try_parent++) {
        wchar_t ico[MAX_PATH];
        wcscpy_s(ico, MAX_PATH, dll_path);
        if (try_parent) wcscat_s(ico, MAX_PATH, L"..\\");
        wcscat_s(ico, MAX_PATH, L"logo.ico");
        HICON icon = (HICON)LoadImageW(NULL, ico, IMAGE_ICON, 0, 0,
                                       LR_LOADFROMFILE | LR_DEFAULTSIZE);
        if (icon) {
            // Keep it so Vulkan_Shutdown can DestroyIcon it: a batch that opens
            // many windows would otherwise leak one GDI/USER handle per window.
            g_win_icon = icon;
            return icon;
        }
    }
    return NULL;
}

RTM_EXPORT int Vulkan_Init(int w, int h) {
    return Vulkan_InitEx(w, h, 0);
}

// Show or hide the window after creation.  SW_SHOW also brings it to front so
// an interactive viewer (FrameServer.show_frame) actually sees it.
RTM_EXPORT void Vulkan_SetWindowVisible(int visible) {
    if (!g_hwnd || !IsWindow(g_hwnd)) return;
    if (visible) {
        ShowWindow(g_hwnd, SW_SHOW);
        UpdateWindow(g_hwnd);
        SetForegroundWindow(g_hwnd);
    } else {
        ShowWindow(g_hwnd, SW_HIDE);
    }
}

// Turn present pacing off (1) or back to vsync (0).  An offline record must not
// wait for the display -- see ChoosePresentMode -- while a live window wants the
// vsync pacing.  The mode is a swapchain property, so a change rebuilds it on
// the next tick (the same path a resize takes).
RTM_EXPORT void Vulkan_SetUnpaced(int unpaced) {
    int want = unpaced ? 1 : 0;
    if (g_unpaced_present == want) return;
    g_unpaced_present = want;
    if (g_is_ready && g_swapchain) g_framebuffer_resized = true;
}

static int Vulkan_InitCommon(int w, int h, int hidden, int headless) {
    // A SECOND init in the same process used to run `Render_Init` straight over
    // the live one: `CreateInstance`/`CreateLogicalDevice`/`CreateSwapchain`
    // overwrote the existing handles, so the old device, swapchain, window and
    // every image view were leaked and the old HWND stayed up with nothing
    // driving it.  Tear the previous window down first -- `Vulkan_Shutdown` is
    // idempotent, so this is a no-op on the first call.
    if (Render_IsReady() || (g_hwnd && IsWindow(g_hwnd))) {
        Vulkan_Shutdown();
    }
    g_headless = headless ? 1 : 0;
    // A hidden window is offline work (fast record, frame export): present
    // unpaced so the display cannot cap the frame rate (see ChoosePresentMode).
    g_unpaced_present = hidden ? 1 : 0;
    SetProcessDPIAware();
    g_hinst = GetModuleHandleW(NULL);
    g_aspect_ratio = (double)w / (double)h;
    g_min_width = w / 4;
    if (g_min_width < 320) g_min_width = 320;
    g_window_init_hidden = hidden ? 1 : 0;
    HICON win_icon = LoadWindowIcon();
    WNDCLASSEXW wc = {
        .cbSize = sizeof(WNDCLASSEXW),
        .lpfnWndProc = WndProc,
        .hInstance = g_hinst,
        .hIcon = win_icon,
        .hIconSm = win_icon,
        .lpszClassName = L"ManimVulkanClass",
        .hCursor = LoadCursor(NULL, IDC_ARROW),
        .hbrBackground = (HBRUSH)GetStockObject(BLACK_BRUSH)
    };
    RegisterClassExW(&wc);

    RECT rect = { 0, 0, w, h };
    AdjustWindowRect(&rect, WS_OVERLAPPEDWINDOW, FALSE);

    g_hwnd = CreateWindowExW(
        0, L"ManimVulkanClass", L"Real Time Manim",
        WS_OVERLAPPEDWINDOW,
        CW_USEDEFAULT, CW_USEDEFAULT,
        rect.right - rect.left, rect.bottom - rect.top,
        NULL, NULL, g_hinst, NULL
    );

    if (!g_hwnd) {
        fprintf(stderr, "[FATAL] CreateWindowExW failed\n");
        return 0;
    }

    Render_Init(g_hwnd, w, h, g_hinst);

    if (!Render_IsReady()) {
        fprintf(stderr, "[ERROR] Vulkan renderer failed to initialize\n");
        return 0;
    }

    if (!hidden) {
        ShowWindow(g_hwnd, SW_SHOW);
        UpdateWindow(g_hwnd);
    }
    // When hidden, the window exists (and renders/presents) but is never shown,
    // so offline frame export / fast record do not disturb the desktop.
    return 1;
}

RTM_EXPORT int Vulkan_InitEx(int w, int h, int hidden) {
    return Vulkan_InitCommon(w, h, hidden, 0);
}

RTM_EXPORT int Vulkan_InitHeadless(int w, int h) {
    return Vulkan_InitCommon(w, h, 1, 1);
}

RTM_EXPORT int Vulkan_Tick(void) {
    MSG msg;
    while (PeekMessageW(&msg, NULL, 0, 0, PM_REMOVE)) {
        if (msg.message == WM_QUIT) return 0;
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }

    if (g_hwnd && IsWindow(g_hwnd)) {
        if (g_framebuffer_resized) {
            g_framebuffer_resized = false;
            RecreateSwapchain();
        }
        DrawState_Render();
        RECT rc;
        GetClientRect(g_hwnd, &rc);
        int cw = rc.right - rc.left;
        int ch = rc.bottom - rc.top;
        return (cw << 16) | (ch & 0xFFFF);
    }
    return 0;
}


RTM_EXPORT void Vulkan_Shutdown(void) {
    // Frees the staging ring and drops the shared readback command buffer
    // before Render_Cleanup destroys the pool it belongs to.
    Readback_Shutdown();
    Render_Cleanup();
    if (g_hwnd && IsWindow(g_hwnd)) {
        DestroyWindow(g_hwnd);
        g_hwnd = NULL;
    }
    UnregisterClassW(L"ManimVulkanClass", g_hinst);
    if (g_win_icon) {
        DestroyIcon(g_win_icon);      // else every window leaks a GDI/USER handle
        g_win_icon = NULL;
    }
    // Drop any WM_QUIT left over from this window (e.g. the user hit Alt+F4),
    // so the next window in this process starts with a clean message queue.
    MSG quit;
    while (PeekMessageW(&quit, NULL, WM_QUIT, WM_QUIT, PM_REMOVE)) {
    }
}

