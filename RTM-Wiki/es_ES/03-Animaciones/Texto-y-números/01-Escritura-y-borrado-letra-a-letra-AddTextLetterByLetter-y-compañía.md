# Escritura y borrado letra a letra: AddTextLetterByLetter y compañía

Tres clases de animación que muestran/ocultan un `Text` un carácter a la vez. `AddTextLetterByLetter` y `RemoveTextLetterByLetter` han sido verificadas en renderizado (alineadas fotograma a fotograma en ambos motores); `AddTextWordByWord` es una implementación ascendente rota y no se recomienda (véase más abajo).

Para el efecto de máquina de escribir con cursor véase [01b-Escribir-con-un-cursor-TypeWithCursor-UntypeWithCursor](01b-Escribir-con-un-cursor-TypeWithCursor-UntypeWithCursor.md). `Write`/`Unwrite` son "escribir/borrar en un solo trazo" y pertenecen al capítulo de creación y eliminación, véase [Create and the drawing family](../Creación-y-eliminación/01-Create-y-la-familia-de-dibujo-Create-Write-DrawBorderThenFill-ShowPartial.md) y [Reverse removal](../Creación-y-eliminación/02-Eliminación-inversa-Uncreate-Unwrite-Add.md); esta página no los cubre.

## Parámetros

### `AddTextLetterByLetter` 

```python
AddTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                      rate_func=linear, time_per_char=0.1, run_time=None,
                      reverse_rate_function=False, introducer=True, **kwargs)
```

Hace que un `Text` **aparezca letra a letra** (mostrándolo carácter a carácter en lugar de fundirlo suavemente); `time_per_char` controla la velocidad de escritura. Cuando no se pasa `run_time`, se calcula automáticamente como `max(1/frame rate, time_per_char) * number of characters`. **Solo admite `Text`, no `MathTex`**; un texto vacío lanza `ValueError`. **Hereda** de `AddTextLetterByLetter(ShowIncreasingSubsets)` ← `Animation`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `text` | `Text` | — | el texto a revelar letra a letra (debe ser no vacío) |
| `suspend_mobject_updating` | `bool` | `False` | si se suspenden los updaters |
| `int_func` | `Callable` | `np.ceil` | la función de redondeo del progreso (`ceil` = mostrar en cuanto se alcanza) |
| `rate_func` | `Callable` | `linear` | velocidad de escritura uniforme |
| `time_per_char` | `float` | `0.1` | el intervalo mínimo de visualización por carácter (segundos) |
| `run_time` | `float \| None` | `None` | si no se pasa, automáticamente = `max(1/frame_rate, time_per_char) * len(text)` |
| `reverse_rate_function` | `bool` | `False` | si es `True`, se acumula en orden inverso |
| `introducer` | `bool` | `True` | añadir a la escena antes de reproducir |
| `**kwargs` | — | — | parámetros comunes de `ShowIncreasingSubsets`/`Animation` |

> **Devuelve**: una instancia de `AddTextLetterByLetter`.

En una línea:

```python
t = Text("Typing...", font_size=48)
win.play(AddTextLetterByLetter(t, time_per_char=0.15))
```

### `RemoveTextLetterByLetter` 

```python
RemoveTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                         rate_func=linear, time_per_char=0.1, run_time=None,
                         reverse_rate_function=True, introducer=False, remover=True, **kwargs)
```

La reproducción inversa de la clase padre — **desaparece letra a letra** y se elimina de la escena al terminar. La única diferencia con la clase padre son los valores por defecto, que la firma ya muestra. **Hereda** de `RemoveTextLetterByLetter(AddTextLetterByLetter)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `text` | `Text` | — | el texto que se elimina letra a letra |
| `suspend_mobject_updating` | `bool` | `False` | si se suspenden los updaters |
| `int_func` | `Callable` | `np.ceil` | la función de redondeo del progreso |
| `rate_func` | `Callable` | `linear` | uniforme |
| `time_per_char` | `float` | `0.1` | el intervalo por carácter (segundos) |
| `run_time` | `float \| None` | `None` | se calcula automáticamente como en la clase padre |
| `reverse_rate_function` | `bool` | `True` | reproducir en orden inverso (a diferencia del `False` de la clase padre) |
| `introducer` | `bool` | `False` | no se añade a la escena antes de reproducir (a diferencia del `True` de la clase padre) |
| `remover` | `bool` | `True` | eliminar de la escena al terminar |
| `**kwargs` | — | — | parámetros comunes de `ShowIncreasingSubsets`/`Animation` |

> **Devuelve**: una instancia de `RemoveTextLetterByLetter`.

En una línea:

```python
t = Text("Vanishing")
self.add(t)
win.play(RemoveTextLetterByLetter(t))
```

### `AddTextWordByWord` (implementación ascendente rota, no recomendada)

```python
AddTextWordByWord(text_mobject, run_time=None, time_per_char=0.06, **kwargs)
```

Está pensada para aparecer "palabra a palabra", pero el código fuente ascendente está anotado `# TODO, this is broken...` y su docstring también dice *currently broken*: dividir un `Text` simple en palabras no produce nada, así que renderiza un fotograma estático — el mismo resultado; es un bug ascendente, no una carencia de RTM. **No recomendada en scripts nuevos**; para un efecto palabra a palabra use el troceado a nivel de línea de `Text` junto con `LaggedStart(FadeIn)`. **Hereda** de `AddTextWordByWord(Succession)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `text_mobject` | `Text` | — | el texto que se revela palabra a palabra |
| `run_time` | `float \| None` | `None` | la duración total (calculada a partir de la secuencia interna si no se pasa) |
| `time_per_char` | `float` | `0.06` | el intervalo por palabra |
| `**kwargs` | — | — | parámetros comunes de `Succession`/`AnimationGroup` |

