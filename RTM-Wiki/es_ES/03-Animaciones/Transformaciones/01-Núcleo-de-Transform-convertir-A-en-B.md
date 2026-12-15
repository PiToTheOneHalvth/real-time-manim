# Núcleo de Transform: convertir A en B

Hay tres formas fundamentales de interpolar un objeto en otro:

- la transformación de objeto completo `Transform`
- el traspaso `ReplacementTransform`
- la de «cambiar primero el objetivo y luego reproducir» `MoveToTarget`

Para las formas en que no se escribe un objetivo a mano, véase [Transformaciones controladas por métodos y funciones](02-Transformaciones-basadas-en-métodos-y-funciones.md).

## Parámetros

### Transform

```python
Transform(mobject, target_mobject, path_func=None, path_arc=0, path_arc_axis=None,
          path_arc_centers=None, replace_mobject_with_target_in_scene=False, **kwargs)
```

**Interpola** el conjunto de puntos de `mobject` en `target_mobject` (rellenando automáticamente el recuento de puntos / submobjects cuando es necesario). Cuando termina, `mobject` permanece en la escena y ya se parece al objetivo; `target_mobject` no se añade a la escena por defecto.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | el objeto de origen que se transforma (se modifica en el sitio) |
| `target_mobject` | `Mobject` | — (**obligatorio, sin valor por defecto**) | el objetivo de la transformación. El `Transform` propio de RTM **debe pasarse explícitamente** (no hay un valor por defecto `=None`) |
| `path_func` | `Callable \| None` | `None` | una función de ruta personalizada `(start_pts, end_pts, alpha) -> pts`, véase `manim.utils.paths` |
| `path_arc` | `float` | `0` | ángulo del arco (radianes); `>0` es en sentido antihorario |
| `path_arc_axis` | `np.ndarray \| None` | `None` (→ `OUT`) | eje de rotación del arco (se usa en 3D); cuando es `None`, internamente se trata como `[0,0,1]` |
| `path_arc_centers` | `Point3DLike \| None` | `None` | centros del arco; cuando se proporcionan y `path_func` no, se genera automáticamente una ruta `path_along_circles` |
| `replace_mobject_with_target_in_scene` | `bool` | `False` | `True`: al terminar, sustituye `mobject` por `target_mobject` (el objetivo permanece en la escena) |
| `**kwargs` | … | — | parámetros comunes de `Animation` (`run_time`, `rate_func`…) |

> **Devuelve**: una instancia de `Transform` (subclase de `Transform(Animation)`).

### ReplacementTransform

```python
ReplacementTransform(mobject, target_mobject, **kwargs)
```

La misma transformación que `Transform`, pero con `replace_mobject_with_target_in_scene` fijado en `True`: **cuando termina, el objeto de origen desaparece y el objetivo toma el control de la escena**. La primera opción para deducciones de fórmulas / sustitución de conceptos.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | el objeto de origen de la transformación |
| `target_mobject` | `Mobject` | — (obligatorio) | el objetivo de la transformación; permanece en la escena al terminar |
| `**kwargs` | … | — | todos se reenvían a `Transform` (`path_arc`, `path_func`, `path_arc_centers`, `replace_mobject_with_target_in_scene` —pasarlo explícitamente anula el valor por defecto `True`— y los parámetros comunes de `Animation`) |

> **Devuelve**: una instancia de `ReplacementTransform` (subclase de `ReplacementTransform(Transform)`).

### MoveToTarget

```python
MoveToTarget(mobject, **kwargs)
```

Transforma `mobject` en `mobject.target` —la copia que se modifica a mano después de `generate_target`; la sintaxis `.animate` es azúcar sintáctico para ello.

**Ambas versiones fallan cuando falta `target`, pero lo hacen de forma distinta**:

- La versión de ManimCE lanza `ValueError` durante la construcción.
- La versión propia de RTM comprueba `hasattr(mobject, "target")`, y `Mobject` **incluye un atributo `.target` cuyo valor es `None`**. Cuando no se ha llamado a `generate_target`, se lee `None`, así que la construcción no lanza una excepción — pero `begin` lanza `AttributeError: 'NoneType' object has no attribute 'copy'`.

**Llame a `generate_target` antes de reproducir** y ambas versiones son estables.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | debe llamar primero a `generate_target()` y configurar `mobject.target` |
| `**kwargs` | … | — | reenvía los parámetros comunes de `Transform` / `Animation` |

> **Devuelve**: una instancia de `MoveToTarget` (subclase de `MoveToTarget(Transform)`).

## Ejemplos

#### Ejemplo: Transform / ReplacementTransform / MoveToTarget

Ejemplo específico de la página (`../../../en_US/03-Animations/Transforms/assets/RTM code/01-Transform-Core.py`): un segmento cada uno para la ruta de arco `path_arc` de `Transform` y una `path_func` personalizada, para «el origen desaparece, el objetivo toma el control» de `ReplacementTransform`, y para el flujo `generate_target()` de `MoveToTarget`. El origen y el objetivo difieren en forma / posición / color, así que se puede ver exactamente qué cambia en cada paso.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    OUT,
    RIGHT,
    UP,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    MoveToTarget,
    ReplacementTransform,
    Transform,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


def arc_up(start_pts, end_pts, alpha):
    """Custom path_func: (start_pts, end_pts, alpha) -> pts; the points arc upward while interpolating."""
    pts = start_pts + (end_pts - start_pts) * alpha
    return pts + np.array([0.0, 1.1 * np.sin(np.pi * alpha), 0.0])


