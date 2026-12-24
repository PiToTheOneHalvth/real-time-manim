# Polígonos y estrellas (1): la familia Polygram

Las clases de esta sección se definen en `mobject/geometry/polygram.py` y todas heredan `Polygram` → `VMobject`: polígonos dibujados a mano, polígonos regulares, estrellas y el método versátil para redondear esquinas.

`Polygram` / `Polygon` / `Triangle` usan la ruta nativa. `Star(Polygon)` (`polygram.py:465`) también es un polígono y usa el `_send_polygon` **nativo** (`paint.py:1036`), con una aserción dedicada en `tests/test_polygram_groups.py:195` («un `Star` es un grupo de 10 vértices»), ya no es un «respaldo genérico de bezier»; `RegularPolygram` / `RegularPolygon` / `round_corners` se renderizan con los ejemplos de esta página.

Los dos ejemplos de esta página (`polygons` / `stars_round`) se renderizaron el 2026-10-17 y (`frames>4.0` todos 0).

## Parámetros

### Polygram, Polygon, RegularPolygon (en los ejemplos de esta página), Triangle

```python
def __init__(self, *vertex_groups: ArrayLike, color: ManimColor = BLUE,
             **kwargs: Any) -> None:  # Polygram

def __init__(self, *vertices: ArrayLike, **kwargs: Any) -> None:  # Polygon

def __init__(self, n: int = 6, **kwargs: Any) -> None:  # RegularPolygon

def __init__(self, **kwargs: Any) -> None:  # Triangle
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | obligatorio | (`Polygram`) **cada argumento posicional = un grupo de vértices**, y cada grupo es a su vez una lista de puntos: escriba `Polygram([p1, p2, p3, p4])`; pasar puntos individuales directamente (`Polygram(p1, p2, ...)`) genera `IndexError` (verificado) |
| `color` | `ManimColor` | `BLUE` | color (azul por defecto; todos los ejemplos lo cambian explícitamente) |
| `*vertices` | `array-like...` | obligatorio | (`Polygon`) coordenadas de los vértices; tras unirlas en orden **se cierra automáticamente**; `[x, y]` omite z, que se rellena con 0 |
| `n` | `int` | `6` | (`RegularPolygon`) número de lados; **acepta** un entero ≥3 |
| `radius` | `float` | `1` | (heredado) circunradio, compartido por `RegularPolygon` / `Triangle` |
| `start_angle` | `float \| None` | `None` | (heredado) ángulo inicial; `None` lo elige automáticamente según la forma |

> **Devuelve**: un objeto polígono cerrado. Métodos habituales: `get_vertices()` devuelve el array de todos los vértices (el ejemplo 2 lo usa para colocar los puntos de los vértices); para `round_corners(...)` véase la segunda subsección. `Triangle` ≡ una especialización de `RegularPolygon(n=3)` que solo le ahorra escribir `n`.

#### Ejemplo: un lazo desordenado, un cuadrilátero irregular, un triángulo equilátero y el cambio de n

La fila superior tiene tres formas: `Polygram` intercala deliberadamente sus cuatro vértices como «arriba-izquierda → abajo-derecha → arriba-derecha → abajo-izquierda» y sus aristas **se autointersecan** formando un lazo (el orden decide la forma); `Polygon` toma cuatro vértices en el orden habitual para un cuadrilátero relleno; `Triangle()` da un triángulo equilátero. La fila inferior solo cambia `n` en `RegularPolygon`, dibujando un conjunto de n=4 / 6 / 8.

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("03-Polygram / Polygon / RegularPolygon / Triangle", font_size=26, color=YELLOW)
        title.to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— Polygram: un grupo de vértices = un argumento posicional, un orden desordenado puede autointersectarse ——
        pb = Polygram([[-5.6, 2.0, 0], [-2.6, 0.8, 0], [-3.6, 2.0, 0], [-4.6, 0.8, 0]],
                      color=TEAL, stroke_width=5)   # vértices intercalados "arriba-izquierda → abajo-derecha → arriba-derecha → abajo-izquierda"
        cap1 = Text("Polygram (crossed order)", font_size=20, color=GREY_B).move_to([-4.6, 0.4, 0])
        win.play(Create(pb), FadeIn(cap1), run_time=1.3)   # dibujar el lazo + leyenda

        # —— Polygon: une en el orden de los vértices, cierra y puede rellenarse ——
        pg = Polygon([-1.6, 2.0, 0], [1.6, 2.0, 0], [0.9, 0.7, 0], [-0.7, 0.7, 0],
                     color=GREEN, fill_opacity=0.55, stroke_width=5)   # un cuadrilátero irregular con cuatro vértices
        cap2 = Text("Polygon(*vertices)", font_size=20, color=GREY_B).move_to([0, 0.4, 0])
        win.play(Create(pg), FadeIn(cap2), run_time=1.3)   # dibujar el cuadrilátero + leyenda

        # —— Triangle: un triángulo equilátero (la especialización n=3) ——
        tri = Triangle(radius=1.2, color=BLUE, fill_opacity=0.55).shift([4.6, 1.5, 0])   # triángulo equilátero
        cap3 = Text("Triangle()", font_size=20, color=GREY_B).move_to([4.6, 0.4, 0])
        win.play(Create(tri), FadeIn(cap3), run_time=1.2)   # dibujar el triángulo + leyenda

        # —— RegularPolygon: la forma cambia en cuanto cambia n ——
        r4 = RegularPolygon(n=4, radius=1.1, color=PURPLE, fill_opacity=0.55).shift([-4.6, -1.5, 0])   # n=4
        r6 = RegularPolygon(n=6, radius=1.1, color=ORANGE, fill_opacity=0.55).shift([0, -1.5, 0])   # n=6
        r8 = RegularPolygon(n=8, radius=1.1, color=BLUE, fill_opacity=0.55).shift([4.6, -1.5, 0])   # n=8
        cap4 = Text("RegularPolygon(n=4 / 6 / 8)", font_size=22, color=GREY_B).move_to([0, -2.8, 0])
        win.play(Create(r4), run_time=1.0)   # dibujar n=4
        win.play(Create(r6), run_time=1.0)   # dibujar n=6
        win.play(Create(r8), FadeIn(cap4), run_time=1.0)   # dibujar n=8 + leyenda
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: la fila superior tiene tres formas una al lado de otra.

- La parte superior izquierda es un `Polygram` en forma de lazo: «los mismos cuatro puntos se autointersecan una vez que cambia el orden en que se escriben».
- El `Polygon` verde del centro une cuatro puntos en orden, cierra y rellena.
- `Triangle()` en la parte superior derecha proporciona un triángulo equilátero directamente.

Los tres polígonos regulares de la fila inferior **solo difieren en `n`** (4 morado / 6 naranja / 8 azul), mostrando directamente que «la forma cambia en cuanto cambia el número de lados».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-polygons.mp4" controls width="560"></video>

> Nota:
>
> - El grupo de vértices de `Polygram` **debe pasarse como un único argumento posicional en su totalidad** (una lista de listas de puntos); pasar puntos individuales directamente genera `IndexError` — `Polygon` es el que toma un argumento posicional por vértice.
> - El orden de los vértices decide cómo se unen las aristas, así que dé los puntos en el orden que produzca las aristas que desea.
> - `radius` vale 1 por defecto, que es muy pequeño; recuerde escalarlo según sea necesario al componer.

### RegularPolygram (en los ejemplos de esta página), Star (`_send_polygon` nativo), Polygram.round_corners (en los ejemplos de esta página)

```python
def __init__(self, num_vertices: int, *, density: int = 2, radius: float = 1,
             start_angle: float | None = None, **kwargs: Any) -> None:  # RegularPolygram

