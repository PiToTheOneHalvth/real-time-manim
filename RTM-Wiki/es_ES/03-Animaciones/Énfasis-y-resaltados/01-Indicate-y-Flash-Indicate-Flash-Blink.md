# Indicate y Flash (Indicate, Flash, Blink)

Tres animaciones que atraen brevemente la mirada del espectador hacia un objeto: énfasis de escala y tinte (`Indicate`), un destello irradiante (`Flash`) y parpadeo de encendido/apagado (`Blink`).

## Parámetros

### `Indicate` 

```python
Indicate(mobject, scale_factor=1.2, color=PURE_YELLOW, rate_func=there_and_back, **kwargs)
```

Brevemente **escala el objeto, lo tiñe con un color de resaltado y luego lo devuelve a la normalidad** (`rate_func=there_and_back` garantiza el movimiento de "ir y volver"); es la animación de "llamar la atención aquí" más utilizada. **Hereda de** `Indicate(Animation)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (required) | el objeto que se enfatiza |
| `scale_factor` | `float` | `1.2` | el factor de escala durante el énfasis |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | el color durante el énfasis (se restaura al color original al terminar). La versión propia de RTM usa por defecto el **`YELLOW`** de manim (`#F7D96F`, crema en lugar de amarillo puro) — las dos versiones tienen colores por defecto diferentes; pase un valor explícito para que coincidan |
| `rate_func` | `RateFunction` | `there_and_back` | la curva de progreso de ida y vuelta |
| `run_time` | `float` | `1.0` (fixed) | el `kwargs.pop('run_time')` del constructor **se descarta por completo**: `Indicate(sq, run_time=3)` no tiene efecto y siempre es `1.0`; para cambiar la duración solo se puede pasar **en el nivel de play** (`win.play(Indicate(...), run_time=1.4)` lo sobrescribe con setattrs) |
| `**kwargs` | … | — | parámetros comunes de `Animation` (`reverse_rate_function`, `name`, …). El `Indicate` propio de RTM **no es una subclase de `Transform`**, por lo que pasar algo como `path_arc` no tiene efecto (es absorbido por `**kwargs`) |

> **Devuelve**: una instancia de `Indicate`.

En una línea:

```python
win.play(Indicate(Tex("Indicate").scale(3)))
```

### `Flash`

```python
Flash(point, line_length=0.2, num_lines=12, flash_radius=0.1, line_stroke_width=3,
      color=PURE_YELLOW, time_width=1, run_time=1.0, **kwargs)
```

