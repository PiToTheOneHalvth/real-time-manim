# Configuration sample clips

The clips embedded in [02-Frame-and-Coordinates](../02-Frame-and-Coordinates.md) live in
`RTM output/` next to this file. They were produced with `fast_record_scene` at 60 fps, so the frame
count is exact and the duration is `frames / 60`.

| clip | frames | duration | sample |
| --- | --- | --- | --- |
| `02-Frame-and-Coordinates-frame_layout.mp4` | 114 | 1.90 s | `frame_layout` |
| `02-Frame-and-Coordinates-edge_points.mp4` | 156 | 2.60 s | `edge_points` |
| `02-Frame-and-Coordinates-frame_override.mp4` | 114 | 1.90 s | `frame_override` |

Why the page points here: `frame_layout` and `edge_points` are pixel-for-pixel identical, so the
two clips document the same frame rectangle from two different ways of computing it. `frame_override`
has the same frame count as `frame_layout`, and its two sides end up consistent — the
curve/straight-line conversion inconsistency was fixed on 2026-10-16 and the clip was re-rendered on
2026-10-17.

The scripts that produce them are in `RTM code/` next to this file; `python <script> <sample>`
renders a single sample, `python <script>` renders the whole page (see the wiki README).
