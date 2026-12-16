# Barridos y ondas (ShowPassingFlash, ApplyWave)

Tres animaciones de «luces en movimiento / perturbación»: un haz que barre a lo largo de un trazo y una ondulación que cruza un objeto.

## Parámetros

### `ShowPassingFlash` 

```python
ShowPassingFlash(mobject, time_width=0.1, run_time=1.0, remover=True, **kwargs)
```

Cada fotograma muestra solo un pequeño «haz deslizante» que barre a lo largo del trazo (en lugar de dibujarlo gradualmente); cuando termina, el objeto se maneja según `remover`. Es útil para dar a un contorno o curva un efecto de «energía que fluye a través». **Hereda de** `ShowPassingFlash(Animation)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | — (obligatorio) | el objeto vectorial que se barre |
| `time_width` | `float` | `0.1` | la longitud del haz como fracción de todo el trazo (`1` = un trazo completo, `2` = el doble de largo) |
| `run_time` | `float` | `1.0` | la duración |
| `remover` | `bool` | `True` | si se elimina el objeto de la escena al terminar. Desde 2026-10-16 **se puede pasar `False` explícitamente** (antes siempre era `True`): con `False` el objeto permanece en la escena y se restaura su trazo completo |
| `**kwargs` | … | — | parámetros comunes de `Animation` (`rate_func`, `lag_ratio`, …) |

> **Devuelve**: una instancia de `ShowPassingFlash`.

En una línea:

```python
win.play(ShowPassingFlash(RegularPolygon(5, color=DARK_GRAY).scale(2), time_width=0.5))
```

### `ShowPassingFlashWithThinningStrokeWidth` 

```python
ShowPassingFlashWithThinningStrokeWidth(vmobject, n_segments=10, time_width=0.1, remover=True, **kwargs)
```

Reproduce `n_segments` instancias de `ShowPassingFlash` apiladas con ancho de trazo decreciente y ancho de haz decreciente, produciendo un barrido cuya «cola de cometa se adelgaza gradualmente» (esta clase **no tiene docstring**; esto se reconstruye a partir del código fuente). **Hereda de** `ShowPassingFlashWithThinningStrokeWidth(AnimationGroup)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — (obligatorio) | el objeto vectorial que se barre |
| `n_segments` | `int` | `10` | el número de segmentos |
| `time_width` | `float` | `0.1` | el ancho de haz inicial |
| `remover` | `bool` | `True` | si se elimina al terminar |
| `**kwargs` | … | — | se pasan a cada segmento de `ShowPassingFlash` (su `time_width` se extrae primero) |

> **Devuelve**: una instancia de `ShowPassingFlashWithThinningStrokeWidth`.

En una línea:

```python
win.play(ShowPassingFlashWithThinningStrokeWidth(Circle(stroke_width=8), run_time=2))
```

### `ApplyWave` 

```python
ApplyWave(mobject, direction=UP, amplitude=0.2, wave_func=smooth, time_width=1,
          ripples=1, run_time=2, **kwargs)
```

