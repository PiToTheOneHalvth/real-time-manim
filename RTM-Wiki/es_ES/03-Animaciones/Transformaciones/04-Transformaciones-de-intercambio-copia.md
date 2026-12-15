# Transformaciones de intercambio / copia

Esta página cubre tres tipos de transformación:

- la transformación de «copia», que deja intacto el original (`TransformFromCopy`)
- `ClockwiseTransform` / `CounterclockwiseTransform`, que intercambian dos objetos a lo largo de un arco
- `CyclicReplace` / `Swap`, que hacen rotar varios objetos hacia las posiciones de los demás

## Parámetros

### TransformFromCopy

```python
TransformFromCopy(mobject, target_mobject, **kwargs)
```

**Deja el original sin mover** y hace que `target_mobject` se alinee primero con la forma del original y luego interpole de vuelta a su propia forma y posición; visualmente parece que «una copia evoluciona a partir del original». Un objeto destino que no está en la escena se añade automáticamente.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | el objeto fuente, **sin cambios** |
| `target_mobject` | `Mobject` | — (obligatorio) | el objeto destino; se añade a la escena y se transforma |
| `**kwargs` | … | — | parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de `TransformFromCopy` (subclase de `TransformFromCopy(Transform)`).

### ClockwiseTransform / CounterclockwiseTransform

```python
ClockwiseTransform(mobject, target_mobject, path_arc=-np.pi, **kwargs)
CounterclockwiseTransform(mobject, target_mobject, path_arc=np.pi, **kwargs)
```

Fuerza a los puntos a moverse hasta la posición destino a lo largo de un **semi-arco horario / antihorario** (ángulos de arco por defecto `-π` / `+π`), de modo que dos objetos «se intercambian rodeándose» en lugar de cruzarse en línea recta. Ambos aceptan exactamente los mismos parámetros; solo difiere el valor por defecto de `path_arc`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | el objeto fuente |
| `target_mobject` | `Mobject` | — (obligatorio) | el objeto destino |
| `path_arc` | `float` | Horario `-np.pi` / Antihorario `+np.pi` | el ángulo del arco; modificable |
| `**kwargs` | … | — | `Transform` (`path_func`, `path_arc_axis`, `path_arc_centers`, `replace_mobject_with_target_in_scene`) y los parámetros comunes de `Animation` |

> **Devuelve**: una instancia de la clase correspondiente (ambas son subclases de `Transform`).

### CyclicReplace / Swap

```python
CyclicReplace(*mobjects, path_arc=90 * DEGREES, **kwargs)
Swap(*mobjects, path_arc=90 * DEGREES, **kwargs)
```

