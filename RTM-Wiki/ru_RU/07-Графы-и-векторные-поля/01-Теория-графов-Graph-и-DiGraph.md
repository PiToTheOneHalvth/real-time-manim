# Теория графов: Graph и DiGraph

`Graph` (неориентированный) и `DiGraph` (ориентированный) — это графовые объекты «вершина + ребро»: внутри networkx хранит топологию, а каждое ребро несёт собственный updater, поэтому следует за своими вершинами — значит, вершины можно продолжать двигать после отрисовки. В RTM нет отдельного рендерера графов; используется универсальный векторный fallback. В тестировании поштриховая отрисовка через `Create`, подписи, наконечники стрелок и анимация компоновки работают (см. примеры ниже).

## Graph — неориентированный

### class Graph (универсальный векторный fallback-рендеринг RTM)

```python
Graph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

Вершины — любой хешируемый объект, рёбра — кортежи `(u, v)` (в неориентированном графе порядок не важен); каждое ребро несёт updater, поэтому рёбра автоматически следуют за вершинами при их перемещении.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vertices` | `Sequence[Hashable]` | обязательный | список имён вершин; **может хранить** любое хешируемое значение (числа и строки подходят); дубликат имени вершины вызывает `ValueError` |
| `edges` | `Sequence[tuple]` | обязательный | список рёбер, каждый элемент `(u, v)`; порядок не важен |
| `labels` | `bool \| dict` | `False` | `True` добавляет подписи через `MathTex(vertex name)` (**требуется LaTeX/Typst**); также можно передать `{vertex: label_mobject}`, который **должен покрывать каждую вершину** — если пропустить одну, `LabeledDot` упадёт из-за отсутствующей подписи (поведение upstream) |
| `label_fill_color` | `str` | `BLACK` | цвет подписи, только при `labels=True`; с белыми вершинами `Dot` по умолчанию `BLACK` остаётся наиболее читаемым |
| `layout` | `str \| dict \| LayoutFunction` | `"spring"` | имя компоновки / словарь координат, заданных вручную / пользовательская функция компоновки; см. шпаргалку ниже |
| `layout_scale` | `float \| tuple` | `2` | координаты автоматической компоновки попадают в `[-scale, scale]`; кортеж `(sx, sy)` масштабирует по каждой оси |
| `layout_config` | `dict \| None` | `None` | именованные аргументы, передаваемые алгоритму компоновки; **ключи должны приниматься этой функцией компоновки** (`{"seed": ...}` принимается только случайными компоновками вроде `spring`/`random`; передача его в `circular`/`kamada_kawai` вызывает `TypeError`) |
| `vertex_type` | `type[Mobject]` | `Dot` | класс mobject вершины; автоматически заменяется на `LabeledDot`, когда есть подписи |
| `vertex_config` | `dict \| None` | `None` | двойное назначение: словарь **общих параметров** (например, `{"radius": 0.16, "color": YELLOW}`) или переопределение для конкретной вершины `{vertex: kwargs}`; их можно смешивать (ключи, являющиеся именами вершин, действуют как переопределения для отдельных вершин) |
| `vertex_mobjects` | `dict \| None` | `None` | напрямую указать, какой существующий mobject использует каждая вершина (наивысший приоритет) |
| `edge_type` | `type[Mobject]` | `Line` | класс ребра; **должен быть подклассом `Line`** (иначе updater ломается); `DoubleArrow` работает в тестах, `CurvedArrow` не является подклассом `Line` и вызывает `TypeError` |
| `partitions` | `Sequence[Sequence] \| None` | `None` | вершины-столбцы для `layout="partite"`; вершины, не указанные ни в одном столбце, получают собственный крайний правый столбец |
| `root_vertex` | `Hashable \| None` | `None` | корневая вершина для `layout="tree"` |
| `edge_config` | `dict \| None` | `None` | такое же двойное назначение, как у `vertex_config`: общие параметры рёбер / переопределение для конкретного ребра `{(u,v): kwargs}` (в неориентированном графе принимаются оба направления ключа) |

**Возвращает**: экземпляр `Graph` (это `VMobject`, его можно напрямую передавать в `Create`/`add`).

#### Пример: настройка vertex_config / edge_config для отдельных элементов

