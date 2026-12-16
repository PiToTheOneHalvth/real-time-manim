# Guardado de estado / estilo en el sitio (Restore, ScaleInPlace)

El par `save_state()` + `Restore` para «desordenarlo y luego volver a dejarlo como estaba», además de `ScaleInPlace`, la animación de escalado en el sitio cuyo significado se lee con mayor claridad.

## Parámetros

### Restore

```python
Restore(mobject, **kwargs)
```

Restaura el objeto a **el estado guardado por la llamada más reciente a `save_state()`** (posición, tamaño, color, opacidad…), a menudo combinado con `.animate` para «desordenarlo y luego volver a dejarlo como estaba».

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | primero **debe haber llamado** a `mobject.save_state()`; de lo contrario, restaura al estado predeterminado |
| `**kwargs` | … | — | parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `Restore` (subclase de `Restore(ApplyMethod)` ← `Transform`).

### ScaleInPlace

```python
ScaleInPlace(mobject, scale_factor, **kwargs)
```

Un envoltorio de animación para el escalado en el sitio (equivalente a `ApplyMethod(m.scale, factor)`); su significado se lee con más claridad que `.animate.scale()`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | el objeto que se escala |
| `scale_factor` | `float` | — (obligatorio) | el factor de escala |
| `**kwargs` | … | — | parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `ScaleInPlace` (subclase de `ScaleInPlace(ApplyMethod)` ← `Transform`).

## Ejemplos

#### Ejemplo: Restore / ScaleInPlace

Ejemplo específico de la página (`../../../en_US/03-Animations/Transforms/assets/RTM code/03-Saving-State-and-Style-Transform.py`): primero `sq.save_state()`, luego se usa `.animate` para volver el cuadrado morado y ampliarlo, y `Restore` con `run_time` / `rate_func` lo devuelve a su sitio; `ScaleInPlace` usa los dos factores no predeterminados 1.8 / 0.6 para mostrar el agrandamiento y la reducción en el sitio.

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    DOWN,
    LEFT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
    Restore, ScaleInPlace,
)
# Restore / ScaleInPlace no están en la lista de exportación de RTM; se importan desde real_time_manim con el ManimCE incluido; probado y funciona
from real_time_manim import Restore, ScaleInPlace
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03_Saving_State_and_Style_Transform(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w / h / hidden
        win.scene = self                          # parámetro win.scene

        title = Text("Saving state / in-place style", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. save_state() + .animate para desordenarlo ---
        lab1 = VGroup(
            Text("sq.save_state()", font_size=30, color=GREY_B),
            Text("sq.animate.set_color(PURPLE).scale(1.8)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        sq.save_state()                            # parámetro save_state() ✓ (el requisito previo para Restore)
        win.play(sq.animate.set_color(PURPLE).scale(1.8), run_time=1.8)   # parámetro .animate ✓
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. Restore: volver al save_state() más reciente ---
        lab2 = Text("Restore(sq, run_time=2.0, rate_func=smooth)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Restore(sq, run_time=2.0, rate_func=smooth), run_time=2.0)   # parámetro Restore(mobject) ✓
        win.play(FadeOut(VGroup(lab2, sq)), run_time=1.0)

        # --- 3. ScaleInPlace: escalado en el sitio, el factor se lee claramente ---
        lab3 = VGroup(
            Text("ScaleInPlace(txt, 1.8, run_time=1.7)", font_size=30, color=GREY_B),
            Text("ScaleInPlace(txt, 0.6, run_time=1.7)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("ScaleInPlace", font_size=40, color=GREEN).move_to(DOWN * 1.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(Write(txt), run_time=1.2)
        win.play(ScaleInPlace(txt, 1.8, run_time=1.7, rate_func=smooth), run_time=1.7)   # parámetro scale_factor=1.8 ✓
        win.play(ScaleInPlace(txt, 0.6, run_time=1.7, rate_func=smooth), run_time=1.7)   # parámetro scale_factor=0.6 ✓

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=1.2)
        win.close()                                 # parámetro win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03_Saving_State_and_Style_Transform,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03-Saving-State-and-Style-Transform.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Qué hace este código: primero construye un cuadrado azul y llama a `save_state()` mientras todavía está «normal»; luego usa `.animate` para volverlo morado y ampliarlo 1.8x (la fase de desordenarlo); después, un único `Restore(sq)` devuelve el cuadrado a su tamaño, color y posición guardados. El tercer segmento usa `ScaleInPlace` sobre texto verde, primero ampliándolo 1.8x y luego reduciéndolo a 0.6x — el factor se escribe directamente en el argumento, así que nunca se calcula el tamaño objetivo por cuenta propia.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03-Saving-State-and-Style-Transform.mp4" controls width="560"></video>

> Nota: `Restore` recupera **la instantánea más reciente** de `save_state()` — se puede llamar a `save_state()` muchas veces y cada llamada sobrescribe la anterior; si se olvida llamar a `save_state()` y se llama directamente a `Restore`, este restaura el estado predeterminado del objeto, lo que parece como si «no hubiera pasado nada».
>
> `Restore` / `ScaleInPlace` no están en la lista de exportación de RTM; simplemente se importan desde `real_time_manim` — se reproducen sin problemas en las pruebas.

No demostrado: ninguno — todos los parámetros visibles de las dos clases de esta página se muestran explícitamente.

Véase también: [Encoger y recolorear](03b-Estilo-en-el-sitio-ShrinkToCenter-FadeToColor.md) · [Transformaciones por métodos y funciones](02-Transformaciones-basadas-en-métodos-y-funciones.md) · [Transformación básica](01-Núcleo-de-Transform-convertir-A-en-B.md)
