# -*- coding: utf-8 -*-
"""``contact_sheet``: sampling, tiling and cleanup (no window / no GPU).

The function builds a :class:`~real_time_manim.frames.FrameServer` and asks it
for frames, so the tests inject a stand-in server: what is pinned here is the
sampling grid, the clamping, the tile geometry, the label band and the fact that
the server is always closed.
"""
import os
import sys

import pytest
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim import frames as frames_mod  # noqa: E402
from real_time_manim.storyboard import BG, contact_sheet  # noqa: E402


class FakeServer:
    """Records the requested timestamps and writes a tiny PNG per frame."""

    instances = []
    duration = 10.0

    def __init__(self, scene=None):
        self.scene = scene
        self.calls = []
        self.closed = False
        self.fail_at = None
        type(self).instances.append(self)

    def save_frame(self, t, path, quality=6):
        if self.fail_at is not None and len(self.calls) >= self.fail_at:
            raise RuntimeError("boom")
        Image.new("RGB", (64, 36), (10, 20, 30)).save(path)
        self.calls.append((t, path, quality))
        return path

    def close(self):
        self.closed = True


@pytest.fixture()
def fake_server(monkeypatch):
    FakeServer.instances = []
    monkeypatch.setattr(frames_mod, "FrameServer", FakeServer)
    return FakeServer


def test_defaults_sample_eight_frames_for_a_short_scene(fake_server, tmp_path):
    FakeServer.duration = 10.0
    out = tmp_path / "sheet.png"
    assert contact_sheet(object, None, str(out), verbose=False) == str(out)

    calls = fake_server.instances[-1].calls
    assert len(calls) == 8
    assert calls[0][0] == 0.0
    assert calls[-1][0] == pytest.approx(10.0)
    # evenly spaced
    steps = [b[0] - a[0] for a, b in zip(calls, calls[1:])]
    assert max(steps) - min(steps) < 1e-9
    assert out.exists()


def test_defaults_sample_twelve_frames_for_a_long_scene(fake_server, tmp_path):
    FakeServer.duration = 25.0
    contact_sheet(object, None, str(tmp_path / "s.png"), verbose=False)
    times = [t for t, _, _ in fake_server.instances[-1].calls]
    assert len(times) == 12
    assert times[0] == 0.0
    assert times[-1] == pytest.approx(25.0)


def test_explicit_times_are_kept_and_clamped(fake_server, tmp_path):
    FakeServer.duration = 5.0
    contact_sheet(object, [-1.0, 2.5, 99.0], str(tmp_path / "s.png"),
                  verbose=False)
    times = [t for t, _, _ in fake_server.instances[-1].calls]
    assert times == [0.0, 2.5, 5.0]


def test_quality_is_forwarded(fake_server, tmp_path):
    contact_sheet(object, [0.0], str(tmp_path / "s.png"), quality=9,
                  verbose=False)
    assert fake_server.instances[-1].calls[0][2] == 9


def test_tile_geometry_and_label_band(fake_server, tmp_path):
    out = tmp_path / "s.png"
    contact_sheet(object, [0, 1, 2, 3], str(out), cols=3, cell_width=64,
                  gap=6, pad=8, labels=True, verbose=False)
    with Image.open(out) as img:
        cw, ch = 64, 36
        label_h = 20
        assert img.size == (2 * 8 + 3 * cw + 2 * 6,
                            2 * 8 + 2 * (ch + label_h) + 6)


def test_labels_off_removes_the_band(fake_server, tmp_path):
    out = tmp_path / "s.png"
    contact_sheet(object, [0, 1, 2, 3], str(out), cols=3, cell_width=64,
                  gap=6, pad=8, labels=False, verbose=False)
    with Image.open(out) as img:
        assert img.size == (2 * 8 + 3 * 64 + 2 * 6, 2 * 8 + 2 * 36 + 6)


def test_single_column_stacks_every_cell(fake_server, tmp_path):
    out = tmp_path / "s.png"
    contact_sheet(object, [0, 1, 2], str(out), cols=1, cell_width=40,
                  gap=4, pad=2, labels=False, verbose=False)
    with Image.open(out) as img:
        # 36 * 40/64 = 22.5 -> Pillow's round() keeps 22
        assert img.size == (2 * 2 + 40, 2 * 2 + 3 * 22 + 2 * 4)


def test_creates_missing_directories(fake_server, tmp_path):
    out = tmp_path / "a" / "b" / "sheet.png"
    contact_sheet(object, [0.0], str(out), verbose=False)
    assert out.exists()


def test_rejects_zero_columns(fake_server, tmp_path):
    with pytest.raises(ValueError):
        contact_sheet(object, [0.0], str(tmp_path / "s.png"), cols=0,
                      verbose=False)


def test_rejects_an_empty_time_list(fake_server, tmp_path):
    with pytest.raises(ValueError):
        contact_sheet(object, [], str(tmp_path / "s.png"), verbose=False)


def test_server_is_closed_even_when_a_frame_fails(fake_server, tmp_path):
    server_holder = {}

    class Failing(FakeServer):
        def __init__(self, scene=None):
            super().__init__(scene)
            server_holder["server"] = self
            self.fail_at = 1

    frames_mod.FrameServer = Failing
    with pytest.raises(RuntimeError):
        contact_sheet(object, [0.0, 1.0], str(tmp_path / "s.png"),
                      verbose=False)
    assert server_holder["server"].closed


def test_verbose_prints_the_layout(fake_server, tmp_path, capsys):
    contact_sheet(object, [0, 1, 2, 3], str(tmp_path / "s.png"), cols=2,
                  verbose=True)
    printed = capsys.readouterr().out
    assert "4 frames" in printed
    assert "2x2" in printed


def test_background_colour_is_the_sheet_margin(fake_server, tmp_path):
    out = tmp_path / "s.png"
    contact_sheet(object, [0], str(out), cols=1, cell_width=64, pad=4,
                  labels=False, gap=0, verbose=False)
    with Image.open(out) as img:
        assert img.convert("RGB").getpixel((0, 0)) == BG
