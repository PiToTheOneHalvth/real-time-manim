# Conversión de coordenadas (c2p / p2c / @ / add_coordinates)

El tema **más propenso a errores** en los sistemas de coordenadas: coordenadas de datos ⇄ coordenadas de pantalla. Colocar cualquier elemento (`Dot`, `Text`, `next_to`, `move_to`) depende de este conjunto de conversiones, y calcular la escala a mano es una fuente de errores.

## La semántica de x_range y x_length

| Forma | Significado |
| --- | --- |
| `x_range=[a, b, s]` | **rango de datos** `[x_min, x_max]` y **paso de las marcas** `s`; el paso solo decide cuántas marcas/etiquetas se dibujan, no cambia la escala |
| `x_length=L` | la **longitud física** del eje en pantalla (unidades de Manim) |
| escala | `x_length / (b - a)`, el número de unidades de Manim por cada unidad de datos |
| valores por defecto | `Axes()` → `x_range=[-7,7,1]`, `x_length≈12`, `y_range=[-4,4,1]`, `y_length≈6`; `NumberPlane()` → `x_length=None` (1 unidad de datos = 1 unidad de Manim) |
| tupla de dos elementos | `x_range=[0, 5]` es equivalente a `[0, 5, 1]` |
| rango sin 0 | mueve el 0 (o el extremo más cercano) al centro automáticamente, y `c2p` sigue calculando a partir de las coordenadas de datos |

## coords_to_point / c2p (datos → pantalla)

```python
def coords_to_point(self, *coords: float | Sequence[float] | np.ndarray) -> np.ndarray
```

Alias `c2p(*coords)`, y también puede escribirse `ax @ (x, y)`. La única forma correcta de colocar cualquier elemento.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*coords` | `float \| Sequence[float] \| np.ndarray` | obligatorio | punto único `ax.c2p(1, 2)` / `ax.c2p([1, 2])`; por lotes `ax.c2p([x0,x1,...], [y0,y1,...])`; añada un tercer argumento para 3D |

> **Devuelve**: un `np.ndarray` cuya forma coincide con la de la entrada (un punto único es una coordenada de escena `(3,)`).

## point_to_coords / p2c (pantalla → datos)

```python
def point_to_coords(self, point: Point3DLike) -> np.ndarray
```

La inversa de `c2p`, a menudo usada para averiguar "qué punto del gráfico es este".

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | obligatorio | un punto de la escena; también puede pasar una lista de puntos `[RIGHT, [0,1,0]]` |

> **Devuelve**: un `np.ndarray` (p. ej. `[4.0, 7.0]`); si pasa una lista de puntos devuelve un arreglo 2D.

## Referencia rápida de sintaxis (el operador @, solo tabla)

```python
ax.c2p(2, 1.5)          # recomendado
ax @ (2, 1.5)           # lo mismo (__matmul__)
ax.p2c(point)           # inverso, recomendado
[1.0, 0.5, 0.0] @ ax    # inverso; solo se permite una list/tuple simple,
                        # numpy captura primero el np.ndarray y lanza un error -- use p2c
NumberLine() @ 3        # versión para recta numérica: valor -> punto (es decir, n2p)
```

Versión polar: `CoordinateSystem.polar_to_point(radius, azimuth)` (alias `pr2pt`), `point_to_polar(point)` (alias `pt2pr`); internamente son la transformación trigonométrica de `c2p`/`p2c`; véase [Coordenadas polares y 3D](07-Coordenadas-polares-y-3D.md) para más detalles.

#### Ejemplo: conversión con `c2p`/`p2c`/`@`/por lotes

Este ejemplo demuestra tres usos:

- el punto verde se coloca mediante `c2p`, y el resultado de la lectura inversa con `p2c` se muestra a su lado.
- el punto amarillo demuestra la forma `@` y usa un `assert` para una autocomprobación de ida y vuelta.
- tres puntos azules demuestran cómo "pasar dos arreglos para convertir un lote de una vez".

```python
import numpy as np

