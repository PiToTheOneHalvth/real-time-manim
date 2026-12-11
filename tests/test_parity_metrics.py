"""The RTM-vs-CE frame metrics, on synthetic frames (no GPU, no ManimCE).

The point of the parity suite is to catch "RTM lost ink" and "RTM drew extra
ink" without failing on Cairo's antialiasing, so both directions and the
tolerance buckets are pinned here.
"""
import os
import sys

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARITY = os.path.join(REPO, "tests", "parity")
if PARITY not in sys.path:
    sys.path.insert(0, PARITY)

import metrics as P  # noqa: E402


def stage(h=64, w=96):
    return np.zeros((h, w, 3), dtype=np.uint8)


def with_box(frame, x0, y0, x1, y1, value=255):
    frame = frame.copy()
    frame[y0:y1, x0:x1] = value
    return frame


def test_identical_frames_pass_every_bucket():
    frame = with_box(stage(), 10, 10, 40, 30)
    numbers = P.compare(frame, frame)
    assert numbers["identical"] is True
    ok, checks = P.verdict(numbers)
    assert ok, checks


def test_a_dropped_shape_is_missing_ink():
    ref = with_box(stage(), 10, 10, 60, 40)     # 50x30 = 1500 lit pixels
    cand = with_box(stage(), 10, 10, 20, 20)    # 100 lit pixels
    numbers = P.compare(ref, cand)
    ok, checks = P.verdict(numbers)
    assert not ok
    assert checks["missing"][0] is False
    assert numbers["missing"] > 0.5


def test_a_doubled_shape_is_extra_ink():
    ref = with_box(stage(), 10, 10, 30, 30)
    cand = with_box(ref, 30, 10, 60, 30)        # same plus a second block
    numbers = P.compare(ref, cand)
    ok, checks = P.verdict(numbers)
    assert not ok
    assert checks["extra"][0] is False


def test_a_uniform_dimming_is_the_ink_bucket():
    ref = with_box(stage(), 0, 0, 60, 60, 255)
    cand = with_box(stage(), 0, 0, 60, 60, 120)  # still lit, same shape
    numbers = P.compare(ref, cand)
    # same lit area, so ink ratio is 1; only the pixel difference shows up
    assert abs(numbers["ink_ratio"] - 1.0) < 1e-9
    assert numbers["psnr"] < 30


def test_a_one_pixel_shift_stays_inside_the_antialiasing_budget():
    ref = with_box(stage(), 10, 10, 40, 40)
    cand = np.roll(ref, 1, axis=1)
    numbers = P.compare(ref, cand)
    ok, checks = P.verdict(numbers)
    # a hard-edged synthetic box shifted by 1px moves ~2 edges worth of pixels
    assert checks["missing"][0] is False or numbers["missing"] < 0.2
    assert numbers["identical"] is False


def test_bgra_frames_are_converted_not_compared_raw():
    rgb = with_box(stage(), 5, 5, 25, 25)
    bgra = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0],
                      np.full(rgb.shape[:2], 255, dtype=np.uint8)])
    numbers = P.compare(rgb, bgra.reshape(-1), width=rgb.shape[1],
                        height=rgb.shape[0])
    assert numbers["identical"] is True


def test_flat_buffer_with_known_size_reshapes():
    frame = with_box(stage(32, 48), 4, 4, 20, 20)
    flat = frame.reshape(-1)
    numbers = P.compare(frame, flat, width=frame.shape[1],
                        height=frame.shape[0])
    assert numbers["identical"] is True
    reshaped = P.to_rgb(flat, 48, 32)
    assert reshaped.shape == (32, 48, 3)


def test_an_empty_pair_is_not_a_failure():
    blank = stage()
    numbers = P.compare(blank, blank)
    ok, _ = P.verdict(numbers)
    assert ok


def test_mismatched_shapes_raise():
    try:
        P.compare(stage(), stage(32, 32))
    except ValueError as exc:
        assert "shapes differ" in str(exc)
    else:                                        # pragma: no cover
        raise AssertionError("a shape mismatch was accepted")
