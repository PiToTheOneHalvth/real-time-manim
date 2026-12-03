"""Deterministic fuzz audit of RTM's paint order against CE.

The hand-written tests in ``test_paint_order.py`` cover the cases we already
know about.  This file generates nested groups, random z_index values,
``z_index_as_group`` anchors, and 3D camera angles, then checks that every
mobject RTM paints appears in non-decreasing CE order.

The camera oracle must be refreshed with ``reset_rotation_matrix()`` after
``set_camera_orientation``: CE caches ``rotation_matrix`` and only regenerates
it during its own render setup.  Without that refresh the oracle would use the
identity matrix and report false mismatches.
"""
from __future__ import annotations

import os
import random
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _path in (REPO, os.path.join(REPO, "tools")):
    if _path not in sys.path:
        sys.path.insert(0, _path)

try:
    import real_time_manim.vulkan_bind as vb
    from paint_order_probe import ce_index, ce_order, rtm_order
    from manim import (
        BLUE,
        GREEN,
        RED,
        WHITE,
        Circle,
        Scene,
        Square,
        ThreeDScene,
        VGroup,
    )
except Exception as exc:  # pragma: no cover - environment skip
    pytest.skip("manim/RTM unavailable: %s" % exc, allow_module_level=True)


@pytest.fixture(scope="module")
def window():
    try:
        w = vb.MLWindow(1920, 1080, hidden=True)
    except Exception as exc:  # pragma: no cover - no Vulkan
        pytest.skip("Vulkan window unavailable: %s" % exc)
    yield w
    try:
        w.close()
    except Exception:
        pass


def _shape(color, scale=1.0):
    return Square(
        side_length=1.0 * scale,
        fill_color=color,
        fill_opacity=1,
        stroke_width=0,
    )


def _assert_same_order(window, scene, label):
    expected = ce_order(scene, three_d=isinstance(scene, ThreeDScene))
    index = {}
    for i, mob in enumerate(expected):
        index.setdefault(id(mob), i)

    painted = rtm_order(window, scene)
    last = -1
    for mob in painted:
        i = ce_index(mob, index)
        assert i is not None, f"{label}: RTM painted a mobject CE never would: {mob!r}"
        assert i >= last, (
            f"{label}: RTM painted CE index {i} after {last} ({type(mob).__name__}, "
            f"z_index={getattr(mob, 'z_index', None)})"
        )
        last = i

    covered = set()
    for mob in painted:
        covered.add(id(mob))
        for sub in getattr(mob, "family_members_with_points", lambda: [])():
            covered.add(id(sub))
    missing = [mob for mob in expected if id(mob) not in covered]
    assert not missing, f"{label}: CE members never painted: {missing[:4]!r}"


def test_random_nested_z_index_trees(window):
    rng = random.Random(20261028)
    for case in range(60):
        three_d = case % 3 == 0
        scene = ThreeDScene() if three_d else Scene()
        if three_d:
            scene.set_camera_orientation(
                phi=58.0 * 3.141592653589793 / 180.0,
                theta=(case * 37 % 360) * 3.141592653589793 / 180.0,
            )
            # CE caches this matrix; its render setup refreshes it.
            scene.camera.reset_rotation_matrix()

        roots = []
        leaf = 0
        for _ in range(rng.randint(2, 5)):
            members = []
            for _ in range(rng.randint(1, 3)):
                mob = _shape(
                    [RED, BLUE, GREEN, WHITE][leaf % 4],
                    rng.choice([0.3, 0.6, 1.0]),
                )
                leaf += 1
                if three_d:
                    mob.set_shade_in_3d(True)
                    mob.shift(
                        [
                            rng.uniform(-2, 2),
                            rng.uniform(-2, 2),
                            rng.uniform(-2, 2),
                        ]
                    )
                members.append(mob)

            group = members[0] if len(members) == 1 else VGroup(*members)
            if rng.random() < 0.35:
                group.set_z_index(rng.randint(-3, 3))
            if three_d and rng.random() < 0.35:
                group.set_shade_in_3d(True, z_index_as_group=True)
            roots.append(group)

        if three_d and rng.random() < 0.25:
            overlay = Circle(
                radius=0.5,
                fill_color=WHITE,
                fill_opacity=1,
                stroke_width=0,
            )
            scene.foreground_mobjects = [overlay]

        scene.add(*roots)
        _assert_same_order(window, scene, f"case={case} three_d={three_d}")
