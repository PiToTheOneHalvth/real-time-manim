"""The 9,800-face lathe as one depth-tested MeshBatch (RTM's fast 3D path).

Same camera, same 0.35 rad spin, same 60 frames as rtm_surf.py / CESurf.
The per-quad colours here are flat (no per-face shading), which is the point:
native depth + vertex colours instead of 9,800 painter faces.

Measured: 18.7 ms/frame end to end (1.1 s for the 60-frame clip), versus
~7.5 s/frame for ManimCE cairo and 4.17 s/frame for RTM's own Surface path.

Run:  python out/ce_bench/rtm_surf_mesh.py
"""
import os
import sys
import time

import numpy as np

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import real_time_manim  # noqa: F401
from real_time_manim import (  # noqa: E402
    DEGREES, TAU, Animation, ThreeDScene, VMobject, linear,
)
from real_time_manim.frames import FrameServer  # noqa: E402
from real_time_manim.mesh import MeshBatch  # noqa: E402
from real_time_manim.vulkan_bind import MLWindow  # noqa: E402

NU = int(os.environ.get("CE_NU", "140"))
NV = int(os.environ.get("CE_N", "70"))


def build():
    us = np.linspace(0.0, TAU, NU + 1)
    vs = np.linspace(0.0, TAU, NV + 1)
    U, V = np.meshgrid(us, vs, indexing="ij")
    r = 3.0 * (0.4 + 0.5 * np.sin(3 * U) ** 2)
    P = np.stack([r * np.cos(V), 2.6 * (U / TAU) - 1.3, r * np.sin(V)], axis=-1)
    quads = np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]],
                     axis=2).reshape(-1, 4, 3)
    checker = ((np.arange(NU)[:, None] + np.arange(NV)[None, :]) % 2).ravel()
    palette = np.array([[0.165, 0.627, 0.659], [0.114, 0.416, 0.549]])
    col = np.broadcast_to(palette[checker][:, None, :],
                          (len(checker), 4, 3)).copy()
    rgba = np.concatenate([col, np.ones((len(col), 4, 1))], axis=-1)
    mesh = MeshBatch()
    mesh.append(quads, rgba.astype(np.float32))
    return mesh, quads.copy()


class Spin(Animation):
    def __init__(self, mesh, base, angle=0.35, run_time=1.0):
        self.mesh = mesh
        self.angle = angle
        super().__init__(VMobject(), run_time=run_time, rate_func=linear)
        self.flat = base.reshape(-1, 3)

    def interpolate_mobject(self, alpha):
        a = self.angle * alpha
        c, s = np.cos(a), np.sin(a)
        x = self.flat[:, 0] * c - self.flat[:, 1] * s
        y = self.flat[:, 0] * s + self.flat[:, 1] * c
        self.flat[:, 0] = x
        self.flat[:, 1] = y
        self.mesh.quads[:] = self.flat.reshape(-1, 4, 3)


class MeshSurf(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        self.set_camera_orientation(phi=38 * DEGREES, theta=-74 * DEGREES)
        mesh, base = build()
        win.set_mesh(mesh)
        win.play(Spin(mesh, base))
        win.close()


if __name__ == "__main__":
    if "--record" in sys.argv:
        from real_time_manim.record import fast_record_scene

        out = os.path.join(_ROOT, "out", "bench", "surface", "rtm_mesh.mp4")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        t0 = time.time()
        result = fast_record_scene(MeshSurf, out, overwrite=True, jobs=1,
                                   verbose=False)
        dt = time.time() - t0
        frames = int(result.get("frames") or 0)
        print("[rtm] surf   %.2f s  (%.1f ms/frame, %d frames, %d quads)"
              % (dt, dt / max(1, frames) * 1000, frames, NU * NV))
    else:
        fs = FrameServer(MeshSurf)
        ts = np.linspace(0.05, 0.95, 10)
        fs.render_frame(float(ts[0]), readback=False)
        t0 = time.perf_counter()
        for t in ts[1:]:
            fs.render_frame(float(t), readback=False)
        ms = (time.perf_counter() - t0) / (len(ts) - 1) * 1000
        print("RTM MeshBatch %d quads: %.1f ms/frame" % (NU * NV, ms))
        fs.close()
