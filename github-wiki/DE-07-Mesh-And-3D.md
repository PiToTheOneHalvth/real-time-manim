> [English](07-Mesh-And-3D) · [简体中文](ZH-07-Mesh-And-3D) · [繁體中文](TW-07-Mesh-And-3D) · [日本語](JA-07-Mesh-And-3D) · [한국어](KO-07-Mesh-And-3D) · [हिन्दी](HI-07-Mesh-And-3D) · [Español](ES-07-Mesh-And-3D) · [Português](PT-07-Mesh-And-3D) · [Français](FR-07-Mesh-And-3D) · **Deutsch** · [Русский](RU-07-Mesh-And-3D)

# 07 Meshes & 3D

## Warum es Meshes gibt

Der Painter ist eine 2D-Pipeline, die in Einreichreihenfolge überdeckt. Bei einer sich selbst schneidenden Fläche, einem Rand, der über seine eigene Kante läuft, oder koplanaren Gitterzellen entscheidet das bloße Sortieren nicht pro Pixel, was vorn liegt. RTMs Mesh-Pfad gibt die Geometrie an den GPU-Tiefenbuffer ab:

```text
Mesh (Tiefe schreiben)
  ↓
Painter (Tiefentest, kein Schreiben)
  ↓
Text / Bilder / 2D-Overlays
```

## Zwei Wege, ein MeshBatch zu speichern

### Explizite Quads

```python
batch = MeshBatch()
batch.append(quads, colors)
```

- `quads`: `(Q, 4, 3)`, Weltraumkoordinaten der vier Ecken;
- `colors`: `(Q, 4, 4)`, RGBA pro Ecke.

### Eindeutige Vertexe + Indizes

```python
batch = MeshBatch()
batch.append_indexed(vertices, quads, colors)
```

- `vertices`: `(N, 3)` eindeutige Vertexe;
- `quads`: `(Q, 4)` Ganzzahl-Indizes;
- geteilte Ecken werden einmal projiziert und pro Quad eingesammelt.

`MeshBatch.from_surface(surface)` backt ein gewöhnliches `Surface` zu einem indexierten Batch; `MeshMobject.from_surface(...)` macht das Mesh zum Szenenmobject, `shift/rotate/scale/.animate` bewegen es wirklich.

**Dichter `Surface`-Fast-Path (2.0.14):** dichte `Surface`-Wurzeln lassen sich über `window/fast_surface.py` (`AddMesh`) GPU-batchen, und ein starres `Rotate` aktualisiert ein zusammenhängendes Face-Array (`manim/animation/rotation.py`); nicht-starre oder eigene Pfade bleiben beim Standard-Transform.

## Native indexierte Einreichung

Der aktuelle native Pfad reicht pro Quad **4 Vertexe + 6 uint32-Indizes** ein:

```text
AddMeshIndexed(vertex_count, x,y,z,rgba, index_count, indices)
```

Der alte Pfad reichte 6 ausgefaltete Vertexe ein; die Indexierung lässt Duplikate weg und hebt die Kapazität auf:

- `MAX_MESH_VERTS = 524,288`
- indexierter Pfad: `131,072` Quads
- alter Sechsvertex-Fallback: `87,381` Quads

`MeshGroup(*batches)` / `win.set_mesh([a, b])` verschmelzen unabhängige Batches zum einen nativen Mesh des Frames; Listenreihenfolge ist Zeichenreihenfolge. Es ändert Besitz und Reihenfolge, nicht die Gesamtkapazität.

## Mehrere Meshes & die Szene

- `win.set_mesh(batch)`: explizites Frame-Level-Mesh, folgt keinen Szenentransformationen.
- `MeshMobject`: Szenenmobject; `sync` sammelt jedes `MeshMobject` (auch verschachtelte) und verschmilzt sie mit den expliziten Batches zum einen Mesh des Frames.
- `MeshGroup`: Verschmelzung mehrerer Batches; jedes Batch darf seine Arrays weiterhin getrennt aktualisieren.

## Belichtete Meshes

Zwei sich ausschließende Pfade:

### CPU-Backen

```python
MeshMobject.from_surface(surf, shade=True)
```

- bakt ManimCEs zweiseitige Schattierung in RGBA pro Ecke;
- beschattet neu, wenn Geometrie wandert und das Weltlicht sich ändert;
- hängt nicht an `win.set_mesh_light`.

### GPU-Beleuchtung

```python
MeshBatch.from_surface(surf, lit=True)
# oder MeshBatch(lit=True).append(quads, colors)
win.set_mesh_light(ambient=0.3, diffuse=0.8, specular=0.25, shininess=24)
```

- Vertexe tragen Normalen: `x,y,z,nx,ny,nz,r,g,b,a`;
- die Fragmentstufe rechnet Lambert + Blinn-Phong;
- `ambient=1, diffuse=0, specular=0` ist pixelgleich mit dem unbelichteten Ergebnis;
- `append_indexed(normals=...)` nimmt geglättete Normalen pro Vertex `(N,3)` wie Flächennormalen pro Ecke `(Q,4,3)`.

## Painter-Tiefe

Text, Mathe und Bilder sind per Default zuoberst. Soll ein 3D-Primitiv von Meshes verdeckt werden:

```python
label.set_shade_in_3d(True)
img.set_shade_in_3d(True)
```

Seine Maleinheit mapt die Tiefe in den `[0,1]`-Bereich des Meshes und macht beim Tiefentest mit; unmarkierter 2D-Inhalt behält Tiefe 0 und die Overlay-Semantik.

## Automatische Tiefe

Mit `RTM_AUTO_DEPTH=1` versucht `depth_mesh.py`, `Surface`-Wurzeln, die "opak, flach schattiert, ohne sichtbaren Strich" sind, in den Tiefenkanal zu lenken; fehlt eine einzige Bedingung, fällt der ganze Frame auf den Painter zurück, um objektübergreifende Ordnungsfehler zu vermeiden.

## Grenzen

- nur Quads; für Dreiecke ein entartetes Quad nehmen oder über `from_surface` gehen.
- kein pixelfeiner Transparenzsort; durchscheinende koplanare Flächen mischen in Einreichreihenfolge.
- ein natives Mesh pro Frame; `append` wirft oberhalb der Kapazität `ValueError`, direktes Schreiben in die öffentlichen Arrays kappt auf ganze Quads mit genau einem `RuntimeWarning`.
- `MeshGroup`s Besitz pro Batch ändert das Frame-Budget nicht; das Total bleibt bei `131,072` Quads gedeckelt.
- `lit=True` und `shade=True` vertragen sich nicht in einem Mesh.

## Wichtige Dateien

- `real_time_manim/mesh.py`: `MeshBatch`, `MeshGroup`, `from_surface`, indexierte/belichtete Konstruktion
- `real_time_manim/mesh_mobject.py`: `MeshMobject`, Szenentransformationen
- `real_time_manim/window/depth_mesh.py`: `RTM_AUTO_DEPTH`
- `real_time_manim/window/fast_surface.py`: dichter Surface-GPU-Batch + schnelles starres Rotate
- `native/vulkan_draw.c`, `native/platform.c`: `AddMesh*` und die lit-Pipeline
