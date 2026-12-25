"""Dense opaque ``Surface`` roots painted as one GPU depth mesh.

The legacy painter draws every ``Surface`` cell as its own bezier fill plus a
sampled cubic outline.  On a 9,800-face surface that is 9,800 Python face
sends, ~450k stroke vertices and a per-face mitre repair per frame.

This module recognises the common dense, opaque Surface scene (the same shape
as ManimGL's batched Surface: opaque faces, one uniform fill colour per face,
optional 3D lighting, optional visible face outlines) and emits it as a single
native ``AddMesh`` triangle batch:

* fills: two triangles per quad, per-corner Manim lighting colours;
* outlines: screen-space one-pixel ribbons along each face edge, emitted after
  the fills with a tiny depth bias so the depth buffer keeps back edges hidden;
* the Surface root is then excluded from the legacy painter for that frame.

The cache is rebuilt only when the face count/identity changes; geometry is
read from the live face arrays (or from the shared matrix a fast ``Rotate``
installs) every frame, so ordinary transforms and rotations stay correct.
Anything unusual (transparent/gradient faces, mixed shading, other 3D scene
geometry, too many vertices) declines and falls back to the painter.
"""
from __future__ import annotations

import ctypes
import math
import os

import numpy as np

from real_time_manim.camera_state import screen_scale
from real_time_manim.mesh import MAX_MESH_VERTS
from real_time_manim.render.util import _unit_normal_batch

#: Only dense surfaces are worth leaving the painter (keeps small demo
#: surfaces on the exact legacy path).
MIN_FACES = 512


def enabled() -> bool:
    """False when ``RTM_FAST_SURFACE=0`` asks for the legacy painter."""
    value = os.environ.get("RTM_FAST_SURFACE", "1").strip().lower()
    return value not in ("0", "false", "off", "no")
#: Per-face vertices: 6 fill vertices + 4 edges * 6 outline ribbon vertices.
_VERTS_PER_FACE = 6 + 24
_TRI_ORDER = np.array([0, 1, 2, 0, 2, 3], dtype=np.intp)
_WIRE_DEPTH_BIAS = 0.00045


def is_surface(root) -> bool:
    return (hasattr(root, "list_of_faces")
            and callable(getattr(root, "func", None)))