Envía una **ondulación a través del objeto**, desplazando periódicamente su conjunto de puntos a lo largo de una dirección y luego restaurándolo (la forma termina totalmente recuperada); `ripples` controla el número de crestas y `time_width` controla la longitud de la onda en relación con el ancho del objeto. **Hereda de** `ApplyWave(Animation)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | el objeto que se perturba |
| `direction` | `Vector3DLike` | `UP` | la dirección en la que la onda empuja los puntos (se normaliza) |
| `amplitude` | `float` | `0.2` | el desplazamiento máximo |
| `wave_func` | `RateFunction` | `smooth` | la función de forma de una sola cresta |
| `time_width` | `float` | `1` | la longitud de onda como fracción del ancho del objeto |
| `ripples` | `int` | `1` | el número de ondulaciones |
| `run_time` | `float` | `2` | la duración |
| `**kwargs` | … | — | parámetros comunes de `Animation`. El propio `ApplyWave` de RTM **no tiene `apply_function_kwargs`** (no es una subclase de `Homotopy`, por lo que ese kwarg se absorbe en `**kwargs` y no tiene efecto) |

> **Devuelve**: una instancia de `ApplyWave`.

En una línea:

```python
win.play(ApplyWave(Tex("WaveWaveWave").scale(2), ripples=3, amplitude=0.3))
```

#### Ejemplo: ShowPassingFlash / cola de cometa que se adelgaza / ApplyWave demostrado punto por punto

El clip de la página demuestra ShowPassingFlash → ShowPassingFlashWithThinningStrokeWidth → ApplyWave en ese orden, un segmento para cada uno, con cada parámetro etiquetado en pantalla.

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    RegularPolygon,
    Scene,
    ShowPassingFlashWithThinningStrokeWidth,
    Text,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    ApplyWave,
    FadeIn,
    FadeOut,
    ShowPassingFlash,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  usado por __main__ al final del archivo


class Page_01b_Sweeps_and_Waves(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parámetro win.scene

        title = Text("ShowPassingFlash / ApplyWave",
                     font_size=36, color=GREEN).to_edge(UP)   #el título usa solo ASCII: el respaldo de fuentes sigue siendo fiable en ambos motores
        win.play(Write(title), run_time=1.5)

        # —— paso 1: ShowPassingFlash(mobject, time_width, **kwargs) ——
        sig1 = Text("ShowPassingFlash(poly, time_width=0.5, run_time=2.5)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        poly = RegularPolygon(5, color=DARK_GRAY).scale(1.6).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlash(
                poly,                                    # parámetro mobject ✓
                time_width=0.5,                          # parámetro time_width=0.5 ✓ (valor por defecto 0.1: el haz cubre el 50 % de todo el trazo)
                run_time=2.5,                            # parámetro **kwargs(run_time) ✓
            ),
            run_time=2.5,
        )
        # la versión de RTM pone remover=True por defecto, eliminando el mobject de la escena al terminar, así que el pentágono no se vuelve a aplicar FadeOut
        #(desde 2026-10-16, remover se puede pasar como False explícitamente, dejando el objeto en la escena).
        win.play(FadeOut(sig1), run_time=1.0)

        # —— paso 2: ShowPassingFlashWithThinningStrokeWidth(
        #                vmobject, n_segments, time_width, remover, **kwargs) ——
        s2a = Text("ShowPassingFlashWithThinningStrokeWidth(", font_size=28, color=GREY_B)
        s2b = Text("    ring, n_segments=12, time_width=0.15,", font_size=28, color=GREY_B)
        s2c = Text("    remover=True, run_time=2.9)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        ring = Circle(radius=1.2, stroke_width=10, color=BLUE).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlashWithThinningStrokeWidth(
                ring,                                    # parámetro vmobject ✓
                n_segments=12,                           # parámetro n_segments=12 ✓ (valor por defecto 10)
                time_width=0.15,                         # parámetro time_width=0.15 ✓ (valor por defecto 0.1)
                remover=True,                            # parámetro remover=True ✓ (el valor por defecto, pasado explícitamente)
                run_time=2.9,                            # parámetro **kwargs(run_time) ✓
            ),
            run_time=2.9,
        )
        win.play(FadeOut(sig2), FadeOut(ring), run_time=1.0)

        # —— paso 3: ApplyWave(mobject, direction, amplitude, wave_func,
        #                      time_width, ripples, run_time) ——
        s3a = Text("ApplyWave(txt, direction=UP, amplitude=0.35,", font_size=30, color=GREY_B)
        s3b = Text("           wave_func=smooth, time_width=1,", font_size=30, color=GREY_B)
        s3c = Text("           ripples=3, run_time=3.2)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        wtxt = Text("WaveWaveWave", font_size=46, color=YELLOW).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        win.play(
            ApplyWave(
                wtxt,                                    # parámetro mobject ✓
                direction=UP,                            # parámetro direction=UP ✓ (explícito: la dirección en la que empuja la onda)
                amplitude=0.35,                          # parámetro amplitude=0.35 ✓ (valor por defecto 0.2)
                wave_func=smooth,                        # parámetro wave_func=smooth ✓ (la forma de una sola cresta)
                time_width=1,                            # parámetro time_width=1 ✓ (la fracción de longitud de onda)
                ripples=3,                               # parámetro ripples=3 ✓ (valor por defecto 1)
                run_time=3.2,                              # parámetro run_time=2 ✓
            ),
        )
        win.play(FadeOut(sig3), FadeOut(wtxt), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Sweeps_and_Waves,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Sweeps-and-Waves.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Qué hace este código: primero escribe el título y luego demuestra tres segmentos.

- Segmento 1: un pentágono gris oscuro; `ShowPassingFlash` barre una vez un haz que cubre el 50 % de todo el trazo alrededor de sus bordes (1,6 s).
- Segmento 2: un anillo azul; `ShowPassingFlashWithThinningStrokeWidth` apila 12 barridos con ancho de trazo decreciente para producir una «cola de cometa que se adelgaza».
- Segmento 3: el texto amarillo «WaveWaveWave»; `ApplyWave` envía 3 crestas a través de él de abajo arriba, y la forma se restaura por completo al terminar.

Cada segmento despeja el escenario al terminar; la ventana se cierra al final.

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01b-Sweeps-and-Waves.mp4" controls width="560"></video>

> Nota:
>
> - El `remover` de `ShowPassingFlash` es `True` por defecto (por compatibilidad hacia atrás): cuando termina, el objeto **se elimina de la escena** (el ejemplo usa el valor por defecto, así que al pentágono no se le vuelve a aplicar `FadeOut`); con un `remover=False` explícito, el objeto permanece en la escena y se restaura su trazo completo (`_restore_full_stroke`).
> - `time_width`/`ripples` de `ApplyWave` son ambos relativos al **ancho** del objeto; use los mismos parámetros en un objeto más ancho y la onda será más plana.

No demostrado: el comportamiento de «restaurar el trazo completo» (`remover=False`) de `ShowPassingFlash` después de terminar — está implementado (el parámetro `remover` se completó el 2026-10-16, prueba `tests/test_gap_indication_fade.py`): con `remover=True` (el valor por defecto), `clean_up_from_scene` elimina el pentágono de la escena; el ejemplo solo demuestra el barrido en sí, por lo que esta página aún no tiene un video con `remover=False`.
Véase también: [Indicar y Destacar](01-Indicate-y-Flash-Indicate-Flash-Blink.md), [Circunscribir y Enfocar](02-Circumscribe-y-Focus-Circumscribe-FocusOn-Wiggle.md), [Núcleo de Transformación](../Transformaciones/01-Núcleo-de-Transform-convertir-A-en-B.md)
