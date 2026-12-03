# -*- coding: utf-8 -*-
"""#120: a recorder's cleanup must not delete the shared media tree."""
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)


@pytest.fixture()
def media(tmp_path, monkeypatch):
    from manim import config
    from real_time_manim.vulkan_bind import MLWindow
    active = [w for w in MLWindow._registry
              if not getattr(w, "_closed", False)]
    if active:
        pytest.skip("one-window-per-process state left by an earlier test")
    root = tmp_path / "proj"
    root.mkdir()
    monkeypatch.chdir(root)
    media = root / "media"
    keep = media / "videos" / "bench" / "1080p60" / "partial_movie_files" / "CEAct1"
    keep.mkdir(parents=True)
    (keep / "keep.txt").write_text("other process", encoding="utf-8")
    tex = media / "Tex" / "cached.svg"
    tex.parent.mkdir(parents=True)
    tex.write_text("cache", encoding="utf-8")
    previous = config.media_dir
    config.media_dir = str(media)
    yield media, keep / "keep.txt", tex
    config.media_dir = previous


def _tiny_scene():
    import real_time_manim as rtm
    from real_time_manim.vulkan_bind import MLWindow, Wait

    class Tiny(rtm.Scene):
        def construct(self):
            win = MLWindow(1920, 1080, hidden=True)
            win.scene = self
            self.add(rtm.Circle(radius=0.5))
            win.play(Wait(0.05))
            win.close()

    return Tiny


def test_cleanup_keeps_other_processes_and_caches(media, tmp_path):
    pytest.importorskip("av")
    from real_time_manim.record import fast_record_scene

    media_dir, sentinel, tex = media
    out = tmp_path / "out.mp4"
    fast_record_scene(_tiny_scene(), str(out), fps=60, hidden=True,
                      overwrite=True, cleanup=True, verbose=False)
    assert out.exists() and out.stat().st_size > 1024
    assert sentinel.exists(), "cleanup deleted a concurrent render's file"
    assert tex.exists(), "cleanup deleted the shared formula cache"


def test_cleanup_false_leaves_paths_untouched(media, tmp_path):
    from manim import config
    from real_time_manim.record import fast_record_scene

    before = (config.video_dir, config.partial_movie_dir, config.log_dir)
    fast_record_scene(_tiny_scene(), str(tmp_path / "out2.mp4"), fps=60,
                      hidden=True, overwrite=True, cleanup=False,
                      verbose=False)
    assert (config.video_dir, config.partial_movie_dir,
            config.log_dir) == before
    assert media[1].exists()


def test_no_window_error_does_not_wipe_media(media, tmp_path):
    import real_time_manim as rtm
    from real_time_manim.record import fast_record_scene

    class NoWindow(rtm.Scene):
        def construct(self):
            self.add(rtm.Circle(radius=0.2))

    with pytest.raises(RuntimeError):
        fast_record_scene(NoWindow, str(tmp_path / "bad.mp4"), fps=60,
                          hidden=True, overwrite=True, cleanup=True,
                          verbose=False)
    assert media[1].exists()
    assert media[2].exists()
