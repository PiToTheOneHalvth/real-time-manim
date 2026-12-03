# -*- coding: utf-8 -*-
"""The replay cache must snapshot mutable native arguments.

`_ReplayDLL` stores the arguments of every recorded native call for later
frames.  Several senders hand `AddLineStrip`/`AddPolygon` ONE scratch ctypes
array and rewrite it in a loop -- `_emit_stroke_bevel` does exactly that for
manim's BEVEL 3D faces (a `Cube`'s six faces).  Keeping the array by reference
made every recorded edge point at the last edge, so replaying a static cube
drew one edge four times and lost the rest of the outline (promo "3D / SPATIAL
SCENES", 0:43).

Pure Python: no GPU, no DLL.
"""
import ctypes
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.window.paint import _ReplayDLL  # noqa: E402


class _Collector:
    def __init__(self):
        self.calls = []

    def AddLineStrip(self, *args):
        self.calls.append(args)


def test_a_reused_stroke_buffer_is_snapshotted_per_call():
    target = _Collector()
    rec = _ReplayDLL(target)
    edge = (ctypes.c_float * 4)()
    for i in range(4):
        edge[0], edge[1] = float(i), float(i) + 0.5
        edge[2], edge[3] = float(i) + 1.0, float(i) + 1.5
        rec.AddLineStrip(edge, None, 2, 2, 1, 1, 1, 1.0)
    # The sender keeps rewriting the same array; the cache must not follow it.
    edge[0] = 99.0
    edge[1] = 99.0

    assert len(rec.calls) == 4
    for i, (_fn, args) in enumerate(rec.calls):
        assert args[0][0] == float(i), (i, list(args[0]))
        assert args[0][1] == float(i) + 0.5

    # Replaying the recorded calls reproduces the four distinct edges.
    target.calls.clear()
    for fn, args in rec.calls:
        fn(*args)
    points = [tuple(c[0][:2]) for c in target.calls]
    assert points == [(0.0, 0.5), (1.0, 1.5), (2.0, 2.5), (3.0, 3.5)]


def test_scalar_arguments_are_kept_as_is():
    target = _Collector()
    rec = _ReplayDLL(target)
    rec.AddLineStrip(None, None, 2, 3, 10, 20, 30, 0.5)
    _fn, args = rec.calls[0]
    assert args[2:] == (2, 3, 10, 20, 30, 0.5)
