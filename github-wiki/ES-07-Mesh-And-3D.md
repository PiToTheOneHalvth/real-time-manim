> [English](07-Mesh-And-3D) · [简体中文](ZH-07-Mesh-And-3D) · [繁體中文](TW-07-Mesh-And-3D) · [日本語](JA-07-Mesh-And-3D) · [한국어](KO-07-Mesh-And-3D) · [हिन्दी](HI-07-Mesh-And-3D) · **Español** · [Português](PT-07-Mesh-And-3D) · [Français](FR-07-Mesh-And-3D) · [Deutsch](DE-07-Mesh-And-3D) · [Русский](RU-07-Mesh-And-3D)

# 07 Mallas y 3D

## Por qué existen las mallas

El painter es un pipeline 2D que cubre en orden de sumisión. Para una superficie que se auto-interseca, un borde que cruza su propio canto o celdas coplanares de grilla, ordenar a secas no decide por píxel qué está delante. La ruta de mallas de RTM entrega la geometría al buffer de profundidad de la GPU:

```text
malla (escribe profundidad)
  ↓
painter (test de profundidad, sin escritura)
  ↓
texto / imágenes / overlays 2D
```

## Dos formas de guardar una MeshBatch

### Quads explícitos

```python
batch = MeshBatch()
batch.append(quads, colors)
```

- `quads`: `(Q, 4, 3)`, posiciones de los cuatro cantos en espacio de mundo;
- `colors`: `(Q, 4, 4)`, RGBA por canto.

### Vértices únicos + índices

```python
batch = MeshBatch()
batch.append_indexed(vertices, quads, colors)
```

- `vertices`: `(N, 3)` vértices únicos;
- `quads`: `(Q, 4)` índices enteros;
- los cantos compartidos se proyectan una sola vez y se reúnen por quad.

`MeshBatch.from_surface(surface)` hornea un `Surface` ordinario en un batch indexado; `MeshMobject.from_surface(...)` convierte la malla en un mobject de escena, así `shift/rotate/scale/.animate` la mueven de verdad.

**Ruta rápida de `Surface` densa (2.0.14):** las raíces `Surface` densas pueden agruparse en GPU con `window/fast_surface.py` (`AddMesh`), y un `Rotate` rígido actualiza un solo arreglo continuo de caras (`manim/animation/rotation.py`); rutas no rígidas o personalizadas usan el Transform estándar.

## Sumisión indexada nativa

La ruta nativa actual somete **4 vértices + 6 índices uint32** por quad:

```text
AddMeshIndexed(vertex_count, x,y,z,rgba, index_count, indices)
```

La ruta vieja sometía 6 vértices expandidos; indexar elimina duplicados y sube la capacidad a:

- `MAX_MESH_VERTS = 524,288`
- ruta indexada: `131,072` quads
- fallback de seis vértices: `87,381` quads

`MeshGroup(*batches)` / `win.set_mesh([a, b])` fusionan batches independientes en la única malla nativa del fotograma; el orden de la lista es el orden de dibujo. Cambia la propiedad y el orden, no la capacidad total.

## Varias mallas y la escena

- `win.set_mesh(batch)`: malla explícita a nivel de fotograma que no sigue las transformaciones de la escena.
- `MeshMobject`: mobject de escena; `sync` recolecta cada `MeshMobject` (incluidos los anidados) y los fusiona con los batches explícitos en la única malla del fotograma.
- `MeshGroup`: una fusión de varios batches; cada batch puede seguir actualizando sus arrays por separado.

## Mallas iluminadas

Dos rutas mutuamente excluyentes:

### Horneado en CPU

```python
MeshMobject.from_surface(surf, shade=True)
```

- hornea el sombreado de dos caras de ManimCE en colores por canto;
- re-sombrea cuando la geometría se mueve y cambia la luz del mundo;
- no depende de `win.set_mesh_light`.

### Iluminación en GPU

```python
MeshBatch.from_surface(surf, lit=True)
# o MeshBatch(lit=True).append(quads, colors)
win.set_mesh_light(ambient=0.3, diffuse=0.8, specular=0.25, shininess=24)
```

- los vértices llevan normales: `x,y,z,nx,ny,nz,r,g,b,a`;
- la etapa de fragmento hace Lambert + Blinn-Phong;
- `ambient=1, diffuse=0, specular=0` queda idéntico por píxel al resultado sin iluminar;
- `append_indexed(normals=...)` acepta normales suaves por vértice `(N,3)` o normales planas por canto `(Q,4,3)`.

## Profundidad del painter

El texto, las fórmulas y las imágenes van siempre arriba por defecto. Para que un primitivo 3D sea ocluido por las mallas:

```python
label.set_shade_in_3d(True)
img.set_shade_in_3d(True)
```

Su unidad de dibujo mapea la profundidad al rango `[0,1]` de la malla y participa del test de profundidad; el contenido 2D no marcado conserva profundidad 0 y la semántica de overlay.

## Profundidad automática

Con `RTM_AUTO_DEPTH=1`, `depth_mesh.py` intenta derivar al canal de profundidad las raíces `Surface` que son "opacas, sombreadas planas, sin trazo visible"; si algo no cumple, todo el fotograma recae al painter para evitar errores de orden entre objetos.

## Límites

- solo quads; para triángulos use un quad degenerado o pase por `from_surface`.
- sin orden de transparencia por píxel; las caras translúcidas coplanares se mezclan en orden de sumisión.
- una malla nativa por fotograma; `append` lanza `ValueError` al pasar de capacidad, y escribir directo en los arrays públicos trunca a quads completos con un solo `RuntimeWarning`.
- la propiedad por batch de `MeshGroup` no cambia el presupuesto del fotograma: el total sigue topado en `131,072` quads.
- `lit=True` y `shade=True` no se mezclan en una misma malla.

## Archivos clave

- `real_time_manim/mesh.py`: `MeshBatch`, `MeshGroup`, `from_surface`, construcción indexada/iluminada
- `real_time_manim/mesh_mobject.py`: `MeshMobject`, transformaciones de escena
- `real_time_manim/window/depth_mesh.py`: `RTM_AUTO_DEPTH`
- `real_time_manim/window/fast_surface.py`: lote GPU de Surface densa + Rotate rígido rápido
- `native/vulkan_draw.c`, `native/platform.c`: `AddMesh*` y el pipeline lit
