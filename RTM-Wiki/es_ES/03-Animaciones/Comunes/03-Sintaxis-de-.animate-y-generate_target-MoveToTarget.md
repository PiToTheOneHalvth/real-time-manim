# Sintaxis de .animate y generate_target() / MoveToTarget

`Mobject.animate` es el azúcar sintáctico para "cambiar una propiedad y que se anime"; `win.play` / `AnimationGroup` / `Succession` de RTM reconocen explícitamente un constructor `.animate` y lo convierten automáticamente, y `MoveToTarget` también es compatible.

## Parámetros

### `Mobject.animate` (`_AnimationBuilder`)

```python
@property
def animate(self) -> _AnimationBuilder: ...

win.play(sq.animate.shift(RIGHT))                    # desplazar
win.play(sq.animate.set_fill(RED).set_opacity(0.5))  # encadenamiento: varios métodos forman una animación
win.play(sq.animate(run_time=2).rotate(PI / 2))      # los parámetros de animación van justo después de .animate(...), se pasan solo una vez
win.play(sq.animate(rate_func=there_and_back).shift(RIGHT))
```

`Mobject.animate` es una propiedad que devuelve `_AnimationBuilder`: internamente llama primero a `generate_target()`, registra cada método de la cadena en una lista y `win.play` los compone en **una sola** animación.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `**kwargs**` (justo después de `.animate(...)`) | `Any` | — | **qué se puede pasar**: atributos que se pueden aplicar con `setattr` al objeto de animación: `run_time`, `rate_func`, `reverse_rate_function`, … **Solo se pueden pasar una vez, antes de acceder a cualquier método**; escribirlos después de un método encadenado o pasarlos dos veces genera un `ValueError`. `lag_ratio=...` no se descarta: se aplica con `setattr` al objeto de animación en el momento de la construcción — con submobjects escalona por familia y RTM renderiza con normalidad; para una animación única sin hijos el parámetro no tiene efecto, pero ahora genera un `UserWarning` explícito en lugar de permanecer en silencio |
| llamadas a métodos encadenadas | — | — | p. ej. `.shift(RIGHT)`, `.set_fill(RED)`, `.rotate(PI/2)`: no son parámetros en sí mismos; todos se registran en la lista y `win.play` los compone en una sola animación |

> **Devuelve**: `_AnimationBuilder`; `win.play(...)` lo convierte automáticamente en una animación.

### `generate_target` / `MoveToTarget`

```python
def generate_target(self) -> None: ...
MoveToTarget(mobject, **kwargs)
```

`.animate` es azúcar sintáctico para `generate_target()` + `MoveToTarget`; cuando el **estado objetivo necesita un cálculo complejo** (disponer y alinear primero `target`, luego reproducir), use la forma explícita: `c.generate_target()` copia uno en `c.target`, modifique `c.target` libremente y, por último, `win.play(MoveToTarget(c))`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (obligatorio) | el objeto que se mueve hacia su propio `target`; primero debe llamar a `generate_target()` para que tenga un `target`. Si se reproduce sin esa llamada: la versión de ManimCE genera un `ValueError` en la construcción, y la versión propia de RTM genera `AttributeError: 'NoneType' object has no attribute 'copy'` en `begin()` (el `.target` integrado de `Mobject` es `None`) |
| `**kwargs` | `Any` | — | parámetros comunes de `Animation` (`run_time`, `rate_func`, `lag_ratio`, …), sin parámetros adicionales |

> **Devuelve**: `generate_target()` no devuelve nada (adjunta la copia a `mobject.target`); `MoveToTarget(...)` devuelve una instancia de animación para pasarla a `win.play(...)`.

#### Ejemplo: tres formas de .animate + generate_target / MoveToTarget

El ejemplo demuestra tres formas de `.animate`, además de `generate_target()` + `MoveToTarget` explícitos:

