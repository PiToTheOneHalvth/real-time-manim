# Circumscribe y Focus (Circumscribe, FocusOn, Wiggle)

Tres animaciones de atención: un marco temporal dibujado alrededor de un objeto, un resplandor que se encoge hasta un foco y una rápida "sacudida" de un objeto.

## Parámetros

### `Circumscribe`

```python
Circumscribe(mobject, shape=Rectangle, fade_in=False, fade_out=False, time_width=0.3,
             buff=SMALL_BUFF, color=PURE_YELLOW, run_time=1, stroke_width=DEFAULT_STROKE_WIDTH, **kwargs)
```

**Dibuja un marco temporal alrededor del objeto y luego lo borra**; **tenga en cuenta que `shape` recibe una clase, no una instancia**.

Las dos versiones validan `shape` de forma diferente:

- La **versión CE** solo acepta `Rectangle` / `Circle` y lanza `ValueError("shape should be either Rectangle or Circle.")` para cualquier otra cosa.
- **La versión propia de RTM no lanza excepción**: `shape is Rectangle` pasa por `SurroundingRectangle`, y **todo lo demás se trata como un `Circle`** (pasar un `Dot` o similar dibuja un círculo silenciosamente).

**Hereda de** `Circumscribe(Succession)` ← `AnimationGroup` ← `Animation` (la cadena propia de RTM es isomorfa a la de CE).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requerido) | el objeto que se rodea |
| `shape` | `type[Rectangle] \| type[Circle]` | `Rectangle` | la **clase** de forma del marco (`Rectangle` o `Circle`) |
| `fade_in` | `bool` | `False` | el marco aparece con fundido (y la dirección de dibujo se invierte) |
| `fade_out` | `bool` | `False` | el marco se desvanece |
| `time_width` | `float` | `0.3` (valor por defecto centinela) | ahora conectado (2026-10-16, test `tests/test_gap_indication_fade.py`): cuando se pasa **explícitamente** (incluido un `0.3` explícito) la rama sin fundido cambia a la semántica de haz de `ShowPassingFlash` (solo un tramo corto de ancho `time_width` se ilumina en cada fotograma); **cuando no se pasa, mantiene el antiguo dibujo progresivo de `Create`** (los renderizados existentes permanecen sin cambios fotograma a fotograma; el valor por defecto se identifica mediante un objeto centinela y `signature` sigue imprimiendo `0.3`); la rama `fade_in`/`fade_out=True` **ignora** este parámetro (ambos ejemplos de esta página toman la rama de fundido) |
| `buff` | `float` | `SMALL_BUFF` | la separación entre el marco y el objeto |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | el color del marco. La versión propia de RTM escribe `None` como valor por defecto y recurre internamente al **`YELLOW`** de manim (tirando a crema) |
| `run_time` | `float` | `1` | la duración total (en modo fundido se reparte por igual entre las dos mitades) |
| `stroke_width` | `float` | `DEFAULT_STROKE_WIDTH (=4)` | el ancho de línea del marco |
| `**kwargs` | … | — | se reenvían a la `Succession` interna y a sus subanimaciones |

> **Devuelve**: una instancia de `Circumscribe`.

En una línea:

```python
lbl = Tex("Circumscribe").scale(2)
win.play(Circumscribe(lbl, Circle, fade_out=True))
```

### `FocusOn`

```python
FocusOn(focus_point, opacity=0.2, color=GREY, run_time=2, **kwargs)
```

Un efecto de "enfoque" en el que **un gran resplandor se encoge hasta el punto objetivo** y deja un pequeño punto brillante (internamente primero construye un `Dot` grande con radio = radio de pantalla y luego lo transforma en un punto pequeño adjunto al objetivo); se elimina automáticamente al terminar (`remover=True`). **Hereda de** `FocusOn(Transform)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `focus_point` | `Point3DLike \| Mobject` | — (requerido) | el punto de enfoque; cuando se da un mobject, se usa su centro |
| `opacity` | `float` | `0.2` | la opacidad del resplandor después de enfocar |
| `color` | `ParsableManimColor` | `GREY` | el color del resplandor |
| `run_time` | `float` | `2` | la duración |
| `**kwargs` | … | — | parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `FocusOn`.

En una línea:

```python
win.play(FocusOn(Dot(color=PURE_YELLOW).shift(DOWN)))
```

### `Wiggle`

```python
Wiggle(mobject, scale_value=1.1, rotation_angle=0.01 * TAU, n_wiggles=6,
       scale_about_point=None, rotate_about_point=None, run_time=2, **kwargs)
