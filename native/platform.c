#include "platform.h"
#include "vulkan_render.h"
#include "vulkan_core.h"
#include "vulkan_texture.h"
#include "vulkan_post.h"
#include "shared_types.h"
#include "draw_common.h"
#include "readback_common.h"
#include "rtm_export.h"
#include <stdio.h>
#include <string.h>
#include <windows.h>

static Rect g_rects[MAX_SHAPES];
static int g_rect_count = 0;
static Circle g_circles[MAX_SHAPES];
static int g_circle_count = 0;
static LineObj g_lines[MAX_SHAPES];
static int g_line_count = 0;
static EllipseObj g_ellipses[MAX_SHAPES];
static int g_ellipse_count = 0;
static PolygonObj g_polygons[MAX_SHAPES];
static int g_polygon_count = 0;
static DashedLineObj g_dashed_lines[MAX_SHAPES];
static int g_dashed_line_count = 0;
static PointObj g_points[MAX_SHAPES];
static int g_point_count = 0;

#define CMD_RECT 0
#define CMD_CIRCLE 1
#define CMD_LINE 2
#define CMD_ELLIPSE 3
#define CMD_POLYGON 4
#define CMD_DASHED_LINE 5
#define CMD_POINT 7

/* One entry per submitted primitive now that the bezier fill and the
   line-strip stroke are replayed in place (draw_common.h).  A text-heavy
   frame alone pushes ~870 of them, and a dropped entry is a dropped shape. */
#define MAX_DRAW_CMDS 65536
static DrawCmd g_draw_cmds[MAX_DRAW_CMDS];
static int g_draw_cmd_count = 0;

void DrawCmd_Push(int type, int index) {
    if (g_draw_cmd_count < MAX_DRAW_CMDS) {
        g_draw_cmds[g_draw_cmd_count++] = (DrawCmd){ type, index, g_paint_z };
    }
}

static double g_aspect_ratio = 16.0 / 9.0;
static int g_min_width = 320;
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

