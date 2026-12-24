# Eliminación inversa: Uncreate / Unwrite / Add

Esta sección cubre las clases archivadas bajo «eliminación inversa»:

- `Uncreate`: `Create` reproducido al revés.
- `Unwrite`: simula borrar texto a mano.
- `Add`: la versión animada de «poner en la escena»: no borra nada, pero, como las dos anteriores, controla objetos que entran y salen de la escena mediante una animación, y se puede secuenciar en una línea de tiempo.

## Parámetros

### `Uncreate`

```python
Uncreate(mobject, run_time=1.0, lag_ratio=1.0, remover=True,
         rate_func=None, reverse_rate_function=True, **kwargs)
```

Hereda de `Uncreate(Create)`. Es `Create` reproducido al revés: **borra a lo largo de la trayectoria en orden inverso** un objeto que ya se ha dibujado y, por defecto, elimina el objeto de la escena cuando termina. La diferencia con `FadeOut`: es un «redibujado inverso» que expone la trayectoria del trazo, mientras que `FadeOut` desvanece la opacidad de todo el conjunto.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(obligatorio) | el objeto vectorial que se va a borrar |
| `reverse_rate_function` | `bool` | `True` | reproducir al revés. Desde el 2026-10-16 su valor por defecto es la curva `smooth(1-t)` de CE (este parámetro se puede pasar explícitamente); ya no es una reversión lineal |
| `remover` | `bool` | `True` | eliminar de la escena al terminar; **no recomendado** cambiarlo a `False` (tras borrar, permanecer en la escena normalmente no es lo que se desea) |
| `introducer` | `bool` | `False` | la versión RTM **lo acepta** (pasa por el `False` por defecto de `Animation`; pasar `True` explícitamente surte efecto) |
| `run_time` / `lag_ratio` | `float` | `1.0` / `1.0` | mismos valores por defecto que `Create` |
| resto | — | — | parámetros comunes de `Create`/`Animation` (`rate_func=smooth`, etc.) |

> **Devuelve**: una instancia de `Uncreate`.

#### Ejemplo: dibujar primero y luego borrar hacia atrás a lo largo de la trayectoria

Primero `Create` dibuja un cuadrado azul; después se nombran uno por uno los cinco parámetros de `Uncreate` para reproducirlo al revés y borrarlo, eliminándolo de la escena al terminar.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UncreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02-Uncreate", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("Uncreate(mobject, reverse_rate_function=True, remover=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         lag_ratio=1.0, run_time=2.0, rate_func=smooth)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de dos líneas con la signatura de "Uncreate"
        sq = Square(side_length=1.6, color=BLUE).next_to(lab1, DOWN, buff=0.6)   # el cuadrado azul que se dibuja primero y se borra después
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # la etiqueta aparece desvaneciéndose desde abajo
        win.play(Create(sq, run_time=1.7), run_time=1.7)   # dibujar el cuadrado primero
        win.play(
            Uncreate(sq,                            # parámetro "mobject"
                     reverse_rate_function=True,    # parámetro "reverse_rate_function": reproducir al revés
                     remover=True,                  # parámetro "remover": se elimina de la escena una vez borrado
                     lag_ratio=1.0,                 # parámetro "lag_ratio"
                     run_time=2.0,                  # parámetro "run_time"
                     rate_func=smooth),             # parámetro "rate_func"
            run_time=2.0,
        )
        win.play(Wait(1.6))   # pausar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: primero `Create(sq, run_time=1.0)` dibuja el cuadrado azul por completo; después `Uncreate(sq, reverse_rate_function=True, remover=True, lag_ratio=1.0, run_time=1.2, rate_func=smooth)` lo borra hacia atrás a lo largo de la misma trayectoria — en pantalla «desaparece trazo a trazo», y el cuadrado entero sale de la escena una vez borrado. La reproducción inversa proviene de `reverse_rate_function=True` (es el valor por defecto; aquí se nombra uno por uno solo para dejarlo claro).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-uncreate.mp4" controls width="560"></video>

### `Unwrite`

```python
Unwrite(mobject, rate_func=linear, reverse=True, run_time=1.0, **kwargs)
```

Hereda de `Unwrite(Write) ← DrawBorderThenFill(Animation)`. Simula borrar texto/figuras a mano: la imagen pasa de **completa → desaparecida** (`_apply_two_phase` calcula `rate_func(1 - sub_alpha)` a mano).

`reverse` solo decide **desde qué extremo borrar**: `True` (por defecto) borra primero el último submobject; `False` comienza por el primer submobject. `run_time` **por defecto es explícitamente `1.0`** (la versión RTM no toma el «elegir según la longitud» de `Write`), y `lag_ratio` sigue eligiéndose automáticamente como `min(4/length, 0.2)` cuando no se pasa.

