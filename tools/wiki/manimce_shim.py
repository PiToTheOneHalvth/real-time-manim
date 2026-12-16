# -*- coding: utf-8 -*-
"""manimce_shim -- the CE-side runtime for the wiki's ManimCE twins.

``tools/make_ce_twin.py`` rewrites an RTM page script into a ManimCE one
mechanically (same class bodies, different imports).  The only names it cannot
rewrite are the three below, because ManimCE has no ``MLWindow``:

* :class:`MLWindow` -- stands in for RTM's window.  It swallows the window
  calls and forwards ``play`` to ``Scene.play``, honouring the same play-level
  keywords RTM honours (``run_time`` / ``rate_func`` / the ``path_*`` family:
  they override the value on every animation in that play, which is exactly
  what RTM documents).
* :func:`render` -- renders ``(out_name, class_name, script_path)`` triples
  with ManimCE's own Cairo renderer into
  ``<script dir>/final/<page>/<out_name>.mp4``.
* :func:`concat` -- losslessly joins those fragments into the page twin, the
  way ``fast_record_scene``'s ``PAIRS`` table does on the RTM side.

Output quality is pinned to RTM's fixed output (**1920x1080 @ 60 fps**) so the
twins are frame-aligned with ``assets/RTM output/*.mp4`` and
``tools/wiki_sweep.py`` can diff them.

This module lives next to the generated ``*-manimce.py`` scripts (the generator
puts ``sys.path.insert(0, HERE)`` at the top), so it must stay dependency-free.
"""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys

WIDTH, HEIGHT, FPS = 1920, 1080, 60

#: play-level keywords RTM honours; everything else it warns about and ignores.
PLAY_KWARGS = ("run_time", "rate_func", "path_arc", "path_arc_axis",
               "path_arc_centers", "path_func")


class MLWindow:
    """Minimal stand-in for :class:`real_time_manim.MLWindow`.

    The wiki samples only ever touch ``win.scene``, ``win.play(...)`` and
    ``win.close()`` -- measured across all 116 page scripts -- so that is the
    whole surface this needs.
    """

    def __init__(self, w=WIDTH, h=HEIGHT, hidden=None):
        self.scene = None
        self.width, self.height = w, h
        self.hidden = hidden

    # -- the RTM window surface -------------------------------------------
    def play(self, *animations, **kwargs):
        if self.scene is None:
            raise RuntimeError(
                "manimce_shim.MLWindow.play(): no scene bound "
                "(the sample must do `win.scene = self` first)")
        # RTM applies these to every animation in the play (see its play-level
        # kwarg table); mirror that instead of passing them to Scene.play.
        overrides = {k: kwargs.pop(k) for k in PLAY_KWARGS if k in kwargs}
        if overrides:
            # A `.animate` builder is NOT an Animation yet: manim builds the
            # real `_MethodAnimation` inside `Scene.play` (`prepare_animation`),
            # so setting `run_time` on the builder was silently dropped and
            # every `play(mob.animate..., run_time=...)` ran for the default
            # 1.0 s.  Measured: `move_camera(theta=..., run_time=1.4)` advanced
            # the clock by 1.00 s, so the 3D twins came out 24 frames short and
            # every `.animate` sample was compared against the wrong duration.
            # Build the animations first, then override.
            from manim.animation.animation import prepare_animation
            animations = [prepare_animation(anim) for anim in animations]
            for anim in animations:
                for key, value in overrides.items():
                    setattr(anim, key, value)
        # Call the unbound Scene.play: samples may do `self.play = win.play`
        # (an idiom the manual documents), and going through `self.scene.play`
        # would then recurse for ever.
        from manim import Scene
        return Scene.play(self.scene, *animations, **kwargs)

    def close(self):
        """Nothing to flush: the Cairo renderer writes the file itself."""

    def __repr__(self):
        return f"<manimce_shim.MLWindow {self.width}x{self.height}>"


