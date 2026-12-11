# -*- coding: utf-8 -*-
"""``background_color``: mean-colour fallback for background-image strokes.

``VectorField`` draws its lines with a *background image* and a white stroke;
Cairo tints them per pixel, RTM can only tint the whole stroke, so it uses the
image's mean colour.  The tests pin the averaging (alpha-aware), the cache and
the "no image / dead image / unhashable image" fallbacks.
"""
import gc
import os
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from PIL import Image  # noqa: E402

from real_time_manim import background_color as bg  # noqa: E402


@pytest.fixture(autouse=True)
def _clear_cache():
    bg._cache.clear()
    yield
    bg._cache.clear()


def _image(colour, size=(4, 4), alpha=255):
    img = Image.new("RGBA", size, tuple(colour) + (alpha,))
    return img


def test_mean_colour_of_a_flat_image():
    rgb = bg.image_mean_rgb(_image((200, 100, 50)))
    assert rgb == pytest.approx((200 / 255, 100 / 255, 50 / 255), abs=1e-6)


def test_transparent_pixels_are_ignored():
    img = Image.new("RGBA", (2, 1))
    img.putpixel((0, 0), (255, 0, 0, 255))
    img.putpixel((1, 0), (0, 0, 255, 0))       # fully transparent
    rgb = bg.image_mean_rgb(img)
    assert rgb == pytest.approx((1.0, 0.0, 0.0), abs=1e-6)


def test_fully_transparent_image_has_no_colour():
    assert bg.image_mean_rgb(_image((10, 20, 30), alpha=0)) is None


def test_the_result_is_cached_per_image_object():
    img = _image((1, 2, 3))
    first = bg.image_mean_rgb(img)
    second = bg.image_mean_rgb(img)
    assert first == second
    assert list(bg._cache.values())[0][1] == first


def test_a_new_image_object_gets_its_own_entry():
    a, b = _image((1, 0, 0)), _image((0, 1, 0))
    bg.image_mean_rgb(a)
    bg.image_mean_rgb(b)
    assert len(bg._cache) == 2


def test_a_collected_image_drops_its_cache_entry():
    img = _image((5, 5, 5))
    bg.image_mean_rgb(img)
    assert len(bg._cache) == 1
    del img
    gc.collect()
    assert bg._cache == {}


def test_mobject_without_a_background_image_returns_none():
    class Plain:
        pass

    assert bg.background_image_rgb(Plain()) is None


def test_mobject_with_an_empty_background_image_returns_none():
    class Empty:
        def get_background_image(self):
            return None

    assert bg.background_image_rgb(Empty()) is None


def test_getter_that_raises_returns_none():
    class Broken:
        def get_background_image(self):
            raise RuntimeError("no image")

    assert bg.background_image_rgb(Broken()) is None


def test_mobject_with_an_image_returns_its_mean():
    class Painted:
        def __init__(self, img):
            self._img = img

        def get_background_image(self):
            return self._img

    rgb = bg.background_image_rgb(Painted(_image((0, 0, 120))))
    assert rgb == pytest.approx((0.0, 0.0, 120 / 255), abs=1e-6)


def test_an_image_that_cannot_be_converted_returns_none():
    class NotAnImage:
        def convert(self, mode):
            raise ValueError("nope")

    assert bg.image_mean_rgb(NotAnImage()) is None


def test_a_non_weakrefable_image_is_not_cached():
    class Slotted:
        __slots__ = ()

        def convert(self, mode):
            return Image.new("RGBA", (2, 2), (9, 9, 9, 255))

    img = Slotted()
    assert bg.image_mean_rgb(img) == pytest.approx((9 / 255,) * 3, abs=1e-6)
    assert bg._cache == {}
