# Construcción, contenedores y añadir/eliminar (avanzado)

Recorrido del árbol de familia, establecimiento masivo de atributos y hooks de construcción: APIs a las que solo se recurre al escribir subclases personalizadas o funciones de utilidad; los scripts de animación ordinarios solo necesitan saber que existen.

## Parámetros

### get_family / family_members_with_points / split

```python
def get_family(recurse: bool = True) -> list[Mobject]
def family_members_with_points() -> list[Mobject]
def split() -> list[Mobject]
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `recurse` | `bool` | `True` | se conserva solo por paridad de firma con la versión OpenGL; cualquier valor se comporta igual |
| (las otras dos no toman argumentos) | — | — | — |

> **Devuelve**: `get_family` entrega una lista plana de **self + todos los descendientes** (en profundidad, sin duplicados); `family_members_with_points` conserva solo los objetos que **realmente poseen vértices** (los propios contenedores y los grupos vacíos se descartan); `split` entrega «self (si tiene puntos) + hijos **directos**», la base de la indexación y la iteración.

#### Ejemplo: tres recorridos del árbol de familia

Un `Group` externo contiene un `VGroup` de dos cuadrados, un `Group` vacío y un cuadrado independiente: lo que devuelve cada uno de los tres recorridos se ve con claridad y, por último, se colorea cada objeto de `family_members_with_points`; solo se colorean los tres cuadrados reales.

```python
from real_time_manim import Scene, Group, VGroup, Square, \
    RED, BLUE, GREEN, ORANGE, YELLOW, PURPLE, RIGHT, UP, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FamilyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        inner = VGroup(Square(color=RED, side_length=1.0), Square(color=BLUE, side_length=1.0))   # capa interna: dos cuadrados
        inner.arrange(RIGHT, buff=0.4)   # alinear la capa interna
        empty = Group()   # contenedor vacío: ni un solo vértice
        solo = Square(color=GREEN, side_length=1.0)   # cuadrado independiente
        outer = Group(inner, empty, solo)   # capa externa: el grupo interno, el grupo vacío, un cuadrado
        inner.shift(LEFT * 2.2)   # colocar el grupo interno a la izquierda (no usar arrange: el grupo vacío tiene ancho cero y se apretujarían)
        solo.shift(RIGHT * 2.2)   # colocar el cuadrado independiente a la derecha
        outer.shift(UP * 1.0)   # elevar un poco todo el árbol
        self.add(outer)   # añadir todo el árbol a la escena
        print("get_family =", len(outer.get_family()), [type(m).__name__ for m in outer.get_family()])   # self + todos los descendientes
        print("family_members_with_points =", [type(m).__name__ for m in outer.family_members_with_points()])   # solo los que poseen vértices
        print("split =", [type(m).__name__ for m in outer.split()])   # self (si tiene puntos) + hijos directos
        for i, m in enumerate(outer.family_members_with_points()):   # los objetos sobre los que shift/scale actúan realmente
            m.set_color([ORANGE, YELLOW, PURPLE][i])   # colorearlos uno a uno: solo se colorean los tres cuadrados
        win.play(Wait(0.6))   # pausar 0.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: construye un árbol de objetos de tres niveles (un `Group` externo → un `VGroup` interno de dos cuadrados + un `Group` vacío + un cuadrado independiente) y luego imprime el resultado de los tres recorridos una vez que está en pantalla:

- `get_family` aplana todo el árbol (incluidos todos los contenedores).
- `family_members_with_points` deja solo los tres cuadrados que poseen vértices.
- `split` ve solo un nivel.

Por último, los tres cuadrados se colorean de naranja, amarillo y morado en el orden de `family_members_with_points`; los que cambian de color en pantalla son exactamente los tres que «realmente poseen datos geométricos».

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-family.mp4" controls width="560"></video>

> Nota: el conjunto de objetos sobre los que actúan realmente las transformaciones geométricas como `shift` / `scale` / `rotate` es `family_members_with_points()`, así que los contenedores vacíos no se estiran, y el texto se mueve como un todo mientras su conjunto de puntos de glifos lo sigue. El argumento `recurse` de `get_family` es decorativo (solo lo usa la versión OpenGL); no espere que pasar `False` le dé solo un nivel.

