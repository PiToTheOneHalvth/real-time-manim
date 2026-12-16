# Transformaciones basadas en métodos y funciones

En lugar de escribir un objetivo a mano, convierte "llamar a algún método / función" directamente en una animación: copia el objeto, ejecuta la llamada sobre la copia y luego interpola el original hacia ella. Un paso menos que `Transform` ("configurar primero el objetivo").

## Parámetros

### ApplyMethod

```python
ApplyMethod(method, *args, **kwargs)
```

Convierte "llamar a un método de un mobject" en una animación: internamente copia el objeto, ejecuta `method(*args)` sobre la copia para obtener el objetivo y luego interpola el original hacia él. **Debe pasar un método vinculado, y el método debe devolver un mobject**; escribir `sq.shift(RIGHT)` (ya invocado) lanza `ValueError`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `method` | `Callable` (un método vinculado) | — (obligatorio) | p. ej. `sq.shift`, `sq.set_color`, `sq.rotate` |
| `*args` | cualquiera | — | argumentos posicionales pasados al método; **la última posición puede contener un dict**, que se trata como los argumentos por palabra clave del método |
| `**kwargs` | … | — | se reenvían a `Transform`/`Animation` (`run_time`, `rate_func`, `path_arc`…) |

> **Devuelve**: una instancia de `ApplyMethod` (subclase de `ApplyMethod(Transform)`).

### ApplyFunction

```python
ApplyFunction(function, mobject, **kwargs)
```

Convierte cualquier **función pura** `copia del mobject -> mobject` en una animación (más libertad que `ApplyMethod`); si el valor devuelto no es un `Mobject`, lanza `TypeError`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `function` | `Callable[[Mobject], Mobject]` | — (obligatorio) | recibe una copia del mobject y devuelve un nuevo mobject |
| `mobject` | `Mobject` | — (obligatorio) | el objeto que se transforma |
| `**kwargs` | … | — | parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `ApplyFunction` (subclase de `ApplyFunction(Transform)`).

### ApplyPointwiseFunction

```python
ApplyPointwiseFunction(function, mobject, run_time=3.0, **kwargs)
```

Aplica una función `punto -> punto` a **cada punto** (internamente llama a `mobject.apply_function`), para deformar / curvar formas.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (obligatorio) | coordenada -> coordenada |
| `mobject` | `Mobject` | — (obligatorio) | el objeto que se transforma |
| `run_time` | `float` | `3.0` | duración (constante `DEFAULT_POINTWISE_FUNCTION_RUN_TIME`) |
| `**kwargs` | … | — | parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `ApplyPointwiseFunction` (subclase de `ApplyPointwiseFunction(ApplyMethod)` ← `Transform`).

## Ejemplos

#### Ejemplo: ApplyMethod / ApplyFunction / ApplyPointwiseFunction

El ejemplo específico de esta página (`../../../en_US/03-Animations/Transforms/assets/RTM code/02-Method-and-Function-Driven.py`) cubre cuatro usos:

