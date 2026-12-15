# Escribir con un cursor: TypeWithCursor / UntypeWithCursor

El efecto de máquina de escribir en el que un mobject cursor sigue el final a medida que se escribe cada carácter, y su versión de reproducción inversa.

## Parámetros

### `TypeWithCursor`

```python
TypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
               time_per_char=0.1, run_time=None, **kwargs)
```

Escribe carácter a carácter mientras **un cursor sigue el final**, desplazándose a la derecha a medida que se escriben los caracteres (`buff` controla la separación); al terminar puede elegir dejar el cursor o ocultarlo. A menudo se combina con `Blink` para lograr un efecto de entrada completo (véase [01-Indicate-y-Flash-Indicate-Flash-Blink](../Énfasis-y-resaltados/01-Indicate-y-Flash-Indicate-Flash-Blink.md)).

**Hereda** de `TypeWithCursor(ShowIncreasingSubsets) ← Animation`. Con `run_time=None` se calcula automáticamente como `time_per_char × número de caracteres` (los 0.14×9=1.26 s de los comentarios del ejemplo son exactamente esto).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `text` | `Text` | — | el texto que se escribe |
| `cursor` | `Mobject` | — (obligatorio, sin valor por defecto) | el cursor (p. ej. un rectángulo fino / guion bajo); se reposiciona temporalmente durante la animación |
| `buff` | `float` | `0.1` | la separación entre el cursor y el último carácter |
| `keep_cursor_y` | `bool` | `True` | `True` mantiene la y del cursor en el centro de todo el texto; en caso contrario, sigue el centro del carácter actual |
| `leave_cursor_on` | `bool` | `True` | si se conserva el cursor al terminar la animación (`False` lo oculta) |
| `time_per_char` | `float` | `0.1` | el intervalo por carácter (también determina la duración automática cuando `run_time=None`) |
| `run_time` | `float \| None` | `None` (→ `time_per_char × número de caracteres`) | pasarlo explícitamente sobrescribe el valor automático |
| `rate_func` | `Callable` | `smooth` (valor por defecto de `Animation`) | la versión propia de RTM **no** tiene el valor por defecto `linear` del `AddTextLetterByLetter` de CE |
| `reverse_rate_function` | `bool` | `False` | inverso (se reenvía a `Animation` mediante `**kwargs`, **no es un parámetro explícito**) |
| `introducer` | `bool` | `False` (valor por defecto de `Animation`) | la versión propia de RTM **no lo fija** (pasa por el `False` por defecto de `Animation` y se le puede pasar `True` explícitamente, como hace el ejemplo) |
| `**kwargs` | — | — | parámetros comunes de `Animation` (`suspend_mobject_updating`, …). La versión de RTM no tiene los valores por defecto `int_func` / `suspend_mobject_updating=False` del `AddTextLetterByLetter` de CE |

> **Devuelve**: una instancia de `TypeWithCursor`.

En una línea:

```python
text = Text("Inserting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
win.play(TypeWithCursor(text, cursor))
win.play(Blink(cursor, blinks=2))
```

### `UntypeWithCursor` 

```python
UntypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
                 time_per_char=0.1, run_time=None, **kwargs)
```

