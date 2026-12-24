# Construcción, contenedores y add/remove

`Mobject` es la clase base de todo objeto visible. Esta página cubre sus parámetros del constructor, el contenedor `Group` y la adición, eliminación y acceso por índice a los hijos — cuatro puntos de entrada que ningún script de animación puede evitar.

## Parámetros

### clase Mobject

```python
def __init__(self, color: ParsableManimColor | list[ParsableManimColor] = WHITE,
             name: str | None = None, dim: int = 3,
             target: Mobject | None = None, z_index: float = 0) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `color` | cadena de color / `ManimColor` / lista de colores | `WHITE` | color del objeto. **Acepta**: `"red"`, `"#ff0000"`, `RED`, `ManimColor("#83c167")`; también acepta una lista de colores (algunas subclases colorean cada hijo a partir de la lista). Las subclases lo consumen en `init_colors()` para configurar el trazo y el relleno |
| `name` | `str \| None` | `None` | nombre del objeto. **Acepta** cualquier cadena; por defecto toma el nombre de la clase (p. ej., `Square`); solo afecta a la salida de depuración, como `repr`, así que puede cambiarlo libremente |
| `dim` | `int` | `3` | dimensión de las coordenadas de los vértices. **No cambiar**: en la práctica solo funciona `3`; cualquier otro valor provoca que las dimensiones del arreglo de puntos no coincidan. Es un parámetro puramente interno de las subclases personalizadas |
| `target` | `Mobject \| None` | `None` | el espacio de caché `.target`. **No establecerlo manualmente**: lo rellena `generate_target()` (véase [06-Copiar, derivar y estado](06-Copiar-derivar-y-estado.md)); forzar un valor entra fácilmente en conflicto con `MoveToTarget` |
| `z_index` | `float` | `0` | orden de pintado en el renderizado. **Acepta** cualquier número; cuanto mayor, más arriba se sitúa; no está relacionado con el orden de `add` (solo cuando los `z_index` son iguales se recurre al orden de adición) |

> **Devuelve**: nada (construye una instancia). Las subclases (`Square`, `Text`, `Circle`, …) pasan estos 5 parámetros sin cambios a través de `**kwargs`, así que puede escribirlos en el constructor de **cualquier** subclase.

#### Ejemplo: cambiar `color` / `name` / `z_index`

Dos cuadrados del mismo tamaño se desplazan para solaparse: el que se añade después a la escena es azul, pero el rojo tiene el `z_index=2` mayor, así que en la zona de solapamiento el rojo siempre queda por encima del azul — eso es lo que hace `z_index`. `name` no cambia el fotograma, solo el nombre del objeto en la salida de consola. `dim` / `target` son parámetros internos; el ejemplo solo imprime sus valores actuales para echar un vistazo.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        front = Square(color=RED, side_length=2.4, fill_opacity=0.8, name="hero", z_index=2)   # nombre "hero", capa 2
        back = Square(color=BLUE, side_length=2.4, fill_opacity=0.8)   # todo lo demás por defecto: el nombre se toma de la clase, z_index=0
        back.shift(RIGHT * 1.2)   # desplazarlo un poco a la derecha para que los dos cuadrados se solapen
        self.add(front, back)   # "front" se añade antes que "back", pero la capa más alta sigue mostrándose encima
        print("color =", back.color, "| name =", back.name, "| dim =", back.dim)   # color, nombre, dimensión de las coordenadas de los vértices
        print("target =", front.target, "| z_index =", front.z_index, back.z_index)   # la caché de target está vacía por defecto
        win.play(FadeIn(front), FadeIn(back), run_time=1.2)   # hacer aparecer ambos cuadrados juntos
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: primero abre una ventana RTM y vincula la escena a ella; después crea dos cuadrados idénticos — el rojo se llama `hero` y tiene capa 2, el azul no pasa nada y toma todos los valores por defecto. El azul se desplaza 1.2 a la derecha para que se solapen, y luego ambos se añaden a la escena: "primero el rojo, después el azul".

La consola imprime los valores reales de los parámetros del constructor `color` / `name` / `dim` / `target` / `z_index`. En el fotograma se puede ver que, aunque el azul se añadió a la escena después, **no** cubre al rojo en la zona de solapamiento — porque el `z_index` mayor se renderiza encima.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-ctor.mp4" controls width="560"></video>

> Nota:
>
> - `Square` solo tiene trazo y ningún relleno por defecto; el ejemplo pasa explícitamente `fill_opacity=0.8`; de lo contrario, ambos cuadrados serían huecos y no se podría distinguir cuál cubre a cuál en el solapamiento.
> - `z_index` solo recurre al orden de adición cuando son iguales, así que "el último `add` queda encima" es solo una coincidencia de que todos los `z_index` por defecto sean 0.
> - No asigne `target` a mano; ese es territorio de `generate_target()`.

### clase Group

```python
def Group(*mobjects: Mobject, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*mobjects` | cualquier `Mobject` | — | objetos que se meten en el grupo; **acepta cualquier tipo** (incluidos los que no son puramente geométricos, como `Text`, `ImageMobject`) |
| `**kwargs` | `Any` | — | se reenvía a `Mobject.__init__`, por lo que los 5 parámetros de [la sección anterior](#class-mobject) (como `color=`, `z_index=`) también funcionan aquí |

> **Devuelve**: un nuevo `Group`, sin métodos propios (sigue usando el conjunto de `Mobject`). Diferencia con `VGroup`: `VGroup` acepta solo objetos vectoriales (subclases de `VMobject`) y lanza `TypeError` para cualquier otra cosa, mientras que `Group` acepta todo. Añadir dos veces el mismo objeto a un grupo se ignora (para tener dos copias, llame primero a `.copy()`).

#### Ejemplo: `Group` mezclando tipos diferentes

Un cuadrado, un texto y un punto —tres objetos de tipos diferentes— se meten en un único `Group`, luego se colocan y se hacen aparecer como un solo objeto; el ejemplo también muestra que una adición duplicada se ignora y que `VGroup` rechaza los objetos no vectoriales.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=1.2)   # cuadrado
        label = Text("G", font_size=48, color=YELLOW)   # texto: una clase distinta de la del cuadrado
        dot = Dot(color=GREEN, radius=0.35)   # punto: otro tipo más
        g = Group(sq, label, dot, z_index=1)   # "Group" acepta cualquier tipo; "z_index" se reenvía a Mobject
        g.arrange(RIGHT, buff=0.6)   # alinear los tres hijos en una fila
        self.add(g)   # añadir el grupo completo a la escena
        print("len(g) =", len(g), "| type =", [type(m).__name__ for m in g])   # los tres hijos están ahí
        g.add(sq)   # añadir el mismo objeto otra vez: se ignora, solo se conserva una copia
        print("len(g) after duplicate add =", len(g))   # siguen siendo 3
        try:
            VGroup(Mobject())   # "VGroup" acepta solo objetos vectoriales
        except TypeError as exc:   # un "Mobject" desnudo no tiene datos vectoriales
            print("VGroup rejects non-vector objects ->", exc)
        win.play(FadeIn(g), run_time=1.2)   # hacer aparecer el grupo completo
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: mete un cuadrado, el texto `G` y un punto —tres objetos de tipos diferentes— en un único `Group`, los alinea en una fila con `arrange`, luego añade el grupo completo a la escena y lo hace aparecer como uno solo. La consola imprime que el grupo contiene 3 hijos y el tipo de cada uno. Después se vuelve a hacer `add` del cuadrado —el grupo sigue conteniendo solo 3, el duplicado se ignora. Por último, se usa un `Mobject` desnudo para construir un `VGroup`, lo que lanza `TypeError`, lo que demuestra que `VGroup` acepta solo objetos vectoriales.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-group.mp4" controls width="560"></video>

> Nota: los métodos de colocación como `Group.arrange` usan la caja delimitadora de cada hijo, así que mezclar texto y objetos geométricos no supone problema; pero segmentar un `Group` (`g[1:3]`) también devuelve un `Group`, nunca un `VGroup`. Para hacer operaciones de estilo vectorial, como `set_fill`, sobre un grupo entero, un `VGroup` resulta más cómodo.

### add / remove / add_to_back / insert

```python
def add(*mobjects: Mobject) -> Self
def remove(*mobjects: Mobject) -> Self
def add_to_back(*mobjects: Mobject) -> Self
def insert(index: int, mobject: Mobject) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | objetos que se añaden o eliminan (`add` / `remove` / `add_to_back`); `add` ignora los duplicados e imprime una advertencia, `remove` ignora silenciosamente los objetos ausentes |
| `index` | `int` | — | posición de `insert`; los negativos siguen las reglas de las listas de Python |
| `mobject` | `Mobject` | — | objeto que `insert` debe insertar |

> **Devuelve**: todos devuelven `self` para encadenar. **El orden de renderizado = el orden de la lista `submobjects`**: la cabeza de la lista se dibuja primero (abajo) y la cola al final (cubre).
>
> - `add` añade al final de la cola (encima).
> - `add_to_back` antepone a la cabeza (abajo).
> - `insert` establece la posición exacta.
>
> Cuando el padre ya está en la escena, los hijos recién añadidos aparecen automáticamente.

#### Ejemplo: `add` / `remove` / `add_to_back` / `insert`

Un cuadrado rojo y un disco azul ajustan repetidamente su orden de capas: al añadirlo al final, el disco cubre el cuadrado; `remove` lo quita y deja solo el cuadrado; `add_to_back` lo antepone a la cabeza y queda debajo del cuadrado; e `insert(1, ...)` lo vuelve a poner al final.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        box = Square(color=RED, side_length=2.6, fill_opacity=0.8)   # cuadrado rojo (con relleno)
        disc = Circle(color=BLUE, radius=1.25, fill_opacity=0.8)   # disco azul (con relleno)
        g = Group(box)   # meter primero el cuadrado en un "Group"
        g.add(disc)   # add: el disco se añade al final y se muestra encima del cuadrado
        self.add(g)   # añadir el grupo completo a la escena
        win.play(FadeIn(g), run_time=1.0)   # hacer aparecer: el disco cubre el centro del cuadrado
        g.remove(disc)   # remove: el disco sale del grupo; en pantalla solo queda el cuadrado
        win.play(Wait(0.9))   # pausar 0.9 s para ver el resultado
        g.add_to_back(disc)   # add_to_back: el disco se antepone a la cabeza y se muestra debajo del cuadrado
        win.play(Wait(0.9))   # pausar 0.9 s para ver el resultado
        g.remove(disc)   # quitarlo primero: insert no deduplica, un objeto existente obtiene una segunda referencia
        g.insert(1, disc)   # insert: insertar por índice al final; el disco vuelve a cubrir el cuadrado
        win.play(Wait(1.6))   # pausar 1.6 s para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: un cuadrado rojo y un disco azul entran en un `Group`, y unos cuantos cambios en el orden de la lista muestran cómo cambia el orden de las capas.

- `add` añade el disco al final; el disco cubre el cuadrado.
- `remove` lo quita; en pantalla solo queda el cuadrado.
- `add_to_back` lo antepone a la cabeza, así que queda debajo del cuadrado (su centro queda cubierto por el cuadrado rojo).
- Por último, primero `remove` y luego `insert(1, disc)` lo inserta por índice al final, y el disco vuelve a estar encima del cuadrado.

Los dos primeros `Wait` pausan 0.9 segundos cada uno y el último 1.6 segundos, solo para permitir ver el resultado de cada paso.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-add_remove.mp4" controls width="560"></video>

> Nota:
>
> - Estos métodos surten efecto **instantáneamente**, sin animación de transición; para darle un proceso a la "entrada", use una clase de animación como `FadeIn` / `Write`.
> - `remove` solo rompe la relación padre-hijo; el objeto en sí sigue existiendo y se puede volver a `add` en otro sitio en cualquier momento.
> - Hacer `add` del mismo objeto dos veces se ignora, pero `insert` **no** deduplica — un objeto que ya está en la lista obtiene una segunda referencia, así que para moverlo, primero `remove` y luego `insert`.

### Indexación, segmentación e iteración

```python
def __getitem__(value: int | slice) -> Mobject | Group
def __iter__() -> Iterator[Mobject]
def __len__() -> int
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `value` | `int` / `slice` | — | índice o segmento de hijo; los índices negativos siguen las reglas de las listas de Python |

> **Devuelve**: un índice `int` devuelve un `Mobject` hijo; un `slice` devuelve un nuevo grupo del **mismo tipo** (segmentar un `VGroup` sigue dando un `VGroup`); `len()` devuelve el número de hijos; y un bucle `for` produce los hijos directos en orden. Está respaldado por `split()` ("self + hijos directos") y no expande automáticamente niveles más profundos.

#### Ejemplo: `mob[i]` / `mob[a:b]` / iteración

Cinco cuadrados se alinean en una fila: un índice extrae el tercero y lo mueve hacia arriba, una segmentación toma los dos del medio y los recolorea, y finalmente se itera el grupo completo para imprimir los tipos.

```python
from real_time_manim import (
    Scene, Mobject, Group, VGroup,
    Square, Circle, Text, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE,
    RIGHT, UP, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IndexingDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # cinco colores
        g = VGroup(*[Square(color=c, side_length=0.9) for c in colors])   # meter cinco cuadrados en un "VGroup"
        g.arrange(RIGHT, buff=0.35)   # alinearlos en una fila
        self.add(g)   # añadir el grupo completo a la escena
        print("len(g) =", len(g))   # número de hijos
        print("g[0] =", type(g[0]).__name__, "| g[1:3] =", type(g[1:3]).__name__)   # una segmentación devuelve un nuevo grupo del mismo tipo
        win.play(g[2].animate.shift(UP * 1.2), run_time=1.0)   # un hijo extraído por índice se puede animar directamente
        part = g[1:3]   # extraer los dos cuadrados del medio
        win.play(part.animate.set_color(ORANGE), run_time=1.0)   # recolorear solo estos dos
        print("iteration =", [type(m).__name__ for m in g])   # un bucle for produce los hijos en orden
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: cinco cuadrados de distintos colores se alinean en una fila y aparecen en pantalla. Primero imprime `len(g)` para el número de hijos y `type(g[1:3])` para ver si una segmentación devuelve un nuevo grupo del mismo tipo. Después `g[2]` extrae el tercer cuadrado por índice y reproduce su `animate` moviéndolo hacia arriba; a continuación `g[1:3]` extrae los dos del medio (son referencias a los hijos del grupo original, no copias) y recolorea ambos de naranja. Por último, un bucle `for` itera el grupo completo e imprime los tipos.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-indexing.mp4" controls width="560"></video>

> Nota: una segmentación da **referencias a los hijos**, no copias, así que `part.animate.set_color(...)` cambia exactamente esos dos cuadrados del grupo original; para obtener copias independientes, use `.copy()`. Además, la segmentación/iteración solo ve el nivel de los "hijos directos" — un `VGroup` anidado dentro de un `VGroup` no se expande automáticamente, y su índice sigue siendo un único elemento completo.

---

Véase también: [Posicionamiento](02-Posicionamiento.md) · [Copiar, derivar y estado](06-Copiar-derivar-y-estado.md)
