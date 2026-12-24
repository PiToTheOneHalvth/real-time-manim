# AnimationGroup y proporciones de retardo: LaggedStart / LaggedStartMap

La primera mitad de «8. Composición de animaciones» del manual: la herramienta básica de composición que reproduce varias animaciones como una sola, además de sus dos variantes escalonadas en flujo.

`AnimationGroup` usa la implementación propia de RTM. `LaggedStart` / `LaggedStartMap` no están en la lista de exportación propia de RTM; usan las clases nativas de manim renderizadas a través de la línea de tiempo de RTM, y tanto el escalonado en flujo como los efectos de animación por lotes dieron resultados idénticos.

## Parámetros

### AnimationGroup

```python
AnimationGroup(*animations, group=None, run_time=None, rate_func=linear, lag_ratio=0, **kwargs)
```

Hereda de `AnimationGroup(Animation)`, origen `animation/composition.py`. Reproduce varias animaciones **como una sola animación**: con `run_time=None`, la duración total es automáticamente el tiempo de finalización máximo de la línea de tiempo dispuesta por `lag_ratio`; si se proporciona `run_time`, todo se estira/comprime hasta esa duración. `lag_ratio` decide **en qué fracción de la animación anterior comienza la siguiente** (`start[i+1] = start[i] + run_time[i] * lag_ratio`).

Las animaciones hijas pueden ser cualquier animación o un constructor `.animate`, y los `AnimationGroup` pueden **anidarse**.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | animaciones hijas (las listas/generadores se aplanan automáticamente; cada una pasa por `prepare_animation`). **Qué se puede pasar**: cualquier animación y un constructor `.animate` |
| `group` | `Group \| None` | `None` | especificar manualmente el contenedor para todo el grupo; por defecto, los mobjects de todas las animaciones hijas que no son introducer se recopilan en un único `Group`. Se acepta con semántica CE (los mobjects del contenedor se recopilan en el grupo y los devuelve `get_all_mobjects()`) |
| `run_time` | `float \| None` | `None` | duración total; `None` = se calcula automáticamente a partir de la línea de tiempo de las animaciones hijas. Ahora se admite pasarlo al constructor: cuando no es `None`, la línea de tiempo de las hijas se estira/comprime en su totalidad con semántica CE; la asignación de atributo `ag.run_time = 1.8` sigue funcionando (la usa el ejemplo) |
| `rate_func` | `Callable` | `linear` | rate function **a nivel de grupo** (se aplica a toda la línea de tiempo; las animaciones hijas siguen teniendo su propio `rate_func`). **Qué se puede pasar**: `linear`, `smooth`, … |
| `lag_ratio` | `float` | `0` | `0` todas empiezan juntas; `0.5` la siguiente empieza cuando la anterior está a la mitad; `1` completamente en sucesión |
| `**kwargs` | `Any` | — | parámetros comunes de `Animation` (`name`, `remover`, `introducer`, `suspend_mobject_updating`, …); `synchronize_with_wall_clock` no es compatible y se **rechaza explícitamente**: `True` lanza `ValueError` |

> **Devuelve**: una `Animation` (se pasa a `play`).

Consejos de composición (misma sección del manual):

- pasar `run_time=1.5` a nivel de `play` aplana uniformemente varias animaciones;
- `lag_ratio=0.3` produce un efecto de «inicio por turnos»;
- al anidar, el nivel externo marca el ritmo general y el interno los movimientos pequeños;
- un `lag_ratio=1` externo significa que «el grupo anterior termina por completo antes de que se reproduzca el siguiente».

#### Ejemplo: tres constructores .animate comienzan por turnos, todo el eje estirado a 1.8 segundos

