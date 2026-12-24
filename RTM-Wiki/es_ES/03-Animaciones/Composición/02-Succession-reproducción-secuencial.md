# Succession: reproducción secuencial

La segunda mitad de «8. Composición de animaciones» del manual: una composición serial en la que una animación termina antes de que se reproduzca la siguiente, con solo una animación hija ejecutándose a la vez. Utiliza la implementación propia de RTM y se ha verificado que renderiza; `Wait` se puede usar directamente como animación hija para dejar un espacio en blanco.

## Parámetros

### Succession

```python
Succession(*animations, lag_ratio=1, **kwargs)
```

Hereda de `Succession(AnimationGroup)`, fuente `animation/composition.py`. **Una termina antes de que se reproduzca la siguiente** (`lag_ratio` tiene un valor predeterminado fijo de `1`, es decir, sucesión del 100 %), se usa para organizar un orden narrativo: esperar → añadir → esperar → transformar…, reuniendo varias acciones en un solo `play`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | animaciones hijas (las listas/generadores se aplanan automáticamente; cada una pasa por `prepare_animation`). **Qué se puede pasar**: cualquier animación, un constructor `.animate` y `Wait` |
| `lag_ratio` | `float` | `1` | valor predeterminado fijo de sucesión del 100 %; establézcalo por debajo de 1 para permitir que las animaciones adyacentes se superpongan. El `Succession` propio de RTM ahora hereda el `AnimationGroup` de RTM, por lo que este parámetro surte efecto |
| `**kwargs` | `Any` | — | igual que `AnimationGroup`: `group`, `run_time=None`, `rate_func=linear` y los parámetros comunes de `Animation`; ahora se acepta `run_time`: cuando no es `None`, estira todo el eje serial proporcionalmente (`None` = la suma de los `run_time` de las animaciones hijas) |

> **Devuelve**: una `Animation` (pásala a `play`).

> `Wait` (ya admitido) puede entrar directamente en la línea temporal de `Succession` como animación hija para dejar un espacio en blanco entre dos acciones; la clase base `Animation` también se puede instanciar directamente como relleno (véase [Wait, rate y velocidad](../Espera-y-velocidad/01-Espera-rate-y-velocidad-Wait-ChangeSpeed-Animation.md)).
>
> Para las conclusiones medidas sobre `AnimationGroup` y `LaggedStart`/`LaggedStartMap`, véase [01-AnimationGroup-y-proporciones-de-retardo-LaggedStart-LaggedStartMap](01-AnimationGroup-y-proporciones-de-retardo-LaggedStart-LaggedStartMap.md).

#### Ejemplo: mover → mover → en blanco → recolorear, cuatro segmentos programados en un solo play

Tres cuadrados se alinean, y un solo `play` programa los cuatro segmentos «mover → mover → en blanco con `Wait` → recolorear» en la línea temporal serial.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02-Succession", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("Succession(sq1.animate.move_to(sq2),", font_size=30, color=GREY_B)
        l2 = Text("           sq2.animate.move_to(sq3), Wait(1.2),", font_size=30, color=GREY_B)
        l3 = Text("           sq3.animate(run_time=1.5).set_color(RED))", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiquetas de firma
        sq1 = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.6 + DOWN * 2.1)   # cuadrado azul
        sq2 = Square(side_length=1.1, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.1)   # cuadrado verde
        sq3 = Square(side_length=1.1, color=GREY_B).shift(RIGHT * 3.6 + DOWN * 2.1)   # cuadrado gris
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(sq1, sq2, sq3)), run_time=0.9)   # las etiquetas y los cuadrados aparecen con fundido
        win.play(Succession(                                      # parámetro "*animations" (4 animaciones hijas)
            sq1.animate(run_time=1.7).move_to(sq2.get_center()),
            sq2.animate(run_time=1.7).move_to(sq3.get_center()),
            Wait(1.2),                                            # parámetro "*animations" (Wait usado directamente como segmento vacío)
            sq3.animate(run_time=1.5).set_color(RED),
        ))
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el cuadrado azul se mueve a la posición del cuadrado verde (1 segundo), luego el cuadrado verde se mueve a la posición del cuadrado gris (1 segundo), después `Wait(0.6)` deja un espacio en blanco durante 0.6 segundos y, finalmente, el cuadrado gris se vuelve rojo a lo largo de 0.8 segundos.

