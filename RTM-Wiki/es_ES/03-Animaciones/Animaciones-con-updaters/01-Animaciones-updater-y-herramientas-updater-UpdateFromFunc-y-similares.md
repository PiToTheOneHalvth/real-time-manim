# Animaciones updater y herramientas updater: UpdateFromFunc y similares

Las tres clases de animación controlan el estado de los objetos durante la reproducción mediante una callback por fotograma.

Provienen del propio `animation/updaters/update.py` de manim — no están en la lista de exportación de `vulkan_bind` de RTM, pero los hooks de renderizado de RTM toman el control como de costumbre. Renderizado y verificado; los dos motores coinciden fotograma a fotograma.

Para las funciones utilitarias updater de 12.1 y los objetos que cambian automáticamente, véase [01b-Herramientas-Updater](01b-Funciones-de-utilidad-de-updater-y-objetos-de-cambio-automático-12.1-changing.py.md).

## Parámetros

### `UpdateFromFunc` 

```python
UpdateFromFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

Durante la reproducción **llama a `update_function(mobject)` en cada fotograma** para controlar el estado del objeto; es adecuada para «el estado de un objeto depende de otro objeto que se mueve» (por ejemplo, una línea que siempre conecta dos puntos en movimiento).

Su `rate_func` no se pasa a la función; lo que hace depende de la propia función. **Hereda de** `UpdateFromFunc(Animation)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto que se controla |
| `update_function` | `Callable[[Mobject], Any]` | — | se llama en cada fotograma; el argumento es ese mobject |
| `suspend_mobject_updating` | `bool` | `False` | si se suspende su propio updater (**mantenga `False`** para que pueda coexistir con esta animación) |
| `**kwargs` | … | — | parámetros comunes de `Animation` (`run_time` debe indicarse explícitamente; de lo contrario, deja de llamar después de 1 segundo) |

> **Devuelve**: una instancia de `UpdateFromFunc`.

Inicio rápido:

```python
dot = Dot()
label = Text("hi").next_to(dot, UP)
self.add(dot, label)
win.play(dot.animate.shift(RIGHT * 3),
          UpdateFromFunc(label, lambda l: l.next_to(dot, UP), run_time=3),
          rate_func=linear)
```

### `UpdateFromAlphaFunc` 

```python
UpdateFromAlphaFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

Igual que el anterior, pero la callback recibe un **argumento de progreso** adicional: `update_function(mobject, rate_func(alpha))`. `alpha` avanza de forma monótona de 0 a 1, adecuada para «interpolar a algún estado según el progreso». **Hereda de** `UpdateFromAlphaFunc(UpdateFromFunc)` — **no tiene su propio `__init__`**; solo sobrescribe cómo se realiza la interpolación.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto que se controla |
| `update_function` | `Callable[[Mobject, float], Any]` | — | el segundo argumento es el progreso después de `rate_func` |
| `suspend_mobject_updating` | `bool` | `False` | si se suspende el updater integrado |
| `**kwargs` | … | — | parámetros comunes de `Animation` |

> **Devuelve**: una instancia de `UpdateFromAlphaFunc`.

Inicio rápido:

```python
sq = Square()
self.add(sq)
win.play(UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a), run_time=2))
```

### `MaintainPositionRelativeTo` 

```python
MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs)
```

Durante la reproducción mantiene sin cambios el **desplazamiento relativo al inicio** entre `mobject` y `tracked_mobject`: cuando este último se mueve, el primero lo sigue. Sin docstring; compilado a partir del código fuente. **Hereda de** `MaintainPositionRelativeTo(Animation)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el seguidor |
| `tracked_mobject` | `Mobject` | — | el que se sigue |
| `**kwargs` | … | — | parámetros comunes de `Animation` |

> **Devuelve**: una instancia de `MaintainPositionRelativeTo`.

Inicio rápido:

```python
a, b = Dot(LEFT * 2), Dot(RIGHT * 2)
self.add(a, b)
win.play(a.animate.shift(UP * 2), MaintainPositionRelativeTo(b, a, run_time=2))
```

#### Ejemplo: UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo, elemento por elemento

El clip final de esta página muestra un segmento de cada uno en el orden UpdateFromFunc → UpdateFromAlphaFunc → MaintainPositionRelativeTo, con cada parámetro etiquetado en pantalla.

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    UpdateFromAlphaFunc,
    UpdateFromFunc,
    MaintainPositionRelativeTo,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  usado por __main__ al final del archivo


