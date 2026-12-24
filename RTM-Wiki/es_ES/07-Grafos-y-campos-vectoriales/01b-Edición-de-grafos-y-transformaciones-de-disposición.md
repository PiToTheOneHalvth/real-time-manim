# Edición de grafos y transformaciones de disposición

`GenericGraph` ofrece acceso por índice y un conjunto de métodos add/remove/layout listos para `.animate`, todos utilizables con `win.play(g.animate.xxx(...))` para una animación fluida. RTM no tiene un renderizador de grafos dedicado; utiliza el mecanismo genérico de respaldo vectorial. En las pruebas, indexar vértices y aristas, añadir vértices/aristas, eliminar vértices/aristas y cambiar repetidamente la disposición funcionan correctamente (véanse los ejemplos a continuación).

## g[k] — indexar un vértice/una arista

### GenericGraph.__getitem__ (renderizado de respaldo vectorial genérico de RTM)

```python
GenericGraph.__getitem__(k: Hashable | tuple[Hashable, Hashable]) -> Mobject
```

`g[vertex name]` obtiene el mobject del vértice y `g[(u, v)]` obtiene el mobject de la arista; esta es la forma más común de acceder a ellos (junto con `.animate` para animar un único vértice o una única arista); una clave desconocida lanza `ValueError`.

| Parámetro | Tipo | Descripción |
| --- | --- | --- |
| `k` | `Hashable` | nombre del vértice; obtiene el mobject del vértice |
| `k` | `tuple[Hashable, Hashable]` | tupla de arista `(u, v)`; obtiene el mobject de la arista |

#### Ejemplo: getitem recuperando un vértice y una arista

Cuatro vértices en un anillo: primero `g[2].animate.shift(...)` mueve el vértice 2 (sus aristas lo siguen automáticamente) y luego `g[(1, 2)].animate.set_stroke(...)` engrosa la arista (1,2) y la vuelve naranja.

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetItemDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01b-Graph-getitem", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título
        lab = Text("g[2].animate.shift(...)   g[(1,2)].animate.set_stroke(...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # etiqueta de firma
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # la etiqueta aparece fundiéndose desde abajo
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4]}
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1)],   # cuatro vértices en un anillo
            layout="circular", layout_scale=1.9,             # disposición circular
            labels=labels,                                   # numeric vertex labels
        )
        g.move_to(DOWN * 0.65)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.5)   #draw the whole graph
        win.play(g[2].animate.shift(UP * 0.6 + LEFT), run_time=1.5)   #param "k": move vertex 2; its edges follow
        win.play(g[(1, 2)].animate.set_stroke(ORANGE, width=8), run_time=1.0)   #param "k": thicken and recolour edge (1,2)
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: primero dibuja el grafo cíclico de cuatro vértices trazo a trazo (pequeñas etiquetas numéricas negras, todo el grafo desplazado hacia abajo 0.65 para dejar espacio libre), luego desplaza el vértice 2 un poco hacia arriba a la izquierda (`UP * 0.6 + LEFT`). Los cuatro arcos, cada uno con un actualizador, siguen automáticamente sus extremos, mientras que el vértice 2 permanece debajo del encabezado.

Luego engrosa la arista `(1, 2)` hasta el grosor 8 y la vuelve naranja, mostrando que las aristas se pueden indexar con precisión y animar individualmente.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-getitem.mp4" controls width="560"></video>

> Nota: el indexado devuelve **el propio mobject** (no una copia), por lo que cualquier `.animate` que se le aplique actúa directamente sobre el grafo; para restaurarlo después de un cambio, vuelva a aplicarle `set_stroke` usted mismo.

## add_vertices / add_edges — añadir vértices y aristas

### GenericGraph.add_vertices / add_edges

```python
GenericGraph.add_vertices(*vertices: Hashable, positions: dict | None = None, labels: bool | dict = False, label_fill_color: str = BLACK, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None)
GenericGraph.add_edges(*edges: tuple[Hashable, Hashable], edge_type: type[Mobject] = Line, edge_config: dict | None = None, **kwargs)
```

`g.animate.add_vertices(...)` «hace crecer» suavemente los nuevos vértices (`positions=None` los coloca en el centro del grafo y **en la práctica casi siempre conviene proporcionar `positions`**); los vértices nuevos que aparezcan en `add_edges` se crean automáticamente. Ambos **devuelven** un `Group` de los vértices y aristas añadidos.

