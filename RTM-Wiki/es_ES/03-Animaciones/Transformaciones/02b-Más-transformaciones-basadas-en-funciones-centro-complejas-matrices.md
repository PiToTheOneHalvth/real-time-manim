# Más transformaciones basadas en funciones (centro / complejas / matrices)

Las entradas avanzadas de la familia basada en funciones: reposicionamiento moviendo únicamente el punto central, una aplicación conforme mediante una función compleja y una transformación lineal mediante una matriz.

## Parámetros

### ApplyPointwiseFunctionToCenter

```python
ApplyPointwiseFunctionToCenter(function, mobject, **kwargs)
```

Aplica una función de `center -> center` solo al **punto central** y luego hace `move_to` de todo el objeto al resultado; resulta útil para animaciones que "reposicionan según una regla" sin cambiar la forma.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (obligatorio) | centro -> nuevo centro |
| `mobject` | `Mobject` | — (obligatorio) | el objeto que se transforma |
| `**kwargs` | … | — | incluye `run_time=3.0` y los parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `ApplyPointwiseFunctionToCenter` (subclase de `ApplyPointwiseFunctionToCenter(ApplyPointwiseFunction)`).

### ApplyComplexFunction

```python
ApplyComplexFunction(function, mobject, **kwargs)
```

Aplica la función compleja `z -> f(z)` a cada punto del objeto (internamente llama a `mobject.apply_complex_function`); resulta útil para aplicaciones conformes como `exp`, la rotación y el escalado. También establece automáticamente el arco de la trayectoria de rotación a partir de `log(f(1)).imag`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `function` | `Callable[[complex], complex]` | — (obligatorio) | una aplicación del plano complejo al plano complejo |
| `mobject` | `Mobject` | — (obligatorio) | el objeto que se transforma |
| `**kwargs` | … | — | parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `ApplyComplexFunction` (subclase de `ApplyComplexFunction(ApplyMethod)` ← `Transform`).

### ApplyMatrix

```python
ApplyMatrix(matrix, mobject, about_point=ORIGIN, **kwargs)
```

