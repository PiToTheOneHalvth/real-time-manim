# -*- coding: utf-8 -*-
"""Vectorised 3D face shading must be bit-identical to the scalar path.

`Surface` frames were the last place the painter path spent real time: two
`_shade_one` calls per face, ~0.25 s of a 1.8 s frame on Linux.  The batch
helpers compute the same expressions with numpy; these tests pin exact equality
(including the aligned / zero-vector branches of `_unit_normal`) so a future
numpy change cannot silently shift a face's shade.
"""
import os
import sys

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.render.util import (  # noqa: E402
    _corner_normal,
    _corner_normal_batch,
    _lit_corner_colors,
    _shade_batch,
    _shade_one,
    _unit_normal,
    _unit_normal_batch,
    next_shade_generation,
)


def test_unit_normal_batch_matches_scalar_including_edges():
    rng = np.random.default_rng(7)
    v1 = rng.normal(size=(200, 3))
    v2 = rng.normal(size=(200, 3))
    v1[0] = v2[0] = (0.0, 0.0, 0.0)          # both zero -> DOWN
    v1[1] = (0.0, 0.0, 0.0)                  # only u1 zero -> u2
    v2[1] = (1.0, 2.0, 3.0)
    v1[2] = (1.0, 2.0, 3.0)                  # only u2 zero -> u1
    v2[2] = (0.0, 0.0, 0.0)
    v2[3] = 2.0 * v1[3]                      # parallel -> rotate toward +Z
    v1[4] = (0.0, 0.0, 1.0)                  # vertical aligned -> DOWN
    v2[4] = (0.0, 0.0, 2.0)

    batch = _unit_normal_batch(v1, v2)
    scalar = np.stack([_unit_normal(v1[i], v2[i]) for i in range(len(v1))])
    assert np.array_equal(batch, scalar)


def test_corner_normals_match_scalar_for_surface_cells():
    rng = np.random.default_rng(11)
    for n_points in (4, 7, 13, 16):
        points = rng.normal(size=(100, n_points, 3))
        for index in (0, ((n_points - 1) // 6) * 3):
            batch = _corner_normal_batch(points, index)
            scalar = np.stack([_corner_normal(points[i], index)
                               for i in range(len(points))])
            assert np.array_equal(batch, scalar), (n_points, index)


def test_shade_batch_matches_scalar():
    rng = np.random.default_rng(13)
    rgb = rng.random((100, 3))
    points = rng.normal(size=(100, 3))
    normals = _unit_normal_batch(rng.normal(size=(100, 3)),
                                 rng.normal(size=(100, 3)))
    light = (1.5, -2.0, 3.0)
    batch = _shade_batch(rgb, points, normals, light)
    scalar = np.stack([_shade_one(rgb[i], points[i], normals[i], light)
                       for i in range(len(rgb))])
    assert np.array_equal(batch, scalar)


def test_a_precomputed_pair_is_used_for_the_current_generation():
    gen = next_shade_generation()

    class _Mob:
        pass

    mob = _Mob()
    first = np.array([0.1, 0.2, 0.3])
    last = np.array([0.4, 0.5, 0.6])
    mob.__dict__["_rtm_shade_pair"] = (gen, first, last)
    got_first, got_last = _lit_corner_colors(
        mob, np.zeros((1, 4)), np.zeros((4, 3)), (0.0, 0.0, 1.0))
    assert got_first is first and got_last is last

    # A pair from an older frame is ignored, so a face that was not prepared
    # this frame falls back to the scalar path instead of a stale colour.
    mob.__dict__["_rtm_shade_pair"] = (gen - 1, first, last)
    fresh_first, _ = _lit_corner_colors(
        mob, np.zeros((1, 4)), np.zeros((4, 3)), (0.0, 0.0, 1.0))
    assert fresh_first is not first
