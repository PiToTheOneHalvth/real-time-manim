# Teoría de grafos: Graph y DiGraph

`Graph` (no dirigido) y `DiGraph` (dirigido) son objetos de grafo de "vértice + arista": internamente networkx almacena la topología y cada arista lleva su propio updater para seguir a sus vértices — lo que significa que puede seguir moviendo los vértices después de dibujar. RTM no tiene un renderizador de grafos dedicado; utiliza el fallback vectorial genérico. En las pruebas, el dibujado trazo a trazo con `Create`, las etiquetas, las puntas de flecha y la animación del layout funcionan (véanse los ejemplos siguientes).

## Graph — no dirigido

### clase Graph (renderizado por fallback vectorial genérico de RTM)

```python
Graph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

Los vértices son cualquier objeto hashable y las aristas son tuplas `(u, v)` (el orden no importa en un grafo no dirigido); cada arista lleva un updater, por lo que las aristas siguen automáticamente cuando los vértices se mueven.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vertices` | `Sequence[Hashable]` | obligatorio | lista de nombres de vértices; **puede contener** cualquier valor hashable (números y cadenas valen); un nombre de vértice duplicado lanza `ValueError` |
| `edges` | `Sequence[tuple]` | obligatorio | lista de aristas, cada elemento `(u, v)`; el orden es irrelevante |
| `labels` | `bool \| dict` | `False` | `True` etiqueta con `MathTex(vertex name)` (**requiere LaTeX/Typst**); también puede pasar `{vertex: label_mobject}`, que **debe cubrir todos los vértices**: si falta uno, `LabeledDot` falla por la etiqueta ausente (comportamiento de upstream) |
| `label_fill_color` | `str` | `BLACK` | color de la etiqueta, solo cuando `labels=True`; con los vértices `Dot` blancos por defecto, `BLACK` sigue siendo lo más legible |
| `layout` | `str \| dict \| LayoutFunction` | `"spring"` | nombre de layout / diccionario de coordenadas escrito a mano / función de layout personalizada; véase la tabla resumen más abajo |
| `layout_scale` | `float \| tuple` | `2` | las coordenadas del layout automático caen en `[-scale, scale]`; la forma de tupla `(sx, sy)` escala por eje |
| `layout_config` | `dict \| None` | `None` | argumentos por palabra clave que se reenvían al algoritmo de layout; **las claves deben ser aceptadas por esa función de layout** (`{"seed": ...}` solo lo consumen los layouts aleatorios como `spring`/`random`; pasarlo a `circular`/`kamada_kawai` lanza `TypeError`) |
| `vertex_type` | `type[Mobject]` | `Dot` | clase de mobject para los vértices; se cambia automáticamente a `LabeledDot` cuando hay etiquetas |
| `vertex_config` | `dict \| None` | `None` | uso dual: un diccionario de **parámetros comunes** (p. ej. `{"radius": 0.16, "color": YELLOW}`) o `{vertex: kwargs}` para anular por vértice; se pueden mezclar (las claves que son nombres de vértice actúan como anulaciones por vértice) |
| `vertex_mobjects` | `dict \| None` | `None` | especifica directamente qué mobject existente usa cada vértice (máxima prioridad) |
| `edge_type` | `type[Mobject]` | `Line` | clase de arista; **debe ser una subclase de `Line`** (de lo contrario el updater se rompe); `DoubleArrow` funciona en las pruebas, `CurvedArrow` no es una subclase de `Line` y lanza `TypeError` |
| `partitions` | `Sequence[Sequence] \| None` | `None` | vértices por columna para `layout="partite"`; los vértices no listados en ninguna columna obtienen su propia columna más a la derecha |
| `root_vertex` | `Hashable \| None` | `None` | vértice raíz para `layout="tree"` |
| `edge_config` | `dict \| None` | `None` | mismo uso dual que `vertex_config`: parámetros comunes de arista / `{(u,v): kwargs}` para anular por arista (se aceptan ambas direcciones de la clave en un grafo no dirigido) |

**Devuelve**: una instancia de `Graph` (un `VMobject` que se puede pasar directamente a `Create`/`add`).

#### Ejemplo: personalizar `vertex_config` / `edge_config` por elemento

