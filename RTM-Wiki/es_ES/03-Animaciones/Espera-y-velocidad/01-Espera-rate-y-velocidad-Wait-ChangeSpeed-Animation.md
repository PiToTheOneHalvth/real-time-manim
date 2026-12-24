# Espera, rate y velocidad: Wait / ChangeSpeed / Animation

Las clases incluidas en «espera y rate»:

- `Wait`: una espera pura.
- `ChangeSpeed`: asigna un multiplicador de velocidad a cualquier animación mediante porcentajes de tiempo.
- `Animation`: la clase base, instanciada directamente como marcador de posición.

Las tres se han medido para renderizar (`Wait` usa la implementación propia de RTM; `ChangeSpeed` se puentea mediante `_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter` de `window/patches.py` (no en `compat.py`); `Animation` es la clase base de manim renderizada a través de la línea de tiempo). También se incluye una comparación en la misma escena de 8 `rate_func`s.

## Parámetros

### `Wait`

```python
Wait(run_time=1, stop_condition=None, frozen_frame=None, rate_func=linear, **kwargs)
```

Hereda de `Wait(Animation)`. Es la animación de «no hacer nada»: una espera pura de `run_time` segundos.

`stop_condition` es una función sin argumentos que se evalúa en cada fotograma; devolver un valor verdadero la termina antes; `frozen_frame` controla si se renderiza como un fotograma fijo (`None` deja que la escena decida automáticamente, mientras que `False` sigue ejecutando updaters). Solo necesita construir `Wait` explícitamente cuando quiera **colocarlo en una línea de tiempo de `Succession`/`AnimationGroup`**.

API relacionada: `Scene.wait(duration=1.0, stop_condition=None, frozen_frame=None)`, `Scene.pause(duration)`, `Scene.wait_until(stop_condition, max_time=60)`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `run_time` | `float` | `1` | segundos de espera |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | la condición de fin evaluada en cada fotograma; termina antes cuando es verdadera; **proporcionarla junto con `frozen_frame=True` genera `ValueError`** (el mismo error que manim). El `Wait` propio de RTM también lo admite; véase [Play y Wait (capítulo Scenes)](../../01-Escenas-y-Cámaras/Escenas/03-Reproducir-y-esperar-la-familia-play-wait.md) |
| `frozen_frame` | `bool \| None` | `None` | si se congela el fotograma; `None` decide automáticamente (se congela cuando la escena no tiene ningún updater, de lo contrario avanza); durante `True` los updaters nunca se ejecutan y la imagen queda congelada |
| `rate_func` | `Callable` | `linear` | la función de progreso durante la espera (normalmente no hace falta cambiarla — no hay nada interpolable en pantalla durante una espera) |
| `**kwargs` | `Any` | — | parámetros comunes de `Animation` |

> **Devuelve**: una `Animation` (pásela a `play`, o colóquela en una línea de tiempo de `Succession`/`AnimationGroup`).

#### Ejemplo: tiempo de espera puro de «run_time» de 1.7 segundos

Un cuadrado azul con `Wait(1.7)` se detiene durante 1.7 segundos, entrando y saliendo de la escena con `FadeIn`/`FadeOut` a su alrededor.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-Wait", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        lab = Text("win.play(Wait(1.7))   # run_time=1.7s",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # etiqueta de firma
        sq = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).next_to(lab, DOWN, buff=0.6)   # el cuadrado azul durante la espera
        txt = Text("waiting...", font_size=30, color=GREY_B).next_to(sq, DOWN, buff=0.4)   # el texto de aviso de espera
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), FadeIn(txt), run_time=0.9)   # la etiqueta y el cuadrado aparecen con fundido
        win.play(Wait(1.7))   # parámetro "run_time": esperar 1.7 segundo sin hacer nada
        win.play(FadeOut(VGroup(lab, sq, txt)), run_time=0.9)   # todo el grupo se desvanece para cerrar
        win.play(Wait(1.6))   # pausa de 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: después de que la etiqueta aparezca gradualmente, `win.play(Wait(1.7))` se detiene durante 1.7 segundos. `run_time` es el número de segundos que se detiene, la imagen se congela y no pasa nada, y luego todo el grupo desaparece gradualmente para cerrar.

El fundido de entrada y salida de 0.9 segundos alrededor de la espera permite que el resultado se asiente antes y después.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-wait.mp4" controls width="560"></video>

### `ChangeSpeed`

```python
ChangeSpeed(anim, speedinfo, rate_func=None, affects_speed_updaters=True, **kwargs)
```