def __init__(self, n: int = 5, *, outer_radius: float = 1,
             inner_radius: float | None = None, density: int = 2,
             start_angle: float = TAU / 4, **kwargs: Any) -> None:  # Star

def round_corners(self, radius: float = 0.5,
                  evenly_distribute_anchors: bool = False,
                  components_per_rounded_corner: int = 2) -> Self:  # Polygram.round_corners
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `num_vertices` / `n` | `int` | obligatorio / `5` | número total de vértices (esquinas); **acepta** un entero ≥3 |
| `density` | `int` | `2` | densidad de conexión — una línea cada cierto número de puntos: `1` = polígono regular, `2` = estrella de dos puntas / estructura de líneas de pentagrama; en `Star` solo se aplica cuando `inner_radius=None` |
| `radius` | `float` | `1` | (`RegularPolygram`) circunradio |
| `outer_radius` | `float` | `1` | (`Star`) radio de los vértices exteriores |
| `inner_radius` | `float \| None` | `None` | (`Star`) radio de los vértices interiores; `None` lo deriva de `density` (déjelo en `None` para proporciones estándar) |
| `start_angle` | `float \| None` | `None` / `TAU/4` | ángulo inicial / rotación; `Star` usa `TAU/4` por defecto para que una punta mire hacia arriba |
| `radius` | `float` | `0.5` | (`round_corners`) radio de las esquinas; **acepta** 0 ~ la mitad del lado más corto |
| `evenly_distribute_anchors` | `bool` | `False` | distribuir los anclajes de manera uniforme; **no cambiar** |
| `components_per_rounded_corner` | `int` | `2` | número de segmentos por esquina redondeada; **no cambiar** |

