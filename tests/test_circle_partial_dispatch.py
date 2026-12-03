"""A Circle cut open by ``pointwise_become_partial`` must not be drawn as a disc.

Background (measured on the wiki's ``07b-VMobject样式进阶`` ``partial`` sample,
which draws four quarter arcs of one circle, then ``[0, 1]`` as the whole path)::

    panel          anchors   closed   _circle_round_radius   drawn
    [0.00, 0.25]         3    False   None                   quarter arc   ok
    [0.25, 0.50]         3    False   None                   quarter arc   ok
    [0.50, 0.75]         3    False   None                   quarter arc   ok
    [0.75, 1.00]         2    False   0.3444                 FULL DISC     BUG
    [0.00, 1.00]         8     True   0.9000                 full circle   ok

``_send_circle`` strokes a native disc from ONE radius, so it is only correct
for a path that really is a closed circle.  Its gate,
``PrimitiveMixin._circle_round_radius``, tested only "are the anchors equidistant
from their own bbox centre" -- and **two anchors always are**, because that
centre is their midpoint.  A single-quadrant ``pointwise_become_partial`` leaves
exactly two anchors, so the arc was handed to the disc sender, which stroked a
full circle of radius ``|get_start() - get_center()|``.

Measured on that clip: RTM's panel-4 ring sat at 82-90 px (the predicted
``|get_start() - get_center()|`` is 86 px) where CE strokes a 122 px quarter arc.
RTM-vs-CE ``mean|diff|`` for the clip: 0.3975 before, 0.2648 after, against a
0.13-0.24 baseline for thin-stroke clips; the residual is per-stroke
rasteriser noise (it grows linearly with the number of arcs on screen: 0.135 at
one arc, 0.278 at two, 0.395 at three, 0.453 at four + the circle, while a
title-only frame is already 0.102).

A >=3-anchor open arc could also pass by accident -- ``[0, 0.75]`` returns 0.9,
the *right* radius, and still drew the whole circle instead of three quarters of
it.  Requiring the path to close fixes both cases; a genuine ``Circle`` has
``points[0] == points[-1]``.

This is the Circle twin of ``test_quad_dispatch.py``'s
``test_open_partial_square_reaches_generic_renderer``: that fix rerouted open
partial *polygons* to the point path, but the class-based ``Circle`` branch was
left behind.

Run with::

    python -X utf8 -m pytest tests/test_circle_partial_dispatch.py -q
"""

import inspect

import pytest

from manim import Circle, Square

import real_time_manim.vulkan_bind as vb
from real_time_manim.render.shapes.primitives import PrimitiveMixin

#: spans that must NOT take the analytic disc (they are open arcs)
OPEN_SPANS = [(0.0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.0),
              (0.0, 0.5), (0.5, 1.0), (0.0, 0.75), (0.25, 0.75),
              (0.75, 0.875), (0.125, 0.25), (0.0, 0.125), (0.3, 0.45)]


# --------------------------------------------------------------------------- #
# fixture / capture (mirrors tests/test_quad_dispatch.py)
# --------------------------------------------------------------------------- #

@pytest.fixture(scope="module")
def renderer():
    try:
        r = vb.MLWindow(854, 480)
    except Exception as e:  # pragma: no cover
        pytest.skip("Vulkan window unavailable: %s" % e)
    yield r
    try:
        r.close()
    except Exception:
        pass


def dispatch_routes(renderer, mob):
    """Run `_send` and return the class-specific branches it took."""
    tried = []
    stubs = {}

    def _make(name):
        def _stub(*a, **k):
            tried.append(name)
            return None
        return _stub

    for name in dir(renderer):
        if not name.startswith("_send_") or name.startswith("_send_stack"):
            continue
        if name in ("_send_impl", "_send_image"):
            continue
        fn = getattr(renderer, name)
        if not callable(fn):
            continue
        try:
            params = list(inspect.signature(fn).parameters)
        except (TypeError, ValueError):  # pragma: no cover
            continue
        if not params or params[0] != "mob":
            continue
        stubs[name] = fn
        setattr(renderer, name, _make(name))

    try:
        renderer._send(mob)
    finally:
        for name, fn in stubs.items():
            setattr(renderer, name, fn)
    return tried


def partial_circle(a, b):
    """``Circle`` with the points of the ``[a, b]`` stretch of another circle."""
    part = Circle(radius=0.9)
    part.pointwise_become_partial(Circle(radius=0.9), a, b)
    return part


def is_closed(mob):
    pts = mob.get_points()
    return (abs(pts[0][0] - pts[-1][0]) < 1e-3
            and abs(pts[0][1] - pts[-1][1]) < 1e-3)


# --------------------------------------------------------------------------- #
# guard (no window needed)
# --------------------------------------------------------------------------- #

