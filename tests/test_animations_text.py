# -*- coding: utf-8 -*-
"""``TextDecimalNumber``: formatting, cache reuse and centre preservation.

The class wraps a ``Text`` around a formatted float and rebuilds its glyphs from
a per-(font, size) cache on every ``set_value``.  Fonts here are whatever the
system resolves for the default family; the tests only look at the glyph text
and the geometry, never at pixels, so they run headless.
"""
import os
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.animations.text import TextDecimalNumber  # noqa: E402


def _text_of(mob):
    """``Text.text`` -- the string the glyphs were built from."""
    return mob.text


def _make(number=0.0, places=2, **kwargs):
    TextDecimalNumber._value_cache.clear()
    return TextDecimalNumber(number, num_decimal_places=places, **kwargs)


def test_formats_with_the_requested_decimals():
    assert _text_of(_make(3.14159, 2)) == "3.14"
    assert _text_of(_make(3.14159, 0)) == "3"
    assert _text_of(_make(1, 3)) == "1.000"


def test_set_value_reformats_and_keeps_the_centre():
    mob = _make(1.5, 2).move_to([1.0, -0.5, 0.0])
    centre = np.array(mob.get_center(), dtype=float)
    mob.set_value(2.7)
    assert _text_of(mob) == "2.70"
    assert np.allclose(mob.get_center(), centre, atol=1e-9)
    assert mob.number == 2.7


def test_repeated_values_reuse_one_cache_entry():
    mob = _make(0.0, 2)
    cache = TextDecimalNumber._value_cache[
        TextDecimalNumber._cache_key(48, "Times New Roman", {})]
    assert len(cache) == 0          # the bucket exists, nothing cached yet

    mob.set_value(1.25)
    assert len(cache) == 1
    mob.set_value(2.5)
    assert len(cache) == 2
    mob.set_value(1.25)
    mob.set_value(1.25)
    assert len(cache) == 2


def test_set_value_shares_the_cache_between_instances():
    a = _make(0.0, 2)
    b = TextDecimalNumber(0.0, num_decimal_places=2)
    cache = TextDecimalNumber._value_cache[
        TextDecimalNumber._cache_key(48, "Times New Roman", {})]
    a.set_value(4.5)
    before = len(cache)
    b.set_value(4.5)
    assert len(cache) == before


def test_font_and_size_get_their_own_cache_bucket():
    TextDecimalNumber._value_cache.clear()
    TextDecimalNumber(0.0, font_size=24, font="Unifont")
    TextDecimalNumber(0.0, font_size=48, font="Unifont")
    keys = set(TextDecimalNumber._value_cache)
    assert TextDecimalNumber._cache_key(24, "Unifont", {}) in keys
    assert TextDecimalNumber._cache_key(48, "Unifont", {}) in keys


def test_the_glyph_count_follows_the_formatted_string():
    mob = _make(9.0, 2)
    assert len(mob.submobjects) == len("9.00")
    mob.set_value(1234.0)
    assert len(mob.submobjects) == len("1234.00")


def test_set_value_updates_the_text_attribute():
    # play()/cursor code reads mob.text, so it must not go stale
    mob = _make(1.0, 2)
    mob.set_value(7.125)
    assert mob.text == "7.12"


def test_set_value_returns_itself():
    mob = _make(0.0, 1)
    assert mob.set_value(2.0) is mob
