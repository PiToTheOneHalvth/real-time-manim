# Test suite

Pytest tests for the renderer and for the ManimCE behaviour RTM patches. They exercise the real
Vulkan backend (headless where possible), so they are slower than unit tests and need a working
driver.

```bash
pip install -e ".[test]"     # manim + pytest, per pyproject's optional-dependencies
python -m pytest tests -q
python -m pytest tests -q -k "transform and not slow"
```

## Layout

- One file per area: shape/arc fill, arrows, gradient stops, transform/wait gaps, plot surfaces,
  timeline semantics, bundled-Manifest parity.
- `conftest.py` imports `real_time_manim` **before collection**. That is load-bearing: RTM installs
  its bundled ManimCE under `sys.modules["manim"]` only if the name is free, so a module that
  imports `manim` first would silently make the suite test an external copy. Do not remove it.
- Tests that need a real window skip themselves on machines without Vulkan (`window_available()` in
  `tools/rtm_verify.py`).

## Dev-only tests

Seven files (`test_check_bindings`, `test_open_path_chord`, `test_phase1a_animations`,
`test_phase2_graphics`, `test_phase5_tools`, `test_phase7_remaining`, `test_wiki_render_publish`)
import helpers from the sibling `tools/` checkout, which is intentionally not in this repository.
They start with `pytest.importorskip("tools…")`, so a clean clone skips them instead of failing
collection. To run them, place the development `tools/` tree next to `tests/`.

## Packaging

`MANIFEST.in` prunes `tests/` from the sdist: these are repository tests, not something a
`pip install real-time-manim` user receives.
