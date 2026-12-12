# Estilos de VMobject (1): relleno, trazo y estilo del objeto completo

Los siguientes métodos están definidos en `VMobject` en `mobject/types/vectorized_mobject.py`, y son **comunes a todas las formas / textos / matrices / tablas** (`scale`/`rotate`/`shift` en la capa `Mobject` quedan fuera del alcance de esta página). Estos canales de estilo están verificados con renderizado real: las clases centrales `set_fill` / `set_stroke` / `set_color` funcionan, el degradado multi-parada y el sheen de `set_style` surten efecto, y solo el relleno de textura `background_image` no lo hace.

## Parámetros de estilo del constructor de VMobject (los elementos de relleno/trazo)
`VMobject(fill_color=None, fill_opacity=0.0, stroke_color=None, stroke_opacity=1.0, stroke_width=4, background_stroke_color=BLACK, background_stroke_opacity=1.0, background_stroke_width=0, sheen_factor=0.0, joint_type=None, sheen_direction=UL, close_new_points=False, cap_style=CapStyleType.AUTO, **kwargs)`: los parámetros de estilo que puede pasar directamente al construir cualquier clase vectorial; se propagan a través de `**kwargs` hasta la forma concreta.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor` | `None` | color de relleno |
| `fill_opacity` | `float` | `0.0` | opacidad del relleno (sin relleno por defecto) |
| `stroke_color` | `ManimColor` | `None` | color del trazo |
| `stroke_opacity` | `float` | `1.0` | opacidad del trazo |
| `stroke_width` | `float` | `4` | ancho del trazo (el valor global por defecto es `DEFAULT_STROKE_WIDTH = 4`) |
| `background_stroke_color` | `ManimColor` | `BLACK` | color del trazo de fondo (el trazo exterior superpuesto sobre un fondo oscuro) |
| `background_stroke_opacity` | `float` | `1.0` | opacidad del trazo de fondo |
| `background_stroke_width` | `float` | `0` | ancho del trazo de fondo |
| `sheen_factor` | `float` | `0.0` | intensidad del sheen / degradado |
| `sheen_direction` | `array-like` | `UL` | dirección del sheen |
| `joint_type` | `str \| None` | `None` | estilo de unión de esquinas (`round`/`miter`/`bevel`) |
| `close_new_points` | `bool` | `False` | si los nuevos puntos se cierran |
| `cap_style` | `int \| str` | `AUTO` | estilo de extremo de línea (`round`/`square`/`projecting`) |

## VMobject.set_fill
`set_fill(color=None, opacity=None, family=True)`: establece el color y la opacidad del relleno; `opacity=None` significa no cambiar la opacidad.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `color` | `ManimColor \| list \| None` | `None` | color de relleno (una lista de colores da un relleno multicolor) |
| `opacity` | `float \| None` | `None` | opacidad del relleno (de 0 a 1) |
| `family` | `bool` | `True` | si se aplica a los submobjects |

Lecturas emparejadas: `get_fill_color()`, `get_fill_opacity()`.

## VMobject.set_stroke
`set_stroke(color=None, width=None, opacity=None, background=False, family=True)`: establece el color, el ancho y la opacidad del trazo; con `background=True` cambia el "trazo de fondo". Si no desea que el ancho del trazo escale junto con el objeto al escalarlo, use `mob.scale(2, scale_stroke=True)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `color` | `ManimColor \| None` | `None` | color del trazo |
| `width` | `float \| None` | `None` | ancho del trazo |
| `opacity` | `float \| None` | `None` | opacidad del trazo |
| `background` | `bool` | `False` | si se cambia el trazo de fondo |
| `family` | `bool` | `True` | si se aplica a los submobjects |

Lecturas emparejadas: `get_stroke_width()`, `get_stroke_color()`, `get_stroke_opacity()`.

## VMobject.set_style (solo `background_image` no surte efecto)
`set_style(fill_color=None, fill_opacity=None, stroke_color=None, stroke_width=None, stroke_opacity=None, background_stroke_color=None, background_stroke_width=None, background_stroke_opacity=None, sheen_factor=None, sheen_direction=None, background_image=None, family=True)`: establece todo el estilo vectorial de una vez (una versión combinada de `set_fill` + `set_stroke` + sheen); los elementos cuyo parámetro es `None` conservan sus valores originales.

> Nota: el sheen (`sheen_factor`/`sheen_direction`) y el **relleno de degradado multicolor / multi-parada** surten efecto en la ruta Vulkan de RTM — un degradado multi-parada ya no se promedia en un único color, sino que toma la primera y la última parada y ejecuta un degradado lineal nativo (véase `render/util.py:220-351`, prueba dedicada `tests/test_gradient_fill_stops.py`). Solo `background_image` (relleno de textura) no surte efecto bajo RTM.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor \| None` | `None` | color de relleno |
| `fill_opacity` | `float \| None` | `None` | opacidad del relleno |
| `stroke_color` | `ManimColor \| None` | `None` | color del trazo |
| `stroke_width` | `float \| None` | `None` | ancho del trazo |
| `stroke_opacity` | `float \| None` | `None` | opacidad del trazo |
| `background_stroke_color` | `ManimColor \| None` | `None` | color del trazo de fondo |
| `background_stroke_width` | `float \| None` | `None` | ancho del trazo de fondo |
| `background_stroke_opacity` | `float \| None` | `None` | opacidad del trazo de fondo |
| `sheen_factor` | `float \| None` | `None` | intensidad del sheen |
| `sheen_direction` | `array-like \| None` | `None` | dirección del sheen |
| `background_image` | `str \| None` | `None` | ruta de la imagen de textura de fondo — **la ruta Vulkan de RTM no está conectada para esto, por lo que rellenarlo no tiene efecto visual** |
| `family` | `bool` | `True` | si se aplica a los submobjects |

Lecturas emparejadas: `get_style(simple=False)`, `match_style(vmobject, family=True)`.

## VMobject.set_color
`set_color(color, family=True)`: cambia el color de forma uniforme (una entrada cómoda que afecta al relleno y al trazo a la vez, más evidente en `Text`/`Dot` y similares).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `color` | `ManimColor` | obligatorio | el nuevo color |
| `family` | `bool` | `True` | si se aplica a los submobjects |

Lecturas emparejadas: `get_color()`.

## Ejemplo

```python
sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)
sq.set_stroke(color=YELLOW, width=8)          # Equivalente en ManimCE: sq.set_stroke(...)
sq.set_color(GREEN)
```

Véase también: [Estilos de VMobject (2)](07b-Estilos-de-VMobject-2-opacidad-brillo-y-manejo-de-rutas.md) · [Formas básicas](01-Formas-básicas-1-arcos-círculos-y-puntos.md) · [Contenedores y agrupación](06-Contenedores-VGroup-y-agrupación.md)
