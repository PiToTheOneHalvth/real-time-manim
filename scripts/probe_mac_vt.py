#!/usr/bin/env python3
"""Probe the macOS zero-copy recording path (Metal -> VideoToolbox).

Run on a Mac with the native library built:

    python scripts/probe_mac_vt.py

It prints whether the Vulkan swapchain image can be exported as an
IOSurface-backed MTLTexture (the prerequisite for encoding without a CPU
readback) and how fast the macOS media engine encodes 1080p BGRA on this
machine.  No frame is recorded; the default recorder is untouched.

Exit code 0 when the export worked, 1 otherwise (the synthetic encode result
is informational either way).
"""
from __future__ import annotations

import ctypes
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import real_time_manim as rtm  # noqa: E402  (must precede any manim import)
from real_time_manim import BLUE, Square, Scene, Wait  # noqa: E402
from real_time_manim.record import scene_lifecycle  # noqa: E402
from real_time_manim.vulkan_bind import MLWindow  # noqa: E402

RESULT = {"mask": 0}


class Probe(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        self.add(Square(color=BLUE).set_fill(BLUE, 0.6))
        win.play(Wait(0.2))          # one present before exporting the texture

        probe = getattr(win.dll, "Vulkan_VTProbe", None)
        if probe is None:
            print("Vulkan_VTProbe is not exported: rebuild the native library "
                  "(bash native/build_mac.sh)")
            win.close()
            return
        probe.restype = ctypes.c_int
        probe.argtypes = []
        mask = int(probe())
        RESULT["mask"] = mask
        print("Vulkan_VTProbe  mask=0x%x" % mask)
        print("  swapchain export  : %s" % ("ok" if mask & 1 else "FAILED"))
        print("  IOSurface-backed  : %s" % ("yes" if mask & 2 else "no"))
        print("  hardware H.264    : %s" % ("yes" if mask & 4 else "no"))
        print("  synthetic encode  : %s" % ("ok" if mask & 8 else "FAILED"))
        win.close()


def main() -> int:
    MLWindow._hidden_default = True       # no window on the desktop
    scene_lifecycle(Probe())
    return 0 if RESULT["mask"] & 1 else 1


if __name__ == "__main__":
    raise SystemExit(main())
