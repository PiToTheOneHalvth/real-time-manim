"""Speed guards: a frame-cost budget per scene, opt-in with ``RTM_PERF=1``.

CI has no GPU, so these skip by default; run them locally before a release:

    RTM_PERF=1 pytest -q tests/test_perf_budget.py

The budgets are deliberately generous (roughly 2x the measured cost on the
development laptop).  They exist to catch a *catastrophic* regression -- a lost
fast path, a per-frame copy, an O(n^2) dispatch -- not to police a few percent.
"""
import os
import sys
import time

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDIO = os.path.join(REPO, "tests", "studio")
for path in (REPO, STUDIO):
    if path not in sys.path:
        sys.path.insert(0, path)

def _load_runner(name, path):
    """Import a runner script under a unique module name.

    Three suites carry a ``run.py`` (studio / stress / leak); a plain
    ``import run`` returns whichever was imported first, so the studio's test
    picked up the stress runner and lost ``resolve_scene``.  Loading by path
    under a suite-specific name keeps them apart.
    """
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pytestmark = pytest.mark.skipif(
    not os.environ.get("RTM_PERF"),
    reason="set RTM_PERF=1 to run the speed guards (needs a GPU)")


def _mean_grab_ms(scene_cls, frames=24, warmup=4):
    """Mean milliseconds per grabbed frame, after a warm-up."""
    from real_time_manim.frames import FrameServer

    server = FrameServer(scene_cls)
    try:
        times = server.frame_times(60)
        if len(times) < warmup + frames:
            frames = max(1, len(times) - warmup)
        for index in range(warmup):
            server.grab_pixels(times[index])
        started = time.perf_counter()
        for index in range(warmup, warmup + frames):
            server.grab_pixels(times[index])
        return (time.perf_counter() - started) * 1000.0 / frames
    finally:
        server.close()


@pytest.mark.parametrize("scene, budget_ms", [
    ("cases.scenes:CaptionScene", 30.0),
    ("cases.scenes:UpdaterScene", 30.0),
    ("cases.scenes:ShapeGrid", 45.0),
])
def test_frame_cost_stays_under_budget(scene, budget_ms):
    R = _load_runner("studio_run_perf", os.path.join(STUDIO, "run.py"))

    cls = R.resolve_scene(scene)
    mean = _mean_grab_ms(cls)
    assert mean <= budget_ms, (
        "%s costs %.1f ms/frame, budget %.1f" % (scene, mean, budget_ms))