from real_time_manim import Scene, Axes, Dot, Text, VGroup, \
    YELLOW, GREEN, BLUE, GREY_B, UP, DOWN, UR, DL, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class C2PDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("03-c2p-p2c", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=8, y_length=5, tips=False)   # sistema de coordenadas sin flechas
        ax.add_coordinates()   # números de las marcas
        labels = ax.get_axis_labels("x", "y")   # nombres de los ejes
        lab = Text("p = ax.c2p(2, 1.5)   coords = ax.p2c(p)",
                   font_size=26, color=GREY_B).to_edge(DOWN)   # etiqueta con la descripción del método
        win.play(Create(ax), FadeIn(labels), FadeIn(lab), run_time=1.5)   # el sistema de coordenadas y las etiquetas aparecen juntos

        p = ax.c2p(2, 1.5)   # "c2p": coordenadas de datos -> coordenadas de pantalla, la única forma correcta de colocar elementos
        dot = Dot(p, color=GREEN)   # un punto verde en el resultado de c2p
        coords = ax.p2c(p)   # "p2c": coordenadas de pantalla -> coordenadas de datos (la inversa de c2p)
        readout = Text("p2c=(%.1f, %.1f)" % (coords[0], coords[1]),   # muestra en pantalla el resultado de la lectura inversa
                       font_size=28, color=GREEN).to_corner(UR, buff=0.7)   #top-right corner, clear of the tick numbers
        win.play(FadeIn(dot), FadeIn(readout), run_time=1.0)   # el punto verde y el texto de lectura inversa aparecen con fundido
        win.play(Wait(1.2))   # pausa de 1.2 s para ver el resultado de la lectura inversa

        q = ax @ (1, -2)   # la forma "@": equivalente a ax.c2p(1, -2)
        assert np.allclose(ax.p2c(q), [1, -2], atol=1e-6)   # autocomprobación de ida y vuelta: p2c(c2p(x)) == x
        dot2 = Dot(q, color=YELLOW)   # un punto amarillo en el resultado de @
        tag2 = Text("ax @ (1,-2)", font_size=26, color=YELLOW).next_to(dot2, DL, buff=0.2)
        win.play(FadeIn(dot2), FadeIn(tag2), run_time=1.0)   # el punto amarillo y la etiqueta aparecen con fundido

        batch = ax.c2p([-3, 0, 3], [-2, 0, 2])   # conversión por lotes: pase dos arreglos de igual longitud para calcular 3 puntos a la vez
        dots3 = VGroup(*[Dot(pt, color=BLUE) for pt in batch])   # tres puntos azules colocados sobre la diagonal
        win.play(FadeIn(dots3), run_time=0.9)   # los tres puntos azules aparecen con fundido
        win.play(Wait(1.6))   # espere 1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: el punto verde se posiciona con `ax.c2p(2, 1.5)`; sea cual sea la escala del sistema de coordenadas, `c2p` da la coordenada de pantalla correcta. Después `ax.p2c(p)` convierte la coordenada de pantalla de vuelta a `(2.0, 1.5)` y la muestra, lo que demuestra que ambas son inversas. El punto amarillo se coloca con `ax @ (1, -2)`, y `assert np.allclose(ax.p2c(q), [1, -2])` realiza una autocomprobación de ida y vuelta. Por último, `ax.c2p([-3, 0, 3], [-2, 0, 2])` pasa dos arreglos de igual longitud y convierte los tres puntos de la diagonal de una sola vez, mucho más rápido que un bucle cuando se coloca un lote de puntos.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/03-Coordinate-Conversion-c2p_p2c.mp4" controls width="560"></video>

> Nota:
>
> - El `@` inverso (`point @ ax`) solo acepta una `list`/`tuple` simple; numpy captura un `np.ndarray` y lo interpreta como multiplicación de matrices, lo que lanza un error; use siempre `p2c` para la dirección inversa.
> - El valor devuelto por `c2p` es un `np.ndarray`; no espere que sea un mobject `Point`.

## add_coordinates en detalle (solo tabla)

Referencia rápida de sintaxis de `CoordinateSystem.add_coordinates(*axes_numbers, **kwargs)` (para todos los detalles de los parámetros y ejemplos, véase [02-Sistema-de-coordenadas-bidimensional-Axes](02-Sistema-de-coordenadas-bidimensional-Axes.md)):

| Forma | Efecto |
| --- | --- |
| `ax.add_coordinates()` | todos los ejes usan los números de marca por defecto |
| `ax.add_coordinates(None, [0, 0.5, 1])` | el eje x conserva su valor por defecto, el eje y muestra solo los valores indicados |
| `ax.add_coordinates(range(0, 9, 2), None)` | cambia solo el eje x, el eje y no se toca |
| `ax.add_coordinates({1: "Mon", 2: "Tue"}, None)` | mapeo con dict: valor → etiqueta arbitraria (un `str` se convierte automáticamente en `MathTex`) |
| `ax.add_coordinates(..., font_size=24)` | los `**kwargs` se pasan a `add_numbers`/`add_labels` |

Forma para tres ejes (`ThreeDAxes`): `ax.add_coordinates(x_labels, None, z_labels)`; recupere las etiquetas con `ax.coordinate_labels`.

---

Véase también: [Sistema de coordenadas bidimensional](02-Sistema-de-coordenadas-bidimensional-Axes.md) · [Métodos de la recta numérica](01b-Métodos-de-la-recta-numérica-conversión-etiquetas-y-marcas.md) · [Coordenadas polares y 3D](07-Coordenadas-polares-y-3D.md)