`vertex_config` / `edge_config` son diccionarios de uso dual de "parámetros comunes + anulaciones por elemento": las claves comunes se aplican a cada vértice/arista, mientras que las entradas con clave de nombre de vértice o de tupla de arista `(u, v)` anulan solo esa.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphConfigDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-Graph-config", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título
        lab = VGroup(
            Text("vertex_config={radius:0.16, color:YELLOW, 3:{color:RED}}",
                 font_size=26, color=GREY_B),
            Text("edge_config={stroke_width:5, color:BLUE, (1,3):{...:10}}",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # resumen de parámetros en dos líneas
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # la etiqueta aparece desde abajo
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4, 5]}
        g = Graph(
            [1, 2, 3, 4, 5],                                   # cinco vértices
            [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5), (1, 3)],  # seis aristas
            layout="circular", layout_scale=2.4,               # layout circular, un poco más grande
            labels=labels,                                     # parameter "labels"
            vertex_config={"radius": 0.16, "color": YELLOW,    # estilo común de vértice
                           3: {"color": RED, "radius": 0.26}}, # vértice 3 anulado individualmente
            edge_config={"stroke_width": 5, "color": BLUE,     # estilo común de arista
                         (1, 3): {"stroke_width": 10,          # esta arista anulada individualmente
                                  "color": ORANGE}},
        )
        g.move_to(DOWN * 0.75)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.7)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: crea un grafo circular de cinco vértices y seis aristas. Cada vértice es un punto amarillo de radio 0.16 (el vértice 3 se sustituye por un punto rojo más grande), y cada arista es una línea azul de ancho 5 (la arista `(1, 3)` se sustituye por una línea naranja de ancho 10). A `labels` se le asigna `{vertex: MathTex(..., font_size=20)}` para pequeñas etiquetas numéricas negras personalizadas, de modo que los dígitos se sitúen claramente dentro de los vértices en lugar de emborronar sus aristas; `g.move_to(DOWN * 0.75)` desplaza todo el gráfico hacia abajo, dejando libres las dos líneas de la cabecera. `Create` dibuja todo el gráfico trazo a trazo.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-config.mp4" controls width="560"></video>

> Nota:
>
> - Las entradas de "anulación por elemento" de `vertex_config`/`edge_config` son **reemplazos completos, no fusiones**: escribir `{color: RED}` para un vértice significa que el `radius` común ya no se le aplica.
> - `labels=True` utiliza por defecto dígitos `MathTex` grandes, que pueden tapar los bordes o solaparse con los pies de foto cuando los vértices son pequeños; pase `labels={vertex: MathTex(..., font_size=20)}` como en el ejemplo para etiquetas pequeñas, mantenga el texto en negro sobre puntos claros y no establezca el color de la etiqueta igual al color del vértice.

### layout — layouts (tabla resumen de los 12 valores)

`layout` decide cómo se colocan los vértices; la mayoría de los valores son el algoritmo de layout homónimo de networkx, y `layout_config` reenvía los argumentos por palabra clave de ese algoritmo.

| valor de layout | forma | `layout_config` típico | probado |
| --- | --- | --- | --- |
| `"spring"` (predeterminado) | dispersión equilibrada dirigida por fuerzas de Fruchterman-Reingold | `{"k":..., "seed":...}` (acepta `seed`) | probado en un ejemplo |
| `"circular"` | vértices colocados uniformemente en un círculo | - (no acepta `seed`) | probado en un ejemplo |
| `"partite"` | se divide en columnas verticales según `partitions` (habitual para capas de redes neuronales) | requiere el parámetro `partitions` del constructor | probado en un ejemplo |
| `"kamada_kawai"` | conserva en lo posible las distancias dadas del grafo | `{"dist": {u:{v:d}}}` | construcción probada correctamente, sin clip separado |
| `"planar"` | layout planar, cruces de aristas mínimos (lanza error en grafos no planos) | - | igual que arriba |
| `"random"` | dispersión aleatoria | `{"seed": 0}` (acepta `seed`) | igual que arriba |
| `"shell"` | capas concéntricas | `{"nlist": [[...], [...]]}` | igual que arriba |
| `"spectral"` | proyección de vectores propios del laplaciano del grafo | - | igual que arriba |
| `"spiral"` | espiral | - | igual que arriba |
| `"tree"` | árbol en capas | necesita `root_vertex`, opcional `{"vertex_spacing", "orientation": "down"}` | igual que arriba |
| `{vertex: [x,y,z]}` | diccionario de coordenadas escrito a mano | - | igual que arriba |
| `callable` | función de layout personalizada, firma `(nx_graph, scale=2, **kwargs) -> dict` | pase parámetros personalizados mediante `layout_config` | igual que arriba |

#### Ejemplo: comparar tres layouts

