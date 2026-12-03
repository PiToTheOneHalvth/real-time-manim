"""Auto depth-mesh prototype: eligibility gates and vertex output.

Run with ``python -m pytest tests/test_depth_mesh_auto.py``.
``tests/`` is git-ignored in this repo, so this file is a local regression aid.
"""
import os

import numpy as np
import pytest

from real_time_manim import BLUE, LIGHT_GREY, TAU, Cube, Surface
from real_time_manim.camera_state import Viewport
from real_time_manim.window import depth_mesh


def make_surface(**kwargs):
    kwargs.setdefault("checkerboard_colors", False)
    kwargs.setdefault("fill_opacity", 1.0)
    kwargs.setdefault("stroke_width", 0.0)
    surface = Surface(
        lambda u, v: np.array([1.5 * v * np.cos(u), 1.5 * v * np.sin(u), 0.0]),
        u_range=(0, TAU),
        v_range=(0, 1),
        resolution=(6, 3),
        **kwargs,
    )
    for face in surface.list_of_faces:
        face.shade_in_3d = False
    return surface


def viewport():
    return Viewport(height=8.0, rotation=np.eye(3), focal_distance=8.0)


def test_flat_opaque_surface_is_eligible():
    surface = make_surface()
    assert depth_mesh.collect_roots([surface], set()) == [surface]


def test_contrasting_stroke_falls_back():
    surface = make_surface(stroke_width=0.7, stroke_color=LIGHT_GREY)
    assert depth_mesh.collect_roots([surface], set()) is None


def test_translucent_surface_falls_back():
    assert depth_mesh.collect_roots([make_surface(fill_opacity=0.5)], set()) is None


def test_shaded_surface_falls_back():
    surface = make_surface()
    for face in surface.list_of_faces:
        face.shade_in_3d = True
    assert depth_mesh.collect_roots([surface], set()) is None


def test_gradient_fill_falls_back():
    surface = make_surface()
    face = surface.list_of_faces[0]
    rgbas = np.array(face.fill_rgbas, dtype=float)
    face.fill_rgbas = np.stack([rgbas[0], rgbas[0] * 0.0])
    assert depth_mesh.collect_roots([surface], set()) is None


def test_other_3d_geometry_falls_back():
    surface = make_surface()
    assert depth_mesh.collect_roots([surface, Cube()], set()) is None


def test_fixed_surface_is_skipped():
    surface = make_surface()
    assert depth_mesh.collect_roots([surface], {id(surface)}) is None


def test_build_vertices_shape_and_bounds():
    surface = make_surface()
    count, vertices = depth_mesh.build_vertices(
        [surface], viewport(), 1920, 1080)
    assert count == len(vertices)
    assert count % 3 == 0
    assert vertices.shape[1] == 7
    assert np.all(vertices[:, 0] >= -1.0) and np.all(vertices[:, 0] <= 1.0)
    assert np.all(vertices[:, 1] >= -1.0) and np.all(vertices[:, 1] <= 1.0)
    assert np.all(vertices[:, 2] >= 0.0) and np.all(vertices[:, 2] <= 1.0)
    assert np.all(np.isfinite(vertices))


def test_nearer_geometry_gets_smaller_depth():
    """Native keeps the smaller depth, so +z (nearer) must map low."""
    near = make_surface()
    near.shift([0, 0, 1.0])
    far = make_surface()
    far.shift([0, 0, -1.0])
    count, vertices = depth_mesh.build_vertices(
        [near, far], viewport(), 1920, 1080)
    # The two surfaces have the same face count, so the first half of the
    # triangles belongs to `near`.
    half = count // 2
    assert vertices[:half, 2].mean() < vertices[half:, 2].mean()


def test_enabled_reads_environment(monkeypatch):
    monkeypatch.delenv("RTM_AUTO_DEPTH", raising=False)
    assert not depth_mesh.enabled()
    monkeypatch.setenv("RTM_AUTO_DEPTH", "1")
    assert depth_mesh.enabled()
    monkeypatch.setenv("RTM_AUTO_DEPTH", "0")
    assert not depth_mesh.enabled()
