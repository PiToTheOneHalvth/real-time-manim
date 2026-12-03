"""CE: one 1600x900 fractal image (+ optional scrim), 4 s at 1080p60."""
from __future__ import annotations

import os
import sys
import time

import numpy as np
from manim import ImageMobject, Scene, Text, WHITE, tempconfig

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "out", "bench", "images")
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080


def scrim(w=480, h=270):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = xx / (w - 1.0) * 2 - 1
    ny = yy / (h - 1.0) * 2 - 1
    r = np.sqrt((nx * 0.92) ** 2 + (ny * 0.72) ** 2)
    a = np.clip(0.6 * np.clip((r - 0.3) / 0.95, 0, 1) ** 2 * (3 - 2 * np.clip((r - 0.3) / 0.95, 0, 1)), 0, 0.7)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., 3] = (a * 255).astype(np.uint8)
    return out


def make(scrim_on):
    class Img(Scene):
        def construct(self):
            self.always_update_mobjects = True
            img = ImageMobject(os.path.join(OUT, "fractal_key.png"))
            img.height = 8.0
            self.add(img)
            if scrim_on:
                s = ImageMobject(scrim())
                s.width = 14.222
                s.height = 8.0
                self.add(s)
            cap = Text("texture workload", font="Cambria", font_size=24, color=WHITE)
            cap.to_corner([-1, -1, 0], buff=0.5)
            self.add(cap)

            def grow(m, dt):
                m.height = m.height * (1.0 + 0.03 * dt)
            img.add_updater(grow)
            self.wait(4.0)
    return Img


if __name__ == "__main__":
    for name, flag in (("img", False), ("img_scrim", True)):
        media = os.path.join(OUT, "ce_img_" + name)
        os.makedirs(media, exist_ok=True)
        t0 = time.time()
        with tempconfig({
            "pixel_width": W, "pixel_height": H, "frame_rate": 60,
            "media_dir": media, "output_file": name, "format": "mp4",
            "write_to_movie": True, "disable_caching": True,
            "preview": False, "progress_bar": "none", "verbosity": "ERROR",
        }):
            make(flag)().render()
        dt = time.time() - t0
        print("[ce] %-9s %.2f s  (%.0f ms/frame)" % (name, dt, dt / 240 * 1000))