Hereda de `ChangeSpeed(Animation)`, de `animation/speedmodifier.py`; en el lado de RTM se conecta mediante **`window/patches.py`** (`_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter` puentea las subanimaciones propias de RTM en el `ChangeSpeed` de manim — **no en `compat.py`**).

**Añadir cambios de velocidad a otra animación**: especifique distintos multiplicadores de velocidad en nodos dados como porcentajes de `run_time` (`1` = normal, `0.1` = cámara lenta, `0` = detenido), con transiciones suaves entre nodos. Internamente reescribe el `rate_func` de las subanimaciones y recalcula la duración total en la nueva línea de tiempo.

Solo puede reproducirse un `ChangeSpeed` con `affects_speed_updaters=True` a la vez; de lo contrario, `AssertionError`.

Método estático `ChangeSpeed.add_updater(mobject, update_function, index=None, call_updater=False)`: solo los updaters añadidos con él responden al cambio de velocidad (cuando la firma de la función toma `dt`, se le pasa el `dt` modificado por la velocidad).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `anim` | `Animation \| _AnimationBuilder` | — | la animación a la que se cambia la velocidad (`AnimationGroup` se procesa por subanimación y se reconstruye tal cual) |
| `speedinfo` | `dict[float, float]` | — | `{porcentaje de tiempo: multiplicador de velocidad}`. **acepta** p. ej. `{0.3:1, 0.6:0.1, 1:1}`; un `0` ausente se rellena con `1`, un `1` ausente con el último multiplicador |
| `rate_func` | `Callable \| None` | `None` | sobrescribe la función de progreso de la animación envuelta (`None` usa la suya) |
| `affects_speed_updaters` | `bool` | `True` | si los updaters añadidos con `ChangeSpeed.add_updater` también siguen el cambio de velocidad |
| `**kwargs` | `Any` | — | parámetros comunes de `Animation` (`run_time` se calcula internamente en la nueva línea de tiempo) |

> **Devuelve**: una `Animation` (pásela a `play`).

#### Ejemplo: speedinfo por porcentaje, dos puntos que colisionan

Dos puntos que colisionan recorren cada uno una traslación de 1 segundo (`AnimationGroup` los inicia juntos), envueltos en `ChangeSpeed` para marcar su ritmo por porcentaje de progreso: velocidad normal durante el primer 30 %, cámara lenta de 0,25× en el medio y avance rápido de 2× al final.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-ChangeSpeed", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        lab3 = Text("ChangeSpeed(AnimationGroup(a.shift, b.shift),",
                    font_size=30, color=GREY_B)
        lab4 = Text("  speedinfo={0.3:1, 0.5:0.25, 1:2}, rate_func=linear)",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab3, lab4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma de dos líneas
        a = Dot(radius=0.14, color=RED).move_to(LEFT * 3.2 + DOWN * 1.2)
        b = Dot(radius=0.14, color=BLUE).move_to(RIGHT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(a, b, trk)), run_time=0.9)   # la etiqueta y los dos puntos que colisionan aparecen con fundido
        win.play(ChangeSpeed(
            AnimationGroup(a.animate(run_time=1.7).shift(RIGHT * 6.4),
                           b.animate(run_time=1.7).shift(LEFT * 6.4)),
            speedinfo={0.3: 1, 0.5: 0.25, 1: 2},   # parámetro "speedinfo": velocidad normal durante el primer 30 %, 0,25× en el medio, 2× al final
            rate_func=linear,                      # parámetro "rate_func"
            affects_speed_updaters=True))          # parámetro "affects_speed_updaters"
        win.play(Wait(1.6))   # pausa de 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: los puntos rojo y azul se trasladan uno hacia el otro, y `speedinfo={0.3: 1, 0.5: 0.25, 1: 2}` marca su ritmo por porcentaje de progreso — velocidad normal durante el primer 30 %, bajando a cámara lenta de 0,25× del 30 % al 50 % (una pausa visible), y luego avance rápido de 2× a partir del 50 % hasta el final.

`rate_func=linear` mantiene la velocidad constante dentro de cada segmento, sin suavizado.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed.mp4" controls width="560"></video>

#### Ejemplo: un updater adjunto con add_updater sigue el cambio de velocidad

