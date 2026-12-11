# -*- coding: utf-8 -*-
"""The one-line advice printed for a questionable ``jobs`` choice.

Measured on the dense-vector bench: 8 workers are slower than 4 (GPU/CPU
contention plus a scene rebuild each), and a scene whose frame is mostly
animation/updater work does not gain from more than ~2 workers because every
worker repeats that evaluation for the frames before its window.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.record import (  # noqa: E402
    _EVAL_BOUND_RATIO,
    _MAX_USEFUL_WORKERS,
    _worker_advice,
)


def test_more_than_four_workers_is_flagged():
    advice = _worker_advice(_MAX_USEFUL_WORKERS + 4, 0.1)
    assert "more than %d workers" % _MAX_USEFUL_WORKERS in advice
    assert "jobs=%d" % _MAX_USEFUL_WORKERS in advice


def test_an_evaluation_bound_scene_is_flagged_below_the_worker_ceiling():
    advice = _worker_advice(3, _EVAL_BOUND_RATIO)
    assert "evaluation-bound" in advice
    assert "jobs=2" in advice


def test_a_sensible_choice_says_nothing():
    assert _worker_advice(2, 0.1) is None
    assert _worker_advice(4, 0.59) is None
    assert _worker_advice(1, 0.9) is None


def test_auto_picks_fewer_workers_when_evaluation_dominates():
    from real_time_manim.record import _suggest_workers

    # drawing/encoding bound: use the ceiling
    assert _suggest_workers(0.10, 4) == 4
    # mixed
    assert _suggest_workers(0.40, 4) == 3
    # evaluation bound: extra workers repeat the same work
    assert _suggest_workers(0.70, 4) == 2
    # never above the caller's ceiling
    assert _suggest_workers(0.10, 2) == 2
    assert _suggest_workers(0.70, 1) == 1