`vertex_config` / `edge_config` — оба являются словарями двойного назначения «общие параметры + переопределения для отдельных элементов»: общие ключи применяются ко всем вершинам/рёбрам, а записи с ключом-именем вершины или кортежем `(u, v)` переопределяют только соответствующий элемент.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphConfigDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01-Graph-config", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # выводим заголовок
        lab = VGroup(
            Text("vertex_config={radius:0.16, color:YELLOW, 3:{color:RED}}",
                 font_size=26, color=GREY_B),
            Text("edge_config={stroke_width:5, color:BLUE, (1,3):{...:10}}",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # сводка параметров в две строки
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # подпись появляется снизу с затуханием
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4, 5]}
        g = Graph(
            [1, 2, 3, 4, 5],                                   # пять вершин
            [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5), (1, 3)],  # шесть рёбер
            layout="circular", layout_scale=2.4,               # круговая компоновка, немного увеличена
            labels=labels,                                     # parameter "labels"
            vertex_config={"radius": 0.16, "color": YELLOW,    # общий стиль вершин
                           3: {"color": RED, "radius": 0.26}}, # вершина 3 переопределена отдельно
            edge_config={"stroke_width": 5, "color": BLUE,     # общий стиль рёбер
                         (1, 3): {"stroke_width": 10,          # это ребро переопределено отдельно
                                  "color": ORANGE}},
        )
        g.move_to(DOWN * 0.75)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.7)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # закрываем окно RTM
```

Что делает этот код: он строит кольцевой граф с пятью вершинами и шестью рёбрами — каждая вершина является жёлтой точкой радиуса 0.16 (вершина 3 переопределена в более крупную красную точку), каждое ребро — синяя линия толщиной 5 (ребро `(1, 3)` переопределено в оранжевую линию толщиной 10). В `labels` передаётся `{vertex: MathTex(..., font_size=20)}` для маленьких чёрных числовых подписей, поэтому цифры чётко помещаются внутри вершин, а не размазываются по их краям; `g.move_to(DOWN * 0.75)` сдвигает весь граф вниз, подальше от двух строк заголовка. `Create` рисует весь граф штрих за штрихом.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-config.mp4" controls width="560"></video>

> Примечание:
>
> - Записи «переопределение для отдельного элемента» в `vertex_config`/`edge_config` — это **полные замены, а не слияния** — если записать `{color: RED}` для вершины, общий `radius` к ней больше не применяется.
> - При `labels=True` по умолчанию используются крупные цифры `MathTex`, которые при малых вершинах могут перекрывать рёбра или сталкиваться с подписями; передайте `labels={vertex: MathTex(..., font_size=20)}`, как в примере, для маленьких подписей, оставляйте чёрный текст на светлых точках и не задавайте цвет подписи равным цвету вершины.

### layout — компоновки (шпаргалка по 12 значениям)

`layout` определяет, как размещаются вершины; большинство значений — одноимённые алгоритмы компоновки networkx, а `layout_config` передаёт именованные аргументы этому алгоритму.

| значение `layout` | форма | типичный `layout_config` | проверено |
| --- | --- | --- | --- |
| `"spring"` (по умолчанию) | силовая компоновка Fruchterman-Reingold, сбалансированное распределение | `{"k":..., "seed":...}` (принимает `seed`) | проверено в примере |
| `"circular"` | вершины равномерно размещаются по окружности | - (не принимает `seed`) | проверено в примере |
| `"partite"` | разбиение на вертикальные столбцы согласно `partitions` (обычно для слоёв нейросети) | требует `partitions` из конструктора | проверено в примере |
| `"kamada_kawai"` | максимально сохраняет заданные расстояния графа | `{"dist": {u:{v:d}}}` | создание проверено, отдельного клипа нет |
| `"planar"` | плоская компоновка, минимум пересечений рёбер (выбрасывает исключение для непланарных графов) | - | то же, что выше |
| `"random"` | случайное распределение | `{"seed": 0}` (принимает `seed`) | то же, что выше |
| `"shell"` | концентрические слои | `{"nlist": [[...], [...]]}` | то же, что выше |
| `"spectral"` | проекция на собственные векторы лапласиана графа | - | то же, что выше |
| `"spiral"` | спираль | - | то же, что выше |
| `"tree"` | слоистое дерево | требует `root_vertex`, необязательно `{"vertex_spacing", "orientation": "down"}` | то же, что выше |
| `{vertex: [x,y,z]}` | словарь координат, заданных вручную | - | то же, что выше |
| `callable` | пользовательская функция компоновки, сигнатура `(nx_graph, scale=2, **kwargs) -> dict` | передайте пользовательские параметры через `layout_config` | то же, что выше |

#### Пример: сравнение трёх компоновок

Один и тот же граф с изменённым только `layout`: `"circular"` — кольцо, `"spring"` — силовая компоновка (с `layout_config={"seed": 7}`, фиксирующим случайный результат, чтобы оба движка совпадали кадр за кадром), `"partite"` — разбиение на два столбца согласно `partitions`.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphLayoutDemo(Scene):
    LAYOUT = "circular"   # имя компоновки: переключитесь на "spring" для силовой компоновки; "partite" показана в варианте ниже
    PARTITIONS = None     # столбцы для компоновки "partite"; для других компоновок оставьте None
    CONFIG = {}           # "layout_config": kwargs алгоритма компоновки (например, random seed для spring)

    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01-Graph-layout", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # выводим заголовок
        lab = Text('layout="%s"' % self.LAYOUT, font_size=30, color=GREY_B)   # текущее имя компоновки
        lab.next_to(title, DOWN, buff=0.35)   # размещаем подпись сразу под заголовком
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # подпись появляется снизу с затуханием
        g = Graph(
            [1, 2, 3, 4, 5, 6],                                        # вершины: любое хешируемое значение
            [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1), (1, 4)],  # рёбра: кортежи (u, v)
            layout=self.LAYOUT,                                        # параметр "layout"
            layout_config=self.CONFIG,                                 # параметр "layout_config"
            partitions=self.PARTITIONS,                                # параметр "partitions"
            labels=True,                                               # параметр "labels"
            label_fill_color=BLACK,                                    # параметр "label_fill_color"
        )
        g.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # закрываем окно RTM
```