### Parámetros de add/remove

| Método | Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- | --- |
| add_vertices | *vertices | `Hashable` | obligatorio | nombres de los nuevos vértices |
| add_vertices | positions | `dict \| None` | `None` | `{vertex: [x,y,z]}`; por defecto, el centro del grafo |
| add_vertices | labels | `bool \| dict` | `False` | igual que el parámetro del constructor |
| add_vertices | label_fill_color | `str` | `BLACK` | color de la etiqueta |
| add_vertices | vertex_type | `type[Mobject]` | `Dot` | clase de vértice |
| add_vertices | vertex_config | `dict \| None` | `None` | parámetros de vértice (combinados con los valores por defecto del grafo) |
| add_vertices | vertex_mobjects | `dict \| None` | `None` | mobjects directos para los vértices |
| add_edges | *edges | `tuple` | obligatorio | aristas `(u, v)` |
| add_edges | edge_type | `type[Mobject]` | `Line` | clase de arista |
| add_edges | edge_config | `dict \| None` | `None` | parámetros comunes de arista, o `{(u,v): kwargs}` |
| add_edges | **kwargs | - | - | se reenvían a `add_vertices` (`positions`, `labels`, `vertex_config`, …) |

#### Ejemplo: add — añadir vértices y aristas

El grafo de anillo de tres vértices y dos aristas primero hace crecer una arista conectada al nuevo vértice 4, después añade un vértice aislado 5 y, por último, conecta 4 y 5.

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphAddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # los métodos dinámicos del grafo reproducen animaciones internamente: asigna primero "self.play" a win.play
        title = Text("01b-Graph-add", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título
        lab = Text("g.animate.add_edges((1,4), positions=..., labels=True)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # etiqueta de firma
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # la etiqueta aparece fundiéndose desde abajo
        g = Graph(
            [1, 2, 3], [(1, 2), (2, 3)],   # comienza con tres vértices y dos aristas
            layout="circular", layout_scale=2.0,   # disposición circular
            labels=True, label_fill_color=BLACK,   # etiquetas numéricas de los vértices
        )
        win.play(Create(g), run_time=1.2)   # dibuja el grafo inicial trazo a trazo
        win.play(g.animate.add_edges((1, 4), positions={4: [3.2, 1.2, 0]},   # parámetros "*edges" / "positions"
                                     labels=True), run_time=1.5)   # la nueva arista surge junto con el nuevo vértice 4
        win.play(g.animate.add_vertices(5, positions={5: [3.2, -1.4, 0]},   # parámetro "*vertices"
                                         labels=True), run_time=1.2)   # añade solo un vértice aislado 5
        win.play(g.animate.add_edges((4, 5)), run_time=1.0)   # luego conecta los dos nuevos vértices 4 y 5
        win.play(Wait(1.6))   # espera 0,1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código:

- `add_edges((1, 4), positions=..., labels=True)` contiene el vértice 4, que aún no está en el grafo; el sistema lo crea según `positions`, de modo que la arista y el vértice aparecen suavemente juntos.
- `add_vertices(5, ...)` añade exactamente un vértice aislado etiquetado.
- Finalmente, `add_edges((4, 5))` conecta los dos nuevos vértices (sin `positions`, un vértice nuevo caería en el centro del grafo, pero aquí ambos vértices ya existen, así que solo dibuja la línea).

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-add.mp4" controls width="560"></video>

> Nota:
>
> - Todos los `**kwargs` de `add_edges` se reenvían a `add_vertices`, por lo que escribir `positions`, `labels`, `label_fill_color` dentro de `add_edges(...)` funciona igualmente bien.
> - **Medido el 2026-10-17**: los métodos dinámicos del grafo (add/remove/change_layout) con `.animate` pasan por `override_animate`, que devuelve un `AnimationGroup`/`Uncreate`/`_MethodAnimation`, reproducido **directamente por `win.play`**, y **no** llaman a `self.play`; la línea `self.play = win.play` de la primera línea del ejemplo es un cableado de seguridad (lo que realmente debe conectarse es un método de escena como `move_camera`).

## remove_vertices / remove_edges — eliminar vértices y aristas

### GenericGraph.remove_vertices / remove_edges

```python
GenericGraph.remove_vertices(*vertices: Hashable)
GenericGraph.remove_edges(*edges: tuple[Hashable, Hashable])
```

Eliminar un vértice también elimina todas las aristas conectadas a él; eliminar una arista mantiene los vértices. `g.animate.remove_vertices(...)` / `g.animate.remove_edges(...)` producen animaciones `Uncreate` y **devuelven** un `Group` de los mobjects eliminados.

| Método | Parámetro | Tipo | Descripción |
| --- | --- | --- | --- |
| remove_vertices | *vertices | `Hashable` | vértices que se van a eliminar; las aristas incidentes también se eliminan |
| remove_edges | *edges | `tuple[Hashable, Hashable]` | aristas que se van a eliminar; se conservan los dos vértices extremos |

#### Ejemplo: remove — eliminar aristas y vértices

Cuatro vértices en un anillo más una cuerda `(1, 3)`: primero `remove_edges((1, 3))` elimina solo la cuerda (se desvanece por completo) y luego `remove_vertices(4)` elimina el vértice 4 (sus dos aristas desaparecen junto con él).

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # los métodos dinámicos del grafo reproducen animaciones internamente: asigna primero "self.play" a win.play
        title = Text("01b-Graph-remove", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título
        lab = Text("g.animate.remove_edges((1,3))  then  g.animate.remove_vertices(4)",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # etiqueta de firma
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # la etiqueta aparece fundiéndose desde abajo
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3)],   # cuatro vértices en un anillo más una cuerda
            layout="circular", layout_scale=2.2,   # disposición circular
            labels=True, label_fill_color=BLACK,   # etiquetas numéricas de los vértices
        )
        g.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.5)   #draw the whole graph
        win.play(g.animate.remove_edges((1, 3)), run_time=1.0)   #param "*edges": remove edges, keep vertices
        win.play(g.animate.remove_vertices(4), run_time=1.0)   #param "*vertices": remove vertices and their edges
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: el grafo de cinco aristas pierde primero la cuerda que cruza `(1, 3)`, dejando intactos los cuatro vértices; después elimina el vértice 4, y las aristas `(3, 4)` y `(4, 1)` conectadas a él también se desvanecen, lo que demuestra la diferencia entre «eliminar un vértice se propaga a sus aristas» y «eliminar una arista deja los vértices igual».

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-remove.mp4" controls width="560"></video>

