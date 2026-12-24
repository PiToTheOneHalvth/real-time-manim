# Animaciones de rotación: Rotate y Rotating

El "7.1 Rotation" del manual tiene dos clases: `Rotate` gira un objeto en `angle` **de una sola vez** (la versión nativa de RTM hornea una rotación real por fotograma cuando se da un pivote explícito o un eje distinto de z); `Rotating` es un giro continuo que "realmente rota fotograma a fotograma".

Ambas clases están verificadas como renderizables (`Rotate`/`Rotating` pasan por la implementación nativa de RTM), y cada uno de los tres ejemplos tiene su propio clip.

## Parámetros

### Rotate

```python
Rotate(mobject, angle=PI, axis=OUT, about_point=None, about_edge=None, **kwargs)
```

Hereda de `Rotate(Animation)` (implementación nativa de RTM, `real_time_manim/animations/rotate.py`; **no** es una subclase de `Transform`). Rota el objeto en `angle` radianes **de una sola vez** (por defecto `PI`).

RTM usa **horneado por fotograma** — cuando se da un `about_point`/`about_edge` explícito (o un eje distinto de z), cada fotograma aplica una rotación real del conjunto de puntos / una órbita alrededor del pivote, y el estado final coincide con CE punto por punto; cuando solo gira alrededor del propio centro del objeto con el eje paralelo a z, recurre al canal de dibujo escalar del renderizador (el más barato).

Cuando no se da `about_point` se usa el centro del objeto; `about_edge` permite que un borde de la caja envolvente actúe como centro de rotación (p. ej. `about_edge=UP`).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto que se rota |
| `angle` | `float` | `PI` | ángulo de rotación (radianes). **acepta** valores en radianes como `PI`, `2*PI/3`, `90 * DEGREES` |
| `axis` | `Vector3DLike` | `OUT` | eje de rotación (en 2D ese es el eje z). Ya conectado (completado 2026-10-16, test `tests/test_gap_transform_motion.py`): con el eje paralelo a ±z usa el canal de dibujo escalar e invierte el ángulo según el signo del eje (`axis=IN` rota en sentido contrario, lo que antes no hacía absolutamente nada); otros ejes toman una rotación 3D de Rodrigues por fotograma (en una escena 2D esto se manifiesta como compresión en perspectiva, en una escena 3D como una rotación completa). **Nota de uso**: `axis` es fundamentalmente un parámetro 3D, por lo que cambiarlo en 2D normalmente no tiene efecto visible (paralelo a z equivale a un espejo/inversión) |
| `about_point` | `Point3DLike \| None` | `None` | centro de rotación; `None` usa `mobject.get_center()`; **acepta** un punto de coordenadas |
| `about_edge` | `Vector3DLike \| None` | `None` | cuando `about_point` es `None`, un borde de la caja envolvente puede reemplazar al centro (p. ej. `UP`). Ya conectado (completado 2026-10-16): precedencia `about_point` > `about_edge` (toma `get_critical_point(about_edge)`) > si no se da ninguno, se mantiene el propio centro por defecto |
| `**kwargs` | `Any` | — | parámetros comunes de `Animation` (`run_time`, `rate_func`…). El `Rotate` nativo de RTM no es una subclase de `Transform`, por lo que los dos kwargs `path_arc`/`path_func` se siguen absorbiendo en `Rotate` — una trayectoria en arco requiere pasar por `Transform` (véase [Transform Core](../Transformaciones/01-Núcleo-de-Transform-convertir-A-en-B.md)) |

> **Devuelve**: `Animation` (pásalo a `play` para reproducirlo).

#### Ejemplo: rotar 120° alrededor de un punto fijo naranja

