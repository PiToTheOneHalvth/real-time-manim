# Animaciones de números: ChangingDecimal / ChangeDecimalToValue

Dos clases de animación que impulsan un cambio en el valor mostrado por un `DecimalNumber`: una toma su valor de una función arbitraria y la otra salta linealmente desde el valor actual hasta un valor objetivo.

## Parámetros

### `ChangingDecimal`

```python
ChangingDecimal(decimal_mob, number_update_func, suspend_mobject_updating=False, **kwargs)
```

Cambia continuamente el número que muestra un `DecimalNumber` según la función `f(alpha) -> value` que usted proporcione (en cada fotograma `set_value(f(rate_func(alpha)))`), de modo que puede realizar cualquier mapeo de tiempo a valor. Una entrada que no sea `DecimalNumber` genera `TypeError`. **Hereda** `ChangingDecimal(Animation)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | el objeto numérico que se anima (debe ser un `DecimalNumber`) |
| `number_update_func` | `Callable[[float], float]` | — | recibe el progreso `alpha` y devuelve el valor a mostrar |
| `suspend_mobject_updating` | `bool` | `False` | si se suspenden los updaters (por defecto no se suspenden, de modo que puede convivir con un `ValueTracker`) |
| `**kwargs` | … | — | parámetros comunes de `Animation` (`run_time`, `rate_func`, …) |

> **Devuelve**: una instancia de `ChangingDecimal`.

En una línea:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangingDecimal(number, lambda a: 5 * a, run_time=3))
win.play(Wait(1))
```

### `ChangeDecimalToValue`

```python
ChangeDecimalToValue(decimal_mob, target_number, **kwargs)
```

**Interpola linealmente un `DecimalNumber` desde el valor actual hasta un valor objetivo** (internamente `lambda a: interpolate(start, target, a)`); es el modismo más común de "el contador salta a X". **Hereda** `ChangeDecimalToValue(ChangingDecimal)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | el objeto numérico que se anima |
| `target_number` | `int` | — | el valor objetivo; el código fuente lo anota como `int`, pero en realidad pasa por `interpolate`, así que pasar un float funciona igual de bien |
| `**kwargs` | … | — | `suspend_mobject_updating=False` de `ChangingDecimal` y los parámetros comunes de `Animation` (p. ej. `run_time=3`) |

> **Devuelve**: una instancia de `ChangeDecimalToValue`.

En una línea:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangeDecimalToValue(number, 10, run_time=3))
```

> Consejo: para **seguir un `ValueTracker`** que muestra un valor a **largo plazo**, resulta más apropiado un updater: `number.add_updater(lambda n: n.set_value(tracker.get_value()))` — ese es exactamente el tercer segmento del clip de esta página.
>
> Esta sección del manual cubre únicamente las dos clases anteriores. RTM también exporta `TextDecimalNumber` (ya soportado, `real_time_manim.animations.text`), pero el manual no documenta su firma, así que esta página no entra en ello.

#### Ejemplo: ChangingDecimal / ChangeDecimalToValue / seguimiento con ValueTracker

El clip de la página demuestra ChangingDecimal → ChangeDecimalToValue → ValueTracker+updater en ese orden, un segmento cada uno, con todos los parámetros etiquetados en pantalla.

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    ChangeDecimalToValue,
    ChangingDecimal,
    DecimalNumber,
    Scene,
    Text,
    ValueTracker,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  lo usa __main__ al final del archivo


