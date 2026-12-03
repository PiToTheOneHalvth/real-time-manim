# -*- coding: utf-8 -*-
"""#112: fills use non-zero winding, not even-odd parity.

Two same-direction subpaths must UNION where they overlap; an oppositely wound
inner contour must stay a HOLE.  This drives the DLL's headless
AddBezierPath -> tessellate probe, so it needs only the native library (no
window, no GPU, no video).
"""
import ctypes
import os
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)


def rect(x0, y0, x1, y1, ccw=True):
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if not ccw:
        corners.reverse()
    pts = []
    for i in range(4):
        a = np.array(corners[i] + (0.0,))
        b = np.array(corners[(i + 1) % 4] + (0.0,))
        pts.extend([a, a + (b - a) / 3.0, a + 2.0 * (b - a) / 3.0, b])
    return pts


@pytest.fixture(scope="module")
def dll():
    try:
        from real_time_manim.vulkan_bind import MLWindow
        win = MLWindow(1920, 1080, hidden=True)
    except Exception as exc:      # pragma: no cover
        pytest.skip("native window unavailable: %s" % exc)
    for name in ("RtmTest_SetSurfaceSize", "RtmTest_ResetFrame",
                 "RtmTest_VertexCount", "RtmTest_ReadVertex"):
        fn = getattr(win.dll, name)
        fn.restype = ctypes.c_int
    win.dll.AddBezierPath.restype = None
    yield win.dll
    win.close()


def fill_area(dll, segments, w=1000, h=800):
    pts = np.asarray(segments, dtype=np.float32).reshape(-1, 3)
    arr = (ctypes.c_float * pts.size).from_buffer_copy(pts)
    dll.RtmTest_SetSurfaceSize(w, h)
    dll.RtmTest_ResetFrame()
    dll.AddBezierPath(
        arr, len(pts),
        255, 255, 255, 0.0,
        255, 255, 255, 1.0,
        1.0, 0, 1, 1.0,
        255, 255, 255, 0.0, 0.0, 0.0, 0.0)
    dll.BuildVerticesFromBezierPaths()
    count = int(dll.RtmTest_VertexCount())
    out = (ctypes.c_float * 6)()
    vs = []
    for i in range(count):
        assert dll.RtmTest_ReadVertex(i, out)
        vs.append((out[0], out[1]))
    area = 0.0
    for i in range(0, count - 2, 3):
        (x0, y0), (x1, y1), (x2, y2) = vs[i:i + 3]
        px = [(x + 1.0) * 0.5 * w for x in (x0, x1, x2)]
        py = [(y + 1.0) * 0.5 * h for y in (y0, y1, y2)]
        area += abs((px[1] - px[0]) * (py[2] - py[0])
                    - (px[2] - px[0]) * (py[1] - py[0])) * 0.5
    return area


def test_same_direction_overlap_unions(dll):
    a = rect(100, 100, 300, 500)           # 80,000
    b = rect(150, 300, 700, 400)           # 55,000, overlap 15,000
    area = fill_area(dll, a + b)
    assert abs(area - 120000) < 200, area  # even-odd gave 105,000


def test_opposite_inner_contour_is_a_hole(dll):
    outer = rect(100, 100, 700, 500)       # 240,000
    inner = rect(200, 150, 600, 450, ccw=False)   # 120,000 hole
    area = fill_area(dll, outer + inner)
    assert abs(area - 120000) < 200, area


def test_same_direction_nested_contour_fills(dll):
    outer = rect(100, 100, 700, 500)
    inner = rect(200, 150, 600, 450)       # same direction: non-zero fills it
    area = fill_area(dll, outer + inner)
    assert abs(area - 240000) < 200, area
