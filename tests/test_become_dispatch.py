"""`become()` swaps the points but not the class -- the class fast paths must notice.

Companion to ``test_quad_dispatch.py`` (Square/Rectangle) and
``test_circle_partial_dispatch.py`` (Circle).  Three more branches assumed
their class's construction geometry without checking that the path still has
it, so a non-animated ``become()`` left them drawing the wrong thing:

    case                     RTM before                     CE        mean|diff|
    Line.become(Circle())    nothing at all                 circle    0.67
    Dot.become(Square())     nothing at all                 square    0.97
    Arrow.become(Circle())   a stray shaft fragment         circle    0.75
    Ellipse.become(Circle()) correct (uses the bbox)       circle    0.03
    Arc.become(Circle())     correct (tessellates points)   circle    0.01

``_send_line`` / ``_send_dashed_line`` / ``_send_arrow`` stroke
``points[0] -> points[-1]`` (plus an Arrow's ``tip``), which is only the
mobject's shape while the path is one straight cubic -- on a closed path the
endpoints coincide, so the line vanished.  ``_send_dot`` strokes a filled disc
from the point box, so a stroke-only Square became nothing at all.

Each case now falls back to ``_send_vmobject``, which tessellates the points
that are actually there.  Measured after the fix: 0.04 / 0.07 / 0.04, i.e. the
usual rasteriser noise.

Run with::

    python -X utf8 -m pytest tests/test_become_dispatch.py -q
"""

import inspect

import pytest

from manim import Arrow, Circle, Dot, Ellipse, Line, Square

import real_time_manim.vulkan_bind as vb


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
    tried, stubs = [], {}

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


CIRCLE = Circle(radius=0.9)


# --------------------------------------------------------------------------- #
# controls: the fast paths must stay in use for the real shapes
# --------------------------------------------------------------------------- #

def test_plain_line_keeps_the_line_path(renderer):
    tried = dispatch_routes(renderer, Line([-2, 0, 0], [2, 0, 0]))
    assert "_send_line" in tried, "a plain Line lost its fast path (%s)" % tried
    assert "_send_vmobject" not in tried, "a plain Line is tessellating (%s)" % tried


def test_plain_dot_keeps_the_dot_path(renderer):
    tried = dispatch_routes(renderer, Dot(radius=0.3))
    assert "_send_dot" in tried, "a plain Dot lost its fast path (%s)" % tried
    assert "_send_vmobject" not in tried, "a plain Dot is tessellating (%s)" % tried


def test_plain_arrow_keeps_the_arrow_path(renderer):
    tried = dispatch_routes(renderer, Arrow([-2, 0, 0], [2, 0, 0]))
    assert "_send_arrow" in tried, "a plain Arrow lost its fast path (%s)" % tried
    assert "_send_vmobject" not in tried, "a plain Arrow is tessellating (%s)" % tried


# --------------------------------------------------------------------------- #
# the regressions
# --------------------------------------------------------------------------- #

def test_line_that_became_a_circle_reaches_generic_renderer(renderer):
    """Red before: routes == ['_send_line'], and the object drew NOTHING.

    `_send_line` strokes points[0] -> points[-1]; on a closed path those are the
    same point, so the line collapsed to zero length (CE draws the circle).
    """
    ln = Line([-2, 0, 0], [2, 0, 0])
    ln.become(CIRCLE.copy())
    assert isinstance(ln, Line), "precondition: become() kept the class"
    assert len(ln.get_points()) != 4, "precondition: the path is no longer one cubic"
    tried = dispatch_routes(renderer, ln)
    assert "_send_line" not in tried, (
        "a Line holding closed-curve points was stroked between its coincident "
        "endpoints, i.e. drawn as nothing (%s)" % tried)
    assert "_send_vmobject" in tried, "the Line reached no renderer (%s)" % tried


def test_dot_that_became_a_square_reaches_generic_renderer(renderer):
    """Red before: routes == ['_send_dot'] and the frame was blank.

    `_send_dot` strokes a filled disc from the point box, but the Square it
    became is stroke-only, so the disc had nothing to fill (CE draws a square).
    """
    dt = Dot(radius=0.3)
    dt.become(Square(side_length=2.0, stroke_width=7))
    assert isinstance(dt, Dot), "precondition: become() kept the class"
    assert not renderer._dot_path_is_round(dt), (
        "the square's points still passed the round test")
    tried = dispatch_routes(renderer, dt)
    assert "_send_dot" not in tried, (
        "a Dot holding square points was drawn as a filled disc, i.e. as "
        "nothing at all (%s)" % tried)
    assert "_send_vmobject" in tried, "the Dot reached no renderer (%s)" % tried


def test_arrow_that_became_a_circle_reaches_generic_renderer(renderer):
    """Red before: routes == ['_send_arrow'], leaving a stray shaft fragment."""
    ar = Arrow([-2, 0, 0], [2, 0, 0])
    ar.become(CIRCLE.copy())
    assert isinstance(ar, Arrow), "precondition: become() kept the class"
    tried = dispatch_routes(renderer, ar)
    assert "_send_arrow" not in tried, (
        "an Arrow holding closed-curve points drew its shaft between the "
        "coincident endpoints plus a stale tip (%s)" % tried)
    assert "_send_vmobject" in tried, "the Arrow reached no renderer (%s)" % tried


def test_curved_line_still_reaches_generic_renderer(renderer):
    """`Line(path_arc=...)` is curved by construction and must tessellate too."""
    ln = Line([-2, 0, 0], [2, 0, 0], path_arc=1.2)
    tried = dispatch_routes(renderer, ln)
    assert "_send_line" not in tried, (
        "a curved Line was stroked as one straight segment (%s)" % tried)
    assert "_send_vmobject" in tried, "the curved Line reached no renderer (%s)" % tried


def test_ellipse_that_became_a_circle_keeps_its_fast_path(renderer):
    """Control: a become()'d Ellipse must stay on a curve fast path.

    ``_send_ellipse`` reads the bbox, so it self-corrects (0.03 vs CE). Since
    the leaf replay (03386e4), an Ellipse whose points ARE a true circle may
    also be recognised by ``_circle_round_radius`` and go straight through
    ``_send_circle`` -- the same picture (Ellipse subclasses Circle in manim,
    and both senders take the radius from the bbox). What must never happen
    is the fall to tessellation.
    """
    el = Ellipse(width=4.0, height=1.2).become(CIRCLE.copy())
    tried = dispatch_routes(renderer, el)
    assert "_send_ellipse" in tried or "_send_circle" in tried, (
        "an Ellipse that became a Circle left both curve fast paths (%s)"
        % tried)
    assert "_send_vmobject" not in tried, (
        "a become()'d Ellipse is tessellating (%s)" % tried)
