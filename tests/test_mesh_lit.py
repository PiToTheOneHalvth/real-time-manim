# -*- coding: utf-8 -*-
"""Lit mesh: normals, camera-space rotation, material API."""
import os
import sys
from types import SimpleNamespace

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.mesh import MeshBatch  # noqa: E402
from real_time_manim.window.core import CoreMixin  # noqa: E402


def _grid(nx=3, ny=2):
    verts = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            verts.append([i * 0.5, j * 0.5, 0.0])
    verts = np.asarray(verts)
    quads = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            quads.append([a, a + 1, a + nx + 2, a + nx + 1])
    quads = np.asarray(quads)
    colors = np.ones((len(quads), 4, 4), dtype=np.float32)
    colors[:, :, :3] = [0.4, 0.6, 0.8]
    return verts, quads, colors


def _viewport(rotation=None):
    return SimpleNamespace(
        rotation=rotation, center=(0.0, 0.0, 0.0), height=8.0,
        unit_height=1.0, frame_center=(0.0, 0.0, 0.0),
        focal_distance=None, exponential=False, light_source=None)


def test_flat_shading_computes_one_normal_per_quad():
    quads = np.zeros((2, 4, 3), dtype=float)
    quads[0] = [[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]]
    quads[1] = quads[0] + [2, 0, 0]
    colors = np.ones((2, 4, 4), dtype=np.float32)
    colors[:, :, :3] = [0.4, 0.6, 0.8]

    batch = MeshBatch(lit=True).append(quads, colors)
    assert batch.lit
    np.testing.assert_allclose(batch.normals, [[[0, 0, 1]] * 4] * 2)
    n, out, icount, _ = batch.build_indexed_lit_vertices(None, 800, 450)
    assert n == 8 and icount == 12 and out.shape == (8, 10)
    np.testing.assert_allclose(out[:, 3:6], [[0, 0, 1]] * 8, atol=1e-6)
    np.testing.assert_allclose(out[:, 6:9], [[0.4, 0.6, 0.8]] * 8, atol=1e-6)


def test_explicit_normals_are_broadcast_and_normalized():
    verts, quads, colors = _grid()
    normals = np.tile([0.0, 0.0, 2.0], (len(quads), 1))
    batch = MeshBatch().append(verts[quads], colors, normals=normals)
    assert batch.lit
    np.testing.assert_allclose(batch.normals, [[[0, 0, 1]] * 4] * len(quads),
                               atol=1e-6)


def test_indexed_normals_follow_shared_vertices():
    verts, quads, colors = _grid()
    normals = np.tile([0.0, 0.0, 1.0], (len(verts), 1))
    batch = MeshBatch().append_indexed(verts, quads, colors, normals=normals)
    n, out, _, _ = batch.build_indexed_lit_vertices(None, 800, 450)
    assert n == len(quads) * 4
    np.testing.assert_allclose(out[:, 3:6], [[0, 0, 1]] * n, atol=1e-6)


def test_degenerate_quad_falls_back_to_plus_z():
    quads = np.zeros((1, 4, 3), dtype=float)      # all corners equal
    colors = np.ones((1, 4, 4), dtype=np.float32)
    batch = MeshBatch(lit=True).append(quads, colors)
    np.testing.assert_allclose(batch.normals, [[[0, 0, 1]] * 4])


def test_normals_rotate_into_camera_space():
    verts, quads, colors = _grid()
    # 90 degrees about X: world +Z maps to camera -Y.
    rot = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])
    batch = MeshBatch(lit=True).append(verts[quads], colors)
    _, out, _, _ = batch.build_indexed_lit_vertices(_viewport(rot), 800, 450)
    np.testing.assert_allclose(out[:, 3:6], [[0, -1, 0]] * len(out), atol=1e-6)


def test_shaded_and_unshaded_quads_cannot_mix():
    verts, quads, colors = _grid()
    batch = MeshBatch()
    batch.append(verts[quads[:1]], colors[:1])
    with pytest.raises(ValueError, match="cannot mix"):
        batch.append(verts[quads[1:]], colors[1:], normals=np.zeros(
            (len(quads) - 1, 3)) + [0, 0, 1])


def test_empty_batch_has_no_lit_vertices():
    verts, quads, colors = _grid()
    assert MeshBatch(lit=True).build_indexed_lit_vertices(None, 800, 450) is None
    assert MeshBatch().append(verts[quads], colors).build_indexed_lit_vertices(
        None, 800, 450) is None


class _Setter:
    def __init__(self):
        self.calls = []

    def __call__(self, *args):
        self.calls.append(args)


class _Dll:
    def __init__(self):
        self.SetMeshLight = _Setter()


class _Win:
    def __init__(self):
        self._mesh_light = {
            "direction": None, "ambient": 0.35, "diffuse": 0.75,
            "specular": 0.0, "shininess": 32.0,
        }
        self.dll = _Dll()

    set_mesh_light = CoreMixin.set_mesh_light
    _apply_mesh_light = CoreMixin._apply_mesh_light


def test_mesh_light_api_pushes_values():
    win = _Win()
    win.set_mesh_light(ambient=1.0, diffuse=0.0, specular=0.2, shininess=8)
    win._apply_mesh_light(None)
    args = win.dll.SetMeshLight.calls[-1]
    assert args[0:3] == pytest.approx((0.3, -0.5, 0.8))
    assert args[3:7] == pytest.approx((1.0, 0.0, 0.2, 8.0))

    win.set_mesh_light(direction=(0, 0, 1))
    win._apply_mesh_light(None)
    assert win.dll.SetMeshLight.calls[-1][:3] == pytest.approx((0, 0, 1))


def test_mesh_light_rejects_bad_values():
    win = _Win()
    with pytest.raises(ValueError, match="three finite"):
        win.set_mesh_light(direction=(1, 2))
    with pytest.raises(ValueError, match="must be finite"):
        win.set_mesh_light(ambient=float("inf"))


def test_from_surface_lit_computes_normals():
    class Face:
        points = np.repeat(
            np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]],
                     dtype=float), 4, axis=0)
        fill_rgbas = np.tile([0.2, 0.5, 0.9, 1.0], (4, 1))
        shade_in_3d = True

        @staticmethod
        def get_fill_opacity():
            return 1.0

        @staticmethod
        def get_stroke_width():
            return 0.0

        @staticmethod
        def get_stroke_opacity():
            return 0.0

    class Surface:
        list_of_faces = [Face()]

    batch = MeshBatch.from_surface(Surface(), lit=True)
    assert batch.lit
    np.testing.assert_allclose(batch._index_normals, [[[0, 0, 1]] * 4])

    with pytest.raises(ValueError, match="shade_in_3d"):
        MeshBatch.from_surface(Surface())
