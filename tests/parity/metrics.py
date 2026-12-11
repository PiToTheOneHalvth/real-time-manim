"""Frame metrics for RTM-vs-ManimCE comparisons.

Two frames of the same scene are never bit-identical across engines: Cairo
antialiases differently, stroke widths land on different sub-pixel coverage and
text hinting differs.  What must hold is that the *picture* agrees -- same ink
in the same place, within a tolerance.

The buckets are the ones the project has always used when judging a clip:

* ``identical`` -- bit-for-bit (only ever true RTM-vs-RTM).
* ``missing``   -- pixels lit in the reference but dark here (RTM losing ink is
  the failure mode that matters: a dropped shape, a vanished label).
* ``extra``     -- pixels lit here but dark in the reference (overdraw, a
  doubled stroke).
* ``ink``       -- total lit pixels, as a ratio (catches "dimmer everywhere").
* ``psnr``      -- dB over the whole frame, the coarse similarity number.

All of it is pure numpy so a unit test can feed synthetic frames.
"""
from __future__ import annotations

import numpy as np

#: A pixel counts as "lit" when its luma clears this (0-255).  The historical
#: harness used 55, which is where a 3b1b-grey stroke sits above the stage.
LIT = 55

#: Default tolerances.  They are deliberately loose enough for antialiasing and
#: tight enough that a dropped shape (thousands of pixels) always fails.
DEFAULTS = {
    "missing": 0.02,      # fraction of the reference's lit pixels
    "extra": 0.05,
    "ink": 0.12,          # |ratio - 1|
    "psnr": 22.0,         # dB, floor
}


def to_rgb(frame, width=None, height=None):
    """``(h, w, 3)`` uint8 from whatever a recorder handed over."""
    arr = np.asarray(frame)
    if arr.ndim == 1:
        if width and height:
            arr = arr.reshape(height, width, -1)
        else:
            arr = arr.reshape(-1, 4)
    if arr.ndim == 3 and arr.shape[-1] == 4:
        arr = arr[..., [2, 1, 0]]          # BGRA -> RGB
    elif arr.ndim == 3 and arr.shape[-1] == 3:
        pass
    return arr.astype(np.uint8, copy=False)


def luma(rgb):
    """Rec.601 luma, the same weights the wiki probes use."""
    r = rgb[..., 0].astype(np.float32)
    g = rgb[..., 1].astype(np.float32)
    b = rgb[..., 2].astype(np.float32)
    return 0.299 * r + 0.587 * g + 0.114 * b


def compare(reference, candidate, lit=LIT, width=None, height=None):
    """The raw numbers for one frame pair (see the module docstring).

    ``width``/``height`` let a caller pass a recorder's flat BGRA buffer; the
    frame size is the only thing a flat buffer cannot tell you.
    """
    ref = to_rgb(reference, width, height)
    cand = to_rgb(candidate, width, height)
    if ref.shape != cand.shape:
        raise ValueError("frame shapes differ: %s vs %s" % (ref.shape, cand.shape))
    ref_l = luma(ref)
    cand_l = luma(cand)
    ref_lit = ref_l > lit
    cand_lit = cand_l > lit
    n_ref = int(ref_lit.sum())
    diff = np.abs(ref.astype(np.int16) - cand.astype(np.int16))
    mse = float(np.mean((diff.astype(np.float64)) ** 2))
    psnr = float("inf") if mse == 0.0 else 10.0 * np.log10(255.0 * 255.0 / mse)
    return {
        "identical": bool(np.array_equal(ref, cand)),
        "max_diff": int(diff.max()) if diff.size else 0,
        "mean_diff": float(diff.mean()) if diff.size else 0.0,
        "psnr": psnr,
        "ink_ref": n_ref,
        "ink_cand": int(cand_lit.sum()),
        "ink_ratio": (float(cand_lit.sum()) / n_ref) if n_ref else (
            1.0 if not cand_lit.any() else float("inf")),
        "missing": float((ref_lit & ~cand_lit).sum()) / max(1, n_ref),
        "extra": float((cand_lit & ~ref_lit).sum()) / max(1, n_ref),
    }


def verdict(numbers, tolerances=None):
    """``(ok, {bucket: (passed, detail)})`` for one comparison."""
    tol = dict(DEFAULTS)
    if tolerances:
        tol.update(tolerances)
    checks = {}
    checks["missing"] = (
        numbers["missing"] <= tol["missing"],
        "%.4f%% of the reference ink absent (max %.2f%%)"
        % (numbers["missing"] * 100.0, tol["missing"] * 100.0))
    checks["extra"] = (
        numbers["extra"] <= tol["extra"],
        "%.4f%% extra ink (max %.2f%%)"
        % (numbers["extra"] * 100.0, tol["extra"] * 100.0))
    ratio = numbers["ink_ratio"]
    checks["ink"] = (
        abs(ratio - 1.0) <= tol["ink"],
        "ink x%.3f (want 1 +- %.2f)" % (ratio, tol["ink"]))
    checks["psnr"] = (
        numbers["psnr"] >= tol["psnr"],
        "%.1f dB (min %.1f)" % (numbers["psnr"], tol["psnr"]))
    return all(ok for ok, _ in checks.values()), checks