El mismo grafo cambiando solo `layout`: `"circular"` un anillo, `"spring"` dirigido por fuerzas (con `layout_config={"seed": 7}` fijando el resultado aleatorio para que ambos motores coincidan fotograma a fotograma), `"partite"` dividido en dos columnas según `partitions`.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphLayoutDemo(Scene):
    LAYOUT = "circular"   # nombre de layout: cambie a "spring" para la dispersión dirigida por fuerzas; "partite" se muestra en la variante de abajo
    PARTITIONS = None     # columnas para el layout "partite"; déjelo en None para otros layouts
    CONFIG = {}           # "layout_config": argumentos del algoritmo de layout (p. ej., la semilla aleatoria de spring)

    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-Graph-layout", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título
        lab = Text('layout="%s"' % self.LAYOUT, font_size=30, color=GREY_B)   # nombre de layout actual
        lab.next_to(title, DOWN, buff=0.35)   # colocar la etiqueta justo debajo del título
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # la etiqueta aparece desde abajo
        g = Graph(
            [1, 2, 3, 4, 5, 6],                                        # vértices: cualquier valor hashable
            [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1), (1, 4)],  # aristas: tuplas (u, v)
            layout=self.LAYOUT,                                        # parámetro "layout"
            layout_config=self.CONFIG,                                 # parámetro "layout_config"
            partitions=self.PARTITIONS,                                # parámetro "partitions"
            labels=True,                                               # parámetro "labels"
            label_fill_color=BLACK,                                    # parámetro "label_fill_color"
        )
        g.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el mismo grafo de seis vértices y siete aristas, dibujado tres veces cambiando solo el parámetro `layout`:

- `"circular"`: los vértices se sitúan uniformemente en un círculo (la cuerda 1→4 cruza el centro).
- `"spring"`: dispersión aleatoria dirigida por fuerzas (semilla 7 fijada para reproducibilidad).
- `"partite"`: coloca `[[1,2,3],[4,5,6]]` como columnas izquierda y derecha con aristas entre ellas.

Los tres clips se concatenan en un solo vídeo.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-layout.mp4" controls width="560"></video>

> Nota: los layouts aleatorios como `"spring"` / `"random"` **deben llevar `seed` fijado en `layout_config`**; de lo contrario, las coordenadas cambian en cada ejecución. Los layouts deterministas como `"circular"` / `"kamada_kawai"` no aceptan `seed` y pasarlo lanza `TypeError`.

## DiGraph — dirigido

### clase DiGraph (renderizado por fallback vectorial genérico de RTM, el updater de puntas de flecha funciona)

