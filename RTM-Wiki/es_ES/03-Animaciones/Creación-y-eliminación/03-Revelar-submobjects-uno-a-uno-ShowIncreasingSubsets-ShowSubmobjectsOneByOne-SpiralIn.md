# Revelar submobjects uno a uno: ShowIncreasingSubsets / ShowSubmobjectsOneByOne / SpiralIn

Esta sección cubre las tres clases incluidas en "revelar submobjects uno a uno"; todas actúan sobre cada submobject de un contenedor:

- `ShowIncreasingSubsets`: van apareciendo uno tras otro y los anteriores permanecen.
- `ShowSubmobjectsOneByOne`: muestra solo uno a la vez.
- `SpiralIn`: entra volando siguiendo una trayectoria espiral.

## Parámetros

### `ShowIncreasingSubsets`

```python
ShowIncreasingSubsets(group, suspend_mobject_updating=False, int_func=np.floor,
                      reverse_rate_function=False, **kwargs)
```

Hereda de `ShowIncreasingSubsets(Animation)`. Revela los submobjects **uno tras otro al ritmo, y los ya revelados permanecen en pantalla** (la opacidad salta de 0 a 1, por lo que "aparece de golpe" en lugar de fundirse).

**Nota**: en la construcción establece inmediatamente todos los submobjects a `set_opacity(0)`, así que o bien haga `self.add(group)` primero y luego construya la animación, o asegúrese de que solo entre en la escena en el momento de `play`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `group` | `Mobject` | —(obligatorio) | el contenedor que se revela uno a uno (`VGroup`, etc.) |
| `suspend_mobject_updating` | `bool` | `False` | **no recomendado cambiarlo**: por defecto el updater no se suspende (la opacidad se controla externamente) |
| `int_func` | `Callable` | `np.floor` | la función que redondea el progreso continuo a un "número revelado". **acepta** `np.floor`/`np.ceil`/un callable personalizado |
| `reverse_rate_function` | `bool` | `False` | `True` recoge en orden inverso (de todos revelados a desaparecer uno a uno) |
| resto | — | — | parámetros comunes de `Animation` (`lag_ratio` se reemplaza por `int_func` en esta clase) |

> **Devuelve**: una instancia de `ShowIncreasingSubsets`.

#### Ejemplo: cuatro formas aparecen al ritmo, las anteriores permanecen

