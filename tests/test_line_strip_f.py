"""add_line_strip() uses the exact-width entry with the right arity."""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.render.shapes.stroke import add_line_strip


class _Fn:
    def __init__(self):
        self.calls = []
        self.restype = None
        self.argtypes = None

    def __call__(self, *args):
        self.calls.append(args)


class _DLL:
    def __init__(self, exact=True):
        self.AddLineStripF = _Fn() if exact else None
        self.AddLineStrip = _Fn()


def test_exact_entry_gets_eight_arguments():
    dll = _DLL(exact=True)
    add_line_strip(dll, "p", None, 5, 1.35, 10, 20, 30, 1.0)
    assert len(dll.AddLineStripF.calls) == 1
    assert len(dll.AddLineStripF.calls[0]) == 8
    assert abs(dll.AddLineStripF.calls[0][3] - 1.35) < 1e-9
    assert dll.AddLineStrip.calls == []


def test_old_library_falls_back_to_the_int_entry():
    dll = _DLL(exact=False)
    add_line_strip(dll, "p", None, 5, 1.35, 10, 20, 30, 1.0)
    assert dll.AddLineStrip.calls
    assert len(dll.AddLineStrip.calls[0]) == 8
    assert dll.AddLineStrip.calls[0][3] == 1
