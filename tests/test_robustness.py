"""Robustness: malformed input must not crash the engine.

Every case here is something a user can produce by accident -- a NaN coordinate
from a division, a negative radius, a colour array of the wrong shape, a job
count of -1 -- and the engine must either cope or raise a *named* error.  What it
must never do is crash deep inside a frame with `ValueError: math domain error`.

Pure Python: no window, no GPU.  The rendering side of the same idea lives in
``tests/stress/profiles.py::degenerate``.
"""
import math
import os
import random
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for extra in (REPO, os.path.join(REPO, "tests", "parity")):
    if extra not in sys.path:
        sys.path.insert(0, extra)

from real_time_manim._record_worker import frame_block  # noqa: E402
from real_time_manim.record import _jobs_from_env, _planned_jobs  # noqa: E402
from real_time_manim.render.shapes.stroke import StrokeMixin  # noqa: E402
from real_time_manim.render.util import alpha_max  # noqa: E402
from real_time_manim.utils.rotate import rotate_points_z  # noqa: E402

import metrics as P  # noqa: E402

WEIRD = [0, -0.0, 1e-12, -1e-12, 1e12, -1e12, float("nan"), float("inf"),
         float("-inf"), -1.0, 2.0 ** 63]


def test_stroke_layers_survive_weird_widths():
    for px in WEIRD:
        layers = StrokeMixin._stroke_layers(px, 1.0)
        assert isinstance(layers, list)
        for width, alpha in layers:
            assert isinstance(width, int)
            assert math.isfinite(alpha)


def test_stroke_layers_survive_weird_alphas():
    for alpha in WEIRD:
        layers = StrokeMixin._stroke_layers(2.5, alpha)
        assert isinstance(layers, list)
        for _width, a in layers:
            # a NaN alpha would reach native as a colour multiplier
            assert math.isfinite(a), (alpha, layers)


def test_alpha_max_survives_broken_arrays():
    for value in (None, [], np.zeros((0, 4)), np.array([[0.0, 0, 0, float("nan")]]),
                  np.zeros((3, 4)), [[0.1, 0.2, 0.3]]):
        result = alpha_max(value)
        assert isinstance(result, float)


def test_rotate_points_survives_degenerate_arrays():
    # the helper must decline anything it cannot handle, not raise
    for points in (np.zeros((0, 3)), np.zeros((3, 2)), np.zeros((3, 3), dtype=np.float32)):
        ok = rotate_points_z(points, 1.0, 0.0, 0.0, 1.0)
        assert ok is False or points.dtype == np.float64


def test_frame_block_survives_nonsense_arguments():
    rng = random.Random(7)
    for _ in range(200):
        n = rng.choice([0, 1, 2, 5, 240, -5])
        jobs = rng.choice([1, 2, 4, 0, -1, 10_000])
        index = rng.choice([0, 1, 3, -2, 99_999])
        ratio = rng.choice([0.0, 0.5, 0.9, 1.0, -1.0, 1e9])
        start, end = frame_block(n, jobs, index, ratio)
        assert 0 <= start <= end, (n, jobs, index, ratio, start, end)
        if n > 0:
            assert end <= max(0, n)


def test_planned_jobs_never_returns_zero():
    for jobs in (None, "auto", 0, -3, 1, 4, 10_000, "6", ""):
        try:
            value = _planned_jobs(jobs)
        except (TypeError, ValueError):
            continue                     # a named error is acceptable
        assert value >= 1


def test_jobs_from_env_ignores_garbage(monkeypatch):
    for raw in ("", " ", "auto", "AUTO", "0", "-1", "3", "3.5", "nan", "inf",
                "1e9", "auto extra", "四"):
        monkeypatch.setenv("RTM_JOBS", raw)
        value = _jobs_from_env(None)
        assert value is None or value == "auto" or (isinstance(value, int) and value >= 1)


def test_parity_metrics_survive_extreme_frames():
    rng = np.random.default_rng(3)
    for shape in ((1, 1, 3), (4, 4, 3), (16, 16, 3)):
        a = rng.integers(0, 256, shape, dtype=np.uint8)
        for b in (a, np.zeros_like(a), np.full_like(a, 255)):
            numbers = P.compare(a, b)
            ok, checks = P.verdict(numbers)
            assert isinstance(ok, bool)
            assert set(checks) == {"missing", "extra", "ink", "psnr"}


def test_parity_verdict_never_divides_by_zero():
    blank = np.zeros((8, 8, 3), dtype=np.uint8)
    lit = np.full((8, 8, 3), 255, dtype=np.uint8)
    numbers = P.compare(blank, lit)          # reference has no ink at all
    ok, checks = P.verdict(numbers)
    assert checks["ink"][1]                  # a detail string, not a ZeroDivisionError
    assert numbers["ink_ratio"] == float("inf")
