# Sistema de coordenadas bidimensional Axes

`Axes` es un sistema de coordenadas rectangular compuesto por dos `NumberLine`: `x_range`/`y_range` fijan el rango de datos y `x_length`/`y_length` fijan la longitud en pantalla. `c2p`/`p2c` se encargan de la conversión, `plot` dibuja curvas y `get_area` calcula áreas (para la conversión véase [Conversión de coordenadas](03-Conversión-de-coordenadas-c2p-p2c-add_coordinates.md), para las curvas véase [05 Gráficas de funciones](05-Trazado-de-curvas-de-funciones-curvas-plot-y-paramétricas.md)).

## Parámetros

### class Axes

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             axis_config: dict | None = None, x_axis_config: dict | None = None,
             y_axis_config: dict | None = None, tips: bool = True, **kwargs: Any) -> None:
```

`x_range`/`y_range` deciden **el rango de datos y el paso de las marcas**, mientras que `x_length`/`y_length` deciden **la longitud física en pantalla**; juntos fijan la escala (= `x_length / (x_max - x_min)`).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]`; si la tupla tiene dos elementos, `step=1` se rellena automáticamente; `step` solo afecta a la densidad de marcas/etiquetas, no a la escala |
| `y_range` | `Sequence[float] \| None` | `None` → `[-4, 4, 1]` | igual que el anterior |
| `x_length` | `float \| None` | `None` → se infiere del ancho del fotograma (unos 12) | longitud en pantalla del eje x (unidades de Manim) |
| `y_length` | `float \| None` | `None` → se infiere de la altura del fotograma (unos 6) | longitud en pantalla del eje y |
| `axis_config` | `dict \| None` | `{"include_tip": tips, "numbers_to_exclude": [0]}` | parámetros comunes que se pasan a **ambos** `NumberLine` (`font_size`, `include_numbers`, `scaling`…) |
| `x_axis_config` | `dict \| None` | `{}` | se aplica solo al eje x; se fusiona con `axis_config` (este último tiene menor prioridad) |
| `y_axis_config` | `dict \| None` | `{"rotation": 90*DEGREES, "label_direction": LEFT}` | se aplica solo al eje y (rotado 90° por defecto) |
| `tips` | `bool` | `True` | si ambos ejes llevan una flecha |
| `**kwargs` | — | — | se pasan a `VGroup`/`CoordinateSystem` (`color`, `stroke_width`…) |

> **Devuelve**: una instancia de `Axes`. Semántica clave: cuando el 0 no está dentro de `[min, max]`, el sistema de coordenadas se desplaza automáticamente para que el 0 (o el extremo más cercano) quede en el centro de la pantalla, y `c2p` sigue siendo correcto. Atributos habituales: `x_axis`, `y_axis`, `axes`, `x_range`, `y_range`, `dimension=2`.

#### Ejemplo: construcción básica con `x_range`/`length`/`tips`/`axis_config`