class Page_02_Number_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parámetro win.scene

        title = Text("ChangingDecimal / ChangeDecimalToValue",
                     font_size=34, color=GREEN).to_edge(UP)   #title usa solo ASCII: el fallback de fuentes sigue siendo fiable en ambos motores
        win.play(Write(title), run_time=1.5)

        # —— paso 1: ChangingDecimal(decimal_mob, number_update_func, ...) ——
        s1a = Text("ChangingDecimal(num, lambda a: 5 * a,", font_size=30, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7,", font_size=30, color=GREY_B)
        s1c = Text("    rate_func=linear)", font_size=30, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n01 = DecimalNumber(0, num_decimal_places=2, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(n01)
        win.play(
            ChangingDecimal(
                n01,                                  # parámetro decimal_mob ✓ (debe ser un DecimalNumber)
                lambda a: 5 * a,                      # parámetro number_update_func ✓: f(alpha) -> value
                suspend_mobject_updating=False,       # parámetro suspend_mobject_updating=False ✓ (puede convivir con un ValueTracker)
                run_time=3.7,                         # parámetro **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # parámetro **kwargs: rate_func=linear ✓
            ),
        )
        win.play(Wait(0.9))
        win.play(FadeOut(sig1), FadeOut(n01), run_time=1.0)

        # —— paso 2: ChangeDecimalToValue(decimal_mob, target_number, ...) ——
        s2a = Text("ChangeDecimalToValue(num, target_number=10,",
                   font_size=30, color=GREY_B)
        s2b = Text("    run_time=3.7, rate_func=linear,", font_size=30, color=GREY_B)
        s2c = Text("    suspend_mobject_updating=False)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n02 = DecimalNumber(0, num_decimal_places=2, color=RED).next_to(sig2, DOWN, buff=0.9)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(n02)
        win.play(
            ChangeDecimalToValue(
                n02,                                  # parámetro decimal_mob ✓
                10,                                   # parámetro target_number=10 ✓ (el código fuente lo anota como int; un float funciona igual de bien)
                run_time=3.7,                         # parámetro **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # parámetro **kwargs: rate_func=linear ✓
                suspend_mobject_updating=False,       # parámetro **kwargs: heredado de ChangingDecimal ✓
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig2), FadeOut(n02), run_time=1.0)

        # —— paso 3: el "consejo" de la página — usar ValueTracker + updater para el seguimiento a largo plazo ——
        s3a = Text("tracker = ValueTracker(0)", font_size=30, color=GREY_B)
        s3b = Text("num.add_updater(lambda n: n.set_value(tracker.get_value()))",
                   font_size=30, color=GREY_B)
        s3c = Text("win.play(tracker.animate.set_value(7.5), run_time=3.2)",
                   font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        tracker = ValueTracker(0)
        n03 = DecimalNumber(0, num_decimal_places=1, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        n03.add_updater(lambda n: n.set_value(tracker.get_value()))
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(n03)
        win.play(tracker.animate.set_value(7.5), run_time=3.2, rate_func=linear)
        n03.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(n03), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Number_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Number-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Qué hace este código: los tres segmentos son "un número que cambia".

- Segmento 1: el `DecimalNumber` azul usa `ChangingDecimal` con `lambda a: 5 * a` para subir uniformemente de 0.00 a 5.00 (`rate_func=linear`, 2.4 s).
- Segmento 2: el número rojo usa `ChangeDecimalToValue` para saltar directamente desde el valor actual hasta 10.00.
- Segmento 3 demuestra el modismo de seguimiento a largo plazo: un `ValueTracker` se lleva de 0 a 7.5 y `num.add_updater(...)` hace que el número verde lea su valor en cada fotograma (al terminar, `clear_updaters()` lo desvincula).

Los dos primeros segmentos son animaciones "de un solo uso", mientras que el tercero es una "vinculación", y esa es la lección más útil de esta página.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/02-Number-Animations.mp4" controls width="560"></video>

> Nota:
>
> - `ChangingDecimal`/`ChangeDecimalToValue` solo aceptan un `DecimalNumber`; si se les pasa otro tipo se genera `TypeError`.
> - Son animaciones **de un solo uso**: al terminar, el número se detiene en el punto final; no espere que siga el valor.
> - Para "un número que siempre sigue a cierta cantidad", use el modismo `add_updater` del tercer segmento, y recuerde llamar a `clear_updaters()` antes de desvincular; de lo contrario, operaciones posteriores como `FadeOut` seguirán siendo arrastradas al valor antiguo por el updater.

Véase también: [Updater Animations](../Animaciones-con-updaters/01-Animaciones-updater-y-herramientas-updater-UpdateFromFunc-y-similares.md) · [Writing and Unwriting](01-Escritura-y-borrado-letra-a-letra-AddTextLetterByLetter-y-compañía.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-números-animables.md)
