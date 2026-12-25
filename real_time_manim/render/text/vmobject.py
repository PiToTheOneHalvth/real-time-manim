"""The bezier-path sender for `VMobject`-shaped geometry.

`_send_vmobject` is the generic stroker/filler every text glyph and every
vector path ends up in; `_mitre_room_filter` trims the mitre overhang
before the points reach native."""

import ctypes
import heapq
import math

import numpy as np

try:
    from mapbox_earcut import triangulate_float32 as _earcut_f32
except Exception:                                  # pragma: no cover - optional at runtime
    _earcut_f32 = None

from real_time_manim.camera_state import get_viewport
from real_time_manim.render.util import (alpha_max, affine_frame_map, get_opacity,
                                         path_center, point_path_bounds,
                                         shaded_fill_rgb,
                                         shaded_fill_gradient,
                                         screen_projector,
                                         store_screen_points)
from real_time_manim.state import get_anim_opacity


_F64 = np.dtype(np.float64)


def _plain_rgba(fill_rows, stroke_rows):
    """True when native can derive this glyph's colours from the raw arrays.

    Anything whose colour comes from somewhere else -- a 3D shaded face, a
    background image, an all-black fill (which manim treats as "unset"), a
    write-stroke synthesis -- must stay on the Python path.
    """
    try:
        if len(fill_rows) < 1 or len(stroke_rows) < 1:
            return False
        f0 = fill_rows[0]
        if f0[0] == 0 and f0[1] == 0 and f0[2] == 0:
            return False
        s0 = stroke_rows[0]
        if s0[0] == 0 and s0[1] == 0 and s0[2] == 0:
            return False
        if f0[3] <= 0.01:
            return False
        return (fill_rows.dtype == np.float64
                and stroke_rows.dtype == np.float64
                and fill_rows.flags.c_contiguous
                and stroke_rows.flags.c_contiguous)
    except Exception:
        return False


