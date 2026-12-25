"""Fast GPU Surface batch: eligibility, shading parity and rigid Rotate.

Run with ``python -m pytest tests/test_fast_surface.py``.
"""
import numpy as np
import pytest

from real_time_manim import BLUE, TAU, UP, Group, Rotate, Square, Surface
from real_time_manim.camera_state import Viewport, set_viewport
from real_time_manim.manim.animation.rotation import Rotate as ManimRotate
from real_time_manim.render.util import shade_face_corners
from real_time_manim.window import fast_surface
from manim.utils.rate_functions import smooth
from manim.utils.space_ops import rotation_matrix


def make_surface(resolution=(3, 3), opacity=1.0, shade=True):
    surf = Surface(
        lambda u, v: [
            1.5 * np.cos(v) * (0.5 + 0.3 * np.sin(3 * u) ** 2),
            1.2 * (u / TAU) - 0.6,
            1.5 * np.sin(v) * (0.5 + 0.3 * np.sin(3 * u) ** 2),
        ],
        u_range=(0, TAU),
        v_range=(0, TAU),
        resolution=resolution,
        fill_opacity=opacity,
    )
    surf.set_fill_by_checkerboard("#2aa0a8", "#1d6a8c")
    for face in surf.list_of_faces:
        face.shade_in_3d = shade
    return surf


def viewport():
    return Viewport(height=8.0, rotation=np.eye(3), focal_distance=8.0,
                    light_source=(1.0, 2.0, 3.0))


def test_eligibility_and_gates(monkeypatch):
    monkeypatch.setattr(fast_surface, "MIN_FACES", 4)
    surf = make_surface()
    assert fast_surface.eligible(surf, set())
    assert fast_surface.collect_root([surf], set()) is surf

    # A fixed overlay alongside the Surface is allowed.
    fixed = Square()
    assert fast_surface.collect_root([surf, fixed], {id(fixed)}) is surf

    # Ordinary geometry has a depth order relative to the Surface.
    extra = Square()
    assert fast_surface.collect_root([surf, extra], set()) is None

    # Transparent, gradient and z-indexed faces decline the batch.
    transparent = make_surface(opacity=0.5)
    assert not fast_surface.eligible(transparent, set())
    gradient = make_surface()
    gradient.list_of_faces[0].set_fill(["#2aa0a8", "#ffffff"], opacity=1.0)
    assert not fast_surface.eligible(gradient, set())
    zsurf = make_surface()
    zsurf.list_of_faces[0].z_index = 1
    assert not fast_surface.eligible(zsurf, set())

    # Kill switch.
    monkeypatch.setenv("RTM_FAST_SURFACE", "0")
    assert not fast_surface.enabled()
    assert fast_surface.collect_root([surf], set()) is None


def test_checkerboard_single_list_argument_keeps_legacy_fill():
    """A list passed as the single colour arg is a per-face gradient in Manim."""
    surf = make_surface()
    surf.set_fill_by_checkerboard(["#2aa0a8", "#ffffff"], opacity=0.85)
    face = surf.list_of_faces[0]
    assert face.fill_rgbas.shape == (2, 4)
    assert np.allclose(face.fill_rgbas[:, 3], 0.85)
    # The shared one-row fill cache no longer applies: decline the fast mesh.
    assert not fast_surface.eligible(surf, set())


def test_shading_matches_shade_face_corners():
    surf = make_surface()
    faces = surf.list_of_faces
    data = fast_surface.SurfaceData(surf, faces)
    Q = np.stack([np.asarray(f.points, dtype=np.float64) for f in faces])
    corners = Q.reshape(len(faces), 4, 4, 3)[:, :, 0, :]
    frgb = np.stack([np.asarray(f.fill_rgbas, dtype=np.float64)
                     for f in faces])
    light = (1.0, 2.0, 3.0)
    first, last = shade_face_corners(Q, frgb, light)
    p0 = Q[:, 0, :]
    p6 = Q[:, 6, :]
    axis = p6 - p0
    den = (axis * axis).sum(axis=1)
    offsets = corners - p0[:, None, :]
    tt = np.clip((offsets * axis[:, None, :]).sum(axis=2)
                 / np.where(den > 1e-18, den, 1.0)[:, None], 0.0, 1.0)
    expected = (np.clip(first, 0, 1)[:, None, :] * (1.0 - tt[..., None])
                + np.clip(last, 0, 1)[:, None, :] * tt[..., None])
    got = fast_surface._shaded_colors(data, Q, corners, light)
    assert np.max(np.abs(got - expected)) < 1e-12


def test_build_vertices_layout_and_update():
    surf = make_surface()
    faces = surf.list_of_faces
    data = fast_surface.SurfaceData(surf, faces)
    vp = viewport()
    assert data.total_verts == data.face_count * (6 + 24)
    count, verts = fast_surface.build_vertices(surf, data, vp, 640, 360)
    first_verts = verts.copy()
    assert count == len(verts)
    assert np.isfinite(verts).all()
    # Fills are opaque, wireframe carries the subpixel stroke alpha.
    fill = verts[:data.n_fill]
    wire = verts[data.n_fill:]
    assert np.all(fill[:, 6] == 1.0)
    assert np.all((wire[:, 6] > 0.0) & (wire[:, 6] < 1.0))

    # Moving the shared point array changes the submitted position.
    Q0 = np.stack([np.asarray(f.points, dtype=np.float64) for f in faces])
    Q = Q0.copy()
    views = [Q[i] for i in range(len(faces))]
    for face, view in zip(faces, views):
        face.points = view
    surf.__dict__["_rtm_shared_face_points"] = Q
    Q[:] += np.array([0.5, 0.0, 0.0])
    _, verts2 = fast_surface.build_vertices(surf, data, vp, 640, 360)
    assert np.max(np.abs(verts2[:, 0] - first_verts[:, 0])) > 0.01


def test_color_probe_invalidates_cache():
    surf = make_surface(resolution=(2, 2))
    faces = surf.list_of_faces
    d1 = fast_surface._surface_data(surf, faces)
    assert fast_surface._surface_data(surf, faces) is d1
    faces[0].fill_rgbas = np.array([[0.9, 0.1, 0.2, 1.0]])
    d2 = fast_surface._surface_data(surf, faces)
    assert d2 is not d1


def test_fast_rotate_matches_rigid_transform():
    surf = make_surface(resolution=(24, 24))
    original = np.stack([np.asarray(f.points, dtype=np.float64)
                         for f in surf.list_of_faces])
    anim = ManimRotate(surf, angle=0.35, axis=UP, run_time=1.0)
    assert anim._rtm_fast_surface
    anim.begin()
    anim.interpolate_mobject(0.5)
    R = rotation_matrix(smooth(0.5) * 0.35, UP)
    pivot = np.asarray(anim.about_point, dtype=np.float64)
    expected = (original - pivot) @ R.T + pivot
    got = np.stack([np.asarray(f.points, dtype=np.float64)
                    for f in surf.list_of_faces])
    assert np.max(np.abs(got - expected)) < 1e-12
    # A later in-place transform still reaches the shared views.
    surf.shift(np.array([0.2, 0.3, -0.1]))
    got2 = np.stack([np.asarray(f.points, dtype=np.float64)
                     for f in surf.list_of_faces])
    assert np.max(np.abs(got2 - (got + [0.2, 0.3, -0.1]))) < 1e-12
