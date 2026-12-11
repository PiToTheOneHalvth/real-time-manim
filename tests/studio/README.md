# RTM Test Studio

A small GUI that builds a **case pack** (one JSON file) and a headless runner
that executes it.  It sits next to the suite rather than inside it: nothing in
`real_time_manim/` imports anything here.

The window needs Tk, which some Python builds ship without (`No module named
'_tkinter'`).  On Nix: `nix-shell -p 'python3.withPackages (p: [ p.tkinter ])'`.
The runner and the schema have no such dependency.

```bash
python tests/studio/gui.py                 # build a pack
python tests/studio/run.py pack.json       # run it (exit 0 = all green)
python tests/studio/run.py pack.json --update-baseline
```

## A pack

```json
{
  "version": 1,
  "name": "rtm-case-pack",
  "fps": 60,
  "cases": [
    {
      "id": "captionscene",
      "scene": "cases.scenes:CaptionScene",
      "enabled": true,
      "checks": ["renders", "not_blank", "deterministic", "time_budget"],
      "frames": [0, 5, 11],
      "time_budget_ms": 60,
      "baseline": {},
      "notes": ""
    }
  ]
}
```

* `scene` is `module:Class`, so a pack survives edits to the scene file.
* `frames` are frame **indices**, resolved through `FrameServer.frame_times`
  (frame-exact, no ffmpeg).
* `checks` are independent; a case only pays for the ones it ticks.

| check | what it proves |
| --- | --- |
| `renders` | the frame draws without raising |
| `not_blank` | the frame has ink (a stage that failed to draw is usually empty) |
| `deterministic` | grabbing the same frame twice is bit-identical |
| `time_budget` | mean ms/frame stays under `time_budget_ms` |
| `baseline_hash` | the frame's md5 matches `baseline["<frame>"]` |

`baseline_hash` only compares frames that have a recorded hash, so a new pack
starts green: tick the check, run with `--update-baseline` once, and from then
on any pixel change is a failure.

## The window

Black stage, white ink, one-pixel rules, monospace -- the same look the scenes
use.  Left: the case list (`[x]`/`[ ]` = enabled, `TOGGLE` flips it).  Right:
the selected case's fields.  Bottom: the runner's output.

`RUN` saves the pack first (a pack that does not validate is refused, with the
reason printed), then executes it and prints the report table.

## Built-in scenes

`cases/scenes.py` carries five small scenes that between them touch geometry,
the batch senders, the text/glyph path, transforms and updaters:

`BasicSquare`, `ShapeGrid`, `CaptionScene`, `TransformScene`, `UpdaterScene`.

Add your own file under `cases/`; any `Scene` subclass in it is discovered by
the GUI automatically.
