# -*- coding: utf-8 -*-
"""``Scene.add`` / ``remove`` must keep CE's list restructuring.

``Scene.add`` dedupes by calling ``restructure_mobjects(to_remove=[...])``,
which walks the whole existing list and asks every mobject for its family.  RTM
patches that walk to skip the ``get_family()`` call for leaves (a leaf's family
is itself, which the loop has already excluded), because building that
one-element family made ``construct()`` quadratic: 800 ``self.add(circle)``
issued 321 201 ``get_family`` calls and cost 0.6 s of a 1.1 s construct.

The patch must not change what the lists look like, so the tests below pin the
observable behaviour: re-adding a mobject moves it out of its old slot, removing
a child of a group splits the group, and a foreground add appends last.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from manim import Circle, Scene, Square, VGroup  # noqa: E402


def _names(mobjects):
    return [type(m).__name__ for m in mobjects]


def test_the_leaf_fast_path_is_installed():
    assert getattr(Scene.get_restructured_mobject_list, "_rtm_patched", False)


def test_adding_a_leaf_appends_it():
    scene = Scene()
    a, b = Square(), Circle()
    scene.add(a)
    scene.add(b)
    assert scene.mobjects == [a, b]


def test_re_adding_a_member_of_a_group_moves_it_into_the_group():
    scene = Scene()
    a, b, c = Square(), Square(), Square()
    group = VGroup(b, c)
    scene.add(a, b)
    scene.add(group)
    # b left the top level and is now inside the group; order is CE's
    assert scene.mobjects == [a, group]
    assert b in group.submobjects


def test_removing_a_child_splits_the_group():
    scene = Scene()
    a, b, c = Square(), Square(), Square()
    group = VGroup(b, c)
    scene.add(a, group)
    scene.remove(b)
    # the group held a removed member, so it is replaced by its survivors
    assert scene.mobjects == [a, c]
    assert group not in scene.mobjects


def test_removing_a_whole_group_drops_every_member():
    scene = Scene()
    a = Square()
    group = VGroup(Square(), Square())
    scene.add(a, group)
    scene.remove(group)
    assert scene.mobjects == [a]


def test_adding_one_group_of_many_still_orders_like_ce():
    scene = Scene()
    leaves = [Square() for _ in range(5)]
    group = VGroup(*leaves)
    scene.add(*leaves)
    scene.add(group)
    assert scene.mobjects == [group]


def test_foreground_add_lands_last():
    scene = Scene()
    a, b = Square(), Circle()
    scene.add(a)
    scene.add_foreground_mobjects(b)
    # CE's add_foreground_mobjects appends through add() and keeps the entry in
    # `foreground_mobjects`; upstream ends up with the mobject listed twice in
    # `mobjects` (the painter de-duplicates by family).  The patch must not
    # change that.
    assert scene.foreground_mobjects == [b]
    assert scene.mobjects[-1] is b
    assert scene.mobjects[0] is a
