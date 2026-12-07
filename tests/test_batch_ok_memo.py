# -*- coding: utf-8 -*-
"""Leaf-kind predicates are answered once per sync, not once per pass.

``sync`` asks each ``_batch_*_ok`` predicate from several passes
(``_paint_leaf_frame``, ``_try_nonoverlap_batch`` and the direct walk).  The
answers cannot differ inside one frame, but the checks do numpy work per
mobject, so a dense frame paid for the same answer three to six times.
``_memo_per_sync`` caches them in ``_batch_ok_cache``, which ``sync`` replaces.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.window.paint import _memo_per_sync  # noqa: E402


class _Painter:
    def __init__(self):
        self.calls = 0
        self.mobs = {}

    @_memo_per_sync
    def _batch_thing_ok(self, mob):
        self.calls += 1
        return self.mobs.get(id(mob), False)


def test_one_answer_per_mobject_per_sync():
    painter = _Painter()
    painter._batch_ok_cache = {}
    a, b = object(), object()
    painter.mobs[id(a)] = True

    assert painter._batch_thing_ok(a)
    assert painter._batch_thing_ok(a)      # second pass: cache hit
    assert not painter._batch_thing_ok(b)
    assert not painter._batch_thing_ok(b)
    assert painter.calls == 2


def test_a_new_sync_clears_the_cache():
    painter = _Painter()
    a = object()
    painter.mobs[id(a)] = True

    painter._batch_ok_cache = {}
    painter._batch_thing_ok(a)
    # sync installs a fresh dict, so a mobject mutated between frames is
    # classified again instead of replaying the previous frame's answer.
    painter._batch_ok_cache = {}
    painter.mobs[id(a)] = False
    assert not painter._batch_thing_ok(a)
    assert painter.calls == 2


def test_without_a_sync_the_predicate_is_plain():
    painter = _Painter()
    a = object()
    painter._batch_thing_ok(a)
    painter._batch_thing_ok(a)
    assert painter.calls == 2


def test_wrapper_keeps_the_public_name():
    assert _Painter._batch_thing_ok.__name__ == "_batch_thing_ok"
