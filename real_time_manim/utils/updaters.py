"""Cached updater arity.

Manim decides whether an updater takes ``dt`` by calling
``inspect.signature(updater)``.  That runs once per updater **per frame**, and
`inspect` costs ~7-10 us; a scene with 800 animated mobjects spent more time
inspecting the same 800 lambdas than moving them.  A function's signature
cannot change, so cache the two values the dispatchers need.
"""
from __future__ import annotations

import inspect
from functools import lru_cache


@lru_cache(maxsize=8192)
def _flags(func):
    params = inspect.signature(func).parameters
    return len(params), "dt" in params


def updater_flags(func):
    """``(parameter_count, has_dt)`` for ``func``, cached by the callable.

    Functions, lambdas and bound methods are hashable.  An unhashable callable
    (a custom object with ``__call__`` and ``__eq__``) falls back to a direct
    inspection rather than raising inside the frame loop.
    """
    try:
        return _flags(func)
    except TypeError:
        params = inspect.signature(func).parameters
        return len(params), "dt" in params
