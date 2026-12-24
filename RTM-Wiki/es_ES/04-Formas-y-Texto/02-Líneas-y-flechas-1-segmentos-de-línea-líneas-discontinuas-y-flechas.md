# Líneas y flechas (1): segmentos de línea, líneas discontinuas y flechas

Las «líneas» y las «flechas» son dos tipos de bloques de construcción básicos: la familia `Line` (líneas rectas, curvas, discontinuas, tangentes, codos en ángulo recto) y la familia `Arrow` (flechas de una / dos puntas, vectores). Todas estas clases están definidas en `mobject/geometry/line.py` y todas aceptan estilos de relleno y trazo (véase [Estilos de VMobject](07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md)); las flechas también pueden cambiar la forma de su punta (véase [Puntas de flecha](02b-Líneas-y-flechas-2-la-clase-base-de-puntas-y-siete-formas-de-punta-de-flecha.md)).

En la ruta de renderizado:

- `Line` / `DashedLine` / `Arrow` usan la ruta nativa (clases del núcleo ya verificadas en renderizado, 2026-10-11);
- `TangentLine` (`line.py:413`, una subclase de `Line`) usa la `_send_line` nativa (`paint.py:996`);
- `Vector` / `DoubleArrow` (`line.py:714/819`, subclases de `Arrow`) usan la `_send_arrow` nativa (`paint.py:967`; `DoubleArrow` también tiene un `tests/test_double_arrow.py` dedicado);
- solo `Elbow` (`line.py:465`, un descendiente directo de `VMobject`) cae en el fallback genérico.

Las cuatro clases se han renderizado y verificado con los dos ejemplos.

## Parámetros

### Line, DashedLine, TangentLine (en `02-Lines-and-Arrows-lines.mp4`), Elbow (en `02-Lines-and-Arrows-lines.mp4`, fallback genérico)

```python
def __init__(self, start: Point3DLike | Mobject = [-1, 0, 0],
             end: Point3DLike | Mobject = [1, 0, 0], buff: float = 0,
             path_arc: float = 0, **kwargs: Any) -> None:  # Line

def __init__(self, *args: Any, dash_length: float = 0.05,
             dashed_ratio: float = 0.5, **kwargs: Any) -> None:  # DashedLine

def __init__(self, vmob: VMobject, alpha: float, length: float = 1,
             d_alpha: float = 1e-06, **kwargs: Any) -> None:  # TangentLine

def __init__(self, width: float = 0.2, angle: float = 0,
             **kwargs: Any) -> None:  # Elbow
```

Los segmentos de línea y las líneas discontinuas (los argumentos posicionales de `DashedLine` son los mismos que los de `Line`):

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `start` / `end` | `Point3DLike \| Mobject` | `[-1,0,0]` / `[1,0,0]` | inicio / fin; **acepta** coordenadas y también un `Mobject` (la línea se une automáticamente al objeto) |
| `buff` | `float` | `0` | recorte en ambos extremos |
| `path_arc` | `float` | `0` | ángulo (radianes) que curva el segmento hasta convertirlo en un arco; `0` es una línea recta y el signo controla la dirección de la curvatura |
| `dash_length` | `float` | `0.05` | (`DashedLine`) longitud de cada trazo sólido |
| `dashed_ratio` | `float` | `0.5` | (`DashedLine`) la **fracción sólida de un periodo de «trazo + hueco»**: `0.5` hace que trazos y huecos sean iguales, y cuanto más cerca de 1, más continuo se ve |

> **Valores devueltos de Line / DashedLine**: un objeto línea (`Line` hereda de `VMobject`). Desde 0.21 `DashedLine` solo tiene los dos parámetros de discontinuidad anteriores — no existe `num_dashes=` (no copie referencias antiguas: o se lo traga `**kwargs` o lanza una excepción).

Tangentes y ángulos rectos:

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | obligatorio | (`TangentLine`) la curva de la que se toma la tangente (sirve cualquier `VMobject`) |
| `alpha` | `float` | obligatorio | (`TangentLine`) proporción de posición a lo largo de la curva; `0` es el inicio, `1` el final y el punto medio es `0.5` |
| `length` | `float` | `1` | (`TangentLine`) longitud total del segmento tangente |
| `d_alpha` | `float` | `1e-06` | (`TangentLine`) paso de diferenciación numérica; **no lo cambie** |
| `width` | `float` | `0.2` | (`Elbow`) longitud de los dos segmentos cortos |
| `angle` | `float` | `0` | (`Elbow`) rotación total (radianes); `PI/2` lo gira 90° para cambiar la orientación |

