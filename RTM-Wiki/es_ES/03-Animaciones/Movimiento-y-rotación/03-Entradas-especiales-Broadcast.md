# Entradas especiales: Broadcast

La sección "7.4 Special entrances" del manual cubre aquí solo una clase, `Broadcast`: emite copias que se propagan anillo a anillo desde un punto focal, produciendo un efecto de onda de radar/sonar.

Renderizado verificado — `Broadcast` no está en la lista propia de exportación de animaciones de RTM; los ejemplos usan el `Broadcast` propio de manim renderizado a través de la línea de tiempo de RTM, con el parche `_spec.Broadcast` de RTM haciéndolo funcionar. Cada conjunto de parámetros tiene su propio clip.

## Parámetros

### Broadcast

```python
Broadcast(mobject, focal_point=ORIGIN, n_mobs=5, initial_opacity=1, final_opacity=0,
          initial_width=0.0, remover=True, lag_ratio=0.2, run_time=3, **kwargs)
```

Hereda de `Broadcast(LaggedStart) ← AnimationGroup`, de `animation/specialized.py`. Desde `focal_point` **emite `n_mobs` copias de la forma que se propagan anillo a anillo**: cada copia hace `Restore` desde `initial_width` hasta su tamaño original mientras su opacidad pasa de `initial_opacity` a `final_opacity`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | la forma que se difunde (internamente se copia `n_mobs` veces, el original no se ve afectado). **acepta** cualquier objeto vectorial como `Circle`, `Dot` |
| `focal_point` | `Sequence[float]` | `ORIGIN` | el centro de emisión. **acepta** un punto de coordenadas — tanto el valor por palabra clave como el posicional surten efecto estricto (corregido 2026-10-16: un `focal_point=ORIGIN` explícito da la semántica del manual, y la forma posicional `Broadcast(mob, ORIGIN, 3)` ya no lanza `TypeError`). Cuando no se pasa, el parche de RTM sigue tomando el centro del mobject (una diferencia preexistente; el valor por defecto se deja intacto para que los renderizados existentes no cambien; ambos ejemplos lo pasan explícitamente) |
| `n_mobs` | `int` | `5` | número de copias |
| `initial_opacity` | `float` | `1` | opacidad inicial (0–1) |
| `final_opacity` | `float` | `0` | opacidad final (0–1) |
| `initial_width` | `float` | `0.0` | ancho inicial (`0` empieza desde un punto, `0.2` empieza desde un círculo pequeño) |
| `remover` | `bool` | `True` | eliminar las copias al terminar |
| `lag_ratio` | `float` | `0.2` | proporción de escalonamiento entre anillos (cuanto mayor, más "uno tras otro") |
| `run_time` | `float` | `3` | duración total |
| `**kwargs` | `Any` | — | se reenvía a `LaggedStart`/`AnimationGroup` (p. ej. `rate_func`) |

> **Devuelve**: `Animation` (pásala a `play` para reproducirla). Se apoya en `LaggedStart` — RTM igualmente la renderiza con la clase propia de manim (véanse las mediciones en [Composición](../Composición/01-AnimationGroup-y-proporciones-de-retardo-LaggedStart-LaggedStartMap.md)).

#### Ejemplo: una onda de radar de 6 anillos que se propaga desde el punto focal hasta la transparencia