> **Devuelve**: un objeto estrella / polígono redondeado (`round_corners` devuelve **él mismo** y es encadenable — el ejemplo lo llama justo al final de la cadena de construcción). `RegularPolygram` es el generador compartido detrás de `RegularPolygon` y `Star`; `get_vertices()` también funciona en ellos.

#### Ejemplo: tres estrellas, el mismo trapecio con dos radios de esquina y puntos en los vértices

La fila superior tiene tres estrellas: un pentagrama dorado con un radio interior dado manualmente, la **estructura de líneas** del pentagrama de `RegularPolygram(density=2)` (con sus propias líneas cruzadas incorporadas) y una estrella de siete puntas con `inner_radius=None` dejado a `density=3` para que lo derive. La fila inferior tiene un par de trapecios idénticos que solo cambian el radio de `round_corners` (0.15 frente a 0.55), y el hexágono del extremo derecho coloca un punto amarillo en cada vértice usando `get_vertices()`.

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StarsRoundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena manim llamada "self" a la ventana RTM llamada "win"
        title = Text("03-Star / RegularPolygram / round_corners / get_vertices",
                     font_size=22, color=YELLOW).to_edge(UP, buff=0.2)   # page title
        win.play(Write(title), run_time=1.0)   # escribir el título

        # —— Primera fila: tres estrellas ——
        s5 = Star(n=5, outer_radius=1.1, inner_radius=0.45, color=GOLD, fill_opacity=0.9)
        s5.shift([-4.7, 1.3, 0])   # un pentagrama con radio interior dado manualmente
        cap1 = Text("Star(inner_radius=0.6)", font_size=19, color=GREY_B).move_to([-4.7, -0.05, 0])
        win.play(Create(s5), FadeIn(cap1), run_time=1.2)   # dibujar el pentagrama dorado + leyenda

        rp = RegularPolygram(5, density=2, radius=1.1, color=TEAL, stroke_width=5)
        rp.shift([-0.6, 1.3, 0])   # la clase base del pentagrama: unir cada dos puntos (líneas cruzadas incorporadas)
        cap2 = Text("RegularPolygram(density=2)", font_size=19, color=GREY_B).move_to([-0.6, -0.05, 0])
        win.play(Create(rp), FadeIn(cap2), run_time=1.2)   # dibujar la estructura de líneas del pentagrama + leyenda

        s7 = Star(n=7, outer_radius=1.1, density=3, color=BLUE, fill_opacity=0.6)
        s7.shift([4.6, 1.3, 0])   # estrella de siete puntas: inner_radius dejado a density para derivarlo
        cap3 = Text("Star(n=7, density=3)", font_size=19, color=GREY_B).move_to([4.6, -0.05, 0])
        win.play(Create(s7), FadeIn(cap3), run_time=1.2)   # dibujar la estrella de siete puntas + leyenda

        # —— Segunda fila: trapecios idénticos, que difieren solo en el radio de las esquinas ——
        t1 = Polygon([-5.9, -0.7, 0], [-3.3, -0.7, 0], [-3.7, -2.5, 0], [-5.5, -2.5, 0],
                     color=ORANGE, fill_opacity=0.55).round_corners(0.15)   # redondeo ligero
        cap4 = Text("round_corners(0.15)", font_size=19, color=GREY_B).move_to([-4.6, -2.85, 0])
        win.play(Create(t1), FadeIn(cap4), run_time=1.2)   # dibujar el trapecio ligeramente redondeado + leyenda

        t2 = Polygon([-2.7, -0.7, 0], [-0.1, -0.7, 0], [-0.5, -2.5, 0], [-2.3, -2.5, 0],
                     color=PURPLE, fill_opacity=0.55).round_corners(0.55)   # redondeo fuerte
        cap5 = Text("round_corners(0.55)", font_size=19, color=GREY_B).move_to([-1.4, -2.85, 0])
        win.play(Create(t2), FadeIn(cap5), run_time=1.2)   # dibujar el trapecio fuertemente redondeado + leyenda

        # —— get_vertices(): marcar cada vértice ——
        hexa = RegularPolygon(n=6, radius=1.1, color=BLUE, fill_opacity=0.3).shift([4.6, -1.6, 0])   # un hexágono vacío
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in hexa.get_vertices()])   # colocar puntos amarillos en los vértices
        cap6 = Text("get_vertices() -> dots", font_size=19, color=GREY_B).move_to([4.6, -2.85, 0])
        win.play(Create(hexa), run_time=1.0)   # dibujar primero el hexágono
        win.play(FadeIn(dots), FadeIn(cap6), run_time=1.0)   # los puntos amarillos de los vértices + leyenda
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: las tres estrellas de la fila superior demuestran cada una una forma de fijar el tamaño.

