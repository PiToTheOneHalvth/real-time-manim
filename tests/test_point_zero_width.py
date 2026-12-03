"""`Point(stroke_width=0)` must stay one pixel wide, like CE.

`ThreeDCamera._frame_center` is `Point(..., stroke_width=0)`; CE's Cairo
renderer draws it as a single pixel.  RTM's dot-size calibration used to treat
0 as "missing" and fall back to the default 4 px, which painted a 6 px black
dot at the screen centre while `move_camera(frame_center=...)` was playing
(wiki `02-ThreeDScene-camera.mp4`, frames 270-317).

The other two cases pin the calibration that must NOT change: a default
`Point` (stroke_width=4) keeps a 2 px radius, `PointCloudDot` (stroke_width=2)
keeps half of it.
"""
import pytest

from manim import ORIGIN, Point, PointCloudDot

from real_time_manim.camera_state import get_viewport, set_viewport
from real_time_manim.render.shapes.points import PointMixin


@pytest.fixture(autouse=True)
def _isolated_viewport():
    """`_dot_radius` reads the published viewport; keep the test independent."""
    previous = get_viewport()
    set_viewport(None)
    try:
        yield
    finally:
        set_viewport(previous)


def _radius(point):
    return PointMixin()._dot_radius(point, 1080)


def test_zero_stroke_point_is_one_pixel():
    point = Point(ORIGIN, stroke_width=0)
    assert PointMixin._point_width_scale(point) == 0.0
    assert _radius(point) == 0.5


def test_default_stroke_point_keeps_the_calibration():
    point = Point(ORIGIN)                     # stroke_width=4
    assert PointMixin._point_width_scale(point) == 1.0
    assert _radius(point) == 2.0


def test_point_cloud_dot_halves_the_radius():
    cloud = PointCloudDot()                   # stroke_width=2
    assert PointMixin._point_width_scale(cloud) == 0.5
    assert _radius(cloud) == 1.0
