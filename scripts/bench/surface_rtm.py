"""RTM twin of bench_scenes.py::CESurf — same 9,800-face Surface, same move.

Measured on the 16-core / Intel Arc iGPU machine, 1920x1080 @ 60 fps, 60 frames:

    ManimCE 0.21 (cairo)   ~7.5 s/frame   ~450 s   (from ce_surf_rot.log)
    RTM Surface             4.17 s/frame    250 s
    RTM MeshBatch (twin)   18.7 ms/frame     1.1 s   <- see rtm_surf_mesh.py

Run:  python out/ce_bench/rtm_surf.py            # per-frame, no encode
      python out/ce_bench/rtm_surf.py --record   # full mp4 + wall time
"""
import os
import sys
import time

import numpy as np

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
ROOT = _ROOT

import real_time_manim  # noqa: F401
from real_time_manim import (  # noqa: E402
    DEGREES, TAU, UP, Rotate, ThreeDScene, Surface,
)
from real_time_manim.frames import FrameServer  # noqa: E402
from real_time_manim.vulkan_bind import MLWindow  # noqa: E402

NU = int(os.environ.get("CE_NU", "140"))
NV = int(os.environ.get("CE_N", "70"))


class RTMSurf(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        self.set_camera_orientation(phi=38 * DEGREES, theta=-74 * DEGREES)
        surf = Surface(
            lambda u, v: [
                3.0 * np.cos(v) * (0.4 + 0.5 * np.sin(3 * u) ** 2),
                2.6 * (u / TAU) - 1.3,
                3.0 * np.sin(v) * (0.4 + 0.5 * np.sin(3 * u) ** 2),
            ],
            u_range=(0, TAU),
            v_range=(0, TAU),
            resolution=(NU, NV),
            fill_opacity=1.0,
        )
        surf.set_fill_by_checkerboard("#2aa0a8", "#1d6a8c")
        self.add(surf)
        win.play(Rotate(surf, angle=0.35, axis=UP, run_time=1.0))
        win.close()


if __name__ == "__main__":
    if "--record" in sys.argv:
        from real_time_manim.record import fast_record_scene

        out = os.path.join(ROOT, "out", "bench", "surface", "rtm_surf.mp4")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        t0 = time.time()
        result = fast_record_scene(RTMSurf, out, overwrite=True, jobs=1,
                                   verbose=False)
        dt = time.time() - t0
        frames = int(result.get("frames") or 0)
        print("[rtm] surf   %.2f s  (%.1f ms/frame, %d frames, %d faces)"
              % (dt, dt / max(1, frames) * 1000, frames, NU * NV))
    else:
        fs = FrameServer(RTMSurf)
        ts = np.linspace(0.05, 0.95, 10)
        fs.render_frame(float(ts[0]), readback=False)
        t0 = time.perf_counter()
        for t in ts[1:]:
            fs.render_frame(float(t), readback=False)
        ms = (time.perf_counter() - t0) / (len(ts) - 1) * 1000
        print("RTM Surface %d faces: %.0f ms/frame" % (NU * NV, ms))
        fs.close()