Un cuadrado rojo, un círculo azul y un triángulo verde reciben cada uno un `.animate.shift` empaquetado en un `AnimationGroup`; `lag_ratio=0.5` hace que las tres acciones comiencen por turnos; la asignación de atributo `ag.run_time = 1.8` estira toda la línea de tiempo a 1.8 segundos.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class AnimationGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-AnimationGroup", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        l1 = Text("AnimationGroup(sq.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("              ci.animate.shift(DOWN), tr.animate.shift(UP),", font_size=28, color=GREY_B)
        l3 = Text("              lag_ratio=0.5, rate_func=linear);  ag.run_time = 1.8", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #etiquetas de firma
        sq = Square(side_length=1.2, color=RED).set_fill(RED, 0.5).shift(LEFT * 3.4 + DOWN * 1.6)   #cuadrado rojo
        ci = Circle(radius=0.65, color=BLUE).set_fill(BLUE, 0.5).shift(DOWN * 1.6)   #círculo azul
        tr = Triangle(color=GREEN).scale(0.8).set_fill(GREEN, 0.5).shift(RIGHT * 3.4 + DOWN * 1.6)   #triángulo verde
        win.play(FadeIn(sig), FadeIn(VGroup(sq, ci, tr)), run_time=0.9)   #las etiquetas y las formas aparecen con fundido
        ag = AnimationGroup(                                      #parámetro "*animations" (3 constructores .animate)
            sq.animate.shift(UP * 1.4),
            ci.animate.shift(DOWN * 1.4),
            tr.animate.shift(UP * 1.4),
            lag_ratio=0.5,                                        #parámetro "lag_ratio" (rojo → azul → verde comienzan por turnos)
            rate_func=linear,                                     #parámetro "rate_func" (a nivel de grupo)
        )
        ag.run_time = 1.8                                         #parámetro "run_time" (la asignación de atributo estira todo el eje a 2.9 s)
        win.play(ag)   #las tres acciones comienzan por turnos
        win.play(Wait(1.6))   #mantener para ver el resultado
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: el cuadrado rojo se mueve primero, el círculo azul solo comienza cuando el cuadrado rojo está a la mitad, y el triángulo verde espera un turno más; `lag_ratio=0.5` significa «la siguiente comienza cuando la anterior ha completado el 50 %».

Después de reunir las tres acciones en un único `play`, la asignación de atributo `ag.run_time = 1.8` estira toda la línea de tiempo a 1.8 segundos.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-animationgroup.mp4" controls width="560"></video>

> Nota: `lag_ratio` es «**en qué fracción de la animación anterior** comienza la siguiente», no un intervalo en segundos.
>
> - `0.5` = mitad completada
> - `1` = completamente en sucesión
> - `0` = todas juntas
>
> Tanto pasar `run_time` al constructor como la asignación de atributo `ag.run_time = 1.8` funcionan.

### LaggedStart

```python
LaggedStart(*animations, lag_ratio=0.05, **kwargs)
```

Hereda de `LaggedStart(AnimationGroup)`, origen `animation/composition.py`. Es una versión de conveniencia de `AnimationGroup`: `lag_ratio` tiene un valor predeterminado de **0.05**, es decir, «la siguiente comienza después de que la anterior se haya reproducido un 5 %», y se usa para crear un **escalonado en flujo**. La semántica es exactamente la misma que la de `AnimationGroup`; solo cambia el valor predeterminado, que es escalonado en lugar de simultáneo.

El ejemplo usa el propio `LaggedStart` de manim renderizado a través de la línea de tiempo de RTM; el escalonado funciona con normalidad.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | animaciones hijas, como en `AnimationGroup`. **Qué se puede pasar**: p. ej., `*[FadeIn(d, shift=DOWN) for d in dots]` |
| `lag_ratio` | `float` | `0.05` | proporción de retardo (distinta del `0` de `AnimationGroup`). **Qué se puede pasar**: 0~1 |
| `**kwargs` | `Any` | — | igual que en `AnimationGroup`: `group`, `run_time=None`, `rate_func=linear` y los parámetros comunes de `Animation` |

> **Devuelve**: una `Animation` (se pasa a `play`).

#### Ejemplo: 5 puntos de colores aparecen con un escalonado en flujo

Cinco `FadeIn` de distintos colores se pasan a `LaggedStart`, con la proporción de retardo elevada a 0.3; los puntos aparecen uno tras otro como un flujo.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-LaggedStart", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        l1 = Text("LaggedStart(*[FadeIn(d, shift=DOWN) for d in dots],", font_size=30, color=GREY_B)
        l2 = Text("            lag_ratio=0.3, run_time=2.5)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #etiquetas de firma
        cols = [RED, YELLOW, GREEN, BLUE, PURPLE]   #colores de los 5 carriles
        dots = VGroup(*[Dot(radius=0.18, color=c).shift(LEFT * 4.4 + RIGHT * 2.2 * i + DOWN * 1.8)   #5 puntos de colores
                        for i, c in enumerate(cols)])
        win.play(FadeIn(sig, shift=DOWN), run_time=0.9)   #las etiquetas aparecen con fundido
        win.play(LaggedStart(                                    #parámetro "*animations" (5 FadeIn de distintos colores)
            *[FadeIn(d, shift=DOWN) for d in dots],
            lag_ratio=0.3,                                       #parámetro "lag_ratio" (escalonado en flujo)
            run_time=2.5,                                        #parámetro "run_time"
        ))
        win.play(Wait(1.6))   #mantener para ver el resultado
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: la única diferencia con `AnimationGroup` es el valor predeterminado; `LaggedStart` establece `lag_ratio` en 0.05 de forma predeterminada, y aquí se eleva a 0.3. Los cinco puntos aparecen uno tras otro como un flujo, y `run_time=1.6` controla la duración total del grupo.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstart.mp4" controls width="560"></video>

> Nota: `LaggedStart` / `LaggedStartMap` no están en la lista de exportación propia de RTM de 39 clases. El ejemplo (véase el bloque de código) puede simplemente usar `from real_time_manim import LaggedStart`; lo que se obtiene es la **versión integrada de ManimCE** (el nivel superior = `from manim import *`, por lo que `from manim import LaggedStart` es la misma clase). La línea de tiempo lo controla como de costumbre, idéntico fotograma a fotograma a CE.

### LaggedStartMap

```python
LaggedStartMap(animation_class, mobject, arg_creator=None, run_time=2, lag_ratio=0.05, **kwargs)
```

Hereda de `LaggedStartMap(LaggedStart)`, origen `animation/composition.py`. Para **cada submobject** de `mobject`, construye una instancia de `animation_class` y las reproduce de forma escalonada: la forma más corta de «aplicar una animación a toda una familia por clase». `arg_creator(submob)` convierte un submobject en la lista de argumentos de esa animación; cuando no se proporciona, el propio submobject se pasa de forma predeterminada.

El ejemplo también usa la clase propia de manim y se renderizó de verdad.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | la clase de animación que se va a instanciar en lote. **Qué se puede pasar**: `FadeIn`, `ApplyMethod`, … |
| `mobject` | `Mobject` | — | el contenedor recorrido, **submobject** por submobject |
| `arg_creator` | `Callable \| None` | `None` | `submob -> (animation argument tuple)`; con `None`, `submob` se pasa como único argumento. **Qué se puede pasar**: p. ej., `lambda m: (m.set_color, YELLOW)` |
| `run_time` | `float` | `2` | duración total del grupo |
| `lag_ratio` | `float` | `0.05` | proporción de retardo (si se vuelve a pasar en `**kwargs`, se elimina; prevalece este parámetro) |
| `**kwargs` | `Any` | — | parámetros que se pasan a **cada** instancia de `animation_class` (p. ej., `rate_func=there_and_back`) |

> **Devuelve**: una `Animation` (se pasa a `play`).

#### Ejemplo: arg_creator tiñe cada letra de amarillo por turnos y luego la revierte

`arg_creator` convierte cada letra de «manim» en `ApplyMethod(set_color)`; cada letra se tiñe de amarillo y luego, mediante `there_and_back`, vuelve a su propio color.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-LaggedStartMap", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        l1 = Text("LaggedStartMap(ApplyMethod, words,", font_size=30, color=GREY_B)
        l2 = Text("   lambda m: (m.set_color, YELLOW),", font_size=30, color=GREY_B)
        l3 = Text("   lag_ratio=0.15, run_time=3.2, rate_func=there_and_back)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #etiquetas de firma
        words = Text("manim", font_size=64, color=GREY_B).shift(DOWN * 1.9)   #la palabra teñida letra a letra
        win.play(FadeIn(sig, shift=DOWN), FadeIn(words), run_time=0.9)   #las etiquetas y la palabra aparecen con fundido
        win.play(LaggedStartMap(                                 #parámetro "animation_class / mobject / arg_creator"
            ApplyMethod, words,
            lambda m: (m.set_color, YELLOW),                     #parámetro "arg_creator" (submob -> tupla de argumentos)
            lag_ratio=0.15,                                      #parámetro "lag_ratio"
            run_time=3.2,                                        #parámetro "run_time"
            rate_func=there_and_back,                            #parámetro "**kwargs" (se pasa a cada animación hija)
        ))
        win.play(Wait(1.6))   #mantener para ver el resultado
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: no hace falta escribir a mano 5 `ApplyMethod`; `LaggedStartMap` recorre cada letra de «manim» y `arg_creator` convierte un submobject en argumentos de animación (aquí, tiñéndolo de amarillo). `there_and_back` se pasa a cada animación hija mediante `**kwargs`, por lo que una letra vuelve a su color original después de teñirse.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstartmap.mp4" controls width="560"></video>

> Nota: los `**kwargs` de `LaggedStartMap` se pasan a **cada animación hija** (como `rate_func=there_and_back` aquí), no son parámetros a nivel de grupo; cuando no se proporciona `arg_creator`, el propio submobject se usa como único argumento.

---

Véase también: [Sucesión](02-Succession-reproducción-secuencial.md) · [Entradas especiales](../Movimiento-y-rotación/03-Entradas-especiales-Broadcast.md) · [parámetros de play y wait](../Comunes/02-Parámetros-de-Scene.play-wait-pause-wait_until.md)