### has_points / has_no_points / get_num_points

```python
def has_points() -> bool
def has_no_points() -> bool
def get_num_points() -> int
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| (ninguna toma argumentos) | — | — | un contenedor vacío (un `Group` recién construido) tiene 0 puntos; objetos geométricos como `Square` poseen vértices; `Text` en sí tiene 0 puntos: todos viven en sus hijos de glifo |

> **Devuelve**: `has_points` / `has_no_points` devuelven `bool`; `get_num_points` devuelve `int`.

#### Ejemplo: recuentos de puntos de un contenedor vacío / un cuadrado / texto

Se consulta el recuento de puntos de cada uno de los tres objetos: el `Group` vacío es todo «vacío», `Square` posee 16 vértices, y `Text` en sí tiene 0 puntos, con los puntos repartidos entre sus hijos de glifo.

```python
from real_time_manim import Scene, Group, Square, Text, \
    BLUE, YELLOW, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        g = Group()   # contenedor vacío
        sq = Square(color=BLUE, side_length=1.6)   # un cuadrado con vértices
        txt = Text("points", font_size=36, color=YELLOW)   # texto: los puntos viven en sus hijos de glifo
        sq.shift(LEFT * 3.2)   # colocar el cuadrado a la izquierda
        txt.shift(RIGHT * 2.4)   # colocar el texto a la derecha
        self.add(sq, txt)   # añadir ambos objetos a la escena
        print("empty Group: has_points =", g.has_points(), "has_no_points =", g.has_no_points(), "get_num_points =", g.get_num_points())   # todo «vacío»
        print("Square: has_points =", sq.has_points(), "get_num_points =", sq.get_num_points())   # el cuadrado posee vértices
        print("Text itself get_num_points =", txt.get_num_points(), "| glyphs =", [m.get_num_points() for m in txt.submobjects])   # los puntos están en los glifos
        win.play(FadeIn(sq), FadeIn(txt), run_time=0.5)   # hacer aparecer ambos objetos con FadeIn
        win.play(Wait(0.5))   # pausar 0.5 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: consulta los recuentos de puntos del `Group` vacío, el `Square` y `Text("points")` y los imprime en la consola: el grupo vacío da `has_points=False` / `has_no_points=True` / recuento 0; el recuento del cuadrado es 16 (puntos de muestra de la forma); el texto **en sí** tiene 0 puntos, y solo el hijo de glifo de cada letra posee vértices. El cuadrado y el texto aparecen con fundido en pantalla para que pueda comparar los números de la consola con los objetos.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-points.mp4" controls width="560"></video>

> Nota: para contar los vértices totales de un objeto complejo, use `get_all_points().shape[0]` (véase [03-Medición](03-Medición-lectura-de-tamaños-y-posiciones.md)) en lugar de llamar directamente a `get_num_points` sobre `Text`, ya que este último solo le dirá 0. Estos tres métodos son consultas puras y no cambian ningún estado.

### set

```python
def set(**kwargs: Any) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `**kwargs` | cualquiera | — | pares «nombre de atributo=valor», equivalente a escribir `mob.foo = v` uno a uno; **acepta** atributos que realmente existan en el objeto, como `width=`, `color=`, `fill_opacity=` |

> **Devuelve**: `self`, encadenable. Se usa principalmente con `.animate` (véase [07-Sintaxis de animate](07-La-sintaxis-.animate.md)): `win.play(rect.animate.set(width=7))`. El estilo heredado `mob.get_foo()` / `mob.set_foo(v)` sigue funcionando, pero emite un `DeprecationWarning`; prefiera el acceso a atributos o `set`.

#### Ejemplo: `set` con `.animate`

`rect.animate.set(width=..., color=...)` cambia varios atributos a la vez y reproduce una transición; un `set` sin `animate` cambia al instante; después, el método heredado `set_width` muestra el `DeprecationWarning`.

```python
import warnings