Что делает этот код: один и тот же граф с шестью вершинами и семью рёбрами, нарисованный трижды с изменённым только параметром `layout`:

- `"circular"`: вершины равномерно лежат на окружности (хорда 1→4 проходит через центр).
- `"spring"`: силовое случайное распределение (seed 7 зафиксирован для воспроизводимости).
- `"partite"`: размещает `[[1,2,3],[4,5,6]]` как левый и правый столбцы с рёбрами между ними.

Три клипа объединены в одно видео.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-layout.mp4" controls width="560"></video>

> Примечание: в случайных компоновках вроде `"spring"` / `"random"` **необходимо зафиксировать `seed` в `layout_config`**, иначе координаты различаются при каждом запуске; детерминированные компоновки вроде `"circular"` / `"kamada_kawai"` не принимают `seed`, и его передача вызывает `TypeError`.

## DiGraph — ориентированный

### class DiGraph (универсальный векторный fallback-рендеринг RTM, updater наконечника стрелки работает)

```python
DiGraph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

Ориентированный граф: `(u, v)` означает стрелку из `u` в `v`, а рёбра автоматически получают `add_tip()` при создании. Параметры конструктора совпадают с `Graph`, есть только два отличия: рёбра имеют собственные наконечники (порядок вершин важен), а updater ребра перепозиционирует наконечник каждый кадр, предотвращая деформацию.

**Возвращает**: экземпляр `DiGraph`.

Единственное, что уникально для `DiGraph`, — это `tip_config` внутри `edge_config`:

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `edge_config["tip_config"]` | `dict` | `{}` (наконечник по умолчанию) | конфигурация наконечника; ключи включают `tip_shape` (класс формы наконечника), `tip_length` (длина), `tip_width` (ширина); можно задать на общем уровне или прописать в словаре конкретного ребра для переопределения |

#### Пример: размер наконечника через tip_config

Один и тот же ориентированный граф отрендерен дважды: наконечник по умолчанию против наконечника, увеличенного на один шаг с помощью `tip_config={"tip_length": 0.3, "tip_width": 0.26}`.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DiGraphTipDemo(Scene):
    TIP = None   # конфигурация наконечника: None использует размер по умолчанию, {...} увеличивает наконечник на один шаг

    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01-DiGraph-tip", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # выводим заголовок
        lab = Text(
            "tip_config=%s" % ("{tip_length:0.3, tip_width:0.26}"
                               if self.TIP else "{}"),
            font_size=28, color=GREY_B,
        ).next_to(title, DOWN, buff=0.35)   # показываем текущую конфигурацию наконечника
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # подпись появляется снизу с затуханием
        d = DiGraph(
            [1, 2, 3, 4],                               # вершины
            [(1, 2), (2, 3), (1, 3), (3, 4), (4, 1)],   # направленные рёбра: u указывает на v
            layout="circular", layout_scale=2.2,        # круговая компоновка
            labels=True,                                # параметр "labels"
            label_fill_color=BLACK,                     # параметр "label_fill_color"
            edge_config={"color": BLUE_E, "stroke_width": 5,   # общий стиль рёбер
                         "tip_config": self.TIP or {}},        # параметр "tip_config"
        )
        d.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(d), run_time=1.7)   #draw the whole graph (arrows relocate via updater)
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # закрываем окно RTM
```