Los cuatro segmentos se reúnen en un solo `play`; solo se mueve un segmento pequeño a la vez, por lo que el orden es absolutamente fiable (compárese con el comportamiento paralelo/escalonado de `AnimationGroup`). Cuando no se pasa un `run_time` a nivel de grupo, la duración total es la suma de los `run_time` de las animaciones hijas.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-succession.mp4" controls width="560"></video>

> Nota: cuando a `Succession` no se le da un `run_time` a nivel de grupo, la duración total = la **suma** de los `run_time` de las animaciones hijas; pasar `run_time` estira todo el eje serial proporcionalmente. `Wait` puede pasarse simplemente como animación hija. Si quiere que las animaciones hijas **se superpongan**, establezca `lag_ratio` por debajo de 1, o cambie a `AnimationGroup(lag_ratio=0.5)` / `LaggedStart`.

#### Ejemplo: rate_func=smooth aplicado a toda la línea temporal serial

Dos círculos se mueven hacia arriba uno tras otro; el `rate_func=smooth` a nivel de grupo se aplica a toda la línea temporal serial.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionRateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02-SuccessionRateFunc", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("Succession(a.animate.shift(UP), b.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("           rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiquetas de firma
        a = Circle(radius=0.55, color=RED).set_fill(RED, 0.5).shift(LEFT * 2.2 + DOWN * 2.3)   # círculo rojo
        b = Circle(radius=0.55, color=BLUE).set_fill(BLUE, 0.5).shift(RIGHT * 2.2 + DOWN * 2.3)   # círculo azul
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(a, b)), run_time=0.9)   # las etiquetas y los círculos aparecen con fundido
        win.play(Succession(                                      # parámetro "rate_func" (aplicado a toda la línea temporal serial)
            a.animate(run_time=1.7).shift(UP * 1.6),
            b.animate(run_time=1.7).shift(UP * 1.6),
            rate_func=smooth,
        ))
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: dos círculos se mueven hacia arriba uno tras otro, y `smooth` actúa como el `rate_func` **a nivel de grupo** sobre toda la línea temporal serial: el inicio y el final del conjunto tienen entrada y salida suavizadas y la unión intermedia también es suave, en lugar de que cada animación hija se suavice una vez por su cuenta.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-ratefunc.mp4" controls width="560"></video>

> Nota: el `rate_func` a nivel de grupo actúa sobre **toda la línea temporal serial** (suavizado al inicio/final, transiciones suaves en las uniones); para ajustar el ritmo de una animación hija, escriba `rate_func` en el constructor propio de esa animación hija.

### Diferencia con los ratios de lag

| | `Succession` | `AnimationGroup(lag_ratio=...)` | `LaggedStart` |
| --- | --- | --- | --- |
| Ritmo predeterminado | `lag_ratio=1`, totalmente serial | `lag_ratio=0`, totalmente paralelo | `lag_ratio=0.05`, ligero escalonamiento |
| En cualquier instante | solo una animación hija | todas / superpuestas según el ratio | en su mayoría superpuestas |
| Uso típico | orden narrativo, explicación paso a paso | acciones en paralelo, composición general | aparición en cascada una por una |

No demostrado: `lag_ratio` — admitido, no demostrado aquí; `run_time` — admitido (cuando no es `None`, estira todo el eje serial proporcionalmente), no demostrado aquí (los ejemplos no lo pasan, por lo que el valor predeterminado es la suma de los `run_time` de las animaciones hijas).

---

Véase también: [AnimationGroup y ratios de lag](01-AnimationGroup-y-proporciones-de-retardo-LaggedStart-LaggedStartMap.md) · [Wait, rate y velocidad](../Espera-y-velocidad/01-Espera-rate-y-velocidad-Wait-ChangeSpeed-Animation.md) · [Animaciones con updater](../Animaciones-con-updaters/01-Animaciones-updater-y-herramientas-updater-UpdateFromFunc-y-similares.md)