**Irradia un anillo de líneas cortas y destellantes** hacia fuera desde un punto (cada línea es un `ShowPassingFlash`, combinadas por un `AnimationGroup`); `point` puede ser un punto de coordenadas o un mobject (se toma su centro automáticamente). **Hereda de** `Flash(AnimationGroup)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `point` | `Point3DLike \| Mobject` | — (required) | el centro del destello |
| `line_length` | `float` | `0.2` | la longitud de cada línea |
| `num_lines` | `int` | `12` | el número de líneas |
| `flash_radius` | `float` | `0.1` | la distancia desde el centro hasta el inicio de las líneas |
| `line_stroke_width` | `int` | `3` | el ancho de línea |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | el color de la línea |
| `time_width` | `float` | `1` | el ancho del haz pasado a `ShowPassingFlash` |
| `run_time` | `float` | `1.0` | la duración |
| `**kwargs` | … | — | se almacenan como `animation_config` y se pasan al `ShowPassingFlash` de cada línea (p. ej., `rate_func=rush_from`) |

> **Devuelve**: una instancia de `Flash`.

En una línea:

```python
win.play(Flash(Dot(color=PURE_YELLOW).shift(DOWN), num_lines=30, color=RED))
```

### `Blink`

```python
Blink(mobject, time_on=0.5, time_off=0.5, blinks=1, hide_at_end=False, **kwargs)
```

Hace que el objeto **parpadee**: se muestra repetidamente durante `time_on` segundos / se oculta durante `time_off` segundos, `blinks` veces; a menudo se combina con `TypeWithCursor` para un cursor parpadeante (véase [01b-Escribir-con-un-cursor-TypeWithCursor-UntypeWithCursor](../Texto-y-números/01b-Escribir-con-un-cursor-TypeWithCursor-UntypeWithCursor.md)). **Hereda de** `Blink(Succession)` ← `AnimationGroup` ← `Animation`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (required) | el objeto que parpadea |
| `time_on` | `float` | `0.5` | la duración visible cada vez |
| `time_off` | `float` | `0.5` | la duración oculta cada vez |
| `blinks` | `int` | `1` | el número de parpadeos |
| `hide_at_end` | `bool` | `False` | si es `True`, permanece oculto al final |
| `run_time` | `float` | se calcula a partir de `time_on`/`time_off`/`blinks` | el `kwargs.pop('run_time')` **se descarta por completo**: la duración real siempre es `blinks × (time_on + time_off)` (`hide_at_end=False` añade un `time_on` más); pasar `run_time=` en el constructor no tiene efecto |
| `**kwargs` | … | — | se reenvían a la `Succession` interna (excepto `run_time`, véase la fila anterior) |

> **Devuelve**: una instancia de `Blink`.

En una línea:

```python
win.play(Blink(Text("Blinking").scale(1.5), blinks=3))
```

#### Ejemplo: Indicate / Flash / Blink demostrados elemento por elemento

El clip de la página demuestra Indicate → Flash → Blink en ese orden, un segmento para cada uno, con cada parámetro etiquetado en pantalla.

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    Dot,
    Flash,
    Scene,
    Square,
    Text,
    VGroup,
    rush_from,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    Indicate,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  usado por __main__ al final del archivo


class Page_01_Indicate_and_Flash(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parámetro win.scene

        title = Text("Indicate / Flash / Blink",
                     font_size=38, color=GREEN).to_edge(UP)   #título usa solo ASCII: el fallback de fuentes sigue siendo fiable en ambos motores
        win.play(Write(title), run_time=1.5)

        # —— paso 1: Indicate(mobject, scale_factor, color, rate_func, **kwargs) ——
        s1a = Text("Indicate(sq, scale_factor=1.6,", font_size=32, color=GREY_B)
        s1b = Text("          color=RED, rate_func=there_and_back)", font_size=32, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.5).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            Indicate(
                sq,                                      # parámetro mobject ✓
                scale_factor=1.6,                        # parámetro scale_factor=1.6 ✓ (por defecto 1.2)
                color=RED,                               # parámetro color=RED ✓ (por defecto PURE_YELLOW)
                rate_func=there_and_back,                # parámetro rate_func ✓ (explícito: va y vuelve)
            ),
            run_time=2.3,                                # parámetro **kwargs(run_time): sobrescrito en el nivel de play ✓
        )
        win.play(FadeOut(sig1), FadeOut(sq), run_time=1.0)

        # —— paso 2: Flash(point, line_length, num_lines, flash_radius,
        #                   line_stroke_width, color, time_width, run_time, **kwargs) ——
        s2a = Text("Flash(dot, line_length=0.3, num_lines=30,", font_size=30, color=GREY_B)
        s2b = Text("        flash_radius=0.18, line_stroke_width=5,", font_size=30, color=GREY_B)
        s2c = Text("        color=RED, time_width=1.5, rate_func=rush_from)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=DARK_GRAY).next_to(sig2, DOWN, buff=1.0)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            Flash(
                dot,                                     # parámetro point (pasando un mobject → su centro) ✓
                line_length=0.3,                         # parámetro line_length=0.3 ✓ (por defecto 0.2)
                num_lines=30,                            # parámetro num_lines=30 ✓ (por defecto 12)
                flash_radius=0.18,                       # parámetro flash_radius=0.18 ✓ (por defecto 0.1)
                line_stroke_width=5,                     # parámetro line_stroke_width=5 ✓ (por defecto 3)
                color=RED,                               # parámetro color=RED ✓ (por defecto PURE_YELLOW)
                time_width=1.5,                          # parámetro time_width=1.5 ✓ (por defecto 1)
                run_time=2.0,                            # parámetro run_time=1.2 ✓ (por defecto 1.0)
                rate_func=rush_from,                     # parámetro **kwargs → se pasan al ShowPassingFlash de cada línea ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig2), FadeOut(dot), run_time=1.0)

        # —— paso 3: Blink(mobject, time_on, time_off, blinks, hide_at_end, **kwargs) ——
        s3a = Text("Blink(txt, time_on=0.35, time_off=0.25,", font_size=32, color=GREY_B)
        s3b = Text("        blinks=3, hide_at_end=True)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        txt = Text("Blinking", font_size=48, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(txt)                                  #Blink no introduce el objeto: hay que añadirlo primero a la escena o no podrá parpadear
        win.play(
            Blink(
                txt,                                     # parámetro mobject ✓
                time_on=0.35,                            # parámetro time_on=0.35 ✓ (por defecto 0.5)
                time_off=0.25,                           # parámetro time_off=0.25 ✓ (por defecto 0.5)
                blinks=3,                                # parámetro blinks=3 ✓ (por defecto 1)
                hide_at_end=True,                        # parámetro hide_at_end=True ✓ (por defecto False: permanece oculto al final)
            ),
        )
        win.play(FadeOut(sig3), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Indicate_and_Flash,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Indicate-and-Flash.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Qué hace este código: abre una ventana RTM, vincula la escena a ella, escribe primero el título y luego demuestra tres segmentos.

- Segmento 1: aparecen con fundido una leyenda de parámetros y un cuadrado azul, luego `Indicate` escala el cuadrado 1.6×, lo tiñe de rojo y lo devuelve a la normalidad.
- Segmento 2: un punto gris oscuro, desde cuyo centro `Flash` irradia 30 líneas cortas (`rate_func=rush_from` hace que los rayos salgan disparados hacia fuera).
- Segmento 3: el texto verde "Blinking" primero se añade a la escena con `self.add`, luego parpadea 3 veces con `time_on=0.35` / `time_off=0.25`; `hide_at_end=True` hace que permanezca oculto al terminar.

Cada segmento desvanece su leyenda y objeto al terminar; al final se elimina el título y se cierra la ventana.

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01-Indicate-and-Flash.mp4" controls width="560"></video>

> Nota:
>
> - `Blink` **no incorpora el objeto a la escena** — si se olvida el `self.add(txt)` primero, se obtiene una pantalla en negro sin nada que parpadee (el ejemplo se salva precisamente por esa línea).
> - Recuerde dejar una curva de **ida y vuelta** como `there_and_back` en el `rate_func` de `Indicate`: la mitad de "vuelta" es su cometido; si se cambia a una curva de un solo sentido, el objeto se detiene en el estado escalado y teñido.
> - Los `**kwargs` de `Flash` se pasan directamente al `ShowPassingFlash` de cada línea; para cambiar el ritmo de los rayos, coloque `rate_func` dentro de `Flash(...)`.
> - `Blink` tiene `hide_at_end=False` por defecto, así que el objeto sigue ahí después de parpadear; pase `True` para "desaparecer al terminar".

Véase también: [Circumscribe y Focus](02-Circumscribe-y-Focus-Circumscribe-FocusOn-Wiggle.md), [Sweeps y Waves](01b-Barridos-y-ondas-ShowPassingFlash-ApplyWave.md), [La familia Grow](../Crecimiento/01-Grow-la-familia-Grow-desde-un-punto-centro-borde.md)
