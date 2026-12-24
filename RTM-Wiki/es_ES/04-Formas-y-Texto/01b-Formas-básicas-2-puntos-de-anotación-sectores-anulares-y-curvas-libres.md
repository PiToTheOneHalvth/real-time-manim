# Formas básicas (2): puntos de anotación, sectores anulares y curvas libres

Retomando la familia de arcos y círculos de [Formas básicas (1)](01-Formas-básicas-1-arcos-círculos-y-puntos.md): esta página cubre tres grupos de objetos — puntos de énfasis / etiqueta y elipses, sectores anulares y anillos al estilo de gráficos circulares, y Béziers cúbicos dibujados a mano además de polígonos cuyos «bordes son arcos entre los vértices».

Los que pasan por la ruta **nativa**:

- `Ellipse` (una subclase de `Circle`, clase principal ya verificada en renderizado, 2026-10-11);
- `AnnotationDot` / `LabeledDot` (subclases de `Dot`, `arc.py:826/846` → `_send_dot` nativo);
- la familia de sectores anulares `AnnularSector` / `Sector` / `Annulus` (subclases de `Arc` / `Circle` → `_send_arc` nativo, con `tests/test_arc_fill.py` y `tests/test_passing_flash_and_fill.py` dedicados).

`CubicBezier` / `ArcPolygon` / `ArcPolygonFromArcs` son descendientes directos de `VMobject` y pasan por el respaldo genérico, pero ya se renderizan correctamente con los ejemplos de esta página. Ambos ejemplos de esta página se han renderizado y verificado en RTM.

## Parámetros

### AnnotationDot (en `01b-Basic-Shapes-Advanced-dots_ellipse.mp4`), LabeledDot (en `01b-Basic-Shapes-Advanced-dots_ellipse.mp4`), Ellipse