def _try_batch_projected(win, mob, pts, a, w, h, parent_offset, rot):
    """Send a plain filled glyph straight from its world points.

    The colour block and the per-point projection below are what a glyph costs,
    and a caption glyph is almost always a flat fill with no outline, no
    rotation, no grow and no baseline shift.  For exactly that shape native does
    the projection (frame scale + origin + the root's offset) and derives the
    colours from the raw rgba rows, so the whole block is skipped.  Anything
    else returns False and takes the full path.
    """
    collect = getattr(win, "_glyph_run_add", None)
    if collect is None or rot != 0.0 or a <= 0.0:
        return False
    d = mob.__dict__
    if d.get("_grow_scale", 1.0) != 1.0 or d.get("_grow_point") is not None:
        return False
    if (d.get("_write_active", False) or "_vulkan_progress_upper" in d
            or float(d.get("_vulkan_progress", 1.0)) < 1.0
            or d.get("_transforming", False)
            or d.get("shade_in_3d", False)
            or d.get("background_image") is not None):
        return False
    fill_rows = d.get("fill_rgbas")
    stroke_rows = d.get("stroke_rgbas")
    if fill_rows is None or stroke_rows is None:
        return False
    if not _plain_rgba(fill_rows, stroke_rows):
        return False
    sw = d.get("stroke_width")
    if isinstance(sw, (int, float)):
        if sw != 0.0:
            return False
    elif win._stroke_width(mob) != 0.0:
        return False
    affine = affine_frame_map(w, h)
    if affine is None:
        return False
    n = (len(pts) // 4) * 4
    if n < 8 or pts.dtype != np.float64 or not pts.flags.c_contiguous:
        return False
    scale, ax, ay = affine
    if parent_offset is None:
        offx = offy = 0.0
    else:
        offx, offy = float(parent_offset[0]), float(parent_offset[1])
    bdy = float(d.get("_baseline_dy", 0.0) or 0.0)
    return bool(collect(pts, n, scale, ax, ay, offx, offy, bdy,
                        fill_rows, stroke_rows, a))


def _flush_glyph_run(win):
    """Emit the collected glyph fills of the root being painted, if any.

    A stub host in the unit tests has no mixer at all; that is not an error,
    it just means the per-glyph calls are used.
    """
    flush = getattr(win, "_glyph_run_end", None)
    if flush is not None:
        flush()


def _black_fill_is_real(mob):
    """True when an all-zero ``fill_rgbas`` really IS the mobject's colour.

    A ``VMobject`` whose fill colour was never set keeps ``fill_rgbas`` at
    zeros, which is indistinguishable from a deliberate black fill -- so both
    senders resolve the ambiguity with ``get_color()``.  ``BackgroundRectangle``
    (what ``add_background_rectangle`` installs) is the counter-example: black
    IS its colour (``BackgroundRectangle.set_style`` hard-codes
    ``fill_color=BLACK``, and the caller's ``opacity`` rides ``fill_opacity``),
    while ``get_color()`` returns the colour of the mobject it BACKS.  The
    fallback therefore repainted every label's black backing plate with the
    label's own colour: wiki ``02-Mobject通用/05-样式与颜色``
    "lable应为黑底" -- RTM drew the plate behind "READABLE" as
    (223,238,217) white-ish where CE has (32,47,23), i.e. the black 0.75
    plate over the coloured bars.
    """
    try:
        from manim import BackgroundRectangle
        if isinstance(mob, BackgroundRectangle):
            return True
    except Exception:                          # pragma: no cover - no manim
        pass
    return False

_MITRE_SMALL = 128


def _mitre_room_filter_small(pts, half_w):
    """Scalar repair for short paths (the pre-vectorisation algorithm).

    A glyph, a quad or a small circle has a few dozen joins at most, so the
    numpy setup below costs more than the scan itself.  Used by
    :func:`_mitre_room_filter` below the ``_MITRE_SMALL`` cutoff; the result is
    exactly the same as the vectorised version.

    The scan is incremental: the repair drops one vertex per turn, and after a
    removal only the corners around it (and, on a closed ring, the two next to
    the seam) can change, so it resumes there instead of from index 0.  A
    Surface's sampled strokes hit this hundreds of times per frame (46 ms/frame
    at 9,800 cells); the rescan made it quadratic in the contour length.
    """
    if len(pts) < 3:
        return pts
    pts = list(pts)
    closed = (abs(pts[0][0] - pts[-1][0]) < 1e-3 and
              abs(pts[0][1] - pts[-1][1]) < 1e-3)
    if closed:
        pts = pts[:-1]
    m = len(pts)
    if m < 3:
        return pts + ([pts[0]] if closed else [])

    def room_at(i):
        if not closed and (i == 0 or i == m - 1):
            return 0.0
        ip = (i - 1) % m
        iN = (i + 1) % m
        ax = pts[i][0] - pts[ip][0]
        ay = pts[i][1] - pts[ip][1]
        bx = pts[iN][0] - pts[i][0]
        by = pts[iN][1] - pts[i][1]
        la = math.hypot(ax, ay)
        lb = math.hypot(bx, by)
        if la < 1e-9 or lb < 1e-9:
            return 0.0
        c = (ax * bx + ay * by) / (la * lb)
        if c < -0.875:
            return 0.0
        return half_w * math.sqrt(max(0.0, (1.0 - c) / (1.0 + c)))

    rooms = [room_at(i) for i in range(m)]
    turns = 0
    start = 0
    while turns < 64 and m > 3:
        turns += 1
        did = False
        last = m if closed else m - 1
        i = start
        while i < last:
            j = (i + 1) % m
            need = rooms[i] + rooms[j]
            if need <= 0.0:
                i += 1
                continue
            dx = pts[j][0] - pts[i][0]
            dy = pts[j][1] - pts[i][1]
            if math.hypot(dx, dy) >= need:
                i += 1
                continue
            if not (closed or i > 0):
                drop = j
            elif not (closed or j < m - 1):
                drop = i
            else:
                drop = j if rooms[j] < rooms[i] else i
            pts.pop(drop)
            rooms.pop(drop)
            m -= 1
            if m >= 3:
                for k in (drop - 1, drop, drop + 1):
                    if closed:
                        rooms[k % m] = room_at(k % m)
                    elif 0 <= k < m:
                        rooms[k] = room_at(k)
            # Corners before the pop are still fine; only the repaired ring
            # seam forces a restart from the top.
            if closed and (drop <= 1 or drop >= m - 1):
                start = 0
            else:
                start = max(0, drop - 2)
            did = True
            break
        if not did:
            break
    if closed and m >= 2:
        pts.append(pts[0])
    return pts


def _mitre_room_filter(pts, half_w):
    """Drop the vertices that leave a corner's mitre cut without room.

    native ends every strip quad on the shared cut line of its joint
    (draw_line.c, `JointCutCorners`), which needs axial room
    ``half_w * tan(deflection / 2)`` on BOTH runs of the corner.  A run
    shorter than the two cuts it has to hold makes the quad bow-tie, and
    the guard reverts the whole segment to plain perpendicular caps --
    the corner loses its point.  The bezier sampler in `_send_vmobject`
    leaves ~3 px runs, so a sharp corner (the Intersection cusp in
    BooleanOperations deflects ~74 deg: 0.75 * half_w, i.e. 2.25 px at
    half_w=3 against 2.35 px runs) already sits on that edge, and a
    slightly sharper tip renders blunt where CE mitres to a point.

    Merge the too-short runs into their neighbours until every corner has
    its room.  The runs being merged are ~3 px chords of a smooth outline,
    so the merged chord deviates from the curve by well under 0.1 px --
    far below one screen pixel -- while the corner keeps its mitre.

    ``pts`` is a list of (x, y) screen-space points; a closed outline
    (first == last) is treated cyclically and re-closed on return.
    """
    if len(pts) < _MITRE_SMALL:
        return _mitre_room_filter_small(
            pts.tolist() if isinstance(pts, np.ndarray) else pts, half_w)
    if len(pts) < 3:
        return pts
    # `_submit_flat_stroke` already has the path as an (n, 2) array.  Keep it
    # in numpy end to end: converting it to a list of row views and back cost
    # ~10 ms/frame on an 8000-point 3D path, more than the repair itself.
    array_in = isinstance(pts, np.ndarray)
    if array_in:
        xy = np.asarray(pts, dtype=np.float64)
        closed = (len(xy) >= 3 and
                  abs(xy[0, 0] - xy[-1, 0]) < 1e-3 and
                  abs(xy[0, 1] - xy[-1, 1]) < 1e-3)
        if closed:
            xy = xy[:-1]
        m = len(xy)
        if m < 3:
            return pts if not closed else np.vstack([xy, xy[:1]])
    else:
        pts = list(pts)
        closed = (abs(pts[0][0] - pts[-1][0]) < 1e-3 and
                  abs(pts[0][1] - pts[-1][1]) < 1e-3)
        if closed:
            pts = pts[:-1]
        m = len(pts)
        if m < 3:
            return pts + ([pts[0]] if closed else [])
        xy = np.asarray(pts, dtype=np.float64)
    n = len(xy)
    idx_next = np.arange(1, n + 1, dtype=np.int64)
    idx_prev = np.arange(-1, n - 1, dtype=np.int64)
    if closed:
        idx_next[-1] = 0
        idx_prev[0] = n - 1
    else:
        idx_next[-1] = -1

    def _room(i):
        """Axial mitre room the corner at vertex i demands of its runs."""
        if i < 0:
            return 0.0
        if not closed and (i == 0 or i == n - 1):
            return 0.0                    # open end: plain cap, no room
        ip = int(idx_prev[i])
        iN = int(idx_next[i])
        if ip < 0 or iN < 0:
            return 0.0
        ax = xy[i, 0] - xy[ip, 0]
        ay = xy[i, 1] - xy[ip, 1]
        bx = xy[iN, 0] - xy[i, 0]
        by = xy[iN, 1] - xy[i, 1]
        la = math.hypot(ax, ay)
        lb = math.hypot(bx, by)
        if la < 1e-9 or lb < 1e-9:
            return 0.0
        c = (ax * bx + ay * by) / (la * lb)
        if c < -0.875:
            # Past ~151 deg native shares a plain cap line instead of a
            # mitre (its own documented fallback); no room is demanded.
            return 0.0
        return half_w * math.sqrt(max(0.0, (1.0 - c) / (1.0 + c)))

    ip_safe = np.where(idx_prev >= 0, idx_prev, 0)
    iN_safe = np.where(idx_next >= 0, idx_next, 0)
    ax = xy[:, 0] - xy[ip_safe, 0]
    ay = xy[:, 1] - xy[ip_safe, 1]
    bx = xy[iN_safe, 0] - xy[:, 0]
    by = xy[iN_safe, 1] - xy[:, 1]
    la = np.hypot(ax, ay)
    lb = np.hypot(bx, by)
    cosang = np.zeros(n, dtype=np.float64)
    valid = (la > 1e-9) & (lb > 1e-9)
    cosang[valid] = ((ax[valid] * bx[valid] + ay[valid] * by[valid]) /
                     (la[valid] * lb[valid]))
    room = np.zeros(n, dtype=np.float64)
    mask = valid & (cosang > -0.875)
    room[mask] = half_w * np.sqrt(
        np.maximum(0.0, (1.0 - cosang[mask]) / (1.0 + cosang[mask])))
    if not closed:
        room[0] = 0.0
        room[-1] = 0.0

    run = np.hypot(xy[iN_safe, 0] - xy[:, 0], xy[iN_safe, 1] - xy[:, 1])
    need = room + room[iN_safe]
    bad = (idx_next >= 0) & (need > 0.0) & (run < need)
    if not np.any(bad):
        if array_in:
            return pts
        return pts + ([pts[0]] if closed else [])

    alive = np.ones(n, dtype=bool)
    heap = [int(i) for i in np.flatnonzero(bad)]
    heapq.heapify(heap)

    turns = 0
    while heap and turns < 64 and m > 3:
        i = heapq.heappop(heap)
        if not alive[i]:
            continue
        j = int(idx_next[i])
        if j < 0:
            continue
        need = room[i] + room[j]
        if need <= 0.0:
            continue
        if math.hypot(xy[j, 0] - xy[i, 0], xy[j, 1] - xy[i, 1]) >= need:
            continue
        # Run (i, j) is too short for its two cuts: merge it into the
        # neighbouring run whose own corner demands less, i.e. delete the
        # vertex between the two runs -- never an open end.
        if not closed and i == 0:
            drop = j
        elif not closed and j == n - 1:
            drop = i
        else:
            # Delete the FLATTER of the two endpoints -- the vertex whose own
            # corner demands less room.  Choosing by run length alone deleted
            # the sharp corner itself whenever the run beyond it happened to
            # be the shorter one, replacing a mitre-able 66 deg chart peak
            # with a 5 px chamfer.
            drop = j if room[j] < room[i] else i
        p = int(idx_prev[drop])
        q = int(idx_next[drop])
        idx_next[p] = q
        idx_prev[q] = p
        alive[drop] = False
        m -= 1
        turns += 1
        room[p] = _room(p)
        room[q] = _room(q)
        # Only these three edges changed: (prev(p), p) needs room[p],
        # (p, q) is new, (q, next(q)) needs room[q].
        heapq.heappush(heap, p)
        pp = int(idx_prev[p])
        if pp >= 0:
            heapq.heappush(heap, pp)
        heapq.heappush(heap, q)

    if np.all(alive):
        if array_in:
            return pts
        if closed and len(pts) >= 2:
            pts.append(pts[0])
        return pts

    head = 0
    if closed:
        while not alive[head]:
            head += 1
    order = []
    i = head
    while True:
        order.append(i)
        i = int(idx_next[i])
        if i < 0 or i == head:
            break
    if array_in:
        out = xy[order]
        if closed:
            out = np.vstack([out, out[:1]])
        return out
    pts = [(float(xy[i, 0]), float(xy[i, 1])) for i in order]
    if closed and len(pts) >= 2:
        pts.append(pts[0])
    return pts


# Stroke sampling threshold (screen pixels).  A cubic whose two handles sit
# this close to its chord is indistinguishable from a straight segment and
# emits its two endpoints; any curvature above it uses the length-aware sample
# count.  The test must be a *distance*, not `cpoly - chord`: arc length is
# quadratic in sagitta, so a 0.5 px length difference hides a ~2.5 px bow.
# Crossing a length threshold popped the outline from chord to curve in one
# frame (human-check 139, the Square warped by exp in 02b-更多函数驱动).
STROKE_SAMPLE_STEP_PX = 3.0
STROKE_STRAIGHT_PX = 0.05


def _cubic_stroke_samples(p0x, p0y, p1x, p1y, p2x, p2y, p3x, p3y):
    """Length-aware sample count for one cubic stroke segment."""
    dx = p3x - p0x
    dy = p3y - p0y
    chord = math.hypot(dx, dy)
    if chord > 1e-9:
        off1 = abs(dx * (p0y - p1y) - (p0x - p1x) * dy) / chord
        off2 = abs(dx * (p0y - p2y) - (p0x - p2x) * dy) / chord
    else:
        off1 = math.hypot(p1x - p0x, p1y - p0y)
        off2 = math.hypot(p2x - p0x, p2y - p0y)
    if max(off1, off2) <= STROKE_STRAIGHT_PX:
        return 1
    cpoly = (math.hypot(p1x - p0x, p1y - p0y)
             + math.hypot(p2x - p1x, p2y - p1y)
             + math.hypot(p3x - p2x, p3y - p2y))
    est = (cpoly + chord) * 0.5
    # Short curves (glyph outlines, small arcs) need finer sampling: a 3 px
    # chord step is visibly faceted on a 60-70 px tall letter (AnimatedBoundary
    # "So shiny!"), while long paths keep the cheaper coarse step.
    step = 1.0 if est < 80.0 else STROKE_SAMPLE_STEP_PX
    return int(max(8.0, min(256.0, math.ceil(est / step))))


def _emit_gradient_stroke(dll, pts, px, alpha, axis, c0, c1):
    """Stroke a polyline whose stroke colour ramps along the mobject's gradient axis.

    Native line strips take one flat RGB triple, while Cairo applies a
    LinearGradient paint to fill *and* stroke.  With sheen (set_sheen) the
    stroke gradient is the same ramp as the fill, so a flat-colour stroke adds
    a visible dark rim (RTM) where CE's border blends into the fill.  Split each
    contour edge into short butt-ended exact-width segments (constant colour
    over a stretch where the ramp does not change) and cap every corner with a
    gradient-coloured disc of the same radius.
    """
    if not pts or len(pts) < 2:
        return
    p1x, p1y, p2x, p2y = axis
    gdx = p2x - p1x
    gdy = p2y - p1y
    glen2 = gdx * gdx + gdy * gdy
    if glen2 <= 1e-9:
        return
    c0 = np.asarray(c0, dtype=float) * 255.0
    c1 = np.asarray(c1, dtype=float) * 255.0

    def _col(x, y):
        t = ((x - p1x) * gdx + (y - p1y) * gdy) / glen2
        if t < 0.0:
            t = 0.0
        elif t > 1.0:
            t = 1.0
        return tuple(int(round(float(c0[k] + (c1[k] - c0[k]) * t)))
                     for k in range(3))

    alpha = float(alpha)
    if alpha <= 0.0:
        return
    exact = getattr(dll, 'AddLineStripF', None)
    width = max(0.01, float(px))
    half = width * 0.5

    def _seg(a, b, col):
        coords = (ctypes.c_float * 4)(float(a[0]), float(a[1]),
                                      float(b[0]), float(b[1]))
        alphas = (ctypes.c_float * 2)(alpha, alpha)
        if exact is not None:
            exact(coords, alphas, 2, width, col[0], col[1], col[2], 1.0)
        else:
            dll.AddLineStrip(coords, None, 2, max(1, int(round(width))),
                             col[0], col[1], col[2], alpha)

    closed = (len(pts) >= 3
              and abs(pts[0][0] - pts[-1][0]) < 1e-4
              and abs(pts[0][1] - pts[-1][1]) < 1e-4)
    n = len(pts)
    for i in range(n - 1):
        ax, ay = float(pts[i][0]), float(pts[i][1])
        bx, by = float(pts[i + 1][0]), float(pts[i + 1][1])
        if abs(ax - bx) < 1e-6 and abs(ay - by) < 1e-6:
            continue
        ca = _col(ax, ay)
        cb = _col(bx, by)
        length = math.hypot(bx - ax, by - ay)
        # A stretch of constant colour (perpendicular to the ramp axis) is one
        # strip; across the ramp split about every 4 px so the piecewise
        # constant colour stays visually smooth.
        if ca == cb or length <= 4.0:
            _seg((ax, ay), (bx, by), ca)
        else:
            steps = max(2, int(math.ceil(length / 4.0)))
            for k in range(steps):
                t0 = k / steps
                t1 = (k + 1) / steps
                sx0 = ax + (bx - ax) * t0
                sy0 = ay + (by - ay) * t0
                sx1 = ax + (bx - ax) * t1
                sy1 = ay + (by - ay) * t1
                tm = (t0 + t1) * 0.5
                col = _col(ax + (bx - ax) * tm, ay + (by - ay) * tm)
                _seg((sx0, sy0), (sx1, sy1), col)
    if closed and exact is not None:
        for i in range(n - 1):
            x, y = float(pts[i][0]), float(pts[i][1])
            col = _col(x, y)
            dll.AddCircle(x, y, half, col[0], col[1], col[2],
                          0, 0, 0, 0.0, 1.0, alpha)


def _submit_flat_stroke(self, flat, n, progress_lower, progress_upper,
                        stroke_w, stroke_alpha, stroke_point_alpha,
                        stroke_width_alpha, sri, sgi, sbi):
    """Submit a full, all-straight cubic path as a few numpy-backed strips.

    Dense ``set_points_as_corners`` paths are thousands of collinear cubics.
    The general walk below samples each one, appends Python tuples and then
    copies every point into a ctypes array.  When every cubic is flat and the
    path is fully revealed, its polyline is exactly the sequence of cubic
    endpoints, so one vector pass produces the same geometry.
    """
    seg_count = n // 4
    if seg_count < 256 or progress_lower > 1e-9 or progress_upper < 1.0 - 1e-9:
        # The vector setup is per-mobject, not per-point: a five-point quad
        # cost ~140 us in numpy while the scalar walk below draws it in a
        # fraction of that.  Only dense flat paths take the array path.
        return False
    arr = np.ctypeslib.as_array(flat).reshape(-1, 3)[:seg_count * 4]
    p0 = arr[0::4, :2].astype(np.float64)
    p1 = arr[1::4, :2].astype(np.float64)
    p2 = arr[2::4, :2].astype(np.float64)
    p3 = arr[3::4, :2].astype(np.float64)
    dx = p3[:, 0] - p0[:, 0]
    dy = p3[:, 1] - p0[:, 1]
    chord = np.linalg.norm(p3 - p0, axis=1)
    safe = np.maximum(chord, 1e-9)
    off1 = np.abs(dx * (p0[:, 1] - p1[:, 1])
                  - (p0[:, 0] - p1[:, 0]) * dy) / safe
    off2 = np.abs(dx * (p0[:, 1] - p2[:, 1])
                  - (p0[:, 0] - p2[:, 0]) * dy) / safe
    zero = chord <= 1e-9
    if np.any(zero):
        off1 = np.where(zero, np.hypot(p1[:, 0] - p0[:, 0],
                                      p1[:, 1] - p0[:, 1]), off1)
        off2 = np.where(zero, np.hypot(p2[:, 0] - p0[:, 0],
                                      p2[:, 1] - p0[:, 1]), off2)
    if not np.all(np.maximum(off1, off2) <= STROKE_STRAIGHT_PX):
        return False

    # A new run starts wherever one cubic's end anchor is not the next
    # cubic's start anchor, matching manim's `consider_points_equals_2d`
    # (tolerance 1e-6 in manim units = ~1.4e-4 px at 1080p).  The old
    # sqrt(40) px (~6.3 px) threshold bridged *disconnected* contours that
    # happened to be close together: `plot_implicit_curve` returns single-point
    # boundary curves near y = +/- y_max, and bridging them turned a row of
    # zero-length subpaths (which Cairo strokes as nothing) into visible
    # teal dashes at the top/bottom of the circle (human-check 287,
    # 05b-曲线标注与辅助线-implicit).
    jumps = np.linalg.norm(p0[1:] - p3[:-1], axis=1) > 0.01
    starts = np.r_[0, np.flatnonzero(jumps) + 1]
    ends = np.r_[np.flatnonzero(jumps) + 1, seg_count]
    half_w = int(stroke_w) * 0.5 + 0.5
    alpha = min(1.0, stroke_alpha * stroke_point_alpha * stroke_width_alpha)
    for start, end in zip(starts, ends):
        run = np.empty((end - start + 1, 2), dtype=np.float64)
        run[0] = p0[start]
        run[1:] = p3[start:end]
        keep = np.ones(len(run), dtype=bool)
        keep[1:] = np.any(run[1:] != run[:-1], axis=1)
        run = run[keep]
        run = _mitre_room_filter(run, half_w)
        if len(run) < 2:
            continue
        coords = np.ascontiguousarray(run, dtype=np.float32)
        alphas = np.full(len(coords), alpha, dtype=np.float32)
        # ctypes arrays (not a temporary numpy pointer): the DLL copies during
        # the call, but call recorders in tests keep the argument alive and may
        # read it after `_send` returns.  `from_buffer_copy` copies in C;
        # splatting every float through `(c_float * n)(*values)` unpacked the
        # whole path in Python once per frame.
        coords_ct = (ctypes.c_float * coords.size).from_buffer_copy(coords)
        alphas_ct = (ctypes.c_float * len(alphas)).from_buffer_copy(alphas)
        self.dll.AddLineStrip(
            coords_ct, alphas_ct,
            len(coords), int(stroke_w), sri, sgi, sbi, 1.0)
    return True


def _cut_cubics_at(flat, n, progress):
    """Truncate a bezier control-point array to the first ``progress`` of it.

    ``flat`` is the stride-3 screen-space array ``_send_vmobject`` builds and
    hands to native ``AddBezierPath``: four control points per cubic, the
    groups NOT overlapping (the layout native reads at ``draw_bezier.c:79-85``
    and the stroke walk indexes with ``si * 4``).

    native's ``tessellate_fill`` (``draw_bezier.c:268-282``) samples EVERY
    cubic and never reads ``bp->progress``, so a filled shape arriving mid-
    ``Create`` painted its WHOLE fill on the first frame while only the
    outline swept -- measured at 90-100 % of the finished ink on frame one
    against ManimCE's 0 %.  Cutting the ARRAY instead makes the fill follow
    the pen: the trailing cubic is split with De Casteljau at the exact
    parameter, so the cut lands mid-segment just as the stroke window does (a
    Circle's cubic is 45 degrees of arc, so a whole-segment cut would
    staircase again -- the very bug the stroke walk was fixed for).

    Returns ``(cut_flat, cut_n)``.  ``cut_n`` can drop below native's
    ``num_points < 8`` floor for a short prefix; the caller skips the
    submission then, which is correct -- a wedge shorter than two cubics has
    no area worth drawing, and manim's own Create has already cut the points
    in that case anyway.
    """
    seg_count = n // 4
    if seg_count < 1 or progress <= 0.0:
        return flat, 0
    if progress >= 1.0:
        return flat, n
    target = seg_count * progress
    vis_end = int(math.floor(target))
    t_end = target - vis_end
    if t_end <= 1e-9:
        # An exact boundary cuts at the END of the previous cubic, not the
        # start of this one (progress 0 would otherwise draw a dot).
        vis_end -= 1
        t_end = 1.0
    if vis_end < 0:
        return flat, 0
    keep = vis_end + 1
    # NO `keep >= seg_count` shortcut here.  `progress < 1.0` already bounds
    # `target` below `seg_count`, so `vis_end <= seg_count - 1` and the 12
    # floats read below always sit inside the array -- but bailing out to the
    # whole path for `keep == seg_count` (i.e. every progress in
    # [7/8, 1.0) on an 8-cubic Circle) drew the COMPLETE fill for the last
    # eighth of the animation.  Measured on Create(Arc().set_fill): RTM
    # tracked CE within 2 % for 33 frames, then stepped +2485 px in one frame
    # against CE's +417.
    # De Casteljau: splitting (p0..p3) at t yields the first half
    # (p0, a, d, f) -- an exact reparameterisation, not an approximation.
    b = vis_end * 4 * 3
    p0x, p0y = flat[b], flat[b + 1]
    p1x, p1y = flat[b + 3], flat[b + 4]
    p2x, p2y = flat[b + 6], flat[b + 7]
    p3x, p3y = flat[b + 9], flat[b + 10]
    t = t_end
    ax = p0x + (p1x - p0x) * t
    ay = p0y + (p1y - p0y) * t
    bx = p1x + (p2x - p1x) * t
    by = p1y + (p2y - p1y) * t
    cx = p2x + (p3x - p2x) * t
    cy = p2y + (p3y - p2y) * t
    dx = ax + (bx - ax) * t
    dy = ay + (by - ay) * t
    ex = bx + (cx - bx) * t
    ey = by + (cy - by) * t
    fx = dx + (ex - dx) * t
    fy = dy + (ey - dy) * t
    cut = list(flat[:b])
    cut.extend((p0x, p0y, 0.0, ax, ay, 0.0, dx, dy, 0.0, fx, fy, 0.0))
    if keep < 2:
        # native refuses a path shorter than two cubics (`num_points < 8`),
        # and the fallback would be the WHOLE array -- the pop again.  Pad
        # with a degenerate cubic sitting on the cut point instead: every
        # control point is the same pixel, so it adds no area (the scanline
        # skips its zero-length edges) and its winding term is zero, but the
        # path clears the floor and the wedge can start as small as the pen
        # likes instead of jumping from nothing to a full 45-degree slice.
        cut.extend((fx, fy, 0.0, fx, fy, 0.0, fx, fy, 0.0, fx, fy, 0.0))
        keep = 2
    return cut, keep * 4


#: Cache key on a Text root for pre-triangulated, translation-only glyph fills.
_TEXT_TRI_KEY = "_rtm_text_tri_cache"
_TEXT_TRI_ATOL = 1e-6
_TEXT_TRI_FLAT_TOL = 0.3
_TEXT_TRI_MIN_SAMPLES = 4
_TEXT_TRI_MAX_SAMPLES = 32


def _tri_point_in_ring(px, py, ring):
    """Ray-casting containment test for one ring (first vertex of another)."""
    x = ring[:, 0].astype(np.float64, copy=False)
    y = ring[:, 1].astype(np.float64, copy=False)
    x2 = np.roll(x, -1)
    y2 = np.roll(y, -1)
    cond = (y > py) != (y2 > py)
    with np.errstate(divide="ignore", invalid="ignore"):
        xints = x + (py - y) * (x2 - x) / (y2 - y)
    return bool(np.count_nonzero(cond & (px < xints)) & 1)


def _tri_earcut_group(rings, ends):
    """Triangulate one outer ring plus its holes, returning (N, 3, 2)."""
    if ends is None:
        v_flat = np.ascontiguousarray(rings, dtype=np.float32)
        ends_arr = np.asarray([len(v_flat)], dtype=np.uint32)
    else:
        v_flat = np.ascontiguousarray(np.vstack(rings), dtype=np.float32)
        ends_arr = np.asarray(ends, dtype=np.uint32)
    try:
        idx = _earcut_f32(v_flat, ends_arr)
    except Exception:
        return None
    if len(idx) == 0:
        return np.zeros((0, 2), dtype=np.float32)
    return v_flat[idx]


def _triangulate_glyph_rings(rings):
    """Triangulate flattened glyph contours.

    mapbox-earcut takes one outer contour followed by its holes, while a
    glyph's contours can arrive in any order and include disjoint pieces (the
    dot and stem of ``i``).  Group each even-depth contour with its direct
    children and triangulate the groups separately.
    """
    nr = len(rings)
    if nr == 0:
        return None
    if nr == 1:
        return _tri_earcut_group(rings[0], None)
    areas = []
    bboxes = []
    for r in rings:
        x = r[:, 0].astype(np.float64, copy=False)
        y = r[:, 1].astype(np.float64, copy=False)
        areas.append(0.5 * float(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1))))
        bboxes.append((float(x.min()), float(y.min()),
                       float(x.max()), float(y.max())))
    abss = [abs(a) for a in areas]
    parents = [-1] * nr
    for i in range(nr):
        px = float(rings[i][0, 0])
        py = float(rings[i][0, 1])
        best = -1
        best_area = float("inf")
        for j in range(nr):
            if i == j or abss[j] <= abss[i] + 1e-9:
                continue
            x0, y0, x1, y1 = bboxes[j]
            if px < x0 or px > x1 or py < y0 or py > y1:
                continue
            if _tri_point_in_ring(px, py, rings[j]):
                if abss[j] < best_area:
                    best_area = abss[j]
                    best = j
        parents[i] = best
    depths = [0] * nr
    for i in range(nr):
        d = 0
        p = parents[i]
        while p != -1:
            d += 1
            p = parents[p]
        depths[i] = d
    out = []
    for i in range(nr):
        if depths[i] & 1:
            continue
        group = [rings[i]]
        for j in range(nr):
            if parents[j] == i and depths[j] == depths[i] + 1:
                group.append(rings[j])
        if len(group) == 1:
            tris = _tri_earcut_group(group[0], None)
        else:
            ends = list(np.cumsum([len(g) for g in group]))
            tris = _tri_earcut_group(group, ends)
        if tris is None:
            return None
        if len(tris):
            out.append(tris)
    if not out:
        return np.zeros((0, 2), dtype=np.float32)
    return np.concatenate(out, axis=0)


