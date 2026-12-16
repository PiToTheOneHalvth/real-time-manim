# Ciclo de vida de la animación y parámetros comunes del constructor

Toda clase de animación (`Create`/`FadeIn`/…) hereda el ciclo de vida de cuatro fases de `Animation` y comparte un conjunto de parámetros comunes del constructor; `win.play(...)` de RTM acepta estos argumentos de palabra clave. Entienda estos dos aspectos y muchas preguntas de «por qué» se responderán por sí solas.

## Parámetros

### `Animation` (clase base de animación: ciclo de vida + parámetros comunes del constructor)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,
          reverse_rate_function=False, name=None, remover=False,
          suspend_mobject_updating=True, introducer=False, use_override=True)
```

Todo objeto de animación atraviesa cuatro fases en un solo `win.play(...)`; **no es necesario sobrescribirlas**, pero entenderlas explica muchas de las preguntas de «por qué»:

| Fase | Cuándo | Qué hace |
| --- | --- | --- |
| `begin()` | inicialización única antes de la reproducción | guarda `starting_mobject = mobject.copy()`, construye el objetivo y suspende el updater si es necesario (cuando `suspend_mobject_updating=True`) |
| `interpolate(alpha)` | se llama una vez por fotograma, `alpha` 0 → 1 | la interpolación real; `rate_func` y `lag_ratio` surten efecto aquí (`get_sub_alpha()` calcula el progreso propio de cada submobject) |
| `finish()` | cuando termina la reproducción | fuerza `interpolate(1)` y restaura el updater |
| `_setup_scene()` / `clean_up_from_scene(scene)` | antes del inicio / después del final | añade el mobject del **introducer** a la escena antes de comenzar; elimina el mobject del **remover** de la escena después de terminar |

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject \| None` | `None` | el objeto animado; **qué se puede pasar**: cualquier `Mobject`. Con `None` se usa un `Mobject` vacío (normalmente se pasa uno para cualquier cosa que no sea `Wait`/`Add`) |
| `run_time` | `float` | `1.0` | duración total de la animación (segundos). **Qué se puede pasar**: cualquier número positivo. **las propias clases de RTM no validan en el momento de la construcción** (el valor se almacena directamente; negativo/0 no da error); la **versión de ManimCE** lanza `ValueError("The run_time of Animation cannot be negative...")` en el momento de la construcción (`0` no da error). El respaldo de RTM está en `win.play`: lanza `ValueError` para **un play completo cuyo `run_time <= 0` total** (`window/play.py:_validate_play_run_time`, coincidiendo con `Scene.validate_run_time` de CE), y un valor positivo menor que un fotograma se eleva a un fotograma con una advertencia |
| `lag_ratio` | `float` | `0.0` | proporción de retardo entre submobjects: el progreso del submobject `i` = `rate_func` aplicada a `alpha*full_length - i*lag_ratio`, donde `full_length = (n-1)*lag_ratio + 1`; no cambia la duración total, solo la redistribuye entre los `n` submobjects |
| `rate_func` | `Callable` | `smooth` | rate function, que decide la correspondencia «progreso ↔ tiempo». **Qué se puede pasar**: `linear`, `smooth`, `there_and_back`, `rush_into`, `rush_from`, `double_smooth`, `exponential_decay`, … (véase [Rate functions](../../08-Utilidades/02-Rate-functions.md)) |
| `reverse_rate_function` | `bool` | `False` | `True` invierte la rate function (una sensación de «rebobinado»). **No recomendado** como `remover`/`introducer`: no cambia esos dos flags |
| `name` | `str \| None` | `None` | el nombre que se muestra en el registro de renderizado, con valor predeterminado `<class name>(<Mobject name>)`. **No recomendado cambiarlo**: solo afecta al registro, la imagen no cambia |
| `remover` | `bool` | `False` | `True` elimina el mobject de la escena cuando termina la reproducción |
| `introducer` | `bool` | `False` | `True` añade el mobject a la escena antes de la reproducción |
| `suspend_mobject_updating` | `bool` | `True` | suspende el updater propio del mobject durante la animación (para que el updater no sobrescriba la interpolación). **No recomendado cambiarlo**: con un mobject que no tiene updater, ambos valores producen una imagen idéntica |
| `use_override` | `bool` | `True` | si se usa la versión sobrescrita cuando el tipo del mobject sobrescribió esta clase de animación con `override_animation`. El mecanismo de sobrescritura está conectado (`Animation.__new__` consulta el registro de sobrescrituras, `animation_override_for` admite respaldo por nombre coincidente entre espacios de nombres, y `False` conserva la clase de animación original). **No recomendado cambiarlo**: no lo necesitará en el día a día |