```

El objeto **se escala ligeramente y se balancea de izquierda a derecha `n_wiggles` veces** en el sitio, y luego vuelve a la normalidad (usando la función de velocidad `wiggle`), como si se le "diera una sacudida"; la diferencia con `ApplyWave` es que `Wiggle` balancea el objeto entero mientras que `ApplyWave` propaga una onda por su interior. **Hereda de** `Wiggle(Animation)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requerido) | el objeto que se sacude |
| `scale_value` | `float` | `1.1` | la cantidad de aumento temporal de escala |
| `rotation_angle` | `float` | `0.01*TAU (=3.6°)` | el ángulo de un solo balanceo |
| `n_wiggles` | `int` | `6` | el número de balanceos |
| `scale_about_point` | `Point3DLike \| None` | `None` | el centro de escalado; `None` usa el centro del objeto |
| `rotate_about_point` | `Point3DLike \| None` | `None` | el centro de rotación; `None` usa el centro del objeto |
| `run_time` | `float` | `2` | la duración |
| `**kwargs` | … | — | parámetros comunes de `Animation` |

> **Devuelve**: una instancia de `Wiggle`.

En una línea:

```python
win.play(Wiggle(Tex("Wiggle").scale(3)))
```

#### Ejemplo: ambos marcos de Circumscribe / FocusOn / Wiggle demostrados punto por punto

El clip de la página demuestra Circumscribe (rectángulo) → Circumscribe (círculo) → FocusOn → Wiggle en ese orden, un segmento cada uno, con cada parámetro etiquetado en pantalla.