Una fila de cuatro formas se añade primero a la escena con `self.add`; luego se nombran uno a uno los cinco parámetros — `int_func=np.floor` redondea el progreso a un "número revelado", y las formas aparecen una tras otra y todas permanecen en pantalla.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IncreasingSubsetsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de Manim llamada "self" a la ventana RTM llamada "win"
        title = Text("03-ShowIncreasingSubsets", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("ShowIncreasingSubsets(group, suspend_mobject_updating=False,",
                  font_size=30, color=GREY_B)
        l2 = Text("    int_func=np.floor, reverse_rate_function=False)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma de dos líneas
        g1 = VGroup(Circle(radius=0.35, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.6),
                    Circle(radius=0.35, color=RED),
                    ).arrange(RIGHT, buff=0.7).next_to(lab1, DOWN, buff=0.6)   # las cuatro formas que se revelan una a una
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # la etiqueta entra con un fundido desde abajo
        self.add(g1)   # los submobjects se establecen a set_opacity(0) en la construcción, así que añadir primero a la escena
        win.play(
            ShowIncreasingSubsets(                  # parámetro "group"
                g1,
                suspend_mobject_updating=False,     # parámetro "suspend_mobject_updating"
                int_func=np.floor,                  # parámetro "int_func": redondear el número revelado
                reverse_rate_function=False,        # parámetro "reverse_rate_function"
                run_time=3.2,                       # parámetro "run_time"
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: las cuatro formas se organizan en una fila, `self.add(g1)` las coloca primero en la escena (construir `ShowIncreasingSubsets` ya estableció los submobjects a `set_opacity(0)`), luego `ShowIncreasingSubsets(g1, suspend_mobject_updating=False, int_func=np.floor, reverse_rate_function=False, run_time=2.0)` se reproduce al ritmo. `int_func=np.floor` redondea el progreso continuo a un "número revelado"; las formas aparecen una tras otra y las que aparecieron antes permanecen todas en pantalla.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-increasing_subsets.mp4" controls width="560"></video>

> Nota: `ShowIncreasingSubsets` establece todos los submobjects a `set_opacity(0)` en la construcción — la línea `self.add(g1)` del ejemplo está ahí para "añadir primero a la escena y luego reproducir la animación"; omita esa línea y los objetos serán invisibles cuando entren en pantalla.

### `ShowSubmobjectsOneByOne`

```python
ShowSubmobjectsOneByOne(group, int_func=np.ceil, **kwargs)
```

Hereda de `ShowSubmobjectsOneByOne(ShowIncreasingSubsets) ← Animation`. Es lo contrario de `ShowIncreasingSubsets`: **muestra solo un** submobject a la vez y oculta automáticamente los anteriores ("parpadeo por turnos"). En la construcción envuelve el iterable pasado en un `Group`. Esta clase no está en la lista de exportación de RTM; viene con el ManimCE incluido que se importa desde `real_time_manim` y se ha comprobado que se reproduce.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `group` | `Iterable[Mobject]` | —(obligatorio) | un contenedor iterable de submobjects (se convierte internamente en un `Group`) |
| `int_func` | `Callable` | `np.ceil` | la función de redondeo del progreso. **acepta** lo mismo que la anterior |
| resto | — | — | hereda `suspend_mobject_updating=False`, `reverse_rate_function=False` de `ShowIncreasingSubsets` y los parámetros comunes de `Animation` |

> **Devuelve**: una instancia de `ShowSubmobjectsOneByOne`.

#### Ejemplo: solo se ilumina una a la vez, cuatro formas parpadean por turnos

El mismo conjunto de formas se cambia a `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)` — `int_func=np.ceil` es exactamente lo contrario que el anterior; solo se ilumina una a la vez y las anteriores se ocultan automáticamente. De nuevo, añada primero con `self.add` y luego reproduzca.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class OneByOneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de Manim llamada "self" a la ventana RTM llamada "win"
        title = Text("03-ShowSubmobjectsOneByOne", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l3 = Text("ShowSubmobjectsOneByOne(group, int_func=np.ceil, run_time=3.2)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # etiqueta de firma
        g2 = VGroup(Circle(radius=0.35, color=YELLOW),
                    Square(side_length=0.9, color=RED),
                    Triangle(color=BLUE).scale(0.6),
                    Circle(radius=0.35, color=GREEN),
                    ).arrange(RIGHT, buff=0.7).next_to(l3, DOWN, buff=0.6)   # las cuatro formas que parpadean por turnos
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # la etiqueta entra con un fundido desde abajo
        self.add(g2)   # se establecen a 0 en la construcción, así que añadir primero a la escena
        win.play(
            ShowSubmobjectsOneByOne(                # parámetro "group"
                g2,
                int_func=np.ceil,                   # parámetro "int_func": la función de redondeo
                run_time=3.2,                       # parámetro "run_time"
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el mismo conjunto de formas se cambia a `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)`. `int_func=np.ceil` redondea el progreso a "cuál debería estar iluminado en este momento"; solo un submobject se ilumina a la vez y los anteriores se ocultan automáticamente, por lo que las cuatro formas parpadean por turnos. Hereda de `ShowIncreasingSubsets` y también establece los submobjects a 0 en la construcción, así que también se necesita `self.add(g2)` primero.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-one_by_one.mp4" controls width="560"></video>

> Nota: `ShowSubmobjectsOneByOne` no está en la lista de exportación de RTM; impórtela desde `real_time_manim` (véase el bloque de código), y se ha comprobado que se reproduce; cambie `int_func` por otro callable y la regla de redondeo cambia con él.

### `SpiralIn`

```python
SpiralIn(shapes, scale_factor=8, fade_in_fraction=0.3, **kwargs)
```

Hereda de `SpiralIn(Animation)`. **Cada submobject** de `shapes` vuela hasta su sitio siguiendo una **trayectoria espiral** desde "una posición escalada `scale_factor` veces respecto al centro de todo el grupo", con un fundido de entrada durante el primer `fade_in_fraction` del progreso; resulta útil como entrada llamativa para un grupo de formas.

**Advertencia**: el constructor **mueve los submobjects inmediatamente** (los mueve al inicio de la espiral), así que no haga `self.add(shapes)` con antelación. La demostración de esta página importa desde el nivel superior de `real_time_manim`, por lo que entra en la escena como introductor en el momento de `play`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `shapes` | `Mobject` | —(obligatorio) | el contenedor que se anima; **cada submobject vuela por separado** |
| `scale_factor` | `float` | `8` | cuántas veces se expande hacia fuera la posición inicial respecto al centro de todo el grupo. **acepta** cualquier número positivo (más grande = vuela desde más lejos) |
| `fade_in_fraction` | `float` | `0.3` | cuánto del progreso se usa para el fundido de entrada. **acepta** `0`~`1` |
| `introducer` | `bool` | `False` | la versión propia de RTM **lo acepta** (pasa por el valor predeterminado `False` de `Animation`; pasar `True` explícitamente surte efecto) |
| resto | — | — | parámetros comunes de `Animation` |

> **Devuelve**: una instancia de `SpiralIn`.

#### Ejemplo: cuatro formas entran volando siguiendo una trayectoria espiral

En `samples`, `scale_factor=6` no es el valor predeterminado (el predeterminado es 8), y `fade_in_fraction=0.3` hace el fundido de entrada durante el primer 30 %; este segmento **no** hace `self.add` con antelación.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpiralInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de Manim llamada "self" a la ventana RTM llamada "win"
        title = Text("03-SpiralIn", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l5 = Text("SpiralIn(shapes, scale_factor=6, fade_in_fraction=0.3,",
                  font_size=30, color=GREY_B)
        l6 = Text("        run_time=2.9)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma de dos líneas
        g3 = VGroup(Circle(radius=0.4, color=GREEN),
                    Square(side_length=1.0, color=BLUE),
                    Triangle(color=RED).scale(0.7),
                    Circle(radius=0.4, color=ORANGE),
                    ).arrange(RIGHT, buff=0.7).next_to(lab3, DOWN, buff=0.6)   # las cuatro formas que entran volando siguiendo una espiral
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # la etiqueta entra con un fundido desde abajo
        # no añadir con antelación: SpiralIn mueve los submobjects al inicio de la espiral en la construcción y entra en la escena como introductor
        win.play(
            SpiralIn(g3,                            # parámetro "shapes"
                     scale_factor=6,                # parámetro "scale_factor": distinto del valor predeterminado 8
                     fade_in_fraction=0.3,          # parámetro "fade_in_fraction"
                     run_time=2.9),                 # parámetro "run_time"
            run_time=2.9,
        )
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `SpiralIn(g3, scale_factor=6, fade_in_fraction=0.3, run_time=1.8)` hace que las cuatro formas vuelen cada una hasta su sitio siguiendo una trayectoria espiral desde una posición "expandida 6 veces respecto al centro de todo el grupo", con un fundido de entrada durante el primer 30 % del progreso. Tenga en cuenta que este segmento no hace `self.add` con antelación — `SpiralIn` mueve los submobjects al inicio de la espiral en la construcción, lo que le permite entrar en la escena como introductor en el momento de `play`.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-spiral_in.mp4" controls width="560"></video>

> Nota: `SpiralIn` es lo contrario de las dos primeras — **no** haga `self.add` con antelación (en la construcción mueve los submobjects al inicio de la espiral; añadir antes pondría esa posición inicial directamente en pantalla).

No demostrable:

- `introducer`: el `SpiralIn` propio de RTM **lo acepta**; `ShowIncreasingSubsets` no tiene ese parámetro, y ambas versiones coinciden.
- comprobación de tipos de mobject: la versión propia de RTM no realiza comprobación de tipos.

---

Véase también: [Crear y la familia de dibujo](01-Create-y-la-familia-de-dibujo-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Eliminación inversa](02-Eliminación-inversa-Uncreate-Unwrite-Add.md) · [Ciclo de vida y parámetros comunes](../Comunes/01-Ciclo-de-vida-de-la-animación-y-parámetros-comunes-del-constructor.md)
