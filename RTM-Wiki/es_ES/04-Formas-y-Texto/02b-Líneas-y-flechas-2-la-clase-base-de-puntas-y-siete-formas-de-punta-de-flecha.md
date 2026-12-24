# Líneas y flechas (2): la clase base de puntas y siete formas de punta de flecha

Siguiendo desde [Líneas y flechas (1)](02-Líneas-y-flechas-1-segmentos-de-línea-líneas-discontinuas-y-flechas.md): `TipableVMobject` es la clase base de todo objeto que "puede recibir una punta de flecha" (`Line` / `Arrow` / `Arc` / `Circle` heredan de ella). Esta página cubre primero sus tres parámetros de constructor y los dos métodos `add_tip` / `get_tip`, y después presenta las siete formas de punta intercambiables (`mobject/geometry/tips.py`).

Las puntas son curvas personalizadas y pasan por el mecanismo genérico de respaldo de bezier — la clase base de puntas y las siete formas de punta de flecha se han verificado en renderizado (2026-10-11), y ambos ejemplos de esta página se han renderizado y verificado.

## Parámetros

### TipableVMobject: tip_length / add_tip / get_tip

```python
def __init__(self, tip_length: float = 0.35,
             normal_vector: Vector3DLike = [0, 0, 1],
             tip_style: dict | None = None, **kwargs: Any) -> None:  # TipableVMobject

def add_tip(self, tip: ArrowTip | None = None,
            tip_shape: type[ArrowTip] | None = None,
            tip_length: float | None = None,
            tip_width: float | None = None,
            at_start: bool = False) -> Self:  # TipableVMobject.add_tip

def get_tip(self) -> VMobject:  # TipableVMobject.get_tip
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `tip_length` | `float` | `0.35` | longitud de la punta (se da en la construcción; `add_tip(tip_length=)` puede sobrescribirla) |
| `normal_vector` | `array-like` | `OUT` (`[0,0,1]`) | vector normal del plano en el que yace la punta; **no cambiar** |
| `tip_style` | `dict \| None` | `None` | un dict de sobrescrituras de estilo de punta; normalmente se deja como `None` |
| `tip` | `ArrowTip \| None` | `None` | (`add_tip`) pase directamente una **instancia de punta ya creada** — elija entre esta y `tip_shape` |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | (`add_tip`) pase la **clase misma** (sin paréntesis), p. ej. `ArrowSquareTip` |
| `tip_length` | `float \| None` | `None` | (`add_tip`) sobrescribe la longitud de punta dada en la construcción |
| `tip_width` | `float \| None` | `None` | (`add_tip`) sobrescribe el ancho de la punta |
| `at_start` | `bool` | `False` | `True` = instala la punta en el extremo **inicial** (por defecto va en el extremo final) |

> **Devuelve**: `add_tip(...)` devuelve el propio objeto (encadenable, funciona con `.animate`); `get_tip()` devuelve el objeto punta — tenga en cuenta que **no recibe argumentos** (no es `get_tip(0)`), y con dos puntas devuelve la del extremo final; para obtenerlas todas a la vez use `get_tips()` (devueltas en el orden en que se instalaron). `TipableVMobject` normalmente no se instancia directamente; en su lugar, se llaman sus métodos sobre un objeto ya creado, como `Line` / `Arc`.

#### Ejemplo: instalación, obtención e intercambio de puntas en líneas y arcos

Cinco filas:

- la primera es una línea simple **sin punta**;
- a la segunda se le da `tip_length=0.6` en la construcción; luego `add_tip()` instala una punta y `get_tip()` la recupera y la colorea de amarillo (lo que demuestra que se recuperó);
- la tercera instala la punta en el extremo izquierdo con `at_start=True`;
- la cuarta pasa una punta cuadrada ya creada con `tip=`;
- a la derecha, un arco también tiene una punta instalada en su cola.

```python
from real_time_manim import (
    Scene, Line, Arc, Arrow, Text,
    StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
    ArrowCircleTip, ArrowCircleFilledTip, ArrowSquareTip, ArrowSquareFilledTip,
    BLUE, RED, GREEN, TEAL, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipsBaseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02b-add_tip / get_tip / tip_length", font_size=30, color=YELLOW)
        title.to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— las líneas no tienen punta por defecto; add_tip() instala una en el sitio ——
        ln1 = Line([-5.5, 2.0, 0], [0.5, 2.0, 0], color=BLUE, stroke_width=7)   # Line no tiene punta por defecto
        c1 = Text("Line (no tip yet)", font_size=22, color=GREY_B).next_to(ln1, DOWN, buff=0.15)
        win.play(Create(ln1), FadeIn(c1), run_time=1.2)   # dibujar la línea simple + el rótulo

        # —— tip_length se da en la construcción; get_tip() recupera el objeto punta ——
        ln2 = Line([-5.5, 0.75, 0], [0.5, 0.75, 0], color=RED, stroke_width=7, tip_length=0.6)   # dar tip_length en la construcción
        c2 = Text("tip_length=0.6 + add_tip() + get_tip()", font_size=20, color=GREY_B)
        c2.next_to(ln2, DOWN, buff=0.15)   # el rótulo está debajo
        win.play(Create(ln2), run_time=1.0)   # dibujar primero la línea simple
        win.play(ln2.animate.add_tip(), run_time=1.0)   # instalar la punta con tip_length=0.6
        tip = ln2.get_tip()   # recuperar la punta recién instalada (get_tip no recibe argumentos)
        win.play(tip.animate.set_color(YELLOW), FadeIn(c2), run_time=0.9)   # colorear la punta de amarillo para demostrar que se recuperó

        # —— at_start: instalar la punta en el extremo inicial ——
        ln3 = Line([-5.5, -0.5, 0], [0.5, -0.5, 0], color=GREEN, stroke_width=7)   # el inicio está a la izquierda
        c3 = Text("add_tip(at_start=True)", font_size=22, color=GREY_B).next_to(ln3, DOWN, buff=0.15)
        win.play(Create(ln3), run_time=0.9)   # dibujar primero la línea simple
        win.play(ln3.animate.add_tip(at_start=True), FadeIn(c3), run_time=1.0)   # instalar la punta en el extremo izquierdo

        # —— tip=: pasar directamente una instancia de punta ya creada ——
        ln4 = Line([-5.5, -1.75, 0], [0.5, -1.75, 0], color=TEAL, stroke_width=7)   # a punto de instalar una punta cuadrada
        c4 = Text("add_tip(tip=ArrowSquareTip(...))", font_size=18, color=GREY_B)
        c4.next_to(ln4, DOWN, buff=0.15)   # el rótulo está debajo
        win.play(Create(ln4), run_time=0.9)   # dibujar primero la línea simple
        win.play(ln4.animate.add_tip(tip=ArrowSquareTip(length=0.42)), FadeIn(c4), run_time=1.0)   # instalar la instancia de punta cuadrada ya creada

        # —— cualquier arco también puede recibir una punta (una punta de flecha en la cola del arco) ——
        arc = Arc(radius=1.1, start_angle=-PI / 4, angle=PI / 2, color=YELLOW, stroke_width=7)
        arc.shift([4.6, 1.0, 0])   # un arco en la parte superior derecha
        c5 = Text("arc.add_tip(tip_length=0.3)", font_size=22, color=GREY_B).move_to([4.6, -0.6, 0])
        win.play(Create(arc), run_time=1.0)   # dibujar primero el arco
        win.play(arc.animate.add_tip(tip_length=0.3), FadeIn(c5), run_time=1.0)   # instalar una punta en la cola del arco + rótulo
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: las primeras cuatro líneas recorren las cuatro formas de usar `add_tip`.

- Una línea simple no tiene punta.
- Una punta con una longitud de `0.6` fijada en la construcción (`get_tip()` la recupera y la colorea de amarillo, de modo que se ve visiblemente que "se recuperó").
- `at_start=True` instala la punta en el otro extremo.
- `tip=ArrowSquareTip(...)` instala una instancia ya creada.

El lado derecho muestra que "las puntas no son exclusivas de las líneas": un `Arc` recibe una punta en su cola, con el rótulo que indica `tip_length=0.3`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tips_base.mp4" controls width="560"></video>

> Nota:
>
> - `get_tip()` **no recibe argumentos** (cualquier referencia antigua que muestre `get_tip(0)` es incorrecta); para todas las puntas use `get_tips()`.
> - `tip=` recibe una **instancia**, mientras que `tip_shape=` recibe una **clase** — escriba `tip_shape=ArrowSquareTip` sin paréntesis, y `tip=ArrowSquareTip(length=0.42)` con ellos.
> - Cuando aparecen a la vez un `tip_length` de construcción y `add_tip(tip_length=)`, gana el segundo.
> - `Line` es simple y no tiene punta por defecto; `Arrow` es la que viene con una punta — no espere a que aparezca una punta por sí sola en una `Line`.

### Las siete formas de punta: valores válidos para tip_shape

```python
StealthTip(fill_opacity=1, stroke_width=3, length=0.175, start_angle=PI, **kwargs)
ArrowTriangleTip(fill_opacity=0, stroke_width=3, length=0.35, width=0.35, start_angle=PI, **kwargs)
ArrowTriangleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowCircleTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowCircleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowSquareTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowSquareFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `fill_opacity` | `float` | hueco `0` / relleno `1` | si está relleno; tenga en cuenta que `StealthTip` está **relleno** por defecto (`1`) |
| `stroke_width` | `float` | hueco `3` / relleno `0` | ancho del trazo, complementario al relleno |
| `length` | `float` | `0.35` (`0.175` para `StealthTip`) | longitud de la punta; en las versiones rellenas se pasa mediante `**kwargs` (verificado: `ArrowTriangleFilledTip(length=0.5)` surte efecto) |
| `width` | `float` | `0.35` | ancho de la punta; solo `ArrowTriangleTip` lo enumera explícitamente, las demás formas son "longitud igual a ancho" o lo reciben mediante `**kwargs` |
| `start_angle` | `float` | `PI` | orientación de la punta (radianes); **no cambiar** |

> **Devuelve**: la clase de punta misma (una subclase de `ArrowTip`; `ArrowTip` hereda de `VMobject`). Las siete vienen en pares — las versiones huecas son `fill_opacity=0 + stroke_width=3` y las versiones rellenas son `fill_opacity=1 + stroke_width=0`; la única excepción es `StealthTip`, que no tiene versión hueca emparejada, viene rellena y es más corta y pequeña.

#### Ejemplo: siete puntas comparadas fila por fila

Siete flechas azules con los mismos parámetros (`buff=0`, `stroke_width=6`), cambiando solo `tip_shape=` en cada una, con los nombres de las clases listados a la derecha. Tenga en cuenta que `tip_shape` recibe una **clase** (sin paréntesis); `StealthTip` es una punta rellena corta, y los tres grupos `Arrow*Tip` emparejan cada uno una versión hueca y una rellena.

```python
from real_time_manim import (
    Scene, Line, Arc, Arrow, Text,
    StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
    ArrowCircleTip, ArrowCircleFilledTip, ArrowSquareTip, ArrowSquareFilledTip,
    BLUE, RED, GREEN, TEAL, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT, PI, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipShapesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("02b-7 tip shapes (tip_shape=...)", font_size=30, color=YELLOW)
        title.to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        names = ["StealthTip", "ArrowTriangleTip", "ArrowTriangleFilledTip",
                 "ArrowCircleTip", "ArrowCircleFilledTip",
                 "ArrowSquareTip", "ArrowSquareFilledTip"]   # los nombres de las siete clases de punta
        shapes = [StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
                  ArrowCircleTip, ArrowCircleFilledTip,
                  ArrowSquareTip, ArrowSquareFilledTip]   # las siete clases mismas (pase clases, no instancias)
        ys = [2.6, 1.7, 0.8, -0.1, -1.0, -1.9, -2.8]   # coordenadas y de las siete filas
        for name, shape, y in zip(names, shapes, ys):   # dibujar fila por fila: flecha + nombre de clase a la derecha
            a = Arrow([-5.2, y, 0], [2.2, y, 0], buff=0, stroke_width=6,
                      tip_shape=shape)   # tip_shape recibe una "clase", sin paréntesis
            lab = Text(name, font_size=22, color=GREY_B).next_to(a, RIGHT, buff=0.3)
            win.play(Create(a), FadeIn(lab), run_time=1.0)   # dibujar la flecha + el rótulo con el nombre de la clase
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `zip` alinea tres listas — nombres de clase, clases y coordenadas y — y recorre siete filas; cada fila es una flecha azul con los mismos parámetros cuya única variable es `tip_shape=`, con el nombre de la clase fijado a la derecha. Se comparan de un vistazo: `StealthTip` está rellena y tiene la punta más corta; los grupos triángulo / círculo / cuadrado colocan cada uno la versión hueca (trazo fino) arriba y la versión rellena (sólida) abajo.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tip_shapes.mp4" controls width="560"></video>

> Nota: `tip_shape=` recibe una **clase, no una instancia** — si escribe `tip_shape=ArrowSquareTip()` (con paréntesis), debería cambiar a `tip=ArrowSquareTip(...)`. Para cambiar la punta predeterminada de un `Arrow` a alguna forma, basta con `Arrow(..., tip_shape=...)` (que es exactamente lo que hace este ejemplo); al cambiar estilos en lote, guardar `tip_shape` en una variable y pasarla es lo más cómodo.

---

Véase también: [Líneas y flechas](02-Líneas-y-flechas-1-segmentos-de-línea-líneas-discontinuas-y-flechas.md) · [Ángulos y cuadros de llamada](04-Ángulos-y-cajas-de-anotación-1-ángulos-y-cajas-de-resaltado.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md)