El desplazamiento del punto amarillo no se reproduce como una animación, sino que lo acumula un updater adjunto con `ChangeSpeed.add_updater` según `dt`; envuelto en `ChangeSpeed(Wait(2.5), ...)`, **incluso el updater sigue el cambio de velocidad** — durante el segmento intermedio de 0,15× el punto amarillo casi se detiene.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-ChangeSpeed-updater", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        lab5 = Text("ChangeSpeed.add_updater(m, fn)  +  ChangeSpeed(",
                    font_size=30, color=GREY_B)
        lab6 = Text("    Wait(2.5), speedinfo={0.3:1, 0.55:0.15, 1:1})",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab5, lab6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma de dos líneas
        m = Dot(radius=0.14, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(m, trk)), run_time=0.9)   # la etiqueta y la pista aparecen con fundido
        ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))   # parámetro "ChangeSpeed.add_updater": adjuntar un updater que cambia la velocidad
        win.play(ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1},   # parámetro "speedinfo": cámara lenta de 0,15× en el medio
                             affects_speed_updaters=True))
        m.clear_updaters()   # desvincular el updater
        win.play(Wait(1.6))   # pausa de 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el desplazamiento del punto amarillo lo acumula el updater adjunto con `ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))` según `dt`, envuelto en `ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1})` — deslizamiento a velocidad normal durante el primer 30 %, casi deteniéndose a 0,15× en el medio, y luego vuelta a la velocidad normal para terminar.

Después de la reproducción, `clear_updaters` lo desvincula.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed_updater.mp4" controls width="560"></video>

> Nota:
>
> - Las claves de `ChangeSpeed.speedinfo` son **porcentajes de progreso** (0~1), no segundos.
> - Solo puede reproducirse un `affects_speed_updaters=True` a la vez; apilar varios genera `AssertionError`.
> - Para que su propio updater responda al cambio de velocidad, debe adjuntarlo con `ChangeSpeed.add_updater`; el `dt` de un `add_updater` normal no se ve afectado por el cambio de velocidad.

### `Animation` (la clase base usada directamente)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth, reverse_rate_function=False,
          name=None, remover=False, suspend_mobject_updating=True, introducer=False, use_override=True)