> Nota: después de la eliminación, la **disposición no se recalcula automáticamente**: los vértices restantes permanecen donde están; llame a `change_layout` de nuevo para redistribuirlos.

## change_layout — reorganizar la disposición

### GenericGraph.change_layout

```python
GenericGraph.change_layout(layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict[str, Any] | None = None, partitions: list[list[Hashable]] | None = None, root_vertex: Hashable | None = None) -> Graph
```

Aplica `move_to` a cada vértice hasta su nueva posición según la nueva disposición; se suele combinar con `.animate` como transición de «transformación de disposición»; **devuelve** `self` (encadenable).

### Parámetros

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| layout | igual que en el constructor | `"spring"` | nueva disposición |
| layout_scale | `float \| tuple` | `2` | nueva escala |
| layout_config | `dict \| None` | `None` | parámetros del algoritmo de disposición |
| partitions | `list[list] \| None` | `None` | combinado en `layout_config["partitions"]` |
| root_vertex | `Hashable \| None` | `None` | combinado en `layout_config["root_vertex"]` |

#### Ejemplo: change_layout transformando la disposición repetidamente

Un grafo circular de cinco vértices pasa por dos transformaciones de disposición seguidas: expansión dirigida por fuerzas `"spring"` (semilla 7 anclada, centrada en `[0, -0.85]`) y, a continuación, un diccionario de coordenadas escrito a mano `{1: [-3.2, -0.85, 0], ...}` que los alinea horizontalmente. Las pequeñas etiquetas negras y el desplazamiento vertical `-0.85` en los diseños inicial, de resorte y manual mantienen todo separado de las dos líneas de encabezado.

