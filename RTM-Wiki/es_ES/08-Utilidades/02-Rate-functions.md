# Rate functions

Una rate function asigna el progreso de la animación `t ∈ [0, 1]` al progreso real `f(t)`; se pasa mediante `play(..., rate_func=...)`: el mismo desplazamiento con una curva distinta se siente completamente diferente.

Las funciones comunes se exportan en el nivel superior (`rate_func=smooth`); los easings estándar `ease_*` **no se exportan**, así que debe escribir `rate_func=rate_functions.ease_out_bounce`. Los parientes cercanos como `smoothstep` / `smootherstep` y la familia `ease_*` pasan por el fallback genérico, que RTM renderiza con evaluación punto por punto (`use_vectorized=False`; la implementación escalar es igual de segura).

Los tres ejemplos dibujan, respectivamente, «cuatro curvas comunes», «cuatro curvas decoradas» y «un movimiento × cuatro rates»; todos se han renderizado en RTM.

> **Actualización del 2026-10-17 (recuento unificado)**: en manim 0.21 el módulo `manim.utils.rate_functions` **define 50 nombres** = **47 rate functions** (`__all__` enumera 17 explícitamente + la familia completa `ease_*` de 30 tomada como atributos del módulo) + 2 decoradores (`unit_interval` / `zero`) + 1 `Protocol` (`RateFunction`); coincide punto por punto con las cuatro secciones de esta página: 12 + 5 + 30 + 3 = 50. `real_time_manim` exporta **17** de ellos en el nivel superior (12 comunes + 5 especiales/de fábrica); los 30 `ease_*` y los decoradores/`Protocol` no están en el nivel superior y necesitan el prefijo `rate_functions.`.

## `rate_func` (el parámetro de animación de `play`)

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | `smooth` | Puede ser: una función común de nivel superior (`linear`, `smooth`, `rush_into`, …), el producto de una fábrica (`squish_rate_func(smooth, 0.2, 0.8)`) o un easing estándar `rate_functions.ease_*`; entrada `t ∈ [0, 1]`, salida el progreso real (**puede salirse de 0-1**: está bien para movimientos, pero no use funciones con sobrepaso para propiedades del tipo `set_opacity`) |

#### Ejemplo: un movimiento × cuatro rates

Cuatro carriles dibujan exactamente la misma pista de movimiento; en un pequeño recuadro a la izquierda de cada pista hay una miniatura de la curva de rate de ese carril, y cuatro puntos del mismo color parten juntos: solo difiere `rate_func`, y sus posiciones se separan de inmediato; el punto de `there_and_back` incluso vuelve al inicio al final.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateMotionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" con la ventana RTM llamada "win"
        title = Text("02-rate_func on a shift", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribe el título

        names = ["linear", "smooth", "rush_into", "there_and_back"]   #una rate por carril
        funcs = [linear, smooth, rush_into, there_and_back]
        cols = [GREY_B, BLUE, GREEN, RED]
        xs0, xs1 = -2.4, 6.0   #inicio y fin de la pista de movimiento (idénticos para los cuatro)
        mx0, mx1 = -5.0, -3.0   #extensión horizontal del pequeño recuadro de la curva a la izquierda
        lanes, dots = [], []
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            y = 1.9 - i * 1.2   #coordenada y de cada carril
            box = Rectangle(width=mx1 - mx0, height=1.0, stroke_width=1)
            box.set_stroke(GREY_B, 1, opacity=0.5).set_fill(opacity=0)   #pequeño recuadro hueco como área de trazado
            box.move_to([(mx0 + mx1) / 2, y, 0])
            lab = Text(nm, font_size=15, color=c).next_to(box, LEFT, buff=0.25)   #nombre del carril a la izquierda del recuadro de la curva

            def g(u, f=f):   #dibuja la rate function de este carril dentro del recuadro (x 0→1, y 0→1)
                t = (u - mx0) / (mx1 - mx0)
                v = f(t)
                v = 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)   #recorta los valores fuera de rango al borde del recuadro
                return y + (v - 0.5) * 0.8   #f=0 → parte inferior del recuadro, f=1 → parte superior

            curve = FunctionGraph(g, x_range=[mx0, mx1, (mx1 - mx0) / 40],
                                  color=c, stroke_width=3)   #miniatura de la curva de rate de este carril
            trk = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            trk.set_stroke(opacity=0.4)   #pista de movimiento (línea gris translúcida)
            dot = Dot([xs0, y, 0], radius=0.13, color=c)   #punto inicial, del mismo color que la curva
            lanes += [box, lab, curve, trk]
            dots.append((dot, y, f))
        note = Text("same shift, only rate_func differs", font_size=19, color=YELLOW).to_edge(DOWN)   #nota inferior
        win.play(FadeIn(VGroup(*lanes)), FadeIn(note), run_time=1.0)   #los cuatro carriles y la nota se asientan en su sitio
        self.add(*[d for d, _, _ in dots])   #añade los cuatro puntos a la escena (todos parten del extremo izquierdo de la pista)
        win.play(*[d.animate(run_time=2.5, rate_func=f).move_to([xs1, y, 0])
                   for d, y, f in dots])   #el parámetro "rate_func": un movimiento × cuatro rates que parten juntos
        win.play(Wait(1.6))   #espera 0,1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: los cuatro carriles tienen pistas, puntos de partida y duraciones idénticas; la única variable es el `rate_func` que se pasa a `animate`:

- `linear` lo recorre a velocidad constante;
- `smooth` es lento en ambos extremos y rápido en el medio;
- `rush_into` arranca extremadamente lento y esprinta al final;
- `there_and_back` va hasta el final y regresa al inicio.

La curva del mismo color de cada recuadro es la forma de `f(t)` de ese carril; la posición en vivo del punto coincide fotograma a fotograma con la altura de la curva.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-motion.mp4" controls width="560"></video>

> Nota:
>
> - `rate_func` recibe una función **progreso→progreso**, no una marca de tiempo de easing.
> - Funciones como `there_and_back` / `wiggle` vuelven a cero al final de la animación, lo que en un movimiento se ve como «regreso al inicio»; usarlas para gobernar propiedades estrictas 0-1 como `set_fill(opacity=...)` da un comportamiento incorrecto.

## Rate functions comunes (utilizables directamente en el nivel superior) (12)

| Función | RTM | Frecuencia | Forma de la curva |
| --- | --- | --- | --- |
| `linear` | — | 🔴 | recta identidad `y = t`, velocidad constante |
| `smooth` | — | 🔴 | sigmoide en forma de S (`inflection=10`), inicio y final suaves — **valor por defecto de Manim para la mayoría de las animaciones** |
| `smoothstep` | — | 🟡 | `3t²−2t³`, primera derivada 0 en los extremos, el SmoothStep clásico |
| `smootherstep` | — | 🟡 | `6t⁵−15t⁴+10t³`, primera y segunda derivadas 0 en los extremos, más suave que smoothstep |
| `smoothererstep` | — | ⚪ | versión suave de tercer orden (hasta la tercera derivada nula), la forma en S más suave |
| `there_and_back` | — | 🔴 | ida y vuelta: 0→1→0, más rápida en el punto medio, buena para «rebotar y reiniciar» |
| `there_and_back_with_pause` | — | 🟡 | como la anterior, pero se detiene en el extremo durante `pause_ratio=1/3` del tiempo antes de volver |
| `exponential_decay` | — | 🔴 | `1−e^(−t/0.1)`: se lanza casi instantáneamente y luego una larga cola converge; buena para «entrar volando y asentarse» |
| `rush_into` | — | 🟡 | curva acelerada: inicio muy lento, carga fuerte hacia el final (parada brusca) |
| `rush_from` | — | 🟡 | curva desacelerada: inicio fuerte, asentamiento suave |
| `slow_into` | — | ⚪ | cuarto de círculo `sqrt(1−(1−t)²)`: arranca a plena velocidad y decae a 0 (sin ease-in) |
| `double_smooth` | — | ⚪ | un `smooth` en cada mitad; una breve «pausa» cerca del punto medio |

#### Ejemplo: curvas de cuatro rate functions comunes