from real_time_manim import Scene, Rectangle, \
    BLUE, ORANGE
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        rect = Rectangle(width=3.0, height=1.4, color=BLUE, fill_opacity=0.6)   # un rectángulo
        self.add(rect)   # añadirlo a la escena
        win.play(rect.animate.set(width=5.0, color=ORANGE), run_time=0.7)   # "set" con animate: cambiar varios atributos a la vez
        rect.set(fill_opacity=1.0)   # sin "animate" el cambio es instantáneo
        print("rect.width =", rect.width, "| rect.color =", rect.color)   # verificar leyendo los atributos de vuelta
        with warnings.catch_warnings(record=True) as w:   # el get_foo / set_foo heredado emite una advertencia
            warnings.simplefilter("always")
            rect.set_width(4.0)   # estilo heredado: funciona, pero emite un DeprecationWarning
            print("legacy warning =", [str(x.message)[:24] for x in w])   # echar un vistazo al texto de la advertencia
        win.play(Wait(0.5))   # pausar 0.5 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: un rectángulo azul translúcido aparece en pantalla. `rect.animate.set(width=5.0, color=ORANGE)` combina «hacerse más ancho» y «volverse naranja» en **una** animación de transición; luego `rect.set(fill_opacity=1.0)` sin `animate` es una asignación directa que surte efecto al instante. La consola imprime el `width` / `color` releídos para verificar el cambio. Por último, el método heredado `rect.set_width(4.0)` cambia el ancho una vez, y el texto del `DeprecationWarning` que emite se captura y se imprime.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set.mp4" controls width="560"></video>

> Nota: los atributos de `.animate.set(...)` deben ser interpolables entre el estado inicial y el final (los números y los colores sirven); un atributo de tipo cadena solo puede saltar instantáneamente. `set` no hace ninguna validación, así que un nombre de atributo mal escrito es solo una asignación dinámica ordinaria: ninguna reacción en pantalla y ningún error que rastrear. Si no está seguro de si existe un atributo, ejecute `dir(mob)` para echar un vistazo.

### set_default (método de clase)

```python
def set_default(**kwargs: Any) -> None
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `**kwargs` | cualquiera | — | argumentos de palabra clave de `__init__` que se van a sobrescribir, p. ej. `side_length=1.0` |

> **Devuelve**: `None`. Cambia el valor por defecto para las construcciones posteriores de **esa clase**; afecta solo a los objetos creados después, nunca a los existentes. Llamarlo sin argumentos **restaura los valores por defecto originales**.

#### Ejemplo: `set_default` cambiando la longitud de lado por defecto

Construya un cuadrado → cambie la longitud de lado por defecto de `Square` a 1 y el color a amarillo → construya otro (usando los nuevos valores por defecto) → llame sin argumentos para restaurar → construya uno más; los tres cuadrados se alinean en fila para compararlos.

```python
from real_time_manim import Scene, VGroup, Square, \
    YELLOW, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        before = Square()   # cuadrado por defecto: longitud de lado 2, blanco
        Square.set_default(side_length=1.0, color=YELLOW)   # cambiar la longitud de lado por defecto de "Square" a 1 y el color por defecto a amarillo
        after = Square()   # el nuevo objeto usa los nuevos valores por defecto
        Square.set_default()   # llamado sin argumentos: restaurar los valores por defecto originales
        back = Square()   # construir uno más: de vuelta a los valores por defecto
        trio = VGroup(before, after, back)   # los tres cuadrados como un solo grupo
        trio.arrange(RIGHT, buff=0.8)   # alinearlos para que la diferencia de tamaño sea evidente
        self.add(trio)   # añadirlos a la escena
        print("side length:", before.width, after.width, back.width)   # 2.0 1.0 2.0
        win.play(FadeIn(trio), run_time=0.6)   # hacer aparecer todo el grupo con FadeIn
        win.play(Wait(0.5))   # pausar 0.5 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: primero se construye un cuadrado blanco con los valores por defecto (`Square` tiene una longitud de lado por defecto de **2**); luego `Square.set_default(side_length=1.0, color=YELLOW)` cambia los valores por defecto de construcción de `Square`, y el cuadrado construido justo después es uno pequeño y amarillo. Llamar a `Square.set_default()` sin argumentos restaura de una vez los valores por defecto originales, y el tercer cuadrado vuelve a ser grande y blanco. Los tres cuadrados se alinean en una fila y aparecen con fundido, y la consola imprime las longitudes de lado `2.0 1.0 2.0`: los objetos ya construidos no se ven afectados; solo los construidos después usan los nuevos valores por defecto.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set_default.mp4" controls width="560"></video>

