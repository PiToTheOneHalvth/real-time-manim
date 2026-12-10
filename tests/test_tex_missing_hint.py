# -*- coding: utf-8 -*-
"""A missing TeX install must say what to install, not name a binary.

`Tex`/`MathTex` shell out to `latex` and `dvisvgm`; without them manim raised
``FileNotFoundError: 'latex'`` from inside ``subprocess``, which tells a user
nothing about the fix (and the scene is dead at that point).  RTM wraps the
call and raises a RuntimeError that lists the per-platform installs and the
Typst alternative.
"""
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.manim.utils import tex_file_writing as tfw  # noqa: E402


def test_a_missing_binary_becomes_an_install_hint():
    with pytest.raises(RuntimeError) as info:
        tfw._run_tex_tool(["rtm-definitely-not-a-real-binary"])
    message = str(info.value)
    assert "was not found" in message
    assert "texlive" in message or "mactex" in message
    assert "typst" in message


def test_the_hint_names_the_missing_binary_and_the_alternatives():
    hint = tfw._missing_tex_hint(FileNotFoundError(2, "No such file", "latex"))
    assert hint.startswith("latex was not found")
    assert "dvisvgm" in hint
    assert "real-time-manim[typst]" in hint


def test_the_hint_survives_an_exception_without_a_filename():
    hint = tfw._missing_tex_hint(FileNotFoundError("boom"))
    assert "was not found" in hint
