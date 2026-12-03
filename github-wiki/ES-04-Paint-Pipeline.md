> [English](04-Paint-Pipeline) · [简体中文](ZH-04-Paint-Pipeline) · [繁體中文](TW-04-Paint-Pipeline) · [日本語](JA-04-Paint-Pipeline) · [한국어](KO-04-Paint-Pipeline) · [हिन्दी](HI-04-Paint-Pipeline) · **Español** · [Português](PT-04-Paint-Pipeline) · [Français](FR-04-Paint-Pipeline) · [Deutsch](DE-04-Paint-Pipeline) · [Русский](RU-04-Paint-Pipeline)

# 04 Cola de dibujo y orden

## sync() no se limita a recorrer self.mobjects

El orden de dibujo de ManimCE no es el simple orden de documento. `MLWindow.sync(scene)` primero recoge "qué dibujar en este fotograma y en qué orden" en una cola diferida, y después la hace flush:

```text
sync(scene)
  ├─ publica cámara / fondo
  ├─ decide si la capa estática se puede reutilizar
  ├─ expande las raíces mobject de la escena
  ├─ apila cada unidad de dibujo en _PaintQueue con las reglas de CE
  ├─ somete las mallas (batches explícitos + MeshMobjects en la escena)
  └─ queue.flush() → emisores → lista de comandos nativos
```

## Reglas de orden de CE

`paint_order.depth_key()` replica `ThreeDCamera.get_mobjects_to_display`:

- un mobject con `shade_in_3d=False` recibe profundidad `inf` (siempre encima del contenido 3D);
- los objetos 3D usan `get_z_index_reference_point()` (o el centro de un `z_index_group`) punto por punto con la tercera fila de la matriz de rotación de cámara;
- las escenas 2D no tienen matriz de rotación, así que toda profundidad es `inf` y gana el orden de documento.

`_PaintQueue` ordena con una clave de cuatro partes:

```text
(depth_key, z_index, family_preorder, visit_order)
```

El ordenamiento estable garantiza:

1. mayor profundidad de cámara (más cerca) se dibuja después;
2. a igual profundidad decide `z_index`;
3. después el orden de familia aplanado de CE;
4. por último el orden de visita.

## Unidades de dibujo

Una "unidad" no es necesariamente un mobject:

- `Text` puede dividirse en varias unidades por glifo o por línea;
- un contenedor puede partirse para que hijos de raíces distintas se intercalen por profundidad;
- `fixed_in_frame_mobjects` saltan el orden por profundidad y quedan en espacio de pantalla;
- los Squares / Polygons planos usan emisión por lote (`_send_quad_batch` / `_send_polygon_batch`) cuando aplica.

## Emisores → lista de comandos nativos

Cada unidad termina llamando a un emisor de `render/`, que añade un comando nativo:

| Emisor Python | Entrada nativa | Comando |
| --- | --- | --- |
| rect / circle / line / ellipse | `AddRect` / `AddCircle` / ... | `CMD_*` |
| relleno polygon / bezier | `AddPolygon` / `AddBezierPath` | `CMD_POLYGON` / `CMD_BEZIER` |
| línea continua / discontinua | `AddLineStripF` / `AddDashedLine` | `CMD_LINE_STRIP` / ... |
| glifo de texto | normalmente polygon / bezier | como arriba |
| imagen | `AddImageQuad` | `CMD_IMAGE` |
| malla | `AddMesh` / `AddMeshIndexed` / `...Lit` | canal de mallas aparte |

La lista de comandos registra el **orden de sumisión**; la reproducción nativa construye los vértices en ese orden, preservando la regla del painter de que lo último tapa a lo anterior.

## La capa estática

Si ninguna raíz de este fotograma tiene updaters, `play.py` puede hornear las raíces que "nunca se mueven" en una textura:

1. renderiza las raíces estáticas en un destino offscreen;
2. somete el resultado como una sola imagen quad;
3. `sync` salta los ids de esas raíces y solo dibuja lo dinámico.

Reglas:

- cualquier updater en la escena o en un mobject → el horneado se desactiva (los updaters pueden escribir en otros objetos, así que la decisión de "estático" no es fiable);
- un cambio de fondo o de cámara invalida la capa y la vuelve a hornear;
- la capa estática son píxeles, no geometría: no participa de la profundidad de mallas y se dibuja como overlay del painter.

## Mallas frente a painter

Lo nativo dibuja primero las mallas (test + escritura de profundidad) y después el painter:

```text
malla (test y escritura de profundidad)
  ↓
primitivos painter (test, sin escritura)
  ↓
imágenes / texto overlays
```

- `win.set_mesh(batch)` explícito, los `MeshMobject`s de la escena y la ruta `Surface` automática terminan todos en la malla.
- Los primitivos painter quedan por encima por defecto; solo las unidades con `shade_in_3d=True` mapean su profundidad al rango `[0,1]` de la malla y participan de la oclusión.
- El texto/números/imágenes 2D mantienen profundidad 0, preservando el "siempre encima del contenido 3D" de siempre.

## Transparencia y orden

- El blending alpha del painter depende del orden de sumisión, así que la cola debe ordenar de forma estable.
- Las mallas no tienen orden de transparencia por píxel: caras translúcidas coplanares se mezclan en orden de sumisión; si necesita un orden exacto, separe el batch o evite la coplanaridad.
- Hornear un conjunto de raíces a píxeles congela su orden interno; úselo solo con contenido determinista.

## Archivos clave

- `real_time_manim/window/paint_order.py`: `depth_key`, `_PaintQueue`, batching
- `real_time_manim/window/paint.py`: emisores concretos y emisión por lote
- `real_time_manim/window/core.py`: `sync`, capa estática, sumisión de mallas
- `real_time_manim/window/play.py`: preparación de la capa estática y bucle de play