def _flatten_glyph_rings(pts, n, sc, ax, ay, offx, offy, bdy):
    """Project one glyph's cubics to screen pixels and flatten them to rings."""
    arr = pts if len(pts) == n else pts[:n]
    sx = (ax + (arr[:, 0] + offx) * sc).astype(np.float32).astype(np.float64)
    sy = (ay - (arr[:, 1] + offy + bdy) * sc).astype(np.float32).astype(np.float64)
    segx = sx.reshape(-1, 4)
    segy = sy.reshape(-1, 4)
    ns_seg = segx.shape[0]
    if ns_seg == 0:
        return []
    # Same subpath split as AddBezierPath: a gap > sqrt(40) px between the end
    # of one cubic and the start of the next begins a new contour.
    if ns_seg > 1:
        gx = segx[:-1, 3] - segx[1:, 0]
        gy = segy[:-1, 3] - segy[1:, 0]
        cuts = np.flatnonzero(gx * gx + gy * gy > 40.0) + 1
    else:
        cuts = np.empty(0, dtype=np.intp)
    starts = [0] + [int(c) for c in cuts] + [ns_seg]

    # Adaptive sample count per cubic, using the native flatness metric.
    dx = segx[:, 3] - segx[:, 0]
    dy = segy[:, 3] - segy[:, 0]
    ln = np.hypot(dx, dy)
    with np.errstate(divide="ignore", invalid="ignore"):
        d1 = np.abs(dx * (segy[:, 0] - segy[:, 1])
                    - (segx[:, 0] - segx[:, 1]) * dy) / ln
        d2 = np.abs(dx * (segy[:, 0] - segy[:, 2])
                    - (segx[:, 0] - segx[:, 2]) * dy) / ln
    small = ln < 1e-6
    if np.any(small):
        d1 = np.where(small, np.hypot(segx[:, 1] - segx[:, 0],
                                      segy[:, 1] - segy[:, 0]), d1)
        d2 = np.where(small, np.hypot(segx[:, 2] - segx[:, 0],
                                      segy[:, 2] - segy[:, 0]), d2)
    flat = np.maximum(d1, d2)
    flat = np.nan_to_num(flat, nan=0.0, posinf=0.0)
    counts = np.ceil(np.sqrt(3.0 * flat / (4.0 * _TEXT_TRI_FLAT_TOL)))
    counts = np.clip(counts, _TEXT_TRI_MIN_SAMPLES, _TEXT_TRI_MAX_SAMPLES)
    counts = counts.astype(np.intp)

    rings = []
    for si in range(len(starts) - 1):
        s0, s1 = starts[si], starts[si + 1]
        parts = []
        for j in range(s0, s1):
            nsub = int(counts[j])
            t = np.arange(nsub + 1, dtype=np.float64) / nsub
            u = 1.0 - t
            x = (u * u * u * segx[j, 0] + 3.0 * u * u * t * segx[j, 1]
                 + 3.0 * u * t * t * segx[j, 2] + t * t * t * segx[j, 3])
            y = (u * u * u * segy[j, 0] + 3.0 * u * u * t * segy[j, 1]
                 + 3.0 * u * t * t * segy[j, 2] + t * t * t * segy[j, 3])
            if (j > s0 and segx[j, 0] == segx[j - 1, 3]
                    and segy[j, 0] == segy[j - 1, 3]):
                x = x[1:]
                y = y[1:]
            parts.append(np.column_stack((x, y)))
        if not parts:
            continue
        poly = np.vstack(parts)
        if len(poly) > 1 and (abs(poly[-1, 0] - poly[0, 0]) < 1e-4
                              and abs(poly[-1, 1] - poly[0, 1]) < 1e-4):
            poly = poly[:-1]
        if len(poly) >= 3:
            ring = poly.astype(np.float32)
            # Drop consecutive duplicate vertices (zero-length edges).
            if len(ring) > 1:
                keep = np.ones(len(ring), dtype=bool)
                diff = np.any(ring[1:] != ring[:-1], axis=1)
                keep[1:] = diff
                if not keep.all():
                    ring = ring[keep]
            if len(ring) >= 3:
                rings.append(ring)
    return rings


def _text_glyph_tri_style(gd, sub, win):
    """Validate one glyph for the triangle fast path; return fill rgba or None."""
    if (gd.get("_grow_scale", 1.0) != 1.0
            or gd.get("_grow_point") is not None
            or gd.get("_write_active", False)
            or "_vulkan_progress_upper" in gd
            or float(gd.get("_vulkan_progress", 1.0)) < 1.0
            or gd.get("_transforming", False)
            or gd.get("shade_in_3d", False)
            or gd.get("background_image") is not None):
        return None
    if float(gd.get("_rtm_anim_opacity", 1.0)) != 1.0:
        return None
    fill_rows = gd["fill_rgbas"]
    stroke_rows = gd["stroke_rgbas"]
    if not len(fill_rows) or not len(stroke_rows):
        return None
    if fill_rows.dtype is not _F64 or stroke_rows.dtype is not _F64:
        return None
    if not fill_rows.flags.c_contiguous or not stroke_rows.flags.c_contiguous:
        return None
    fvals = fill_rows[0].tolist()
    fr, fg, fb, fa = fvals[0], fvals[1], fvals[2], fvals[3]
    if (fr == 0 and fg == 0 and fb == 0) or fa <= 0.01:
        return None
    svals = stroke_rows[0].tolist()
    sr, sg, sb = svals[0], svals[1], svals[2]
    if sr == 0 and sg == 0 and sb == 0:
        return None
    nf = len(fill_rows)
    if nf != 1:
        if fill_rows.ndim != 2 or fill_rows.shape[1] < 4:
            return None
        fr_ = fg_ = fb_ = 0.0
        fa_ = 0.0
        for k in range(nf):
            row = fill_rows[k]
            fr_ += float(row[0])
            fg_ += float(row[1])
            fb_ += float(row[2])
            if float(row[3]) > fa_:
                fa_ = float(row[3])
        fr, fg, fb, fa = fr_ / nf, fg_ / nf, fb_ / nf, fa_
    sw = gd["stroke_width"]
    if sw is not None:
        if isinstance(sw, (int, float)):
            if sw != 0.0:
                return None
        elif win._stroke_width(sub) != 0.0:
            return None
    elif win._stroke_width(sub) != 0.0:
        return None
    return (fr, fg, fb, fa)