> **Devuelve**: una instancia de `Animation`; pásela directamente a `win.play(...)`.

### `Animation.set_default`

```python
@classmethod
def set_default(cls, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | los valores predeterminados que se van a sobrescribir en bloque (p. ej. `run_time=2, rate_func=linear`); **qué se puede pasar**: cualquier parámetro del constructor de la tabla anterior. Se aplica globalmente y **no se recomienda** cambiarlo en código de biblioteca; llamarlo sin argumentos `set_default()` restaura los valores predeterminados originales |

> **Devuelve**: nada (modifica en el sitio los valores predeterminados del constructor de esa clase de animación).

### `set_rate_func` (método encadenado)

```python
def set_rate_func(self, rate_func: Callable[[float], float]) -> "Animation":
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | — | la nueva rate function (p. ej. `linear`). Devuelve `self`, por lo que la cadena continúa |

> **Devuelve**: `self` (cambia `rate_func` en el sitio y se devuelve a sí mismo). Los métodos encadenados como `set_run_time` / `get_run_time` / `get_rate_func` / `set_name` / `is_introducer` / `is_remover` / `copy` están todos implementados en la propia `Animation` de RTM (prueba `tests/test_gap_wait_timeline.py`).

#### Ejemplo: parámetros comunes del constructor de Animation uno por uno

