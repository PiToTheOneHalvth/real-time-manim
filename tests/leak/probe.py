"""Current RSS and the leak verdict.

``resource.getrusage`` reports a *peak*, which can only go up -- useless for a
leak.  On Linux the live number is in ``/proc/self/status``; elsewhere we fall
back to the peak and say so.
"""
from __future__ import annotations

import gc
import os
import resource
import sys

#: Growth allowed between the first and the last cycle.  A window bring-up
#: legitimately keeps caches (fonts, shaders, the vertex buffer), so the first
#: cycle is always the cheapest; the budget is for what comes after.
DEFAULT_GROWTH_MB = 64.0


def current_rss_mb():
    """Live resident set size in MiB, or ``None`` where the OS will not say."""
    try:
        with open("/proc/self/status", encoding="ascii") as fh:
            for line in fh:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) / 1024.0
    except OSError:
        pass
    if sys.platform == "darwin":
        # macOS has no /proc; mach_task_basic_info needs ctypes, so be honest.
        return None
    return None


def peak_rss_mb():
    raw = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return raw / 1024.0 if sys.platform != "darwin" else raw / (1024.0 * 1024.0)


def judge(samples, growth_mb=DEFAULT_GROWTH_MB):
    """``(ok, checks)`` for a list of RSS samples (MiB), one per cycle."""
    checks = {}
    samples = [float(s) for s in samples]
    if len(samples) < 2:
        return True, {"cycles": (True, "%d cycle(s), nothing to compare" % len(samples))}
    first, last = samples[0], samples[-1]
    checks["growth"] = (
        last - first <= growth_mb,
        "%.1f MB over %d cycles (budget %.1f)"
        % (last - first, len(samples) - 1, growth_mb))
    deltas = [b - a for a, b in zip(samples, samples[1:])]
    climbing = sum(1 for d in deltas if d > 0.5)
    # A leak shows up as "almost every cycle adds memory", not as one jump (a
    # jump is a cache warming up and is expected on the first cycle or two).
    checks["no_climb"] = (
        climbing <= max(1, int(0.8 * len(deltas))),
        "%d of %d cycles grew" % (climbing, len(deltas)))
    return all(ok for ok, _ in checks.values()), checks


def cycles(build, repeat, close=None):
    """Run ``build`` ``repeat`` times, sampling RSS after each; returns samples.

    ``build()`` must return an object with ``close()`` (or pass ``close``).
    The scene is constructed *and* torn down every cycle, so a retained window,
    a cached mobject or an encoder that never finished shows up as growth.
    """
    samples = []
    for _ in range(int(repeat)):
        handle = build()
        try:
            if close is not None:
                close(handle)
            elif hasattr(handle, "close"):
                handle.close()
        finally:
            del handle
        # manim's scene graph is full of reference cycles (mobject <-> parent
        # <-> animation), so RSS climbs between generational collections even
        # when nothing is retained.  Measuring before the collector has run
        # reads GC *timing*, not a leak: 8 MB a cycle in the first version of
        # this probe, and +0.1 MB once the cycle was collected.
        gc.collect()
        rss = current_rss_mb()
        samples.append(rss if rss is not None else peak_rss_mb())
    return samples