@pytest.mark.parametrize("a,b", OPEN_SPANS)
def test_guard_rejects_open_arcs(a, b):
    """`_circle_round_radius` must return None for every open stretch.

    Two anchors are always equidistant from their own bbox centre, so before
    the closure check every single-quadrant span returned a radius and the disc
    sender took over.
    """
    part = partial_circle(a, b)
    assert not is_closed(part), "precondition: the span closes on itself"
    assert PrimitiveMixin._circle_round_radius(part) is None, (
        "[%s, %s] left class Circle with an open path (%d anchors) and the "
        "guard still called it round, so _send_circle strokes a full disc "
        "instead of the arc" % (a, b, len(part.get_points()) // 4))


def test_guard_accepts_a_real_circle():
    """Control: the analytic disc must stay in use for a genuine circle."""
    circle = Circle(radius=0.9)
    assert is_closed(circle)
    r = PrimitiveMixin._circle_round_radius(circle)
    assert r is not None and abs(r - 0.9) < 1e-6, (
        "a plain Circle no longer takes the analytic path (r=%r)" % (r,))


# --------------------------------------------------------------------------- #
# dispatch (needs the window)
# --------------------------------------------------------------------------- #

def test_closed_circle_keeps_the_analytic_path(renderer):
    """Control: a plain Circle is still drawn by `_send_circle`."""
    tried = dispatch_routes(renderer, Circle(radius=0.9))
    assert "_send_circle" in tried, (
        "a plain Circle lost the analytic disc path (routes: %s)" % tried)
    assert "_send_vmobject" not in tried, (
        "a plain Circle is being tessellated through the generic path, which "
        "is slower and was not intended (routes: %s)" % tried)


def test_stretched_circle_reaches_generic_renderer(renderer):
    """Control: the ellipse-in-Circle's-clothing case the guard was written for.

    `Circle(radius=0.9).stretch(1.6, 0)` keeps class Circle but its anchors sit
    at 1.44 / 1.201 / 0.9 / ... -- the disc sender would draw a uniform disc of
    radius 1.44 where CE strokes a 2.88x1.8 ellipse.
    """
    ell = Circle(radius=0.9).stretch(1.6, 0)
    assert PrimitiveMixin._circle_round_radius(ell) is None
    tried = dispatch_routes(renderer, ell)
    assert "_send_circle" not in tried, (
        "a stretched Circle was drawn as a uniform disc (routes: %s)" % tried)
    assert "_send_vmobject" in tried, (
        "a stretched Circle reached no renderer (routes: %s)" % tried)


@pytest.mark.parametrize("a,b", [(0.75, 1.0), (0.125, 0.25), (0.3, 0.45)])
def test_open_partial_circle_reaches_generic_renderer(renderer, a, b):
    """The regression: single-quadrant stretches were drawn as full discs.

    Red before the fix: routes == ['_send_circle'] (an 86 px ring instead of a
    122 px quarter arc).  Green after: `_send_vmobject`.
    """
    part = partial_circle(a, b)
    tried = dispatch_routes(renderer, part)
    assert "_send_circle" not in tried, (
        "the [%s, %s] stretch of a Circle was handed to _send_circle, which "
        "strokes a COMPLETE disc from one radius (routes: %s)" % (a, b, tried))
    assert "_send_vmobject" in tried, (
        "the [%s, %s] stretch reached no renderer at all (routes: %s)"
        % (a, b, tried))


def test_multi_quadrant_open_partial_reaches_generic_renderer(renderer):
    """The accidental-equidistance case: 7 anchors that still pass the test.

    `[0, 0.75]` returns 0.9 -- the *right* radius -- so only the closure check
    catches it; without it the whole circle is drawn instead of three quarters.
    """
    part = partial_circle(0.0, 0.75)
    assert len(part.get_points()) // 4 >= 3, "precondition: >=3 anchors"
    assert not is_closed(part), "precondition: the span is open"
    tried = dispatch_routes(renderer, part)
    assert "_send_circle" not in tried, (
        "a 7-anchor open stretch was drawn as a full circle (routes: %s)"
        % tried)
    assert "_send_vmobject" in tried, (
        "a 7-anchor open stretch reached no renderer (routes: %s)" % tried)


def test_circle_that_became_a_square_reaches_generic_renderer(renderer):
    """Closure alone is not enough: a quad's corners are also equidistant.

    `Circle().become(Square())` keeps class Circle, keeps the path CLOSED, and
    its four corners all sit at the same distance from their own bbox centre --
    so closure + "all anchors equidistant" still said "circle" and the disc
    sender drew a circle over a square.  The radius is right; only sampling the
    cubics tells the two apart (a chord midpoint sits at 0.707 r).
    """
    quad = Circle(radius=0.9).become(Square(side_length=1.6))
    assert isinstance(quad, Circle), "precondition: become() kept the class"
    assert is_closed(quad), "precondition: the path is closed"
    assert PrimitiveMixin._circle_round_radius(quad) is None, (
        "a Circle holding square geometry still passed the round test")
    tried = dispatch_routes(renderer, quad)
    assert "_send_circle" not in tried, (
        "a Circle that became a Square was drawn as a disc (routes: %s)" % tried)
    assert "_send_vmobject" in tried, (
        "a Circle that became a Square reached no renderer (routes: %s)" % tried)
