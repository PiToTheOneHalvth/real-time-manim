# -*- coding: utf-8 -*-
"""Bloom/tonemap API and the identity contract."""
import os
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.window.core import (  # noqa: E402
    _POST_DEFAULTS,
    CoreMixin,
    _post_from_env,
)


class _Setter:
    def __init__(self):
        self.calls = []

    def __call__(self, *args):
        self.calls.append(args)


class _Dll:
    def __init__(self):
        self.SetPost = _Setter()


class _Win(CoreMixin):
    def __init__(self):
        self._post_params = dict(_POST_DEFAULTS)
        self._post_enabled = False
        self.dll = _Dll()


def test_defaults_are_off_until_set_post():
    win = _Win()
    assert win._post_enabled is False
    win.set_post()
    assert win._post_enabled is True
    args = win.dll.SetPost.calls[-1]
    assert args[0] == 1
    assert args[1] == pytest.approx(_POST_DEFAULTS["threshold"])
    assert args[2] == pytest.approx(_POST_DEFAULTS["knee"])
    assert args[3] == pytest.approx(_POST_DEFAULTS["bloom"])
    assert args[6] == 0                      # tonemap none


def test_omitted_values_are_kept():
    win = _Win()
    win.set_post(bloom=1.25, tonemap="aces")
    win.set_post(threshold=0.7)
    assert win._post_params["bloom"] == pytest.approx(1.25)
    assert win._post_params["tonemap"] == "aces"
    assert win._post_params["threshold"] == pytest.approx(0.7)
    assert win.dll.SetPost.calls[-1][6] == 1  # aces


def test_disable_keeps_the_look_for_reenable():
    win = _Win()
    win.set_post(bloom=0.9)
    win.set_post(False)
    assert win._post_enabled is False
    assert win.dll.SetPost.calls[-1][0] == 0
    win.set_post()
    assert win._post_enabled is True
    assert win._post_params["bloom"] == pytest.approx(0.9)


def test_unknown_tonemap_and_non_finite_raise():
    win = _Win()
    with pytest.raises(ValueError, match="unknown tonemap"):
        win.set_post(tonemap="filmic")
    with pytest.raises(ValueError, match="must be finite"):
        win.set_post(bloom=float("nan"))


def test_env_parsing(monkeypatch):
    for key in list(os.environ):
        if key.startswith("RTM_POST"):
            monkeypatch.delenv(key, raising=False)
    assert _post_from_env() is None

    monkeypatch.setenv("RTM_POST", "1")
    assert _post_from_env() == _POST_DEFAULTS

    monkeypatch.setenv("RTM_POST", "aces")
    monkeypatch.setenv("RTM_POST_BLOOM", "1.1")
    params = _post_from_env()
    assert params["tonemap"] == "aces"
    assert params["bloom"] == pytest.approx(1.1)

    monkeypatch.setenv("RTM_POST_BLOOM", "loud")
    with pytest.raises(ValueError, match="RTM_POST_BLOOM"):
        _post_from_env()


def test_identity_render_matches_post_off(tmp_path):
    """bloom=0 / tonemap=none must be bit-identical to the untouched path."""
    from PIL import Image

    try:
        import real_time_manim as rtm
        from real_time_manim.frames import FrameServer
        from real_time_manim.vulkan_bind import MLWindow
    except Exception as exc:                 # pragma: no cover
        pytest.skip("native window unavailable: %s" % exc)

    def scene(post):
        class S(rtm.Scene):
            def construct(self):
                win = MLWindow(1920, 1080, hidden=True)
                win.scene = self
                if post is not None:
                    win.set_post(**post)
                self.add(rtm.Circle(radius=0.7, color="#FFFFFF",
                                    fill_opacity=1.0, stroke_width=0))
                self.add(rtm.Rectangle(width=2.0, height=1.0,
                                       color="#808080", fill_opacity=1.0,
                                       stroke_width=0).move_to([0, -2.6, 0]))
        return S

    def render(name, post):
        out = os.path.join(str(tmp_path), name)
        srv = FrameServer(scene(post), hidden=True)
        try:
            srv.save_frame(0.0, out)
        except Exception as exc:             # pragma: no cover
            pytest.skip("native render unavailable: %s" % exc)
        finally:
            srv.close()
        return np.asarray(Image.open(out).convert("RGB"))

    off = render("off.png", None)
    ident = render("ident.png", dict(enabled=True, bloom=0.0,
                                     tonemap="none", exposure=1.0))
    assert np.array_equal(off, ident)