El punto naranja es el centro de rotación; el cuadrado azul orbita a su alrededor 120°; `rate_func=smooth` suaviza la entrada y la salida.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-Rotate", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("Rotate(sq, angle=2*PI/3, about_point=PIVOT,", font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.5, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma
        pivot = Dot(point=ORIGIN + DOWN * 1.4, radius=0.09, color=ORANGE)   # centro de rotación
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).move_to(pivot.get_center() + RIGHT * 2.6)   # cuadrado azul
        win.play(FadeIn(sig), FadeIn(VGroup(pivot, sq)), run_time=0.9)   # fundir la etiqueta y las figuras
        win.play(Rotate(sq, angle=2 * PI / 3, about_point=pivot.get_center(),   # parámetro "angle / about_point"
                        run_time=2.5, rate_func=smooth))                        # parámetro "run_time / rate_func"
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el `Rotate` nativo de RTM, cuando se le da un `about_point` explícito, **hornea una rotación real por fotograma** — cada punto del cuadrado azul orbita alrededor del punto naranja 120°; solo cuando no se da `about_point` recurre a girar alrededor del propio centro del objeto.

El giro de 120° tarda 1.6 segundos, y `rate_func=smooth` suaviza la entrada y la salida.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotate.mp4" controls width="560"></video>

> Nota:
>
> - `Rotate` gira hacia un **estado final interpolado**; pero la versión nativa de RTM, cuando se le da un `about_point`/`about_edge` explícito (como hace el ejemplo), **hornea la rotación/órbita real por fotograma**, por lo que el estado final coincide con CE punto por punto. Solo cuando gira alrededor de su propio centro con el eje paralelo a z usa el canal escalar del renderizador.
> - `axis`/`about_edge` ya están conectados en el lado de RTM (marcados en la tabla de parámetros, test `tests/test_gap_transform_motion.py`). En 2D, `axis` solo tiene efecto visible cuando es paralelo a ±z (`axis=IN` rota en sentido contrario); para un giro continuo que "realmente rota en cada fotograma", véanse los dos ejemplos de `Rotating` a continuación.

### Rotating

```python
Rotating(mobject, angle=TAU, axis=None, about_point=None, about_edge=None,
         run_time=5, rate_func=linear, **kwargs)
```

Hereda de `Rotating(Animation)` (**no** es una subclase de `Rotate`, ni de `Transform`), de `real_time_manim/animations/rotating.py`. Es una animación de **rotación continua**: cada fotograma restablece el objeto a su estado inicial y luego lo gira en `rate_func(alpha)*angle` (con un `about_point`/`about_edge` explícito o un eje distinto de z hornea una rotación real 3D / centrada en el pivote por fotograma).

Así "realmente rota" y no se distorsiona a través de la interpolación. Por defecto da una vuelta completa en 5 segundos a velocidad constante, útil para engranajes, manecillas de reloj y objetos 3D.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto que se rota |
| `angle` | `float` | `TAU` | ángulo total de rotación (radianes). **acepta** `TAU`, `180 * DEGREES`, `PI`… |
| `axis` | `Vector3DLike \| None` | **`None`** | el valor por defecto de la firma nativa de RTM es **`None`** (semánticamente equivalente a `OUT`: `_is_3d_axis()` trata `None` como un eje no 3D, e `interpolate` lo maneja como `OUT`); **el valor por defecto de la firma de ManimCE se escribe como `OUT`** — ambos se comportan igual, solo difiere la forma de escribir el valor por defecto. **acepta** `OUT` (hacia delante) e `IN` (giro inverso en un fotograma 2D) |
| `about_point` | `Point3DLike \| None` | `None` | centro de rotación; `None` usa el centro del objeto. Pasar un valor explícito hornea una órbita real por fotograma |
| `about_edge` | `Vector3DLike \| None` | `None` | cuando `about_point` es `None`, un borde de la caja envolvente actúa como pivote (p. ej. `UP` = el borde superior como bisagra) |
| `run_time` | `float` | `5` | duración total (segundos) |
| `rate_func` | `Callable` | `linear` | función de progreso. **acepta** `linear` (velocidad constante), `rush_into`, `smooth`… |
| `**kwargs` | `Any` | — | parámetros comunes de `Animation`. No es una subclase de `Transform`, por lo que `path_arc`/`path_func` se absorben y no hacen nada |

