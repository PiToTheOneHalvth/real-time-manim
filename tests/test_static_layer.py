# -*- coding: utf-8 -*-
"""#85: choose the static roots and invalidate the bake when the frame changes.

Pure Python -- no DLL, no GPU.  ``_static_root_ids`` is ManimCE's moving/static
split (animated family, foreground, family updater), and ``_draw_static_layer``
must stop compositing the bake as soon as the camera or clear colour differs
from the one it was captured with.
"""
import ctypes
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from manim import Circle, Rectangle, Square, Text, VGroup  # noqa: E402

from real_time_manim.camera_state import (  # noqa: E402
    Viewport, set_viewport, get_viewport,
)
from real_time_manim.window.core import CoreMixin  # noqa: E402
from real_time_manim.window.play import (  # noqa: E402
    PlayMixin, _static_root_ids,
)


class _Scene:
    def __init__(self, mobjects):
        self.mobjects = list(mobjects)
        self.foreground_mobjects = []
        self.camera = _Camera()
        self.updaters = []
        self.always_update_mobjects = False

    def get_mobject_family_members(self):
        out = []
        stack = list(self.mobjects)
        while stack:
            mob = stack.pop()
            out.append(mob)
            stack.extend(getattr(mob, "submobjects", ()) or ())
        return out


class _Camera:
    frame = None
    image_mobjects_from_cameras = None


class _Anim:
    def __init__(self, mobject):
        self.mobject = mobject


def _roots():
    statics = [Square(side_length=0.2).move_to([i, 0, 0]) for i in range(20)]
    moving = VGroup(*[Circle(radius=0.1).move_to([i, 2, 0])
                     for i in range(3)])
    return statics, moving


def test_static_prefix_is_selected_and_moving_root_is_not():
    statics, moving = _roots()
    scene = _Scene(statics + [moving])
    ids = _static_root_ids(scene, [_Anim(moving)])
    assert ids is not None
    assert {id(m) for m in statics} <= ids
    assert id(moving) not in ids


def test_a_static_root_painted_after_a_moving_one_stays_out_of_the_bake():
    """The bake is one image drawn first, so later roots must keep their draw.

    A static plate added on top of an animated dot has to stay on top; baking
    it would flatten it into the background and slide it under the dot.
    """
    statics, moving = _roots()
    plate = Square(side_length=1.0)
    scene = _Scene(statics + [moving, plate])
    ids = _static_root_ids(scene, [_Anim(moving)])
    assert ids is not None
    assert id(plate) not in ids
    assert all(id(m) in ids for m in statics)


def test_no_layer_when_the_moving_root_paints_first():
    statics, moving = _roots()
    scene = _Scene([moving, *statics])       # nothing precedes the moving root
    assert _static_root_ids(scene, [_Anim(moving)]) is None


def test_updater_on_a_submobject_keeps_the_whole_root_out():
    statics, moving = _roots()
    root = VGroup(*statics[:4])
    root.submobjects[0].add_updater(lambda m, dt: None)
    # The updater root paints after the static prefix (CE's suffix rule: only
    # the part before the first possibly-moving mobject is baked).
    scene = _Scene(statics[4:] + [root, moving])
    ids = _static_root_ids(scene, [_Anim(moving)])
    assert ids is not None
    assert id(root) not in ids
    # every other static root is still bakeable
    assert all(id(m) in ids for m in statics[4:])


def test_root_containing_a_moving_child_is_moving():
    statics, moving = _roots()
    parent = VGroup(*statics[:3], moving)
    scene = _Scene(statics[3:] + [parent])
    ids = _static_root_ids(scene, [_Anim(moving)])
    assert ids is not None
    assert id(parent) not in ids
    assert all(id(m) in ids for m in statics[3:])


def test_foreground_roots_are_moving():
    statics, moving = _roots()
    scene = _Scene(statics + [moving])
    scene.foreground_mobjects = [statics[3]]
    ids = _static_root_ids(scene, [_Anim(moving)])
    assert ids is not None
    assert id(statics[3]) not in ids


def test_detached_animation_copies_are_moving():
    statics, moving = _roots()
    ghost = Circle(radius=0.2).move_to([3, 3, 0])
    target_copy = Square(side_length=0.3).move_to([-3, 3, 0])

    class _Morph:
        mobject = moving
        _ghost = ghost
        _fade_target_copy = target_copy

    scene = _Scene(statics + [moving, ghost, target_copy])
    ids = _static_root_ids(scene, [_Morph()])
    assert ids is not None
    assert id(ghost) not in ids
    assert id(target_copy) not in ids
    assert all(id(m) in ids for m in statics)


def test_no_layer_without_a_moving_root():
    statics, _ = _roots()
    assert _static_root_ids(_Scene(statics), []) is None