- el `.animate.shift(...)` encadenado;
- `.animate(run_time=1.3).set_color(RED).rotate(PI/5)` (kwargs justo después de `.animate(...)`, varios métodos compuestos en una sola animación);
- el `.animate(rate_func=there_and_back).scale(0.55)`;
- el `ci.generate_target()` + `MoveToTarget(ci, run_time=1.2)` explícito.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    RED,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    VGroup,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    MoveToTarget,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_03_animate_Syntax(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w / h / hidden
        win.scene = self                          # parámetro win.scene

        title = Text("03-.animate syntax and MoveToTarget", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.2 + DOWN * 1.9)
        ci = Circle(radius=0.7, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 3.2 + DOWN * 1.9)

        # —— Paso 1: sq.animate.shift(...) ——
        l1 = Text("win.play(sq.animate.shift(RIGHT * 1.6))", font_size=30, color=GREY_B)
        l1.to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l1, shift=DOWN), FadeIn(sq), FadeIn(ci), run_time=0.9)
        win.play(sq.animate.shift(RIGHT * 1.6))                  # parámetro .animate + método encadenado shift
        win.play(Wait(0.7))

        # —— Paso 2: kwargs justo después de .animate(...), varios métodos encadenados ——
        win.play(FadeOut(l1), run_time=0.8)
        l2 = Text("win.play(sq.animate(run_time=2.1)", font_size=30, color=GREY_B)
        l3 = Text("              .set_color(RED).rotate(PI/5))", font_size=30, color=GREY_B)
        sig2 = VGroup(l2, l3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.9)
        win.play(sq.animate(run_time=2.1)                         # parámetro .animate(run_time=…) (solo se puede pasar una vez)
                 .set_color(RED)                                  # método encadenado 1
                 .rotate(PI / 5))                                 # método encadenado 2 (compuesto en una sola animación)
        win.play(Wait(0.7))

        # —— Paso 3: rate_func escrito en .animate(...) ——
        win.play(FadeOut(sig2), run_time=0.8)
        l4 = Text("win.play(sq.animate(rate_func=there_and_back).scale(0.55))",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)
        win.play(sq.animate(rate_func=there_and_back).scale(0.55))   # parámetro rate_func (va y vuelve)
        win.play(Wait(0.7))

        # —— Paso 4: generate_target() + MoveToTarget explícitos ——
        win.play(FadeOut(l4), run_time=0.8)
        l5 = Text("ci.generate_target();  ci.target.set_fill(RED, 0.4)", font_size=28, color=GREY_B)
        l6 = Text("                 .shift(2 * RIGHT + UP).scale(0.5)", font_size=28, color=GREY_B)
        l7 = Text("win.play(MoveToTarget(ci, run_time=2.0))", font_size=28, color=GREY_B)
        sig4 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.9)
        ci.generate_target()                                      # parámetro generate_target()
        ci.target.set_fill(RED, 0.4).shift(2 * RIGHT + UP).scale(0.5)
        win.play(MoveToTarget(ci, run_time=2.0))                  # parámetro MoveToTarget(mobject, run_time)
        win.play(Wait(0.8))

        win.play(FadeOut(VGroup(title, sq, ci, sig4)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_03_animate_Syntax,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "03-animate-Syntax.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Qué hace este código: cuatro pasos —

- ① `sq.animate.shift(RIGHT * 1.6)`, el caso más simple de "cambiar una propiedad y que se anime";
- ② `sq.animate(run_time=1.3).set_color(RED).rotate(PI / 5)`, con los parámetros de animación justo después de `.animate(...)` y dos métodos encadenados más, compuestos en una única animación de recoloreado + rotación de 1.3 segundos;
- ③ `sq.animate(rate_func=there_and_back).scale(0.55)`, escribiendo la rate function en `.animate(...)`, de modo que la escala va "y vuelve";
- ④ `ci.generate_target()` crea una copia objetivo para el círculo; tras cambiar el color/posición/tamaño de `ci.target`, `MoveToTarget(ci, run_time=1.2)` lo desplaza allí de una vez.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/03-animate-Syntax.mp4" controls width="560"></video>

> Nota: el mismo mobject solo puede tener un `.animate` en un único `play`; para varios pasos, encadénelos. `.animate` interpola entre "el conjunto de puntos establecido antes del cambio ↔ el conjunto de puntos establecido después del cambio", por lo que una rotación a lo largo de una ruta compleja o por el camino largo recorre una línea recta en lugar de un arco — para esas necesidades use `Rotate`, `MoveAlongPath` o `ValueTracker + updater`. Cuando el estado objetivo debe calcularse antes de reproducir, `generate_target()` + `MoveToTarget` resulta más intuitivo.

No demostrado: .animate(lag_ratio=...) — sin vídeo: la conclusión de la investigación — el parámetro no se descarta (se aplica con `setattr` al objeto de animación en el momento de la construcción), con submobjects escalona por familia y RTM renderiza con normalidad; no tiene efecto para una animación única sin hijos, pero ahora genera un `UserWarning` explícito en lugar de permanecer en silencio; `@override_animate` / `@override_animation` — conectados (el `Animation.__new__` consulta el registro de overrides + el respaldo por mismo nombre de `animation_override_for` entre espacios de nombres, `use_override=False` conserva la clase original, `.animate` pasa por el bloqueo de regresión de `@override_animate`), aún no demostrado: necesita una subclase de Mobject personalizada.

---

Véase también: [Ciclo de vida y parámetros comunes](01-Ciclo-de-vida-de-la-animación-y-parámetros-comunes-del-constructor.md) · [parámetros de play y wait](02-Parámetros-de-Scene.play-wait-pause-wait_until.md) · [Create y la familia de dibujo](../Creación-y-eliminación/01-Create-y-la-familia-de-dibujo-Create-Write-DrawBorderThenFill-ShowPartial.md)
