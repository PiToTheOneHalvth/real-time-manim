"""Zero-length / disconnected cubic subpaths must not become ink.

Report: human-check 287 ``05b-曲线标注与辅助线-implicit``.  ManimCE's
``plot_isoline`` returns the circle as two long contours plus 28 one-point
curves at the top/bottom boundaries.  Those one-point curves become
zero-length cubic subpaths; Cairo strokes them as nothing.  RTM's flat stroke
path (and the general stroke walk) split runs only when consecutive cubic
endpoints jumped more than ``sqrt(40)`` px (~6.3 px), which bridged the nearby
boundary points into tiny teal dashes at the top and bottom of the circle.
Disconnected subpaths are separated by anchor inequality (CE:
``consider_points_equals_2d``), not by a multi-pixel distance heuristic.
"""
import ctypes
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import pytest

from real_time_manim import camera_state
from real_time_manim.render.text import vmobject as vm
from real_time_manim.vulkan_bind import MLWindow


class _Recorder:
    def __init__(self):
        self.calls = []

    def __getattr__(self, name):
        def call(*args):
            self.calls.append((name, args))
            return 0
        return call


@pytest.fixture(autouse=True)
def _flat_camera():
    prev = camera_state.get_viewport()
    camera_state.set_viewport(None)
    yield
    camera_state.set_viewport(prev)


def _flat_strips(segments):
    """Run ``_submit_flat_stroke`` on (start, end) straight corner segments."""
    win = MLWindow.__new__(MLWindow)
    win.dll = _Recorder()
    points = []
    for p, q in segments:
        points += [[p[0], p[1], 0.0], [p[0], p[1], 0.0],
                   [q[0], q[1], 0.0], [q[0], q[1], 0.0]]
    flat = (ctypes.c_float * (len(points) * 3))(
        *[v for pt in points for v in pt])
    assert vm._submit_flat_stroke(
        win, flat, len(points), 0.0, 1.0, 5.4, 1.0, 1.0, 1.0,
        90, 200, 170)
    strips = []
    for name, args in win.dll.calls:
        if name != "AddLineStrip":
            continue
        coords, n = args[0], int(args[2])
        strips.append([(float(coords[i * 2]), float(coords[i * 2 + 1]))
                       for i in range(n)])
    return strips


def test_isolated_zero_length_subpaths_draw_nothing():
    segments = [((float(i), 10.0), (float(i + 1), 10.0))
                for i in range(300)]
    # 3 px apart: closer than the old sqrt(40) px jump limit, but disconnected
    # (each is its own one-point contour, as plot_isoline emits at the border).
    for x in (100.0, 103.0, 106.0, 109.0):
        segments.append(((x, 5.0), (x, 5.0)))
    strips = _flat_strips(segments)
    assert len(strips) == 1, "zero-length subpaths were bridged into ink"
    assert all(abs(y - 10.0) < 1e-6 for _x, y in strips[0])


def test_close_disconnected_subpaths_stay_separate():
    segments = [((float(i), 10.0), (float(i + 1), 10.0))
                for i in range(300)]
    segments.append(((0.0, 20.0), (50.0, 20.0)))
    segments.append(((52.0, 20.0), (100.0, 20.0)))   # 2 px gap
    strips = _flat_strips(segments)
    assert len(strips) == 3, [len(s) for s in strips]
    assert strips[1][0] == (0.0, 20.0) and strips[1][-1] == (50.0, 20.0)
    assert strips[2][0] == (52.0, 20.0) and strips[2][-1] == (100.0, 20.0)
