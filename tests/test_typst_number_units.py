"""Number unit labels must use the Typst-capable MathTex path.

``DecimalNumber._set_submobjects_from_number`` builds the main digits through
its configurable ``mob_class`` (``MathTex`` by default, which RTM's Typst
auto-route intercepts), but the unit part was hardcoded to
``SingleStringMathTex``, which bypasses that route and calls ``latex``.
That broke the wiki 10-LogBase clip (``LogBase(custom_labels=True)`` renders
``10^{-2}``-style labels through ``Integer(..., unit=...)``) on machines
without a TeX install.
"""
import pytest

import real_time_manim.window.mathtex  # noqa: F401  (installs the dispatch)
import real_time_manim.typst_support as ts
from real_time_manim import DecimalNumber, Integer, LogBase

pytestmark = pytest.mark.skipif(
    not ts.ENABLED, reason="typst layer disabled (RTM_TYPST=0 or typst missing)")


def test_integer_unit_skips_latex(monkeypatch):
    import manim.mobject.text.tex_mobject as tm

    calls = []
    orig = tm.tex_to_svg_file

    def counted(*args, **kwargs):
        calls.append(args[0] if args else kwargs.get("tex_string"))
        return orig(*args, **kwargs)

    monkeypatch.setattr(tm, "tex_to_svg_file", counted)

    labels = LogBase(custom_labels=True).get_custom_labels([0.01, 0.1, 1, 10])
    assert len(labels) == 4
    assert all(label.unit_sign is not None for label in labels)
    assert all(label.unit_sign.width > 0 for label in labels)

    n = DecimalNumber(1.5, unit="\mathrm{rad}", num_decimal_places=1)
    assert n.unit_sign is not None and n.unit_sign.width > 0

    integer = Integer(10, unit="^{2}")
    assert integer.unit_sign is not None and integer.unit_sign.width > 0

    assert calls == [], (
        "unit/ellipsis labels fell back to LaTeX: %r" % (calls,))
