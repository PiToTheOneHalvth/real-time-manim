"""The leak probe's arithmetic, without opening a window.

The interesting part is the *verdict*: a cache warming up on the first cycle
must not read as a leak, and a steady climb must.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEAK = os.path.join(REPO, "tests", "leak")
if LEAK not in sys.path:
    sys.path.insert(0, LEAK)

import probe as L  # noqa: E402


def test_current_rss_is_available_or_honestly_none():
    value = L.current_rss_mb()
    assert value is None or value > 1.0
    peak = L.peak_rss_mb()
    assert peak > 1.0


def test_a_flat_run_passes():
    ok, checks = L.judge([100.0, 100.0, 101.0, 100.5])
    assert ok, checks


def test_one_warm_up_jump_is_not_a_leak():
    # the first cycle pays for shader/font caches; that is expected
    ok, checks = L.judge([80.0, 120.0, 120.5, 120.2, 120.4])
    assert ok, checks


def test_a_steady_climb_is_a_leak():
    ok, checks = L.judge([100.0, 130.0, 160.0, 190.0, 220.0])
    assert not ok
    assert checks["no_climb"][0] is False
    assert checks["growth"][0] is False


def test_a_single_late_jump_still_trips_the_growth_budget():
    ok, checks = L.judge([100.0, 100.0, 100.0, 100.0, 400.0])
    assert not ok
    assert checks["growth"][0] is False


def test_one_sample_cannot_be_judged():
    ok, checks = L.judge([100.0])
    assert ok and "cycles" in checks


def test_cycles_calls_build_and_close_every_time():
    built = []
    closed = []

    class Handle:
        def close(self):
            closed.append(1)

    samples = L.cycles(lambda: (built.append(1), Handle())[1], 4)
    assert len(built) == 4 and len(closed) == 4
    assert len(samples) == 4 and all(s > 0 for s in samples)