def _page_name(script_path):
    stem = os.path.splitext(os.path.basename(script_path))[0]
    return stem[:-len("-manimce")] if stem.endswith("-manimce") else stem


def _load(script_path):
    name = "manimce_twin_" + _page_name(script_path).replace("-", "_")
    spec = importlib.util.spec_from_file_location(name, script_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _apply_ce_compat():
    """Patch the ManimCE 0.21 gaps these samples hit, for comparison only.

    The twins must run the page's *code*, and a few samples use API that RTM
    accepts but CE either never had or lost.  Each patch below is the minimal
    shim that lets the same class body render; none of this ships to users.
    """
    import manim
    import manim.animation.movement as movement

    # SmoothedVectorizedHomotopy asserts `isinstance(submobject, VMobject)` but
    # its module never imports the name (upstream NameError).
    if not hasattr(movement, "VMobject"):
        movement.VMobject = manim.VMobject

    # MovingCameraScene(camera_class=Camera) calls this on the plain camera,
    # which does not implement it (upstream AttributeError).
    if not hasattr(manim.Camera, "get_mobjects_indicating_movement"):
        manim.Camera.get_mobjects_indicating_movement = lambda self: []

    # RTM-only names a few samples import.  Map them to the closest CE
    # primitive so the *same* class body can render in the comparison twins.
    def apftc(function, mobject, **kwargs):
        target = mobject.copy()
        target.move_to(function(mobject.get_center()))
        return manim.Transform(mobject, target, **kwargs)
    manim.ApplyPointwiseFunctionToCenter = apftc

    def transform_animations(start_anim, end_anim, **kwargs):
        return manim.Succession(start_anim, end_anim, **kwargs)
    manim.TransformAnimations = transform_animations

    def text_decimal(number, num_decimal_places=2, font_size=None, font=None,
                     **kwargs):
        if font_size is not None:
            kwargs.setdefault("font_size", font_size)
        return manim.DecimalNumber(number, num_decimal_places=num_decimal_places,
                                   **kwargs)
    manim.TextDecimalNumber = text_decimal

    def typst_math(code, **kwargs):
        code = code.strip()
        if not code.startswith("$"):
            code = "$" + code + "$"
        return manim.Typst(code, **kwargs)
    manim.TypstMath = typst_math

    # CE 0.21 keeps a `ShowPartial` class that only raises; the sample uses it
    # as the generic draw animation, which is `Create` here.
    manim.ShowPartial = manim.Create

    # CE's FadeIn/FadeOut already pass `introducer` themselves, so the
    # documented `FadeIn(..., introducer=True)` raises "multiple values".
    from manim.animation import fading
    for cls in (fading.FadeIn, fading.FadeOut):
        if getattr(cls.__init__, "_rtm_compat", False):
            continue
        orig = cls.__init__
        def make(orig):
            def init(self, *args, **kwargs):
                kwargs.pop("introducer", None)
                kwargs.pop("remover", None)
                return orig(self, *args, **kwargs)
            init._rtm_compat = True
            return init
        cls.__init__ = make(orig)

    # Transform over families of different lengths (RTM's vendored copy pads,
    # CE's `get_all_families_zipped` raises).  Pad with the last member.
    from manim.animation.animation import Animation
    if not getattr(Animation.get_all_families_zipped, "_rtm_compat", False):
        def families(self):
            fams = [list(m.family_members_with_points())
                    for m in self.get_all_mobjects()]
            longest = max((len(f) for f in fams), default=0)
            for f in fams:
                if len(f) < longest and f:
                    f.extend([f[-1]] * (longest - len(f)))
            return zip(*fams)
        families._rtm_compat = True
        Animation.get_all_families_zipped = families

    # Transform overrides that helper with `zip(..., strict=True)`, which is
    # what the LinearTransformationScene label morph trips.  Pad the same way.
    from manim.animation.transform import Transform
    if not getattr(Transform.get_all_families_zipped, "_rtm_compat", False):
        def tfamilies(self):
            mobs = [self.mobject, self.starting_mobject, self.target_copy]
            fams = [list(m.family_members_with_points()) for m in mobs]
            longest = max((len(f) for f in fams), default=0)
            for f in fams:
                if len(f) < longest and f:
                    f.extend([f[-1]] * (longest - len(f)))
            groups = list(zip(*fams))
            for group in groups:
                try:
                    start, target = group[1], group[2]
                    if len(start.points) != len(target.points):
                        start.align_points(target)
                except Exception:
                    pass
            return iter(groups)
        tfamilies._rtm_compat = True
        Transform.get_all_families_zipped = tfamilies

    # CE's Mobject.interpolate refuses point arrays of different lengths; RTM's
    # Transform pads them.  `align_points` is CE's own documented workaround
    # (Mobject.interpolate docstring) for morphs such as `w` -> "L(w)".
    if not getattr(Transform.begin, "_rtm_compat", False):
        orig_begin = Transform.begin
        def tbegin(self):
            result = orig_begin(self)
            try:
                self.starting_mobject.align_points(self.target_copy)
            except Exception:
                pass
            return result
        tbegin._rtm_compat = True
        Transform.begin = tbegin

    # The per-pair alignment above is not enough when `get_all_mobjects` hands
    # interpolate_submobject a pair that was rebuilt: align again at the call.
    if not getattr(Transform.interpolate_submobject, "_rtm_compat", False):
        orig_interp = Transform.interpolate_submobject
        def tinterp(self, submobject, starting_submobject, target_copy, alpha):
            try:
                if len(starting_submobject.points) != len(target_copy.points):
                    starting_submobject.align_points(target_copy)
            except Exception:
                pass
            return orig_interp(self, submobject, starting_submobject,
                               target_copy, alpha)
        tinterp._rtm_compat = True
        Transform.interpolate_submobject = tinterp

    # A fixed-in-frame / fixed-orientation label is registered per *sub*mobject,
    # so `cap.become(Text(...))` -- which rebuilds the glyph family -- silently
    # drops the registration and the caption starts tilting with the camera.
    # Keep the roots and re-register their current family each frame.
    from manim.camera.three_d_camera import ThreeDCamera
    if not getattr(ThreeDCamera.transform_points_pre_display, "_rtm_compat", False):
        _orig_tp = ThreeDCamera.transform_points_pre_display
        _orig_fif = ThreeDCamera.add_fixed_in_frame_mobjects
        _orig_fo = ThreeDCamera.add_fixed_orientation_mobjects

        def _fif(self, *mobjects, **kwargs):
            self.__dict__.setdefault("_rtm_fixed_roots", []).extend(
                (m, True) for m in mobjects)
            return _orig_fif(self, *mobjects, **kwargs)

        def _fo(self, *mobjects, **kwargs):
            self.__dict__.setdefault("_rtm_fixed_roots", []).extend(
                (m, False) for m in mobjects)
            return _orig_fo(self, *mobjects, **kwargs)

        def _tp(self, mobject, points):
            roots = getattr(self, "_rtm_fixed_roots", None)
            if roots:
                for root, in_frame in roots:
                    center = None if in_frame else root.get_center
                    for subm in root.get_family():
                        if in_frame:
                            self.fixed_in_frame_mobjects.add(subm)
                        else:
                            self.fixed_orientation_mobjects.setdefault(subm, center)
            return _orig_tp(self, mobject, points)

        _fif._rtm_compat = _tp._rtm_compat = True
        ThreeDCamera.add_fixed_in_frame_mobjects = _fif
        ThreeDCamera.add_fixed_orientation_mobjects = _fo
        ThreeDCamera.transform_points_pre_display = _tp

    # RTM exposes the surrounding frame as `Circumscribe._frame`; one sample
    # adds it to the scene separately.  Rebuild the same shape after init.
    from manim.animation.indication import Circumscribe
    if not getattr(Circumscribe, "_rtm_compat", False):
        orig_c = Circumscribe.__init__
        def cinit(self, mobject, shape=None, fade_in=False, fade_out=False,
                  time_width=0.3, buff=None, color=None, run_time=1,
                  stroke_width=None, **kwargs):
            from manim import (Circle, Rectangle, SurroundingRectangle,
                               PURE_YELLOW, SMALL_BUFF, DEFAULT_STROKE_WIDTH)
            if shape is None:
                shape = Rectangle
            if buff is None:
                buff = SMALL_BUFF
            if color is None:
                color = PURE_YELLOW
            if stroke_width is None:
                stroke_width = DEFAULT_STROKE_WIDTH
            orig_c(self, mobject, shape, fade_in, fade_out, time_width,
                   buff, color, run_time, stroke_width, **kwargs)
            if shape is Rectangle:
                self._frame = SurroundingRectangle(
                    mobject, color=color, buff=buff, stroke_width=stroke_width)
            else:
                frame = Circle(color=color, stroke_width=stroke_width).surround(
                    mobject, buffer_factor=1)
                radius = frame.width / 2
                frame.scale((radius + buff) / radius)
                self._frame = frame
        cinit._rtm_compat = True
        Circumscribe.__init__ = cinit


def _pin_qhull_hashes():
    """Make ManimCE's ``ConvexHull3D`` face order reproducible for the twins.

    CE hashes each QuickHull point with ``hash(coordinates.tobytes())``, and
    ``hash(bytes)`` is salted per process, so the face order -- and therefore
    the picture, since the faces are translucent and overlap -- changed on
    every run.  RTM's vendored copy hashes the coordinates by value (see
    ``real_time_manim/manim/utils/qhull.py``); apply the same rule here so the
    twin is reproducible AND uses the same face order as RTM, otherwise a hull
    pair can never be compared.
    """
    try:
        import numpy as np
        from manim.utils.qhull import QuickHullPoint
    except Exception:                       # pragma: no cover - optional
        return
    QuickHullPoint.__hash__ = (
        lambda self: hash(tuple(np.asarray(self.coordinates).ravel().tolist()))
    )


def render(names):
    """Render ``(out_name, class_name, script_path)`` triples with ManimCE."""
    if not names:
        return []
    from manim import config          # imported late: the twin's own imports run first

    _pin_qhull_hashes()
    _apply_ce_compat()

    script_path = names[0][2]
    here = os.path.dirname(os.path.abspath(script_path))
    page = _page_name(script_path)
    out_dir = os.path.join(here, "final", page)
    # Per-page subtree: `wiki_render_ce_all.py` renders several pages of the
    # same chapter in parallel, and sharing `final/_media` made manim's
    # partial-movie files collide (PyAV raised FileNotFoundError mid-mux).
    media_dir = os.path.join(here, "final", "_media", page)
    os.makedirs(out_dir, exist_ok=True)

    config.pixel_width, config.pixel_height = WIDTH, HEIGHT
    config.frame_rate = FPS
    config.media_dir = media_dir
    config.verbosity = "ERROR"
    config.progress_bar = "none"
    config.disable_caching = True
    config.write_to_movie = True
    config.save_last_frame = False
    config.save_pngs = False

    module = _load(script_path)
    written = []
    failed = []
    for out_name, class_name, _ in names:
        # ManimCE leaks the output path into the global config: at the end of a
        # render `SceneFileWriter` does `config["output_file"] = file_path`
        # (scene_file_writer.py:1102), and the next scene then reuses that name
        # (line 267) instead of its own class name -- so every scene after the
        # first overwrites the first one's file.  Clear it per scene.
        config.output_file = None
        try:
            scene = getattr(module, class_name)()
            scene.render()
            produced = _find_mp4(media_dir, class_name)
            if produced is None:
                raise RuntimeError(f"manim produced no file for {class_name}")
            dst = os.path.join(out_dir, out_name + ".mp4")
            shutil.copyfile(produced, dst)
            _publish_final(script_path, module, out_name, dst)
            written.append(dst)
            print(f"[ce] {page}: {out_name}.mp4  <- "
                  f"{os.path.basename(produced)}", flush=True)
        except Exception as exc:
            # ONE sample that ManimCE itself cannot render (a CE bug, or an
            # RTM-only parameter) must not cost the whole page its twins: the
            # wiki's `02b-箭头尖端` has two samples and only one of them trips
            # manim's family-zip check, yet both were lost.  Record it and go on;
            # `concat` skips any group whose fragment is missing.
            import traceback
            traceback.print_exc()
            failed.append((out_name, f"{type(exc).__name__}: {exc}"))
            print(f"[ce] {page}: {out_name} SKIPPED -- {type(exc).__name__}: "
                  f"{exc}", flush=True)
    shutil.rmtree(media_dir, ignore_errors=True)
    return written, failed


def _publish_final(script_path, module, out_name, dst):
    """Copy a finished clip into ``assets/ManimCE output``.

    ``render`` used to stop at ``ManimCE code/final/<page>/`` and only
    ``concat`` published, so every page whose samples are single-scene groups
    (no ``CONCATS`` row) rendered fine yet left ``ManimCE output`` empty --
    the cache that is supposed to mirror ``RTM output`` one file per clip.
    Fragments that feed a ``CONCATS`` row stay unpublished: their joined twin
    is the one the page compares against.
    """
    parts = set()
    for entry in getattr(module, "CONCATS", []) or []:
        if len(entry) >= 3:
            parts.update(entry[2])
    if out_name in parts:
        return None
    assets = os.path.dirname(os.path.dirname(os.path.abspath(script_path)))
    out_dir = os.path.join(assets, "ManimCE output")
    os.makedirs(out_dir, exist_ok=True)
    final = os.path.join(out_dir, out_name + ".mp4")
    shutil.copyfile(dst, final)
    return final


def _find_mp4(media_dir, class_name):
    for root, _dirs, files in os.walk(media_dir):
        for f in files:
            if f == class_name + ".mp4":
                return os.path.join(root, f)
    return None


def concat(parts, dst):
    """Join fragment mp4s (by name) into ``dst`` without re-encoding."""
    here = os.path.dirname(os.path.abspath(dst))
    assets = os.path.dirname(here)
    code_dir = os.path.join(assets, "ManimCE code")
    resolved = []
    for name in parts:
        found = None
        for root, _dirs, files in os.walk(code_dir):
            if name + ".mp4" in files:
                found = os.path.join(root, name + ".mp4")
                break
        if found is None:
            # A fragment is missing because its scene could not be rendered by
            # CE at all (see `render`).  Skip this group instead of aborting the
            # twin: the page's other groups are still valid comparisons.
            print(f"[ce] concat SKIPPED {os.path.basename(dst)} -- no fragment "
                  f"{name}.mp4", flush=True)
            return None
        resolved.append(found)

    os.makedirs(here, exist_ok=True)
    # Also per-process: two pages in one assets dir may concat at the same time.
    listing = os.path.join(code_dir, "concat-%d.txt" % os.getpid())
    with open(listing, "w", encoding="utf-8") as fh:
        for path in resolved:
            fh.write("file '%s'\n" % path.replace("\\", "/"))
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
         "-i", listing, "-c", "copy", dst],
        check=True)
    os.remove(listing)
    print(f"[ce] concat -> {dst} ({os.path.getsize(dst)} bytes)", flush=True)
    return dst

# The generated twins import `manim` at the top, then `manimce_shim`.  A few
# RTM-only names (`TypstMath`, `ApplyPointwiseFunctionToCenter`, ...) must exist
# by the time that first import runs, so patching inside `render` is too late:
# `make_ce_twin.py` now emits this import BEFORE `from manim import (...)`, and
# the patch runs here, at shim import time.
try:
    _apply_ce_compat()
except Exception:                           # pragma: no cover - CE missing
    pass