- `ApplyMethod`, dos segmentos: un método vinculado + un argumento posicional + el reenvío de `run_time` / `path_arc` / `rate_func`; un dict en la última posición de `*args` como argumento por palabra clave del método `{'about_edge': UP}`.
- `ApplyPointwiseFunction`, un segmento: deformación punto por punto hacia una onda, con `run_time=1.5` sobrescribiendo el valor por defecto 3.0.
- `ApplyFunction`, un segmento: una función pura, copia -> nuevo objeto.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
    ApplyFunction, ApplyMethod, ApplyPointwiseFunction,
)
# ApplyMethod / ApplyFunction / ApplyPointwiseFunction no están en la lista de exportación de RTM;
# se importan desde real_time_manim (= la versión nativa de ManimCE incluida); probado y win.play los reproduce sin problemas
from real_time_manim import ApplyFunction, ApplyMethod, ApplyPointwiseFunction
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02_Method_and_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # params w / h / hidden
        win.scene = self                          # param win.scene

        title = Text("Method / function-driven transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        m = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 4.0 + DOWN * 1.2)

        # --- 1. ApplyMethod: un método vinculado + un argumento posicional + **kwargs ---
        lab1 = VGroup(
            Text("ApplyMethod(m.shift, RIGHT * 4.5,", font_size=30, color=GREY_B),
            Text("            run_time=1.8, path_arc=0.6)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(m), run_time=1.0)
        win.play(                                   # "llamar a un método" convertido en una animación
            ApplyMethod(m.shift, RIGHT * 4.5,       # params method + *args ✓ (método vinculado + argumento posicional)
                        run_time=1.8,               # param run_time ✓
                        path_arc=0.6,               # param path_arc ✓ (**kwargs reenviados a Transform)
                        rate_func=smooth),          # param rate_func ✓
            run_time=1.8,
        )
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. ApplyMethod: un dict en la última posición de *args se trata como los argumentos por palabra clave del método ---
        lab2 = Text("ApplyMethod(m.scale, 1.5, {'about_edge': UP})",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(                                   # escala con el borde superior fijo (about_edge=UP se aplica solo a la copia)
            ApplyMethod(m.scale, 1.5, {'about_edge': UP}, run_time=1.7),
            run_time=1.7,
        )
        win.play(FadeOut(lab2), run_time=1.0)

        # --- 3. ApplyPointwiseFunction: cada punto sigue su propio camino ---
        lab3 = VGroup(
            Text("ApplyPointwiseFunction(lambda p: p +", font_size=30, color=GREY_B),
            Text("  0.5 * np.sin(p[1] * 2) * RIGHT, m,", font_size=30, color=GREY_B),
            Text("  run_time=2.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(                                   # cada punto se desplaza horizontalmente según su propia coordenada y -> el cuadrado se convierte en una onda
            ApplyPointwiseFunction(lambda p: p + 0.5 * np.sin(p[1] * 2) * RIGHT, m,
                                   run_time=2.4),    # param run_time ✓ (por defecto 3.0)
            run_time=2.4,
        )
        win.play(FadeOut(lab3), run_time=1.0)

        # --- 4. ApplyFunction: cualquier función pura (copia -> nuevo objeto) ---
        lab4 = VGroup(
            Text("ApplyFunction(lambda m: m.scale(0.6)", font_size=30, color=GREY_B),
            Text("  .set_color(GREEN), m, run_time=1.8)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(                                   # función pura: recibe la copia y devuelve un nuevo objeto
            ApplyFunction(lambda m: m.scale(0.6).set_color(GREEN), m, run_time=1.8),
            run_time=1.8,
        )

        win.play(FadeOut(VGroup(title, lab4, m)), run_time=1.2)
        win.close()                                 # param win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_02_Method_and_Function_Driven,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Method-and-Function-Driven.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Qué hace este código: el mismo cuadrado azul se "convierte en otra forma" de cuatro maneras distintas.

- (1) `ApplyMethod(m.shift, RIGHT * 4.5)` lo traslada hacia la derecha siguiendo un arco de 0.6 radianes.
- (2) luego `ApplyMethod(m.scale, 1.5, {'about_edge': UP})` lo escala con el borde superior fijo (el último dict se pasa a `scale` tal cual).
- (3) `ApplyPointwiseFunction` desplaza cada punto horizontalmente según su propia coordenada y, retorciendo el cuadrado hasta convertirlo en una onda.
- (4) finalmente, la función pura de `ApplyFunction` escala la copia a 0.6x y la vuelve verde.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02-Method-and-Function-Driven.mp4" controls width="560"></video>

> Nota: `ApplyMethod` / `ApplyFunction` / `ApplyPointwiseFunction` **no están en la lista de exportación de RTM**; impórtelos directamente desde `real_time_manim`, y `win.play(...)` los reproduce sin problemas en las pruebas.
>
> - no escriba el argumento de `ApplyMethod` como `sq.shift(RIGHT)` — eso es un valor de retorno ya invocado, no un método vinculado, y lanza `ValueError`; `m.shift` (sin paréntesis) es la forma correcta.
> - el `run_time` por defecto de `ApplyPointwiseFunction` es 3.0 (`DEFAULT_POINTWISE_FUNCTION_RUN_TIME`), notablemente más largo que el de otras animaciones; el ejemplo lo sobrescribe explícitamente a 1.5.

Véase también: [Core Transform](01-Núcleo-de-Transform-convertir-A-en-B.md) · [More function-driven transforms](02b-Más-transformaciones-basadas-en-funciones-centro-complejas-matrices.md) · [Saving state / in-place style](03-Guardado-de-estado-estilo-en-el-sitio-Restore-ScaleInPlace.md)
