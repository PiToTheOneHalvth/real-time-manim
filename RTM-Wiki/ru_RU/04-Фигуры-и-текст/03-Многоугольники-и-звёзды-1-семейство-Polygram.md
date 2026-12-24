# Многоугольники и звёзды (1): семейство Polygram

Классы из этого раздела определены в `mobject/geometry/polygram.py` и все наследуют `Polygram` → `VMobject`: многоугольники, рисуемые вручную, правильные многоугольники, звёзды и универсальный метод скругления углов.

`Polygram` / `Polygon` / `Triangle` используют нативный путь. `Star(Polygon)` (`polygram.py:465`) — тоже многоугольник и использует **нативный** `_send_polygon` (`paint.py:1036`), с отдельной проверкой в `tests/test_polygram_groups.py:195` («`Star` — это одна группа из 10 вершин»), а не «общий bezier-фолбэк»; `RegularPolygram` / `RegularPolygon` / `round_corners` рендерятся с помощью примеров на этой странице.

Два примера на этой странице (`polygons` / `stars_round`) отрендерены 2026-10-17, и (`frames>4.0` все 0).

## Параметры

### Polygram, Polygon, RegularPolygon (в примерах на этой странице), Triangle

```python
def __init__(self, *vertex_groups: ArrayLike, color: ManimColor = BLUE,
             **kwargs: Any) -> None:  # Polygram

def __init__(self, *vertices: ArrayLike, **kwargs: Any) -> None:  # Polygon

def __init__(self, n: int = 6, **kwargs: Any) -> None:  # RegularPolygon

def __init__(self, **kwargs: Any) -> None:  # Triangle
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | обязательный | (`Polygram`) **каждый позиционный аргумент = одна группа вершин**, и каждая группа сама по себе является списком точек: пишите `Polygram([p1, p2, p3, p4])`; если передать отдельные точки напрямую (`Polygram(p1, p2, ...)`), возникает `IndexError` (проверено) |
| `color` | `ManimColor` | `BLUE` | цвет (по умолчанию синий; во всех примерах он задаётся явно) |
| `*vertices` | `array-like...` | обязательный | (`Polygon`) координаты вершин; после соединения их по порядку многоугольник **замыкается автоматически**; `[x, y]` опускает z, который заполняется как 0 |
| `n` | `int` | `6` | (`RegularPolygon`) число сторон; **принимает** целое число ≥3 |
| `radius` | `float` | `1` | (наследуется) радиус описанной окружности, общий для `RegularPolygon` / `Triangle` |
| `start_angle` | `float \| None` | `None` | (наследуется) начальный угол; `None` выбирает его автоматически для каждой фигуры |

> **Возвращает**: объект замкнутого многоугольника. Часто используемые методы: `get_vertices()` возвращает массив всех вершин (пример 2 использует его для размещения точек вершин); о `round_corners(...)` см. второй подраздел. `Triangle` ≡ специализация `RegularPolygon(n=3)`, которая просто избавляет от необходимости писать `n`.

#### Пример: перекрученный «бант», неправильный четырёхугольник, равносторонний треугольник и изменение n

В верхнем ряду три фигуры: `Polygram` намеренно чередует свои четыре вершины как «верхний левый → нижний правый → верхний правый → нижний левый», и его рёбра **самопересекаются**, образуя «бант» (порядок определяет форму); `Polygon` принимает четыре вершины в обычном порядке для залитого четырёхугольника; `Triangle()` даёт равносторонний треугольник. В нижнем ряду на `RegularPolygon` меняется только `n`, рисуя набор n=4 / 6 / 8.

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
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("03-Polygram / Polygon / RegularPolygon / Triangle", font_size=26, color=YELLOW)
        title.to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # написать заголовок

        # —— Polygram: одна группа вершин = один позиционный аргумент, перепутанный порядок может привести к самопересечению ——
        pb = Polygram([[-5.6, 2.0, 0], [-2.6, 0.8, 0], [-3.6, 2.0, 0], [-4.6, 0.8, 0]],
                      color=TEAL, stroke_width=5)   # вершины чередуются «верхний левый → нижний правый → верхний правый → нижний левый»
        cap1 = Text("Polygram (crossed order)", font_size=20, color=GREY_B).move_to([-4.6, 0.4, 0])
        win.play(Create(pb), FadeIn(cap1), run_time=1.3)   # нарисовать «бант» + подпись

        # —— Polygon: соединяет в порядке вершин, замыкается и может быть залит ——
        pg = Polygon([-1.6, 2.0, 0], [1.6, 2.0, 0], [0.9, 0.7, 0], [-0.7, 0.7, 0],
                     color=GREEN, fill_opacity=0.55, stroke_width=5)   # неправильный четырёхугольник с четырьмя вершинами
        cap2 = Text("Polygon(*vertices)", font_size=20, color=GREY_B).move_to([0, 0.4, 0])
        win.play(Create(pg), FadeIn(cap2), run_time=1.3)   # нарисовать четырёхугольник + подпись

        # —— Triangle: равносторонний треугольник (специализация n=3) ——
        tri = Triangle(radius=1.2, color=BLUE, fill_opacity=0.55).shift([4.6, 1.5, 0])   # равносторонний треугольник
        cap3 = Text("Triangle()", font_size=20, color=GREY_B).move_to([4.6, 0.4, 0])
        win.play(Create(tri), FadeIn(cap3), run_time=1.2)   # нарисовать треугольник + подпись

        # —— RegularPolygon: форма меняется, как только меняется n ——
        r4 = RegularPolygon(n=4, radius=1.1, color=PURPLE, fill_opacity=0.55).shift([-4.6, -1.5, 0])   # n=4
        r6 = RegularPolygon(n=6, radius=1.1, color=ORANGE, fill_opacity=0.55).shift([0, -1.5, 0])   # n=6
        r8 = RegularPolygon(n=8, radius=1.1, color=BLUE, fill_opacity=0.55).shift([4.6, -1.5, 0])   # n=8
        cap4 = Text("RegularPolygon(n=4 / 6 / 8)", font_size=22, color=GREY_B).move_to([0, -2.8, 0])
        win.play(Create(r4), run_time=1.0)   # нарисовать n=4
        win.play(Create(r6), run_time=1.0)   # нарисовать n=6
        win.play(Create(r8), FadeIn(cap4), run_time=1.0)   # нарисовать n=8 + подпись
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: в верхнем ряду три фигуры рядом.

- Вверху слева — «бант» `Polygram` — «те же четыре точки самопересекаются, как только меняется порядок их записи».
- Зелёный `Polygon` в середине соединяет четыре точки по порядку, замыкается и заливается.
- `Triangle()` вверху справа сразу даёт равносторонний треугольник.

Три правильных многоугольника в нижнем ряду **отличаются только `n`** (4 фиолетовый / 6 оранжевый / 8 синий), наглядно показывая, что «форма меняется, как только меняется число сторон».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-polygons.mp4" controls width="560"></video>

> **Примечание:**
>
> - Группу вершин `Polygram` **нужно целиком передавать одним позиционным аргументом** (список списков точек); передача отдельных точек напрямую вызывает `IndexError` — а `Polygon` как раз принимает по одному позиционному аргументу на вершину.
> - Порядок вершин определяет, как соединяются рёбра, поэтому задавайте точки в том порядке, который даёт нужные рёбра.
> - `radius` по умолчанию равен 1, что очень мало; не забывайте увеличивать его по мере необходимости при компоновке.

### RegularPolygram (в примерах на этой странице), Star (нативный `_send_polygon`), Polygram.round_corners (в примерах на этой странице)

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

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `num_vertices` / `n` | `int` | обязательный / `5` | общее число вершин (углов); **принимает** целое число ≥3 |
| `density` | `int` | `2` | плотность соединений — соединять линией каждые столько-то точек: `1` = правильный многоугольник, `2` = двухконечная звезда / каркас пентаграммы; в `Star` применяется только при `inner_radius=None` |
| `radius` | `float` | `1` | (`RegularPolygram`) радиус описанной окружности |
| `outer_radius` | `float` | `1` | (`Star`) радиус внешних вершин |
| `inner_radius` | `float \| None` | `None` | (`Star`) радиус внутренних вершин; `None` выводит его из `density` (оставьте `None` для стандартных пропорций) |
| `start_angle` | `float \| None` | `None` / `TAU/4` | начальный угол / поворот; в `Star` по умолчанию `TAU/4`, чтобы один луч смотрел вверх |
| `radius` | `float` | `0.5` | (`round_corners`) радиус скругления угла; **принимает** 0 ~ половину кратчайшего ребра |
| `evenly_distribute_anchors` | `bool` | `False` | равномерно распределять якоря; **не изменять** |
| `components_per_rounded_corner` | `int` | `2` | число сегментов на скруглённый угол; **не изменять** |

> **Возвращает**: объект звезды / скруглённого многоугольника (`round_corners` возвращает **себя** и допускает цепочку вызовов — в примере он вызывается прямо в конце цепочки построения). `RegularPolygram` — общий генератор, лежащий в основе `RegularPolygon` и `Star`; `get_vertices()` работает и с ними.

#### Пример: три звезды, одна и та же трапеция с двумя радиусами скругления и точки вершин

В верхнем ряду три звезды: золотая пентаграмма с вручную заданным внутренним радиусом, **каркас** пентаграммы из `RegularPolygram(density=2)` (со встроенными пересекающимися линиями) и семиконечная звезда, у которой `inner_radius=None` оставлен для вывода из `density=3`. В нижнем ряду пара одинаковых трапеций, у которых меняется только радиус `round_corners` (0.15 против 0.55), а шестиугольник справа размещает жёлтую точку в каждой вершине с помощью `get_vertices()`.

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
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("03-Star / RegularPolygram / round_corners / get_vertices",
                     font_size=22, color=YELLOW).to_edge(UP, buff=0.2)   # page title
        win.play(Write(title), run_time=1.0)   # написать заголовок

        # —— Первый ряд: три звезды ——
        s5 = Star(n=5, outer_radius=1.1, inner_radius=0.45, color=GOLD, fill_opacity=0.9)
        s5.shift([-4.7, 1.3, 0])   # пентаграмма с вручную заданным внутренним радиусом
        cap1 = Text("Star(inner_radius=0.6)", font_size=19, color=GREY_B).move_to([-4.7, -0.05, 0])
        win.play(Create(s5), FadeIn(cap1), run_time=1.2)   # нарисовать золотую пентаграмму + подпись

        rp = RegularPolygram(5, density=2, radius=1.1, color=TEAL, stroke_width=5)
        rp.shift([-0.6, 1.3, 0])   # базовый класс пентаграммы: соединять каждую вторую точку (пересекающиеся линии встроены)
        cap2 = Text("RegularPolygram(density=2)", font_size=19, color=GREY_B).move_to([-0.6, -0.05, 0])
        win.play(Create(rp), FadeIn(cap2), run_time=1.2)   # нарисовать каркас пентаграммы + подпись

        s7 = Star(n=7, outer_radius=1.1, density=3, color=BLUE, fill_opacity=0.6)
        s7.shift([4.6, 1.3, 0])   # семиконечная звезда: inner_radius оставлен для вывода из density
        cap3 = Text("Star(n=7, density=3)", font_size=19, color=GREY_B).move_to([4.6, -0.05, 0])
        win.play(Create(s7), FadeIn(cap3), run_time=1.2)   # нарисовать семиконечную звезду + подпись

        # —— Второй ряд: одинаковые трапеции, отличающиеся только радиусом скругления ——
        t1 = Polygon([-5.9, -0.7, 0], [-3.3, -0.7, 0], [-3.7, -2.5, 0], [-5.5, -2.5, 0],
                     color=ORANGE, fill_opacity=0.55).round_corners(0.15)   # лёгкое скругление
        cap4 = Text("round_corners(0.15)", font_size=19, color=GREY_B).move_to([-4.6, -2.85, 0])
        win.play(Create(t1), FadeIn(cap4), run_time=1.2)   # нарисовать слегка скруглённую трапецию + подпись

        t2 = Polygon([-2.7, -0.7, 0], [-0.1, -0.7, 0], [-0.5, -2.5, 0], [-2.3, -2.5, 0],
                     color=PURPLE, fill_opacity=0.55).round_corners(0.55)   # сильное скругление
        cap5 = Text("round_corners(0.55)", font_size=19, color=GREY_B).move_to([-1.4, -2.85, 0])
        win.play(Create(t2), FadeIn(cap5), run_time=1.2)   # нарисовать сильно скруглённую трапецию + подпись

        # —— get_vertices(): отметить каждую вершину ——
        hexa = RegularPolygon(n=6, radius=1.1, color=BLUE, fill_opacity=0.3).shift([4.6, -1.6, 0])   # пустой шестиугольник
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in hexa.get_vertices()])   # разместить жёлтые точки в вершинах
        cap6 = Text("get_vertices() -> dots", font_size=19, color=GREY_B).move_to([4.6, -2.85, 0])
        win.play(Create(hexa), run_time=1.0)   # сначала нарисовать шестиугольник
        win.play(FadeIn(dots), FadeIn(cap6), run_time=1.0)   # жёлтые точки вершин + подпись
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: три звезды в верхнем ряду каждая демонстрируют один способ задать размер.

- Золотой звезде вручную задан `inner_radius=0.6` (более острые лучи).
- Бирюзовый `RegularPolygram(5, density=2)` показывает сам генератор (каркас, пять рёбер которого пересекают друг друга).
- Синяя звезда имеет семь лучей, а её внутренний радиус выводится из `density=3`.

Две трапеции в нижнем ряду имеют **идентичную форму** и отличаются только радиусом `round_corners`: 0.15 скругляет лишь слегка, а 0.55 — заметно. Шестиугольник справа сначала рисует заготовку, а затем размещает жёлтую точку в каждой из шести вершин, которые возвращает `get_vertices()`, подтверждая «число вершин = 6».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-stars_round.mp4" controls width="560"></video>

> **Примечание:**
>
> - При `density=1` `RegularPolygram` вырождается в правильный многоугольник (та же форма, что у `RegularPolygon`).
> - `density` у `Star` действует только при `inner_radius=None` — если заданы оба, побеждает `inner_radius`.
> - `round_corners` — **цепочный метод** (возвращает себя); радиус больше половины кратчайшего ребра полностью съедает ребро и деформирует фигуру, а трапеция в примере высотой 1.8 с радиусом 0.55 уже демонстрирует близость к пределу.
> - Когда `RegularPolygram` / `Star` рисуются с помощью `Create`, обводка следует порядку вершин, поэтому пересекающаяся звезда показывает процесс «протягивания» — это нормально.

---

См. также: [Прямоугольники и специальные многоугольники](03b-Многоугольники-и-звёзды-2-прямоугольники-и-специальные-многоугольники.md) · [Булевы операции](05-Булевы-операции.md) · [Стили VMobject](07-Стили-VMobject-1-заливка-обводка-и-стиль-всего-объекта.md)