```python
from real_time_manim import (
    Scene, Graph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphChangeLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        self.play = win.play   # los métodos dinámicos del grafo reproducen animaciones internamente: asigna primero "self.play" a win.play
        title = Text("01b-Graph-change_layout", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título
        lab = VGroup(
            Text('g.animate.change_layout("spring", layout_config={"seed":7})',
                 font_size=26, color=GREY_B),
            Text("g.animate.change_layout({1:[-3.2,0,0], ...})  # manual",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # etiqueta de firma de dos líneas
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # la etiqueta aparece fundiéndose desde abajo
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4, 5]}
        g = Graph(
            [1, 2, 3, 4, 5], [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)],   # cinco vértices en un anillo
            layout="circular", layout_scale=2.2,   # disposición circular inicial
            layout_config={"center": [0, -0.85]},   # move the layout centre down, clear of the two header lines
            labels=labels,                         # numeric vertex labels
        )
        win.play(Create(g), run_time=1.2)   # dibuja todo el grafo trazo a trazo
        win.play(g.animate.change_layout("spring", layout_config={"seed": 7, "center": [0, -0.85]}),   # parameter "layout"
                 run_time=1.7)   # cada vértice se mueve a la nueva disposición y las aristas lo siguen
        win.play(g.animate.change_layout(
            {1: [-3.2, -0.85, 0], 2: [-1.6, -0.85, 0], 3: [0, -0.85, 0],   # a hand-written coordinate dict is a valid layout too
             4: [1.6, -0.85, 0], 5: [3.2, -0.85, 0]}), run_time=1.7)   # this time line up the five vertices horizontally
        win.play(Wait(1.6))   # espera 0,1.6 s
        win.close()   # cierra la ventana RTM
```

Qué hace este código: el grafo de anillo de cinco vértices primero se transforma en la disposición dirigida por fuerzas «spring» con semilla: los vértices se trasladan a sus nuevas posiciones y los updaters de las aristas mantienen cada segmento unido a sus extremos.

Luego se transforma en el diccionario de coordenadas escrito a mano, estirando los cinco puntos hasta formar una línea horizontal, lo que muestra que `layout` acepta tanto nombres de algoritmos como coordenadas ya preparadas.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-change_layout.mp4" controls width="560"></video>

> Nota:
>
> - `change_layout` acepta exactamente las mismas reglas de `layout`/`layout_config` que el constructor: `"spring"`/`"random"` necesitan una `seed` fijada; disposiciones deterministas como `"circular"` lanzan `TypeError` si se pasa `seed`; y las claves de un diccionario de coordenadas escrito a mano deben **cubrir todos los vértices del grafo**.
> - Para que las coordenadas de ambos motores coincidan fotograma a fotograma, no puede omitirse ni una sola semilla de disposición aleatoria.

## Otros detalles de teoría de grafos

| Elemento | Descripción |
| --- | --- |
| `Graph.update_edges(graph)` | el cuerpo del updater: restablece los extremos de cada arista a las posiciones actuales de sus dos vértices; se adjunta automáticamente mediante `add_updater`, **no lo llame manualmente** |
| `Graph.vertices` / `.edges` / `._layout` | atributos públicos: diccionario de vértices, diccionario de aristas `{(u,v): mobject}`, coordenadas actuales de la disposición |
| recolocación manual de vértices | `g[v].move_to(...)` lo mueve directamente y las aristas lo siguen; pero `_layout` no se mantiene sincronizado (solo `change_layout` lo recalcula por completo) |
| `LayoutFunction` (Protocol) | una función de disposición personalizada debe ser pura `(graph, scale=2, **kwargs) -> dict[node, np.ndarray(3)]` y no debe mutar el grafo que se le pasa |
| métodos dinámicos del grafo y RTM | las versiones con `.animate` de `add_vertices`/`remove_vertices`/`change_layout` las construye `_AnimationBuilder` y se reproducen **directamente con `win.play`**; se ha medido que **no** llaman de vuelta a `self.play`; la línea `self.play = win.play` de la primera línea del ejemplo es un cableado de seguridad (solo los métodos de escena como `move_camera` lo necesitan de verdad; véase la primera línea de los ejemplos de add/remove) |

---

Véase también: [Graph y DiGraph](01-Teoría-de-grafos-Graph-y-DiGraph.md) · [Campos vectoriales y líneas de corriente](02-Campos-vectoriales-ArrowVectorField-y-VectorField.md) · [StreamLines](02b-StreamLines.md)
