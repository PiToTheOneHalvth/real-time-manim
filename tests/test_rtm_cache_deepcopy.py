"""Regression test: copying a mobject must survive RTM's native replay caches.

RTM memoises the native draw calls of a static leaf on the mobject itself
(``window/paint.py::_replay_or_record`` -> ``_rtm_vm_cache`` /
``_rtm_root_cache`` / ``_rtm_sender_cache``) as ``(signature, [(fn, args)])``
where the args are recorded ``ctypes`` buffers.  ``Mobject.__deepcopy__`` walks
``__dict__`` with ``copy.deepcopy``, and ctypes arrays raise

    ValueError: ctypes objects containing pointers cannot be pickled

so *any* copy of a mobject that had already been drawn -- a second
``mob.animate...``, ``Transform(mob, other)``, ``generate_target()``, a plain
``.copy()`` -- used to crash.  ``compat._shim_mobject_deepcopy_rtm_caches``
skips every ``_rtm_*`` key; these tests pin that behaviour without needing a
GPU (the caches are injected by hand).
"""

from __future__ import annotations

import copy
import ctypes

import numpy as np

from real_time_manim import Square, VMobject


def _poison(mob) -> None:
    """Attach the same shape of cache the renderer does (ctypes args)."""
    buf = (ctypes.c_float * 8)(*range(8))
    mob.__dict__["_rtm_vm_cache"] = (("sig", id(mob)), [(print, (buf,))])
    mob.__dict__["_rtm_vm_cache_last"] = ("sig-last",)
    mob.__dict__["_rtm_sender_cache"] = (("sig",), [(print, (buf,))])


def test_deepcopy_skips_rtm_caches():
    sq = Square(side_length=2.0)
    _poison(sq)

    clone = copy.deepcopy(sq)

    assert "_rtm_vm_cache" not in clone.__dict__
    assert "_rtm_vm_cache_last" not in clone.__dict__
    assert "_rtm_sender_cache" not in clone.__dict__
    # the caches are still attached to the original, untouched
    assert "_rtm_vm_cache" in sq.__dict__
    # and the clone is a real copy of the geometry
    assert np.allclose(clone.points, sq.points)
    assert clone is not sq


def test_animate_after_render_caches():
    """`mob.animate` deep-copies the mobject: it must not raise after drawing."""
    vm = VMobject()
    vm.set_points_as_corners(np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0],
                                       [1.0, 1.0, 0.0]]))
    _poison(vm)

    builder = vm.animate.scale(2.0)          # used to raise ValueError here
    assert builder is not None
    assert getattr(vm, "target", None) is not None


def test_copy_preserves_other_state():
    sq = Square(side_length=1.5, color="#5EE7E6")
    sq.__dict__["custom_state"] = {"a": 1}
    _poison(sq)

    clone = copy.deepcopy(sq)

    assert clone.__dict__["custom_state"] == {"a": 1}
    assert clone.width == sq.width
