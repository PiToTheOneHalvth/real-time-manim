"""ManimCE side of the benchmark: the same act-1 stills + a Surface cost test."""
import os
import time

from manim import *
from manim import tempconfig

BG = "#070b14"


class CEAct1(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG
        title = Text("The Mandelbrot set", font="Cambria", font_size=46, color="#efe9dc")
        title.to_corner(UL, buff=0.62)
        sub = Text("in four dimensions", font="Cambria", font_size=26, color="#7b93a6")
        sub.next_to(title, DOWN, buff=0.12, aligned_edge=LEFT)
        img = ImageMobject("out/bench/hero.png")
        img.scale_to_fit_width(8.0)
        img.move_to(ORIGIN)
        eq = MathTex(r"z_{n+1} = z_n^2 + c", font_size=40, color="#f2c66d")
        eq.to_corner(DR, buff=0.62)
        cap = Text(
            "c \u2208 \u2102 \u2014 keep the orbit of 0 bounded",
            font="Cambria", font_size=25, color="#7b93a6",
        )
        cap.to_corner(DL, buff=0.62)

        self.play(FadeIn(title), FadeIn(sub), run_time=1.1)
        self.play(FadeIn(img), run_time=1.3)
        self.play(FadeIn(eq), run_time=0.8)
        self.play(FadeIn(cap), run_time=0.8)
        self.play(self.camera.frame.animate.scale(1 / 1.04), run_time=4.2)
        self.play(FadeOut(cap), run_time=0.6)


class CESurf(ThreeDScene):
    """A lathe-like Surface, the closest CE analogue of the MeshBatch."""

    def construct(self):
        n_u = int(os.environ.get("CE_NU", "140"))
        n_v = int(os.environ.get("CE_N", "70"))
        self.set_camera_orientation(phi=38 * DEGREES, theta=-74 * DEGREES)
        surf = Surface(
            lambda u, v: [
                3.0 * np.cos(v) * (0.4 + 0.5 * np.sin(3 * u) ** 2),
                2.6 * (u / TAU) - 1.3,
                3.0 * np.sin(v) * (0.4 + 0.5 * np.sin(3 * u) ** 2),
            ],
            u_range=(0, TAU),
            v_range=(0, TAU),
            resolution=(n_u, n_v),
            fill_opacity=1.0,
        )
        surf.set_fill_by_checkerboard("#2aa0a8", "#1d6a8c")
        self.add(surf)
        self.play(Rotate(surf, angle=0.35, axis=UP), run_time=1.0)


if __name__ == "__main__":
    media = os.environ.get("CE_SURF_MEDIA") or os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "out", "bench", "ce_surface")
    os.makedirs(media, exist_ok=True)
    t0 = time.time()
    with tempconfig({
        "pixel_width": 1920,
        "pixel_height": 1080,
        "frame_rate": 60,
        "media_dir": media,
        "output_file": "CESurf",
        "format": "mp4",
        "write_to_movie": True,
        "disable_caching": True,
        "preview": False,
        "progress_bar": "none",
        "verbosity": "ERROR",
    }):
        CESurf().render()
    dt = time.time() - t0
    print("[ce] surf     %.2f s  (%.1f ms/frame, 60 frames)" % (dt, dt / 60 * 1000))