El `DrawBorderThenFill.interpolate` heredado **lee `reverse_rate_function`** (invierte `alpha` primero y luego lo entrega al cálculo inverso anterior), así que pasar `True` invierte la imagen una vez más.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(obligatorio) | el objeto que se va a borrar |
| `rate_func` | `Callable` | `linear` | **no recomendado cambiarlo**: el borrado a velocidad constante es lo que mejor encaja con la intuición de «borrar a mano» |
| `reverse` | `bool` | `True` | `True`: borrar desde el último submobject; `False`: desde el primero. En la versión RTM, `reverse` **ya no arrastra `remover`** (`remover` está en la línea siguiente) |
| `run_time` | `float` | `1.0` | **acepta** cualquier número positivo. La versión RTM **fija el valor por defecto en `1.0`** y no elige según la longitud |
| `lag_ratio` | `float \| None` | `None` (→ automático) | **acepta** `0`~`1`; cuando no se pasa es `min(4/max(1,length), 0.2)` |
| `remover` | `bool` | `False` | En la versión RTM es **siempre `False`** por defecto y **ya no está vinculado a `reverse`**. En el lado RTM, el progreso del trazo/submobject se establece en 0 para que quede invisible, pero `Unwrite` no tiene su propio `clean_up_from_scene` (la clase base es `pass`), así que **no se desvincula de la escena al terminar**; incluso pasando `remover=True` explícitamente no se puede desvincular, solo cambia el valor del atributo |
| `reverse_rate_function` | `bool` | `False` | se ha medido que **funciona** (el `DrawBorderThenFill.interpolate` heredado invierte `alpha` con él primero y luego lo entrega al cálculo inverso): el valor por defecto `False` = borrar desde completo hasta desaparecer; pasar `True` invierte una vez más, de modo que la imagen vuelve a «de la nada a completo». La versión RTM usa `False` por defecto, la versión ManimCE usa `True` (los dos valores por defecto son opuestos); el `unwrite` terminado de esta página usa la **versión CE importada en el nivel superior** (véase la nota de «import» anterior), así que se alinea con CE fotograma a fotograma y no implica que los fotogramas intermedios de la versión RTM también coincidan fotograma a fotograma |
| resto | — | — | parámetros comunes de `Write`/`DrawBorderThenFill`/`Animation` |

> **Devuelve**: una instancia de `Unwrite`.

#### Ejemplo: borrado lineal a mano a velocidad constante, reverse=False borra desde el inicio

Primero se escribe «Goodbye Manim»; después se usa el valor no predeterminado `reverse=False` para borrar a mano desde la primera letra, con `run_time`/`lag_ratio` sobrescribiendo explícitamente los valores automáticos.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UnwriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02-Unwrite", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l3 = Text("Unwrite(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.3, lag_ratio=0.2)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de dos líneas con la signatura de "Unwrite"
        txt = Text("Goodbye Manim", font_size=44, color=GREEN).next_to(lab2, DOWN, buff=0.6)   # el texto que se escribe primero y se borra después
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # la etiqueta aparece desvaneciéndose desde abajo
        win.play(Write(txt, rate_func=linear, run_time=1.7), run_time=1.7)   # escribir el texto primero
        win.play(
            Unwrite(txt,                            # parámetro "vmobject"
                    rate_func=linear,               # parámetro "rate_func": borrado a mano a velocidad constante
                    reverse=False,                  # parámetro "reverse": no predeterminado, borrar desde el inicio
                    run_time=2.3,                   # parámetro "run_time"
                    lag_ratio=0.2),                 # parámetro "lag_ratio"
            run_time=2.3,
        )
        win.play(Wait(1.6))   # pausar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: primero `Write(txt, rate_func=linear, run_time=1.0)` escribe «Goodbye Manim»; después `Unwrite(txt, rate_func=linear, reverse=False, run_time=1.4, lag_ratio=0.2)` borra a mano; `reverse=False` es la dirección no predeterminada — borra desde el **primer** submobject (el valor por defecto `True` borra desde el último). La versión RTM **no** lo elimina de la escena automáticamente al terminar (`remover` es siempre `False`, solo establece el progreso en 0), así que el texto permanece en pantalla después de borrarse.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-unwrite.mp4" controls width="560"></video>

> Nota: la reversión de `Unwrite` se calcula a mano dentro de la clase como `rate_func(1-alpha)`. Aunque `reverse_rate_function` no es un parámetro de `Unwrite` en sí, la cadena de herencia lo lee: el valor por defecto `False` borra desde completo hasta desaparecer, y pasar `True` invierte una vez más (véase la tabla de parámetros). En la versión RTM, `run_time` **por defecto es un `1.0` fijado en el código** y no se elige según la longitud; `lag_ratio` sigue siendo automático cuando no se pasa.
>
> Los `Uncreate` / `Unwrite` / `Create` / `Write` de la demo de esta página se importan desde el **nivel superior** de `real_time_manim`; la **versión RTM debe usar `from real_time_manim.vulkan_bind import`**, y las dos versiones tienen varios valores por defecto opuestos. El ejemplo pasa explícitamente `run_time=1.4, lag_ratio=0.2` y `reverse=False`, así que la dirección de la imagen es la misma.

