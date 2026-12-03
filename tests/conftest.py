"""Pin the import order for the whole suite.

RTM installs its bundled ManimCE under ``sys.modules["manim"]`` **only if that
name is still free** (see ``real_time_manim/__init__.py``).  A site-packages
ManimCE is present in many environments, so any test module that happens to
import ``manim`` before ``real_time_manim`` silently makes RTM drive the
*external* copy instead of the bundled, patched one -- and the suite then fails
depending on collection order (historically: ``test_bundled_manim``,
``test_gap_transform_motion``, ``test_phase5_tools`` flaked at random).

Importing ``real_time_manim`` here, before any test module is collected, makes
the bundled copy win deterministically for every test.
"""

import real_time_manim  # noqa: F401  -- must run before test collection

import pytest


def _live_windows():
    """Every MLWindow registered and not yet closed (the process slot holders)."""
    try:
        from real_time_manim.vulkan_bind import MLWindow
    except Exception:                          # pragma: no cover -- pinned above
        return []
    return [w for w in MLWindow._registry if not getattr(w, "_closed", False)]


def _reap_windows(protected=()):
    """Close every live window still holding the one-per-process slot.

    ``protected`` is a set of ``id()``s to leave alone: module-scoped fixtures
    share one window across their tests on purpose, so only windows that were
    NOT already live when the test started may be reaped.
    """
    for win in _live_windows():
        if id(win) in protected:
            continue
        # a deferred close (FrameServer keep-alive) would return early and
        # leave the native surface running while the registry slot frees;
        # at a test boundary the window must actually die
        try:
            win._defer_close = False
        except Exception:
            pass
        try:
            win.close()
        except Exception:
            pass
        try:
            from real_time_manim.vulkan_bind import MLWindow
            MLWindow._registry.remove(win)     # close() may have raised first
        except Exception:
            pass


@pytest.fixture(scope="module", autouse=True)
def _fresh_window_slot():
    """Start and finish every module with the native window slot free.

    A window leaked by one module would otherwise poison the whole rest of
    the run: MLWindow raises on the second live window because native Vulkan
    state (g_inst/g_dev/g_swapchain) is process-global.
    """
    _reap_windows()
    yield
    _reap_windows()


@pytest.fixture(autouse=True)
def _no_leaked_windows():
    """Close windows a test created but forgot to close.

    Without this, one leaky probe (e.g. test_background_rectangle_black's
    ``_paint``) fails every later window-creating test in the same process
    with "RTM supports one MLWindow per process".  Windows already live at
    test start (a module-shared window) are deliberately left untouched.
    """
    protected = {id(w) for w in _live_windows()}
    yield
    _reap_windows(protected)
