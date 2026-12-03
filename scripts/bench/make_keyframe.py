#!/usr/bin/env python3
"""Write the 1600x900 still used by the image benchmarks.

The image content does not matter for the measurement (a texture uploads once
and the GPU scales it); this keeps the harness self-contained instead of
depending on a cached fractal field under examples/.

    python tools/bench/make_keyframe.py
    -> out/bench/images/fractal_key.png
"""
from __future__ import annotations

import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "out", "bench", "images")

W, H = 1600, 900
MAXIT = 300
RE0, RE1 = -2.06, 0.53
IM0, IM1 = -1.18, 1.18


def escape_time() -> np.ndarray:
    xs = np.linspace(RE0, RE1, W, dtype=np.float32)
    ys = np.linspace(IM0, IM1, H, dtype=np.float32)
    re, im = np.meshgrid(xs, ys)
    zr = np.zeros_like(re)
    zi = np.zeros_like(im)
    esc = np.full(re.shape, float(MAXIT), dtype=np.float32)
    alive = np.ones(re.shape, dtype=bool)
    for n in range(1, MAXIT + 1):
        zr, zi = zr * zr - zi * zi + re, 2.0 * zr * zi + im
        m2 = zr * zr + zi * zi
        newly = alive & (m2 > 256.0)
        if newly.any():
            esc[newly] = n + 1 - np.log2(np.log2(m2[newly]) * 0.5)
        alive &= ~newly
        if not alive.any():
            break
    return esc


def colourise(esc: np.ndarray) -> np.ndarray:
    mu = np.clip(esc, 0, MAXIT)
    t = np.clip((mu / (mu + 6.5)) ** 2.1, 0, 1)
    stops = np.array([
        [0.000, 0.000, 0.000],
        [0.071, 0.227, 0.322],
        [0.090, 0.714, 0.812],
        [0.129, 0.478, 0.784],
        [0.937, 0.325, 0.173],
        [1.000, 0.941, 0.000],
    ])
    pos = np.linspace(0, 1, len(stops))
    out = np.stack([np.interp(t, pos, stops[:, i]) for i in range(3)], axis=-1)
    inside = esc >= MAXIT
    out[inside] = 0.0
    return out


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    rgb = (colourise(escape_time()) * 255).astype(np.uint8)
    path = os.path.join(OUT, "fractal_key.png")
    Image.fromarray(rgb, "RGB").save(path)
    print("wrote", path, rgb.shape)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