class SurfaceData:
    __slots__ = ("root", "faces", "face_count", "base_rgb", "base_alpha",
                 "shaded", "stroke_rgb", "stroke_alpha", "stroke_width",
                 "has_stroke", "buffer", "total_verts", "n_fill", "n_wire",
                 "uniform_stroke", "stroke_width_scalar",
                 "stroke_alpha_scalar", "stroke_rgb_scalar", "scratch",
                 "probe_idx", "probe", "grid_nu", "grid_nv")

    def __init__(self, root, faces):
        self.root = root
        self.faces = tuple(faces)
        self.face_count = len(self.faces)
        f = self.face_count
        probe_idx = (0, f // 2, f - 1) if f > 0 else ()
        summary = root.__dict__.get("_rtm_surface_summary")
        probe = None
        if f > 0 and isinstance(summary, dict):
            try:
                probe = self._probe(self.faces, probe_idx)
                fill_m = summary["fill"]
                stroke_m = summary["stroke"]
                bg_m = summary["bg"]
                if (summary.get("probe") == probe
                        and fill_m.shape == (f, 1, 4)
                        and stroke_m.shape == (f, 1, 4)
                        and bg_m.shape == (f, 1, 4)
                        and self.faces[0].fill_rgbas.base is fill_m
                        and self.faces[f // 2].fill_rgbas.base is fill_m
                        and self.faces[-1].fill_rgbas.base is fill_m
                        and self.faces[0].stroke_rgbas.base is stroke_m
                        and self.faces[f // 2].stroke_rgbas.base is stroke_m
                        and self.faces[-1].stroke_rgbas.base is stroke_m):
                    if float(summary["fill_opacity"]) < 0.999:
                        raise ValueError("non-opaque Surface face")
                    self.grid_nu, self.grid_nv = (int(v) for v in summary["grid"])
                    if self.grid_nu * self.grid_nv != f:
                        self.grid_nu = self.grid_nv = 0
                    self.base_rgb = np.ascontiguousarray(
                        fill_m[:, 0, :3], dtype=np.float64)
                    self.base_alpha = np.ascontiguousarray(
                        fill_m[:, 0, 3], dtype=np.float64)
                    self.shaded = bool(summary["shade"])
                    self.stroke_rgb = np.ascontiguousarray(
                        stroke_m[:, 0, :3], dtype=np.float64)
                    self.stroke_alpha = np.ascontiguousarray(
                        stroke_m[:, 0, 3], dtype=np.float64)
                    self.stroke_width = np.full(
                        f, float(summary["stroke_width"]), dtype=np.float64)
                    sw = float(summary["stroke_width"])
                    sa = float(summary["stroke_opacity"])
                    self.has_stroke = bool(sw > 1e-9 and sa > 1e-9)
                    self.uniform_stroke = True
                    self.stroke_width_scalar = sw
                    self.stroke_alpha_scalar = sa
                    self.stroke_rgb_scalar = tuple(
                        float(v) for v in self.stroke_rgb[0])
                    self.n_fill = f * 6
                    self.n_wire = f * 24 if self.has_stroke else 0
                    self.total_verts = self.n_fill + self.n_wire
                    if self.total_verts > MAX_MESH_VERTS:
                        raise ValueError("surface exceeds native mesh capacity")
                    self.buffer = None
                    self.scratch = None
                    self.probe_idx = probe_idx
                    self.probe = probe
                    return
            except Exception:
                probe = None
        base = np.empty((f, 3), dtype=np.float64)
        alpha = np.empty(f, dtype=np.float64)
        shaded = np.empty(f, dtype=bool)
        srgb = np.empty((f, 3), dtype=np.float64)
        salpha = np.empty(f, dtype=np.float64)
        swidth = np.empty(f, dtype=np.float64)
        gd = root.__dict__.get("_rtm_grid_dims")
        grid_nu = grid_nv = 0
        grid_ok = False
        if gd is not None:
            try:
                grid_nu, grid_nv = int(gd[0]), int(gd[1])
                grid_ok = (grid_nu > 0 and grid_nv > 0
                           and grid_nu * grid_nv == f)
            except Exception:
                grid_ok = False
        for i, face in enumerate(self.faces):
            pts = getattr(face, "points", None)
            if not isinstance(pts, np.ndarray) or pts.shape != (16, 3):
                raise ValueError("not a 16-point Surface face")
            if getattr(face, "z_index", 0):
                raise ValueError("non-zero face z_index")
            if float(face.get_fill_opacity()) < 0.999:
                raise ValueError("non-opaque Surface face")
            frgb = np.asarray(face.fill_rgbas, dtype=np.float64)
            if frgb.ndim != 2 or frgb.shape != (1, 4):
                raise ValueError("non-uniform fill")
            base[i] = frgb[0, :3]
            alpha[i] = frgb[0, 3]
            shaded[i] = bool(getattr(face, "shade_in_3d", False))
            sr = np.asarray(face.stroke_rgbas, dtype=np.float64)
            if sr.ndim != 2 or len(sr) < 1 or sr.shape[1] < 4:
                raise ValueError("missing stroke colour")
            srgb[i] = sr[0, :3]
            salpha[i] = sr[0, 3]
            swidth[i] = float(face.stroke_width)
            if grid_ok and (getattr(face, "u_index", -1) != i // grid_nv
                            or getattr(face, "v_index", -1) != i % grid_nv):
                grid_ok = False
        self.grid_nu = grid_nu if grid_ok else 0
        self.grid_nv = grid_nv if grid_ok else 0
        if not np.isfinite(base).all() or not np.isfinite(srgb).all():
            raise ValueError("non-finite colours")
        if bool(shaded.any()) and not bool(shaded.all()):
            raise ValueError("mixed shading")
        self.base_rgb = base
        self.base_alpha = alpha
        self.shaded = bool(shaded[0])
        self.stroke_rgb = srgb
        self.stroke_alpha = salpha
        self.stroke_width = swidth
        # A visible face stroke needs either positive width and opacity.
        self.has_stroke = bool(np.any((swidth > 1e-9) & (salpha > 1e-9)))
        self.uniform_stroke = bool(
            np.ptp(srgb, axis=0).max() == 0.0
            and np.ptp(salpha).max() == 0.0
            and np.ptp(swidth).max() == 0.0)
        self.stroke_width_scalar = float(swidth[0])
        self.stroke_alpha_scalar = float(salpha[0])
        self.stroke_rgb_scalar = tuple(float(v) for v in srgb[0])
        self.n_fill = f * 6
        self.n_wire = f * 24 if self.has_stroke else 0
        self.total_verts = self.n_fill + self.n_wire
        if self.total_verts > MAX_MESH_VERTS:
            raise ValueError("surface exceeds native mesh capacity")
        self.buffer = None
        self.scratch = None
        self.probe_idx = probe_idx
        self.probe = probe if probe is not None else self._probe(self.faces, probe_idx)

    @staticmethod
    def _probe(faces, idx):
        out = []
        for i in idx:
            face = faces[i]
            frgb = np.asarray(face.fill_rgbas)
            srgb = np.asarray(face.stroke_rgbas)
            out.append((
                frgb.shape, frgb.tobytes(),
                srgb.shape, srgb.tobytes(),
                float(getattr(face, "stroke_width", 0.0)),
                bool(getattr(face, "shade_in_3d", False)),
                int(getattr(face, "z_index", 0)),
                float(face.get_fill_opacity()),
            ))
        return tuple(out)


def _surface_data(root, faces, invalidate=False):
    data = None if invalidate else root.__dict__.get("_rtm_fast_surface")
    if (data is not None and data.face_count == len(faces)
            and data.faces[0] is faces[0] and data.faces[-1] is faces[-1]
            and data.probe == SurfaceData._probe(faces, data.probe_idx)):
        return data
    data = SurfaceData(root, faces)
    root.__dict__["_rtm_fast_surface"] = data
    return data


def eligible(root, fixed_ids, skip_ids=None):
    """True when ``root`` is a dense Surface we can paint on the GPU."""
    if id(root) in fixed_ids:
        return False
    if skip_ids and id(root) in skip_ids:
        return False
    if not is_surface(root) or getattr(root, "z_index", 0):
        return False
    faces = getattr(root, "list_of_faces", None) or ()
    if len(faces) < MIN_FACES:
        return False
    # Surface lays every face directly under the root; extra point-bearing
    # siblings would not be covered by the Surface batch.
    subs = getattr(root, "submobjects", ()) or ()
    if len(subs) != len(faces):
        return False
    try:
        _surface_data(root, faces)
    except Exception:
        return False
    return True


def _has_points(root) -> bool:
    stack = [root]
    while stack:
        member = stack.pop()
        pts = getattr(member, "points", None)
        if pts is not None and len(pts) > 0:
            return True
        stack.extend(getattr(member, "submobjects", ()) or ())
    return False


def collect_root(roots, fixed_ids, skip_ids=None, static_ids=()):
    """Return the single eligible dense Surface root, or ``None``.

    Only one dense Surface root is batched per call.  Other roots in the
    frame must be fixed-in-frame overlays (painted unrotated on top by the
    legacy path) or empty containers: any ordinary 3D/2D geometry has a depth
    order relative to the Surface that the painter would honour and the mesh
    batch does not represent.
    """
    if not enabled():
        return None
    surfaces = []
    for root in roots:
        if id(root) in static_ids:
            continue
        if is_surface(root):
            if not eligible(root, fixed_ids, skip_ids):
                return None
            surfaces.append(root)
            continue
        if id(root) in fixed_ids:
            continue
        if _has_points(root):
            return None
    if len(surfaces) != 1:
        return None
    return surfaces[0]


def _fast_unit_normals(v1, v2):
    """Normalized cross product, falling back per-row to manim's exact rule."""
    cx = v1[:, 1] * v2[:, 2] - v1[:, 2] * v2[:, 1]
    cy = v1[:, 2] * v2[:, 0] - v1[:, 0] * v2[:, 2]
    cz = v1[:, 0] * v2[:, 1] - v1[:, 1] * v2[:, 0]
    mag = np.sqrt(cx * cx + cy * cy + cz * cz)
    div1 = np.max(np.abs(v1), axis=1)
    div2 = np.max(np.abs(v2), axis=1)
    good = (mag > 1e-6 * div1 * div2) & (div1 > 0.0) & (div2 > 0.0)
    out = np.empty_like(v1)
    g = good
    out[g, 0] = cx[g] / mag[g]
    out[g, 1] = cy[g] / mag[g]
    out[g, 2] = cz[g] / mag[g]
    if not g.all():
        out[~g] = _unit_normal_batch(v1[~g], v2[~g])
    return out


def _shade_terms(points, normals, light):
    tx = light[0] - points[:, 0]
    ty = light[1] - points[:, 1]
    tz = light[2] - points[:, 2]
    norm = np.sqrt(tx * tx + ty * ty + tz * tz)
    good = norm > 1e-12
    dot = np.zeros(len(points), dtype=np.float64)
    dot[good] = ((normals[good, 0] * tx[good]
                  + normals[good, 1] * ty[good]
                  + normals[good, 2] * tz[good]) / norm[good])
    term = 0.5 * dot ** 3
    return np.where(term < 0.0, term * 0.5, term)


def _shade_scratch(data):
    sc = data.scratch
    if sc is not None:
        return sc
    f = data.face_count
    sc = {}
    for name in ("v1", "v2", "n0", "n1", "axis", "first", "last",
                 "tmp3", "abs_tmp"):
        sc[name] = np.empty((f, 3), dtype=np.float64)
    for name in ("cx", "cy", "cz", "t1", "mag", "div1", "div2", "m",
                 "tx", "ty", "tz", "norm", "dot", "term", "a0", "a1",
                 "den", "den_safe", "off"):
        sc[name] = np.empty(f, dtype=np.float64)
    sc["good"] = np.empty(f, dtype=bool)
    sc["offsets"] = np.empty((f, 4, 3), dtype=np.float64)
    sc["tt"] = np.empty((f, 4), dtype=np.float64)
    sc["t"] = np.empty((f, 4, 1), dtype=np.float64)
    sc["one_minus_t"] = np.empty((f, 4, 1), dtype=np.float64)
    sc["colors"] = np.empty((f, 4, 3), dtype=np.float64)
    sc["tmp_colors"] = np.empty((f, 4, 3), dtype=np.float64)
    sc["wire_xs"] = np.empty((f, 4, 6), dtype=np.float32)
    sc["wire_ys"] = np.empty((f, 4, 6), dtype=np.float32)
    sc["wire_zs"] = np.empty((f, 4, 6), dtype=np.float32)
    data.scratch = sc
    return sc


def _fast_unit_normals_into(v1, v2, out, sc):
    cx, cy, cz = sc["cx"], sc["cy"], sc["cz"]
    t1, mag = sc["t1"], sc["mag"]
    np.multiply(v1[:, 1], v2[:, 2], out=cx)
    np.multiply(v1[:, 2], v2[:, 1], out=t1)
    np.subtract(cx, t1, out=cx)
    np.multiply(v1[:, 2], v2[:, 0], out=cy)
    np.multiply(v1[:, 0], v2[:, 2], out=t1)
    np.subtract(cy, t1, out=cy)
    np.multiply(v1[:, 0], v2[:, 1], out=cz)
    np.multiply(v1[:, 1], v2[:, 0], out=t1)
    np.subtract(cz, t1, out=cz)
    np.multiply(cx, cx, out=mag)
    np.multiply(cy, cy, out=t1)
    np.add(mag, t1, out=mag)
    np.multiply(cz, cz, out=t1)
    np.add(mag, t1, out=mag)
    np.sqrt(mag, out=mag)
    div1, div2 = sc["div1"], sc["div2"]
    tmp3 = sc["abs_tmp"]
    np.abs(v1, out=tmp3)
    np.max(tmp3, axis=1, out=div1)
    np.abs(v2, out=tmp3)
    np.max(tmp3, axis=1, out=div2)
    good = sc["good"]
    np.multiply(div1, div2, out=sc["den"])
    np.multiply(sc["den"], 1e-6, out=sc["den"])
    np.greater(mag, sc["den"], out=good)
    good &= div1 > 0.0
    good &= div2 > 0.0
    m = sc["m"]
    np.copyto(m, mag)
    m[~good] = 1.0
    np.divide(cx, m, out=out[:, 0])
    np.divide(cy, m, out=out[:, 1])
    np.divide(cz, m, out=out[:, 2])
    if not good.all():
        out[~good] = _unit_normal_batch(v1[~good], v2[~good])
    return out


def _shade_terms_into(points, normals, light, out, sc):
    tx, ty, tz = sc["tx"], sc["ty"], sc["tz"]
    norm, dot, term = sc["norm"], sc["dot"], sc["term"]
    np.subtract(float(light[0]), points[:, 0], out=tx)
    np.subtract(float(light[1]), points[:, 1], out=ty)
    np.subtract(float(light[2]), points[:, 2], out=tz)
    np.multiply(tx, tx, out=norm)
    np.multiply(ty, ty, out=sc["t1"])
    np.add(norm, sc["t1"], out=norm)
    np.multiply(tz, tz, out=sc["t1"])
    np.add(norm, sc["t1"], out=norm)
    np.sqrt(norm, out=norm)
    good = norm > 1e-12
    np.multiply(normals[:, 0], tx, out=dot)
    np.multiply(normals[:, 1], ty, out=sc["t1"])
    np.add(dot, sc["t1"], out=dot)
    np.multiply(normals[:, 2], tz, out=sc["t1"])
    np.add(dot, sc["t1"], out=dot)
    np.divide(dot, norm, out=dot, where=good)
    dot[~good] = 0.0
    np.multiply(dot, dot, out=term)
    np.multiply(term, dot, out=term)
    np.multiply(term, 0.5, out=term)
    np.multiply(term, np.where(term < 0.0, 0.5, 1.0), out=out)
    return out


def _shaded_colors(data, Q, corners, light, out=None):
    """Per-corner lit RGB (F, 4, 3), matching shade_face_corners exactly."""
    f = data.face_count
    sc = _shade_scratch(data)
    base = data.base_rgb
    p0 = Q[:, 0, :]
    p6 = Q[:, 6, :]
    v1, v2 = sc["v1"], sc["v2"]
    n0, n1 = sc["n0"], sc["n1"]
    np.subtract(Q[:, 3, :], p0, out=v1)
    np.subtract(Q[:, 12, :], p0, out=v2)
    _fast_unit_normals_into(v1, v2, n0, sc)
    np.subtract(Q[:, 9, :], p6, out=v1)
    np.subtract(Q[:, 3, :], p6, out=v2)
    _fast_unit_normals_into(v1, v2, n1, sc)
    _shade_terms_into(p0, n0, light, sc["a0"], sc)
    _shade_terms_into(p6, n1, light, sc["a1"], sc)
    first, last = sc["first"], sc["last"]
    np.add(base, sc["a0"][:, None], out=first)
    np.clip(first, 0.0, 1.0, out=first)
    np.add(base, sc["a1"][:, None], out=last)
    np.clip(last, 0.0, 1.0, out=last)
    axis = sc["axis"]
    np.subtract(p6, p0, out=axis)
    den = sc["den"]
    np.einsum("ij,ij->i", axis, axis, out=den)
    np.maximum(den, 1e-18, out=sc["den_safe"])
    offsets = sc["offsets"]
    np.subtract(corners, p0[:, None, :], out=offsets)
    tt = sc["tt"]
    np.einsum("ijk,ik->ij", offsets, axis, out=tt)
    np.divide(tt, sc["den_safe"][:, None], out=tt)
    np.clip(tt, 0.0, 1.0, out=tt)
    t = sc["t"]
    t[..., 0] = tt
    one_minus = sc["one_minus_t"]
    np.subtract(1.0, t, out=one_minus)
    if out is None:
        out = sc["colors"]
    tmp = sc["tmp_colors"]
    np.multiply(first[:, None, :], one_minus, out=out)
    np.multiply(last[:, None, :], t, out=tmp)
    np.add(out, tmp, out=out)
    return out


def _get_shared_points(root, data):
    faces = data.faces
    Q = root.__dict__.get("_rtm_shared_face_points")
    if (isinstance(Q, np.ndarray) and Q.shape == (data.face_count, 16, 3)
            and getattr(faces[0].points, "base", None) is Q
            and getattr(faces[data.face_count // 2].points, "base", None) is Q
            and getattr(faces[-1].points, "base", None) is Q):
        return Q
    return np.stack([np.asarray(face.points, dtype=np.float64)
                     for face in faces])


_NATIVE_SIG_FN = None


def submit_native(fn, root, data, viewport, width, height):
    """Build + submit the dense Surface mesh through native AddSurfaceMesh.

    Returns the native vertex count when native took the frame (vertex buffer
    already filled in ``g_mesh_vertices``); 0 keeps the Python fallback.
    Pointer arguments are passed as raw addresses through ``c_void_p`` (
    cached argtypes are configured once) to keep the ctypes call overhead well
    below the 0.1 ms render budget.
    """
    global _NATIVE_SIG_FN
    if data.has_stroke and not data.uniform_stroke:
        return 0
    Q = _get_shared_points(root, data)
    if (Q.shape != (data.face_count, 16, 3)
            or Q.dtype is not np.dtype(np.float64)
            or not Q.flags.c_contiguous):
        Q = np.ascontiguousarray(Q, dtype=np.float64)
    base_rgb = data.base_rgb
    base_alpha = data.base_alpha
    if not base_rgb.flags.c_contiguous:
        base_rgb = np.ascontiguousarray(base_rgb, dtype=np.float64)
    if not base_alpha.flags.c_contiguous:
        base_alpha = np.ascontiguousarray(base_alpha, dtype=np.float64)
    if _NATIVE_SIG_FN is not fn:
        try:
            fn.restype = ctypes.c_int
            fn.argtypes = [
                ctypes.c_int, ctypes.c_int, ctypes.c_int,
                ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
                ctypes.c_int, ctypes.c_void_p,
                ctypes.c_double, ctypes.c_double, ctypes.c_double,
                ctypes.c_void_p,
                ctypes.c_double, ctypes.c_double, ctypes.c_double,
                ctypes.c_double, ctypes.c_int,
                ctypes.c_int, ctypes.c_double, ctypes.c_double,
                ctypes.c_double, ctypes.c_double, ctypes.c_double,
            ]
            _NATIVE_SIG_FN = fn
        except Exception:
            pass
    scale = screen_scale(width, height, viewport.height)
    rot = getattr(viewport, "rotation", None)
    if rot is not None:
        rot_arr = np.ascontiguousarray(
            np.asarray(rot, dtype=np.float64).reshape(3, 3))
        rot_addr = rot_arr.ctypes.data
        ox, oy, oz = viewport.frame_center
    else:
        rot_arr = None
        rot_addr = 0
        cx, cy = viewport.center
        ox, oy, oz = float(cx), float(cy), 0.0
    focal = float(getattr(viewport, "focal_distance", 0.0) or 0.0)
    expflag = 1 if getattr(viewport, "exponential", False) else 0
    light = getattr(viewport, "light_source", None)
    shaded = bool(data.shaded and light is not None)
    if shaded:
        light_arr = np.ascontiguousarray(
            np.asarray(light, dtype=np.float64)[:3])
        light_addr = light_arr.ctypes.data
    else:
        light_arr = None
        light_addr = 0
    if data.has_stroke:
        from real_time_manim.render.shapes.stroke import StrokeMixin
        unit_h = StrokeMixin._unit_frame_height()
        px_width = data.stroke_width_scalar * 0.01 * (height / unit_h)
        int_w = max(0.0, math.ceil(px_width - 1e-6) - 1.0)
        thickness = int_w + 1.0
        alpha_s = (min(1.0, px_width / thickness)
                   * data.stroke_alpha_scalar)
        if data.stroke_width_scalar <= 1e-9:
            alpha_s = 0.0
        half = thickness * 0.5
        sr, sg, sb = data.stroke_rgb_scalar
    else:
        alpha_s = half = 0.0
        sr = sg = sb = 0.0
    written = fn(
        data.face_count,
        data.grid_nu,
        data.grid_nv,
        Q.ctypes.data,
        base_rgb.ctypes.data,
        base_alpha.ctypes.data,
        1 if shaded else 0,
        light_addr,
        float(scale), float(width), float(height),
        rot_addr,
        float(ox), float(oy), float(oz),
        focal, expflag,
        1 if data.has_stroke else 0,
        float(sr), float(sg), float(sb),
        float(half), float(alpha_s),
    )
    return int(written) if (written is not None and int(written) > 0) else 0

def build_vertices(root, data, viewport, width, height):
    """Project and colour the Surface into one native mesh vertex array."""
    faces = data.faces
    f = data.face_count
    Q = _get_shared_points(root, data)
    if Q.shape != (f, 16, 3):
        return None
    corners = Q.reshape(f, 4, 4, 3)[:, :, 0, :]

    # Project the four corners of every quad.
    pts = corners.reshape(-1, 3)
    s = screen_scale(width, height, viewport.height)
    ox, oy, oz = viewport.frame_center
    rot = getattr(viewport, "rotation", None)
    if rot is not None:
        p = np.column_stack((pts[:, 0] - ox, pts[:, 1] - oy, pts[:, 2] - oz))
        q = p @ np.asarray(rot, dtype=np.float64).T
        qx, qy, rz = q[:, 0], q[:, 1], q[:, 2]
        dist = viewport.focal_distance
        if dist and abs(dist) > 1e-6:
            if getattr(viewport, "exponential", False):
                factor = np.exp(rz / dist)
                neg = rz < 0.0
                if np.any(neg):
                    denom = dist - rz[neg]
                    factor[neg] = np.where(
                        np.abs(denom) > 1e-6, dist / denom, 1.0)
            else:
                denom = dist - rz
                factor = np.where(np.abs(denom) > 1e-6, dist / denom, 1.0)
            qx = qx * factor
            qy = qy * factor
        px = width * 0.5 + qx * s
        py = height * 0.5 - qy * s
        zscale = (abs(dist) if dist and abs(dist) > 1e-6
                  else max(float(viewport.height), 1.0))
        depth = np.clip(0.5 - 0.5 * rz / zscale, 0.0, 1.0)
    else:
        cx, cy = viewport.center
        px = width * 0.5 + (pts[:, 0] - cx) * s
        py = height * 0.5 - (pts[:, 1] - cy) * s
        depth = np.full(len(pts), 0.5, dtype=np.float64)
    px = np.asarray(px, dtype=np.float32).reshape(f, 4)
    py = np.asarray(py, dtype=np.float32).reshape(f, 4)
    depth = np.asarray(depth, dtype=np.float32).reshape(f, 4)
    ndcx = (px / np.float32(width)) * np.float32(2.0) - np.float32(1.0)
    ndcy = (py / np.float32(height)) * np.float32(2.0) - np.float32(1.0)

    # Fill vertex colours.
    light = getattr(viewport, "light_source", None)
    sc = _shade_scratch(data)
    if data.shaded and light is not None:
        colors = _shaded_colors(data, Q, corners, light)
    else:
        colors = np.broadcast_to(data.base_rgb[:, None, :],
                                 (f, 4, 3))
    if data.buffer is None:
        data.buffer = np.empty((data.total_verts, 7), dtype=np.float32)
    buff = data.buffer
    fill = buff[:data.n_fill].reshape(f, 6, 7)
    idx = _TRI_ORDER
    fill[:, :, 0] = ndcx[:, idx]
    fill[:, :, 1] = ndcy[:, idx]
    fill[:, :, 2] = depth[:, idx]
    fill[:, :, 3:6] = colors[:, idx, :]
    fill[:, :, 6] = data.base_alpha[:, None]

    if data.has_stroke:
        wire = buff[data.n_fill:].reshape(f, 4, 6, 7)
        from real_time_manim.render.shapes.stroke import StrokeMixin
        unit_h = StrokeMixin._unit_frame_height()
        if data.uniform_stroke:
            px_width = (data.stroke_width_scalar * 0.01
                        * (height / unit_h))
            # Same subpixel band rule as the shade_in_3d stroke sender.
            int_w = max(0.0, math.ceil(px_width - 1e-6) - 1.0)
            thickness = int_w + 1.0
            alpha_s = (min(1.0, px_width / thickness)
                       * data.stroke_alpha_scalar)
            if data.stroke_width_scalar <= 1e-9:
                alpha_s = 0.0
            half = thickness * 0.5
            x1 = np.roll(px, -1, axis=1)
            y1 = np.roll(py, -1, axis=1)
            d1 = np.roll(depth, -1, axis=1)
            dx = x1 - px
            dy = y1 - py
            inv = half / np.maximum(np.hypot(dx, dy), 1e-9)
            nx = -dy * inv
            ny = dx * inv
            xs, ys, zs = sc["wire_xs"], sc["wire_ys"], sc["wire_zs"]
            np.add(px, nx, out=xs[:, :, 0])
            np.add(x1, nx, out=xs[:, :, 1])
            np.subtract(px, nx, out=xs[:, :, 2])
            xs[:, :, 3] = xs[:, :, 2]
            xs[:, :, 4] = xs[:, :, 1]
            np.subtract(x1, nx, out=xs[:, :, 5])
            np.add(py, ny, out=ys[:, :, 0])
            np.add(y1, ny, out=ys[:, :, 1])
            np.subtract(py, ny, out=ys[:, :, 2])
            ys[:, :, 3] = ys[:, :, 2]
            ys[:, :, 4] = ys[:, :, 1]
            np.subtract(y1, ny, out=ys[:, :, 5])
            np.subtract(depth, _WIRE_DEPTH_BIAS, out=zs[:, :, 0])
            np.subtract(d1, _WIRE_DEPTH_BIAS, out=zs[:, :, 1])
            zs[:, :, 2] = zs[:, :, 0]
            zs[:, :, 3] = zs[:, :, 0]
            zs[:, :, 4] = zs[:, :, 1]
            zs[:, :, 5] = zs[:, :, 1]
            xs *= 2.0 / width
            xs -= 1.0
            ys *= 2.0 / height
            ys -= 1.0
            wire[:, :, :, 0] = xs
            wire[:, :, :, 1] = ys
            wire[:, :, :, 2] = zs
            c0, c1, c2 = data.stroke_rgb_scalar
            wire[:, :, :, 3] = c0
            wire[:, :, :, 4] = c1
            wire[:, :, :, 5] = c2
            wire[:, :, :, 6] = alpha_s
        else:
            px_width = data.stroke_width * 0.01 * (height / unit_h)
            int_w = np.maximum(0.0, np.ceil(px_width - 1e-6) - 1.0)
            thickness = int_w + 1.0
            alpha = np.minimum(1.0, px_width / thickness) * data.stroke_alpha
            alpha = np.where(data.stroke_width > 1e-9, alpha, 0.0)
            half = thickness * 0.5

            x0 = px
            y0 = py
            x1 = np.roll(px, -1, axis=1)
            y1 = np.roll(py, -1, axis=1)
            d0 = depth
            d1 = np.roll(depth, -1, axis=1)
            dx = x1 - x0
            dy = y1 - y0
            inv = 1.0 / np.maximum(np.hypot(dx, dy), 1e-9)
            nx = -dy * inv * half[:, None]
            ny = dx * inv * half[:, None]

            ax0 = x0 + nx
            ay0 = y0 + ny
            ax1 = x0 - nx
            ay1 = y0 - ny
            bx0 = x1 + nx
            by0 = y1 + ny
            bx1 = x1 - nx
            by1 = y1 - ny
            z0 = d0 - _WIRE_DEPTH_BIAS
            z1 = d1 - _WIRE_DEPTH_BIAS
            xs = (ax0, bx0, ax1, ax1, bx0, bx1)
            ys = (ay0, by0, ay1, ay1, by0, by1)
            zs = (z0, z1, z0, z0, z1, z1)
            rgb = data.stroke_rgb[:, None, None, :]
            al = alpha[:, None, None]
            for j in range(6):
                wire[:, :, j, 0] = ((xs[j] / width) * 2.0 - 1.0)
                wire[:, :, j, 1] = ((ys[j] / height) * 2.0 - 1.0)
                wire[:, :, j, 2] = zs[j]
                wire[:, :, j, 3] = rgb[:, :, 0, 0]
                wire[:, :, j, 4] = rgb[:, :, 0, 1]
                wire[:, :, j, 5] = rgb[:, :, 0, 2]
                wire[:, :, j, 6] = al[:, :, 0]
    return data.total_verts, buff
