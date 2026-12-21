"""Regression test: ``Graph.animate.remove_vertices`` must match ManimCE's timing.

ManimCE's ``_remove_vertices_animation`` builds
``AnimationGroup(Uncreate(removed...), group=self)``.  The graph is already in
the scene, while the removed vertex/edge mobjects have already been detached
from it.  CE's ``add_mobjects_from_animations`` only adds the animation's
``mobject`` (the graph), and ``AnimationGroup._setup_scene`` only registers
introducer children, so the detached ``Uncreate`` children stay invisible and
the vertex disappears instantly.

RTM's ``_ensure_animated_present`` used to walk every child of an
AnimationGroup and add the detached removers to the scene, making RTM animate
the removal over the full run_time (wiki 07-01b remove_vertices).  Keep the
one-level child walk out; RTM's own AnimationGroup still exposes its carriers
through ``.mobjects``.
"""

import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from manim import Graph
from manim.animation.animation import prepare_animation

from real_time_manim.window.play import PlayMixin
from real_time_manim.window.scene import _setup_anim_scene


class StubScene:
    def __init__(self):
        self.mobjects = []

    def add(self, mob):
        if mob not in self.mobjects:
            self.mobjects.append(mob)

    def get_mobject_family_members(self):
        members = []
        for root in self.mobjects:
            members.extend(root.get_family())
        return members


class StubWindow:
    def __init__(self, scene):
        self.scene = scene
        self._skip_mob_ids = set()


def test_remove_vertices_group_does_not_present_detached_children():
    graph = Graph(
        [1, 2, 3, 4],
        [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3)],
        layout="circular",
        layout_scale=2.2,
        labels=True,
    )
    scene = StubScene()
    scene.add(graph)
    anim = prepare_animation(graph.animate.remove_vertices(4))
    removed = [child.mobject for child in anim.animations]
    assert removed, "expected Uncreate children for removed vertex/edges"

    window = StubWindow(scene)
    appended = PlayMixin._ensure_animated_present(window, [anim])
    _setup_anim_scene(anim, scene)

    assert not appended, "detached remover children must not be added to the scene"
    family = scene.get_mobject_family_members()
    for mob in removed:
        assert mob not in family, (
            "removed graph child was presented by RTM but is invisible in CE; "
            "remove_vertices must disappear at the start of its play in both"
        )