> **Devuelve**: `Animation` (pásalo a `play` para reproducirlo).

#### Ejemplo: axis=IN invierte el giro en un fotograma 2D

Una flecha dorada gira continuamente 180° con `Rotating`, y `axis=IN` invierte la dirección del giro en el fotograma 2D.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingAxisDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-RotatingAxis", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("Rotating(arrow, angle=180*DEGREES, axis=IN,", font_size=30, color=GREY_B)
        l2 = Text("          run_time=2.3, rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma
        arrow = Arrow(ORIGIN, RIGHT * 2.0, buff=0, color=GOLD).shift(DOWN * 1.6)   # flecha dorada
        win.play(FadeIn(sig, shift=DOWN), FadeIn(arrow), run_time=0.9)   # fundir la etiqueta y la flecha
        win.play(Rotating(arrow, angle=180 * DEGREES, axis=IN,   # parámetro "angle / axis=IN" (giro inverso en el fotograma 2D)
                          run_time=2.3, rate_func=linear))       # parámetro "run_time / rate_func"
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `Rotating` restablece el objeto a su estado inicial en cada fotograma y luego lo gira en `rate_func(alpha)*angle`, por lo que "realmente rota" y no se distorsiona a través de la interpolación; `linear` es velocidad constante. Con el mismo `angle=180*DEGREES`, cambiar `axis` del valor por defecto `OUT` a `IN` invierte la dirección del giro en el fotograma 2D.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_axis.mp4" controls width="560"></video>

#### Ejemplo: about_edge voltea 90° con el borde superior como bisagra

Un triángulo verde azulado se voltea 90° alrededor de su borde superior como bisagra.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingEdgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-RotatingEdge", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("Rotating(tri, angle=90*DEGREES, about_edge=UP,", font_size=30, color=GREY_B)
        l2 = Text("           run_time=2.5, rate_func=rush_into)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma
        tri = Triangle(color=TEAL).scale(1.1).set_fill(TEAL, 0.5).shift(DOWN * 2.0)   # triángulo verde azulado
        win.play(FadeIn(sig, shift=DOWN), FadeIn(tri), run_time=0.9)   # fundir la etiqueta y el triángulo
        win.play(Rotating(tri, angle=90 * DEGREES, about_edge=UP,   # parámetro "about_edge=UP" (el borde superior como bisagra)
                          run_time=2.5, rate_func=rush_into))       # parámetro "run_time / rate_func"
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `about_edge=UP`, sin dar `about_point`, usa el borde superior de la caja envolvente como pivote — el triángulo se balancea como una bisagra colgada de su borde superior; `rate_func=rush_into` es lento al principio y rápido después, terminando de forma nítida.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_edge.mp4" controls width="560"></video>

No demostrado: `axis` / `about_edge` de `Rotate` — ya conectados (completado 2026-10-16, el test `tests/test_gap_transform_motion.py` cubre el giro inverso con `axis=IN`, la precedencia de pivote `about_edge` y la trayectoria 3D de Rodrigues con eje distinto de z), pero esta página aún no tiene un clip dedicado. Los parámetros homónimos de `Rotating` se demuestran con los dos ejemplos anteriores.

---

Véase también: [Along Path and Homotopy](02-Moverse-a-lo-largo-de-una-ruta-y-homotopía-MoveAlongPath-Homotopy.md) · [Wait, Rate and Speed](../Espera-y-velocidad/01-Espera-rate-y-velocidad-Wait-ChangeSpeed-Animation.md) · [Scaling, Rotation and Stretching (Mobject methods)](../../02-Mobject/04-Escalado-rotación-y-estiramiento.md)
