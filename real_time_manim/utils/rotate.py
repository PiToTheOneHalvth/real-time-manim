"""Native in-place 2D rotation for the leaf fast path.

`Mobject.rotate` on a leaf with no explicit pivot is called once per mobject
per frame in a dense scene (800 circles in the bench).  The numpy version
spends ~10 us per call on min/max/dot/add overhead for a 32x3 array; the C
loop (``RotatePointsAboutCenter``) does the same arithmetic in well under a
microsecond.  The helper is registered by the window once the library is
loaded; without it (old DLL, non-Windows/Linux build) the numpy path stays.

The C loop fuses the second product into an FMA to match what BLAS does for
``points @ rot.T``.  That is an assumption about the numpy build, so
``set_rotate_z`` probes it: a helper that differs by even one ulp is dropped
and the numpy path is kept, which is why pixels and the byte-for-byte clip
comparisons never depend on it.
"""
from __future__ import annotations

import ctypes

import numpy as np

_rotate_z = None
_rotate_3d = None


def _reproduces_numpy(fn):
    """True when ``fn`` rotates like ``np.dot(points, rot.T)``, bit for bit.

    Mirrors the numpy fallback in ``_rotate_mobject_points`` exactly
    (``-= centre`` / ``dot`` / ``+= centre``) over a few sizes, because the
    inner-sum order is a property of the BLAS kernel, not of the point count.
    """
    from real_time_manim.manim.utils.space_ops import rotation_matrix

    rot = rotation_matrix(0.7331, np.array([0.0, 0.0, 1.0]))
    m00, m01 = float(rot[0][0]), float(rot[0][1])
    m10, m11 = float(rot[1][0]), float(rot[1][1])
    rng = np.random.default_rng(20241210)
    for count in (3, 8, 240, 1000):
        points = rng.uniform(-4.0, 4.0, size=(count, 3))
        points[:, 2] = 0.0

        ref = points.copy()
        centre = (ref.min(axis=0) + ref.max(axis=0)) / 2.0
        ref -= centre
        ref = np.dot(ref, rot.T)
        ref += centre

        got = points.copy()
        fn(got.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
           count, m00, m01, m10, m11)
        if not np.array_equal(ref, got):
            return False
    return True


def set_rotate_z(fn):
    """Register ``RotatePointsAboutCenter`` if it is bit-exact, else drop it."""
    global _rotate_z
    try:
        ok = _reproduces_numpy(fn)
    except Exception:
        ok = False
    _rotate_z = fn if ok else None
    return ok


def set_rotate_3d(fn):
    """Register the general 3D rotation helper (RotatePoints3D)."""
    global _rotate_3d
    _rotate_3d = fn
    return True


def rotate_points_3d(dst, src, count, rot, pivot):
    """Write ``(src - pivot) @ rot.T + pivot`` into ``dst`` via native C."""
    fn = _rotate_3d
    if fn is None:
        return False
    try:
        if (count <= 0 or dst.dtype != np.float64 or src.dtype != np.float64
                or not dst.flags.c_contiguous or not src.flags.c_contiguous
                or rot.dtype != np.float64 or not rot.flags.c_contiguous):
            return False
        fn(dst.ctypes.data, src.ctypes.data, int(count), rot.ctypes.data,
           float(pivot[0]), float(pivot[1]), float(pivot[2]))
        return True
    except Exception:
        return False


def rotate_points_z(points, m00, m01, m10, m11):
    """Rotate ``(n, 3)`` float64 ``points`` in place about their bbox centre.

    ``m00..m11`` are the upper-left 2x2 of a Z-axis rotation.  Returns True
    when the native helper did the work; the caller falls back to numpy for
    any other layout.  Kept to the bare minimum of checks: this runs once per
    mobject per frame.
    """
    fn = _rotate_z
    if fn is None:
        return False
    flags = points.flags
    if points.dtype != np.float64 or not flags.c_contiguous:
        return False
    # `points.ctypes.data` (an int) beats `data_as(POINTER(...))` by ~1 us per
    # call; this runs once per mobject per frame, so on an 800-circle scene the
    # difference is measurable.  The binding declares the argument as c_void_p.
    fn(points.ctypes.data, len(points), m00, m01, m10, m11)
    return True
