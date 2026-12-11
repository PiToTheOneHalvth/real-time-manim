"""The stress plans.

A profile answers one question: what breaks first when this dimension is turned
up?  ``many_mobjects`` finds the batch senders, ``deep_nesting`` the family
walks, ``churn`` the per-frame add/remove bookkeeping, ``degenerate`` the
guards that assume a shape has area, ``long_timeline`` the clock and memory.

Every plan is plain data so ``tests/test_stress_profiles.py`` can check the
numbers without a window.
"""
from __future__ import annotations

import numpy as np

from real_time_manim import (
    BLUE, GREY, WHITE, YELLOW, Circle, Create, FadeIn, Scene, Square, Text,
    VGroup, Wait,
)

PROFILES = {
    "many_mobjects": {
        "what": "N leaves in one frame: the batch senders and the paint walk",
        "default": {"count": 4000, "frames": 120},
        "ceilings": {"ms_per_frame": 80.0, "rss_mb": 2048.0},
    },
    "deep_nesting": {
        "what": "VGroups nested N deep: the recursive family walks",
        # depth 8 (6561 leaves under one root) is the pathological case and is
        # left as an explicit `--depth 8` probe: it costs ~2 s/frame, which is
        # ~300x the per-leaf cost of 4000 flat leaves.
        "default": {"depth": 5, "fanout": 3, "frames": 90},
        # 243 leaves under one root measured 66 ms/frame -- ~10x the per-leaf
        # cost of 4000 FLAT leaves (42 ms), so the nested family walk is the
        # thing this profile watches.
        "ceilings": {"ms_per_frame": 120.0, "rss_mb": 1024.0},
    },
    "churn": {
        "what": "add/remove K mobjects every frame: the bookkeeping and caches",
        "default": {"per_frame": 40, "frames": 120},
        "ceilings": {"ms_per_frame": 70.0, "rss_mb": 1536.0},
    },
    "degenerate": {
        "what": "zero radius, zero stroke, huge stroke, empty text, one point",
        "default": {"frames": 60},
        "ceilings": {"ms_per_frame": 40.0, "rss_mb": 1024.0},
    },
    "long_timeline": {
        "what": "many plays in one schedule: the clock, the finish hooks, memory",
        "default": {"plays": 40, "frames": 600},
        "ceilings": {"ms_per_frame": 60.0, "rss_mb": 1536.0},
    },
}


def plan(name, **overrides):
    """The plan dict for ``name`` with ``overrides`` applied to its defaults."""
    if name not in PROFILES:
        raise KeyError("unknown stress profile %r (have %s)"
                       % (name, ", ".join(sorted(PROFILES))))
    spec = PROFILES[name]
    merged = dict(spec["default"])
    # Only the parameters this profile declares: a CLI flag that does not apply
    # to the chosen profile must not end up in its plan (a report would then
    # claim it ran with a count it ignored).
    for key, value in overrides.items():
        if value is not None and key in merged:
            merged[key] = value
    return {"name": name, "what": spec["what"], "params": merged,
            "ceilings": dict(spec["ceilings"])}


def build(profile_plan):
    """Materialise a plan into a ``Scene`` subclass."""
    name = profile_plan["name"]
    params = profile_plan["params"]
    builder = _BUILDERS[name]
    return builder(params)


def _window():
    from real_time_manim.vulkan_bind import MLWindow
    win = MLWindow(1920, 1080)
    return win


def _many_mobjects(params):
    count = int(params["count"])
    seconds = int(params["frames"]) / 60.0

    class ManyMobjects(Scene):
        def construct(self):
            win = _window()
            win.scene = self
            self.always_update_mobjects = True
            side = int(np.ceil(np.sqrt(count)))
            for i in range(count):
                m = Circle(radius=0.05, color=YELLOW).set_fill(YELLOW, 0.7)
                m.move_to([-7.0 + 14.0 * (i % side) / max(1, side - 1),
                           4.0 - 8.0 * (i // side) / max(1, side - 1), 0])
                self.add(m)
            win.play(Wait(seconds), run_time=seconds)
            win.close()

    return ManyMobjects


def _deep_nesting(params):
    depth = int(params["depth"])
    fanout = int(params["fanout"])
    seconds = int(params["frames"]) / 60.0

    class DeepNesting(Scene):
        def construct(self):
            win = _window()
            win.scene = self

            def layer(level):
                if level <= 0:
                    return [Square(side_length=0.3, color=BLUE)
                            .set_fill(BLUE, 0.5)
                            for _ in range(fanout)]
                return [VGroup(*layer(level - 1)) for _ in range(fanout)]

            root = VGroup(*layer(depth))
            win.play(FadeIn(root), run_time=1.0)
            win.play(Wait(max(0.1, seconds - 1.0)), run_time=max(0.1, seconds - 1.0))
            win.close()

    return DeepNesting


def _churn(params):
    per_frame = int(params["per_frame"])
    frames = int(params["frames"])

    class Churn(Scene):
        def construct(self):
            win = _window()
            win.scene = self
            live = []
            for step in range(max(1, frames // 10)):
                batch = []
                for i in range(per_frame):
                    m = Square(side_length=0.4, color=BLUE).set_fill(BLUE, 0.5)
                    m.move_to([-6.0 + 0.6 * (i % 20), -3.0 + 0.6 * (step % 10), 0])
                    batch.append(m)
                group = VGroup(*batch)
                win.play(FadeIn(group), run_time=0.2)
                win.play(Wait(0.2), run_time=0.2)
                live.append(group)
                if len(live) > 3:
                    old = live.pop(0)
                    self.remove(old)
            win.close()

    return Churn


def _degenerate(params):
    seconds = int(params["frames"]) / 60.0

    class Degenerate(Scene):
        def construct(self):
            win = _window()
            win.scene = self
            items = [
                Circle(radius=0.0, color=YELLOW),                 # no area
                Circle(radius=1.0, color=YELLOW).set_stroke(width=0),   # no outline
                Square(side_length=0.5).set_stroke(width=200),     # absurd stroke
                Text("", font_size=24),                            # no glyphs
                Text("x", font_size=1, color=GREY),                # sub-pixel text
                VGroup(),                                          # empty group
            ]
            for i, m in enumerate(items):
                m.move_to([-5.0 + 2.0 * i, 0.0, 0])
                self.add(m)
            win.play(Wait(seconds), run_time=seconds)
            win.close()

    return Degenerate


def _long_timeline(params):
    plays = int(params["plays"])

    class LongTimeline(Scene):
        def construct(self):
            win = _window()
            win.scene = self
            sq = Square(side_length=1.0, color=BLUE).set_fill(BLUE, 0.5)
            win.play(Create(sq), run_time=0.4)
            for _ in range(plays):
                win.play(Wait(0.1), run_time=0.1)
            win.close()

    return LongTimeline


_BUILDERS = {
    "many_mobjects": _many_mobjects,
    "deep_nesting": _deep_nesting,
    "churn": _churn,
    "degenerate": _degenerate,
    "long_timeline": _long_timeline,
}
