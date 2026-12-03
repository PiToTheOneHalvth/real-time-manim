# -*- coding: utf-8 -*-
"""Painter depth test against the mesh (vectors and images)."""
import os
import sys
from types import SimpleNamespace

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.window.core import CoreMixin  # noqa: E402


class _Setter:
    def __init__(self):
        self.calls = []

    def __call__(self, value):
        self.calls.append(float(value))


class _Dll:
    def __init__(self):
        self.SetPaintDepth = _Setter()


class _Win:
    def __init__(self):
        self.dll = _Dll()

    _set_paint_depth = CoreMixin._set_paint_depth


def _viewport(height=8.0, focal=None):
    return SimpleNamespace(height=height, focal_distance=focal)


def test_depth_mapping(monkeypatch):
    import real_time_manim.camera_state as cam

    monkeypatch.setattr(cam, "get_viewport", lambda: _viewport())
    win = _Win()
    for key, expected in ((float("inf"), 0.0), (0.0, 0.5),
                          (4.0, 0.25), (-4.0, 0.75),
                          (100.0, 0.0), (-100.0, 1.0)):
        win._set_paint_depth(key)
        assert win.dll.SetPaintDepth.calls[-1] == pytest.approx(expected)


def test_focal_distance_sets_the_scale(monkeypatch):
    import real_time_manim.camera_state as cam

    monkeypatch.setattr(cam, "get_viewport", lambda: _viewport(focal=12.0))
    win = _Win()
    win._set_paint_depth(6.0)
    assert win.dll.SetPaintDepth.calls[-1] == pytest.approx(0.25)


def _render(tmp_path, name, mobject_factory):
    from PIL import Image
    import real_time_manim as rtm
    from real_time_manim.frames import FrameServer
    from real_time_manim.vulkan_bind import MLWindow

    class S(rtm.ThreeDScene):
        def construct(self):
            win = MLWindow(1920, 1080, hidden=True)
            win.scene = self
            self.set_camera_orientation(phi=0, theta=0)
            self.camera.background_color = "#000000"
            quads = np.array([[[-3.8, -2.6, 0.0], [3.8, -2.6, 0.0],
                               [3.8, 2.6, 0.0], [-3.8, 2.6, 0.0]]])
            colors = np.ones((1, 4, 4), dtype=np.float32)
            colors[0, :, :3] = [0.25, 0.30, 0.35]
            batch = rtm.MeshBatch()
            batch.append(quads, colors)
            win.set_mesh(batch)
            self.add(mobject_factory())
            win.play(rtm.Wait(0.05))

    out = os.path.join(str(tmp_path), name)
    srv = FrameServer(S, hidden=True)
    try:
        srv.save_frame(0.0, out)
    except Exception as exc:                 # pragma: no cover
        pytest.skip("native render unavailable: %s" % exc)
    finally:
        srv.close()
    a = np.asarray(Image.open(out).convert("RGB"))
    return int(((a[:, :, 0] > 120) & (a[:, :, 1] < 100)
                & (a[:, :, 2] < 100)).sum())


def test_vector_behind_the_mesh_is_occluded(tmp_path):
    import real_time_manim as rtm

    def make(shade):
        def factory():
            text = rtm.Text("OCCLUDED", font_size=80, color="#FF2020")
            text.set_shade_in_3d(bool(shade))
            text.move_to([0, 0, -3.0])
            return text
        return factory

    hidden = _render(tmp_path, "vector_lit.png", make(True))
    shown = _render(tmp_path, "vector_2d.png", make(False))
    assert hidden == 0
    assert shown > 1000


def test_image_behind_the_mesh_is_occluded(tmp_path):
    import real_time_manim as rtm

    def factory():
        pixels = np.zeros((120, 160, 3), dtype=np.uint8)
        pixels[:, :, 0] = 255
        img = rtm.ImageMobject(pixels)
        img.set_shade_in_3d(True)
        img.scale_to_fit_height(3.0)
        img.move_to([0, 0, -3.0])
        return img

    assert _render(tmp_path, "image_lit.png", factory) == 0