> **Valores devueltos de TangentLine / Elbow**: un objeto de segmento recto.

#### Ejemplo: recta, curva, discontinua, más una tangente y un ángulo recto

La columna izquierda tiene cuatro líneas de arriba abajo: la línea recta por defecto, un arco curvado a partir de los mismos extremos con `path_arc=0.6`, y una línea discontinua turquesa con `dash_length=0.15`; arriba a la derecha un arco lleva una tangente roja en su punto medio, y abajo a la derecha se dibujan dos `Elbow` con `angle=0` y `angle=PI/2`.

```python
from real_time_manim import (
    Scene, Line, DashedLine, TangentLine, Elbow, Arc, Arrow, Vector, DoubleArrow,
    Text, BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, PURPLE, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, UR, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02-Line / DashedLine / TangentLine / Elbow", font_size=28, color=YELLOW)
        title.to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— Line: start y end + path_arc curva la "línea recta" ——
        ln = Line([-5.6, 2.2, 0], [0.4, 2.2, 0], stroke_width=6, color=YELLOW)   # path_arc=0 por defecto: recta
        c1 = Text("Line(start, end)", font_size=22, color=GREY_B).next_to(ln, DOWN, buff=0.15)
        win.play(Create(ln), FadeIn(c1), run_time=1.2)   # dibujar la línea recta + leyenda

        ln2 = Line([-5.6, 0.9, 0], [0.4, 0.9, 0], path_arc=0.6, stroke_width=6, color=ORANGE)   # mismos extremos, path_arc≠0 la curva hasta convertirla en un arco
        c2 = Text("Line(path_arc=0.6)", font_size=22, color=GREY_B).next_to(ln2, DOWN, buff=0.15)
        win.play(Create(ln2), FadeIn(c2), run_time=1.2)   # dibujar el arco + leyenda

        # —— DashedLine: dash_length / dashed_ratio ——
        dl = DashedLine([-5.6, -0.7, 0], [0.4, -0.7, 0], dash_length=0.15,
                       dashed_ratio=0.55, color=TEAL, stroke_width=5)   # trazo 0.15, fracción sólida 0.55
        c3 = Text("DashedLine(dash_length=0.15)", font_size=22, color=GREY_B).next_to(dl, DOWN, buff=0.15)
        win.play(Create(dl), FadeIn(c3), run_time=1.2)   # dibujar la línea discontinua + leyenda

        # —— TangentLine: la tangente a la curva en alpha ——
        arc = Arc(radius=1.0, start_angle=-PI / 3, angle=2 * PI / 3, color=BLUE, stroke_width=6)
        arc.shift([4.6, 1.9, 0])   # colocar un arco arriba a la derecha
        tl = TangentLine(arc, 0.5, length=2.4, color=RED, stroke_width=6)   # la tangente en el punto medio del arco (alpha=0.5)
        c4 = Text("TangentLine(arc, 0.5)", font_size=22, color=GREY_B).move_to([4.6, 0.3, 0])   # debajo de la tangente
        win.play(Create(arc), run_time=1.0)   # dibujar el arco primero
        win.play(Create(tl), FadeIn(c4), run_time=1.2)   # luego la tangente + leyenda

        # —— Elbow: una esquina en ángulo recto (angle cambia la dirección) ——
        e1 = Elbow(width=0.5, angle=0, color=GREEN, stroke_width=6).shift([3.8, -1.9, 0])   # orientación original
        e2 = Elbow(width=0.5, angle=PI / 2, color=GREEN, stroke_width=6).shift([5.4, -1.9, 0])   # girado 90°
        c5 = Text("Elbow(angle=0 / PI/2)", font_size=22, color=GREY_B).move_to([4.6, -2.9, 0])
        win.play(FadeIn(e1), FadeIn(e2), run_time=1.0)   # ambas esquinas aparecen juntas
        win.play(FadeIn(c5), run_time=0.8)   # hacer aparecer la leyenda con un fundido
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el fotograma se divide en tres bloques.

- Las tres líneas de la columna izquierda comparten un mismo par de extremos: la primera usa los valores por defecto (una línea recta amarilla), la segunda solo añade `path_arc=0.6` y se curva formando un arco naranja, y la tercera, una `DashedLine`, traza una línea discontinua turquesa con `dash_length=0.15`.
- Arriba a la derecha se dibuja primero un arco azul y luego se genera una tangente roja de 2.4 de longitud en el punto medio del arco (`alpha=0.5`).
- Abajo a la derecha, dos codos en ángulo recto —uno con la orientación original y otro girado 90°— contrastan directamente el efecto de `angle`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-lines.mp4" controls width="560"></video>

> Nota:
>
> - Cuando se dan un `Mobject` a `start` / `end`, la línea se une al objeto (muy habitual para «líneas conectoras»).
> - La dirección de curvatura de `path_arc` la decide el signo: positivo y negativo se curvan hacia lados opuestos.
> - El `alpha` de `TangentLine` es una **proporción del parámetro de curva**, no una coordenada x — cuando la curva se aleja mucho, el «punto medio» no es necesariamente el punto medio geométrico.
> - `Elbow` solo mide 0.2 de largo por defecto; es una pequeña marca de esquina, no un eje de coordenadas.

### Arrow, Vector (en `02-Lines-and-Arrows-arrows.mp4`), DoubleArrow (en `02-Lines-and-Arrows-arrows.mp4`, `tests/test_double_arrow.py` dedicado)

```python
def __init__(self, *args: Any, stroke_width: float = 6, buff: float = 0.25,
             max_tip_length_to_length_ratio: float = 0.25,
             max_stroke_width_to_length_ratio: float = 5,
             **kwargs: Any) -> None:  # Arrow

