# Редактирование графа и преобразования компоновки

`GenericGraph` предлагает доступ по индексу, а также набор готовых к `.animate` методов добавления/удаления/компоновки, которые можно использовать с `win.play(g.animate.xxx(...))` для плавной анимации. В RTM нет выделенного рендерера графов; используется резервный рендеринг общего вектора. В тестах индексация вершин и рёбер, добавление вершин/рёбер, удаление вершин/рёбер и многократное изменение компоновки работают (см. примеры ниже).

## g[k] — индексация вершины/ребра

### GenericGraph.__getitem__ (резервный рендеринг общего вектора RTM)

```python
GenericGraph.__getitem__(k: Hashable | tuple[Hashable, Hashable]) -> Mobject
```

`g[vertex name]` извлекает mobject вершины, а `g[(u, v)]` извлекает mobject ребра; это самый распространённый способ доступа к ним (в паре с `.animate` для анимации одной вершины/одного ребра); неизвестный ключ вызывает `ValueError`.

| Параметр | Тип | Описание |
| --- | --- | --- |
| `k` | `Hashable` | имя вершины; извлекает mobject вершины |
| `k` | `tuple[Hashable, Hashable]` | кортеж ребра `(u, v)`; извлекает mobject ребра |

#### Пример: получение вершины и ребра через getitem

Четыре вершины на кольце: сначала `g[2].animate.shift(...)` перемещает вершину 2 (её рёбра следуют автоматически), затем `g[(1, 2)].animate.set_stroke(...)` утолщает ребро (1,2) и делает его оранжевым.

