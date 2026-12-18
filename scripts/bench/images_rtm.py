"""RTM: one 1600x900 fractal image (+ optional scrim), 4 s at 1080p60."""
from __future__ import annotations

import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

import real_time_manim as rtm  # noqa: E402
from real_time_manim import ImageMobject, Scene, Text, WHITE, Wait  # noqa: E402
from real_time_manim.record import fast_record_scene  # noqa: E402
from real_time_manim.vulkan_bind import MLWindow  # noqa: E402

OUT = os.path.join(ROOT, "out", "bench", "images")
os.makedirs(OUT, exist_ok=True)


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
            win = MLWindow(1920, 1080)
            win.scene = self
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
            win.play(Wait(4.0))
            win.close()
    return Img


if __name__ == "__main__":
    jobs_env = os.environ.get("RTM_JOBS")
    jobs = None
    if jobs_env:
        jobs = jobs_env if jobs_env == "auto" else int(jobs_env)
    crf = os.environ.get("RTM_CRF")
    crf = int(crf) if crf else None
    for name, flag in (("img", False), ("img_scrim", True)):
        t0 = time.time()
        fast_record_scene(make(flag), os.path.join(OUT, "rtm_" + name + ".mp4"),
                          overwrite=True, cleanup=False, verbose=False,
                          jobs=jobs, crf=crf)
        dt = time.time() - t0
        print("[rtm] %-9s %.2f s  (%.0f ms/frame)" % (name, dt, dt / 240 * 1000))
