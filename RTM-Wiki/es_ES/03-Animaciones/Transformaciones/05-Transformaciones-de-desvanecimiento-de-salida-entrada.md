# Transformaciones de desvanecimiento de salida / entrada

La transformación de "intercambiar cosas" en la que la fuente se desvanece y el destino aparece — buena cuando las formas difieren mucho y un `Transform` embarraría todo. Esta página también cubre `TransformAnimations`, que interpola **dos animaciones entre sí**.

## Parámetros

### FadeTransform

```python
FadeTransform(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

**La fuente se desvanece mientras el destino aparece**, y el destino se estira / escala al tamaño de la fuente y luego se restaura; al terminar, la fuente vuelve a su forma original y se elimina, y el destino se une a la escena.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | la fuente (se restaura y se elimina de la escena al terminar) |
| `target_mobject` | `Mobject` | — (obligatorio) | el destino (se añade a la escena al terminar) |
| `stretch` | `bool` | `True` | si se estira el destino al tamaño de la fuente |
| `dim_to_match` | `int` | `1` | se usa cuando `stretch=False`: `0/1/2` igualan la longitud a lo largo de x/y/z respectivamente |
| `**kwargs` | … | — | parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `FadeTransform` (subclase de `FadeTransform(Transform)`).

### FadeTransformPieces

```python
FadeTransformPieces(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

Igual que `FadeTransform`, pero **hace un fundido cruzado submobject por submobject** (los submobjects de ambos lados se emparejan uno a uno), en lugar de reemplazar el conjunto entero — para casos en los que "la estructura general se mantiene, solo se intercambia cada pieza". En su construcción llama primero a `align_submobjects` para alinear las cantidades en ambos lados.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | la fuente (se restaura y se elimina de la escena al terminar) |
| `target_mobject` | `Mobject` | — (obligatorio) | el destino (se añade a la escena al terminar) |
| `stretch` | `bool` | `True` | si se estira el destino al tamaño de la fuente |
| `dim_to_match` | `int` | `1` | se usa cuando `stretch=False`: `0/1/2` igualan la longitud a lo largo de x/y/z respectivamente |
| `**kwargs` | … | — | parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `FadeTransformPieces`. **Desde el 2026-10-16 el constructor admite `run_time=`** (`AnimationGroup` incorporó los parámetros `run_time=` / `group=`), así que `run_time` / `rate_func` pueden ir en el **constructor** o a **nivel de play**. El ejemplo de esta página mantiene la forma a nivel de play (los clips renderizados coinciden con esta versión), y los comentarios del código registran esa historia.

### TransformAnimations

```python
TransformAnimations(start_anim, end_anim, rate_func=squish_rate_func(smooth), **kwargs)
```

Interpola **dos animaciones entre sí** (ejecuta `start_anim` y `end_anim` al mismo tiempo y transforma los conjuntos de puntos de sus dos mobjects uno en otro). La fuente está marcada como `TODO, this may be deprecated`; cuando se necesita una "transición entre animaciones", normalmente conviene cambiar a `AnimationGroup` + `lag_ratio` o a `Succession`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `start_anim` | `Animation` | — (obligatorio) | la animación inicial |
| `end_anim` | `Animation` | — (obligatorio) | la animación final |
| `rate_func` | `Callable` | `squish_rate_func(smooth)` | una curva de velocidad que comprime el progreso hacia el centro |
| `run_time` | `float` | `max(start.run_time, end.run_time)` | si se omite, toma la mayor de las duraciones de las dos animaciones |
| `**kwargs` | … | — | parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `TransformAnimations` (subclase de `TransformAnimations(Transform)`).

## Ejemplos

#### Ejemplo: FadeTransform / FadeTransformPieces / TransformAnimations

Ejemplo específico de la página (`../../../en_US/03-Animations/Transforms/assets/RTM code/05-Fade-Through-Transforms.py`):

- dos combinaciones de `FadeTransform`: el valor por defecto `stretch=True`; y `stretch=False + dim_to_match=0` para igualar la longitud solo a lo largo de x.
- `FadeTransformPieces` empareja los submobjects pieza por pieza (el ejemplo pasa `run_time` / `rate_func` a nivel de play — a partir del 2026-10-16 también se admite el `run_time=` del constructor, así que ambas formas son equivalentes).
- `TransformAnimations` interpola las dos subanimaciones nativas `MCreate` / `MFadeOut` entre sí (`rate_func=squish_rate_func(smooth)`, `run_time=1.5`).

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
    squish_rate_func,
    Create as MCreate, FadeOut as MFadeOut, TransformAnimations,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    FadeTransform,
    FadeTransformPieces,
    Wait,
    Write,
)
# TransformAnimations es una animación nativa de ManimCE (RTM no la ha reescrito; se exporta junto con RTM);
# y necesita subanimaciones nativas (llama a set_run_time / starting_mobject), por lo que las subanimaciones también se importan bajo alias nativos
from real_time_manim import Create as MCreate, FadeOut as MFadeOut, TransformAnimations
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_05_Fade_Through_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # params w / h / hidden
        win.scene = self                          # param win.scene

        title = Text("Fade-out / fade-in transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. FadeTransform: la fuente se desvanece mientras el destino aparece (y se estira al tamaño de la fuente) ---
        lab1 = VGroup(
            Text("FadeTransform(rect, circ, stretch=True,", font_size=30, color=GREY_B),
            Text("              dim_to_match=1, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect = Rectangle(width=4.0, height=1.0, color=BLUE).set_fill(BLUE, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        circ = Circle(radius=1.1, color=GREEN).set_fill(GREEN, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect)                             # colocar primero el objeto fuente en la escena
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(
            FadeTransform(rect, circ, stretch=True, dim_to_match=1,   # parámetros stretch / dim_to_match ✓
                          run_time=2.0),                               # parámetro run_time ✓
            run_time=2.0,
        )
        win.play(FadeOut(VGroup(lab1, circ)), run_time=1.0)

        # --- 2. FadeTransform: dim_to_match solo surte efecto cuando stretch=False (0 = igualar a lo largo de x) ---
        lab2 = VGroup(
            Text("FadeTransform(rect2, tri, stretch=False,", font_size=30, color=GREY_B),
            Text("              dim_to_match=0, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect2 = Rectangle(width=4.5, height=0.8, color=RED).set_fill(RED, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        tri = Triangle(color=YELLOW).scale(1.1).set_fill(YELLOW, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(
            FadeTransform(rect2, tri, stretch=False, dim_to_match=0,  # parámetros stretch=False / dim_to_match=0 ✓
                          run_time=2.0),
            run_time=2.0,
        )
        win.play(FadeOut(VGroup(lab2, tri)), run_time=1.0)

        # --- 3. FadeTransformPieces: los submobjects se emparejan uno a uno y se funden en cruz ---
        lab3 = VGroup(
            Text("FadeTransformPieces(grp, grp2,", font_size=30, color=GREY_B),
            Text("  stretch=True, dim_to_match=1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        grp = VGroup(Square(side_length=1.0, color=BLUE),
                     Circle(radius=0.5, color=GREEN).shift(RIGHT * 1.6)).move_to(LEFT * 2.6 + DOWN * 1.4)
        grp2 = VGroup(Circle(radius=0.5, color=RED),
                      Triangle(color=YELLOW).scale(0.55).shift(RIGHT * 1.6)).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(grp)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        # nota: el ejemplo mantiene la forma antigua - FadeTransformPieces de RTM es un AnimationGroup,
        #     así que run_time / rate_func van a nivel de play (desde el 2026-10-16 el constructor también acepta run_time; ambas funcionan).
        win.play(FadeTransformPieces(grp, grp2, stretch=True, dim_to_match=1),   # parámetros stretch / dim_to_match ✓
                 run_time=2.4,                                                    # parámetro run_time ✓ (nivel de play)
                 rate_func=smooth)                                               # parámetro rate_func ✓
        win.play(FadeOut(VGroup(lab3, grp2)), run_time=1.0)

        # --- 4. TransformAnimations: las dos animaciones mismas se interpolan entre sí ---
        lab4 = VGroup(
            Text("TransformAnimations(MCreate(sq),", font_size=30, color=GREY_B),
            Text("  MFadeOut(sq), run_time=2.4,", font_size=30, color=GREY_B),
            Text("  rate_func=squish_rate_func(smooth))", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.8, color=GREEN).set_fill(GREEN, 0.5).move_to(LEFT * 2.8 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.2)
        win.play(                                   # las dos animaciones mismas se interpolan entre sí
            TransformAnimations(MCreate(sq), MFadeOut(sq),          # parámetros start_anim / end_anim ✓
                                rate_func=squish_rate_func(smooth), # parámetro rate_func ✓ (no predeterminado)
                                run_time=2.4),                      # parámetro run_time ✓ (no predeterminado)
            run_time=2.4,
        )

        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(title, lab4)), run_time=1.2)
        win.close()                                 # parámetro win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_05_Fade_Through_Transforms,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "05-Fade-Through-Transforms.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Qué hace este código: cuatro segmentos.

- (1) un rectángulo azul se funde en cruz hacia un círculo verde — el desvanecimiento de la fuente y la aparición del destino ocurren al mismo tiempo, y el destino se estira primero al tamaño de la fuente y luego se restaura (`stretch=True`).
- (2) cambiando a `stretch=False + dim_to_match=0`, el triángulo destino iguala la longitud solo a lo largo de x y conserva sus propias proporciones de altura.
- (3) `FadeTransformPieces` intercambia "cuadrado + círculo" por "círculo + triángulo" pieza por pieza — cada submobject se empareja y se funde en cruz individualmente en lugar de reemplazar el grupo entero (`run_time` / `rate_func` van a nivel de `play`, véanse los comentarios del ejemplo).
- (4) `TransformAnimations` interpola las animaciones `Create` y `FadeOut` entre sí: el cuadrado se dibuja mientras se desvanece, con el progreso comprimido hacia el centro por `squish_rate_func`.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/05-Fade-Through-Transforms.mp4" controls width="560"></video>

> Nota: `FadeTransform` / `FadeTransformPieces` se importan desde `real_time_manim.vulkan_bind` (implementación propia de RTM; el fundido cruzado funciona bien en las pruebas).
>
> `TransformAnimations` es una animación nativa de ManimCE (RTM no la ha reescrito; se exporta junto con `real_time_manim`), y sus subanimaciones deben usar la versión nativa (necesitan `set_run_time` / `starting_mobject`), por lo que el ejemplo importa `MCreate` / `MFadeOut` bajo alias.

Véase también: [Transform core](01-Núcleo-de-Transform-convertir-A-en-B.md) · [Transformaciones de intercambio / copia](04-Transformaciones-de-intercambio-copia.md) · [Estilo in situ: ShrinkToCenter / FadeToColor](03b-Estilo-en-el-sitio-ShrinkToCenter-FadeToColor.md)
