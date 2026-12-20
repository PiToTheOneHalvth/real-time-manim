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

    # TransformAnimations: upstream CE 0.21 calls interpolate() on its two
    # sub-animations without ever running their begin(), so a FadeOut has no
    # faded target and the source stays opaque.  Reproduce the documented
    # simultaneous interpolation the same way RTM does: step both sub-anims
    # at alpha on private copies and combine the start animation's current
    # geometry with the end animation's style (opacity).
    if not getattr(getattr(manim, "TransformAnimations", None), "_rtm_shimmed", False):
        class _RtmTransformAnimations(manim.Transform):
            _rtm_shimmed = True
            def __init__(self, start_anim, end_anim,
                         rate_func=manim.squish_rate_func(manim.smooth), **kwargs):
                self.start_anim = start_anim
                self.end_anim = end_anim
                if "run_time" in kwargs:
                    self.run_time = kwargs.pop("run_time")
                else:
                    self.run_time = max(start_anim.run_time, end_anim.run_time)
                for anim in (start_anim, end_anim):
                    anim.set_run_time(self.run_time)
                super().__init__(start_anim.mobject, end_anim.mobject,
                                 rate_func=rate_func, **kwargs)
            def begin(self):
                import numpy as np
                base = self.mobject
                self.starting_mobject = base.copy()
                self.target_mobject = base.copy()
                self.target_copy = base.copy()
                self.start_anim.mobject = base.copy()
                self.start_anim.begin()
                self.end_anim.mobject = base.copy()
                self.end_anim.begin()
                self.interpolate(0.0)
            def interpolate(self, alpha):
                import numpy as np
                self.start_anim.interpolate(alpha)
                self.end_anim.interpolate(alpha)
                start_work = self.start_anim.mobject
                end_work = self.end_anim.mobject
                base = self.mobject
                try:
                    base.become(start_work)
                except Exception:
                    return
                try:
                    bfam = list(base.family_members_with_points())
                    efam = list(end_work.family_members_with_points())
                    for mb, me in zip(bfam, efam):
                        fr = getattr(me, "fill_rgbas", None)
                        sr = getattr(me, "stroke_rgbas", None)
                        if fr is not None and len(fr):
                            mb.fill_rgbas = np.asarray(fr).copy()
                        if sr is not None and len(sr):
                            mb.stroke_rgbas = np.asarray(sr).copy()
                except Exception:
                    pass
        manim.TransformAnimations = _RtmTransformAnimations

    # TextDecimalNumber: RTM renders it with Text (plain Pango font, colour
    # follows the mobject), NOT a LaTeX/math DecimalNumber.  Mirror that with
    # the same Text-backed dynamic number class so the twin's font and colour
    # match the RTM source instead of showing Computer Modern glyphs.
    if not getattr(getattr(manim, "TextDecimalNumber", None), "_rtm_shimmed", False):
        class _CeTextDecimalNumber(manim.Text):
            _rtm_shimmed = True
            _value_cache = {}
            def __init__(self, number=0, font_size=48,
                         font="Times New Roman", num_decimal_places=2, **kwargs):
                self.number = number
                self.num_decimal_places = num_decimal_places
                self._font_size = font_size
                self._font = font
                self._text_kwargs = dict(kwargs)
                fmt = "{:.%df}" % num_decimal_places
                super().__init__(fmt.format(number), font_size=font_size,
                                 font=font, **kwargs)
            def _cache_key(self):
                try:
                    items = tuple(sorted((str(k), repr(v))
                                         for k, v in self._text_kwargs.items()))
                except Exception:
                    items = ()
                return (self._font_size, self._font, items)
            def set_value(self, number):
                self.number = number
                center = self.get_center()
                old_family = list(self.get_family())
                s = ("{:.%df}" % self.num_decimal_places).format(number)
                cache = _CeTextDecimalNumber._value_cache.setdefault(
                    self._cache_key(), {})
                cached = cache.get(s)
                if cached is None:
                    cached = manim.Text(s, font_size=self._font_size,
                                        font=self._font, **self._text_kwargs)
                    cache[s] = cached
                clone = cached.copy()
                self.submobjects = clone.submobjects
                self.text = s
                self.move_to(center)
                # CE's Cairo renderer snapshots the moving mobject family at
                # play start, so updaters that rebuild a number's submobjects
                # would keep the old glyphs drawn (and the new glyphs are only
                # reached through the root).  CE's own DecimalNumber.set_value
                # zeroes the old family points for exactly this reason; do the
                # same or the twin stays at its first value (0.0) while RTM
                # animates 0.0 -> 9.5.
                for mob in old_family:
                    if hasattr(mob, "points") and len(mob.points):
                        mob.points[:] = 0
                return self
        manim.TextDecimalNumber = _CeTextDecimalNumber

    def typst_math(code, **kwargs):
        # RTM aliases TypstMath to ManimCE MathTypst, which wraps the
        # expression as display math ($ ... $).  Use the real class so the
        # CE comparison gets display-style limits/fractions too.
        code = code.strip()
        if hasattr(manim, "MathTypst"):
            if code.startswith("$") and code.endswith("$"):
                code = code[1:-1].strip()
            return manim.MathTypst(code, **kwargs)
        if not code.startswith("$"):
            code = "$ " + code + " $"
        return manim.Typst(code, **kwargs)
    manim.TypstMath = typst_math

    # RTM auto-routes convertible MathTex formulas to the in-process Typst
    # backend (real_time_manim/window/mathtex.py -> typst_support).  The CE
    # twin must take the same route, or its LaTeX-Computer-Modern glyphs sit
    # next to RTM's Typst glyphs with different metrics/weight (wiki
    # 09b-getpart "letter b loses a pixel / looks outlined", 09b-opacitybytex
    # "grey letters show odd borders", 12 数字).  Load typst_support.py
    # standalone against the already-imported CE manim (no real_time_manim
    # package import, so the bundled manim never replaces CE's).
    try:
        if not getattr(manim.MathTex.__init__, '_rtm_typst_route', False):
            import contextlib
            import importlib.util
            import types
            if 'real_time_manim.typst_support' not in sys.modules:
                root = os.path.dirname(os.path.dirname(os.path.dirname(
                    os.path.abspath(__file__))))
                if 'real_time_manim' not in sys.modules:
                    pkg = types.ModuleType('real_time_manim')
                    pkg.__path__ = [os.path.join(root, 'real_time_manim')]
                    sys.modules['real_time_manim'] = pkg
                    rw = types.ModuleType('real_time_manim.render_wait')
                    rw.wait_future = lambda fut: fut.result()
                    rw.formula_compile_wait = lambda label: contextlib.nullcontext()
                    sys.modules['real_time_manim.render_wait'] = rw
                    win = types.ModuleType('real_time_manim.window')
                    win.__path__ = []
                    sys.modules['real_time_manim.window'] = win
                    mtx = types.ModuleType('real_time_manim.window.mathtex')
                    mtx._NORMAL_PART_BUFF = 0.15
                    sys.modules['real_time_manim.window.mathtex'] = mtx
                spec = importlib.util.spec_from_file_location(
                    'real_time_manim.typst_support',
                    os.path.join(root, 'real_time_manim', 'typst_support.py'))
                tmod = importlib.util.module_from_spec(spec)
                sys.modules[spec.name] = tmod
                spec.loader.exec_module(tmod)
            else:
                tmod = sys.modules['real_time_manim.typst_support']
            if getattr(tmod, 'ENABLED', False):
                _orig_mt_init = manim.MathTex.__init__
                def _mt_init(self, *args, **kwargs):
                    try:
                        if tmod.typst_mathtex_init(self, *args, **kwargs):
                            return
                    except Exception:
                        pass
                    return _orig_mt_init(self, *args, **kwargs)
                _mt_init._rtm_typst_route = True
                manim.MathTex.__init__ = _mt_init
    except Exception:
        pass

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

        _orig_rm_fif = ThreeDCamera.remove_fixed_in_frame_mobjects
        _orig_rm_fo = ThreeDCamera.remove_fixed_orientation_mobjects

        def _drop_roots(self, mobjects, in_frame_flag):
            roots = getattr(self, "_rtm_fixed_roots", None)
            if not roots:
                return
            ids = set()
            for mob in mobjects:
                try:
                    ids.update(id(x) for x in mob.get_family())
                except Exception:
                    ids.add(id(mob))
            keep = []
            for root, in_frame in roots:
                if in_frame == in_frame_flag and id(root) in ids:
                    continue          # explicitly removed: stop re-registering it
                keep.append((root, in_frame))
            self._rtm_fixed_roots = keep

        def _rmfif(self, *mobjects):
            _drop_roots(self, mobjects, True)
            return _orig_rm_fif(self, *mobjects)

        def _rmfo(self, *mobjects):
            _drop_roots(self, mobjects, False)
            return _orig_rm_fo(self, *mobjects)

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
        ThreeDCamera.remove_fixed_in_frame_mobjects = _rmfif
        ThreeDCamera.remove_fixed_orientation_mobjects = _rmfo
        ThreeDCamera.transform_points_pre_display = _tp

    # Match RTM's vector_to_coords sequencing: land the coordinate digits in
    # the matrix before drawing the brackets.  Upstream ManimCE starts
    # Write(brackets) together with the two digit Transforms, so the bracket
    # exists around the old axis labels while 1.5 is still moving in.
    from manim.scene.vector_space_scene import VectorScene as _VectorScene
    if not getattr(_VectorScene.vector_to_coords, "_rtm_compat", False):
        from manim import (
            Arrow as _V2CArrow, Vector as _V2CVector, Line as _V2CLine,
            Transform as _V2CTransform, Write as _V2CWrite,
            Create as _V2CCreate, ORIGIN as _V2COrigin, RIGHT as _V2CRight,
        )
        from manim.scene.vector_space_scene import (
            X_COLOR as _V2CXColor, Y_COLOR as _V2CYColor,
        )

        def _vector_to_coords(self, vector, integer_labels=True, clean_up=True):
            starting_mobjects = list(self.mobjects)
            show_creation = False
            if isinstance(vector, _V2CArrow):
                arrow = vector
                vector = arrow.get_end()[:2]
            else:
                arrow = _V2CVector(vector)
                show_creation = True
            array = arrow.coordinate_label(integer_labels=integer_labels)
            x_line = _V2CLine(_V2COrigin, vector[0] * _V2CRight)
            y_line = _V2CLine(x_line.get_end(), arrow.get_end())
            x_line.set_color(_V2CXColor)
            y_line.set_color(_V2CYColor)
            temp = array.get_entries()
            x_coord = temp.submobjects[0]
            y_coord = temp.submobjects[1]
            x_coord_start = self.position_x_coordinate(x_coord.copy(), x_line, vector)
            y_coord_start = self.position_y_coordinate(y_coord.copy(), y_line, vector)
            brackets = array.get_brackets()
            if show_creation:
                self.play(_V2CCreate(arrow))
            self.play(_V2CCreate(x_line), _V2CWrite(x_coord_start), run_time=1)
            self.play(_V2CCreate(y_line), _V2CWrite(y_coord_start), run_time=1)
            self.wait()
            self.play(
                _V2CTransform(x_coord_start, x_coord, lag_ratio=0),
                _V2CTransform(y_coord_start, y_coord, lag_ratio=0),
                run_time=1,
            )
            self.play(_V2CWrite(brackets, run_time=1))
            self.wait()
            self.remove(x_coord_start, y_coord_start, brackets)
            self.add(array)
            if clean_up:
                self.clear()
                self.add(*starting_mobjects)
            return array, x_line, y_line

        _vector_to_coords._rtm_compat = True
        _VectorScene.vector_to_coords = _vector_to_coords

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
            # The sample adds/removes ``cs._frame`` itself.  Reuse the very
            # frame CE's own sub-animations drive instead of building a second
            # static copy: the old duplicate sat un-animated in the scene at
            # full opacity for the whole play (both CE Circumscribes looked
            # frozen) while CE's invisible internal frame animated underneath.
            frame = None
            for anim in (getattr(self, "animations", None) or ()):
                mob = getattr(anim, "mobject", None)
                if mob is not None:
                    frame = mob
                    break
            if frame is None:
                if shape is Rectangle:
                    frame = SurroundingRectangle(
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
