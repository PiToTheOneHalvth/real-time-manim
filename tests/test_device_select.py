# -*- coding: utf-8 -*-
"""GPU selection: ``RTM_VULKAN_DEVICE`` is the one knob behind every entry point.

The native picker (``native/vulkan_init.c:PickPhysicalDevice``) reads the
variable at init; these tests pin the Python side that sets it -- MLWindow,
the recorders, FrameServer -- and that a library call does not leak the choice.
"""
import inspect
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.record import (  # noqa: E402
    _device_selection,
    fast_record_scene,
    record_scene,
)
from real_time_manim.window.core import CoreMixin, _set_device_env  # noqa: E402


def test_none_leaves_the_process_default(monkeypatch):
    monkeypatch.delenv("RTM_VULKAN_DEVICE", raising=False)
    _set_device_env(None)
    assert "RTM_VULKAN_DEVICE" not in os.environ


def test_spec_sets_the_variable(monkeypatch):
    monkeypatch.delenv("RTM_VULKAN_DEVICE", raising=False)
    _set_device_env("5080")
    assert os.environ["RTM_VULKAN_DEVICE"] == "5080"
    _set_device_env(0)
    assert os.environ["RTM_VULKAN_DEVICE"] == "0"


def test_selection_context_restores_the_previous_value(monkeypatch):
    monkeypatch.setenv("RTM_VULKAN_DEVICE", "integrated")
    with _device_selection("5080"):
        assert os.environ["RTM_VULKAN_DEVICE"] == "5080"
    assert os.environ["RTM_VULKAN_DEVICE"] == "integrated"


def test_selection_context_clears_what_it_set(monkeypatch):
    monkeypatch.delenv("RTM_VULKAN_DEVICE", raising=False)
    with _device_selection("discrete"):
        assert os.environ["RTM_VULKAN_DEVICE"] == "discrete"
    assert "RTM_VULKAN_DEVICE" not in os.environ


def test_selection_context_without_a_spec_is_a_no_op(monkeypatch):
    monkeypatch.delenv("RTM_VULKAN_DEVICE", raising=False)
    with _device_selection(None):
        assert "RTM_VULKAN_DEVICE" not in os.environ


def test_every_entry_point_exposes_the_kwarg():
    # `frames.py` wraps MLWindow.__init__ at import time to capture the window
    # (`*args, **kwargs` forwarder), so inspect the implementation the wrapper
    # calls -- that is the signature the wrapper forwards to.
    assert "device" in inspect.signature(CoreMixin.__init__).parameters
    assert "device" in inspect.signature(fast_record_scene).parameters
    assert "device" in inspect.signature(record_scene).parameters
