# Parámetros de Scene.play / wait / pause / wait_until

El punto de entrada que impulsa cada animación. La escena de RTM no usa el renderizador de manim; la reproducción se escribe uniformemente `win.play(...)`, y para esperar la forma recomendada es `win.play(Wait(...))`.

## Parámetros

### `Scene.play` (forma RTM: `win.play(...)`)

```python
Scene.play(*anims, subcaption=None, subcaption_duration=None, subcaption_offset=0, **kwargs)
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*anims` | `Animation` / constructor `.animate` | — | puede ser **varios objetos de animación** (reproducidos en paralelo, duración total = el mayor `run_time`), o un constructor `.animate`. **No acepta** un método desnudo (`win.play(sq.shift, RIGHT)` lanza `TypeError`), ni un mobject desnudo |
| `subcaption` | `str \| None` | `None` | subcaption de nivel de play: `win.play` de RTM recopila el texto de subcaption en memoria, emparejado con `subcaption_duration`; cuando termina la grabación, `export_srt()` escribe un `.srt` automáticamente junto al mp4 (demostración en [Subtítulos y sonido](../../01-Escenas-y-Cámaras/Escenas/04-Secciones-subcaptiones-y-sonido.md)). Llamar directamente a `Scene.add_subcaption` escribe en el mismo almacén y también termina en el `.srt` (revisado 2026-10-19, `tests/test_wiki_marked_gaps.py`) |
| `subcaption_duration` | `float \| None` | `None` | cuántos segundos permanece cada subcaption (se usa con `subcaption`; no hay vídeo en esta página) |
| `subcaption_offset` | `float` | `0` | desplazamiento del subcaption en segundos relativo al inicio de la animación (igual que arriba) |
| `**kwargs` | `Any` | — | las palabras clave que surten efecto: `run_time=` sobrescribe la duración de **cada** animación en este play, `rate_func=` sobrescribe la curva de rate (setattr en cada instancia de animación), y `path_arc=` / `path_arc_axis=` / `path_arc_centers=` / `path_func=` (desde 2026-10-17; `apply_*` de manim propaga el ángulo de arco a través de `play(...)`). Otras palabras clave (p. ej., `lag_ratio=` de nivel de play) **no están soportadas**: ahora imprimen una advertencia explícita (enumerando el elemento no reconocido + "RTM does not support this parameter") en lugar de tragarse en silencio; escriba el escalonado en el constructor de la animación o en `AnimationGroup` |

> **Devuelve**: nada. Punto clave: la duración total de un `play` = `max(anim.run_time)`; puede reproducir una lista/generador a la vez: `win.play(*[FadeIn(m) for m in mobs])`.

### `Wait` / `Scene.wait`

```python
# Animación wait de RTM (importada de real_time_manim.vulkan_bind); los mismos parámetros que Wait de manim
Wait(run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs)

def wait(self, duration=DEFAULT_WAIT_TIME, stop_condition=None, frozen_frame=None) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | duración de la espera en segundos. **Qué se puede pasar**: cualquier número positivo; la forma recomendada es `win.play(Wait(1.2))`, y `Scene.wait(1.2)` es equivalente (internamente reproduce un `Wait`) |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | evaluado en cada fotograma: se llama una vez después de dibujar cada fotograma; cuando es verdadero, la espera termina antes. Mutuamente excluyente con `frozen_frame=True`; dar ambos lanza `ValueError`. Véase [Play y wait (capítulo de Scene)](../../01-Escenas-y-Cámaras/Escenas/03-Reproducir-y-esperar-la-familia-play-wait.md) |
| `frozen_frame` | `bool \| None` | `None` | `True` = los updaters no se accionan en absoluto durante la espera y la imagen se congela; `False` = avanza fotograma a fotograma como de costumbre; `None` (por defecto) decide automáticamente — se congela cuando no hay updaters, de lo contrario avanza |

> **Devuelve**: nada.

### `Scene.pause` / `Scene.wait_until`

```python
def pause(self, duration=DEFAULT_WAIT_TIME) -> None:
def wait_until(stop_condition, max_time=60) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `duration` (pause) | `float` | `1.0` | `pause` = `wait(..., frozen_frame=True)`: una pausa forzada de fotograma congelado durante la cual los updaters no se accionan y la imagen se congela |
| `stop_condition` (wait_until) | `Callable[[], bool]` | — | evaluado en cada fotograma; cuando la condición es verdadera, la espera termina inmediatamente (sin alcanzar `max_time`). Solo surte efecto durante la reproducción hacia delante; la extracción de fotogramas de acceso aleatorio sigue renderizando la duración completa |
| `max_time` | `float` | `60` | el límite superior de la espera; si `stop_condition` se vuelve verdadero antes, no alcanza esta duración |

> **Devuelve**: nada.

#### Ejemplo: parámetros paralelos/de sobrescritura de win.play y Wait

