# -*- coding: utf-8 -*-
"""#119: preview and render_wait must not share user32 prototypes.

Both modules used to install their own ``RegisterClassExW`` argtypes on the
shared ``win32.user32`` with a *private* ``_WNDCLASSEXW`` class, so whichever
module loaded last won.  Compiling a formula imports ``render_wait``; preview's
``RegisterClassExW(ctypes.byref(wc))`` then raised

    ctypes.ArgumentError: expected LP__WNDCLASSEXW instance
    instead of pointer to _WNDCLASSEXW

and the slider bar thread died, leaving ``FramePreview`` with terminal input (or
no preview at all when stdin is not a TTY).

The fix gives each module a private ``ctypes.WinDLL("user32")`` handle.  This
test pins that invariant: after a formula compile, each handle still expects its
own structure class, and neither has touched the shared DLL.
"""

import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

pytestmark = pytest.mark.skipif(
    sys.platform != "win32", reason="user32 prototypes are Windows-only")


def test_formula_compile_leaves_each_module_its_own_prototypes():
    from real_time_manim import preview, render_wait
    from real_time_manim.window import win32

    # The trigger: a compile imports render_wait, which used to overwrite
    # preview's prototypes on the shared handle.
    try:
        from real_time_manim import MathTex
        MathTex(r"E = mc^2")
    except Exception:                      # typst backend not installed
        import real_time_manim.render_wait  # noqa: F401  (same import effect)

    assert preview._u is not win32.user32
    assert render_wait._u is not win32.user32
    assert preview._u is not render_wait._u

    # Each handle must still accept a pointer to its own module's structure:
    # this is the call that raised ArgumentError before the fix.
    p = preview._u.RegisterClassExW.argtypes
    r = render_wait._u.RegisterClassExW.argtypes
    assert p[0]._type_ is preview._WNDCLASSEXW
    assert r[0]._type_ is render_wait._WNDCLASSEXW

    # And the shared handle keeps no prototype from either module.
    assert win32.user32.RegisterClassExW.argtypes is None