```python
from real_time_manim import Scene, Graph, Text, \
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetItemDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("01b-Graph-getitem", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок
        lab = Text("g[2].animate.shift(...)   g[(1,2)].animate.set_stroke(...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # метка сигнатуры
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # метка появляется снизу
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1)],   # четыре вершины на кольце
            layout="circular", layout_scale=2.2,             # круговая компоновка
            labels=True, label_fill_color=BLACK,             # числовые метки вершин
        )
        win.play(Create(g), run_time=0.8)   # нарисовать весь граф штрих за штрихом
        win.play(g[2].animate.shift(UP + LEFT), run_time=0.8)   # параметр "k": переместить вершину 2; её рёбра следуют автоматически
        win.play(g[(1, 2)].animate.set_stroke(ORANGE, width=8), run_time=0.5)   # параметр "k": утолстить и перекрасить ребро (1,2)
        win.play(Wait(0.6))   # подождать 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала он рисует кольцевой граф из четырёх вершин штрих за штрихом, затем перемещает вершину 2 на один шаг вверх-влево — четыре ребра, каждое с updater, автоматически следуют за своими концевыми точками.

Затем он утолщает ребро `(1, 2)` до ширины 8 и делает его оранжевым, показывая, что рёбра можно точно индексировать и анимировать по отдельности.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-getitem.mp4" controls width="560"></video>

> Примечание: индексация возвращает **тот же самый mobject** (не копию), поэтому любой применённый к нему `.animate` действует непосредственно на граф; чтобы восстановить его после изменения, верните обводку вручную через `set_stroke`.

## add_vertices / add_edges — добавление вершин и рёбер

### GenericGraph.add_vertices / add_edges

```python
GenericGraph.add_vertices(*vertices: Hashable, positions: dict | None = None, labels: bool | dict = False, label_fill_color: str = BLACK, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None)
GenericGraph.add_edges(*edges: tuple[Hashable, Hashable], edge_type: type[Mobject] = Line, edge_config: dict | None = None, **kwargs)
```

`g.animate.add_vertices(...)` плавно «выращивает» новые вершины (`positions=None` размещает их в центре графа, и **на практике почти всегда нужно задавать `positions`**); любые новые вершины, появляющиеся в `add_edges`, создаются автоматически. Оба метода **возвращают** `Group` добавленных вершин и рёбер.

### Параметры добавления/удаления

| Метод | Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- | --- |
| add_vertices | *vertices | `Hashable` | обязательно | имена новых вершин |
| add_vertices | positions | `dict \| None` | `None` | `{vertex: [x,y,z]}`; по умолчанию — центр графа |
| add_vertices | labels | `bool \| dict` | `False` | как одноимённый параметр конструктора |
| add_vertices | label_fill_color | `str` | `BLACK` | цвет метки |
| add_vertices | vertex_type | `type[Mobject]` | `Dot` | класс вершины |
| add_vertices | vertex_config | `dict \| None` | `None` | параметры вершины (объединяются со значениями графа по умолчанию) |
| add_vertices | vertex_mobjects | `dict \| None` | `None` | готовые mobject для вершин |
| add_edges | *edges | `tuple` | обязательно | рёбра `(u, v)` |
| add_edges | edge_type | `type[Mobject]` | `Line` | класс ребра |
| add_edges | edge_config | `dict \| None` | `None` | общие параметры рёбер или `{(u,v): kwargs}` |
| add_edges | **kwargs | - | - | передаются в `add_vertices` (`positions`, `labels`, `vertex_config`, …) |

#### Пример: add — добавление вершин и рёбер

Кольцевой граф из трёх вершин и двух рёбер сначала выращивает ребро, соединённое с новой вершиной 4, затем добавляет изолированную вершину 5 и наконец соединяет 4 и 5.

```python
from real_time_manim import Scene, Graph, Text, \
    BLACK, YELLOW, GREY_B, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphAddDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   # динамические методы графа внутренне воспроизводят анимации: сначала привяжите "self.play" к win.play
        title = Text("01b-Graph-add", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок
        lab = Text("g.animate.add_edges((1,4), positions=..., labels=True)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # метка сигнатуры
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # метка появляется снизу
        g = Graph(
            [1, 2, 3], [(1, 2), (2, 3)],   # начать с трёх вершин и двух рёбер
            layout="circular", layout_scale=2.0,   # круговая компоновка
            labels=True, label_fill_color=BLACK,   # числовые метки вершин
        )
        win.play(Create(g), run_time=0.6)   # нарисовать начальный граф штрих за штрихом
        win.play(g.animate.add_edges((1, 4), positions={4: [3.2, 1.2, 0]},   # параметры "*edges" / "positions"
                                     labels=True), run_time=0.8)   # новое ребро вырастает вместе с новой вершиной 4
        win.play(g.animate.add_vertices(5, positions={5: [3.2, -1.4, 0]},   # параметр "*vertices"
                                         labels=True), run_time=0.6)   # добавить только одну изолированную вершину 5
        win.play(g.animate.add_edges((4, 5)), run_time=0.5)   # затем соединить две новые вершины 4 и 5
        win.play(Wait(0.6))   # подождать 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код:

- `add_edges((1, 4), positions=..., labels=True)` содержит вершину 4, которой ещё нет в графе; вышестоящий код создаёт её согласно `positions`, поэтому ребро и вершина плавно вырастают вместе.
- `add_vertices(5, ...)` добавляет только одну изолированную вершину с меткой.
- Наконец, `add_edges((4, 5))` соединяет две новые вершины (без `positions` новая вершина попала бы в центр графа, но здесь обе вершины уже существуют, поэтому просто рисуется линия).

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-add.mp4" controls width="560"></video>

> Примечание:
>
> - Все `**kwargs` метода `add_edges` передаются в `add_vertices` — поэтому `positions`, `labels`, `label_fill_color` внутри `add_edges(...)` работают так же хорошо.
> - **Измерено 2026-10-17**: динамические методы графа (add/remove/change_layout) под `.animate` проходят через `override_animate`, который возвращает `AnimationGroup`/`Uncreate`/`_MethodAnimation`, воспроизводимый **напрямую через `win.play`**, и **не** вызывает `self.play` — `self.play = win.play` в первой строке примера — это подстраховочная привязка (по-настоящему привязывать нужно метод сцены вроде `move_camera`).

## remove_vertices / remove_edges — удаление вершин и рёбер

### GenericGraph.remove_vertices / remove_edges

```python
GenericGraph.remove_vertices(*vertices: Hashable)
GenericGraph.remove_edges(*edges: tuple[Hashable, Hashable])
```

Удаление вершины также удаляет все соединённые с ней рёбра; удаление ребра сохраняет вершины. `g.animate.remove_vertices(...)` / `g.animate.remove_edges(...)` создают анимации `Uncreate` и **возвращают** `Group` удалённых mobject.

| Метод | Параметр | Тип | Описание |
| --- | --- | --- | --- |
| remove_vertices | *vertices | `Hashable` | вершины для удаления; инцидентные рёбра также удаляются |
| remove_edges | *edges | `tuple[Hashable, Hashable]` | рёбра для удаления; обе концевые вершины сохраняются |

#### Пример: remove — удаление рёбер и вершин

Четыре вершины на кольце плюс одна хорда `(1, 3)`: сначала `remove_edges((1, 3))` удаляет только хорду (она целиком исчезает с затуханием), затем `remove_vertices(4)` удаляет вершину 4 (два её ребра исчезают вместе с ней).

```python
from real_time_manim import Scene, Graph, Text, \
    BLACK, YELLOW, GREY_B, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   # динамические методы графа внутренне воспроизводят анимации: сначала привяжите "self.play" к win.play
        title = Text("01b-Graph-remove", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок
        lab = Text("g.animate.remove_edges((1,3))  then  g.animate.remove_vertices(4)",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # метка сигнатуры
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # метка появляется снизу
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3)],   # четыре вершины на кольце плюс одна хорда
            layout="circular", layout_scale=2.2,   # круговая компоновка
            labels=True, label_fill_color=BLACK,   # числовые метки вершин
        )
        win.play(Create(g), run_time=0.8)   # нарисовать весь граф штрих за штрихом
        win.play(g.animate.remove_edges((1, 3)), run_time=0.5)   # параметр "*edges": удалить только рёбра, сохранить вершины
        win.play(g.animate.remove_vertices(4), run_time=0.5)   # параметр "*vertices": удалить вершину и инцидентные ей рёбра
        win.play(Wait(0.6))   # подождать 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: граф из пяти рёбер сначала теряет пересекающую хорду `(1, 3)`, оставляя все четыре вершины нетронутыми; затем он удаляет вершину 4, и соединённые с ней рёбра `(3, 4)` и `(4, 1)` тоже исчезают с затуханием — демонстрируя разницу между «удаление вершины каскадно удаляет её рёбра» и «удаление ребра оставляет вершины на месте».

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-remove.mp4" controls width="560"></video>

> Примечание: после удаления **компоновка не пересчитывается автоматически** — оставшиеся вершины остаются на местах; вызовите `change_layout` снова, чтобы перераспределить их.

## change_layout — повторная компоновка

### GenericGraph.change_layout

```python
GenericGraph.change_layout(layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict[str, Any] | None = None, partitions: list[list[Hashable]] | None = None, root_vertex: Hashable | None = None) -> Graph
```

`move_to` перемещает каждую вершину в новую позицию согласно новой компоновке; чаще всего используется в паре с `.animate` как переход «преобразование компоновки»; **возвращает** `self` (можно связывать в цепочку).

### Параметры

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| layout | как в конструкторе | `"spring"` | новая компоновка |
| layout_scale | `float \| tuple` | `2` | новый масштаб |
| layout_config | `dict \| None` | `None` | параметры алгоритма компоновки |
| partitions | `list[list] \| None` | `None` | объединяется с `layout_config["partitions"]` |
| root_vertex | `Hashable \| None` | `None` | объединяется с `layout_config["root_vertex"]` |

#### Пример: change_layout — многократное преобразование компоновки

Кольцевой граф из пяти вершин проходит два преобразования компоновки подряд: распределение силовым алгоритмом `"spring"` (seed зафиксирован равным 7), затем рукописный словарь координат `{1: [-3.2, 0, 0], ...}`, выстраивающий их горизонтально.

```python
from real_time_manim import Scene, Graph, Text, VGroup, \
    BLACK, YELLOW, GREY_B, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphChangeLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   # динамические методы графа внутренне воспроизводят анимации: сначала привяжите "self.play" к win.play
        title = Text("01b-Graph-change_layout", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок
        lab = VGroup(
            Text('g.animate.change_layout("spring", layout_config={"seed":7})',
                 font_size=26, color=GREY_B),
            Text("g.animate.change_layout({1:[-3.2,0,0], ...})  # manual",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # двухстрочная метка сигнатуры
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # метка появляется снизу
        g = Graph(
            [1, 2, 3, 4, 5], [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)],   # пять вершин на кольце
            layout="circular", layout_scale=2.2,   # начальная круговая компоновка
            labels=True, label_fill_color=BLACK,   # числовые метки вершин
        )
        win.play(Create(g), run_time=0.6)   # нарисовать весь граф штрих за штрихом
        win.play(g.animate.change_layout("spring", layout_config={"seed": 7}),   # параметр "layout"
                 run_time=1.0)   # каждая вершина перемещается в новую компоновку, рёбра следуют
        win.play(g.animate.change_layout(
            {1: [-3.2, 0, 0], 2: [-1.6, 0, 0], 3: [0, 0, 0],   # рукописный словарь координат тоже является допустимой компоновкой
             4: [1.6, 0, 0], 5: [3.2, 0, 0]}), run_time=1.0)   # на этот раз выстроить пять вершин горизонтально
        win.play(Wait(0.6))   # подождать 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: кольцевой граф из пяти вершин сначала превращается в силовую компоновку spring с заданным seed — вершины перемещаются в новые позиции, а updater'ы рёбер удерживают каждый отрезок прикреплённым к своим концам.

Затем он превращается в рукописный словарь координат, растягивая пять точек в горизонтальную линию, показывая, что `layout` принимает как имена алгоритмов, так и готовые координаты.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-change_layout.mp4" controls width="560"></video>

> Примечание:
>
> - `change_layout` принимает ровно те же правила `layout`/`layout_config`, что и конструктор — `"spring"`/`"random"` требуют фиксации `seed`, детерминированные компоновки вроде `"circular"` вызывают `TypeError`, если передать `seed`; а ключи рукописного словаря координат должны **покрывать каждую вершину графа**.
> - Чтобы координаты обоих движков совпадали кадр за кадром, нельзя пропускать ни один seed случайной компоновки.

## Другие детали теории графов

| Элемент | Описание |
| --- | --- |
| `Graph.update_edges(graph)` | тело updater'а: сбрасывает концы каждого ребра в текущие позиции двух его вершин; автоматически прикрепляется через `add_updater`, **не вызывайте вручную** |
| `Graph.vertices` / `.edges` / `._layout` | публичные атрибуты: словарь вершин, словарь рёбер `{(u,v): mobject}`, текущие координаты компоновки |
| ручное перемещение вершин | `g[v].move_to(...)` перемещает её напрямую, и рёбра следуют; но `_layout` не остаётся синхронизированным (только `change_layout` пересчитывает его целиком) |
| `LayoutFunction` (Protocol) | пользовательская функция компоновки должна быть чистой `(graph, scale=2, **kwargs) -> dict[node, np.ndarray(3)]` и не должна изменять переданный граф |
| динамические методы графа и RTM | версии `.animate` для `add_vertices`/`remove_vertices`/`change_layout` строятся через `_AnimationBuilder` и воспроизводятся **напрямую через `win.play`**; измерено, что они **не** вызывают обратно `self.play`; `self.play = win.play` в первой строке примера — это подстраховочная привязка (по-настоящему она нужна только методам сцены вроде `move_camera` — см. первую строку примеров add/remove) |

---

См. также: [Граф и DiGraph](01-Graph-and-DiGraph.md) · [Векторные поля и линии тока](02-Vector-Fields-and-Streamlines.md) · [StreamLines](02b-StreamLines.md)