# Formas básicas (1): arcos, círculos y puntos

Esta sección cubre el conjunto más básico de formas en geometría: la familia de arcos (`Arc` / `ArcBetweenPoints` / `TangentialArc`), la flecha curva entre dos puntos, y los círculos y puntos rellenos.

Todas estas clases están definidas en `mobject/geometry/arc.py`, con la cadena de herencia `Arc → TipableVMobject → VMobject`. Por lo que pueden recibir una punta de flecha sin configuración adicional (véase [Puntas de flecha](02b-Líneas-y-flechas-2-la-clase-base-de-puntas-y-siete-formas-de-punta-de-flecha.md)), y también pueden recibir estilos de relleno y trazo (véase [Estilos de VMobject](07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md)).

Los tres ejemplos de esta página se han renderizado y verificado en RTM.

## Parámetros

### Arc, ArcBetweenPoints (en `01-Basic-Shapes-arc.mp4`), TangentialArc (en `01-Basic-Shapes-arc.mp4`)

```python
def __init__(self, radius: float | None = 1.0, start_angle: float = 0,
             angle: float = TAU / 4, num_components: int = 9,
             arc_center: Point3DLike = ORIGIN, **kwargs: Any) -> None:  # Arc

def __init__(self, start: Point3DLike, end: Point3DLike,
             angle: float = TAU / 4, radius: float | None = None,
             **kwargs: Any) -> None:  # ArcBetweenPoints

def __init__(self, line1: Line, line2: Line, radius: float,
             corner: Any = (1, 1), **kwargs: Any) -> None:  # TangentialArc
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `1.0` (`Arc`) | radio del arco, cualquier número positivo; en `ArcBetweenPoints` su valor por defecto es `None` (se deriva de `angle`) |
| `start_angle` | `float` | `0` | (`Arc`) ángulo inicial (radianes): 0 es directamente hacia la derecha, el sentido antihorario es positivo |
| `angle` | `float` | `TAU/4` (90°) | ángulo de barrido (radianes): un valor negativo va en sentido horario; `ArcBetweenPoints` / `TangentialArc` lo usan para controlar la dirección y el tamaño de la curvatura |
| `num_components` | `int` | `9` | (`Arc`) número de segmentos del arco; cuanto mayor, más suave; **no lo cambie**, el valor por defecto ya es suficiente |
| `arc_center` | `Point3DLike` | `ORIGIN` | (`Arc`) coordenadas del centro |
| `start` / `end` | `Point3DLike` | obligatorio | (`ArcBetweenPoints`) coordenadas de los dos puntos extremos del arco |
| `line1` / `line2` | `Line` | obligatorio | (`TangentialArc`) los dos **objetos `Line`** que participan en la intersección (la intersección se calcula internamente para fijar el centro del arco), no vectores de dirección |
| `radius` | `float` | obligatorio | (`TangentialArc`) radio del arco de esquina, **sin valor por defecto, debe pasarlo** |
| `corner` | `tuple[int,int]` | `(1, 1)` | (`TangentialArc`) elija uno de `(±1, ±1)`, seleccionando la esquina en uno de los cuatro cuadrantes de la intersección |

> **Devuelve**: un objeto arco (una subclase de `Arc`). Métodos de solo lectura habituales: `get_start()` / `get_end()` / `get_center()` (`Arc`), `get_arc_angle()` (el ángulo de barrido real).

#### Ejemplo: tres arcos seguidos

Dibuje tres clases de arco en un mismo vídeo:

- `Arc` usa `arc_center` para fijar el centro directamente, barre un semicírculo superior y marca con un punto la posición del centro.
- `ArcBetweenPoints` usa un par de valores `angle` positivo / negativo para mostrar «hacia dónde se curva».
- `TangentialArc` primero dibuja dos líneas discontinuas que se cruzan y luego construye un arco de esquina en la intersección.

```python
from real_time_manim import (
    Scene, Arc, ArcBetweenPoints, TangentialArc, CurvedArrow, CurvedDoubleArrow,
    Circle, Dot, Square, Text, VGroup, DashedLine,
    BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArcDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-Arc family", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— Arc: radius / start_angle / angle / arc_center ——
        arc = Arc(radius=1.2, start_angle=0, angle=PI, color=BLUE, stroke_width=8,
                  arc_center=[-4.6, -1.0, 0])   # radio 1.2, barriendo 180° en sentido antihorario desde la derecha
        cdot = Dot([-4.6, -1.0, 0], radius=0.06, color=YELLOW)   # punto del centro = arc_center
        l1 = Text("Arc(angle=PI)", font_size=24, color=GREY_B)   # etiqueta del arco
        l1.next_to(arc, DOWN, buff=0.3)   # colocarla justo debajo del arco
        win.play(Create(arc), FadeIn(cdot), run_time=1.5)   # dibujar el arco y marcar el centro con un punto
        win.play(FadeIn(l1), run_time=0.8)   # hacer aparecer la etiqueta con fundido

        # —— ArcBetweenPoints: angle controla la dirección y el tamaño de la curvatura ——
        ab1 = ArcBetweenPoints([-1.7, -0.3, 0], [1.7, -0.3, 0], angle=PI / 2,
                               color=GREEN, stroke_width=8)   # ángulo positivo (sentido antihorario): se hunde formando un valle
        ab2 = ArcBetweenPoints([-1.7, -2.1, 0], [1.7, -2.1, 0], angle=-PI / 2,
                               color=ORANGE, stroke_width=8)   # ángulo negativo (sentido horario): se arquea formando una colina
        lu = Text("angle=+PI/2", font_size=24, color=GREY_B).next_to(ab1, UP, buff=0.15)
        ld = Text("angle=-PI/2", font_size=24, color=GREY_B).next_to(ab2, DOWN, buff=0.15)
        win.play(Create(ab1), FadeIn(lu), run_time=1.3)   # arco de ángulo positivo + etiqueta superior
        win.play(Create(ab2), FadeIn(ld), run_time=1.3)   # arco de ángulo negativo + etiqueta inferior

        # —— TangentialArc: arco de esquina para dos líneas que se cruzan (corner elige el cuadrante) ——
        ln1 = DashedLine([3.1, -1.0, 0], [6.1, -1.0, 0], color=GREY_B)   # línea horizontal que participa en la intersección
        ln2 = DashedLine([4.6, -2.7, 0], [4.6, 0.7, 0], color=GREY_B)   # línea vertical que participa en la intersección
        ta = TangentialArc(ln1, ln2, radius=0.9, corner=(1, 1), color=TEAL)   # arco de esquina en la intersección
        lt = Text("TangentialArc(corner=(1,1))", font_size=22, color=GREY_B)
        lt.next_to(ln1, DOWN, buff=0.25)   # colocarla debajo de la línea discontinua horizontal para que no se superponga con las líneas auxiliares
        win.play(Create(ln1), Create(ln2), run_time=1.2)   # dibujar primero las dos líneas auxiliares
        win.play(Create(ta), FadeIn(lt), run_time=1.3)   # después el arco de esquina + etiqueta
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: dibuja tres tipos de arco uno tras otro en el fotograma.

- A la izquierda, a `Arc` se le pasa el centro `arc_center=[-4.6, -1.0, 0]`, un radio de 1.2 y un barrido de `PI`, dibujando un semicírculo superior y marcando el centro en amarillo.
- En el centro, un par de `ArcBetweenPoints` comparten sus puntos extremos mientras que `angle` es positivo en uno y negativo en el otro: el ángulo positivo avanza en sentido antihorario desde el inicio, dando un «valle» alto en ambos extremos y bajo en el centro; el ángulo negativo avanza en sentido horario, dando una «colina» alta en el centro y baja en los extremos.
- A la derecha, primero se dibujan dos líneas discontinuas grises que se cruzan y después `TangentialArc` construye un arco de esquina de radio 0.9 en la intersección.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-arc.mp4" controls width="560"></video>

> Nota:
>
> - `TangentialArc` toma dos **objetos `Line`** (calcula la intersección internamente para fijar el centro del arco); no pase vectores de dirección. Su `radius` no tiene valor por defecto, y olvidarlo provoca un `TypeError` inmediato.
> - Para dibujar `Arc` en otro lugar, `arc_center=` es más intuitivo que dibujarlo y luego aplicar `shift`.
> - La regla de curvatura de `ArcBetweenPoints`: con los dos puntos extremos a la misma altura y vistos de izquierda a derecha, un `angle` positivo avanza en sentido antihorario y da un «valle por debajo», mientras que un `angle` negativo avanza en sentido horario y da una «colina por encima».

### CurvedArrow (en `01-Basic-Shapes-curved.mp4`), CurvedDoubleArrow (en `01-Basic-Shapes-curved.mp4`)

```python
def __init__(self, start_point: Point3DLike, end_point: Point3DLike,
             **kwargs: Any) -> None:  # CurvedArrow / CurvedDoubleArrow
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `start_point` / `end_point` | `Point3DLike` | obligatorio | inicio / fin de la flecha curva |
| `angle` | `float` | `TAU/4` | (heredado de `ArcBetweenPoints`) ángulo de curvatura: positivo = arco en sentido antihorario, negativo = curvatura en el otro sentido |
| `radius` | `float \| None` | `None` | (heredado) radio explícito; `None` lo deriva de `angle` |
| `**kwargs` | — | — | todo lo demás se reenvía al arco y a la punta: `color`, `stroke_width`, …; para cambiar la forma de la punta, véase [Puntas de flecha](02b-Líneas-y-flechas-2-la-clase-base-de-puntas-y-siete-formas-de-punta-de-flecha.md) |

> **Devuelve**: un objeto arco con una punta de flecha. `CurvedDoubleArrow` tiene una punta en cada extremo y, por lo demás, es exactamente igual que `CurvedArrow`.

#### Ejemplo: flechas curvas de una y dos puntas

Tres flechas curvas una al lado de otra: la curvatura por defecto (`angle` positivo, que se hunde formando un valle), un `angle` negativo que curva en el otro sentido (arqueándose formando una colina), y una `CurvedDoubleArrow` con una punta en cada extremo.

```python
from real_time_manim import (
    Scene, Arc, ArcBetweenPoints, TangentialArc, CurvedArrow, CurvedDoubleArrow,
    Circle, Dot, Square, Text, VGroup, DashedLine,
    BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CurvedArrowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-CurvedArrow / CurvedDoubleArrow", font_size=32, color=YELLOW)
        title.to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        ca1 = CurvedArrow([-3.2, 1.4, 0], [3.2, 1.4, 0], color=BLUE, stroke_width=6)   # angle por defecto=TAU/4: se hunde formando un valle
        l1 = Text("CurvedArrow (default angle)", font_size=24, color=GREY_B)
        l1.next_to(ca1, UP, buff=0.1)   # colocar la etiqueta encima de la flecha
        win.play(Create(ca1), FadeIn(l1), run_time=1.5)   # dibujar la flecha curva con la curvatura por defecto

        ca2 = CurvedArrow([-3.2, -0.4, 0], [3.2, -0.4, 0], angle=-TAU / 4,
                          color=GREEN, stroke_width=6)   # ángulo negativo: la curvatura se invierte (se arquea formando una colina)
        l2 = Text("CurvedArrow(angle=-TAU/4)", font_size=24, color=GREY_B)
        l2.next_to(ca2, DOWN, buff=0.15)   # colocar la etiqueta debajo (la curva es alta en el centro y baja en los extremos)
        win.play(Create(ca2), FadeIn(l2), run_time=1.5)   # dibujar la flecha curva con curvatura inversa

        cda = CurvedDoubleArrow([-3.2, -2.3, 0], [3.2, -2.3, 0], color=RED, stroke_width=6)   # una punta en cada extremo
        l3 = Text("CurvedDoubleArrow", font_size=24, color=GREY_B)
        l3.next_to(cda, UP, buff=0.2)   # colocar la etiqueta dentro del valle (el lado cóncavo, para que permanezca en pantalla)
        win.play(Create(cda), FadeIn(l3), run_time=1.5)   # dibujar la flecha curva de dos puntas
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: se disponen tres flechas curvas de arriba abajo.

- La primera usa los valores por defecto (`angle=TAU/4`, avanzando en sentido antihorario) y se hunde formando un «valle» entre los dos puntos extremos.
- La segunda pasa `angle=-TAU/4`: mismos puntos extremos, pero la curvatura se invierte y se arquea formando una «colina».
- La tercera, `CurvedDoubleArrow`, tiene la misma forma que la primera pero con una punta de flecha adicional en cada extremo para indicar una «relación bidireccional»; su etiqueta se sitúa en el lado cóncavo del valle.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-curved.mp4" controls width="560"></video>

> Nota: para una flecha recta use `Arrow` (véase [Líneas y flechas](02-Líneas-y-flechas-1-segmentos-de-línea-líneas-discontinuas-y-flechas.md)); `CurvedArrow` es la versión «con curvatura», y la curvatura se decide solo por el signo y el tamaño de `angle`. Para que la curvatura sea más evidente, aumente `angle` (por ejemplo, `PI`) o pase `radius` directamente.

### Circle, Dot

```python
def __init__(self, radius: float | None = None,
             color: ParsableManimColor = RED, **kwargs: Any) -> None:  # Circle

def __init__(self, point: Point3DLike = ORIGIN, radius: float = 0.08,
             stroke_width: float = 0, fill_opacity: float = 1.0,
             color: ParsableManimColor = WHITE, **kwargs: Any) -> None:  # Dot
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `None` (se trata como `1.0`) | (`Circle`) radio; cualquier número positivo |
| `color` | `ManimColor` | `RED` | (`Circle`) color del trazo — tenga en cuenta que el valor por defecto es **rojo** y que **no hay relleno** por defecto |
| `point` | `Point3DLike` | `ORIGIN` | (`Dot`) centro del punto |
| `radius` | `float` | `0.08` | (`Dot`) radio; `0.12` ~ `0.2` es habitual para anotaciones |
| `stroke_width` | `float` | `0` | (`Dot`) ancho del trazo; sin trazo por defecto |
| `fill_opacity` | `float` | `1.0` | (`Dot`) opacidad del relleno; `<1` da un punto semitransparente |
| `color` | `ManimColor` | `WHITE` | (`Dot`) color del relleno |

> **Devuelve**: un objeto círculo / punto. Métodos habituales de `Circle`: `surround(mobject)` (lo escala hasta que encierra cualquier objeto), `point_at_angle(angle)` (toma un punto sobre el círculo), `Circle.from_three_points(p1, p2, p3)` (el círculo que pasa por tres puntos).

#### Ejemplo: `surround` y selección de puntos en un círculo, el círculo rojo por defecto y tres puntos

A la izquierda, un pequeño círculo `animate.surround(sq, buffer_factor=1.4)` rodea ligeramente el cuadrado (el 1.2 predeterminado lo rodea más estrechamente; el 1.4 deja un espacio claramente visible) y un punto amarillo está fijado a 45° en el círculo; en el centro, un `Circle()` sin más muestra «radio predeterminado 1, trazo rojo»; a la derecha, tres `Dot`s muestran el estilo predeterminado, uno escalado y recoloreado y otro semitransparente.

```python
from real_time_manim import (
    Scene, Arc, ArcBetweenPoints, TangentialArc, CurvedArrow, CurvedDoubleArrow,
    Circle, Dot, Square, Text, VGroup, DashedLine,
    BLUE, RED, GREEN, YELLOW, ORANGE, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CircleDotDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-Circle / Dot", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— Circle.surround(): escalar un círculo hasta que encierre cualquier objeto ——
        sq = Square(side_length=1.3, color=GREEN, fill_opacity=0.4).shift(LEFT * 4.2)   # el cuadrado que se va a encerrar
        cir = Circle(radius=0.55, color=BLUE, stroke_width=7).shift(LEFT * 4.2 + UP * 1.7)   # el círculo empieza sin encerrarlo
        l1 = VGroup(
            Text("Circle.surround(sq,", font_size=22, color=GREY_B),
            Text("buffer_factor=1.4)", font_size=22, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(sq, DOWN, buff=1.0)   # two label lines below the circle, clear of the ring and left edge
        self.add(sq)   # añadir primero el cuadrado a la escena de forma estática
        win.play(FadeIn(cir), run_time=1.0)   # ver primero el círculo pequeño que no encierra nada
        win.play(cir.animate.surround(sq, buffer_factor=1.4), run_time=1.5)   # the circle moves and scales until it just encloses the square (1.2x margin)
        win.play(FadeIn(l1), run_time=0.8)   # hacer aparecer la etiqueta con fundido
        pdot = Dot(cir.point_at_angle(45 * DEGREES), radius=0.07, color=YELLOW)   # tomar un punto a 45° sobre el círculo
        win.play(FadeIn(pdot), run_time=0.8)   # marcar ese punto del círculo con un punto

        # —— valores por defecto de Circle: radius=None significa 1, color=RED ——
        red_c = Circle().shift(RIGHT * 3.0)   # por defecto: radio 1, trazo rojo
        l2 = Text("Circle() default: r=1, RED", font_size=24, color=GREY_B)
        l2.next_to(red_c, DOWN, buff=0.35)   # colocar la etiqueta debajo del círculo rojo
        win.play(Create(red_c), FadeIn(l2), run_time=1.3)   # dibujar el círculo rojo por defecto

        # —— Dot: point / radius / color / fill_opacity ——
        d1 = Dot(point=[0.6, -2.5, 0])   # por defecto: radio 0.08, relleno blanco
        d2 = Dot(point=[2.2, -2.5, 0], radius=0.2, color=ORANGE)   # un punto naranja más grande
        d3 = Dot(point=[3.8, -2.5, 0], radius=0.12, color=TEAL, fill_opacity=0.5)   # un punto verde azulado semitransparente
        l3 = Text("Dot(radius=...)", font_size=24, color=GREY_B)
        l3.next_to(d2, DOWN, buff=0.4)   # colocar la etiqueta debajo del punto central (lejos de la etiqueta del círculo rojo)
        win.play(FadeIn(d1), FadeIn(d2), FadeIn(d3), run_time=1.0)   # hacer aparecer los tres puntos juntos con fundido
        win.play(FadeIn(l3), run_time=0.8)   # hacer aparecer la etiqueta con fundido
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el fotograma se divide en tres bloques de izquierda a derecha.

- Por la izquierda entra primero el cuadrado; desde arriba aparece un pequeño círculo que «no encierra nada»; a continuación, `surround(sq, buffer_factor=1.4)` mueve y escala el círculo hasta que encierra ligeramente al cuadrado (el `buffer_factor=1.2` predeterminado lo rodea más ajustadamente, mientras que 1.4 deja un espacio claro entre las esquinas del cuadrado y el círculo); luego, `point_at_angle(45°)` salpica la circunferencia de puntos amarillos.
- El `Circle()` central no pasa ningún argumento, mostrando el aspecto por defecto de «radio 1, trazo rojo, sin relleno».
- A la derecha, tres puntos van de izquierda a derecha: el punto blanco por defecto, un punto naranja más grande y recoloreado, y un punto verde azulado semitransparente.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-circle_dot.mp4" controls width="560"></video>

> Nota:
>
> - `Circle.surround` toma `buffer_factor` (`1.2` por defecto; uno más grande deja más espacio, como hace `1.4` en el ejemplo), no `buff`; rodea al objeto en sí, no a su etiqueta de pie de foto.
> - `Circle` **no tiene relleno** por defecto, solo trazo; para un círculo relleno, llame a `.set_fill(colour, opacity)` usted mismo.
> - El color por defecto de `Circle` es **rojo**, así que no lo confunda con «blanco por defecto».
> - El radio por defecto de `Dot` es solo 0.08, diminuto en un fotograma de 1080p; para puntos extremos y anotaciones de nodos empiece con `radius=0.12`.

---

Véase también: [Formas básicas avanzadas](01b-Formas-básicas-2-puntos-de-anotación-sectores-anulares-y-curvas-libres.md) · [Líneas y flechas](02-Líneas-y-flechas-1-segmentos-de-línea-líneas-discontinuas-y-flechas.md) · [Polígonos y estrellas](03-Polígonos-y-estrellas-1-la-familia-Polygram.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md)