En un sistema de coordenadas con el progreso `t` en el eje x y el progreso real `f(t)` en el eje y, se dibujan una a una las cuatro curvas `linear`, `smooth`, `rush_into` y `rush_from`, con una leyenda del mismo color a la derecha: cuando `f(t)` está por encima de la diagonal, la animación se adelanta; por debajo, se atrasa.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveCommonDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" con la ventana RTM llamada "win"
        title = Text("02-common rate_funcs", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribe el título

        x0, x1, y0, y1 = -4.25, 2.45, -2.95, 0.45   #área de trazado: t de izquierda a derecha, f(t) de abajo arriba
        lo, hi = -0.05, 1.05   #rango vertical de visualización (margen del 5% en cada extremo)

        def plot(f, color):   #dibuja una rate function como curva: lleva la x de pantalla de vuelta a t y luego mapea f(t) al área de trazado
            def g(u):
                t = (u - x0) / (x1 - x0)   #x de pantalla → progreso t
                y = f(t)   #progreso real que da la rate function
                if y < lo:
                    y = lo   #recorta los valores fuera de rango (wiggle del ejemplo 2 se sale de 0-1)
                elif y > hi:
                    y = hi
                return y0 + (y - lo) / (hi - lo) * (y1 - y0)   #mapea a una coordenada y de la escena
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   #eje x: progreso t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   #eje y: progreso real f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   #nombre del eje x
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   #nombre del eje y
        l0 = Text("0", font_size=18, color=GREY_B).next_to([x0, y0, 0], DOWN, buff=0.15)   #marca del origen
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   #marca t=1
        l1f = Text("1", font_size=18, color=GREY_B).next_to([x0, y1, 0], LEFT, buff=0.15)   #marca f(t)=1
        win.play(FadeIn(VGroup(xax, yax, lt, lf, l0, l1t, l1f)), run_time=0.9)   #primero se colocan los ejes

        names = ["linear", "smooth", "rush_into", "rush_from"]   #cuatro rate functions comunes
        funcs = [linear, smooth, rush_into, rush_from]
        cols = [GREY_B, BLUE, GREEN, RED]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   #la i-ésima curva
            lab = Text(nm, font_size=17, color=c)
            lab.move_to([x1 + 0.9 + lab.width / 2, 0.25 - i * 0.75, 0])   #same-color legend on the right
            win.play(Create(g), run_time=1.2)   #dibuja cada curva por turno
            win.play(FadeIn(lab), run_time=0.7)   #luego añade su nombre
        win.play(Wait(1.6))   #espera 0,1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: primero dispone el sistema de coordenadas «t en horizontal, f(t) en vertical» y luego dibuja una a una las cuatro rate functions comunes:

- la `linear` gris es la diagonal (velocidad constante);
- la `smooth` azul es la forma en S, suave en los extremos y empinada en el medio;
- la `rush_into` verde se mantiene por debajo de la diagonal todo el tiempo (inicio lento, se recupera después);
- la `rush_from` roja es lo contrario (inicio rápido, final rezagado).

Las cuatro curvas comparten un contenedor `plot`: la coordenada x de la pantalla se asigna de nuevo a `t`, y `f(t)` se asigna luego de forma lineal al área del gráfico. El sistema de coordenadas se reduce a `(-4.25..2.45) × (-2.95..0.45)`, y la leyenda de la derecha se alinea de forma coherente con un espacio respecto a los extremos de las curvas, de modo que toda la composición queda centrada y ya no toca los bordes ni se superpone a las curvas.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_common.mp4" controls width="560"></video>

> Nota:
>
> - Las 12 funciones comunes como `linear` / `smooth` se exportan directamente en el nivel superior de `manim`; tanto `from manim import linear` como `from manim.utils.rate_functions import linear` funcionan.
> - La familia `smoothstep`, cuando no se lista aparte, pasa por el fallback genérico con evaluación punto por punto (`use_vectorized=False`); la forma de la curva es idéntica, pero no toma la ruta rápida vectorizada.

## Funciones especiales y de fábrica (5)

| Función | RTM | Frecuencia | Forma de la curva y uso |
| --- | --- | --- | --- |
| `running_start(t, pull_factor=-0.5)` | — | 🟡 | tira **hacia atrás** un poco primero y luego se lanza al final: una sensación elástica de «anticipación» |
| `wiggle(t, wiggles=2)` | — | 🟡 | `there_and_back × sin(wiggles·π·t)`, oscila entre 0 y 1 `wiggles` veces |
| `lingering` | — | ⚪ | lineal en `[0, 0.8]` y luego se queda quieta el último 20% (final que se demora) |
| `not_quite_there(func=smooth, proportion=0.7)` | — | 🟡 | **fábrica**: alcanza solo `proportion` × el resultado de `func`, siempre «no del todo allí» |
| `squish_rate_func(func, a=0.4, b=0.6)` | — | 🔴 | **fábrica**: comprime `func` en el intervalo de tiempo `[a, b]`, manteniendo 0 antes y 1 después |

#### Ejemplo: curvas de fábrica / de ida y vuelta / de easing estándar

Cuatro rate functions «decoradas» en el mismo sistema de coordenadas:

- `squish_rate_func(smooth, 0.2, 0.8)` comprime la curva en S a 0.2-0.8;
- `wiggle(t, 3)` oscila tres veces;
- `lingering` se demora al final;
- `rate_functions.ease_out_bounce` es una pelota que rebota al aterrizar.

Este grupo se sale de 0-1, así que el rango del eje y se amplía a −1.1-1.4.

```python
from real_time_manim import (
    Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, FunctionGraph,
    BLUE, GREEN, RED, YELLOW, TEAL, PURPLE, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, Create,
)
from real_time_manim import rate_functions
from real_time_manim import (
    exponential_decay, linear, lingering, rush_from, rush_into,
    smooth, squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveFactoryDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" con la ventana RTM llamada "win"
        title = Text("02-squish / wiggle / ease", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribe el título

        x0, x1, y0, y1 = -4.85, 1.85, -2.95, 0.45   #área de trazado
        lo, hi = -1.1, 1.4   #este grupo se sale de 0-1 (wiggle oscila, ease retrocede), así que se amplía el rango

        def ypos(v):   #convierte un valor de f en una coordenada y de la escena (para las etiquetas de las marcas)
            return y0 + (v - lo) / (hi - lo) * (y1 - y0)

        def plot(f, color):   #igualmente, dibuja una rate function como curva
            def g(u):
                t = (u - x0) / (x1 - x0)   #x de pantalla → progreso t
                y = f(t)   #progreso real que da la rate function
                if y < lo:
                    y = lo   #recorta a los límites de visualización
                elif y > hi:
                    y = hi
                return ypos(y)
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   #eje x: progreso t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   #eje y: progreso real f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   #nombre del eje x
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   #nombre del eje y
        ticks = VGroup(*[Text(v, font_size=17, color=GREY_B).next_to([x0, ypos(float(v)), 0], LEFT, buff=0.15)
                         for v in ("1", "0", "-1")])   #tres marcas del eje y: 1 arriba, 0 en medio, -1 abajo
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   #marca t=1
        win.play(FadeIn(VGroup(xax, yax, lt, lf, ticks, l1t)), run_time=0.9)   #primero se colocan los ejes

        names = ["squish(smooth, .2, .8)", "wiggle(t, 3)", "lingering", "ease_out_bounce"]   #cuatro rate functions «decoradas»
        funcs = [squish_rate_func(smooth, 0.2, 0.8), lambda t: wiggle(t, 3),
                 lingering, rate_functions.ease_out_bounce]
        cols = [PURPLE, RED, YELLOW, TEAL]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   #la i-ésima curva
            lab = Text(nm, font_size=16, color=c)
            lab.move_to([x1 + 0.9 + lab.width / 2, 0.25 - i * 0.75, 0])   #same-color legend on the right
            win.play(Create(g), run_time=1.2)   #dibuja cada curva por turno
            win.play(FadeIn(lab), run_time=0.7)   #luego añade su nombre
        win.play(Wait(1.6))   #espera 0,1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: cada una de las cuatro curvas es una «decoración».

- la morada es el producto de la fábrica `squish_rate_func(smooth, 0.2, 0.8)`: la curva en S que antes abarcaba todo el rango queda comprimida en 0.2-0.8 (horizontal en ambos extremos);
- la `wiggle(t, 3)` roja oscila tres veces entre 0 y 1;
- la `lingering` amarilla completa el 80% y luego se queda quieta;
- la `ease_out_bounce` de color teal es el rebote de aterrizaje de los easings estándar: se pasa de 1 y rebota de vuelta.

Juntos, los cuatro muestran que una función de tasa no tiene por qué ser un nombre predefinido: se puede crear una al instante con una fábrica, e incluso puede superar 0-1. El diseño también se vuelve a centrar para los nombres más largos de la derecha (`(-4.85..1.85) × (-2.95..0.45)`), con los nombres alineados a la izquierda y un espacio con respecto a los extremos de la curva, de modo que nada se superponga a una curva ni se salga de la pantalla.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_factory.mp4" controls width="560"></video>

> Nota:
>
> - `squish_rate_func` es una **fábrica**: hay que llamarla (`squish_rate_func(smooth, 0.2, 0.8)` devuelve una función nueva); escribir `rate_func=squish_rate_func` pasa la fábrica misma y falla solo en tiempo de ejecución.
> - `ease_out_bounce` no se exporta en el nivel superior; escriba el nombre completo `rate_functions.ease_out_bounce`.

## Easings estándar `rate_functions.ease_*` (30, de easings.net)

> 10 familias × 3 tipos (`_in` ease-in / `_out` ease-out / `_in_out` ambos extremos), **todas deben llevar el prefijo `rate_functions.`**; el ejemplo 2 ya incluye `ease_out_bounce` (rebote de aterrizaje), y el resto de esa familia se dibuja exactamente igual.

| Familia | Ease-in `ease_in_*` | Ease-out `ease_out_*` | Ease-in-out `ease_in_out_*` | Carácter de la familia |
| --- | --- | --- | --- | --- |
| `_sine` | aceleración sinusoidal de inicio lento | desaceleración sinusoidal de final lento | lenta en ambos extremos, rápida en el medio | la más suave, sin sobrepaso |
| `_quad` | inicio con aceleración cuadrática | desaceleración cuadrática hasta el final | cuadrática, lenta en ambos extremos | sensación básica de aceleración |
| `_cubic` | inicio cúbico (apenas se mueve al principio) | final cúbico | cúbica, lenta en ambos extremos | cuanto mayor es la potencia, más pronunciado el centro |
| `_quart` | inicio cuártico | final cuártico | cuártica, lenta en ambos extremos | como la anterior, más extrema |
| `_quint` | inicio quíntico | final quíntico | quíntica, lenta en ambos extremos | el polinomio con el inicio más plano de las 10 familias |
| `_expo` | exponencial: apenas se mueve durante el primer 90% | exponencial: llega al instante y luego afina | casi quieta en ambos extremos | el contraste más fuerte |
| `_circ` | ease-in de arco de circunferencia | ease-out de arco de circunferencia | circular, lenta en ambos extremos | una marcada sensación de ángulo recto en el límite |
| `_back` | retrocede, sobrepasa y luego vuelve | sobrepasa el objetivo y rebota una vez | retrocede una vez en cada extremo | **tiene retroceso/sobrepaso** |
| `_elastic` | oscilación elástica al inicio (puede ser negativa) | oscilación elástica de rebote al final | oscila en ambos extremos | la oscilación más marcada, puede salirse de [0,1] |
| `_bounce` | rebote inverso (como un aterrizaje reproducido al revés) | una pelota que rebota varias veces al aterrizar | rebota en ambos extremos | rebotes escalonados |

> Nota: los valores intermedios de `_back`, `_elastic` y `_bounce` se salen de `[0, 1]`; están bien para animaciones de movimiento, pero no los use para gobernar propiedades estrictas 0-1 como `set_opacity`.

## Decoradores y protocolo (de uso poco frecuente, 3)

> Estos 3 nombres **no** se exportan en el nivel superior de `manim` y necesitan el prefijo `rate_functions.`; ninguno está implementado de forma nativa en RTM (fallback genérico).

| Nombre | Tipo | Significado |
| --- | --- | --- |
| `unit_interval(func)` | decorador | garantiza `t<0 → 0`, `t>1 → 1`, llamando a la original solo dentro del intervalo; se aplica a todas las rate functions de «progreso normal» |
| `zero(func)` | decorador | garantiza que `t` fuera de `[0,1]` devuelva 0; lo usan `there_and_back` y `wiggle` para «reiniciar al final» |
| `RateFunction` | clase Protocol | para anotaciones de tipo: `def __call__(self, t: float, *args, **kwargs) -> float` |

No se demuestran: `unit_interval` / `zero` / `RateFunction` — los decoradores envuelven otras funciones y el Protocol es solo de tipos, así que un clip aparte sería idéntico fotograma a fotograma a la función original (las curvas del ejemplo 1 ya son la forma final tras aplicar `unit_interval`).

`smoothstep` / `smootherstep` / `smoothererstep` / `double_smooth` / `slow_into` / `exponential_decay` / `there_and_back_with_pause` y otras variantes en forma de S, más los 29 `ease_*` restantes, se dibujan exactamente igual que en los ejemplos 1 y 2 (con el mismo `plot`); las diferencias de forma están en la tabla anterior.

`running_start` / `not_quite_there` y otras no listadas pasan por el fallback genérico; véase la tabla para sus formas.

---

Véase también: [Colores](01-Colores-1-el-objeto-ManimColor-y-las-transformaciones-de-color.md) | [Direcciones y constantes](03-Direcciones-y-constantes-matemáticas.md)
