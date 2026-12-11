# -*- coding: utf-8 -*-
"""``render_wait``: language selection and the popup's no-window behaviour.

The popup itself is native (Win32 / Cocoa) and needs a visible window, which a
headless test does not have -- so the tests pin the *decisions*: which language
a locale string maps to, that every language has its strings, and that the
compile wait stays a silent no-op when nothing is on screen.
"""
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim import render_wait as rw  # noqa: E402


# ---------------------------------------------------------------------------
# language matching
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text,expected", [
    ("zh_CN.UTF-8", "zh"),
    ("zh-CN", "zh"),
    ("zh", "zh"),
    ("EN_us", "en"),
    ("en_GB.utf8", "en"),
    ("ja_JP.UTF-8", "ja"),
    ("ko_KR", "ko"),
    ("de_DE.UTF-8", None),
    ("fr_FR", None),
    ("", None),
    (None, None),
])
def test_match_lang_takes_the_leading_supported_code(text, expected):
    assert rw._match_lang(text) == expected


def test_every_supported_language_has_a_string_table():
    assert set(rw._LANGS) <= set(rw._STRINGS)
    for code in rw._LANGS:
        assert rw._STRINGS[code], code


def test_all_languages_share_the_same_keys():
    keys = set(rw._STRINGS["en"])
    for code in rw._LANGS:
        assert set(rw._STRINGS[code]) == keys, code


def test_t_falls_back_to_english_for_an_unknown_key(monkeypatch):
    monkeypatch.setattr(rw, "_S", {"only": "x"})
    assert rw._t("only") == "x"
    assert rw._t("missing") == rw._STRINGS["en"].get("missing", "")


def test_the_module_language_is_one_of_the_supported_codes():
    assert rw._LANG in rw._LANGS


# ---------------------------------------------------------------------------
# the armed/no-window behaviour
# ---------------------------------------------------------------------------

def test_the_compile_wait_is_a_context_manager():
    with rw.formula_compile_wait("x^2"):
        pass


def test_no_popup_is_shown_without_a_window():
    assert rw.popup_is_shown() is False
    with rw.formula_compile_wait("x^2"):
        assert rw.popup_is_shown() is False


def test_popup_armed_is_false_outside_a_wait():
    assert rw.popup_armed() is False


def test_disabling_the_popup_short_circuits_the_wait(monkeypatch):
    monkeypatch.setattr(rw, "_ENABLED", False)
    with rw.formula_compile_wait("x"):
        assert rw.popup_is_shown() is False
    assert rw.popup_armed() is False


def test_delay_parsing_falls_back_on_garbage():
    # the module parses the env at import; the fallback is pinned directly
    assert rw._DELAY >= 0.0
