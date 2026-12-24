# Moverse a lo largo de una ruta y homotopía (MoveAlongPath / Homotopy)

Las dos clases principales de las secciones «7.2 Moverse a lo largo de una ruta» y «7.3 Homotopy (controlada por una función punto a punto)» del manual: una avanza un objeto de forma proporcional a lo largo de una ruta vectorial, la otra reasigna toda la forma punto por punto con `(x, y, z, t) -> (x', y', z')`.

Ambas clases están verificadas como renderizables (pasan por la implementación nativa de RTM), y los dos ejemplos tienen cada uno su propio clip. Las otras tres clases de la misma sección están en [Más clases de homotopía](02b-Las-clases-de-homotopía-restantes-Smoothed-Complex-PhaseFlow.md).

## Parámetros

### MoveAlongPath

```python
MoveAlongPath(mobject, path, suspend_mobject_updating=False, **kwargs)
```

Hereda de `MoveAlongPath(Animation)`, de `animation/movement.py`. Avanza un objeto **de forma proporcional a lo largo de la ruta de otro VMobject** (en cada fotograma toma `path.point_from_proportion(rate_func(alpha))` y hace `move_to`); esta es la respuesta estándar para «un punto que traza una trayectoria» y «un objeto que se mueve a lo largo de una curva».

Nota: solo mueve la posición, no cambia la orientación.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto que se mueve |
| `path` | `VMobject` | — | la ruta. **acepta** solo objetos vectoriales: `Line`, `Arc`, `Circle`, un `VMobject` personalizado… |
| `suspend_mobject_updating` | `bool` | `False` | si se suspenden los updaters (mantenga `False` cuando la ruta necesite updaters; con una ruta que no tiene ninguno, `True`/`False` se ven igual) |
| `**kwargs` | `Any` | — | parámetros comunes de `Animation` (`run_time`, `rate_func`, `lag_ratio`…) |

> **Devuelve**: `Animation` (pásala a `play` para reproducirla).

#### Ejemplo: un punto naranja da una vuelta a una ruta circular dibujada

Primero se dibuja una ruta circular gris (para que la trayectoria sea visible), y un punto naranja recorre una vuelta completa a lo largo de ella a tasa constante.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait

class MoveAlongPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la ventana de manim llamada "self" con la ventana RTM llamada "win"
        title = Text("02-MoveAlongPath", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        sig = Text("MoveAlongPath(dot, path, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # etiqueta de la firma
        path = Circle(radius=1.9, color=GREY_B).shift(DOWN * 0.9)   # ruta circular gris
        dot = Dot(radius=0.14, color=ORANGE).move_to(path.point_from_proportion(0.0))   # punto naranja en el punto de inicio
        win.play(FadeIn(sig, shift=DOWN), FadeIn(dot), run_time=0.9)   # aparecer con fundido la etiqueta y el punto
        win.play(Create(path, run_time=1.5, rate_func=linear))   # dibujar la ruta (para que la trayectoria sea visible)
        win.play(MoveAlongPath(dot, path, run_time=3.2, rate_func=linear))   # parámetro "path / run_time / rate_func"
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: primero usa `Create` para dibujar la propia ruta circular gris, luego `MoveAlongPath(dot, path, run_time=2.0, rate_func=linear)` mueve el punto naranja sobre la trayectoria en cada fotograma tomando `path.point_from_proportion(alpha)`; solo se mueve la posición, la orientación no cambia. `rate_func=linear` hace que la vuelta completa sea uniforme.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-movealongpath.mp4" controls width="560"></video>

> Nota:
>
> - `rate_func` decide directamente la curva de velocidad a lo largo de la ruta: `linear` es tasa constante, `smooth` es lento en ambos extremos y rápido en el medio.
> - Si cambia la forma de la ruta, el siguiente punto muestreado cambia con ella, y por eso una ruta tiene sentido como línea de trayectoria visible.

### Homotopy

```python
Homotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

Hereda de `Homotopy(Animation)`, de `animation/movement.py`. **Reasigna toda la forma punto por punto** mediante la función que proporcione, `(x, y, z, t) -> (x', y', z')`, con `t` yendo de 0 a 1.

Puede producir deformaciones continuas de todo el cuerpo, como «un bloque empujado hacia una onda» o «flujo de limo».

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | recibe las coordenadas antiguas y el tiempo, y devuelve las nuevas coordenadas. **acepta** cualquier función de cuatro argumentos (p. ej. `lambda x, y, z, t: (x, y + .3*np.sin(x+2*PI*t), z)`) |
| `mobject` | `Mobject` | — | el objeto que se deforma (se recalcula en cada fotograma a partir de una copia del estado inicial) |
| `run_time` | `float` | `3` | duración (segundos) |
| `apply_function_kwargs` | `dict \| None` | `None` | parámetros reenviados a `Mobject.apply_function` (p. ej. `about_point` / `about_edge`). Ya se aceptan y reenvían (completado el 2026-10-16, prueba `tests/test_gap_transform_motion.py`): una clave ilegal lanza `TypeError` en el momento de la construcción; cuando no se pasan, el comportamiento es idéntico bit a bit al anterior |
| `**kwargs` | `Any` | — | parámetros comunes de `Animation` (`rate_func`…) |

> **Devuelve**: `Animation` (pásala a `play` para reproducirla).

#### Ejemplo: un rectángulo reasignado punto por punto a una banda ondulada

Un rectángulo amarillo se reasigna fotograma a fotograma mediante `wave(x, y, z, t)` durante 2 segundos hasta convertirse en una banda ondulada que fluctúa.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait


class HomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la ventana de manim llamada "self" con la ventana RTM llamada "win"
        title = Text("02-Homotopy", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        sig = Text("Homotopy(wave, rect, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # etiqueta de la firma
        rect = Rectangle(width=4.4, height=1.6, color=YELLOW).set_fill(YELLOW, 0.35).shift(DOWN * 1.2)   # rectángulo amarillo
        win.play(FadeIn(sig, shift=DOWN), FadeIn(rect), run_time=0.9)   # aparecer con fundido la etiqueta y el rectángulo

        def wave(x, y, z, t):   # parámetro "homotopy": (x, y, z, t) -> (x', y', z')
            return (x, y + 0.45 * np.sin(2.2 * x + 2.0 * np.pi * t), z)

        win.play(Homotopy(wave, rect, run_time=3.2, rate_func=linear))   # parámetro "homotopy / run_time / rate_func"
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `Homotopy(wave, rect, run_time=2.0, rate_func=linear)` reasigna cada vértice del rectángulo fotograma a fotograma mediante `wave(x, y, z, t)` durante 2 segundos; se añade un seno que varía con `x` y el tiempo a lo largo de `y`, de modo que el rectángulo se convierte en una banda ondulada que oscila de un lado a otro.

`t` va de 0 a 1 y la función no deja desplazamiento residual, por lo que al final vuelve a su forma original.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-homotopy.mp4" controls width="560"></video>

> Nota: `Homotopy` recalcula cada fotograma a partir de una **copia del estado inicial**, así que no espere que «se detenga en un estado intermedio» al terminar; para la versión suavizada (que llama a `make_smooth()` en cada fotograma), véase `SmoothedVectorizedHomotopy` en [Más clases de homotopía](02b-Las-clases-de-homotopía-restantes-Smoothed-Complex-PhaseFlow.md).

---

Véase también: [Animaciones de rotación](01-Animaciones-de-rotación-Rotate-y-Rotating.md) · [Más clases de homotopía](02b-Las-clases-de-homotopía-restantes-Smoothed-Complex-PhaseFlow.md) · [Animaciones con updater](../Animaciones-con-updaters/01-Animaciones-updater-y-herramientas-updater-UpdateFromFunc-y-similares.md)
