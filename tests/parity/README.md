# RTM vs ManimCE: frame parity

`metrics.py` is the arithmetic only -- no GPU, no window, no ManimCE import -- so
it is unit-tested in `tests/test_parity_metrics.py` with synthetic frames.

```python
from metrics import compare, verdict

numbers = compare(ref_rgb, cand_rgb)          # or flat BGRA + width/height
ok, buckets = verdict(numbers)                # default tolerances
ok, buckets = verdict(numbers, {"missing": 0.01, "psnr": 26})
```

| bucket | means | default tolerance |
| --- | --- | --- |
| `missing` | share of the reference's lit pixels that are dark here | ≤ 2 % |
| `extra` | lit here but dark in the reference (overdraw) | ≤ 5 % |
| `ink` | total lit pixels ratio | 1 ± 0.12 |
| `psnr` | dB over the whole frame | ≥ 22 |

A pixel is "lit" above luma 55, the threshold the project's probes have always
used.  The asymmetry is deliberate: losing ink (a dropped shape, a vanished
label) is the failure that matters, so `missing` is tighter than `extra`.

## Running a real comparison

The renderer side is not wired yet: a parity case needs **two** scenes that draw
the same picture -- one plain `manim.Scene` (Cairo) and one RTM scene -- because
a `MLWindow` scene cannot run under ManimCE.  The intended shape is a pack entry
pair:

```json
{"id": "caption", "scene": "cases.scenes:CaptionScene",
 "parity_scene": "cases.parity_ce:CaptionCE", "checks": ["renders", "parity"]}
```

`run.py` would render `parity_scene` through `manim` in a subprocess (it is
slow), grab the same frame, and feed both to `metrics.compare`.