def __init__(self, direction: array-like = RIGHT, buff: float = 0,
             **kwargs: Any) -> None:  # Vector

def __init__(self, *args: Any, **kwargs: Any) -> None:  # DoubleArrow
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*args` | — | `[-1,0,0]`, `[1,0,0]` | (`Arrow` / `DoubleArrow`) los dos primeros argumentos posicionales son `start` y `end`, es decir, `Arrow(LEFT*2, RIGHT*2)`; también funciona un `Mobject` |
| `stroke_width` | `float` | `6` | ancho de línea (incluido el asta) |
| `buff` | `float` | `0.25` | recorte en ambos extremos — note que el valor por defecto de `Arrow` es **0.25** (el de `Line` es 0), así que la punta queda totalmente dentro del extremo |
| `max_tip_length_to_length_ratio` | `float` | `0.25` | límite superior de longitud de punta / longitud de flecha; cuanto más corta es la flecha, más se encoge la punta automáticamente, **no lo ajuste a mano** |
| `max_stroke_width_to_length_ratio` | `float` | `5` | límite superior de ancho de trazo / longitud de flecha, para que una flecha corta no se convierta en un «bulto gordo»; **no lo ajuste a mano** |
| `direction` | `array-like` | `RIGHT` | (`Vector`) dirección / coordenadas del extremo que apuntan desde el origen |
| `buff` | `float` | `0` | (`Vector`) recorte inicial; por defecto comienza justo en el origen |

> **Valores devueltos**: una línea con punta de flecha. Métodos habituales: `Arrow.scale(factor, scale_tips=True)` (si la punta escala junto con ella), `Arrow.get_normal_vector()`; `Vector.coordinate_label(integer_labels=True, n_dim=2, color=None)` devuelve una etiqueta de las coordenadas del extremo (una `Matrix`). `DoubleArrow` toma exactamente los mismos parámetros que `Arrow`; solo que tiene una punta en ambos extremos.

#### Ejemplo: una flecha normal, una flecha corta y gruesa, una de doble punta y una etiqueta de coordenadas de vector

Cuatro grupos de flechas:

- una `Arrow` azul de longitud normal;
- una flecha roja corta y gruesa — los límites de `max_*_ratio` encogen la punta y fijan automáticamente el ancho del trazo, de modo que cabeza y cuerpo mantienen la proporción;
- una `DoubleArrow` morada que muestra una línea de cota;
- dos `Vector` debajo, el de la derecha etiqueta `(2, 1)` junto a su extremo con `coordinate_label()`.

```python
from real_time_manim import (
    Scene, Line, DashedLine, TangentLine, Elbow, Arc, Arrow, Vector, DoubleArrow,
    Text, BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, PURPLE, WHITE, GREY_B,
    UP, DOWN, LEFT, RIGHT, UR, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02-Arrow / Vector / DoubleArrow", font_size=30, color=YELLOW)
        title.to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— Arrow: las proporciones se controlan automáticamente, una línea corta nunca parece desequilibrada ——
        a1 = Arrow([-5.6, 2.0, 0], [0.6, 2.0, 0], color=BLUE, buff=0)   # longitud normal
        c1 = Text("Arrow(start, end, buff=0)", font_size=22, color=GREY_B).next_to(a1, DOWN, buff=0.15)
        win.play(Create(a1), FadeIn(c1), run_time=1.3)   # dibujar la flecha normal + leyenda

        a2 = Arrow([-5.6, 0.6, 0], [-2.4, 0.6, 0], color=RED, buff=0, stroke_width=14)   # corta y gruesa: la proporción de la punta se limita automáticamente
        c2 = Text("short arrow + stroke_width=14", font_size=22, color=GREY_B).next_to(a2, DOWN, buff=0.15)
        win.play(Create(a2), FadeIn(c2), run_time=1.3)   # dibujar la flecha corta y gruesa + leyenda

        # —— DoubleArrow: una punta en ambos extremos ——
        da = DoubleArrow([3.4, 2.0, 0], [6.6, 2.0, 0], color=PURPLE, buff=0)   # de doble punta (una línea de cota, desplazada a la derecha para dejar sitio a la etiqueta de coordenadas)
        c3 = Text("DoubleArrow", font_size=22, color=GREY_B).next_to(da, DOWN, buff=0.15)
        win.play(Create(da), FadeIn(c3), run_time=1.3)   # dibujar la flecha de doble punta + leyenda

        # —— Vector: comienza en el origen + coordinate_label etiqueta las coordenadas ——
        v = Vector([2.4, 1.4, 0], color=GREEN).shift([-4.8, -1.7, 0])   # vector de dirección (desde el "origen" hacia direction)
        c4 = Text("Vector([2.4, 1.4])", font_size=22, color=GREY_B).move_to([-4.4, -3.0, 0])
        win.play(Create(v), FadeIn(c4), run_time=1.3)   # dibujar el vector + leyenda

        v2 = Vector([2, 1, 0], color=TEAL)   # situarlo en el origen: coordinate_label redondea las coordenadas mundiales del extremo
        lab = v2.coordinate_label(color=WHITE).next_to(v2.get_end(), UR, buff=0.2)   # etiqueta (2, 1) junto al extremo
        c5 = Text("coordinate_label()", font_size=22, color=GREY_B).move_to([1.4, -0.9, 0])
        win.play(Create(v2), run_time=1.0)   # dibujar el vector
        win.play(FadeIn(lab), FadeIn(c5), run_time=1.0)   # la etiqueta de coordenadas + leyenda
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: cuatro grupos de flechas aparecen uno tras otro.

- La primera fila es una flecha azul normal (`buff=0` hace que la punta quede alineada con el extremo).
- La flecha roja de la segunda fila solo mide 3.2 de largo y aun así se le da `stroke_width=14` — los límites de `max_*_ratio` encogen la punta y fijan automáticamente el ancho del trazo, por lo que sigue viéndose equilibrada.
- La `DoubleArrow` morada de arriba a la derecha tiene una punta en ambos extremos y es la forma estándar de anotar una «distancia entre dos puntos».
- De los dos `Vector` de abajo, el segundo coloca una etiqueta de coordenadas `(2, 1)` junto a su punta de flecha con `coordinate_label()`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-arrows.mp4" controls width="560"></video>

> Nota:
>
> - El `buff` de `Arrow` vale **0.25** por defecto (el de `Line` es 0); para que la punta quede exactamente pegada al extremo, escriba `buff=0` explícitamente.
> - Los dos parámetros `max_*_ratio` son «a prueba de errores» — son la única razón por la que una flecha corta y gruesa no se deforma, así que **no** los reduzca.
> - `Vector` nace en el origen con `buff=0`; para moverlo, use `.shift(...)`; `coordinate_label()` devuelve una `Matrix` normal, así que usted mismo la coloca con `.next_to(...)` (que es lo que hace el ejemplo).
> - **Cuidado**: `coordinate_label()` etiqueta las **coordenadas mundiales actuales del extremo** y las redondea porque `integer_labels=True` — el ejemplo coloca deliberadamente el vector en el origen para que el extremo sea exactamente `(2,1)`; si hace `.shift(...)` antes de etiquetar, lo que se etiqueta es la coordenada desplazada (en las pruebas, esta página llegó a etiquetar `(5, -2)` después de `shift([2.8,-2.6])`).

---

Véase también: [Puntas de flecha](02b-Líneas-y-flechas-2-la-clase-base-de-puntas-y-siete-formas-de-punta-de-flecha.md) · [Ángulos y cuadros de llamada](04-Ángulos-y-cajas-de-anotación-1-ángulos-y-cajas-de-resaltado.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md)