```python
def __init__(self, radius: float = 0.104, stroke_width: float = 5,
             stroke_color: ParsableManimColor = WHITE,
             fill_color: ParsableManimColor = BLUE,
             **kwargs: Any) -> None:  # AnnotationDot

def __init__(self, label: str | SingleStringMathTex | Text | Tex,
             radius: float | None = None, buff: float = 0.1,
             **kwargs: Any) -> None:  # LabeledDot

def __init__(self, width: float = 2, height: float = 1,
             **kwargs: Any) -> None:  # Ellipse
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `radius` | `float` | `0.104` | (`AnnotationDot`) radio — 1.3 veces el valor por defecto de `Dot`; **acepta** cualquier número positivo |
| `stroke_width` | `float` | `5` | (`AnnotationDot`) ancho del trazo; `0` elimina el anillo blanco |
| `stroke_color` | `ManimColor` | `WHITE` | (`AnnotationDot`) color del trazo |
| `fill_color` | `ManimColor` | `BLUE` | (`AnnotationDot`) color de relleno; **acepta** cualquier cadena de color / `ManimColor` |
| `label` | `str \| MathTex \| Text \| Tex` | obligatorio | (`LabeledDot`) la etiqueta en el centro del punto; una cadena se renderiza como `MathTex` automáticamente (cursivas matemáticas), así que pase directamente un objeto `Text` si quiere una fuente normal |
| `radius` | `float \| None` | `None` | (`LabeledDot`) radio; cuando es `None`, se adapta al tamaño de la etiqueta |
| `buff` | `float` | `0.1` | (`LabeledDot`) separación entre la etiqueta y el borde del punto; solo se aplica cuando `radius=None` y se adapta automáticamente |
| `width` | `float` | `2` | (`Ellipse`) longitud del eje horizontal |
| `height` | `float` | `1` | (`Ellipse`) longitud del eje vertical |

> **Devuelve**: un objeto punto / elipse (una subclase de `Dot` o `Circle`). `AnnotationDot` se diferencia de `Dot` exactamente en «trazo blanco + relleno azul + una talla más»; `LabeledDot` coloca `label` en el centro del punto y lo escala automáticamente.

#### Ejemplo: puntos de énfasis, puntos con etiqueta y dos elipses

Desde la izquierda, primero contrasta `AnnotationDot` con el `Dot` por defecto (cuál es «el punto de énfasis» salta a la vista); en el centro coloca un `LabeledDot` cuyo radio se adapta a su etiqueta y otro con un `radius` manual; a la derecha dibuja dos elipses, una achatada y otra alta, usando `width` / `height`.

```python
from real_time_manim import (
    Scene, AnnotationDot, LabeledDot, Ellipse, AnnularSector, Sector, Annulus,
    CubicBezier, ArcPolygon, ArcPolygonFromArcs, ArcBetweenPoints, Dot, Text,
    ORANGE, RED, GREEN, BLUE, TEAL, PURPLE, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DotsEllipseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01b-AnnotationDot / LabeledDot / Ellipse", font_size=30, color=YELLOW)
        title.to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— AnnotationDot: un punto de énfasis con trazo blanco (frente al Dot por defecto) ——
        ad = AnnotationDot().move_to([-4.2, 0.6, 0])   # por defecto: relleno azul, trazo blanco 5, radio 0.104 (sin argumento posicional, muévalo después de construirlo)
        d = Dot([-2.7, 0.6, 0])   # para comparación: el pequeño punto blanco por defecto (radio 0.08, sin trazo)
        l1 = Text("AnnotationDot vs Dot", font_size=22, color=GREY_B)
        l1.move_to([-3.45, -0.15, 0])   # centrar la etiqueta debajo de los dos puntos
        win.play(FadeIn(ad), FadeIn(d), run_time=1.0)   # hacer aparecer ambos puntos a la vez
        win.play(FadeIn(l1), run_time=0.8)   # hacer aparecer la etiqueta

        # —— LabeledDot: un punto con una etiqueta en su centro (una cadena se renderiza como MathTex automáticamente) ——
        ld1 = LabeledDot("x").shift([0, 0.7, 0])   # el radio se adapta a la etiqueta
        ld2 = LabeledDot("42", radius=0.55).shift(DOWN * 1.15)   # radio dado manualmente
        l2 = Text("LabeledDot(label, radius)", font_size=22, color=GREY_B)
        l2.move_to([0, -2.35, 0])   # poner la etiqueta debajo de los dos puntos con etiqueta
        win.play(FadeIn(ld1), run_time=1.0)   # un punto con etiqueta y radio adaptativo
        win.play(FadeIn(ld2), run_time=1.0)   # un punto con etiqueta y radio manual
        win.play(FadeIn(l2), run_time=0.8)   # hacer aparecer la etiqueta

        # —— Ellipse: width / height, las dos longitudes de los ejes ——
        e1 = Ellipse(width=4.2, height=1.6, color=PURPLE).shift([4.3, 0.9, 0])   # elipse achatada
        e2 = Ellipse(width=1.6, height=3.0, color=TEAL).shift([4.3, -1.4, 0])   # elipse alta
        l3 = Text("Ellipse(width=, height=)", font_size=22, color=GREY_B)
        l3.move_to([4.3, -3.4, 0])   # poner la etiqueta debajo de las dos elipses
        win.play(Create(e1), run_time=1.2)   # dibujar la elipse achatada
        win.play(Create(e2), run_time=1.2)   # dibujar la elipse alta
        win.play(FadeIn(l3), run_time=0.8)   # hacer aparecer la etiqueta
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el fotograma se divide en tres bloques de izquierda a derecha.

- En la izquierda, un punto azul y otro blanco quedan uno al lado del otro: `AnnotationDot` tiene relleno azul y trazo blanco y es una talla más grande que el `Dot` por defecto que está a su lado, así que de inmediato queda claro cuál es el «punto de énfasis».
- En el centro, aparece primero `LabeledDot("x")` con radio adaptado a la etiqueta, luego `LabeledDot("42")` con un `radius=0.55` manual.
- A la derecha, se dibujan una elipse «achatada» y otra «alta» una tras otra, mostrando directamente qué eje estiran `width` / `height`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-dots_ellipse.mp4" controls width="560"></video>

> Nota:
>
> - Una etiqueta de cadena en `LabeledDot` pasa por `MathTex` (cursivas matemáticas); para usar una fuente normal (por ejemplo, texto de cuerpo) pase directamente un objeto `Text("label")`.
> - El constructor de `AnnotationDot` **no tiene argumento posicional** — el primer argumento posicional es `radius`. Escribir coordenadas como `AnnotationDot([-4.2, 0.6, 0])` las interpreta como el radio y dibuja un círculo enorme y extraño en el origen (el ejemplo de esta página se topó con eso en las pruebas); muévalo con `.move_to(...)` / `.shift(...)` en su lugar.
> - El relleno azul por defecto de `AnnotationDot` puede chocar con otras formas azuladas, así que recuerde cambiar `fill_color=` cuando la figura ya tenga un color dominante.

### AnnularSector / Sector / Annulus (`_send_arc` nativo, en `01b-Basic-Shapes-Advanced-sectors.mp4`), CubicBezier / ArcPolygon / ArcPolygonFromArcs (respaldo genérico, en el mismo vídeo)

```python
def __init__(self, inner_radius: float = 1, outer_radius: float = 2,
             angle: float = TAU / 4, start_angle: float = 0,
             fill_opacity: float = 1, stroke_width: float = 0,
             color: ParsableManimColor = WHITE,
             **kwargs: Any) -> None:  # AnnularSector

def __init__(self, radius: float = 1, **kwargs: Any) -> None:  # Sector

def __init__(self, start_anchor: Point3DLike, start_handle: Point3DLike,
             end_handle: Point3DLike, end_anchor: Point3DLike,
             **kwargs: Any) -> None:  # CubicBezier

def __init__(self, *vertices: Point3DLike, angle: float = TAU / 4,
             radius: float | None = None, arc_config: list[dict] | None = None,
             **kwargs: Any) -> None:  # ArcPolygon

def __init__(self, *arcs: Arc | ArcBetweenPoints, **kwargs: Any) -> None:  # ArcPolygonFromArcs
```

La familia de sectores anulares (`Sector` y `Annulus` comparten los siguientes parámetros con `AnnularSector`):

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `inner_radius` | `float` | `1` | radio interior; `Sector` no tiene este parámetro (es el caso especial `inner_radius=0` y solo toma `radius`) |
| `outer_radius` | `float` | `2` | radio exterior (lo mismo para `Annulus`); **acepta** cualquier número positivo mayor que el radio interior |
| `radius` | `float` | `1` | (`Sector`) radio del sector |
| `angle` | `float` | `TAU/4` (90°) | ángulo de barrido (radianes); un valor negativo lo invierte |
| `start_angle` | `float` | `0` | ángulo inicial (radianes) |
| `fill_opacity` | `float` | `1` | opacidad de relleno; color sólido plano por defecto |
| `stroke_width` | `float` | `0` | ancho del trazo; **sin trazo** por defecto; configúrelo usted mismo si quiere un contorno |
| `color` | `ManimColor` | `WHITE` | color (blanco por defecto; recuerde cambiarlo en escenas de gráficos) |
| `mark_paths_closed` | `bool` | `False` | (`Annulus`) indicador de trayectoria cerrada, **no cambiar** |

Curvas dibujadas a mano y polígonos de arcos:

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `start_anchor` / `end_anchor` | `Point3DLike` | obligatorio | (`CubicBezier`) inicio / final de la curva (las anclas están sobre la curva) |
| `start_handle` / `end_handle` | `Point3DLike` | obligatorio | (`CubicBezier`) manejadores de control al inicio / final (estos puntos no están sobre la curva, solo la «tiran») |
| `*vertices` | `Point3DLike...` | obligatorio | (`ArcPolygon`) coordenadas de los vértices — **¿un grupo por parámetro? No — cada argumento posicional es un vértice** |
| `angle` | `float` | `TAU/4` | (`ArcPolygon`) el ángulo de curvatura compartido por cada borde (radianes) |
| `radius` | `float \| None` | `None` | (`ArcPolygon`) curvatura con un radio fijo; se ignora una vez que se da `angle` |
| `arc_config` | `list[dict] \| None` | `None` | (`ArcPolygon`) curvatura personalizada por borde (un dict `{"radius":..., "arc_center":...}` por borde); elija uno entre este y `angle` |
| `*arcs` | `Arc \| ArcBetweenPoints...` | obligatorio | (`ArcPolygonFromArcs`) arcos ya dibujados; se requiere que estén **unidos extremo con extremo** (el `end` anterior == el `start` siguiente) |

> **Devuelve**: un objeto bloque / curva relleno. `Sector` ≡ `AnnularSector(inner_radius=0)`; `CubicBezier` hereda de `VMobject`, y sus extremos pueden leerse con `get_start()` / `get_end()`.

#### Ejemplo: la familia de sectores anulares de tres piezas, un Bézier y un polígono con bordes de arco

La fila superior tiene tres formas rellenas de izquierda a derecha: un `AnnularSector` con radio interior y exterior ajustables, un `Sector` de gráfico circular y un `Annulus` en forma de dona; la fila inferior tiene tres «líneas»: una curva Bézier cúbica púrpura en forma de S trazada a partir de cuatro puntos, un `ArcPolygon` cuyos tres vértices están unidos por bordes curvados `PI/6`, y un `ArcPolygonFromArcs` formado por dos arcos unidos extremo con extremo.

```python
from real_time_manim import (
    Scene, AnnotationDot, LabeledDot, Ellipse, AnnularSector, Sector, Annulus,
    CubicBezier, ArcPolygon, ArcPolygonFromArcs, ArcBetweenPoints, Dot, Text,
    ORANGE, RED, GREEN, BLUE, TEAL, PURPLE, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SectorsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01b-AnnularSector / Sector / Annulus / Bezier / ArcPolygon",
                     font_size=24, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— Primera fila: tres bloques rellenos de "sector anular / anillo" ——
        asec = AnnularSector(inner_radius=0.5, outer_radius=1.2, angle=2.0,
                             start_angle=PI / 2, color=ORANGE).shift(LEFT * 4.4 + UP * 0.9)   # sector anular
        cap1 = Text("AnnularSector", font_size=20, color=GREY_B).next_to(asec, DOWN, buff=0.3)
        win.play(Create(asec), FadeIn(cap1), run_time=1.2)   # dibujar el sector anular

        sec = Sector(radius=0.95, angle=TAU / 3, color=RED).shift(UP * 0.9)   # sector sólido (una porción de un gráfico circular)
        cap2 = Text("Sector", font_size=20, color=GREY_B).next_to(sec, DOWN, buff=0.3)
        win.play(Create(sec), FadeIn(cap2), run_time=1.2)   # dibujar el sector sólido

        ann = Annulus(inner_radius=0.4, outer_radius=1.0, color=GREEN).shift(RIGHT * 4.4 + UP * 0.9)   # anillo (dona)
        cap3 = Text("Annulus", font_size=20, color=GREY_B).next_to(ann, DOWN, buff=0.3)
        win.play(Create(ann), FadeIn(cap3), run_time=1.2)   # dibujar el anillo

        # —— Segunda fila: un Bézier dibujado a mano y un polígono con arcos entre sus vértices ——
        cb = CubicBezier([-6.2, -2.6, 0], [-4.9, -0.9, 0], [-3.9, -3.5, 0], [-2.7, -1.8, 0],
                         color=PURPLE, stroke_width=6)   # dos anclas + dos manejadores de control
        cap4 = Text("CubicBezier(4 pts)", font_size=20, color=GREY_B).move_to([-4.45, -3.7, 0])
        win.play(Create(cb), FadeIn(cap4), run_time=1.2)   # dibujar la curva Bézier en forma de S

        ap = ArcPolygon([-1.7, -2.9, 0], [0, -1.5, 0], [1.7, -2.9, 0],
                        angle=PI / 6, color=BLUE, stroke_width=6)   # tres vértices, bordes unidos por arcos
        cap5 = Text("ArcPolygon(angle=PI/6)", font_size=20, color=GREY_B).move_to([0, -3.7, 0])
        win.play(Create(ap), FadeIn(cap5), run_time=1.2)   # dibujar el triángulo con bordes de arco

        a1 = ArcBetweenPoints([2.7, -2.9, 0], [4.4, -1.6, 0], angle=-PI / 3, color=TEAL)   # el primer arco, arqueándose hacia arriba
        a2 = ArcBetweenPoints([4.4, -1.6, 0], [6.1, -2.9, 0], angle=PI / 3, color=TEAL)   # el segundo arco, descendiendo
        apa = ArcPolygonFromArcs(a1, a2)   # unir los dos arcos extremo con extremo en un solo objeto
        cap6 = Text("ArcPolygonFromArcs", font_size=20, color=GREY_B).move_to([4.4, -3.7, 0])
        win.play(Create(a1), run_time=0.9)   # dibujar el primer arco
        win.play(Create(a2), run_time=0.9)   # luego el segundo
        win.play(FadeIn(cap6), run_time=0.8)   # hacer aparecer la etiqueta
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: la fila superior dibuja tres formas rellenas una tras otra, cada una con un pequeño rótulo.

- El sector anular naranja: `inner_radius=0.5` vacía el centro.
- La porción de gráfico circular roja: un `Sector`, sólido hasta el centro.
- El anillo verde: una dona con radio interior 0.4 y radio exterior 1.0.

La fila inferior dibuja tres «líneas» una tras otra: primero una curva Bézier cúbica púrpura en forma de S trazada a partir de cuatro puntos, luego un triángulo con bordes de arco «con tres vértices cuyos bordes se curvan `angle=PI/6`», y finalmente dos `ArcBetweenPoints` (uno arqueado hacia arriba, otro descendente) unidos mediante `ArcPolygonFromArcs` en un solo objeto continuo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-sectors.mp4" controls width="560"></video>

> Nota:
>
> - `Sector` es el sector «cortado hasta el centro»; para vaciar el centro de un anillo debe usar `AnnularSector`; la familia de sectores anulares usa por defecto `fill_opacity=1, stroke_width=0` (color plano, sin líneas), así que añada `stroke_width=2` usted mismo si quiere un aspecto de estructura alámbrica.
> - `ArcPolygonFromArcs` requiere que los arcos vecinos estén **estrictamente unidos extremo con extremo** (el `end` del primer arco en el mismo punto que el `start` del segundo); si están ligeramente desalineados queda un hueco.
> - El orden de los cuatro argumentos posicionales de `CubicBezier` es «ancla inicial → manejador inicial → manejador final → ancla final»; no intercambie las anclas y los manejadores — si se intercambian, la curva se dispara fuera del rango esperado.
> - La concavidad de cada borde de `ArcPolygon` se decide por **el orden en que se escriben los vértices junto con el signo de `angle`**: este ejemplo escribe los puntos «superior → izquierda → derecha» y obtiene bordes de arco cóncavos hacia dentro (como una estrella de tres puntas); cambiar el orden de los vértices o el signo de `angle` invierte la concavidad.

---

Véase también: [Formas básicas](01-Formas-básicas-1-arcos-círculos-y-puntos.md) · [Líneas y flechas](02-Líneas-y-flechas-1-segmentos-de-línea-líneas-discontinuas-y-flechas.md) · [Polígonos y estrellas](03-Polígonos-y-estrellas-1-la-familia-Polygram.md) · [Rectángulos y polígonos especiales](03b-Polígonos-y-estrellas-2-rectángulos-y-polígonos-especiales.md)