- A la estrella dorada se le da `inner_radius=0.6` manualmente (puntas más afiladas).
- El `RegularPolygram(5, density=2)` verde azulado muestra el generador en sí (una estructura de líneas cuyas cinco aristas se cruzan entre sí).
- La estrella azul tiene siete puntas y deja que `density=3` derive su radio interior.

Los dos trapecios de la fila inferior tienen **formas idénticas** y solo difieren en el radio de `round_corners`: 0.15 redondea solo ligeramente y 0.55 redondea de forma notable. El hexágono del extremo derecho dibuja primero el contorno vacío y luego coloca un punto amarillo en cada uno de los seis vértices que devuelve `get_vertices()`, verificando «número de vértices = 6».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-stars_round.mp4" controls width="560"></video>

> Nota:
>
> - Con `density=1`, `RegularPolygram` degenera en un polígono regular (la misma forma que `RegularPolygon`).
> - La `density` de `Star` solo tiene efecto cuando `inner_radius=None` — cuando se dan ambos, prevalece `inner_radius`.
> - `round_corners` es un **método encadenable** (devuelve el propio objeto); un radio mayor que la mitad del lado más corto se come el lado por completo y deforma la forma, y el trapecio del ejemplo, de 1.8 de alto, con 0.55 ya es una demostración cercana al límite.
> - Cuando `RegularPolygram` / `Star` se dibujan con `Create`, el trazo sigue el orden de los vértices, por lo que una estrella cruzada muestra un proceso de «enhebrado» — eso es normal.

---

Véase también: [Rectángulos y polígonos especiales](03b-Polígonos-y-estrellas-2-rectángulos-y-polígonos-especiales.md) · [Operaciones booleanas](05-Operaciones-booleanas.md) · [Estilos de VMobject](07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md)