Un anillo verde azulado se copia 6 veces; las copias escalan de forma escalonada desde un círculo pequeño y se desvanecen, dando anillo tras anillo de onda que se propaga hacia fuera.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana de RTM
        win.scene = self   # vincular la ventana de manim llamada "self" a la ventana de RTM llamada "win"
        title = Text("03-Broadcast", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("Broadcast(ring, focal_point=ORIGIN, n_mobs=6,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.3, run_time=3.7)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma
        focal = Dot(point=DOWN * 1.4, radius=0.07, color=TEAL_A)   # centro de emisión
        ring = Circle(radius=2.0, color=TEAL_A).move_to(focal)   # el anillo que se difunde
        win.play(FadeIn(sig, shift=DOWN), FadeIn(focal), run_time=0.9)   # aparecer la etiqueta y el punto focal
        win.play(Broadcast(ring, focal_point=focal.get_center(), n_mobs=6,   # parámetro "focal_point / n_mobs"
                           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,   # parámetro "opacity / initial_width"
                           lag_ratio=0.3, run_time=3.7))   # parámetro "lag_ratio / run_time"
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana de RTM
```

Qué hace este código: coloca un anillo grande sobre un punto focal verde azulado en la parte inferior del fotograma, y `Broadcast` lo copia 6 veces; cada copia escala desde el círculo pequeño de `initial_width=0.2` de vuelta a su tamaño completo, escalonada por `lag_ratio=0.3`, mientras su opacidad se desvanece de 1 a 0 — anillo tras anillo de onda de radar que se propaga hacia fuera.

`remover=True` limpia las copias al terminar, dejando solo el punto focal.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast.mp4" controls width="560"></video>

> Nota: cuando no se pasa `focal_point`, el valor por defecto sigue siendo el centro del mobject (una diferencia preexistente de RTM, que se deja intacta para que los renderizados existentes no cambien); solo un valor **explícito** coincide con la semántica del manual — y ahora tanto los valores por palabra clave como los posicionales surten efecto estricto (ambos ejemplos lo pasan explícitamente por palabra clave).

#### Ejemplo: un conjunto de comparación con un punto focal distinto, menos anillos y un final semitransparente

El segundo conjunto de parámetros: 4 anillos, un inicio más ancho, terminando al 40 % de opacidad, un escalonamiento más amplio y `rate_func=smooth`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastTunedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana de RTM
        win.scene = self   # vincular la ventana de manim llamada "self" a la ventana de RTM llamada "win"
        title = Text("03-BroadcastTuned", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("Broadcast(ring, focal_point=SPOT, n_mobs=4,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.5, run_time=3.4, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma
        spot = Dot(point=LEFT * 2.6 + DOWN * 1.4, radius=0.09, color=GREY_B)   # el nuevo centro de emisión
        ring = Circle(radius=1.5, color=TEAL_A).move_to(spot)   # un anillo más pequeño
        win.play(FadeIn(sig, shift=DOWN), FadeIn(spot), run_time=0.9)   # aparecer la etiqueta y el punto focal
        win.play(Broadcast(ring, focal_point=spot.get_center(), n_mobs=4,   # parámetro "n_mobs=4" (menos anillos)
                           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,   # parámetro "opacity / initial_width" (final semitransparente)
                           lag_ratio=0.5, run_time=3.4, rate_func=smooth))   # parámetro "lag_ratio / rate_func"
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana de RTM
```

Qué hace este código: el punto focal se desplaza al punto gris de la izquierda del fotograma, el radio del anillo pasa a 1.5 y se cambia todo el conjunto de parámetros:

- solo 4 anillos;
- el inicio ya tiene medio anillo de ancho (`initial_width=0.5`);
- se detiene al 40 % de opacidad al final;
- el escalonamiento se amplía a `lag_ratio=0.5`;
- `rate_func=smooth`.

Las ondas son menos numerosas, más lentas y "más tenues". Vistos en paralelo, los dos ejemplos muestran qué hace por sí solo cada parámetro de la tabla anterior.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast_tuned.mp4" controls width="560"></video>

No demostrado: el `remover` de `Broadcast` — sin vídeo: lo que se elimina al final son las copias internas, que son indistinguibles en pantalla una vez `final_opacity=0`. La sección del manual no tiene otras entradas.

> **Actualización del 2026-10-16**: el valor por defecto de `focal_point` sigue siendo el centro del mobject (una diferencia preexistente de RTM; el valor por defecto no cambia para que los renderizados existentes sigan igual), pero un valor explícito ahora surte efecto estricto — la palabra clave `focal_point=ORIGIN` da la semántica del manual, y la forma posicional `Broadcast(mob, ORIGIN, 3)` ya no lanza `TypeError` sin más (antes fallaba).

---

Véase también: [AnimationGroup y las proporciones de retardo (lag ratios)](../Composición/01-AnimationGroup-y-proporciones-de-retardo-LaggedStart-LaggedStartMap.md) · [Animaciones de rotación](01-Animaciones-de-rotación-Rotate-y-Rotating.md)
