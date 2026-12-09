# -*- coding: utf-8 -*-
"""`updater_flags` replaces the per-frame `inspect.signature` calls.

The dispatchers ask the same lambdas the same question every frame; the cache
must return the identical answer, survive unhashable callables, and keep
`Mobject.update`'s dispatch unchanged.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from manim import Circle  # noqa: E402
from real_time_manim.utils import updaters  # noqa: E402


def test_flags_report_arity_and_dt():
    assert updaters.updater_flags(lambda: None) == (0, False)
    assert updaters.updater_flags(lambda m: None) == (1, False)
    assert updaters.updater_flags(lambda m, dt: None) == (2, True)

    def keyword_only(m, dt=0.0):
        pass

    assert updaters.updater_flags(keyword_only) == (2, True)


def test_flags_are_cached_per_callable():
    calls = []

    def updater(m, dt):
        calls.append(dt)

    updaters._flags.cache_clear()
    before = updaters._flags.cache_info().hits
    for _ in range(50):
        assert updaters.updater_flags(updater) == (2, True)
    info = updaters._flags.cache_info()
    assert info.hits - before == 49
    assert calls == []


def test_unhashable_callable_falls_back_to_inspection():
    class Callable:
        __hash__ = None          # like any class defining __eq__

        def __call__(self, m, dt):
            pass

    assert updaters.updater_flags(Callable()) == (2, True)


def test_update_still_dispatches_on_the_cached_flags():
    mob = Circle()
    seen = []
    mob.add_updater(lambda m, dt: seen.append(("dt", dt)))
    mob.add_updater(lambda m: seen.append(("m", m)))
    mob.update(0.25)
    assert seen == [("dt", 0.25), ("m", mob)]
    assert mob.has_time_based_updater()
    assert len(mob.get_time_based_updaters()) == 1