```

La clase base de todas las animaciones, de `animation/animation.py`. Cuando se instancia directamente, «**ocupa `run_time` segundos sin cambiar nada**» (interpola el mobject de vuelta a sí mismo en cada fotograma), y se usa comúnmente como marcador de posición en `Succession`/`LaggedStartMap`.

También es el punto de partida para animaciones personalizadas: derive de ella y sobrescriba `interpolate_mobject()` para escribir su propia animación.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto sobre el que se actúa |
| `lag_ratio` | `float` | `0.0` | la proporción de escalonamiento cuando se combina con otras animaciones |
| `run_time` | `float` | `1.0` | duración (segundos) |
| `rate_func` | `Callable` | `smooth` | función de progreso |
| `reverse_rate_function` | `bool` | `False` | si se invierte la función de progreso |
| `name` | `str \| None` | `None` | nombre de la animación |
| `remover` | `bool` | `False` | si se elimina de la escena al terminar |
| `suspend_mobject_updating` | `bool` | `True` | si se suspende el updater propio del mobject durante la reproducción |
| `introducer` | `bool` | `False` | si se añade a la escena antes de reproducir |
| `use_override` | `bool` | `True` | si se usa la reescritura de `override_animation` |

> **Devuelve**: una `Animation`. Un `Animation` simple no cambia la imagen; `name` / `lag_ratio` / `suspend_mobject_updating` / `introducer` / `use_override` / `reverse_rate_function` no tienen efecto visible (véase «No demostrable»).

#### Ejemplo: marcador de posición de la clase base durante 2.0 segundos

Un `Animation` vacío ocupa 2.0 segundos sin cambiar nada: el cuadrado verde no se mueve en absoluto, que es exactamente cómo se usa como marcador de posición en una línea de tiempo.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimationDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-Animation", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        lab = Text("Animation(sq, run_time=2.0, rate_func=linear)  # placeholder",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # etiqueta de firma
        sq = Square(side_length=1.3, color=GREEN).set_fill(GREEN, 0.5).next_to(lab, DOWN, buff=0.6)   # el cuadrado verde que se queda quieto como marcador de posición
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), run_time=0.9)   # la etiqueta y el cuadrado aparecen con fundido
        win.play(Animation(sq, run_time=2.0, rate_func=linear))   # parámetro "mobject" / "run_time" / "rate_func": ocupa 1,3.2 segundos
        win.play(Wait(1.6))   # pausa de 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `Animation(sq, run_time=2.0, rate_func=linear)` interpola el cuadrado verde de vuelta a sí mismo en cada fotograma. No sucede nada en la pantalla y la línea de tiempo realmente transcurre 2.0 segundos.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-animation.mp4" controls width="560"></video>

## Las rate functions de un vistazo

`rate_func` es un parámetro común de todas las animaciones (véase [Parámetros comunes](../Comunes/01-Ciclo-de-vida-de-la-animación-y-parámetros-comunes-del-constructor.md) para la sintaxis y los valores por defecto).

La misma animación de traslación se compara con las 8 rate functions más usadas a la vez: primero se ejecuta la familia de 4 de suavizado/impulso, luego se restablecen los mismos puntos y se ejecuta la familia de 4 de ida y vuelta/sobrepaso.

#### Ejemplo: la misma animación de traslación × 8 rate functions

Cuatro puntos de colores ejecutan la misma `dot.animate(run_time=1.8, rate_func=F).shift(RIGHT*6.4)`, cambiando solo `rate_func`: el primer lote `linear` / `smooth` / `rush_into` / `rush_from`, y tras el restablecimiento el segundo lote `there_and_back` / `exponential_decay` / `squish(.35,.65)` / `wiggle`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-rate_func", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        cols = [RED, BLUE, GREEN, ORANGE]
        names1 = ["linear", "smooth", "rush_into", "rush_from"]
        funcs1 = [linear, smooth, rush_into, rush_from]
        lab1 = Text("dot.animate(run_time=2.9, rate_func=F).shift(RIGHT*6.4)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # etiqueta de firma
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # la etiqueta aparece con fundido desde abajo
        tracks = VGroup()
        labels1 = VGroup()
        dots1 = []
        for i, nm in enumerate(names1):
            y = 0.55 - i * 1.15
            labels1.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * y))
            trk = Line(LEFT * 3.2 + UP * y, RIGHT * 3.2 + UP * y, stroke_width=2, color=GREY_B)
            trk.set_stroke(opacity=0.4)
            tracks.add(trk)
            dots1.append(Dot(radius=0.12, color=cols[i]).move_to(trk.get_start()))
        win.play(FadeIn(labels1), FadeIn(tracks), FadeIn(VGroup(*dots1)), run_time=0.9)   # las cuatro pistas se colocan en su sitio
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs1)])   # parámetro "rate_func" x4: se ejecutan juntos para separar las posiciones
        win.play(Wait(0.9))   # pausa para ver el resultado
        win.play(FadeOut(lab1), FadeOut(labels1), run_time=0.8)   # cambiar la etiqueta
        for d in dots1:   # devolverlos al inicio sin animación: cambiar los atributos directamente
            d.move_to(LEFT * 3.2 + UP * d.get_center()[1])
        names2 = ["there_and_back", "exponential_decay", "squish(.35,.65)", "wiggle"]
        funcs2 = [there_and_back, exponential_decay, squish_rate_func(linear, 0.35, 0.65), wiggle]
        labels2 = VGroup()
        for i, nm in enumerate(names2):
            labels2.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * (0.55 - i * 1.15)))
        lab2 = Text("reset: 4 more rate_funcs (round-trip / overshoot)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # etiqueta de firma del segundo lote
        win.play(FadeIn(lab2, shift=DOWN), FadeIn(labels2), run_time=0.8)   # la etiqueta del segundo lote aparece con fundido
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs2)])   # parámetro "rate_func" x4: ida y vuelta / decaimiento / squish / oscilación
        win.play(Wait(1.6))   # pausa de 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: cuatro puntos de colores en cuatro pistas ejecutan **la misma** animación de traslación, cambiando solo `rate_func` y comenzando a la vez, de modo que las posiciones se separan de inmediato:

- `linear` velocidad constante en el tramo intermedio;
- `smooth` lento en ambos extremos;
- `rush_into` lento al entrar, rápido al salir;
- `rush_from` rápido al entrar, lento al salir.

Luego los mismos puntos se devuelven al inicio sin animación y se ejecuta el segundo lote:

- `there_and_back` vuelve al inicio;
- `exponential_decay` llega de golpe hasta el final en un solo paso;
- `squish_rate_func(linear, .35, .65)` rápido en el medio, lento en ambos extremos;
- `wiggle` oscila de un lado a otro con un sobrepaso.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-ratefunc.mp4" controls width="560"></video>

> Nota:
>
> - `squish_rate_func(linear, 0.35, 0.65)` es el idioma «la llamada devuelve una función» — llámela primero para obtener la función envuelta y luego pásela.
> - `rate_func` es para **animaciones con desplazamiento**; usarla en `Wait` no tiene efecto visible.

---

Véase también: [parámetros de play y wait](../Comunes/02-Parámetros-de-Scene.play-wait-pause-wait_until.md) · [Succession](../Composición/02-Succession-reproducción-secuencial.md) · [Animaciones con updater](../Animaciones-con-updaters/01-Animaciones-updater-y-herramientas-updater-UpdateFromFunc-y-similares.md)