```python
DiGraph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

Grafo dirigido: `(u, v)` significa una flecha de `u` a `v`, y las aristas reciben `add_tip()` automáticamente en la construcción. Los parámetros del constructor son idénticos a los de `Graph`, con solo dos diferencias: las aristas llevan sus propias puntas (el orden de los vértices es significativo) y el updater de arista reposiciona la punta en cada fotograma para evitar deformaciones.

**Devuelve**: una instancia de `DiGraph`.

Lo único exclusivo de `DiGraph` es `tip_config` dentro de `edge_config`:

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `edge_config["tip_config"]` | `dict` | `{}` (punta por defecto) | configuración de la punta; entre las claves están `tip_shape` (clase de la forma de la punta), `tip_length` (longitud), `tip_width` (anchura); se puede definir a nivel común o escribirla en el diccionario de una arista concreta para anularla por arista |

#### Ejemplo: tamaño de punta de `tip_config`

El mismo grafo dirigido se renderiza dos veces: la punta por defecto frente a una punta agrandada un punto con `tip_config={"tip_length": 0.3, "tip_width": 0.26}`.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DiGraphTipDemo(Scene):
    TIP = None   # configuración de punta: None usa el tamaño por defecto; {...} agranda la punta un punto

    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-DiGraph-tip", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título
        lab = Text(
            "tip_config=%s" % ("{tip_length:0.3, tip_width:0.26}"
                               if self.TIP else "{}"),
            font_size=28, color=GREY_B,
        ).next_to(title, DOWN, buff=0.35)   # mostrar la configuración de punta actual
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # la etiqueta aparece desde abajo
        d = DiGraph(
            [1, 2, 3, 4],                               # vértices
            [(1, 2), (2, 3), (1, 3), (3, 4), (4, 1)],   # aristas dirigidas: u apunta a v
            layout="circular", layout_scale=2.2,        # layout circular
            labels=True,                                # parámetro "labels"
            label_fill_color=BLACK,                     # parámetro "label_fill_color"
            edge_config={"color": BLUE_E, "stroke_width": 5,   # estilo común de arista
                         "tip_config": self.TIP or {}},        # parámetro "tip_config"
        )
        d.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(d), run_time=1.7)   #draw the whole graph (arrows relocate via updater)
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: un grafo dirigido en anillo de cuatro vértices; sus cinco aristas dirigidas (incluidas `3→4→1` y la cruzada `1→3`) son todas líneas azul oscuro de grosor 5, con las puntas controladas por `tip_config`. Dos segmentos para comparar: el primero usa la punta por defecto, el segundo agranda `tip_length`/`tip_width` a 0,3/0,26 para que las puntas se vean claramente más gruesas.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-digraph.mp4" controls width="560"></video>

> Nota:
>
> - El updater de arista de `DiGraph` ejecuta `pop_tips()` y luego `add_tip()` en cada fotograma para reposicionar las puntas, de modo que no se deforman al mover los vértices o cambiar el layout, lo que también explica por qué cuesta una capa más que `Graph`.
> - Para dibujar un "grafo no dirigido con flechas dobles", use simplemente `Graph(..., edge_type=DoubleArrow)` (`CurvedArrow` no es una subclase de `Line` y lanza `TypeError`).

## from_networkx — construir a partir de un grafo de networkx

### GenericGraph.from_networkx

```python
GenericGraph.from_networkx(nxgraph: nx.Graph | nx.DiGraph, **kwargs)  # método de clase
```

Convierte un grafo de networkx existente directamente en un `Graph`/`DiGraph` (`Graph.from_networkx` produce un grafo no dirigido, `DiGraph.from_networkx` produce uno dirigido); los `**kwargs` (`layout`, `labels`, `vertex_config`, …) son exactamente los mismos que los del constructor.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `nxgraph` | `nx.Graph \| nx.DiGraph` | obligatorio | un objeto de grafo de networkx existente |
| `**kwargs` | — | — | se reenvían al constructor de `Graph`/`DiGraph`; las claves aceptadas coinciden con la tabla de parámetros del constructor |

**Devuelve**: determinado por la clase sobre la que se llama (`Graph.from_networkx` → `Graph`).

#### Ejemplo: importar un grafo de rueda con `from_networkx`

`nx.wheel_graph(7)` es el grafo de rueda integrado de networkx (centro 0 conectado al anillo exterior 1–6); se convierte directamente en un grafo de manim y se despliega con un layout `spring` con semilla.

```python
import networkx as nx
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class FromNetworkxDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-Graph-from_networkx", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título
        lab = Text('Graph.from_networkx(nx.wheel_graph(7), layout="spring")',
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.35)   # resumen de parámetros
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # la etiqueta aparece desde abajo
        nxg = nx.wheel_graph(7)   # grafo de rueda de networkx: centro 0 más anillo exterior 1..6
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in range(7)}
        g = Graph.from_networkx(
            nxg,                                                 # el grafo de networkx existente
            layout="spring", layout_config={"seed": 5},          # nombre de layout y semilla aleatoria
            labels=labels,                                       # parameter "labels"
            vertex_config={"color": GREEN, "radius": 0.15},      # estilo común de vértice
        )
        g.move_to(DOWN * 0.65)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: primero crea un grafo en forma de rueda con 7 vértices y 12 aristas con networkx (un punto central más un anillo exterior de seis puntos), luego lo convierte en un grafo de manim en un solo paso con `Graph.from_networkx(...)`: disposición en forma de resorte (semilla 5 fijando el resultado), vértices verdes pequeños, etiquetas numéricas negras pequeñas para 0–6; `g.move_to(DOWN * 0.65)` desplaza todo el grafo hacia abajo para que los dígitos no se amontonen en los vértices adyacentes ni toquen el encabezado. `Create` lo dibuja trazo a trazo.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-from_networkx.mp4" controls width="560"></video>

> Nota: `from_networkx` es solo azúcar sintáctico; en última instancia pasa por el constructor `Graph(...)`/`DiGraph(...)`: todos los escollos de la tabla de parámetros del constructor (semilla del layout, diccionario de etiquetas que necesita cobertura completa, etc.) se aplican igualmente.

---

Véase también: [Edición y layout de grafos](01b-Edición-de-grafos-y-transformaciones-de-disposición.md) · [Campos vectoriales y líneas de corriente](02-Campos-vectoriales-ArrowVectorField-y-VectorField.md) · [StreamLines](02b-StreamLines.md)