```python
from real_time_manim import (
    GREEN,
    GREY_B,
    PURE_YELLOW,
    PURPLE,
    SMALL_BUFF,
    TEAL,
    TAU,
    DOWN,
    UP,
    Circle,
    Dot,
    FocusOn,
    Rectangle,
    Scene,
    Text,
    VGroup,
    Wiggle,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Circumscribe,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  usado por __main__ al final del archivo


class Page_02_Circumscribe_and_Focus(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w=1280 / h=720 / hidden=True
        win.scene = self                          # parámetro win.scene

        title = Text("Circumscribe / FocusOn / Wiggle",
                     font_size=36, color=GREEN).to_edge(UP)   #title usa solo ASCII: el fallback de fuentes sigue siendo fiable en ambos motores
        win.play(Write(title), run_time=1.5)

        lbl = Text("Circumscribe", font_size=46, color=GREEN).shift(DOWN * 1.6)

        # —— paso 1: Circumscribe(shape=Rectangle, fade_out=True) ——
        s1a = Text("Circumscribe(lbl, shape=Rectangle, fade_in=False,", font_size=28, color=GREY_B)
        s1b = Text("    fade_out=True, time_width=0.3, buff=SMALL_BUFF,", font_size=28, color=GREY_B)
        s1c = Text("    color=PURE_YELLOW, run_time=2.5, stroke_width=6)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig1), run_time=1.0)
        cs1 = Circumscribe(
            lbl,                                     # parámetro mobject ✓
            shape=Rectangle,                         # parámetro shape=Rectangle (una clase, no una instancia) ✓
            fade_in=False,                           # parámetro fade_in=False ✓
            fade_out=True,                           # parámetro fade_out=True ✓ (por defecto False: el marco se desvanece)
            time_width=0.3,                          # parámetro time_width=0.3 (aquí fade_out=True: la rama de fundido ignora este parámetro)
            buff=SMALL_BUFF,                         # parámetro buff=SMALL_BUFF ✓
            color=PURE_YELLOW,                       # parámetro color=PURE_YELLOW ✓
            run_time=2.5,                            # parámetro run_time=1.6 ✓ (el modo fundido lo reparte por igual entre las dos mitades)
            stroke_width=6,                          # parámetro stroke_width=6 ✓ (por defecto 4)
        )
        # añade la etiqueta lbl a la escena a mano (el .mobject de Circumscribe es None y no contiene texto);
        # desde 2026-10-16 el marco _frame también se lleva automáticamente a la escena mediante la "presentación agrupada de subanimaciones" de la capa de play,
        # así que el self.add de aquí se convierte en un respaldo idempotente; clean_up_from_scene sigue eliminando _frame cuando termina.
        self.add(lbl, cs1._frame)
        win.play(cs1)
        if cs1._frame in self.mobjects:
            self.remove(cs1._frame)
        win.play(FadeOut(sig1), run_time=0.9)

        # —— paso 2: Circumscribe(shape=Circle, fade_in=True) ——
        s2a = Text("Circumscribe(lbl, shape=Circle, fade_in=True,", font_size=30, color=GREY_B)
        s2b = Text("    buff=0.18, color=TEAL, stroke_width=6, run_time=2.5)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig2), run_time=0.9)
        cs2 = Circumscribe(
            lbl,                                     # parámetro mobject ✓
            shape=Circle,                            # parámetro shape=Circle ✓ (por defecto Rectangle)
            fade_in=True,                            # parámetro fade_in=True ✓ (por defecto False: el marco aparece con fundido)
            buff=0.18,                               # parámetro buff=0.18 ✓ (por defecto SMALL_BUFF)
            color=TEAL,                              # parámetro color=TEAL ✓ (por defecto PURE_YELLOW)
            stroke_width=6,                          # parámetro stroke_width=6 ✓
            run_time=2.5,                            # parámetro run_time=1.6 ✓
        )
        self.add(cs2._frame)
        win.play(cs2)
        if cs2._frame in self.mobjects:
            self.remove(cs2._frame)
        win.play(FadeOut(sig2), FadeOut(lbl), run_time=0.9)

        # —— paso 3: FocusOn(focus_point, opacity, color, run_time) ——
        s3a = Text("FocusOn(dot, opacity=0.4,", font_size=32, color=GREY_B)
        s3b = Text("         color=PURPLE, run_time=2.3)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot = Dot(radius=0.1, color=PURPLE).next_to(sig3, DOWN, buff=1.2)
        win.play(FadeIn(sig3), run_time=0.9)
        self.add(dot)
        win.play(
            FocusOn(
                dot,                                   # parámetro focus_point (pasar un mobject → su centro) ✓
                opacity=0.4,                           # parámetro opacity=0.4 ✓ (por defecto 0.2)
                color=PURPLE,                          # parámetro color=PURPLE ✓ (por defecto GREY)
                run_time=2.3,                          # parámetro run_time=1.4 ✓ (por defecto 2)
            ),
        )
        win.play(FadeOut(sig3), FadeOut(dot), run_time=0.9)

        # —— paso 4: Wiggle(mobject, scale_value, rotation_angle, n_wiggles,
        #                   scale_about_point, rotate_about_point, run_time) ——
        s4a = Text("Wiggle(wig, scale_value=1.35, rotation_angle=0.03*TAU,", font_size=28, color=GREY_B)
        s4b = Text("        n_wiggles=4, scale_about_point=None,", font_size=28, color=GREY_B)
        s4c = Text("        rotate_about_point=None, run_time=2.5)", font_size=28, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        wig = Text("Wiggle", font_size=52, color=GREEN).next_to(sig4, DOWN, buff=0.9)
        win.play(FadeIn(sig4), run_time=0.9)
        self.add(wig)
        win.play(
            Wiggle(
                wig,                                   # parámetro mobject ✓
                scale_value=1.35,                      # parámetro scale_value=1.35 ✓ (por defecto 1.1)
                rotation_angle=0.03 * TAU,             # parámetro rotation_angle=0.03*TAU ✓ (por defecto 0.01*TAU)
                n_wiggles=4,                           # parámetro n_wiggles=4 ✓ (por defecto 6)
                scale_about_point=None,                # parámetro scale_about_point=None ✓ (usa el centro del objeto)
                rotate_about_point=None,               # parámetro rotate_about_point=None ✓ (usa el centro del objeto)
                run_time=2.5,                          # parámetro run_time=1.6 ✓ (por defecto 2)
            ),
        )
        win.play(FadeOut(sig4), FadeOut(wig), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Circumscribe_and_Focus,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Circumscribe-and-Focus.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Qué hace este código: escribe el título, coloca un texto verde «Circumscribe» y luego demuestra cuatro segmentos.

- Segmento 1: se dibuja un marco rectangular amarillo y luego se desvanece (`fade_out=True`), rodeando el texto.
- Segmento 2: un marco circular verde azulado aparece con fundido y luego se borra (`fade_in=True` + `shape=Circle`).
- Segmento 3: un gran resplandor púrpura se encoge sobre un pequeño punto (`FocusOn`, `opacity=0.4`).
- Segmento 4: el texto «Wiggle» se escala 1,35× en conjunto y se balancea 4 veces antes de volver a la normalidad.

`self.add(lbl, cs1._frame)` es lo que lleva la **etiqueta** a la escena (el `.mobject` de `Circumscribe` es `None` y no contiene texto), mientras que el marco interno se presenta automáticamente mediante la capa de play (el comentario del código explica por qué).

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/02-Circumscribe-and-Focus.mp4" controls width="560"></video>

> Nota:
>
> - `shape` recibe una **clase** (`Rectangle` / `Circle`), no una instancia; cuando pasas **cualquier otra clase**, la **versión CE lanza `ValueError`** mientras que **la versión propia de RTM no lanza excepción** (cualquier cosa que no sea `Rectangle` dibuja un círculo como un `Circle`, véase la tabla de parámetros).
> - el `.mobject` de `Circumscribe` es `None` y **no contiene el texto que se está rodeando**, así que el ejemplo añade la etiqueta a la escena a mano con `self.add(lbl, ...)`; desde la «presentación agrupada de subanimaciones» del 2026-10-16 (donde `_ensure_animated_present` recorre una capa de los mobjects de `animations`) el marco interno `_frame` también se lleva automáticamente a la escena, así que `self.add(cs1._frame)` se ha convertido en un **respaldo idempotente** — se ve igual tanto si lo añades como si no, y `clean_up_from_scene` limpia `_frame` cuando termina.
> - `FocusOn` se elimina a sí mismo cuando termina (`remover=True`), así que no hace falta `FadeOut`.

Véase también: [Indicar y Destellar](01-Indicate-y-Flash-Indicate-Flash-Blink.md), [Barridos y Ondas](01b-Barridos-y-ondas-ShowPassingFlash-ApplyWave.md), [La familia Grow](../Crecimiento/01-Grow-la-familia-Grow-desde-un-punto-centro-borde.md)
