> [English](04-Paint-Pipeline) · [简体中文](ZH-04-Paint-Pipeline) · [繁體中文](TW-04-Paint-Pipeline) · [日本語](JA-04-Paint-Pipeline) · [한국어](KO-04-Paint-Pipeline) · [हिन्दी](HI-04-Paint-Pipeline) · [Español](ES-04-Paint-Pipeline) · [Português](PT-04-Paint-Pipeline) · [Français](FR-04-Paint-Pipeline) · **Deutsch** · [Русский](RU-04-Paint-Pipeline)

# 04 Zeichen-Queue & Reihenfolge

## sync() läuft nicht einfach self.mobjects durch

ManimCEs Zeichenreihenfolge ist keine bloße Dokumentenreihenfolge. `MLWindow.sync(scene)` sammelt zuerst "was in diesem Frame, in welcher Reihenfolge" in eine verzögerte Queue und leert sie dann:

```text
sync(scene)
  ├─ Kamera / Hintergrund veröffentlichen
  ├─ entscheiden, ob die statische Ebene wiederverwendbar ist
  ├─ die Szenenwurzeln entpacken
  ├─ jede Maleinheit nach CE-Regeln in _PaintQueue einreihen
  ├─ Meshes einreichen (explizite Batches + MeshMobject in der Szene)
  └─ queue.flush() → Emitter → native Kommandoliste
```

## CE's Reihenfolgeregeln

`paint_order.depth_key()` spiegelt `ThreeDCamera.get_mobjects_to_display`:

- ein Mobject mit `shade_in_3d=False` bekommt Tiefe `inf` (immer über dem 3D-Inhalt);
- 3D-Objekte nutzen `get_z_index_reference_point()` (oder die Mitte eines `z_index_group`) punktiert mit der dritten Zeile der Kamerarotationsmatrix;
- 2D-Szenen haben keine Rotationsmatrix, also ist jede Tiefe `inf` und die Dokumentenreihenfolge gewinnt.

`_PaintQueue` sortiert nach einem vierteiligen Schlüssel:

```text
(depth_key, z_index, family_preorder, visit_order)
```

Der stabile Sort garantiert:

1. größere Kameratiefe (näher) zeichnet später;
2. gleiche Tiefe fällt auf `z_index` zurück;
3. dann CE's geglättete Familienreihenfolge;
4. zuletzt Besuchsreihenfolge.

## Maleinheiten

Eine "Einheit" ist nicht unbedingt ein Mobject:

- `Text` kann pro Glyphe oder Zeile in mehrere Einheiten zerfallen;
- ein Container kann aufgespalten werden, damit Kinder verschiedener Wurzeln nach Tiefe verschachteln;
- `fixed_in_frame_mobjects` überspringen den Tiefensort und bleiben im Bildschirmraum;
- flache Squares / Polygons nutzen Batch-Emission (`_send_quad_batch` / `_send_polygon_batch`), wenn sie sich eignen.

## Emitter → native Kommandoliste

Jede Einheit ruft am Ende einen Emitter in `render/` auf und hängt ein natives Kommando an:

| Python-Emitter | natives Gegenstück | Kommando |
| --- | --- | --- |
| rect / circle / line / ellipse | `AddRect` / `AddCircle` / ... | `CMD_*` |
| Polygon-/Bezier-Füllung | `AddPolygon` / `AddBezierPath` | `CMD_POLYGON` / `CMD_BEZIER` |
| Linienzug / gestrichelt | `AddLineStripF` / `AddDashedLine` | `CMD_LINE_STRIP` / ... |
| Text-Glyphe | meist Polygon / Bezier | wie oben |
| Bild | `AddImageQuad` | `CMD_IMAGE` |
| Mesh | `AddMesh` / `AddMeshIndexed` / `...Lit` | eigener Mesh-Kanal |

Die Kommandoliste notiert die **Einreichreihenfolge**; die native Wiedergabe baut die Vertexe in genau der Reihenfolge, darum bleibt die Painter-Regel "später Überdeckt früher".

## Die statische Ebene

Hat in diesem Frame keine Wurzel Updater, kann `play.py` die "bewegen sich nie"-Wurzeln in eine Textur backen:

1. die statischen Wurzeln in ein Offscreen-Ziel rendern;
2. das Ergebnis als ein einziges Image-Quad einreichen;
3. `sync` überspringt deren ids und zeichnet nur das Dynamische.

Regeln:

- irgendein Updater in der Szene oder an einem Mobject → Backen aus (Updater können auf andere Objekte schreiben, die statische Entscheidung ist nicht vertrauenswürdig);
- Hintergrund- oder Kamerawechsel entwertet die Ebene und backt neu;
- die statische Ebene ist Pixel, nicht Geometrie: sie nimmt nicht an der Mesh-Tiefe teil und liegt als Painter-Overlay obendrauf.

## Meshes vs. Painter

Nativ zeichnet erst die Meshes (Tiefentest + tiefenschreibend), dann den Painter:

```text
Mesh (Tiefentest + -schreiben)
  ↓
Painter-Primitive (Tiefentest, ohne Schreiben)
  ↓
Bilder / Text-Overlays
```

- explizites `win.set_mesh(batch)`, `MeshMobject`s der Szene und der automatische `Surface`-Pfad werden allesamt Meshes.
- Painter-Primitive sitzen per Default oben; nur Einheiten mit `shade_in_3d=True` mappen ihre Tiefe in den `[0,1]`-Bereich des Meshes und nehmen an der Okklusion teil.
- 2D-Text/Math/Bilder behalten Tiefe 0 und die Semantik "immer über 3D-Inhalt".

## Transparenz & Reihenfolge

- Painter-Alphablending hängt von der Einreichreihenfolge ab, die Queue muss also stabil sortieren.
- Meshes haben keinen pixelfenauen Transparenzsort: durchscheinende koplanare Flächen mischen weiterhin in Einreichreihenfolge; für exakte Ordnung das Batch teilen oder Koplanarität vermeiden.
- Ein Bundle Wurzeln zu Pixeln zu backen friert ihre Innenordnung ein; nur für deterministischen Inhalt benutzen.

## Wichtige Dateien

- `real_time_manim/window/paint_order.py`: `depth_key`, `_PaintQueue`, Batching
- `real_time_manim/window/paint.py`: konkrete Emitter und Batch-Emission
- `real_time_manim/window/core.py`: `sync`, statische Ebene, Mesh-Einreichung
- `real_time_manim/window/play.py`: statische-Ebenen-Vorbereitung und play-Schleife