class Page_01_Updater_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parámetro win.scene

        title = Text("UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo",
                     font_size=24, color=GREEN).to_edge(UP)   #el título usa solo ASCII: el fallback de fuentes de los dos motores es más estable
        win.play(Write(title), run_time=1.5)

        # —— Paso 1: UpdateFromFunc(mobject, update_function, suspend..., run_time) ——
        s1a = Text("UpdateFromFunc(label, lambda l: l.next_to(dot, UP),",
                   font_size=28, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=RED).next_to(sig1, DOWN, buff=1.1).shift(LEFT * 3.5)
        label = Text("hi", font_size=40, color=RED).next_to(dot, UP, buff=0.3)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(dot, label)
        win.play(                                    # parámetros mobject=dot + controla label en cada fotograma
            dot.animate.shift(RIGHT * 7),
            UpdateFromFunc(
                label,                               # parámetro mobject ✓
                lambda l: l.next_to(dot, UP),        # parámetro update_function ✓ (se llama en cada fotograma)
                suspend_mobject_updating=False,      # parámetro suspend_mobject_updating=False ✓
                run_time=3.7,                        # parámetro **kwargs: run_time=2.4 ✓ (debe indicarse explícitamente)
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig1), FadeOut(dot), FadeOut(label), run_time=1.0)

        # —— Paso 2: UpdateFromAlphaFunc(mobject, update_function, ...) ——
        s2a = Text("UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a),",
                   font_size=26, color=GREY_B)
        s2b = Text("    suspend_mobject_updating=False, run_time=3.2)",
                   font_size=26, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=2.0, color=GREEN).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(sq)
        win.play(
            UpdateFromAlphaFunc(
                sq,                                   # parámetro mobject ✓
                lambda m, a: m.set_fill(RED, opacity=a),   # parámetro update_function ✓ (recibe un argumento de progreso adicional)
                suspend_mobject_updating=False,       # parámetro suspend_mobject_updating=False ✓
                run_time=3.2,                         # parámetro **kwargs: run_time=2.0 ✓
            ),
        )
        win.play(FadeOut(sig2), FadeOut(sq), run_time=1.0)

        # —— Paso 3: MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs) ——
        s3a = Text("MaintainPositionRelativeTo(b, a, run_time=3.4)",
                   font_size=30, color=GREY_B)
        sig3 = s3a.next_to(title, DOWN, buff=0.4)
        a = Dot(radius=0.14, color=GREEN).next_to(sig3, DOWN, buff=1.1).shift(LEFT * 2)
        b = Dot(radius=0.14, color=PURPLE).next_to(a, RIGHT, buff=1.2)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(a, b)
        win.play(                                    # parámetros mobject=b / tracked_mobject=a
            a.animate.shift(RIGHT * 2.5 + DOWN * 0.9),
            MaintainPositionRelativeTo(
                b,                                   # parámetro mobject (el seguidor) ✓
                a,                                   # parámetro tracked_mobject (el que se sigue) ✓
                run_time=3.4,                        # parámetro **kwargs: run_time=2.2 ✓
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig3), FadeOut(a), FadeOut(b), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Updater_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Updater-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Qué hace este código: los tres segmentos son «callbacks por fotograma».

- Segmento 1: un punto rojo recorre 7 unidades de izquierda a derecha, y `UpdateFromFunc` hace que la etiqueta «hi» vuelva a ejecutar `next_to(dot, UP)` en cada fotograma para que se adhiera al punto — la callback solo recibe el objeto; lo que hace depende de ella.
- Segmento 2: un cuadrado verde usa `UpdateFromAlphaFunc` para volver su relleno rojo según el progreso `a` (`opacity=a` aparece gradualmente de transparente a sólido).
- Segmento 3: un punto verde se mueve, y un punto púrpura lo sigue con `MaintainPositionRelativeTo`, manteniendo el desplazamiento relativo inicial.

Las tres callbacks usan `suspend_mobject_updating=False`, coexistiendo con los updaters integrados de los objetos.

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01-Updater-Animations.mp4" controls width="560"></video>

> Nota:
>
> - El `run_time` de `UpdateFromFunc` **debe indicarse explícitamente**. Si no lo hace, el valor predeterminado interno de 1 segundo hace que se deje de llamar a la callback y su objeto se detenga a mitad de camino.
> - Mantenga `suspend_mobject_updating` en `False`. Pasar `True` también suspende el updater propio del objeto, lo que rompe el «control por fotograma».
> - La callback de `UpdateFromAlphaFunc` recibe un argumento de progreso adicional (ya procesado por `rate_func`); una firma incorrecta lanza una excepción en el primer fotograma.

Véase también: [Funciones utilitarias updater y objetos que cambian automáticamente](01b-Funciones-de-utilidad-de-updater-y-objetos-de-cambio-automático-12.1-changing.py.md) · [Updaters (métodos de Mobject)](../../02-Mobject/08-Updaters-métodos-en-Mobject.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-números-animables.md)