class Page_01_Transform_Core(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w / h / hidden
        win.scene = self                          # parámetro win.scene

        title = Text("Transform core · turn A into B", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. Transform: todos los parámetros documentados se pasan explícitamente; origen y objetivo difieren en forma / posición / color ---
        lab1 = VGroup(
            Text("Transform(sq, circ, path_arc=PI / 2,", font_size=30, color=GREY_B),
            Text("  path_func=None, path_arc_axis=OUT,", font_size=30, color=GREY_B),
            Text("  replace_mobject_with_target_in_scene=False)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        circ = Circle(radius=0.8, color=GREEN).set_fill(GREEN, 0.6).move_to(RIGHT * 2.8 + DOWN * 0.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        win.play(                                                    # interpolación del conjunto de puntos más una ruta de arco
            Transform(sq, circ,                                     # parámetros mobject / target_mobject ✓
                      path_func=None,                               # parámetro path_func=None ✓ (el siguiente paso cambia a una función personalizada)
                      path_arc=PI / 2,                              # parámetro path_arc ✓ (distinto del valor por defecto 0: sigue un arco de 90°)
                      path_arc_axis=OUT,                            # parámetro path_arc_axis ✓ (siempre el eje z en 2D)
                      path_arc_centers=None,                        # parámetro path_arc_centers ✓ (véase «No demostrado»)
                      replace_mobject_with_target_in_scene=False,   # parámetro ✓ (por defecto; al terminar, el origen permanece en la escena)
                      run_time=2.4),                                # parámetro run_time / **kwargs ✓
            run_time=2.4,
        )
        win.play(FadeOut(VGroup(lab1, sq)), run_time=1.0)

        # --- 2. path_func de Transform: una ruta de interpolación personalizada ---
        lab2 = VGroup(
            Text("Transform(sq2, tri, path_func=arc_up,", font_size=30, color=GREY_B),
            Text("                      run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        tri = Triangle(color=RED).scale(0.8).set_fill(RED, 0.6).move_to(RIGHT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Create(sq2), run_time=1.0)
        win.play(                                     # los puntos interpolados suben en arco a lo largo de la ruta personalizada y luego vuelven a bajar
            Transform(sq2, tri, path_func=arc_up, run_time=2.1),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(lab2, sq2)), run_time=1.0)

        # --- 3. ReplacementTransform: al terminar, el origen desaparece y el objetivo toma el control de la escena ---
        lab3 = VGroup(
            Text("ReplacementTransform(left, right,", font_size=30, color=GREY_B),
            Text("                     run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        left = Text("left", font_size=44, color=BLUE).move_to(LEFT * 3.2 + DOWN * 1.2)
        right = Text("right", font_size=44, color=GREEN).move_to(RIGHT * 3.2 + DOWN * 1.2)
        self.add(left)                              # añada primero el objeto de origen a la escena
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(ReplacementTransform(left, right, run_time=2.0), run_time=2.0)
        win.play(FadeOut(VGroup(lab3, right)), run_time=1.0)

        # --- 4. MoveToTarget: llame primero a generate_target() para configurar .target y luego reproduzca ---
        lab4 = VGroup(
            Text("sq3.generate_target(); sq3.target.shift(", font_size=30, color=GREY_B),
            Text("  RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)", font_size=30, color=GREY_B),
            Text("MoveToTarget(sq3, run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq3 = Square(side_length=0.9, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.4 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(Create(sq3), run_time=1.0)
        sq3.generate_target()                       # parámetro mobject.target ✓ (configure primero el estado objetivo)
        sq3.target.shift(RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)
        win.play(MoveToTarget(sq3, run_time=2.1), run_time=2.1)

        win.play(FadeOut(VGroup(title, lab4, sq3)), run_time=1.2)
        win.close()                                 # parámetro win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_Transform_Core,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Transform-Core.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Qué hace este código: cuatro segmentos.

- El primer segmento transforma un cuadrado azul en un círculo verde siguiendo un arco de 90° (`path_arc=PI/2`; cambian la forma / posición / color, y al terminar el cuadrado permanece en el sitio con la forma del círculo).
- El segundo segmento introduce la `path_func=arc_up` personalizada: mientras el cuadrado se convierte en un triángulo, cada punto interpolado sube en arco y luego vuelve a bajar.
- El tercer segmento usa `ReplacementTransform` para convertir el texto `left` de la izquierda en el texto `right` de la derecha — el origen simplemente desaparece y el objetivo toma el control.
- El cuarto segmento llama a `generate_target()` para configurar el estado objetivo (desplazar tres unidades a la derecha, escalar 1,6x, rellenar de verde) y luego reproduce `MoveToTarget` de una sola vez.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/01-Transform-Core.mp4" controls width="560"></video>

> Nota: en el ejemplo, `Transform` / `ReplacementTransform` / `MoveToTarget` / `Write` se importan desde `real_time_manim.vulkan_bind` — RTM tiene su propia implementación de este grupo de transformaciones fundamentales; `FadeIn` / `FadeOut` / `Create` y `Wait` (la versión de RTM) también provienen de `vulkan_bind`, mientras que las clases de animación ordinarias provienen de `real_time_manim`.
>
> - cuando `Transform` termina, el objeto de origen sigue en la escena, solo que ahora se parece al objetivo.
> - para obtener el efecto de «sustituirlo», pase `replace_mobject_with_target_in_scene=True` explícitamente o use directamente `ReplacementTransform`.

Véase también: [Transformaciones controladas por métodos y funciones](02-Transformaciones-basadas-en-métodos-y-funciones.md) · [Transformaciones de intercambio / copia](04-Transformaciones-de-intercambio-copia.md) · [Transformaciones de fundido de salida / entrada](05-Transformaciones-de-desvanecimiento-de-salida-entrada.md)