RTM_EXPORT int Vulkan_InitEx(int w, int h, int hidden) {
    // A SECOND init in the same process used to run `Render_Init` straight over
    // the live one: `CreateInstance`/`CreateLogicalDevice`/`CreateSwapchain`
    // overwrote the existing handles, so the old device, swapchain, window and
    // every image view were leaked and the old HWND stayed up with nothing
    // driving it.  Tear the previous window down first -- `Vulkan_Shutdown` is
    // idempotent, so this is a no-op on the first call.
    if (Render_IsReady() || (g_hwnd && IsWindow(g_hwnd))) {
        Vulkan_Shutdown();
    }
    // A hidden window is offline work (fast record, frame export): present
    // unpaced so the display cannot cap the frame rate (see ChoosePresentMode).
    g_unpaced_present = hidden ? 1 : 0;
    SetProcessDPIAware();
    g_hinst = GetModuleHandleW(NULL);
    g_aspect_ratio = (double)w / (double)h;
    g_min_width = w / 4;
    if (g_min_width < 320) g_min_width = 320;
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

RTM_EXPORT void AddRect(float x, float y, float hw, float hh, float rot, int r, int g, int b, int border_r, int border_g, int border_b, float border_width, float stroke_progress, float alpha) {
    if (g_rect_count < MAX_SHAPES && g_draw_cmd_count < MAX_DRAW_CMDS) {
        g_rects[g_rect_count] = (Rect){ x, y, hw, hh, rot, r, g, b, border_r, border_g, border_b, border_width, stroke_progress, alpha };
        g_draw_cmds[g_draw_cmd_count++] = (DrawCmd){ CMD_RECT, g_rect_count, g_paint_z };
        g_rect_count++;
    }
}

RTM_EXPORT void AddCircle(float x, float y, float radius, int r, int g, int b, int border_r, int border_g, int border_b, float border_width, float stroke_progress, float alpha) {
    if (g_circle_count < MAX_SHAPES && g_draw_cmd_count < MAX_DRAW_CMDS) {
        g_circles[g_circle_count] = (Circle){ x, y, radius, r, g, b, border_r, border_g, border_b, border_width, stroke_progress, alpha };
        g_draw_cmds[g_draw_cmd_count++] = (DrawCmd){ CMD_CIRCLE, g_circle_count, g_paint_z };
        g_circle_count++;
    }
}

RTM_EXPORT void AddLine(float x1, float y1, float x2, float y2, int width, int r, int g, int b, float alpha) {
    if (g_line_count < MAX_SHAPES && g_draw_cmd_count < MAX_DRAW_CMDS) {
        g_lines[g_line_count] = (LineObj){ x1, y1, x2, y2, width, r, g, b, alpha };
        g_draw_cmds[g_draw_cmd_count++] = (DrawCmd){ CMD_LINE, g_line_count, g_paint_z };
        g_line_count++;
    }
}

RTM_EXPORT void AddEllipse(float x, float y, float rx, float ry, int r, int g, int b, int border_r, int border_g, int border_b, float border_width, float stroke_progress, float alpha) {
    if (g_ellipse_count < MAX_SHAPES && g_draw_cmd_count < MAX_DRAW_CMDS) {
        g_ellipses[g_ellipse_count] = (EllipseObj){ x, y, rx, ry, r, g, b, border_r, border_g, border_b, border_width, stroke_progress, alpha };
        g_draw_cmds[g_draw_cmd_count++] = (DrawCmd){ CMD_ELLIPSE, g_ellipse_count, g_paint_z };
        g_ellipse_count++;
    }
}

RTM_EXPORT void AddPolygon(float x, float y, int r, int g, int b, int border_r, int border_g, int border_b, float border_width, int vert_count, const float* verts, float stroke_progress, float alpha, int close_path) {
    /* The upper bound alone was not enough: a NEGATIVE vert_count passed it
       (it is < MAX_POLYGON_VERTS) and then fed
       memcpy(dst, verts, sizeof(float) * vert_count * 2) a value that
       promotes to a ~4 GB size_t -- a guaranteed crash.  A polygon also
       cannot be drawn with fewer than 3 vertices. */
    if (verts == NULL) return;
    if (vert_count < 3 || vert_count > MAX_POLYGON_VERTS) return;
    if (g_polygon_count < MAX_SHAPES && g_draw_cmd_count < MAX_DRAW_CMDS) {
        PolygonObj* p = &g_polygons[g_polygon_count];
        p->x = x; p->y = y;
        p->r = r; p->g = g; p->b = b;
        p->border_r = border_r; p->border_g = border_g; p->border_b = border_b;
        p->border_width = border_width;
        p->vert_count = vert_count;
        p->stroke_progress = stroke_progress;
        p->alpha = alpha;
        p->close_path = close_path;
        memcpy(p->verts, verts, sizeof(float) * vert_count * 2);
        g_draw_cmds[g_draw_cmd_count++] = (DrawCmd){ CMD_POLYGON, g_polygon_count, g_paint_z };
        g_polygon_count++;
    }
}

/* Depth-tested triangle batch.  Vertex layout: x, y, z, r, g, b, a.
   Coordinates are already in NDC; z is in [0, 1] and smaller is nearer. */
RTM_EXPORT void AddMesh(int vertex_count, const float *verts) {
    if (verts == NULL || vertex_count <= 0) return;
    if (vertex_count > MAX_MESH_VERTS) vertex_count = MAX_MESH_VERTS;
    memcpy(g_mesh_vertices, verts, sizeof(float) * 7 * vertex_count);
    g_mesh_vertex_count = (uint32_t)vertex_count;
    g_mesh_lit_count = 0;
    g_mesh_index_count = 0;
}

RTM_EXPORT void AddMeshLit(int vertex_count, const float *verts) {
    if (verts == NULL || vertex_count <= 0) return;
    if (vertex_count > MAX_MESH_VERTS) vertex_count = MAX_MESH_VERTS;
    memcpy(g_mesh_lit_vertices, verts,
           sizeof(float) * MESH_LIT_FLOATS * vertex_count);
    g_mesh_lit_count = (uint32_t)vertex_count;
    g_mesh_vertex_count = 0;
    g_mesh_index_count = 0;
}

RTM_EXPORT void AddMeshIndexedLit(int vertex_count,
                                             const float *verts,
                                             int index_count,
                                             const unsigned int *indices) {
    if (verts == NULL || vertex_count <= 0
            || indices == NULL || index_count < 3) return;
    if (vertex_count > MAX_MESH_VERTS) vertex_count = MAX_MESH_VERTS;
    index_count -= index_count % 3;
    if (index_count > MAX_MESH_INDICES) index_count = MAX_MESH_INDICES;
    memcpy(g_mesh_lit_vertices, verts,
           sizeof(float) * MESH_LIT_FLOATS * vertex_count);
    memcpy(g_mesh_indices, indices, sizeof(unsigned int) * index_count);
    g_mesh_lit_count = (uint32_t)vertex_count;
    g_mesh_vertex_count = 0;
    g_mesh_index_count = (uint32_t)index_count;
}

RTM_EXPORT void SetMeshLight(float dx, float dy, float dz,
                                        float ambient, float diffuse,
                                        float specular, float shininess) {
    g_mesh_light[0] = dx;
    g_mesh_light[1] = dy;
    g_mesh_light[2] = dz;
    g_mesh_light[3] = ambient < 0.0f ? 0.0f : ambient;
    g_mesh_material[0] = diffuse < 0.0f ? 0.0f : diffuse;
    g_mesh_material[1] = specular < 0.0f ? 0.0f : specular;
    g_mesh_material[2] = shininess < 1.0f ? 1.0f : shininess;
}

RTM_EXPORT void SetPaintDepth(float z) {
    g_paint_z = z < 0.0f ? 0.0f : (z > 1.0f ? 1.0f : z);
}

RTM_EXPORT void AddMeshIndexed(int vertex_count, const float *verts,
                                          int index_count,
                                          const unsigned int *indices) {
    if (verts == NULL || vertex_count <= 0
            || indices == NULL || index_count < 3) return;
    if (vertex_count > MAX_MESH_VERTS) vertex_count = MAX_MESH_VERTS;
    index_count -= index_count % 3;
    if (index_count > MAX_MESH_INDICES) index_count = MAX_MESH_INDICES;
    memcpy(g_mesh_vertices, verts, sizeof(float) * 7 * vertex_count);
    memcpy(g_mesh_indices, indices, sizeof(unsigned int) * index_count);
    g_mesh_vertex_count = (uint32_t)vertex_count;
    g_mesh_lit_count = 0;
    g_mesh_index_count = (uint32_t)index_count;
}

RTM_EXPORT void AddDashedLine(float x1, float y1, float x2, float y2, int width, int r, int g, int b, float dash_length, float gap_length, float alpha) {
    /* The dash loop advances by dash_length/gap_length each step, so a pair of
       non-positive lengths leaves `pos` where it was and spins forever with the
       CPU pinned (Python's own guards do not cover every caller, e.g. a grow
       animation that scales the dash to 0 mid-flight). */
    if (!(dash_length > 0.0f) || !(gap_length > 0.0f)) return;
    if (g_dashed_line_count < MAX_SHAPES && g_draw_cmd_count < MAX_DRAW_CMDS) {
        g_dashed_lines[g_dashed_line_count] = (DashedLineObj){ x1, y1, x2, y2, width, r, g, b, dash_length, gap_length, alpha };
        g_draw_cmds[g_draw_cmd_count++] = (DrawCmd){ CMD_DASHED_LINE, g_dashed_line_count, g_paint_z };
        g_dashed_line_count++;
    }
}

RTM_EXPORT void AddPoint(float x, float y, int r, int g, int b, float alpha, float radius) {
    if (g_point_count < MAX_SHAPES && g_draw_cmd_count < MAX_DRAW_CMDS) {
        g_points[g_point_count] = (PointObj){ x, y, r, g, b, alpha, radius };
        g_draw_cmds[g_draw_cmd_count++] = (DrawCmd){ CMD_POINT, g_point_count, g_paint_z };
        g_point_count++;
    }
}

RTM_EXPORT void AddImageQuad(unsigned long long token, unsigned long long digest, const unsigned char *rgba, int w, int h, const float *xy8, float opacity) {
    if (g_image_quad_count >= MAX_IMAGE_QUADS || g_draw_cmd_count >= MAX_DRAW_CMDS) return;
    if (rgba == NULL || xy8 == NULL || w <= 0 || h <= 0) return;
    if (Tex_Ensure(token, digest, rgba, w, h) < 0) return;         // upload failed / table full
    ImageQuad *q = &g_image_quads[g_image_quad_count];
    q->token = token;
    q->opacity = opacity;
    for (int i = 0; i < 8; i++) q->xy[i] = xy8[i];
    g_draw_cmds[g_draw_cmd_count++] = (DrawCmd){ CMD_IMAGE, g_image_quad_count, g_paint_z };
    g_image_quad_count++;
}

RTM_EXPORT void SetBackgroundColor(float r, float g, float b) {
    Render_SetBackgroundColor(r, g, b);
}

RTM_EXPORT void SetPost(int enabled, float threshold, float knee,
                                   float strength, float exposure,
                                   float radius, int tonemap) {
    Post_Set(enabled, threshold, knee, strength, exposure, radius, tonemap);
}

RTM_EXPORT void ClearShapes(void) {
    g_rect_count = 0;
    g_circle_count = 0;
    g_line_count = 0;
    g_ellipse_count = 0;
    g_polygon_count = 0;
    g_dashed_line_count = 0;
    g_point_count = 0;
    g_image_quad_count = 0;
    g_draw_cmd_count = 0;
    g_mesh_vertex_count = 0;
    g_mesh_lit_count = 0;
    g_mesh_index_count = 0;
    g_paint_z = 0.0f;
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
        Render_DrawScene(
            g_rects, g_rect_count,
            g_circles, g_circle_count,
            g_lines, g_line_count,
            g_ellipses, g_ellipse_count,
            g_polygons, g_polygon_count,
            g_dashed_lines, g_dashed_line_count,
            g_points, g_point_count,
            g_draw_cmds, g_draw_cmd_count
        );
        extern uint32_t g_vertex_count;
        Render_DrawFrame(g_vertex_count);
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