Pasa los parámetros del constructor explícitamente uno por uno: `run_time` / `lag_ratio` / `rate_func` / `reverse_rate_function` / `introducer` / `remover`, además de los valores predeterminados en bloque de `set_default` y el método encadenado `set_rate_func`.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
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
    Rotate,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_Lifecycle_and_Common_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parámetros w / h / hidden
        win.scene = self                          # parámetro win.scene

        title = Text("01-Animation lifecycle and common parameters", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # —— firma en pantalla: los parámetros del constructor que comparten todas las animaciones ——
        s1 = Text("Animation(mobject, lag_ratio=0.0, run_time=1.7, rate_func=smooth,", font_size=28, color=GREY_B)
        s2 = Text("           reverse_rate_function=False, name=None, remover=False,", font_size=28, color=GREY_B)
        s3 = Text("           introducer=False, use_override=True)", font_size=28, color=GREY_B)
        sig = VGroup(s1, s2, s3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.0)
        win.play(FadeIn(sig, shift=DOWN), run_time=1.0)

        # —— Paso 1: run_time + rate_func ——
        l1 = Text("Create(sq, run_time=2.3, rate_func=linear)", font_size=30, color=GREY_B)
        l1.next_to(sig, DOWN, buff=0.35)
        sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.4 + DOWN * 2.4)
        ci = Circle(radius=0.62, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.4)
        tri = Triangle(color=ORANGE).scale(0.75).set_fill(ORANGE, 0.5).shift(RIGHT * 3.4 + DOWN * 2.4)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.9)
        win.play(Create(sq, run_time=2.3, rate_func=linear))    # parámetros run_time / rate_func

        # —— Paso 2: lag_ratio: Write escalonado por glifo ——
        win.play(FadeOut(l1), run_time=0.8)
        l2 = Text("Write(txt, lag_ratio=0.5, run_time=2.5)", font_size=30, color=GREY_B)
        l2.next_to(sig, DOWN, buff=0.35)
        txt = Text("lag_ratio", font_size=40, color=YELLOW).shift(DOWN * 2.4)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.9)
        win.play(Write(txt, lag_ratio=0.5, run_time=2.5))       # parámetro lag_ratio (glifos escritos uno por uno)
        win.play(FadeOut(VGroup(l2, txt)), run_time=0.8)

        # —— Paso 3: introducer / remover: los dos hooks del ciclo de vida para entrar y salir de la escena ——
        l3 = Text("FadeIn(sq2, introducer=True) / FadeOut(sq2, remover=True)",
                  font_size=30, color=GREY_B).next_to(sig, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.5).shift(DOWN * 2.4)
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)
        win.play(FadeIn(sq2, introducer=True, shift=UP, run_time=1.6))   # parámetro introducer
        win.play(Wait(0.8))
        win.play(FadeOut(sq2, remover=True, run_time=1.6))               # parámetro remover

        # —— Paso 4: reverse_rate_function: rebobinado ——
        win.play(FadeOut(l3), run_time=0.8)
        l4 = Text("Rotate(tri, PI/2, reverse_rate_function=True)", font_size=30, color=GREY_B)
        l4.next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)
        win.play(Rotate(tri, PI / 2, reverse_rate_function=True,
                        run_time=2.0, rate_func=linear))        # parámetro reverse_rate_function (rebobina desde PI/2 de vuelta a 0)
        win.play(FadeOut(l4), run_time=0.8)

        # —— Paso 5: valores predeterminados en bloque de set_default + método encadenado set_rate_func ——
        l5 = Text("Rotate.set_default(run_time=2.0, rate_func=linear)", font_size=30, color=GREY_B)
        l6 = Text("  ->  win.play(Rotate(ci, PI/2))   # 2.0s linear from the defaults", font_size=28, color=GREY_B)
        l7 = Text("rot.set_rate_func(linear)  # chained method on RTM's Animation", font_size=28, color=GREY_B)
        sig5 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.9)
        Rotate.set_default(run_time=2.0, rate_func=linear)      # Animation.set_default(**kwargs)
        win.play(Rotate(ci, PI / 2))                            # parámetros run_time=1.2 / rate_func=linear (desde los valores predeterminados)
        Rotate.set_default()                                    # se llama sin argumentos para restaurar los valores predeterminados
        rot = Rotate(ci, -PI / 2, run_time=1.5)
        rot.set_rate_func(linear)                               # método set_rate_func
        win.play(rot)

        win.play(FadeOut(VGroup(title, sig, sq, ci, tri, sig5)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Lifecycle_and_Common_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Lifecycle-and-Common-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Qué hace este código: comienza escribiendo el título y toda la firma de `Animation(...)`, y después demuestra en cinco pasos —

- ① `Create(sq, run_time=1.4, rate_func=linear)` — una duración no predeterminada más velocidad constante;
- ② `Write(txt, lag_ratio=0.5, run_time=1.6)` — escalonado por glifo, escrito carácter por carácter;
- ③ `FadeIn(sq2, introducer=True)` / `FadeOut(sq2, remover=True)` — recorre los dos hooks para entrar y salir de la escena;
- ④ `Rotate(tri, PI/2, reverse_rate_function=True)` — rota hacia atrás desde el punto final;
- ⑤ `Rotate.set_default(run_time=1.2, rate_func=linear)` hace que el posterior `Rotate(ci, PI/2)` se ejecute linealmente durante 1.2 segundos sin ningún argumento; al final `set_default()` restaura los valores predeterminados y `set_rate_func(linear)` cambia la rate function a mano para comparar.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/01-Lifecycle-and-Common-Parameters.mp4" controls width="560"></video>

> Nota:
>
> - `FadeOut` fija `remover=True` internamente (pasarlo o no da igual).
> - El `introducer` de `FadeIn` **no está fijado** en RTM: su valor predeterminado es `False`, y se acepta un `introducer=True` explícito. Para demostrar «introducer/remover en cualquier animación», pasarlo a `Create` / una animación personalizada es más fiable.
> - `set_default` es un interruptor global a nivel de clase; recuerde restaurarlo después de usarlo.

No demostrado:

- `name` — solo afecta a repr/el registro de renderizado, la imagen no cambia;
- `suspend_mobject_updating` — sin vídeo: con un mobject que no tiene updater, True/False producen una imagen idéntica;
- `use_override` — el mecanismo de sobrescritura está conectado (registro `override_animation` + respaldo por nombre coincidente entre espacios de nombres de `animation_override_for`, `use_override=False` conserva la clase original), aún no demostrado: necesita una subclase de Mobject personalizada y no hay diferencia visible en los parámetros;
- `set_run_time` / `set_name` / `get_run_time` / `get_rate_func` / `is_introducer` / `is_remover` / `copy` — implementados (prueba `tests/test_gap_wait_timeline.py`), aún no demostrados: puro acceso a atributos, sin diferencia en la imagen.

---

Véase también: [parámetros de play y wait](02-Parámetros-de-Scene.play-wait-pause-wait_until.md) · [sintaxis de .animate](03-Sintaxis-de-.animate-y-generate_target-MoveToTarget.md) · [La familia Fade](../Fundidos/01-La-familia-Fade-FadeIn-FadeOut.md)
