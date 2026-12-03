# -*- coding: utf-8 -*-
"""MLWindow is a context manager and closes on exit."""
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)


def test_context_manager_closes_the_window():
    try:
        from real_time_manim.vulkan_bind import MLWindow
        win = MLWindow(1920, 1080, hidden=True)
    except Exception as exc:      # pragma: no cover
        pytest.skip("native window unavailable: %s" % exc)
    # The fixture above already created one; close it and test the protocol.
    win.close()
    with MLWindow(1920, 1080, hidden=True) as w:
        assert w is not None
        assert not w._closed
    assert w._closed