### `Add`

```python
Add(*mobjects, run_time=0.0, **kwargs)
```

Hereda de `Add(Animation)`. Es la versión animada de poner uno o más mobjects **instantáneamente en la escena**, equivalente a `Scene.add`, pero, al ser una animación, se puede combinar mediante `Succession`/`AnimationGroup` y secuenciar en una línea de tiempo. Varios mobjects se combinan en un único `Group`; el valor por defecto `run_time=0.0` significa «insertar es completar», y `run_time>0` lo convierte en «permanecer este tiempo después de ponerlo».

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(obligatorio) | uno o más; más de 1 se envuelve internamente en un `Group` |
| `run_time` | `float` | `0.0` | cuánto permanece tras añadirse (la inserción en sí es instantánea). **acepta** `0` o cualquier número positivo |
| `introducer` | `bool` | `False` | el `Add` propio de RTM **no fija** este parámetro (pasa por el `False` por defecto de `Animation`; pasar `True` explícitamente surte efecto) |
| resto | — | — | parámetros comunes de `Animation` |

> **Devuelve**: una instancia de `Add`.

#### Ejemplo: Add secuenciado en una línea de tiempo Succession, añadido instantáneo vs retención de medio segundo

Tres puntos en una caja amarilla entran en la escena en dos tandas: el punto verde con `run_time=0.0` se añade al instante y, tras 0,4 segundos, los puntos rojo y azul se envuelven en un `Group`, se añaden juntos y se mantienen medio segundo — todo secuenciado en una única línea de tiempo `Succession`.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02-Add", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l5 = Text("Add(*mobjects, run_time=0.0 instant / 0.5 hold) in Succession",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # etiqueta de la signatura
        rect = (Rectangle(width=3.4, height=1.4, color=YELLOW)
                .next_to(l5, DOWN, buff=0.6))   # la caja amarilla que contiene los puntos
        dot_a = Circle(radius=0.16, color=GREEN).move_to(rect.get_left() + RIGHT * 0.7)   # el primer punto que se añade
        dot_b = Circle(radius=0.16, color=RED).move_to(rect.get_center() + RIGHT * 0.7)   # el segundo punto que se añade
        dot_c = Circle(radius=0.16, color=BLUE).move_to(rect.get_right() + LEFT * 0.7)   # se añade en el mismo grupo que "dot_b"
        win.play(FadeIn(l5, shift=DOWN), run_time=0.9)   # la etiqueta aparece desvaneciéndose desde abajo
        win.play(Create(rect, run_time=1.5), run_time=1.5)   # dibujar la caja amarilla
        win.play(
            Succession(
                Add(dot_a, run_time=0.0),           # parámetro "run_time=0.0": se añade al instante
                Wait(0.9),                          # intervalo de 0,5.5 s
                Add(dot_b, dot_c, run_time=1.0),    # más de 1 se envuelve en un Group; run_time=0.5 se mantiene medio segundo
            ),
        )
        win.play(Wait(1.6))   # pausar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: después de dibujar la caja amarilla, un `Succession` alinea tres pasos — `Add(dot_a, run_time=0.0)` lleva el punto verde a la escena al instante (insertar es completar), `Wait(0.4)` espera 0,4 segundos y `Add(dot_b, dot_c, run_time=0.5)` envuelve los puntos rojo y azul en un `Group`, los añade juntos y se mantiene medio segundo. Los tres puntos solo aparecen cuando cada uno llega a su propio hueco, contrastando claramente `run_time=0` (instantáneo) con `run_time>0` (permanecer tras añadir).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-add.mp4" controls width="560"></video>

> Nota: dos o más mobjects son envueltos por `Add` en un `Group` y reproducidos como una sola animación (en el ejemplo, `dot_b` y `dot_c`).
>
> La demo de esta página mantiene el estilo de importar `Add` / `Succession` desde `real_time_manim.vulkan_bind`. El problema de interoperabilidad anterior — «el `Succession` de manim que contenía un `Wait` de RTM lanzaba `TypeError`, y el `Add` de manim no se registraba en la escena» — **se ha corregido** (`window/patches.py`: reenlace de `prepare_animation` en los módulos de composición/escena + puente semántico `_RtmAnimationAdapter` + reconocimiento del `Add` de manim, prueba `tests/test_gap_interop.py`), y ahora importar ambos desde `manim` también funciona. Reproducir `win.play(Add(x))` directamente equivale a `self.add(x)`, pero puede tomar `run_time`.

---

Véase también: [Create y la familia de dibujo](01-Create-y-la-familia-de-dibujo-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Revelado de subconjuntos](03-Revelar-submobjects-uno-a-uno-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md) · [La familia Fade](../Fundidos/01-La-familia-Fade-FadeIn-FadeOut.md)