Hace que varios objetos **roten por las posiciones de los demás**: el primero se mueve a la posición del segundo, el segundo a la del tercero… y el último de vuelta a la del primero, siguiendo por defecto un arco de 90°; con dos objetos es simplemente un «intercambio». `Swap` no tiene constructor propio: es lo mismo bajo un nombre más sencillo.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*mobjects` | `Group`/`VGroup` o varios `Mobject`s | — (obligatorio) | si se pasa un único `Group`, se usa directamente; de lo contrario, el código construye `Group(*mobjects)` internamente |
| `path_arc` | `float` | `90 * DEGREES` | el ángulo del arco que sigue la rotación |
| `**kwargs` | … | — | parámetros comunes de `Transform`/`Animation` |

> **Devuelve**: una instancia de la clase correspondiente (`CyclicReplace(Transform)`, `Swap(CyclicReplace)`).

## Ejemplos

#### Ejemplo: TransformFromCopy / ClockwiseTransform / CounterclockwiseTransform / CyclicReplace / Swap

Ejemplo específico de la página (`../../../en_US/03-Animations/Transforms/assets/RTM code/04-Swapping-and-Copy-Transforms.py`):

- `Swap` intercambia dos letras usando el valor no predeterminado `path_arc=180 * DEGREES`;
- `TransformFromCopy` usa fórmulas MathTex para mostrar que el original se queda en su sitio;
- `Clockwise` / `Counterclockwise` intercambian dos puntos a lo largo de semi-arcos de ±π;
- `CyclicReplace` rota tres números por las posiciones de los demás.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    RED,
    YELLOW,
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    MathTex,
    Scene,
    Text,
    VGroup,
    smooth,
)
# Las cinco clases siguientes no están en la lista de exportación de RTM; se importan desde real_time_manim con el ManimCE incluido; probadas y funcionando
from real_time_manim import (
    ClockwiseTransform,
    CounterclockwiseTransform,
    CyclicReplace,
    Swap,
    TransformFromCopy,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_04_Swapping_and_Copy_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w / h / hidden
        win.scene = self                          # parámetro win.scene

        title = Text("Swapping / copy transforms", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. Swap: dos objetos intercambian sus posiciones a lo largo de un arco ---
        lab1 = VGroup(
            Text("Swap(a, b, path_arc=180 * DEGREES,", font_size=30, color=GREY_B),
            Text("     run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        a = Text("A", font_size=52, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        b = Text("B", font_size=52, color=GREEN).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(a, b)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Swap(a, b, path_arc=180 * DEGREES, run_time=2.0), run_time=2.0)   # parámetros *mobjects / path_arc ✓
        # nota: en RTM, los objetos añadidos a la escena con self.add deben recibir FadeOut cada uno
        #     por separado (un fundido de VGroup solo afecta a los miembros añadidos por una animación de win.play), así que aquí se desvanecen uno a uno.
        win.play(FadeOut(lab1), FadeOut(a), FadeOut(b), run_time=1.0)

        # --- 2. TransformFromCopy: el original se queda, el destino surge ---
        lab2 = Text("TransformFromCopy(eq1, eq2, run_time=2.0, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        eq1 = MathTex("x = 1").move_to(LEFT * 3.2 + DOWN * 1.3)
        eq2 = MathTex("x^2 = 1").move_to(RIGHT * 3.2 + DOWN * 1.3)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Write(eq1), run_time=1.2)
        win.play(TransformFromCopy(eq1, eq2, run_time=2.0, rate_func=smooth), run_time=2.0)   # parámetro ✓ (el original se queda)
        win.play(FadeOut(lab2), FadeOut(eq1), FadeOut(eq2), run_time=1.0)

        # --- 3. ClockwiseTransform: el punto se intercambia a lo largo de un semi-arco horario ---
        lab3 = Text("ClockwiseTransform(p, q.copy(), path_arc=-np.pi)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        p = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.3)
        q = Dot(radius=0.16, color=ORANGE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p, q)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(ClockwiseTransform(p, q.copy(), path_arc=-np.pi, run_time=2.0), run_time=2.0)   # parámetro path_arc ✓
        win.play(FadeOut(lab3), FadeOut(p), FadeOut(q), run_time=1.0)

        # --- 4. CounterclockwiseTransform: intercambio a lo largo de un semi-arco antihorario (dirección opuesta a (3)) ---
        lab4 = VGroup(
            Text("CounterclockwiseTransform(p2, q2.copy(),", font_size=30, color=GREY_B),
            Text("                           path_arc=np.pi)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        p2 = Dot(radius=0.16, color=RED).move_to(LEFT * 3.2 + DOWN * 1.3)
        q2 = Dot(radius=0.16, color=PURPLE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p2, q2)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(CounterclockwiseTransform(p2, q2.copy(), path_arc=np.pi, run_time=2.0), run_time=2.0)   # parámetro ✓
        win.play(FadeOut(lab4), FadeOut(p2), FadeOut(q2), run_time=1.0)

        # --- 5. CyclicReplace: tres objetos rotan hacia las posiciones de los demás ---
        lab5 = VGroup(
            Text("CyclicReplace(c1, c2, c3,", font_size=30, color=GREY_B),
            Text("              path_arc=90 * DEGREES, run_time=2.3)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        c1 = Text("1", font_size=48, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        c2 = Text("2", font_size=48, color=GREEN).move_to(DOWN * 1.3)
        c3 = Text("3", font_size=48, color=ORANGE).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(c1, c2, c3)
        win.play(FadeIn(lab5, shift=DOWN), run_time=0.9)
        win.play(CyclicReplace(c1, c2, c3, path_arc=90 * DEGREES, run_time=2.3), run_time=2.3)   # parámetro ✓

        win.play(FadeOut(title), FadeOut(lab5),
                 FadeOut(c1), FadeOut(c2), FadeOut(c3), run_time=1.2)
        win.close()                                 # parámetro win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_04_Swapping_and_Copy_Transforms,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "04-Swapping-and-Copy-Transforms.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

Qué hace este código: cinco segmentos que muestran cinco tipos de «intercambio / copia».

- (1) `Swap(a, b, path_arc=180°)` hace que A y B intercambien sus posiciones a lo largo de un semi-arco.
- (2) `TransformFromCopy` «copia» a partir del original `x = 1` y hace evolucionar `x^2 = 1` a partir de él, mientras el original se queda en su sitio a la izquierda.
- (3) (4) dos puntos vuelan a lo largo de un semi-arco horario / antihorario hasta las posiciones del otro (direcciones opuestas, trayectorias simétricas).
- (5) `CyclicReplace` envía 1 -> a la posición de 2, 2 -> a la posición de 3 y 3 de vuelta a la posición de 1, con los tres rotando a la vez a lo largo de un arco de 90°.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/04-Swapping-and-Copy-Transforms.mp4" controls width="560"></video>

> Nota: ninguna de estas cinco clases está en la lista de exportación de RTM; basta con importarlas desde `real_time_manim`: funcionan bien en las pruebas.
>
> El ejemplo también tiene dos advertencias del lado de RTM:
>
> - los objetos añadidos a la escena con `self.add` deben **recibir `FadeOut` cada uno por separado** (un fundido de VGroup solo afecta a los miembros añadidos por una animación de `win.play`; los objetos añadidos directamente con `self.add` no se desvanecerán aunque los envuelva en uno).
> - para invertir la dirección del arco de `Clockwise` / `CounterclockwiseTransform`, basta con cambiar `path_arc`; el ejemplo pasa explícitamente el valor por defecto documentado ±π para que el arco sea visible a simple vista.

Véase también: [Transformación principal](01-Núcleo-de-Transform-convertir-A-en-B.md) · [Ventajas y desventajas de copia frente a fade-through, véase la página de fade-through](05-Transformaciones-de-desvanecimiento-de-salida-entrada.md) · [La familia Grow](../Crecimiento/01-Grow-la-familia-Grow-desde-un-punto-centro-borde.md)