def test_no_layer_for_a_tiny_scene():
    statics, _ = _roots()
    moving = VGroup(*[Circle(radius=0.1) for _ in range(3)])
    scene = _Scene(statics[:4] + [moving])   # fewer than the min_roots floor
    assert _static_root_ids(scene, [_Anim(moving)]) is None


def test_one_grouped_static_root_is_enough_to_bake():
    statics, moving = _roots()
    group = VGroup(*statics)
    scene = _Scene([group, moving])
    ids = _static_root_ids(scene, [_Anim(moving)])
    assert ids == {id(group)}


# ---------------------------------------------------------------------------
# _draw_static_layer / _prepare_static_layer without a native library
# ---------------------------------------------------------------------------

class _DLL:
    def __init__(self):
        self.quads = []

    def AddImageQuad(self, token, digest, rgba, w, h, xy, opacity):
        self.quads.append((token, digest, w, h))


class _Window(CoreMixin):
    win_w = 8
    win_h = 4

    def __init__(self):
        self.dll = _DLL()
        self._clear_rgb = (0.0, 0.0, 0.0)
        self._static_baked_ids = None
        self._static_layer = None
        self._static_key = None


def _bake_on(win):
    win._static_layer = (123, 8, 4, (ctypes.c_ubyte * 16)())
    win._static_baked_ids = {1}
    win._static_key = win._static_frame_key(None)


def test_draw_static_layer_composites_the_bake():
    win = _Window()
    set_viewport(None)
    _bake_on(win)
    win._draw_static_layer(None)
    assert len(win.dll.quads) == 1
    assert win.dll.quads[0][0] == 0x5A71C1A7
    assert win._static_layer is not None


def test_draw_static_layer_drops_when_the_viewport_moves():
    win = _Window()
    set_viewport(Viewport(center=(0.0, 0.0), height=8.0))
    _bake_on(win)
    set_viewport(Viewport(center=(0.5, 0.0), height=8.0))
    win._draw_static_layer(None)
    assert win.dll.quads == []
    assert win._static_layer is None
    assert win._static_baked_ids is None
    set_viewport(None)


def test_draw_static_layer_drops_when_the_background_changes():
    win = _Window()
    set_viewport(None)
    _bake_on(win)
    win._clear_rgb = (0.1, 0.0, 0.0)
    win._draw_static_layer(None)
    assert win.dll.quads == []
    assert win._static_layer is None


class _PrepWindow(PlayMixin):
    def __init__(self, fast, hidden):
        self._fast_record = fast
        self.hidden = hidden
        self.calls = 0
        self._mesh = None

    def _drop_static_layer(self):
        pass

    def bake_static_layer(self, scene, ids):
        self.calls += 1
        return True

    def _camera_needs_raster(self, scene, cam):
        return False


def test_prepare_layer_only_runs_for_hidden_fast_record():
    statics, moving = _roots()
    scene = _Scene(statics + [moving])
    win = _PrepWindow(fast=False, hidden=True)
    win._prepare_static_layer(scene, [_Anim(moving)])
    assert win.calls == 0

    win = _PrepWindow(fast=True, hidden=False)
    win._prepare_static_layer(scene, [_Anim(moving)])
    assert win.calls == 0

    win = _PrepWindow(fast=True, hidden=True)
    win._prepare_static_layer(scene, [_Anim(moving)])
    assert win.calls == 1


def test_prepare_layer_honours_the_escape_hatch(monkeypatch):
    statics, moving = _roots()
    scene = _Scene(statics + [moving])
    win = _PrepWindow(fast=True, hidden=True)
    monkeypatch.setenv("RTM_NO_STATIC_LAYER", "1")
    win._prepare_static_layer(scene, [_Anim(moving)])
    assert win.calls == 0


def test_scene_updater_disables_the_bake():
    statics, moving = _roots()
    scene = _Scene(statics + [moving])
    scene.updaters = [lambda dt: None]
    win = _PrepWindow(fast=True, hidden=True)
    win._prepare_static_layer(scene, [_Anim(moving)])
    assert win.calls == 0


def test_cursor_painted_before_its_text_is_not_baked():
    """A cursor whose animation moves it must never enter the static bake.

    ``TypeWithCursor`` keeps the cursor outside ``anim.mobject``, so the static
    split only saw the text's family.  When the cursor is its own root -- the
    wiki sample ends up in exactly that state, and user code that does
    ``self.add(cursor, text)`` puts it *before* the moving text -- the bake froze
    it at ``begin()`` opacity 0: the caret never appeared while typing.  Only
    roots the play cannot touch may be baked, whatever their paint order.
    """
    statics = [Square(side_length=0.2).move_to([i, 0, 0]) for i in range(20)]
    text = Text("Inserting")
    cursor = Rectangle(width=0.14, height=1.0).move_to(text[0])
    scene = _Scene(statics + [cursor, text])       # caret painted first
    from real_time_manim import TypeWithCursor
    anim = TypeWithCursor(text, cursor, time_per_char=0.14)
    ids = _static_root_ids(scene, [anim])
    assert ids is not None
    assert id(cursor) not in ids
    assert all(id(m) in ids for m in statics)