def _glyph_points_n(gd):
    pts = gd["points"]
    if (pts.dtype is not _F64 or not pts.flags.c_contiguous
            or pts.ndim != 2 or pts.shape[1] != 3):
        return None, None, 0
    lp = len(pts)
    n = (lp // 4) * 4
    if n < 8:
        return None, None, 0
    if n > 4096:
        n = 4096
    arr = pts if lp == n else pts[:n]
    return pts, arr, n


def _build_text_tri_cache(win, mob, subs, w, h, parent_offset, bdy,
                          scale, ax, ay, offx, offy):
    if _earcut_f32 is None:
        return None
    sc = float(np.float32(scale))
    ox = float(np.float32(ax))
    oy = float(np.float32(ay))
    ox0 = float(np.float32(offx))
    oy0 = float(np.float32(offy))
    by0 = float(np.float32(bdy))
    base_list = []
    counts = []
    styles = []
    vert_parts = []
    for sub in subs:
        gd = sub.__dict__
        color = _text_glyph_tri_style(gd, sub, win)
        if color is None:
            return None
        _, arr, n = _glyph_points_n(gd)
        if arr is None:
            return None
        base_list.append(arr.copy())
        counts.append(n)
        styles.append(color)
        rings = _flatten_glyph_rings(arr, n, sc, ox, oy, ox0, oy0, by0)
        tris = _triangulate_glyph_rings(rings) if rings else None
        if tris is None:
            return None
        if len(tris):
            fr, fg, fb, fa = color
            if fa > 1.0:
                fa = 1.0
            elif fa < 0.0:
                fa = 0.0
            fri = int(np.rint(fr * 255.0))
            fgi = int(np.rint(fg * 255.0))
            fbi = int(np.rint(fb * 255.0))
            rr = float(np.float32(np.float32(fri) / np.float32(255.0)))
            rg = float(np.float32(np.float32(fgi) / np.float32(255.0)))
            rb = float(np.float32(np.float32(fbi) / np.float32(255.0)))
            ra = float(np.float32(fa))
            v = np.empty((len(tris), 6), dtype=np.float32)
            v[:, 0:2] = tris.astype(np.float32, copy=False)
            v[:, 2] = rr
            v[:, 3] = rg
            v[:, 4] = rb
            v[:, 5] = ra
            vert_parts.append(v)
    if not vert_parts:
        return None
    verts = np.ascontiguousarray(np.concatenate(vert_parts, axis=0),
                                 dtype=np.float32)
    base_pts = np.concatenate(base_list, axis=0)
    nsub = len(subs)
    ptrs = (ctypes.c_void_p * nsub)()
    return {
        "subs": tuple(subs),
        "base_pts": base_pts,
        "base_c": base_pts.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
        "ptrs": ptrs,
        "ptrs_view": ctypes.cast(
            ptrs, ctypes.POINTER(ctypes.POINTER(ctypes.c_double))),
        "counts_c": (ctypes.c_int * nsub)(*counts),
        "delta": (ctypes.c_double * 2)(),
        "counts": tuple(counts),
        "styles": tuple(styles),
        "sc": sc, "ax": ox, "ay": oy,
        "offx": ox0, "offy": oy0, "bdy": by0,
        "verts": verts,
        "addr": int(verts.ctypes.data),
        "nverts": int(verts.shape[0]),
    }


def _try_text_tri_fast(win, mob, subs, a, w, h, parent_offset, bdy,
                       scale, ax, ay, offx, offy, tri_fn):
    """Emit cached glyph triangles when the root only translates.

    The cache stores screen-space triangles built on the first eligible frame.
    Each later frame validates that the same glyph objects still carry the same
    styles and only a common world translation, then submits the cached batch
    with the screen-space offset in one native call.  Anything else returns
    False so the regular per-glyph path handles it.
    """
    if _earcut_f32 is None:
        return False
    check_fn = getattr(win, "_check_paint_triangles", None)
    sc = float(np.float32(scale))
    ox = float(np.float32(ax))
    oy = float(np.float32(ay))
    ox0 = float(np.float32(offx))
    oy0 = float(np.float32(offy))
    by0 = float(np.float32(bdy))

    cache = mob.__dict__.get(_TEXT_TRI_KEY)
    if cache is None:
        cache = _build_text_tri_cache(win, mob, subs, w, h, parent_offset,
                                      bdy, scale, ax, ay, offx, offy)
        if cache is None:
            return False
        mob.__dict__[_TEXT_TRI_KEY] = cache
        dwx = 0.0
        dwy = 0.0
    else:
        if cache["sc"] != sc or cache["ax"] != ox or cache["ay"] != oy:
            return False
        cached_subs = cache["subs"]
        if len(cached_subs) != len(subs):
            return False
        counts = cache["counts"]
        styles = cache["styles"]
        base_pts = cache["base_pts"]
        ptrs = cache["ptrs"]
        cur_list = []
        add_cur = cur_list.append
        f64 = _F64
        for i, sub in enumerate(subs):
            if sub is not cached_subs[i]:
                return False
            gd = sub.__dict__
            if (gd.get("_grow_scale", 1.0) != 1.0
                    or gd.get("_grow_point") is not None
                    or gd.get("_write_active", False)
                    or "_vulkan_progress_upper" in gd
                    or float(gd.get("_vulkan_progress", 1.0)) < 1.0
                    or gd.get("_transforming", False)
                    or gd.get("shade_in_3d", False)
                    or gd.get("background_image") is not None
                    or float(gd.get("_rtm_anim_opacity", 1.0)) != 1.0):
                return False
            fill_rows = gd["fill_rgbas"]
            stroke_rows = gd["stroke_rgbas"]
            if (not len(fill_rows) or not len(stroke_rows)
                    or fill_rows.dtype is not f64
                    or stroke_rows.dtype is not f64
                    or not fill_rows.flags.c_contiguous
                    or not stroke_rows.flags.c_contiguous):
                return False
            col = styles[i]
            if len(fill_rows) == 1:
                row = fill_rows[0]
                if (float(row[0]) != col[0] or float(row[1]) != col[1]
                        or float(row[2]) != col[2] or float(row[3]) != col[3]):
                    return False
            else:
                if fill_rows.ndim != 2 or fill_rows.shape[1] < 4:
                    return False
                fr = fg = fb = fa = 0.0
                for k in range(len(fill_rows)):
                    row = fill_rows[k]
                    fr += float(row[0])
                    fg += float(row[1])
                    fb += float(row[2])
                    if float(row[3]) > fa:
                        fa = float(row[3])
                nf = len(fill_rows)
                if (fr / nf != col[0] or fg / nf != col[1]
                        or fb / nf != col[2] or fa != col[3]):
                    return False
            srow = stroke_rows[0]
            if (float(srow[0]) == 0.0 and float(srow[1]) == 0.0
                    and float(srow[2]) == 0.0):
                return False
            sw = gd["stroke_width"]
            if sw is not None:
                if isinstance(sw, (int, float)):
                    if sw != 0.0:
                        return False
                elif win._stroke_width(sub) != 0.0:
                    return False
            elif win._stroke_width(sub) != 0.0:
                return False
            pts = gd["points"]
            if (pts.dtype is not f64 or not pts.flags.c_contiguous
                    or pts.ndim != 2 or pts.shape[1] != 3):
                return False
            lp = len(pts)
            n = (lp // 4) * 4
            if n < 8:
                return False
            if n > 4096:
                n = 4096
            if n != counts[i]:
                return False
            ptrs[i] = int(pts.ctypes.data)
            if check_fn is None:
                add_cur(pts if lp == n else pts[:n])
        if check_fn is not None:
            delta_out = cache["delta"]
            if not check_fn(len(subs), cache["ptrs_view"], cache["counts_c"],
                            cache["base_c"], _TEXT_TRI_ATOL, delta_out):
                return False
            dwx = float(delta_out[0])
            dwy = float(delta_out[1])
        else:
            if len(cur_list) == 1:
                cur = cur_list[0] - base_pts
            else:
                cur = np.concatenate(cur_list, axis=0)
                np.subtract(cur, base_pts, out=cur)
            delta = cur[0]
            if not np.allclose(cur, delta, rtol=0.0, atol=_TEXT_TRI_ATOL):
                return False
            dwx = float(delta[0])
            dwy = float(delta[1])

    # Translation in world coordinates plus any change in the parent offset or
    # baseline, mapped to the cached screen-space vertices.
    sdx = (dwx + (ox0 - cache["offx"])) * cache["sc"]
    sdy = -(dwy + (oy0 - cache["offy"]) + (by0 - cache["bdy"])) * cache["sc"]
    tri_fn(cache["nverts"], cache["addr"], float(sdx), float(sdy), float(a))
    # Native keeps the vertex pointer until replay later in this sync; hold
    # the cache (and its numpy buffer) alive until the next sync starts.
    keep = win.__dict__.get("_tri_keepalive")
    if keep is None:
        win.__dict__["_tri_keepalive"] = [cache]
    else:
        keep.append(cache)
    return True


class VMobjectMixin:


    def _small_path_chords(self, flat, n):
        """Straight runs to stroke for a path carrying fewer than 8 points.

        ``flat`` is screen-space control points as x,y,z triples.  A VMobject
        stores its path as runs of four control points per cubic -- or
        ``1 + 3k`` when it was built curve by curve -- so a FOUR-point path is
        ONE cubic segment, not a polygon.  Chords straight between the raw
        control points are only right when the segment really is straight:
        ``ArcsAndCurves``' ``CubicBezier(-1L, -0.4L+0.9U, 0.4R-0.9U, 1R)`` has
        4 points and was stroked as the 36 x 108 px triangle through its
        handles while CE draws the 27 x 31 px curve (report R10-1; probe
        bezier_probe.py, three AddLine exactly along p0->p1->p2->p3).

        Curved segments are sampled with the same length-aware rule the
        8-plus-point path uses (STROKE_SAMPLE_STEP_PX, 8..256 samples), so
        both branches agree on where a cubic lies; a segment whose handles sit
        on its chord (STROKE_STRAIGHT_PX) stays one chord, which keeps a
        straight glyph or Line costing a single primitive instead of `samples`.
        """
        stride = None
        n_seg = 0
        if n % 4 == 0:
            stride, n_seg = 4, n // 4
        elif (n - 1) % 3 == 0:
            stride, n_seg = 3, (n - 1) // 3
        if stride is None:
            # Not a cubic layout (5 or 6 anchors): the raw points ARE the path.
            return [(flat[i * 3], flat[i * 3 + 1],
                     flat[(i + 1) * 3], flat[(i + 1) * 3 + 1])
                    for i in range(n - 1)]
        runs = []
        for si in range(n_seg):
            idx = si * stride
            if idx + 3 >= n:
                break
            p0x, p0y = flat[idx * 3], flat[idx * 3 + 1]
            p1x, p1y = flat[(idx + 1) * 3], flat[(idx + 1) * 3 + 1]
            p2x, p2y = flat[(idx + 2) * 3], flat[(idx + 2) * 3 + 1]
            p3x, p3y = flat[(idx + 3) * 3], flat[(idx + 3) * 3 + 1]
            samples = _cubic_stroke_samples(p0x, p0y, p1x, p1y,
                                            p2x, p2y, p3x, p3y)
            if samples == 1:
                seg = [(p0x, p0y), (p3x, p3y)]
            else:
                seg = []
                for s in range(samples + 1):
                    t = s / samples
                    u = 1.0 - t
                    seg.append((u * u * u * p0x + 3 * u * u * t * p1x
                                + 3 * u * t * t * p2x + t * t * t * p3x,
                                u * u * u * p0y + 3 * u * u * t * p1y
                                + 3 * u * t * t * p2y + t * t * t * p3y))
            # Stitch onto the previous run only when the anchor really is the
            # same point; a `1 + 3k` path shares it, a run of independent
            # 4-point segments does not and must not get a chord between them.
            if runs and (abs(runs[-1][-1][0] - seg[0][0]) < 1e-6
                         and abs(runs[-1][-1][1] - seg[0][1]) < 1e-6):
                runs[-1].extend(seg[1:])
            else:
                runs.append(seg)
        chords = []
        for run in runs:
            for i in range(len(run) - 1):
                chords.append((run[i][0], run[i][1],
                               run[i + 1][0], run[i + 1][1]))
        return chords

    def _send_text_glyphs_fast(self, mob, a, w, h, parent_offset=None,
                               bdy=0.0):
        """Collect a plain Text root's glyph fills into packed arrays.

        Plain Text (no Write/Transform/grow/rotation state) is by far the most
        common text path, and the per-glyph `_send_vmobject` ->
        `_cached_vmobject_leaf` -> `_try_batch_projected` call chain cost ~6
        ms/frame on a 10-Text scene (208 glyphs/frame) for what is a handful of
        checks and an append.  This method mirrors those checks with plain
        dict reads, precomputes the frame affine map once per Text root, and
        builds the contiguous arrays AddBezierRunPacked takes directly (colors
        are resolved in the same order as the old native loop).  If any glyph
        is not a plain filled path it returns False without touching the run,
        so the caller falls back to the general per-glyph path.
        """
        run = self.__dict__.get("_glyph_run")
        if run is None or self.dll is not getattr(self, "_native_dll", None):
            return False
        if getattr(self, "_add_bezier_run_packed", None) is None:
            return False
        subs = getattr(mob, "submobjects", None)
        if not subs or len(run) != 0 or len(subs) > self._GLYPH_RUN_MAX:
            return False
        fast_list = self.__dict__.get("_glyph_run_fast")
        if fast_list:
            total = sum(int(pack[1].shape[0]) for pack in fast_list)
            if total + len(subs) > self._GLYPH_RUN_MAX:
                return False
        d = mob.__dict__
        if d.get("_grow_scale") is not None or d.get("_grow_point") is not None:
            return False
        if a <= 0.0:
            return False
        # `_send_vmobject` flushes a pending Surface face run before it paints a
        # different mobject; keep that order when bypassing that call.
        flush_face = getattr(self, "_face_run_flush", None)
        if flush_face is not None and self.__dict__.get("_face_run"):
            flush_face()
        affine = affine_frame_map(w, h)
        if affine is None:
            return False
        scale, ax, ay = affine
        if parent_offset is None:
            offx = offy = 0.0
        else:
            offx = float(parent_offset[0])
            offy = float(parent_offset[1])
        tri_fn = getattr(self, "_add_paint_triangles", None)
        if tri_fn is not None and not self.__dict__.get("_glyph_run_fast"):
            try:
                if _try_text_tri_fast(self, mob, subs, a, w, h,
                                      parent_offset, bdy, scale, ax, ay,
                                      offx, offy, tri_fn):
                    return True
            except Exception:
                pass
        pts_list = []
        counts_list = []
        fill_list = []
        stroke_list = []
        alpha_list = []
        add_pts = pts_list.append
        add_count = counts_list.append
        add_fill = fill_list.append
        add_stroke = stroke_list.append
        add_alpha = alpha_list.append
        f64 = _F64
        try:
            for sub in subs:
                gd = sub.__dict__
                # `set_anim_opacity` mirrors its value onto the instance dict;
                # a missing key means the default 1.0, so read it directly
                # instead of a per-glyph function call + weak-registry miss.
                sub_a = a * float(gd.get("_rtm_anim_opacity", 1.0))
                if sub_a <= 0.0:
                    continue
                if (gd.get("_grow_scale", 1.0) != 1.0
                        or gd.get("_grow_point") is not None
                        or gd.get("_write_active", False)
                        or "_vulkan_progress_upper" in gd
                        or float(gd.get("_vulkan_progress", 1.0)) < 1.0
                        or gd.get("_transforming", False)
                        or gd.get("shade_in_3d", False)
                        or gd.get("background_image") is not None):
                    return False
                fill_rows = gd["fill_rgbas"]
                stroke_rows = gd["stroke_rgbas"]
                if not len(fill_rows) or not len(stroke_rows):
                    return False
                if fill_rows.dtype is not f64 or stroke_rows.dtype is not f64:
                    if (fill_rows.dtype != f64
                            or stroke_rows.dtype != f64):
                        return False
                if (not fill_rows.flags.c_contiguous
                        or not stroke_rows.flags.c_contiguous):
                    return False
                fvals = fill_rows[0].tolist()
                fr, fg, fb, fa = fvals[0], fvals[1], fvals[2], fvals[3]
                if (fr == 0 and fg == 0 and fb == 0) or fa <= 0.01:
                    return False
                svals = stroke_rows[0].tolist()
                sr, sg, sb = svals[0], svals[1], svals[2]
                if sr == 0 and sg == 0 and sb == 0:
                    return False
                nf = len(fill_rows)
                if nf == 1:
                    add_fill((fr, fg, fb, fa))
                else:
                    if fill_rows.ndim != 2 or fill_rows.shape[1] < 4:
                        return False
                    fr_ = fg_ = fb_ = 0.0
                    fa_ = 0.0
                    for k in range(nf):
                        row = fill_rows[k]
                        fr_ += float(row[0])
                        fg_ += float(row[1])
                        fb_ += float(row[2])
                        if float(row[3]) > fa_:
                            fa_ = float(row[3])
                    add_fill((fr_ / nf, fg_ / nf, fb_ / nf, fa_))
                add_stroke((sr, sg, sb))
                sw = gd["stroke_width"]
                if sw is not None:
                    if isinstance(sw, (int, float)):
                        if sw != 0.0:
                            return False
                    elif self._stroke_width(sub) != 0.0:
                        return False
                elif self._stroke_width(sub) != 0.0:
                    return False
                pts = gd["points"]
                if (pts.dtype != f64 or not pts.flags.c_contiguous
                        or pts.ndim != 2 or pts.shape[1] != 3):
                    return False
                lp = len(pts)
                n = (lp // 4) * 4
                if n < 8:
                    return False
                if n > 4096:
                    n = 4096
                add_pts(pts if lp == n else pts[:n])
                add_count(n)
                add_alpha(sub_a)
        except Exception:
            return False
        if not pts_list:
            return False
        if len(pts_list) == 1:
            pts_arr = np.ascontiguousarray(pts_list[0], dtype=np.float64)
        else:
            pts_arr = np.concatenate(pts_list, axis=0)
        counts_arr = np.asarray(counts_list, dtype=np.int32)
        fill_arr = np.asarray(fill_list, dtype=np.float64).reshape(-1, 4)
        stroke_arr = np.asarray(stroke_list, dtype=np.float64).reshape(-1, 3)
        alpha_arr = np.asarray(alpha_list, dtype=np.float32)
        pack = (pts_arr, counts_arr, fill_arr, stroke_arr,
                alpha_arr, scale, ax, ay, offx, offy, float(bdy))
        fast_list = self.__dict__.get("_glyph_run_fast")
        if fast_list is None:
            self.__dict__["_glyph_run_fast"] = [pack]
        else:
            fast_list.append(pack)
        return True

    def _send_vmobject(self, mob, a, w, h, parent_offset=None, rot=0.0, is_text=False, exact_width=False):
        # A pending Surface face run must go out before this (different)
        # mobject, or it would paint on top of it.  The run sender itself never
        # calls back in here, so this cannot recurse into the flush.
        run = getattr(self, '_face_run_flush', None)
        if run is not None and self.__dict__.get('_face_run'):
            run()
        try:
            # `points` directly: `get_points` is synthesised by Mobject's
            # compatibility __getattr__ (with a deprecation warning) and this
            # runs once per leaf per frame.
            pts = mob.points
        except Exception:
            try:
                pts = mob.get_points()
            except Exception:
                return

        if len(pts) == 0 and hasattr(mob, 'submobjects') and mob.submobjects:
            # Propagate _grow_scale/_grow_point to submobjects so animations
            # like Indicate that set them on a VGroup/Text parent correctly
            # scale individual child pieces.
            pg_gs = getattr(mob, '_grow_scale', None)
            pg_gp = getattr(mob, '_grow_point', None)
            if (parent_offset is None and rot == 0.0 and not is_text
                    and pg_gs is None and pg_gp is None
                    and len(mob.submobjects) >= 4):
                try:
                    if all(self._batch_dash_ok(s)
                           for s in mob.submobjects):
                        self._send_dash_batch(mob.submobjects, a)
                        return
                except Exception:
                    pass
            for sub in mob.submobjects:
                need_gs = pg_gs is not None and not hasattr(sub, '_grow_scale')
                need_gp = pg_gp is not None and not hasattr(sub, '_grow_point')
                if need_gs:
                    sub._grow_scale = pg_gs
                if need_gp:
                    sub._grow_point = pg_gp
                self._send_vmobject(sub, a, w, h, parent_offset, rot, is_text=is_text)
                if need_gs:
                    del sub._grow_scale
                if need_gp:
                    del sub._grow_point
            return

        from manim.animation.changing import TracedPath
        is_polyline = isinstance(mob, TracedPath)

        if is_polyline and len(pts) >= 2:
            about = getattr(mob, '_rotation_about_point', None)
            if about is not None:
                cx, cy = float(about[0]), float(about[1])
            else:
                cx, cy, _ = path_center(mob)
            sr, sg, sb, sa = 1, 1, 1, 1
            try:
                srgbas = mob.get_stroke_rgbas()
                if len(srgbas) > 0:
                    sr, sg, sb, sa = float(srgbas[0][0]), float(srgbas[0][1]), float(srgbas[0][2]), float(srgbas[0][3])
            except Exception:
                sr, sg, sb = 1, 1, 1
                sa = 1.0
            so = get_opacity(mob, 'stroke', 1.0)
            sw_manim = 2.0
            try:
                raw = mob.get_stroke_width()
                if isinstance(raw, (int, float)):
                    sw_manim = float(raw)
                elif hasattr(raw, '__len__') and len(raw) > 0:
                    sw_manim = float(raw[0])
            except Exception:
                pass
            if sw_manim <= 0:
                # CE's `Camera.apply_stroke` returns immediately when the width
                # is 0, so a zero-width TracedPath leaves no trace at all.  The
                # `max(1, ...)` below used to paint a 1 px line instead (same
                # "0 means unset" trap as ThreeDCamera's frame-center Point).
                return
            # manim units -> pixels uses the *visible* frame height, the same
            # rule as `ShapeMixin._stroke_width`; `h / 8.0` pinned the outline
            # to the default frame under a zooming camera.
            sw = max(1, int(round(sw_manim * 0.01 * (h / self._visible_frame_height()))))

            raw_pts = []
            cos_a = math.cos(rot)
            sin_a = math.sin(rot)
            grow_scale = getattr(mob, '_grow_scale', 1.0)
            grow_pt = getattr(mob, '_grow_point', None)
            for i in range(len(pts)):
                px, py = float(pts[i][0]), float(pts[i][1])
                if grow_scale != 1.0 and grow_pt is not None:
                    px = grow_pt[0] + (px - grow_pt[0]) * grow_scale
                    py = grow_pt[1] + (py - grow_pt[1]) * grow_scale
                dx, dy = px - cx, py - cy
                rx = dx * cos_a - dy * sin_a + cx
                ry = dx * sin_a + dy * cos_a + cy
                raw_pts.append((rx, ry))

            so_attr = getattr(mob, 'stroke_opacity', 1.0)
            if isinstance(so_attr, (list, tuple)) and len(so_attr) == 2:
                # Straight alpha (vulkan_init.c:633): the colour stays full
                # strength and every bit of opacity rides the per-vertex alpha.
                # Baking `a` into the colour AND multiplying it into alphas
                # below squared it, so FadeOut(TracedPath) darkened the trace
                # towards black instead of fading it out.
                sri = round(sr * 255)
                sgi = round(sg * 255)
                sbi = round(sb * 255)
                so_start, so_end = float(so_attr[0]), float(so_attr[1])
                so_arr = []
                n_raw = len(raw_pts)
                for i in range(n_raw):
                    t = i / max(1, n_raw - 1)
                    so_arr.append(so_start + (so_end - so_start) * t)
            else:
                sri = round(sr * 255)
                sgi = round(sg * 255)
                sbi = round(sb * 255)
                so_arr = None

            if len(raw_pts) >= 2:
                smooth_pts = [raw_pts[0]]
                smooth_so = [so_arr[0]] if so_arr else None
                for i in range(len(raw_pts) - 1):
                    x0, y0 = raw_pts[i]
                    x1, y1 = raw_pts[i + 1]
                    dist = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
                    steps = max(1, int(dist / 0.15))
                    for j in range(1, steps + 1):
                        t = j / steps
                        smooth_pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
                        if smooth_so is not None:
                            so0 = so_arr[i]
                            so1 = so_arr[i + 1]
                            smooth_so.append(so0 + (so1 - so0) * t)
                raw_pts = smooth_pts
                so_arr = smooth_so

            coords = (ctypes.c_float * (len(raw_pts) * 2))()
            _project = screen_projector(w, h)
            for i in range(len(raw_pts)):
                x0, y0 = raw_pts[i]
                if parent_offset is not None:
                    x0 += parent_offset[0]; y0 += parent_offset[1]
                sx, sy = _project(x0, y0)
                coords[i * 2] = sx
                coords[i * 2 + 1] = sy

            alphas = (ctypes.c_float * len(raw_pts))()
            if so_arr is not None:
                for i in range(len(raw_pts)):
                    alphas[i] = max(0.0, min(1.0, so_arr[i] * a))
            else:
                for i in range(len(raw_pts)):
                    # `sa` used to live in the colour (see above); it belongs
                    # here, multiplied in exactly once alongside the animation.
                    alphas[i] = max(0.0, min(1.0, sa * a))
            self.dll.AddLineStrip(coords, alphas, len(raw_pts), sw, sri, sgi, sbi, 1.0)
            return
        else:
            if len(pts) < 2:
                return
            if (len(pts) >= 8
                    and _try_batch_projected(self, mob, pts, a, w, h,
                                             parent_offset, rot)):
                return
            if len(pts) < 4:
                sr, sg, sb = 1, 1, 1
                try:
                    srgbas = mob.get_stroke_rgbas()
                    if len(srgbas) > 0:
                        sr, sg, sb = float(srgbas[0][0]), float(srgbas[0][1]), float(srgbas[0][2])
                except Exception:
                    pass
                sr, sg, sb = self._stroke_rgb_with_background(mob, sr, sg, sb)
                sw = self._stroke_width(mob)
                sri = int(sr * 255 * a)
                sgi = int(sg * 255 * a)
                sbi = int(sb * 255 * a)
                _project = screen_projector(w, h)
                for i in range(len(pts) - 1):
                    px0, py0 = float(pts[i][0]), float(pts[i][1])
                    px1, py1 = float(pts[i+1][0]), float(pts[i+1][1])
                    if parent_offset is not None:
                        px0 += parent_offset[0]; py0 += parent_offset[1]
                        px1 += parent_offset[0]; py1 += parent_offset[1]
                    sx0, sy0 = _project(px0, py0)
                    sx1, sy1 = _project(px1, py1)
                    self._emit_stroke(sx0, sy0, sx1, sy1, sw, sri, sgi, sbi, a)
                return
            if rot == 0.0:
                # No rotation: the block below is the identity, so the
                # expensive `path_center` (family walk + numpy bounds) has
                # nothing to contribute.  Static leaves are the overwhelming
                # majority in dense scenes.
                cx = cy = 0.0
                cos_a, sin_a = 1.0, 0.0
            else:
                cx, cy, _ = path_center(mob)
                cos_a = math.cos(rot)
                sin_a = math.sin(rot)
            # Preallocated rather than a Python list: this loop ran once per
            # point and appended three floats each time (measured 1.05M appends
            # per 150 frames of a three-Text scene).  The consumers only index
            # it, so a ctypes array is both the destination and the result.
            flat = (ctypes.c_float * (len(pts) * 3))()
            _ch = mob.__dict__
            grow_scale = _ch.get('_grow_scale', 1.0)
            grow_pt = _ch.get('_grow_point')
            # Approach-A baseline shift, set on text characters at draw time so
            # a descender-heavy word is lowered onto its shared baseline without
            # ever mutating the mobject's points (no positional jitter).
            b_dy = float(_ch.get('_baseline_dy', 0.0) or 0.0)
            affine = affine_frame_map(w, h)
            if affine is not None:
                # No camera viewport: the whole conversion is affine.  A dense
                # path gets one numpy pass, but for a quad/glyph-sized path the
                # ~10 small-array temporaries cost more than the points
                # themselves -- use the scalar equivalent below 64 points.
                # Always the numpy path: on this build a glyph-sized path
                # (30-60 points) is faster vectorised than through the scalar
                # loop the comment below recommends -- measured on the `text`
                # bench, 8.0-8.1 -> 7.7 ms/frame with the arithmetic identical
                # (the numpy branch does the same operations in the same order,
                # in double precision, so the coordinates are bit-identical).
                if len(pts) <= 0:
                    s_frame, ax, ay = affine
                    for pi in range(len(pts)):
                        p = pts[pi]
                        px = float(p[0])
                        py = float(p[1])
                        if grow_scale != 1.0 and grow_pt is not None:
                            px = grow_pt[0] + (px - grow_pt[0]) * grow_scale
                            py = grow_pt[1] + (py - grow_pt[1]) * grow_scale
                        if rot != 0.0:
                            dx = px - cx
                            dy = py - cy
                            px = dx * cos_a - dy * sin_a + cx
                            py = dx * sin_a + dy * cos_a + cy
                        if parent_offset is not None:
                            px = px + parent_offset[0]
                            py = py + parent_offset[1]
                        py = py + b_dy
                        flat[pi * 3] = ax + px * s_frame
                        flat[pi * 3 + 1] = ay - py * s_frame
                        flat[pi * 3 + 2] = 0.0
                else:
                    # Same operations in the same order, all in double
                    # precision, so the coordinates are bit-identical.
                    pts_arr = np.asarray(pts, dtype=np.float64)
                    px = pts_arr[:, 0]
                    py = pts_arr[:, 1]
                    if grow_scale != 1.0 and grow_pt is not None:
                        px = grow_pt[0] + (px - grow_pt[0]) * grow_scale
                        py = grow_pt[1] + (py - grow_pt[1]) * grow_scale
                    dx = px - cx
                    dy = py - cy
                    px = dx * cos_a - dy * sin_a + cx
                    py = dx * sin_a + dy * cos_a + cy
                    if parent_offset is not None:
                        px = px + parent_offset[0]
                        py = py + parent_offset[1]
                    py = py + b_dy
                    store_screen_points(flat, px, py, affine[0], affine[1],
                                        affine[2])
            else:
                # A camera viewport (MovingCamera / 3D) maps each point itself.
                # Vectorise the common case: a 50k-point path under a 3D
                # camera otherwise makes 50k Python calls per frame.
                _vp = get_viewport()
                if _vp is not None and hasattr(_vp, "project_points"):
                    pts_arr = np.asarray(pts, dtype=np.float64)
                    px = pts_arr[:, 0].copy()
                    py = pts_arr[:, 1].copy()
                    if pts_arr.shape[1] > 2:
                        pz = pts_arr[:, 2]
                    else:
                        pz = np.zeros(len(px), dtype=np.float64)
                    if grow_scale != 1.0 and grow_pt is not None:
                        px = grow_pt[0] + (px - grow_pt[0]) * grow_scale
                        py = grow_pt[1] + (py - grow_pt[1]) * grow_scale
                    dx = px - cx
                    dy = py - cy
                    px = dx * cos_a - dy * sin_a + cx
                    py = dx * sin_a + dy * cos_a + cy
                    if parent_offset is not None:
                        px = px + parent_offset[0]
                        py = py + parent_offset[1]
                    py = py + b_dy
                    sx, sy = _vp.project_points(px, py, pz, w, h)
                    view = np.frombuffer(flat, dtype=np.float32).reshape(-1, 3)
                    view[:len(px), 0] = sx
                    view[:len(px), 1] = sy
                    view[:len(px), 2] = 0.0
                else:
                    _project = screen_projector(w, h)
                    for pi, p in enumerate(pts):
                        px, py = p[0], p[1]
                        pz = float(p[2]) if len(p) > 2 else 0.0
                        if grow_scale != 1.0 and grow_pt is not None:
                            px = grow_pt[0] + (px - grow_pt[0]) * grow_scale
                            py = grow_pt[1] + (py - grow_pt[1]) * grow_scale
                        dx, dy = px - cx, py - cy
                        px = dx * cos_a - dy * sin_a + cx
                        py = dx * sin_a + dy * cos_a + cy
                        if parent_offset is not None:
                            px += parent_offset[0]
                            py += parent_offset[1]
                        py += b_dy
                        # z must reach the viewport: a ThreeDCamera rotates the
                        # point before the screen mapping, so dropping it flattens
                        # every 3D VMobject (a Surface collapsed into thin stray
                        # strips).  native AddBezierPath reads stride-3 points but
                        # only x,y, so the third slot stays 0 here.
                        sx, sy = _project(px, py, pz)
                        flat[pi * 3] = sx
                        flat[pi * 3 + 1] = sy
                        flat[pi * 3 + 2] = 0.0

        n = len(flat) // 3
        # Anything emitted below that is not a collected glyph fill must go
        # AFTER the glyphs already parked for this root -- otherwise a small
        # glyph's polygon (or an outline) would be pushed in front of the
        # earlier batched fills and the layering would change.
        if n < 8:
            _flush_glyph_run(self)
        if n < 8:
            # Fill: render as a convex polygon when the mobject has fill opacity
            fo = 0.0
            try:
                frgbas = mob.get_fill_rgbas()
                if len(frgbas) > 0:
                    fo = float(frgbas[0][3])
            except Exception:
                fo = get_opacity(mob, 'fill', 0.0)
            if fo > 0.01 and n >= 3:
                fr, fg, fb = 0, 0, 0
                try:
                    frgbas = mob.get_fill_rgbas()
                    if len(frgbas) > 0:
                        fr = float(frgbas[0][0])
                        fg = float(frgbas[0][1])
                        fb = float(frgbas[0][2])
                except Exception:
                    pass
                if fr == 0 and fg == 0 and fb == 0 and not _black_fill_is_real(mob):
                    try:
                        c = mob.get_color()
                        fr, fg, fb = float(c[0]), float(c[1]), float(c[2])
                    except Exception:
                        fr, fg, fb = 1.0, 1.0, 1.0
                fri = round(fr * 255)
                fgi = round(fg * 255)
                fbi = round(fb * 255)
                fill_alpha = min(1.0, fo * a)
                fverts = (ctypes.c_float * (n * 2))()
                for i in range(n):
                    fverts[i * 2] = flat[i * 3]
                    fverts[i * 2 + 1] = flat[i * 3 + 1]
                self.dll.AddPolygon(
                    flat[0], flat[1], fri, fgi, fbi, fri, fgi, fbi, 0,
                    n, fverts, 1.0, fill_alpha, 1,
                )
            if n >= 2:
                sr, sg, sb = 1, 1, 1
                try:
                    srgbas = mob.get_stroke_rgbas()
                    if len(srgbas) > 0:
                        sr, sg, sb = float(srgbas[0][0]), float(srgbas[0][1]), float(srgbas[0][2])
                except Exception:
                    pass
                # A VectorField line keeps its stroke rgba WHITE and carries a
                # background image instead -- the same short-path tint the
                # n >= 8 branch applies (see _stroke_rgb_with_background).
                # Stream lines that happen to be ONE cubic segment (4 anchors,
                # n == 4) land here and came out white against CE's red.
                sr, sg, sb = self._stroke_rgb_with_background(mob, sr, sg, sb)
                # `a` is RTM's own animation registry (`state.py`), which
                # manim's FadeIn never writes -- a fade travels through
                # stroke_rgbas instead (report R10-3).  This branch used `a`
                # alone, so ArcsAndCurves' 4-point CubicBezier -- one cubic
                # segment, i.e. exactly this path -- was stroked at full
                # brightness on frame 0 of FadeIn(top) and never ramped, while
                # CE is empty for 5 frames and only then fades in (report
                # R10-4).  The >=8 branch already uses
                # `stroke_alpha = min(1, so * a)`; do the same here, and skip
                # the stroke when none of it is visible.
                try:
                    so = alpha_max(mob.stroke_rgbas)
                except Exception:
                    so = get_opacity(mob, 'stroke', 1.0)
                stroke_alpha = min(1.0, so * a)
                sw = self._stroke_width(mob)
                sri = int(round(sr * 255))
                sgi = int(round(sg * 255))
                sbi = int(round(sb * 255))
                # `_small_path_chords`, not raw points: below 8 points the
                # path may still be a cubic (4 points = ONE segment), and
                # chords through its handles drew the control hull instead of
                # the curve (report R10-1).  Emit each connected run as ONE
                # exact-width strip: `_emit_stroke` (native AddLine) squares
                # off both ends by half a stroke width, which made the first
                # frames of Create(Arc) a solid square block and elongated
                # every short stroke.
                if stroke_alpha > 0.004:
                    run_pts = []
                    prev_end = None
                    for x0, y0, x1, y1 in self._small_path_chords(flat, n):
                        if (prev_end is not None
                                and (abs(x0 - prev_end[0]) > 1e-4
                                     or abs(y0 - prev_end[1]) > 1e-4)):
                            if len(run_pts) >= 2:
                                self._emit_stroke_strip(
                                    [c for pt in run_pts for c in pt],
                                    sw, sri, sgi, sbi, stroke_alpha)
                            run_pts = []
                        if not run_pts or (abs(run_pts[-1][0] - x0) > 1e-4
                                           or abs(run_pts[-1][1] - y0) > 1e-4):
                            run_pts.append((x0, y0))
                        run_pts.append((x1, y1))
                        prev_end = (x1, y1)
                    if len(run_pts) >= 2:
                        self._emit_stroke_strip(
                            [c for pt in run_pts for c in pt],
                            sw, sri, sgi, sbi, stroke_alpha)
            return

        fr, fg, fb, fa = 0, 0, 0, 0
        _fa_measured = False
        try:
            frgbas = mob.get_fill_rgbas()
            if len(frgbas) > 0:
                _fa_measured = True
                if len(frgbas) == 1:
                    # Flat fill (the overwhelming majority): no list/sums.
                    _s0 = frgbas[0]
                    fr = float(_s0[0])
                    fg = float(_s0[1])
                    fb = float(_s0[2])
                    fa = float(_s0[3])
                else:
                    # manim keeps a *gradient* fill as several stops -- e.g.
                    # `set_sheen(0.4, RIGHT)` leaves [dim, bright].  Reading only
                    # stop 0 painted every gradient/sheen fill at its darkest stop
                    # (~25% dim): measured on VobjectManagerPathOperations the same
                    # region read '.' (52-78) in RTM against ':' (78-104) in CE,
                    # which straddles the lit threshold (luma>55) and cost 60% of
                    # the lit count.  Average the stops; a flat fill has all stops
                    # equal, so nothing else moves.
                    _stops = list(frgbas)
                    fr = sum(float(s[0]) for s in _stops) / len(_stops)
                    fg = sum(float(s[1]) for s in _stops) / len(_stops)
                    fb = sum(float(s[2]) for s in _stops) / len(_stops)
                    fa = max(float(s[3]) for s in _stops)
        except Exception:
            pass
        if fr == 0 and fg == 0 and fb == 0 and not _black_fill_is_real(mob):
            # The fill colour is literally black, which is ambiguous: it may be
            # the real colour or just "unset".  Take the colour from
            # `get_color()`, but do NOT touch `fa` when the rgba data was read
            # -- `fa` is the mobject's own fill opacity and the only thing that
            # carries a fade.  Forcing it to 1.0 made a faded-out glyph fill at
            # full strength: GraphMobjects' six vertex labels flashed for one
            # frame before each FadeIn (report R10-3, fill_alpha 1.0 with
            # fa 0.0).  Only a mobject with no fill rgba data at all falls back
            # to "paint it".
            try:
                c = mob.get_color()
                fr, fg, fb = float(c[0]), float(c[1]), float(c[2])
                if not _fa_measured:
                    fa = 1.0
            except Exception:
                fr, fg, fb = 1.0, 1.0, 1.0
                if not _fa_measured:
                    fa = 1.0
            # ... with one exception: a TEXT member whose rgba data really is
            # black.  `to_original_color()` (wiki 02-Mobject通用/05-样式与颜色,
            # "「color」消失被错误显示成了变白") resets every glyph through
            # `mob.set_color(self.color)`, and `Text.color` is `#000000`, so the
            # arrays read `[0, 0, 0, 1]` -- an EXPLICIT black that CE paints
            # black (the word simply vanishes on the black stage).  Only the
            # "no rgba data at all" case may fall back to white.
            if is_text and not _fa_measured and fr == 0 and fg == 0 and fb == 0:
                fr, fg, fb = 1.0, 1.0, 1.0

        # A `shade_in_3d` face is lit by the ThreeDCamera's light source;
        # without this every face of a 3D solid takes its flat colour (see
        # vulkan_util.shaded_fill_rgb).  No-op outside a rotated 3D viewport.
        _lit = shaded_fill_rgb(mob)
        if _lit is not None:
            fr, fg, fb = _lit[0] / 255.0, _lit[1] / 255.0, _lit[2] / 255.0

        sr, sg, sb, sa = 1, 1, 1, 1
        try:
            srgbas = mob.get_stroke_rgbas()
            if len(srgbas) > 0:
                sr, sg, sb, sa = float(srgbas[0][0]), float(srgbas[0][1]), float(srgbas[0][2]), float(srgbas[0][3])
        except Exception:
            sr, sg, sb = fr, fg, fb
            sa = 1.0
        # The VectorField family carries a background image and leaves its
        # stroke rgba WHITE; CE tints those strokes from that image.  Use the
        # image's mean colour so the field is not drawn white (measured
        # VectorFieldsAndTrackers, +2.58, 4832 white px vs CE's 768).
        sr, sg, sb = self._stroke_rgb_with_background(mob, sr, sg, sb)
        if sr == 0 and sg == 0 and sb == 0:
            sr, sg, sb = fr, fg, fb
            if is_text and sr == 0 and sg == 0 and sb == 0:
                sr, sg, sb = 1.0, 1.0, 1.0
        if sa <= 0:
            try:
                for fm in mob.family_members_with_points():
                    srgba = fm.stroke_rgbas
                    if len(srgba) > 0:
                        s = float(srgba[0][3])
                        if s > sa:
                            sa = s
            except Exception:
                pass
        if sa <= 0:
            sa = 1.0

        try:
            so = alpha_max(mob.stroke_rgbas)
        except Exception:
            so = get_opacity(mob, 'stroke', 1.0)
        if so <= 0:
            try:
                for fm in mob.family_members_with_points():
                    s = alpha_max(fm.stroke_rgbas)
                    if s > so:
                        so = s
            except Exception:
                pass
        sw = self._stroke_width(mob)
        # These are the mobject's OWN opacities -- the animation's `a` is NOT
        # folded in, because the native side folds it in itself: the fill path
        # computes `fill_alpha = fo * bp->alpha` (draw_bezier.c:249) with
        # bp->alpha == `a`, and the stroke strip below reaches the same `a`
        # through stroke_point_alpha.  Multiplying `a` in HERE as well squared
        # it -- measured on RTM's own fades (animations/fade_in.py writes a
        # per-frame registry alpha != 1.0): a shape at a == 0.5 came out at
        # 0.25, and a nested container cubed it.  The ADDPOLYGON path
        # (_send_polygon -> AddPolygon) already passed the single `a`, which is
        # why it never showed this.
        fill_alpha = min(1.0, fa)
        # stroke_alpha uses so (max stroke-rgba alpha) — consistent
        # with how fill_alpha uses fa (fill-rgba alpha from first element)
        stroke_alpha = min(1.0, so)
        write_exact = False
        exact_strip = False
        if exact_width and sw > 0:
            # Warped lines arrive here from `_send_line`; give them the exact
            # sub-pixel width (native's strip is `width+1` px, so use the next
            # integer up plus a compensating alpha -- see _send_line).  NOT
            # applied in general: dimming the outline of a filled shape measured
            # worse than leaving it over-thick (ThreeDSurfaceLab -0.56 -> -2.08
            # with it on).
            stroke_w = max(1.0, float(int(math.ceil(sw - 1e-6)) - 1))
            stroke_width_alpha = min(1.0, sw / (stroke_w + 1.0))
        elif sw > 0 and getattr(mob, 'shade_in_3d', False):
            # A 3D face's own outline is thin and usually a light grey.  manim
            # draws a Surface's quad borders at `stroke_width` (0.5 by default),
            # i.e. 0.3 px at 480p, but `max(1.0, sw)` turned that into a 2 px
            # quad (native's strip is `width + 1` px) -- so every quad border of
            # a Sphere/Cone came out as a fat white mesh.  Measured on
            # SolidPrimitives3D: 57 % of the sphere's lit pixels were the stroke
            # grey (187,187,187) against CE's 1 %, and the fills were buried
            # under it.  Give it the exact sub-pixel width, the same rule
            # `_send_line` uses; `stroke_width_alpha` rides the per-vertex alpha
            # at the AddLineStrip below.
            stroke_w = max(0.0, float(int(math.ceil(sw - 1e-6)) - 1))
            stroke_width_alpha = min(1.0, sw / (stroke_w + 1.0))
        else:
            write_exact = (sw > 0.0
                           and getattr(mob, '_write_active', False))
            exact_strip = True
            if write_exact:
                # A Write interpolates its outline width 2 -> 0.  The int
                # strip draws `width + 1` px, so the whole outline came out
                # one pixel fat and stepped 3 -> 2 -> 1 -> 0 (the 2 -> 1 step
                # is the visible "border snaps off").  Submit the exact
                # fractional band through AddLineStripF above 1 px.  Below
                # 1 px, feeding the shrinking float width to MSAA lets whole
                # edge pixels drop out depending on sample alignment (measured
                # on Matrix/Table glyphs: the bracket edge went 54 -> 0 in
                # one frame at 0.36 px).  Hold a 1 px band and carry the
                # remaining width in alpha, which fades continuously to 0.
                if sw < 1.0:
                    stroke_w = 1.0
                    stroke_width_alpha = sw
                else:
                    stroke_w = float(sw)
                    stroke_width_alpha = 1.0
            else:
                if sw > 0.0:
                    if sw < 1.0:
                        # Sub-pixel outline (e.g. AnimatedBoundary's fading
                        # previous-colour copy, whose width shrinks to 0, or a
                        # hairline stroke): Cairo paints fractional coverage,
                        # not a full 1 px.  Hold a 1 px band and carry the
                        # remaining width in alpha, the same rule the Write
                        # branch uses; forcing max(1.0, sw) at alpha 1 made
                        # tiny fading strokes appear as full red/green halos
                        # (157-"So shiny!" 26.4/27.2s speckled borders).
                        stroke_w = 1.0
                        stroke_width_alpha = sw
                    else:
                        stroke_w = float(sw)
                        stroke_width_alpha = 1.0
                else:
                    stroke_w = 0.0
                    stroke_width_alpha = 1.0
        # Default per-vertex stroke alpha; the latex write-stroke synthesis
        # overrides this to fade the outline out as the fill comes in.
        stroke_point_alpha = a

        # The native fill window and the stroke walk below must agree, and both
        # are fractions OF mob's points -- which manim's ShowPartial has already
        # cut when render_hooks tagged the mobject (see point_path_bounds).
        progress_lower, progress_upper = point_path_bounds(mob)
        progress = progress_upper
        # Straight alpha.  native blends `colour * alpha + dst * (1 - alpha)`
        # (vulkan_init.c:633), so the colour must stay full-strength and the
        # mobject's stroke opacity rides in the alpha -- exactly the rule the
        # bezier fill code already documents (native/draw/draw_bezier.c:234:
        # "Baking opacity into the colour ... made low-opacity fills render as
        # BLACK instead of transparent -- the colour approached 0 while alpha
        # stayed ~1").  Folding `stroke_alpha` into the colour here, with the
        # blend alpha left at `a`, submits an OPAQUE dark stroke that REPLACES
        # whatever it lands on.  Measured on ApplyTransformAnimations: at frame
        # 83 FadeTransform's source ring is at stroke opacity 0.154 and is
        # drawn after the target square (native builds every AddLineStrip after
        # every AddLine, vulkan_draw.c:89-90), so it erased the middle of all
        # four edges -- 269 ink against CE's 442.
        sri = round(sr * 255)
        sgi = round(sg * 255)
        sbi = round(sb * 255)
        fri = round(fr * 255)
        fgi = round(fg * 255)
        fbi = round(fb * 255)

        # Visibility gates keep the ANIMATED value (opacity * animation alpha):
        # `a` is what decides whether this mobject is on screen at all.  The
        # alpha actually submitted must stay free of `a` (native multiplies it
        # in), so the two are tracked separately from here on.
        vis_fill = min(1.0, fa * a)
        vis_stroke = min(1.0, so * a)

        # A windowed reveal (ShowPassingFlash's sliding lower/upper pair) that
        # has not yet reached the end of the path has nothing to fill, but the
        # native tessellator fills the WHOLE shape -- `show_fill` was the only
        # thing holding it back, and it only looked at `progress_lower`, so the
        # flash's first frame painted the entire filled shape.  Scoped to the
        # explicit-window branch of point_path_bounds: an animation that carries
        # its partial state in `_vulkan_progress` alone (RTM's own Create) keeps
        # the behaviour it was measured with.
        in_bounds_window = hasattr(mob, "_vulkan_progress_upper")
        show_fill = 1 if (vis_fill > 0.01 and progress_lower == 0.0
                          and (not in_bounds_window
                               or progress_upper >= 1.0)) else 0
        # Gate on the ORIGINAL `sw`, never the rounded `stroke_w`: the sub-pixel
        # rule above legitimately yields stroke_w == 0 for a thin outline, and
        # gating on it would drop the stroke entirely -- the width lives in
        # `stroke_width_alpha` instead.
        do_stroke = vis_stroke > 0.01 and sw > 0

        # A Text nested inside a container (Table/Matrix/VGroup) is Written by
        # CE's DrawBorderThenFill, which tags its glyph leaves `_write_active`
        # and interpolates the real stroke width 2 -> 0 while the fill ramps
        # in.  Suppressing that stroke as soon as fill appeared left the glyph
        # as a flat grey fill during the whole second half (the old "grey
        # fill, no outline" look reported for 14-表格/13-矩阵).  Keep it while
        # the Write tag is present; ordinary text animations still skip the
        # stroke once fill is visible.
        if is_text and vis_fill > 0.01 and not getattr(mob, '_write_active', False):
            do_stroke = False

        if not do_stroke and getattr(mob, '_transforming', False) and sw > 0 and not is_text:
            # Silhouette for a morphing shape that has no stroke of its own.
            # It must NOT fire when manim has faded the whole mobject away:
            # `a` is the animation-registry value, which deliberately stays 1.0
            # for a container animation (see `_is_container`), so the old
            # `max(stroke_alpha, a)` resurrected FadeTransform's vanishing
            # source as a fully opaque ring painted over the finished square
            # (measured frame 85: 573 ink against CE's 360).  Only a mobject
            # that is still visible -- through its fill -- earns the outline.
            if max(vis_stroke, vis_fill) > 0.01:
                sr, sg, sb = fr, fg, fb
                stroke_alpha = 1.0
                sri = round(sr * 255)
                sgi = round(sg * 255)
                sbi = round(sb * 255)
                do_stroke = True

        # LaTeX glyphs (VMobjectFromSVGPath) carry no stroke (sw == 0), and the
        # native tessellate_fill pops the whole fill in at once.  During a
        # Write/Create the DrawBorderThenFill tags the glyph with _write_active;
        # while that is set we synthesize a stroke from the fill color so the
        # hand-writing outline reveal is visible.  The stroke fades out via its
        # per-vertex alpha as the fill fades in (color stays the glyph color),
        # giving a smooth write-then-fill with no dip in between.
        # Only the RTM DrawBorderThenFill (which leaves stroke_width == 0 and
        # marks `_write_fill_progress`) needs this synthesized outline.  The
        # manim-native Write interpolates real stroke_width 2 -> 0 per glyph
        # while `_write_active` stays set on every glyph until the whole
        # animation finishes; synthesizing a stroke for already-finished grey
        # glyphs (sw == 0, fill complete) painted a spurious translucent white
        # rim over them during the tail of Write (241-opacitybytex 4.1-4.5s:
        # max 116/sum 338 vs CE 88/242, snapping back only at finish()).
        if (not do_stroke and not is_text and sw == 0
                and getattr(mob, '_write_active', False)
                and getattr(mob, '_write_fill_progress', None) is not None):
            # CE's outline shrinks 2px -> 0 continuously across the fill phase
            # (`DrawBorderThenFill.interpolate(outline, starting, subalpha)`),
            # which reads as the border slowly thinning away.  Native
            # `AddLineStrip` takes an INTEGER width, so passing `2 * (1 - fill)`
            # made the border step 2 -> 1 -> 0 and vanish between two frames.
            # Emulate the continuous width with width x alpha (same integrated
            # ink as CE): 2px while >= 1px remains, then 1px for the sub-pixel
            # tail.  The fill is still 0 while the outline is drawn, so the
            # border stays crisp white until the write is complete.
            # Use the PURE animation fill progress when available: deriving it
            # from vis_fill (which includes the glyph's own opacity, e.g. 0.3
            # after set_opacity_by_tex) left the outline width at 1.4px for a
            # grey glyph and, combined with stroke_alpha=1.0, painted a bright
            # full-white border during the whole fill phase (241-opacitybytex:
            # grey letters flashed max 204 / sum 758 against CE 77 / 49 at
            # 4.1-4.5s).
            wf = getattr(mob, '_write_fill_progress', None)
            fill_frac = vis_fill if wf is None else min(1.0, max(0.0, float(wf)))
            target_w = 2.0 * max(0.0, 1.0 - fill_frac)
            if target_w >= 1.0:
                stroke_w = 2.0
                stroke_point_alpha = (target_w / 2.0) * a
            elif target_w > 0.001:
                stroke_w = 1.0
                stroke_point_alpha = target_w * a
            else:
                stroke_w = 0.0
                stroke_point_alpha = 0.0
            sr, sg, sb = fr, fg, fb
            # The glyph's own opacity (set_opacity_by_tex writes 0.3 on both
            # fill and stroke rgba arrays) must tint the synthesized outline;
            # only the width fade is carried by `stroke_point_alpha`.
            stroke_alpha = min(1.0, so) if so > 0 else 1.0
            sri = round(sr * 255)
            sgi = round(sg * 255)
            sbi = round(sb * 255)
            do_stroke = stroke_w > 0.0

        # `flat` is already a ctypes float array filled by the vector path (or
        # the per-point viewport branch).  Native accepts it directly; the old
        # `(c_float * len)(*flat)` copy unpacked every float in Python, which
        # dominated a 50k-point path.
        arr = flat
        n = (n // 4) * 4
        _grad = shaded_fill_gradient(mob, w, h)
        _grad_stroke = None
        if _grad is not None:
            try:
                _srg = np.asarray(mob.stroke_rgbas, dtype=float)
                if (_srg.ndim == 2 and len(_srg) >= 2
                        and not np.allclose(_srg[0, :3], _srg[-1, :3],
                                            atol=1e-6, rtol=0.0)):
                    _grad_stroke = (_srg[0, :3], _srg[-1, :3],
                                    (_grad[2][0], _grad[2][1],
                                     _grad[3][0], _grad[3][1]))
            except Exception:
                _grad_stroke = None
        if _grad is not None:
            # manim's two shaded stops, interpolated across the path: use the
            # FIRST stop as the fill colour and hand the native the second one
            # plus the projected corner axis (see shaded_fill_gradient).
            _c1, _c2, _p1, _p2 = _grad
            fri, fgi, fbi = _c1
            _fr2, _fg2, _fb2 = _c2
            _gx1, _gy1 = _p1
            _gx2, _gy2 = _p2
        else:
            _fr2, _fg2, _fb2 = fri, fgi, fbi
            _gx1 = _gy1 = _gx2 = _gy2 = 0.0
        # native's tessellate_fill samples every cubic and never reads
        # `progress`, so a fill revealed by `_vulkan_progress` (RTM's own
        # Create) arrived WHOLE on the first frame -- measured at 90-100 % of
        # the finished ink on frame one against ManimCE's 0 %, while only the
        # outline swept.  Cut the ARRAY to the drawn prefix instead.  Skipped
        # when manim itself already cut the points (`_vulkan_points_partial`,
        # which makes point_path_bounds return 1.0) and for a bounds window
        # (ShowPassingFlash), where show_fill is already 0.
        #
        # A prefix shorter than native's `num_points < 8` floor cannot be
        # submitted at all -- and falling back to the WHOLE array there would
        # put the pop straight back on the first frames, which are exactly the
        # ones under the floor.  Hold the fill back instead: it is a sliver of
        # a sliver, and the stroke already marks where the pen is.
        _fill_arr, _fill_n, _fill_progress = arr, n, progress
        if show_fill and progress < 1.0:
            _cut_flat, _cut_n = _cut_cubics_at(flat, n, progress)
            if _cut_n >= 8:
                _fill_arr = (ctypes.c_float * len(_cut_flat))(*_cut_flat)
                _fill_n = _cut_n
                # The array now ENDS at the pen tip, so native must not also
                # window it: pass a complete path.
                _fill_progress = 1.0
            else:
                show_fill = 0
        _flush_glyph_run(self)
        self.dll.AddBezierPath(
            _fill_arr, _fill_n,
            sri, sgi, sbi, stroke_w,
            fri, fgi, fbi, fill_alpha,
            _fill_progress, 0, show_fill, a,
            _fr2, _fg2, _fb2, _gx1, _gy1, _gx2, _gy2,
        )

        if do_stroke:
            _flush_glyph_run(self)
            if _submit_flat_stroke(
                    self, flat, n, progress_lower, progress_upper,
                    stroke_w, stroke_alpha, stroke_point_alpha,
                    stroke_width_alpha, sri, sgi, sbi):
                return
            seg_count = n // 4
            # Cut the window at an EXACT fraction of a segment, never at whole
            # segments.  `int(seg_count * progress)` advanced the reveal one
            # cubic at a time, and manim builds a Circle from only EIGHT cubics
            # -- so `Create(Circle)` jumped 45 degrees at a time, standing
            # still for several frames and then snapping forward a whole
            # eighth of the outline (measured on the 01-安装 demo video and
            # reproduced with a recorder probe: the drawn length took the
            # values 0.125, 0.250, ... 1.000 of the perimeter and nothing in
            # between).  native's own stroke tessellator already cuts at a
            # fractional `partial_t` (draw_bezier.c:144-170); this walk, which
            # is what a stroke-only path actually takes, has to match it.
            f_start = seg_count * progress_lower
            f_end = seg_count * progress_upper
            vis_start = int(math.floor(f_start))
            t_start = f_start - vis_start        # fraction in at segment vis_start
            vis_end = int(math.floor(f_end))
            t_end = f_end - vis_end               # fraction in at segment vis_end
            if t_end <= 1e-9:
                # An exact segment boundary cuts at the END of the previous
                # segment, not at the start of this one (progress 1.0 would
                # otherwise lose the last segment, progress 0.0 draw a dot).
                vis_end -= 1
                t_end = 1.0
            stroke_pts = []
            # One strip per contour: several disjoint contours live in the same
            # point list (`VMobject.start_new_path`), and walking them as a
            # single polyline bridges them with one straight line -- measured on
            # BooleanOperations/MatchersAndBooleanOps, where the Exclusion
            # result grew a diagonal across its own hole.  native splits on the
            # very same rule when it tessellates a bezier stroke
            # (draw_bezier.c:91: squared jump > 40).
            runs = []
            prev_pt = None
            for si in range(vis_start, min(seg_count, vis_end + 1)):
                idx = si * 4
                p0x, p0y = flat[idx*3], flat[idx*3+1]
                p1x, p1y = flat[(idx+1)*3], flat[(idx+1)*3+1]
                p2x, p2y = flat[(idx+2)*3], flat[(idx+2)*3+1]
                p3x, p3y = flat[(idx+3)*3], flat[(idx+3)*3+1]
                if prev_pt is not None and (
                        (p0x - prev_pt[0]) ** 2
                        + (p0y - prev_pt[1]) ** 2) > 1e-4:
                    if len(stroke_pts) >= 2:
                        runs.append(stroke_pts)
                    stroke_pts = []
                # Subdivide each cubic to roughly STROKE_SAMPLE_STEP_PX screen
                # pixels per straight run so strongly curved outlines follow
                # the fill.  Straightness is a pure distance test
                # (`STROKE_STRAIGHT_PX`), not `cpoly - chord`: the old 0.5 px
                # arc-length threshold let a ~2.5 px bow render as its chord
                # and then snap to the curve in one frame (human-check 139).
                seg_samples = _cubic_stroke_samples(
                    p0x, p0y, p1x, p1y, p2x, p2y, p3x, p3y)
                # The window's ends land INSIDE a segment: the first visible
                # segment starts at t_start, the last one stops at t_end.
                # Evaluating the cubic there makes the pen tip move
                # continuously instead of snapping forward a whole segment at
                # a time (a Circle is only 8 cubics, so a whole segment is 45
                # degrees of arc -- see the vis_start/vis_end block above).
                lo_t = t_start if si == vis_start else 0.0
                hi_t = t_end if si == vis_end else 1.0
                if hi_t <= lo_t:
                    prev_pt = (p3x, p3y)
                    continue
                span = hi_t - lo_t
                seg_samples = max(1, int(math.ceil(seg_samples * span)))
                for s in range(seg_samples + 1):
                    t = lo_t + span * (s / seg_samples)
                    u = 1.0 - t
                    bx = u*u*u*p0x + 3*u*u*t*p1x + 3*u*t*t*p2x + t*t*t*p3x
                    by = u*u*u*p0y + 3*u*u*t*p1y + 3*u*t*t*p2y + t*t*t*p3y
                    # Consecutive cubics share an endpoint, so t=1 of one
                    # segment and t=0 of the next append the same point
                    # twice.  native skips that zero-length run, which
                    # leaves each neighbour without the other's direction
                    # at the joint -- `JointCutCorners` gets a missing
                    # side, fills it from its own and draws a plain
                    # perpendicular cap.  At a sharp corner that cap is a
                    # wedge notch: the Intersection cusp rendered blunt
                    # where CE mitres to a point (report: "line joints
                    # still not sharp").  Keep one copy so the joint stays
                    # a real corner and native mitres it.
                    if (stroke_pts and abs(bx - stroke_pts[-1][0]) < 1e-3
                            and abs(by - stroke_pts[-1][1]) < 1e-3):
                        continue
                    stroke_pts.append((bx, by))
                prev_pt = (p3x, p3y)
            if len(stroke_pts) >= 2:
                runs.append(stroke_pts)
            half_w = (float(stroke_w) * 0.5 if write_exact
                      else int(stroke_w) * 0.5 + 0.5)
            for stroke_pts in runs:
                # Guarantee every corner the axial room its mitre cut
                # needs (see _mitre_room_filter); without it native's
                # bow-tie guard silently reverts sharp corners to blunt
                # plain caps whenever the sampler left a run too short.
                #
                # Do NOT run this vertex-merging repair on text glyph
                # outlines: it deletes vertices wherever a feature is shorter
                # than 2*half_w (serif bars are ~4 px vs 5 px at stroke 4),
                # collapsing/cutting serif corners and distorting glyph shapes.
                # Measured on AnimatedBoundary "So shiny!": the stem of 'i'
                # dropped from 11 corners to 6, widening/slanting the outline
                # while CE kept the true contour.  Native's own per-quad guard
                # stays as the fallback for a genuinely short run.
                if not is_text:
                    stroke_pts = _mitre_room_filter(stroke_pts, half_w)
                if len(stroke_pts) < 2:
                    continue
                if _grad_stroke is not None:
                    _emit_gradient_stroke(
                        self.dll, stroke_pts, float(stroke_w),
                        min(1.0, stroke_alpha * stroke_point_alpha
                            * stroke_width_alpha),
                        _grad_stroke[2], _grad_stroke[0], _grad_stroke[1])
                    continue
                coords = (ctypes.c_float * (len(stroke_pts) * 2))()
                alphas = (ctypes.c_float * len(stroke_pts))()
                for i, (px, py) in enumerate(stroke_pts):
                    coords[i * 2] = px
                    coords[i * 2 + 1] = py
                    # `stroke_alpha` is the mobject's own stroke opacity and is
                    # NOT in the colour any more (straight alpha above), so it
                    # belongs here: total = opacity * animation * width.
                    alphas[i] = min(1.0, stroke_alpha * stroke_point_alpha
                                    * stroke_width_alpha)
                if exact_strip:
                    exact_fn = getattr(self.dll, "AddLineStripF", None)
                else:
                    exact_fn = None
                if exact_fn is not None:
                    exact_fn(coords, alphas, len(stroke_pts), float(stroke_w),
                             sri, sgi, sbi, 1.0)
                else:
                    self.dll.AddLineStrip(coords, alphas, len(stroke_pts),
                                          int(stroke_w), sri, sgi, sbi, 1.0)