**Escritura inversa** con un cursor (los caracteres desaparecen del final uno a uno, con el cursor siguiéndolos), eliminado de la escena al terminar — para el plano en el que "se borra esta entrada". **Hereda** de `UntypeWithCursor(Animation)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `text` | `Text` | — | el texto que se borra carácter a carácter |
| `cursor` | `VMobject` | — (**obligatorio, sin valor por defecto**) | en la versión propia de RTM, `cursor` es el **segundo parámetro posicional obligatorio**, sin valor por defecto `None` |
| `buff` | `float` | `0.1` | la separación entre el cursor y el último carácter |
| `keep_cursor_y` | `bool` | `True` | bloquea la y del cursor |
| `leave_cursor_on` | `bool` | `True` | si se conserva el cursor al terminar |
| `time_per_char` | `float` | `0.1` | el intervalo por carácter |
| `run_time` | `float \| None` | `None` (→ `time_per_char × número de caracteres`) | pasarlo explícitamente sobrescribe el valor automático |
| `reverse_rate_function` / `remover` | — | — | la versión propia de RTM **no tiene ninguno de estos dos parámetros** (ni `introducer`); la dirección inversa está codificada en la clase (`index = n - floor(alpha*n)`), así que `remover`/`introducer` solo se pueden pasar mediante `**kwargs` a `Animation`, y `clean_up_from_scene` es el `pass` de la clase base, por lo que en realidad no elimina nada de la escena al terminar. Solo la versión de ManimCE tiene estos dos parámetros explícitos |
| `**kwargs` | — | — | parámetros comunes de `Animation` (`rate_func`, etc.) |

> **Devuelve**: una instancia de `UntypeWithCursor`.

En una línea:

```python
text = Text("Deleting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
self.add(text)
win.play(UntypeWithCursor(text, cursor))
```

#### Ejemplo: TypeWithCursor / UntypeWithCursor demostrados punto por punto

El clip de la página demuestra TypeWithCursor (incluido el parpadeo del cursor dos veces al terminar) → UntypeWithCursor en ese orden, un segmento para cada uno, con todos los parámetros etiquetados en pantalla.

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    UP,
    Rectangle,
    Scene,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    TypeWithCursor,
    UntypeWithCursor,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  usado por __main__ al final del archivo


class Page_01b_Typing_with_a_Cursor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parámetro win.scene

        title = Text("TypeWithCursor / UntypeWithCursor",
                     font_size=34, color=GREEN).to_edge(UP)   #el título usa solo ASCII: el fallback de fuentes sigue siendo fiable en ambos motores
        win.play(Write(title), run_time=1.5)

        # —— paso 1: TypeWithCursor(text, cursor, buff, keep_cursor_y,
        #                           leave_cursor_on, time_per_char, ...) ——
        s1a = Text("TypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s1b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s1c = Text("    time_per_char=0.14, reverse_rate_function=False,",
                   font_size=28, color=GREY_B)
        s1d = Text("    introducer=True)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c, s1d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt01 = Text("Inserting", color=PURPLE, font_size=52).next_to(sig1, DOWN, buff=0.6)
        cur01 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,   # color del cursor: se define al crear el cursor
                          height=1.0, width=0.14).move_to(txt01[0])
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            TypeWithCursor(
                txt01,                                # parámetro text ✓
                cur01,                                # parámetro cursor ✓ (un cursor rectangular fino, RED)
                buff=0.12,                            # parámetro buff=0.12 ✓ (por defecto 0.1: la separación entre el cursor y el último carácter)
                keep_cursor_y=True,                   # parámetro keep_cursor_y=True ✓ (y fijada al centro de todo el texto)
                leave_cursor_on=True,                 # parámetro leave_cursor_on=True ✓ (el cursor permanece al terminar)
                time_per_char=0.14,                   # parámetro time_per_char=0.14 ✓ (por defecto 0.1)
                reverse_rate_function=False,          # parámetro reverse_rate_function=False ✓
                introducer=True,                      # parámetro introducer=True ✓ (se añade a la escena antes de reproducir)
            ),
            Wait(2.5),                                # algo más largo que el run_time automático (=0.14*9=1.26s) para que el último fotograma alcance alpha 1
        )
        win.play(                                     # ejemplo de la página: hacer parpadear el cursor dos veces después de escribir
            Blink(
                cur01,                                # parámetro mobject ✓
                time_on=0.3,                          # parámetro time_on=0.3 ✓
                time_off=0.3,                         # parámetro time_off=0.3 ✓
                blinks=2,                             # parámetro blinks=2 ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig1), FadeOut(txt01), FadeOut(cur01), run_time=1.0)

        # —— paso 2: UntypeWithCursor(text, cursor, ..., reverse_rate_function=True,
        #                             introducer=False, remover=True) ——
        s2a = Text("UntypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s2b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s2c = Text("    time_per_char=0.14, reverse_rate_function=True,",
                   font_size=28, color=GREY_B)
        s2d = Text("    introducer=False, remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt02 = Text("Deleting", color=PURPLE, font_size=52).next_to(sig2, DOWN, buff=0.6)
        cur02 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,
                          height=1.0, width=0.14).move_to(txt02[0])
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(txt02, cur02)                        # parámetro introducer=False → se añade antes a la escena a mano
        win.play(
            UntypeWithCursor(
                txt02,                                # parámetro text ✓
                cur02,                                # parámetro cursor ✓
                buff=0.12,                            # parámetro buff ✓ (heredado de TypeWithCursor)
                keep_cursor_y=True,                   # parámetro keep_cursor_y ✓
                leave_cursor_on=True,                 # parámetro leave_cursor_on ✓
                time_per_char=0.14,                   # parámetro time_per_char=0.14 ✓
                reverse_rate_function=True,           # parámetro reverse_rate_function=True ✓ (a diferencia del False del padre)
                introducer=False,                     # parámetro introducer=False ✓ (a diferencia del True del padre)
                remover=True,                         # parámetro remover=True ✓ (se elimina de la escena al terminar)
            ),
            Wait(2.5),                                # como arriba: se alarga la duración para que el último fotograma alcance alpha 1
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Typing_with_a_Cursor,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Typing-with-a-Cursor.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Qué hace este código: dos segmentos, uno escribiendo hacia delante y otro borrando en sentido inverso.

- El primer segmento es una máquina de escribir: un cursor rectangular fino de color rojo se coloca al inicio de "Inserting"; `TypeWithCursor` lo escribe carácter a carácter con `time_per_char=0.14` mientras el cursor se desplaza a la derecha detrás de él (`buff=0.12` deja una separación); al terminar la escritura el cursor permanece (`leave_cursor_on=True`) y `Blink` lo hace parpadear dos veces; `Wait(1.6)` alarga este compás más allá de la duración automática (0.14×9=1.26 s) para que el último fotograma alcance el progreso 1.
- El segundo segmento se reproduce en sentido inverso: "Deleting" y el cursor se añaden primero a la escena con `self.add` (`introducer=False`); `UntypeWithCursor` borra los caracteres del final uno a uno mientras el cursor retrocede junto con ellos, y todo el texto se elimina de la escena al terminar.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01b-Typing-with-a-Cursor.mp4" controls width="560"></video>

> Nota:
>
> - El cursor es un mobject corriente, así que **su color/grosor se definen al crearlo** (el ejemplo usa un rectángulo rojo fino); la firma de la animación no tiene ningún parámetro de color.
> - El `introducer` de `UntypeWithCursor` **no es un parámetro explícito** en la versión propia de RTM (llega a `Animation` mediante `**kwargs`, con valor por defecto `False`) — sin un `self.add(text, cursor)` previo, el objeto no está en la escena y la animación gira en el vacío.
> - Si quiere que el ritmo de escritura sea determinista, no comprima con un `run_time` a nivel de play una animación que ya lleva su propia duración total, como `Blink`: ambas gestionan de forma distinta la "semántica de acortamiento" y la fase del parpadeo se desfasa (el `Blink(..., run_time=1.2)` del ejemplo es exactamente este caso; véase la nota comparativa).

No demostrado:

- el "color" del cursor no está en la firma de la animación — `cursor` es solo un mobject, y su color se define al crear el rectángulo (el ejemplo usa RED, el ejemplo de la página usa GREY_A).
- `UntypeWithCursor(reverse_rate_function=...)` / `(remover=...)` — la versión propia de RTM **no tiene ninguno de estos parámetros** (la dirección inversa está codificada en la clase, y `remover` no lo elimina de la escena aunque se pase).
- los parámetros comunes restantes de `**kwargs` no tienen efecto visual.

Véase también: [Escribir y desescribir](01-Escritura-y-borrado-letra-a-letra-AddTextLetterByLetter-y-compañía.md) · [Animaciones de números](02-Animaciones-de-números-ChangingDecimal-ChangeDecimalToValue.md)
