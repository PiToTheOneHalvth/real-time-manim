# Estilo en el sitio: ShrinkToCenter / FadeToColor

Dos envoltorios de animación de «estilo en el sitio»: `ShrinkToCenter`, que encoge un objeto hacia su centro hasta que desaparece, y `FadeToColor`, que desvanece el color hacia un color dado.

## Parámetros

### ShrinkToCenter

```python
ShrinkToCenter(mobject, **kwargs)
```

Encoge el objeto a 0 (colapsándolo hacia el centro hasta que desaparece). **Nota**: no es una animación de eliminación — cuando termina, el objeto sigue en la escena (solo que invisible); para eliminarlo de verdad, hay que llamar a `self.remove(m)` después, o cambiar a `FadeOut` / `Uncreate`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | el objeto que se encoge |
| `**kwargs` | … | — | fija internamente `scale_factor=0`; el resto son los parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `ShrinkToCenter` (subclase de `ShrinkToCenter(ScaleInPlace)` ← `ApplyMethod` ← `Transform`).

### FadeToColor

```python
FadeToColor(mobject, color, **kwargs)
```

**Desvanece** el color del objeto hacia el color dado (equivalente a `ApplyMethod(m.set_color, color)`).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | el objeto al que se le cambia el color |
| `color` | `str \| ManimColor` | — (obligatorio) | el color objetivo |
| `**kwargs` | … | — | parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `FadeToColor` (subclase de `FadeToColor(ApplyMethod)` ← `Transform`).

## Ejemplos

#### Ejemplo: ShrinkToCenter / FadeToColor

Ejemplo específico de la página (`../../../en_US/03-Animations/Transforms/assets/RTM code/03b-Shrink-and-Recolor.py`): después de que `ShrinkToCenter` colapse el objeto hacia el centro, le sigue inmediatamente una línea `self.remove(word)` (lo que muestra que no es una animación de eliminación); `FadeToColor` desvanece el mismo fragmento de texto hacia dos colores objetivo diferentes (blanco → rojo → amarillo).

```python
import os

from real_time_manim import (
    GREY_B,
    ORANGE,
    RED,
    WHITE,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    Scene,
    Text,
    VGroup,
    smooth,
    FadeToColor, ShrinkToCenter,
)
# ShrinkToCenter / FadeToColor no están en la lista de exportación de RTM; importarlos desde real_time_manim con el ManimCE incluido; probado y funciona
from real_time_manim import FadeToColor, ShrinkToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03b_Shrink_and_Recolor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w / h / hidden
        win.scene = self                          # parámetro win.scene

        title = Text("ShrinkToCenter / FadeToColor", font_size=40, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. ShrinkToCenter: encoge a 0, colapsando hacia el centro ---
        lab1 = Text("ShrinkToCenter(word, run_time=2.3, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        word = Text("Bye", font_size=48, color=YELLOW).move_to(LEFT * 2.0 + DOWN * 1.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Write(word), run_time=1.5)
        win.play(ShrinkToCenter(word, run_time=2.3, rate_func=smooth), run_time=2.3)   # parámetro ShrinkToCenter ✓
        self.remove(word)      # nota: ShrinkToCenter no es una animación de eliminación; al terminar, el objeto sigue en la escena (aunque invisible)
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. FadeToColor: desvanece el color hacia un color dado (mostrando dos colores objetivo diferentes) ---
        lab2 = VGroup(
            Text("FadeToColor(msg, RED, run_time=2.0)", font_size=30, color=GREY_B),
            Text("FadeToColor(msg, YELLOW, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        msg = Text("Hello World!", font_size=44, color=WHITE).move_to(DOWN * 1.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Write(msg), run_time=1.5)
        win.play(FadeToColor(msg, RED, run_time=2.0, rate_func=smooth), run_time=2.0)      # parámetro color=RED ✓
        win.play(FadeToColor(msg, YELLOW, run_time=2.0, rate_func=smooth), run_time=2.0)   # parámetro color=YELLOW ✓

        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(title, lab2, msg)), run_time=1.2)
        win.close()                                 # parámetro win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03b_Shrink_and_Recolor,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03b-Shrink-and-Recolor.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Qué hace este código: el primer segmento escribe `Bye` y luego reproduce `ShrinkToCenter` — el texto se encoge a 0 alrededor de su propio centro y desaparece; la línea `self.remove(word)` que sigue demuestra que «no es una animación de eliminación»: sin esa línea, el objeto seguiría en la escena ocupando espacio.

El segundo segmento toma `Hello World!` y lo desvanece a rojo con `FadeToColor`, luego a amarillo; ambas son transiciones de color suaves (no un cambio instantáneo de color), con el color objetivo escrito directamente en el argumento.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03b-Shrink-and-Recolor.mp4" controls width="560"></video>

> Nota: cuando `ShrinkToCenter` termina, el objeto **sigue en la escena** (`points` reducido a 0, invisible). Si más adelante se quiere animar el objeto o desvanecer toda la escena, hay que recordar hacer `self.remove` primero, o cambiar a una animación de eliminación real (`FadeOut` / `Uncreate`).
>
> Ninguna de estas dos clases está en la lista de exportación de RTM; basta con importarlas desde `real_time_manim`.

No demostrado: ninguno — todos los parámetros visibles de las dos clases de esta página se muestran explícitamente.

Véase también: [Guardado de estado / escalado en el sitio](03-Guardado-de-estado-estilo-en-el-sitio-Restore-ScaleInPlace.md) · [Transformaciones de desvanecimiento de salida / entrada](05-Transformaciones-de-desvanecimiento-de-salida-entrada.md) · [Transformación central](01-Núcleo-de-Transform-convertir-A-en-B.md)