> **Devuelve**: una instancia de `AddTextWordByWord` (no recomendado construirla).

#### Ejemplo: AddTextLetterByLetter / RemoveTextLetterByLetter demostradas elemento por elemento

El clip de la página demuestra AddTextLetterByLetter → RemoveTextLetterByLetter en ese orden, un segmento cada una, con cada parámetro etiquetado en pantalla.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    AddTextLetterByLetter,
    RemoveTextLetterByLetter,
    Scene,
    Text,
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
from real_time_manim.record import fast_record_scene  # noqa: F401  used by __main__ at the end of the file


class Page_01_Writing_and_Unwriting(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parameters w=1280 / h=720 / hidden=True
        win.scene = self                          # parameter win.scene

        title = Text("AddTextLetterByLetter / RemoveTextLetterByLetter",
                     font_size=34, color=GREEN).to_edge(UP)   #title uses ASCII only: font fallback stays reliable in both engines
        win.play(Write(title), run_time=1.5)

        # —— step 1: AddTextLetterByLetter(...) ——
        s1a = Text("AddTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s1b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.25,",
                   font_size=28, color=GREY_B)
        s1c = Text("    run_time=3.7, reverse_rate_function=False, introducer=True)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        a01 = Text("Typing...", font_size=50, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            AddTextLetterByLetter(
                a01,                                   # parameter text ✓ (only Text is supported)
                suspend_mobject_updating=False,        # parameter suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # parameter int_func=np.ceil ✓ (shown as soon as reached)
                rate_func=linear,                      # parameter rate_func=linear ✓ (uniform typing speed)
                time_per_char=0.25,                    # parameter time_per_char=0.25 ✓ (default 0.1)
                run_time=3.7,                          # parameter run_time=2.4 ✓ (if not passed it is computed from the character count)
                reverse_rate_function=False,           # parameter reverse_rate_function=False ✓
                introducer=True,                       # parameter introducer=True ✓ (added to the scene before playing)
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig1), FadeOut(a01), run_time=1.0)

        # —— step 2: RemoveTextLetterByLetter(...) ——
        s2a = Text("RemoveTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s2b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.2,",
                   font_size=28, color=GREY_B)
        s2c = Text("    run_time=3.2, reverse_rate_function=True, introducer=False,",
                   font_size=28, color=GREY_B)
        s2d = Text("    remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        b01 = Text("Vanishing", font_size=50, color=RED).next_to(sig2, DOWN, buff=0.7)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(b01)                                  # parameter introducer=False → added to the scene by hand first
        win.play(
            RemoveTextLetterByLetter(
                b01,                                   # parameter text ✓
                suspend_mobject_updating=False,        # parameter suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # parameter int_func=np.ceil ✓
                rate_func=linear,                      # parameter rate_func=linear ✓
                time_per_char=0.2,                     # parameter time_per_char=0.2 ✓
                run_time=3.2,                          # parameter run_time=2.0 ✓
                reverse_rate_function=True,            # parameter reverse_rate_function=True ✓ (unlike the parent's False)
                introducer=False,                      # parameter introducer=False ✓ (unlike the parent's True)
                remover=True,                          # parameter remover=True ✓ (removed from the scene when done)
            ),
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Writing_and_Unwriting,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Writing-and-Unwriting.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Qué hace este código: primero escribe el título, luego demuestra dos segmentos de escritura.

- Segmento 1: el "Typing..." azul aparece carácter a carácter con `time_per_char=0.25` (`run_time=2.4` anula la duración automática).
- Segmento 2: el "Vanishing" rojo se añade primero a la escena con `self.add` (`introducer=False` no lo introduce automáticamente), luego desaparece carácter a carácter desde el final con `reverse_rate_function=True`; `remover=True` elimina todo el texto de la escena al terminar.

Una vez ejecutado en la consola puede contarlo: el número de caracteres de cada segmento × `time_per_char` da su ritmo.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01-Writing-and-Unwriting.mp4" controls width="560"></video>

> Nota:
>
> - `RemoveTextLetterByLetter` usa `introducer=False` por defecto: **sin un `self.add(...)` previo el objeto no está en la escena en absoluto** y la animación gira sobre nada; la clase padre `AddTextLetterByLetter` es lo contrario (`introducer=True` lo introduce automáticamente).
> - Ambas clases **solo admiten `Text`**; pasarles un `MathTex` falla.
> - Para `run_time`, si quiere una "escritura uniforme", dele lo suficiente según `time_per_char * número de caracteres`; si le da muy poco, los caracteres aparecen amontonados.