> Nota:
>
> - `set_default` es un **cambio global a nivel de clase** y sigue afectando a todo el código posterior; recuerde restaurarlo con `set_default()` o volver a pasar manualmente los valores antiguos.
> - No tiene efecto sobre objetos existentes; para cambiar objetos existentes en masa, use un método de instancia como `set` o `set_color`.
> - La longitud de lado por defecto de `Square` es 2, no 1; no haga el diseño asumiendo un tamaño.

### reset_points / generate_points / init_colors

```python
def reset_points() -> Self
def generate_points() -> Self
def init_colors(propagate_colors: bool = True) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `propagate_colors` | `bool` | `True` | solo `init_colors`: si se debe propagar el color hacia abajo por la familia |

> **Devuelve**: todos devuelven `self`. Estos son los tres hooks que se llaman en orden dentro del constructor: borrar `points` → generar la forma → inicializar el estilo a partir de `color`. **Solo necesita sobrescribirlos al escribir una subclase personalizada de `Mobject`**; los scripts ordinarios nunca los llaman.

#### Ejemplo: una subclase personalizada y los tres hooks

Una `WideCircle` personalizada sobrescribe `generate_points` para estirar un círculo y convertirlo en una elipse ancha; un círculo simple para comparación se lleva manualmente por «borrar → regenerar → recolorear», observando cómo desaparece y reaparece en el origen.

```python
from real_time_manim import Scene, VGroup, Circle, \
    GREEN, BLUE, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class WideCircle(Circle):   # subclase personalizada: cambiar la forma en un hook de construcción
    def generate_points(self):   # el constructor llama a esto para generar la forma
        super().generate_points()   # primero generar la forma por defecto de "Circle"
        self.stretch(1.6, 0)   # luego estirarla horizontalmente para convertirla en una "elipse ancha"


class HooksDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        wc = WideCircle(radius=0.9, color=GREEN)   # subclase personalizada: estirada después de la generación
        c = Circle(radius=0.9, color=BLUE)   # un círculo simple para comparación
        duo = VGroup(wc, c)   # los dos círculos como un solo grupo
        duo.arrange(DOWN, buff=0.6)   # apilarlos verticalmente
        self.add(duo)   # añadirlos a la escena
        win.play(FadeIn(duo), run_time=0.5)   # hacer aparecer: la elipse ancha queda arriba
        c.reset_points()   # borrar todos los vértices: el círculo desaparece
        win.play(Wait(0.5))   # pausar 0.5 s para verlo desaparecer
        c.generate_points()   # regenerar la forma: el círculo por defecto reaparece en el origen
        c.init_colors()   # reinicializar el estilo a partir de "color"
        win.play(Wait(0.5))   # pausar 0.5 s para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: la `WideCircle` personalizada sobrescribe `generate_points`, genera primero el círculo por defecto y luego lo estira 1,6× en horizontal, de modo que el de arriba en pantalla es una elipse ancha y el círculo simple de abajo es la comparación. Luego se llaman los tres hooks en orden sobre el círculo simple:

- `reset_points()` borra los vértices (el círculo se desvanece en el acto).
- `generate_points()` regenera la forma.
- `init_colors()` lo recolorea a partir de `color`.

El círculo reaparece en el **origen** (`generate_points` genera una forma alrededor del origen y no recuerda la posición anterior).

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-hooks.mp4" controls width="560"></video>

> Nota: `generate_points` solo funciona donde una subclase **realmente lo sobrescribe**: `Circle` / `Arc` generan su forma en un hook, así que tanto sobrescribirlo como volver a llamarlo funcionan; `Square` / `Triangle` / `Polygon` establecen sus puntos directamente en `__init__`, y el `generate_points` de la clase base no hace nada, por lo que llamar a `reset_points()` y después a `generate_points()` sobre ellos **no** hará reaparecer la forma (medido en 0.21). Además, una forma regenerada queda en el origen y su disposición de vértices puede cambiar; para conservar posición y estilo, añada `move_to` / `init_colors` usted mismo.

---

Véase también: [Construcción y contenedores](01-Construcción-contenedores-y-add-remove.md) · [Estilo y color](05-Estilo-y-color-nivel-Mobject.md)
