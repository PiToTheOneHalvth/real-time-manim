# Las clases de homotopía restantes: Smoothed / Complex / PhaseFlow

Las tres clases de la sección «7.3 Homotopy» del manual además de `Homotopy`: una reasignación puntual suavizada, un accionamiento mediante función compleja y un campo vectorial que acumula desplazamiento.

Se ha verificado que las tres clases se pueden renderizar (firmas copiadas del manual, fuente `animation/movement.py`), y cada uno de los tres ejemplos tiene su propio clip. `SmoothedVectorizedHomotopy` necesita una solución provisional para un fallo de upstream con el renderizado simple por línea de comandos (véanse el ejemplo y la nota).

## Parámetros

### SmoothedVectorizedHomotopy

```python
SmoothedVectorizedHomotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

Hereda de `SmoothedVectorizedHomotopy(Homotopy)` (**sin `__init__` propio**; la firma se hereda por completo de `Homotopy`), de `animation/movement.py` (sin docstring; organizada a partir del código fuente). Se usa como `Homotopy`, pero llama a `make_smooth()` sobre el resultado en cada fotograma para mantener la curva suave (solo es válido para `VMobject`; de lo contrario, falla un `assert`).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | recibe las coordenadas antiguas y el tiempo, y devuelve las nuevas coordenadas (igual que `Homotopy`). **acepta** cualquier función de cuatro argumentos |
| `mobject` | `Mobject` | — | el objeto que se deforma; **debe ser un `VMobject`** (un objeto vectorial) |
| `run_time` | `float` | `3` | duración (segundos) |
| `apply_function_kwargs` | `dict \| None` | `None` | parámetros que se reenvían a `Mobject.apply_function`. Corregido (2026-10-16, prueba `tests/test_gap_transform_motion.py`): la causa real era que `VMobject.apply_function` de upstream declaraba `about_point` / `about_edge` sin pasarlos a la clase padre (cierto en 0.19-0.21), y RTM lo corrige con un cambio de una línea en la copia embebida más un parche en tiempo de ejecución idempotente (que también surte efecto para un manim externo ya importado) |
| `**kwargs` | `Any` | — | parámetros comunes de `Animation` (`rate_func`…) |

> **Devuelve**: `Animation` (páselo a `play` para reproducirlo).

#### Ejemplo: un círculo aplastado suavemente y luego estirado

Un círculo azul se transforma punto a punto mediante `squash(x, y, z, t)`: se estira a lo largo de x y se aplasta a lo largo de y a medida que avanza `t`, y su contorno se mantiene suave en todo momento.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SmoothedHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la ventana manim llamada "self" con la ventana RTM llamada "win"
        title = Text("02b-SmoothedVectorizedHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("SmoothedVectorizedHomotopy(squash, c, run_time=2.9,", font_size=30, color=GREY_B)
        l2 = Text("                            rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de la firma
        c = Circle(radius=1.0, color=BLUE).set_fill(BLUE, 0.4).shift(DOWN * 1.5)   # círculo azul
        win.play(FadeIn(sig, shift=DOWN), FadeIn(c), run_time=0.9)   # hacer aparecer con fundido la etiqueta y el círculo

        def squash(x, y, z, t):   # parámetro "homotopy": estirar x, aplastar y
            return (x * (1.0 + 0.9 * t), y * (1.0 - 0.45 * t), z)
        note = Text("resampled every frame: edges slide along the curve -- inherent to the Smoothed class",
                    font_size=22, color=GREY_B).to_edge(DOWN)   #say it up front so it does not look like a bug
        self.add(note)
        win.play(SmoothedVectorizedHomotopy(squash, c, run_time=2.9, rate_func=linear))
        win.play(Wait(1.6))   #hold to view the result

        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `squash(x, y, z, t)` lleva cada punto a `(x*(1+0.9t), y*(1-0.45t))`; a lo largo de 1.8 segundos, el círculo azul se estira lateralmente hasta 1.9 veces mientras se aplasta hasta la mitad de su altura.

`SmoothedVectorizedHomotopy` llama a `make_smooth()` sobre el resultado en cada fotograma, por lo que el contorno se mantiene como una curva suave mientras se estira y nunca desarrolla esquinas.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-smoothed.mp4" controls width="560"></video>

> Nota: en upstream manim 0.21, `SmoothedVectorizedHomotopy.interpolate_submobject` usa `VMobject` sin importarlo, así que con manim simple la primera interpolación lanza `NameError`; añadir `movement.VMobject = VMobject` lo corrige (el `compat.py` de RTM ya incluye esta corrección, y el ejemplo se renderiza correctamente).

### ComplexHomotopy

```python
ComplexHomotopy(complex_homotopy, mobject, **kwargs)
```

Hereda de `ComplexHomotopy(Homotopy)`, de `animation/movement.py`. Describe la deformación con una función compleja `C × [0,1] -> C`: internamente trata `(x, y)` como el número complejo `z`, calcula `complex_homotopy(complex(x, y), t)` y luego toma las partes real e imaginaria (la coordenada `z` no cambia).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `complex_homotopy` | `Callable[[complex, float], complex]` | — | recibe un número complejo y el tiempo, y devuelve un nuevo número complejo. **acepta**, por ejemplo, `lambda z, t: z * np.exp(1j * t * PI / 2)` (una rotación en el plano complejo) |
| `mobject` | `Mobject` | — | el objeto que se deforma |
| `**kwargs` | `Any` | — | los parámetros `run_time=3` y `apply_function_kwargs` de `Homotopy`, y los parámetros comunes de `Animation` |

> **Devuelve**: `Animation` (páselo a `play` para reproducirlo).

#### Ejemplo: multiplicar por e^(i*t*PI/2) lo gira 90° en el sitio en el plano complejo

Cada punto del cuadrado rojo se trata como un número complejo; tras multiplicarlo por el factor de rotación, gira 90° en el sitio.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la ventana manim llamada "self" con la ventana RTM llamada "win"
        title = Text("02b-ComplexHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("ComplexHomotopy(lambda z, t: z*e^(i*t*PI/2), sq,", font_size=30, color=GREY_B)
        l2 = Text("                run_time=2.9)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de la firma
        sq = Square(side_length=1.6, color=RED).set_fill(RED, 0.4).shift(DOWN * 1.5)   # cuadrado rojo
        win.play(FadeIn(sig, shift=DOWN), FadeIn(sq), run_time=0.9)   # hacer aparecer con fundido la etiqueta y el cuadrado
        win.play(ComplexHomotopy(lambda z, t: z * np.exp(1j * t * np.pi / 2), sq,   # parámetro "complex_homotopy" (rotación en el plano complejo)
                                 run_time=2.9))
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `lambda z, t: z * np.exp(1j * t * np.pi / 2)` es «multiplicar un número complejo por otro de módulo 1 cuyo argumento crece de 0 a PI/2 con `t`», lo que geométricamente equivale a girar cada punto 90° en sentido antihorario alrededor del origen.

A lo largo de 1.8 segundos, el cuadrado rojo completa su giro de 90° en el sitio, y la coordenada `z` (perpendicular a la página) no se ve afectada.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-complex.mp4" controls width="560"></video>

### PhaseFlow

```python
PhaseFlow(function, mobject, virtual_time=1, suspend_mobject_updating=False,
          rate_func=linear, **kwargs)