Rango `[-4,4]×[-3,3]`, pantalla `8×5`, sin flechas en los extremos de los ejes, un tamaño de fuente menor en los ejes y, además, números de marca, nombres de ejes y una parábola.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesCtorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02-Axes", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],   # parámetros "x_range"/"y_range": rango de datos y paso de las marcas
                  x_length=8, y_length=5,                   # parámetros "x_length"/"y_length": longitud física en pantalla
                  tips=False, axis_config={"font_size": 24})   # parámetro "tips": flechas en los extremos de los ejes; "axis_config": parámetros comunes para ambos ejes
        ax.add_coordinates()   # añade números de marca a ambos ejes
        labels = ax.get_axis_labels("x", "y")   # los dos nombres de los ejes x/y (debe añadirlos a la escena usted mismo)
        curve = ax.plot(lambda x: 0.5 * x**2, color=BLUE)   # dibuja una parábola de paso (véase la página 05 para los parámetros)
        lab = Text("x_range=[-4,4,1]  y_range=[-3,3,1]  tips=False",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # etiqueta descriptiva de los parámetros
        win.play(Create(ax), run_time=1.7)   # dibuja el sistema de coordenadas (incluidos los números de marca)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # aparecen con fundido los nombres de los ejes y la etiqueta descriptiva
        win.play(Create(curve), run_time=1.7)   # dibuja la parábola
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: primero construye el sistema de coordenadas a partir de "rango de datos [-4,4]×[-3,3], pantalla 8×5", lo que fija la escala (1 unidad de Manim por unidad de datos en x, y unas 0,83 en y). `tips=False` elimina las flechas de los extremos de los ejes y `axis_config={"font_size": 24}` reduce a la vez los números de ambos ejes.

`add_coordinates()` añade números de marca (el 0 se excluye por defecto), `get_axis_labels("x", "y")` genera los dos nombres de los ejes (debe añadir el valor de retorno a la escena usted mismo) y, por último, `plot` dibuja una parábola para demostrar cómo "dibujar una función directamente sobre un sistema de coordenadas".

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-ctor.mp4" controls width="560"></video>

> Nota:
>
> - El valor de retorno de `get_axis_labels(...)` **no entra en la escena automáticamente**; si olvida `self.add`/`FadeIn`, simplemente queda vacío.
> - Que el 0 se excluya de los números de marca es obra del valor por defecto `numbers_to_exclude=[0]` de `axis_config`; para mostrar el 0, pase explícitamente `axis_config={"numbers_to_exclude": []}`.

### add_coordinates

```python
def add_coordinates(self, *axes_numbers: Iterable[float] | None | dict, **kwargs) -> Self
```

Añade números de marca o etiquetas personalizadas a los ejes, tomando los argumentos uno a uno en el orden de los ejes:

- sin argumentos: cada eje usa los números por defecto
- `None`: ese eje mantiene su valor por defecto
- `list`: muestra solo esos valores
- `dict`: asigna valores a etiquetas arbitrarias

Recupere las etiquetas con `ax.coordinate_labels` (un `VGroup`).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*axes_numbers` | `Iterable[float] \| None \| dict` | todos `None` | se pasan uno a uno en el orden de los ejes (x, y, [z]); `None`=números por defecto, `list`=los valores dados, `dict`=valor→etiqueta |
| `**kwargs` | — | — | se pasan a `NumberLine.add_numbers`/`add_labels` (p. ej. `font_size`) |

> **Devuelve**: `Self` (encadenable).

#### Ejemplo: las formas list / dict de `add_coordinates`

El eje x usa un dict para asignar los valores 1/2 a "Mon"/"Tue"; el eje y usa una lista para mostrar solo los tres números -2/0/2; un eje al que no se le pasa argumento mantiene sus números por defecto.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesAddCoordDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02-add_coordinates", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1], x_length=9, y_length=5)   # tips=True por defecto (flechas en los extremos de los ejes)
        ax.add_coordinates({1: "Mon", 2: "Tue"}, [-2, 0, 2])   # "add_coordinates": eje x dict valor->etiqueta, eje y lista muestra solo los valores dados
        labels = ax.get_axis_labels("x", "y")   # nombres de los ejes
        lab = Text("add_coordinates({1:Mon,2:Tue}, [-2,0,2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # etiqueta descriptiva de los parámetros
        win.play(Create(ax), run_time=1.6)   # dibuja el sistema de coordenadas (incluidas las flechas y las etiquetas personalizadas)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # aparecen con fundido los nombres de los ejes y la etiqueta descriptiva
        win.play(Wait(1.6))   # espera 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: `add_coordinates` toma los argumentos uno a uno en el orden de los ejes: el eje x recibe un dict, así que los valores 1/2 muestran "Mon"/"Tue" (las marcas restantes dejan de estar etiquetadas); el eje y recibe la lista `[-2, 0, 2]` y solo cuelga números bajo esas tres marcas. Para dejarlo todo por defecto, no pase ningún argumento; para no tocar un eje, pase `None`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-addcoordinates.mp4" controls width="560"></video>

> Nota:
>
> - El valor `str` de un dict se renderiza con `MathTex` (cursiva matemática); para una tipografía recta pase un objeto `Tex`/`Text`.
> - `add_coordinates` **sobrescribe** los números que ya están en ese eje; antes de llamarlo de nuevo, elimine primero `ax.coordinate_labels`; de lo contrario, las etiquetas antiguas y nuevas se acumulan.

### Getters de ejes: get_axis / get_axes / get_x_axis / get_y_axis / get_origin / get_*_unit_size (solo tabla)

```python
def get_axis(self, index: int) -> NumberLine
def get_axes(self) -> VGroup
def get_x_axis(self) -> NumberLine
def get_y_axis(self) -> NumberLine
def get_origin(self) -> Point3D
def get_x_unit_size(self) -> float
def get_y_unit_size(self) -> float
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `index` | `int` | requerido | `0`=x, `1`=y; `get_origin()` devuelve el punto de la escena de `(0,0)`, y `get_*_unit_size()` devuelve la longitud en pantalla de 1 unidad de datos (la escala) |

### Etiquetas de ejes: get_axis_labels / get_x_axis_label / get_y_axis_label (solo tabla)

```python
def get_axis_labels(self, x_label: float | str | Mobject = "x", y_label: float | str | Mobject = "y") -> VGroup
def get_x_axis_label(self, label, edge=UR, direction=UR, buff=0.1, **kwargs) -> Mobject
def get_y_axis_label(self, label, edge=UR, direction=UP * 0.5 + RIGHT, buff=0.1, **kwargs) -> Mobject
```

Genere las etiquetas x/y en una sola llamada (se guardan en `ax.axis_labels`), o use los métodos individuales para controlar la posición con precisión; **las etiquetas devueltas necesitan que usted mismo llame a `self.add(...)`** (véase el `FadeIn(labels)` del ejemplo anterior).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `x_label` / `y_label` / `label` | `float \| str \| Mobject` | `"x"` / `"y"` | `str`/`float` se renderizan con `MathTex`; también puede pasar `Tex`/`Text` directamente |
| `edge` | `Vector3D` | `UR` | el borde del eje al que se adhiere la etiqueta |
| `direction` | `Vector3D` | véase la firma | dirección de colocación adicional respecto a `edge` |
| `buff` | `float` | `0.1` | distancia al eje |
| `**kwargs` | — | — | se pasan (la versión de `ThreeDAxes` también admite `rotation`, `rotation_axis`) |

---

Véase también: [Conversión de coordenadas](03-Conversión-de-coordenadas-c2p-p2c-add_coordinates.md) · [Líneas guía y gráficas de líneas](02b-Líneas-guía-y-gráficos-de-líneas.md) · [Dibujar curvas de funciones](05-Trazado-de-curvas-de-funciones-curvas-plot-y-paramétricas.md) · [Recta numérica NumberLine](01-Recta-numérica-NumberLine.md)
