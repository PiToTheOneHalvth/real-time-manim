# -*- coding: utf-8 -*-
"""``MeshMobject``: the scene-side wrapper around the native depth mesh.

No window is needed: the mobject's geometry, its colours and the lazily built
``MeshBatch`` are pure data.  The tests pin the contract the painter relies on
(quad indexing, batch reuse after a transform, the transform-safe deepcopy) and
the two documented refusals (``shade`` + ``lit``, and the lit vertex path on an
unlit mesh).
"""
import os
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from manim import RIGHT, Surface, UP  # noqa: E402
from real_time_manim.mesh_mobject import MeshMobject  # noqa: E402


def _quad_mesh():
    """Two triangles' worth of geometry: four vertices, two quads."""
    vertices = np.array([
        [0.0, 0.0, 0.0],
        [1.0, 0.0, 0.0],
        [1.0, 1.0, 0.0],
        [0.0, 1.0, 0.0],
        [2.0, 1.0, 0.0],
        [2.0, 2.0, 0.0],
        [1.0, 2.0, 0.0],
    ], dtype=float)
    quads = np.array([[0, 1, 2, 3], [1, 4, 5, 6]], dtype=int)
    return vertices, quads


def _surface(res=4, **kwargs):
    surf = Surface(lambda u, v: np.array([u, v, 0.25 * u * v]),
                   u_range=[-1.0, 1.0], v_range=[-1.0, 1.0],
                   resolution=(res, res), fill_opacity=1.0)
    # A flat mesh needs no built-in shading and no visible stroke (see the
    # from_surface docstring); the mesh draws fills only.
    surf.set_shade_in_3d(False)
    surf.set_stroke(width=0)
    return surf


def test_explicit_geometry_is_indexed_as_quads():
    vertices, quads = _quad_mesh()
    mesh = MeshMobject(vertices, quads)
    assert mesh.quad_count == 2
    assert mesh.points.shape == vertices.shape
    assert np.array_equal(mesh._indices, quads)
    assert mesh._colors.shape[:2] == (2, 4)


def test_default_colours_are_white_and_opaque():
    vertices, quads = _quad_mesh()
    mesh = MeshMobject(vertices, quads)
    assert np.allclose(mesh._colors[..., :3], 1.0)
    assert np.allclose(mesh._colors[..., 3], 1.0)


def test_the_mesh_never_paints_as_a_path():
    assert MeshMobject._rtm_mesh_skip is True


def test_from_surface_produces_unique_vertices_and_quads():
    mesh = MeshMobject.from_surface(_surface())
    assert mesh.quad_count == 4 * 4          # resolution (4, 4)
    unique = np.unique(mesh.points, axis=0)
    assert len(unique) == len(mesh.points)   # vertices are de-duplicated


def test_to_mesh_batch_reuses_the_batch_between_frames():
    mesh = MeshMobject.from_surface(_surface())
    first = mesh.to_mesh_batch()
    second = mesh.to_mesh_batch()
    assert first is second


def test_a_transform_refreshes_the_batch_geometry():
    mesh = MeshMobject.from_surface(_surface())
    before = mesh.to_mesh_batch()
    start = np.array(mesh.points, dtype=float, copy=True)

    mesh.shift(RIGHT * 0.5)
    after = mesh.to_mesh_batch()

    assert after is before                      # same batch object
    assert np.allclose(after._vertices, start + [0.5, 0.0, 0.0], atol=1e-9)


def test_lit_mesh_builds_normals_and_lit_vertices():
    mesh = MeshMobject.from_surface(_surface(), lit=True)
    assert mesh._lit is True
    assert mesh._normals is not None
    verts = mesh.build_indexed_lit_vertices(None, 1920, 1080)
    assert verts is not None


def test_unlit_mesh_has_no_lit_vertex_path():
    mesh = MeshMobject.from_surface(_surface())
    assert mesh.build_indexed_lit_vertices(None, 1920, 1080) is None


def test_shade_and_lit_are_mutually_exclusive():
    with pytest.raises(ValueError):
        MeshMobject.from_surface(_surface(), shade=True, lit=True)


def test_interpolate_color_is_a_noop_for_equal_colours():
    vertices, quads = _quad_mesh()
    a = MeshMobject(vertices, quads)
    b = MeshMobject(vertices, quads)
    a.to_mesh_batch()
    batch = a.__dict__["_batch"]
    a.interpolate_color(a, b, 0.5)
    assert a.__dict__["_batch"] is batch      # cache stays warm


def test_interpolate_color_blends_at_the_midpoint():
    vertices, quads = _quad_mesh()
    a = MeshMobject(vertices, quads)
    b = MeshMobject(vertices, quads, colors=np.zeros((2, 4, 4)))
    a._colors = np.ones_like(a._colors)
    a.interpolate_color(a, b, 0.25)
    assert np.allclose(a._colors[..., :3], 0.75, atol=1e-6)


def test_interpolate_color_takes_the_endpoints_verbatim():
    vertices, quads = _quad_mesh()
    a = MeshMobject(vertices, quads, colors=np.ones((2, 4, 4)))
    b = MeshMobject(vertices, quads, colors=np.zeros((2, 4, 4)))

    a.interpolate_color(a, b, 1.0)             # alpha >= 1 -> the target
    assert np.allclose(a._colors, 0.0)

    a._colors = np.ones_like(a._colors)
    a.interpolate_color(a, b, 0.0)             # alpha <= 0 -> the source
    assert np.allclose(a._colors, 1.0)


def test_deepcopy_drops_the_per_frame_batch():
    mesh = MeshMobject.from_surface(_surface())
    mesh.to_mesh_batch()
    clone = mesh.copy()
    assert clone.__dict__.get("_batch") is None
    assert np.array_equal(clone.points, mesh.points)
    assert np.array_equal(clone._indices, mesh._indices)


def test_quad_count_is_not_the_mobject_length():
    vertices, quads = _quad_mesh()
    mesh = MeshMobject(vertices, quads)
    assert mesh.quad_count == 2
    # Mobject.__len__ counts submobjects (the mobject itself), not quads
    assert len(mesh) != mesh.quad_count
    assert len(mesh) == 1