Что делает этот код: кольцевой ориентированный граф с четырьмя вершинами; его пять направленных рёбер (включая `3→4→1` и пересекающее `1→3`) — тёмно-синие линии толщиной 5, а наконечники управляются `tip_config`. Два сегмента для сравнения: первый использует наконечник по умолчанию, второй увеличивает `tip_length`/`tip_width` до 0.3/0.26, поэтому наконечники заметно массивнее.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-digraph.mp4" controls width="560"></video>

> Примечание:
>
> - Updater рёбер DiGraph каждый кадр выполняет `pop_tips()`, затем `add_tip()`, чтобы перепозиционировать наконечники — поэтому наконечники не растягиваются при перемещении вершин или изменении компоновки; по этой же причине это стоит на один слой больше, чем Graph.
> - Чтобы нарисовать «неориентированный граф с двойными стрелками», просто используйте `Graph(..., edge_type=DoubleArrow)` (`CurvedArrow` не является подклассом `Line` и вызывает `TypeError`).

## from_networkx — построение из графа networkx

### GenericGraph.from_networkx

```python
GenericGraph.from_networkx(nxgraph: nx.Graph | nx.DiGraph, **kwargs)  # метод класса
```

Превращает существующий граф networkx напрямую в `Graph`/`DiGraph` (`Graph.from_networkx` даёт неориентированный граф, `DiGraph.from_networkx` — ориентированный); `**kwargs` (`layout`, `labels`, `vertex_config`, …) точно такие же, как у конструктора.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `nxgraph` | `nx.Graph \| nx.DiGraph` | обязательный | существующий объект графа networkx |
| `**kwargs` | — | — | передаются в конструктор `Graph`/`DiGraph`; принимаемые ключи соответствуют таблице параметров конструктора |

**Возвращает**: определяется классом, у которого вызван метод (`Graph.from_networkx` → `Graph`).

#### Пример: импорт графа-колеса через from_networkx

`nx.wheel_graph(7)` — встроенный граф-колесо networkx (центр 0 соединён с внешним кольцом 1–6); он напрямую преобразуется в граф manim и раскладывается с помощью spring-компоновки с фиксированным seed.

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
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01-Graph-from_networkx", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # выводим заголовок
        lab = Text('Graph.from_networkx(nx.wheel_graph(7), layout="spring")',
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.35)   # сводка параметров
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # подпись появляется снизу с затуханием
        nxg = nx.wheel_graph(7)   # колесо networkx: центр 0 плюс внешнее кольцо 1..6
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in range(7)}
        g = Graph.from_networkx(
            nxg,                                                 # существующий граф networkx
            layout="spring", layout_config={"seed": 5},          # имя компоновки и random seed
            labels=labels,                                       # parameter "labels"
            vertex_config={"color": GREEN, "radius": 0.15},      # общий стиль вершин
        )
        g.move_to(DOWN * 0.65)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # закрываем окно RTM
```

Что делает этот код: сначала строит граф-колесо с 7 вершинами и 12 рёбрами через networkx (одна центральная точка плюс внешнее кольцо из шести точек), затем одним шагом преобразует его в граф manim с помощью `Graph.from_networkx(...)`: spring-компоновка (seed 5 фиксирует результат), маленькие зелёные вершины, маленькие чёрные числовые подписи для 0–6; `g.move_to(DOWN * 0.65)` сдвигает весь граф вниз, чтобы цифры не теснились к соседним вершинам и не касались заголовка. `Create` рисует его штрих за штрихом.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-from_networkx.mp4" controls width="560"></video>

> Примечание: `from_networkx` — просто синтаксический сахар; в конечном счёте он проходит через конструктор `Graph(...)`/`DiGraph(...)` — все подводные камни из таблицы параметров конструктора (seed компоновки, необходимость полного покрытия в словаре labels и т. д.) действуют точно так же.

---

См. также: [Редактирование и компоновка графов](01b-Редактирование-графа-и-преобразования-компоновки.md) · [Векторные поля и линии тока](02-Векторные-поля-ArrowVectorField-и-VectorField.md) · [StreamLines](02b-StreamLines.md)