Un `play` reproduce varias animaciones; `run_time=1.6` / `rate_func=linear` de nivel de play se aplican con setattr a cada animación por turno; luego se desempaqueta una lista con `win.play(*[FadeIn(m) for m in dots])`. Finalmente, `win.play(Wait(1.2))` se mantiene quieto durante 1.2 segundos.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    PURPLE,
    RED,
    RIGHT,
    UP,
    YELLOW,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_02_play_and_wait_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w / h / hidden
        win.scene = self                          # parámetro win.scene

        title = Text("02-Scene.play / wait parameters (win.play equivalent)", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # —— Paso 1: un play con varias animaciones + run_time / rate_func de nivel de play ——
        l1 = Text("win.play(Create(sq), FadeIn(ci, scale=0.5),", font_size=30, color=GREY_B)
        l2 = Text("         run_time=1.6, rate_func=linear)   # setattr on each", font_size=30, color=GREY_B)
        sig1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 2.4 + DOWN * 2.0)
        ci = Circle(radius=0.68, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 2.4 + DOWN * 2.0)
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.4)
        win.play(
            Create(sq),                          # parámetro *anims: Create
            FadeIn(ci, scale=0.5),               # parámetro *anims: FadeIn(scale)
            run_time=1.6,                        # parámetro **kwargs: run_time (ambas animaciones estiradas a 1.6 s)
            rate_func=linear,                    # parámetro **kwargs: rate_func
        )
        win.play(FadeOut(VGroup(sig1, sq, ci)), run_time=0.4)

        # —— Paso 2: desempaquetar una lista: win.play(*[FadeIn(m) for m in dots]) ——
        l3 = Text("win.play(*[FadeIn(m, shift=DOWN) for m in dots])",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        cols = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE]
        dots = VGroup(*[Dot(radius=0.16, color=c).shift(LEFT * 5 + RIGHT * 2 * i + DOWN * 1.9)
                        for i, c in enumerate(cols)])
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(*[FadeIn(m, shift=DOWN) for m in dots])          # parámetro *anims (lista/generador desempaquetado)
        win.play(Wait(0.4))
        win.play(FadeOut(VGroup(l3, dots)), run_time=0.4)

        # —— Paso 3: Wait(duration): ≈ Scene.wait(duration) ——
        l4 = Text("win.play(Wait(1.2))   #  ≡  self.wait(1.2)", font_size=30, color=GREY_B)
        l4.to_edge(UP).shift(DOWN * 1.05)
        tr = Triangle(color=ORANGE).scale(0.8).set_fill(ORANGE, 0.5).shift(DOWN * 1.9)
        txt = Text("still for 1.2 seconds", font_size=30, color=GREY_B).next_to(tr, DOWN, buff=0.45)
        win.play(FadeIn(l4, shift=DOWN), FadeIn(tr), FadeIn(txt), run_time=0.4)
        win.play(Wait(1.2))                                        # parámetro duration=1.2
        win.play(Wait(0.4))

        win.play(FadeOut(VGroup(title, l4, tr, txt)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_play_and_wait_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-play-and-wait-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Qué hace este código: tres pasos —

- ① un `win.play` hace `Create(sq)` y `FadeIn(ci, scale=0.5)` al mismo tiempo, y `run_time=1.6, rate_func=linear` de nivel de play estira ambas animaciones a 1.6 segundos a velocidad constante (el efecto de setattr en cada una);
- ② un desempaquetado de lista hace aparecer seis puntos de colores a la vez (`*anims` acepta un generador/lista);
- ③ se colocan un triángulo y una etiqueta "still for 1.2 seconds", y `win.play(Wait(1.2))` espera los 1.2 segundos completos sin que la imagen se mueva en absoluto.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/02-play-and-wait-Parameters.mp4" controls width="560"></video>

> Nota: entre las palabras clave de `win.play(...)`, `run_time` / `rate_func` surten efecto, y también `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` (desde 2026-10-17; `apply_*` de manim las usa para pasar el ángulo de arco). Otras palabras clave imprimen una advertencia explícita "RTM does not support this parameter" (ya no se tragan en silencio) — si ve la advertencia, compruebe si la escribió en el nivel de play por error.
>
> Use el `Wait` de `real_time_manim.vulkan_bind`, no el `Wait` de manim.

> **Actualización del 2026-10-16**:
>
> - los tres parámetros `subcaption` de nivel de play están conectados (recopilación en memoria + `export_srt()`, que escribe un `.srt` junto al mp4 cuando termina la grabación; llamar directamente a `Scene.add_subcaption` escribe en el mismo almacén, revisado 2026-10-19);
> - las palabras clave no reconocidas de nivel de play ahora imprimen una advertencia explícita en lugar de ignorarse en silencio;
> - `Scene.pause` (= `wait(..., frozen_frame=True)`, un verdadero fotograma congelado) y `Scene.wait_until` (la condición se evalúa en cada fotograma y trunca cuando es verdadera) están ambos implementados.

No demostrado:

- `subcaption` / `subcaption_duration` / `subcaption_offset` — los tres parámetros de nivel de play están soportados (recopilación en memoria + `export_srt`, que escribe un `.srt` junto al mp4 cuando termina la grabación), no se demuestran aquí; véase [Subtítulos y sonido](../../01-Escenas-y-Cámaras/Escenas/04-Secciones-subcaptiones-y-sonido.md); llamar directamente a `Scene.add_subcaption` escribe el mismo almacén (revisado 2026-10-19);
- `Scene.pause` / `Scene.wait_until` y `stop_condition` / `frozen_frame` de `Wait` — soportados, no se demuestran aquí; véase [Play y wait (capítulo de Scene)](../../01-Escenas-y-Cámaras/Escenas/03-Reproducir-y-esperar-la-familia-play-wait.md);
- `lag_ratio` de nivel de play — sin vídeo: `win.play` de RTM sobrescribe las palabras clave `run_time` / `rate_func` (y desde 2026-10-17 `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func`); un pase equivocado imprime la advertencia "RTM does not support this parameter" (ya no en silencio), y el escalonado debe escribirse en el constructor de la animación o en `AnimationGroup`.

---

Véase también: [Ciclo de vida y parámetros comunes](01-Ciclo-de-vida-de-la-animación-y-parámetros-comunes-del-constructor.md) · [Sintaxis de .animate](03-Sintaxis-de-.animate-y-generate_target-MoveToTarget.md) · [Play y wait (capítulo de Scene)](../../01-Escenas-y-Cámaras/Escenas/03-Reproducir-y-esperar-la-familia-play-wait.md)