```

Hereda de `PhaseFlow(Animation)`, de `animation/movement.py` (sin docstring; organizada a partir del código fuente). **Acumula desplazamiento fotograma a fotograma** a lo largo del campo vectorial `function(point) -> velocity` (desplazamiento por fotograma `Δ = virtual_time * (rate_func(a2) - rate_func(a1)) * function(p)`), haciendo que una forma se mueva siguiendo el flujo de fase.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | el campo vectorial: recibe un punto y devuelve una velocidad. **acepta**, por ejemplo, `lambda p: np.array([-p[1], p[0], 0])` (un campo que rota alrededor del origen) |
| `mobject` | `Mobject` | — | el objeto que se empuja |
| `virtual_time` | `float` | `1` | multiplicador del desplazamiento |
| `suspend_mobject_updating` | `bool` | `False` | si se suspenden los updaters (en una escena sin updaters, `True`/`False` se ven igual) |
| `rate_func` | `Callable` | `linear` | función de progreso |
| `**kwargs` | `Any` | — | parámetros comunes de `Animation` |

> **Devuelve**: `Animation` (páselo a `play` para reproducirlo).

#### Ejemplo: un punto empujado por un campo vectorial traza un arco alrededor de un centro

Un punto gris es empujado por un campo vectorial giratorio para trazar un arco alrededor de un punto central situado abajo a la izquierda.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class PhaseFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la ventana manim llamada "self" con la ventana RTM llamada "win"
        title = Text("02b-PhaseFlow", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("PhaseFlow(lambda p: [-p[1]-1.3, p[0], 0], dot,", font_size=30, color=GREY_B)
        l2 = Text("          virtual_time=1.2, run_time=3.2, rate_func=linear)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de la firma
        dot = Dot(radius=0.13, color=GREY_B).shift(LEFT * 1.9 + DOWN * 1.3)   # el punto empujado por el campo vectorial
        center = Dot(radius=0.06, color=GREY_B).shift(DOWN * 1.3)   # el centro de rotación del campo vectorial
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(dot, center)), run_time=0.9)   # hacer aparecer con fundido la etiqueta y los puntos
        win.play(PhaseFlow(lambda p: np.array([-p[1] - 1.3, p[0], 0.0]), dot,   # parámetro "function" (el campo vectorial)
                           virtual_time=1.2, run_time=3.2, rate_func=linear))   # parámetro "virtual_time / run_time / rate_func"
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el campo vectorial `lambda p: [-p[1]-1.3, p[0], 0]` es el campo de «rotación en sentido antihorario alrededor del punto `(-1.3, 0)`»; `PhaseFlow` integra un pequeño paso con la velocidad actual en cada fotograma, y el punto gris es empujado para trazar un arco alrededor del punto gris central de abajo.

`virtual_time=1.2` es el multiplicador del paso (cuanto mayor, más rápido avanza), y `rate_func=linear` mantiene toda la ejecución a una velocidad constante.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-phaseflow.mp4" controls width="560"></video>

No demostrado:

- `apply_function_kwargs` de `SmoothedVectorizedHomotopy`: corregido y utilizable (2026-10-16, prueba `tests/test_gap_transform_motion.py`); con el valor predeterminado `None`, la imagen coincide con la versión anterior, por lo que esta página no tiene un clip aparte para ello.
- `suspend_mobject_updating` de `PhaseFlow`: sin vídeo; en una escena sin updaters, pasar `True`/`False` se ve exactamente igual (`PhaseFlow` no tiene ningún parámetro `apply_function_kwargs`; véase su fila `**kwargs`).

---

Véase también: [A lo largo de una trayectoria y homotopía](02-Moverse-a-lo-largo-de-una-ruta-y-homotopía-MoveAlongPath-Homotopy.md) · [Animaciones de rotación](01-Animaciones-de-rotación-Rotate-y-Rotating.md)