def test_untype_cursor_is_not_baked():
    """``UntypeWithCursor`` inherits the same contract as the typing caret."""
    statics = [Square(side_length=0.2).move_to([i, 0, 0]) for i in range(20)]
    text = Text("Deleting")
    cursor = Rectangle(width=0.14, height=1.0).move_to(text[0])
    scene = _Scene(statics + [cursor, text])
    from real_time_manim import UntypeWithCursor
    anim = UntypeWithCursor(text, cursor, time_per_char=0.14)
    ids = _static_root_ids(scene, [anim])
    assert ids is not None
    assert id(cursor) not in ids
    assert all(id(m) in ids for m in statics)


def test_cursor_inside_an_animation_group_is_not_baked():
    """A grouped ``TypeWithCursor`` still declares its caret as moving."""
    statics = [Square(side_length=0.2).move_to([i, 0, 0]) for i in range(20)]
    text = Text("Inserting")
    cursor = Rectangle(width=0.14, height=1.0).move_to(text[0])
    scene = _Scene(statics + [cursor, text])
    from real_time_manim import AnimationGroup, TypeWithCursor
    anim = AnimationGroup(TypeWithCursor(text, cursor, time_per_char=0.14))
    ids = _static_root_ids(scene, [anim])
    assert ids is not None
    assert id(cursor) not in ids


def test_auxiliary_mobject_hook_is_honored():
    """The declared contract must work even when the reference is not an attr.

    ``get_auxiliary_mobjects`` is the publicly documented way for an animation
    to say "I also repaint this root".  Storing the caret in a set means the
    attribute sweep cannot see it, so this test fails if the hook is dropped.
    """
    statics = [Square(side_length=0.2).move_to([i, 0, 0]) for i in range(20)]
    text = Text("Inserting")
    cursor = Rectangle(width=0.14, height=1.0).move_to(text[0])
    scene = _Scene(statics + [cursor, text])
    from real_time_manim import Animation

    class _Declared(Animation):
        def __init__(self, mobject, extra):
            super().__init__(mobject)
            self._declared = {extra}

        def get_auxiliary_mobjects(self):
            return tuple(self._declared)

    ids = _static_root_ids(scene, [_Declared(text, cursor)])
    assert ids is not None
    assert id(cursor) not in ids


def test_a_dict_valued_mobject_is_not_baked():
    """The pre-hook attribute sweep also follows dict values."""
    statics = [Square(side_length=0.2).move_to([i, 0, 0]) for i in range(20)]
    text = Text("Inserting")
    cursor = Rectangle(width=0.14, height=1.0).move_to(text[0])
    scene = _Scene(statics + [cursor, text])
    from real_time_manim import Animation

    class _DictAnim(Animation):
        def __init__(self, mobject, extra):
            super().__init__(mobject)
            self.lookup = {"caret": extra}

    ids = _static_root_ids(scene, [_DictAnim(text, cursor)])
    assert ids is not None
    assert id(cursor) not in ids


def test_a_nested_container_mobject_is_not_baked():
    """The sweep walks a few container levels, not just the first one."""
    statics = [Square(side_length=0.2).move_to([i, 0, 0]) for i in range(20)]
    text = Text("Inserting")
    cursor = Rectangle(width=0.14, height=1.0).move_to(text[0])
    scene = _Scene(statics + [cursor, text])
    from real_time_manim import Animation

    class _Nested(Animation):
        def __init__(self, mobject, extra):
            super().__init__(mobject)
            self.data = {"layer": [{"caret": extra}]}

    ids = _static_root_ids(scene, [_Nested(text, cursor)])
    assert ids is not None
    assert id(cursor) not in ids


def test_always_update_mobjects_disables_the_bake():
    statics, moving = _roots()
    scene = _Scene(statics + [moving])
    scene.always_update_mobjects = True
    win = _PrepWindow(fast=True, hidden=True)
    win._prepare_static_layer(scene, [_Anim(moving)])
    assert win.calls == 0


def test_a_mobject_updater_on_another_root_disables_the_bake():
    statics, moving = _roots()
    scene = _Scene(statics + [moving])
    # The updater lives on one root but writes another; the bake cannot know.
    statics[0].add_updater(lambda m, dt: None)
    win = _PrepWindow(fast=True, hidden=True)
    win._prepare_static_layer(scene, [_Anim(moving)])
    assert win.calls == 0


def test_a_non_time_updater_disables_the_bake():
    statics, moving = _roots()
    scene = _Scene(statics + [moving])
    statics[0].add_updater(lambda m: None)       # no dt parameter
    win = _PrepWindow(fast=True, hidden=True)
    win._prepare_static_layer(scene, [_Anim(moving)])
    assert win.calls == 0