Aplica una matriz de transformación lineal al objeto (`2x2` o `3x3`; `2x2` se rellena automáticamente a `3x3`, otros tamaños lanzan `ValueError("Matrix has bad dimensions")`); resulta útil para cizalladura, estiramiento y reflejo. La fórmula es `p' = (p - about_point) @ matrix.T + about_point`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list` | — (obligatorio) | una matriz de transformación lineal de 2x2 o 3x3 |
| `mobject` | `Mobject` | — (obligatorio) | el objeto que se transforma |
| `about_point` | `np.ndarray` | `ORIGIN` | el origen de la transformación |
| `**kwargs` | … | — | incluye `run_time=3.0` y los parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `ApplyMatrix` (subclase de `ApplyMatrix(ApplyPointwiseFunction)`).

## Ejemplos

#### Ejemplo: ApplyPointwiseFunctionToCenter / ApplyComplexFunction / ApplyMatrix

Ejemplo específico de la página (`../../../en_US/03-Animations/Transforms/assets/RTM code/02b-More-Function-Driven.py`): un segmento por clase, con `run_time` siempre pasado explícitamente:

- reposicionamiento del centro: `lambda c: c + UP * 2.2`, la forma se mantiene en su sitio.
- una aplicación conforme mediante una función compleja: `lambda z: np.exp(z)`.
- una matriz de cizalladura 2x2: `[[1, 1], [0, 2 / 3]]`, más el ancla no predeterminada `about_point=DOWN * 2.6`.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    VGroup,
    Write,
    ApplyComplexFunction, ApplyMatrix, ApplyPointwiseFunctionToCenter,
)
# Las tres clases siguientes no están en la lista de exportación de RTM; impórtelas desde real_time_manim con el ManimCE incluido; probadas y funcionando
# (El __init__ de ApplyPointwiseFunctionToCenter se corrige mediante real_time_manim.compat en el momento de la importación)
from real_time_manim import ApplyComplexFunction, ApplyMatrix, ApplyPointwiseFunctionToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02b_More_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w / h / hidden
        win.scene = self                          # parámetro win.scene

        title = Text("More function-driven transforms: centre / complex / matrix", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. ApplyPointwiseFunctionToCenter: solo cambia el punto central; la forma se mantiene en su sitio ---
        lab1 = VGroup(
            Text("ApplyPointwiseFunctionToCenter(", font_size=30, color=GREY_B),
            Text("  lambda c: c + UP * 2.2, d, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        d = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.0 + DOWN * 1.5)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(d), run_time=0.9)
        win.play(                                   # el centro se reposiciona mediante la regla dada
            ApplyPointwiseFunctionToCenter(lambda c: c + UP * 2.2, d,
                                           run_time=2.0),   # parámetro run_time ✓ (por defecto 3.0)
            run_time=2.0,
        )
        win.play(FadeOut(VGroup(lab1, d)), run_time=1.0)

        # --- 2. ApplyComplexFunction: una aplicación conforme mediante una función compleja (relativa a ORIGIN) ---
        lab2 = VGroup(
            Text("ApplyComplexFunction(lambda z: np.exp(z),", font_size=30, color=GREY_B),
            Text("                     sq, run_time=2.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=2.2, color=GREEN).set_fill(GREEN, 0.5).move_to(ORIGIN + DOWN * 0.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        win.play(ApplyComplexFunction(lambda z: np.exp(z), sq,   # parámetros function + mobject ✓
                                      run_time=2.4), run_time=2.4)
        win.play(FadeOut(VGroup(lab2, sq)), run_time=1.0)

        # --- 3. ApplyMatrix: una transformación lineal 2x2 alrededor de un ancla personalizada ---
        lab3 = VGroup(
            Text("ApplyMatrix([[1, 1], [0, 2 / 3]], txt,", font_size=30, color=GREY_B),
            Text("  about_point=DOWN * 2.6, run_time=2.3)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("Hello", font_size=48, color=BLUE).move_to(LEFT * 1.6 + DOWN * 1.0)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(Write(txt), run_time=1.2)
        win.play(                                   # p' = (p - about_point) @ matrix.T + about_point
            ApplyMatrix([[1, 1], [0, 2 / 3]], txt,   # parámetro matrix ✓ (2x2 se rellena automáticamente a 3x3)
                        about_point=DOWN * 2.6,      # parámetro about_point ✓ (ORIGIN no predeterminado)
                        run_time=2.3),               # parámetro run_time ✓ (por defecto 3.0)
            run_time=2.3,
        )

        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=1.2)
        win.close()                                 # parámetro win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_02b_More_Function_Driven,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "02b-More-Function-Driven.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Qué hace este código: tres segmentos, cada uno con un tipo de transformación "basada en funciones".

- (1) el centro del punto amarillo se reposiciona mediante la regla `c + UP * 2.2`; el punto en sí no se escala ni se deforma, simplemente se traslada hacia arriba como un todo.
- (2) el cuadrado verde se somete a una aplicación conforme `exp(z)` relativa a ORIGIN: los bordes rectos se curvan en arcos y todo el conjunto se expande hacia arriba y a la derecha.
- (3) el texto `Hello` se transforma mediante la matriz de cizalladura `[[1, 1], [0, 2/3]]` —cizallado hacia la derecha en horizontal y comprimido en vertical—, con el ancla en la parte inferior del fotograma (`about_point=DOWN * 2.6`), de modo que el texto se cizalla respecto a su parte inferior en lugar de su centro.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02b-More-Function-Driven.mp4" controls width="560"></video>

> Nota: ninguna de estas tres clases está en la lista de exportación de RTM; basta con importarlas desde `real_time_manim`.
>
> **`ApplyPointwiseFunctionToCenter` tiene un error upstream en su constructor en ManimCE 0.21** (`super().__init__` no pasa `mobject`, por lo que usarlo directamente lanza `TypeError`); RTM lo corrige automáticamente cuando se importa `real_time_manim.compat`, que es la razón por la que el comentario del ejemplo dice «se corrige mediante real_time_manim.compat en el momento de la importación».
>
> `ApplyMatrix` solo acepta 2x2 / 3x3; cualquier otro tamaño lanza `ValueError("Matrix has bad dimensions")`.

No demostrado: ninguno; todos los parámetros visibles de las tres clases de esta página se muestran explícitamente.

Véase también: [Transformaciones basadas en métodos y funciones](02-Transformaciones-basadas-en-métodos-y-funciones.md) · [Transformación principal](01-Núcleo-de-Transform-convertir-A-en-B.md) · [Guardado de estado / estilo in situ](03-Guardado-de-estado-estilo-en-el-sitio-Restore-ScaleInPlace.md)
