# Конструирование, контейнеры и добавление/удаление (продвинутый уровень)

Обход дерева семейства, массовая установка атрибутов и хуки конструирования — API, к которым прибегают только при написании пользовательских подклассов или служебных функций; обычным анимационным скриптам достаточно знать, что они существуют.

## Параметры

### get_family / family_members_with_points / split

```python
def get_family(recurse: bool = True) -> list[Mobject]
def family_members_with_points() -> list[Mobject]
def split() -> list[Mobject]
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `recurse` | `bool` | `True` | сохранён только для совместимости сигнатуры с версией OpenGL; любое значение ведёт себя одинаково |
| (остальные два не принимают аргументов) | — | — | — |

> **Возвращает**: `get_family` возвращает плоский список **self + всех потомков** (обход в глубину, без дубликатов); `family_members_with_points` оставляет только объекты, которые **действительно владеют вершинами** (сами контейнеры и пустые группы отбрасываются); `split` возвращает «self (если у него есть точки) + **прямых** потомков» — основу для индексации и итерации.

#### Пример: три обхода дерева семейства

Внешний `Group` содержит `VGroup` из двух квадратов, пустой `Group` и отдельный квадрат: результат каждого из трёх обходов хорошо виден, а в конце каждый объект из `family_members_with_points` раскрашивается — цвет получают только три настоящих квадрата.

```python
from real_time_manim import Scene, Group, VGroup, Square, \
    RED, BLUE, GREEN, ORANGE, YELLOW, PURPLE, RIGHT, UP, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FamilyDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        inner = VGroup(Square(color=RED, side_length=1.0), Square(color=BLUE, side_length=1.0))   # внутренний слой: два квадрата
        inner.arrange(RIGHT, buff=0.4)   # выровнять внутренний слой
        empty = Group()   # пустой контейнер: ни одной вершины
        solo = Square(color=GREEN, side_length=1.0)   # отдельный квадрат
        outer = Group(inner, empty, solo)   # внешний слой: внутренняя группа, пустая группа, один квадрат
        inner.shift(LEFT * 2.2)   # поместить внутреннюю группу слева (не используйте arrange: пустая группа имеет нулевую ширину, и они сожмутся вместе)
        solo.shift(RIGHT * 2.2)   # поместить отдельный квадрат справа
        outer.shift(UP * 1.0)   # немного поднять всё дерево
        self.add(outer)   # добавить всё дерево в сцену
        print("get_family =", len(outer.get_family()), [type(m).__name__ for m in outer.get_family()])   # self + все потомки
        print("family_members_with_points =", [type(m).__name__ for m in outer.family_members_with_points()])   # только те, что владеют вершинами
        print("split =", [type(m).__name__ for m in outer.split()])   # self (если у него есть точки) + прямые потомки
        for i, m in enumerate(outer.family_members_with_points()):   # объекты, на которые реально действуют shift/scale
            m.set_color([ORANGE, YELLOW, PURPLE][i])   # раскрасить их по одному: цвет получают только три квадрата
        win.play(Wait(0.6))   # пауза 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: он строит трёхуровневое дерево объектов (внешний `Group` → внутренний `VGroup` из двух квадратов + пустой `Group` + отдельный квадрат), затем выводит результат трёх обходов, когда всё уже на экране:

- `get_family` уплощает всё дерево (включая каждый контейнер).
- `family_members_with_points` оставляет только три квадрата, владеющих вершинами.
- `split` видит только один уровень.

В конце три квадрата раскрашиваются в оранжевый, жёлтый и фиолетовый в порядке `family_members_with_points` — на экране цвет меняют ровно те три, что «действительно владеют геометрическими данными».

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-family.mp4" controls width="560"></video>

> Примечание: набор объектов, на которые реально действуют геометрические преобразования, такие как `shift` / `scale` / `rotate`, — это `family_members_with_points()`, поэтому пустые контейнеры не растягиваются, а текст перемещается целиком, при этом набор точек его глифов следует за ним. Аргумент `recurse` у `get_family` декоративный (его использует только версия OpenGL); не ожидайте, что передача `False` даст вам только один уровень.

### has_points / has_no_points / get_num_points

```python
def has_points() -> bool
def has_no_points() -> bool
def get_num_points() -> int
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| (все не принимают аргументов) | — | — | пустой контейнер (только что созданный `Group`) имеет 0 точек; геометрические объекты, такие как `Square`, владеют вершинами; у самого `Text` 0 точек — все они находятся в его дочерних глифах |

> **Возвращает**: `has_points` / `has_no_points` возвращают `bool`, `get_num_points` возвращает `int`.

#### Пример: количество точек пустого контейнера / квадрата / текста

У каждого из трёх объектов запрашивается количество точек: пустой `Group` полностью «пуст», `Square` владеет 16 вершинами, а у самого `Text` 0 точек, при этом точки распределены по его дочерним глифам.

```python
from real_time_manim import Scene, Group, Square, Text, \
    BLUE, YELLOW, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        g = Group()   # пустой контейнер
        sq = Square(color=BLUE, side_length=1.6)   # квадрат с вершинами
        txt = Text("points", font_size=36, color=YELLOW)   # текст: точки находятся в его дочерних глифах
        sq.shift(LEFT * 3.2)   # поместить квадрат слева
        txt.shift(RIGHT * 2.4)   # поместить текст справа
        self.add(sq, txt)   # добавить оба объекта в сцену
        print("empty Group: has_points =", g.has_points(), "has_no_points =", g.has_no_points(), "get_num_points =", g.get_num_points())   # всё «пусто»
        print("Square: has_points =", sq.has_points(), "get_num_points =", sq.get_num_points())   # квадрат владеет вершинами
        print("Text itself get_num_points =", txt.get_num_points(), "| glyphs =", [m.get_num_points() for m in txt.submobjects])   # точки находятся в глифах
        win.play(FadeIn(sq), FadeIn(txt), run_time=0.5)   # плавное появление обоих объектов
        win.play(Wait(0.5))   # пауза 0.5 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: он запрашивает количество точек у пустого `Group`, `Square` и `Text("points")` и выводит их в консоль — пустая группа даёт `has_points=False` / `has_no_points=True` / количество 0; количество у квадрата — 16 (точки-образцы формы); у текста **самого по себе** 0 точек, и только дочерний глиф каждой буквы владеет вершинами. Квадрат и текст плавно появляются на экране, чтобы можно было сопоставить числа в консоли с объектами.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-points.mp4" controls width="560"></video>

> Примечание: чтобы подсчитать общее число вершин сложного объекта, используйте `get_all_points().shape[0]` (см. [03-Измерение](03-Measurement.md)), а не вызывайте `get_num_points` напрямую у `Text` — последний сообщит только 0. Эти три метода — чистые запросы и не меняют состояние.

### set

```python
def set(**kwargs: Any) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `**kwargs` | any | — | пары «имя атрибута=значение», эквивалентные поочерёдной записи `mob.foo = v`; **принимает** атрибуты, которые действительно существуют у объекта, например `width=`, `color=`, `fill_opacity=` |

> **Возвращает**: `self`, поддерживает цепочки. В основном используется с `.animate` (см. [07-Синтаксис-animate](07-animate-Syntax.md)): `win.play(rect.animate.set(width=7))`. Устаревшие `mob.get_foo()` / `mob.set_foo(v)` всё ещё работают, но выдают `DeprecationWarning`; предпочитайте прямой доступ к атрибутам или `set`.

#### Пример: `set` с `.animate`

`rect.animate.set(width=..., color=...)` меняет несколько атрибутов сразу и проигрывает переход; `set` без `animate` меняет мгновенно; затем устаревший `set_width` показывает `DeprecationWarning`.

```python
import warnings

from real_time_manim import Scene, Rectangle, \
    BLUE, ORANGE
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        rect = Rectangle(width=3.0, height=1.4, color=BLUE, fill_opacity=0.6)   # прямоугольник
        self.add(rect)   # добавить его в сцену
        win.play(rect.animate.set(width=5.0, color=ORANGE), run_time=0.7)   # "set" с animate: изменить несколько атрибутов сразу
        rect.set(fill_opacity=1.0)   # без "animate" изменение мгновенное
        print("rect.width =", rect.width, "| rect.color =", rect.color)   # проверить, прочитав атрибуты обратно
        with warnings.catch_warnings(record=True) as w:   # устаревшие get_foo / set_foo выдают предупреждение
            warnings.simplefilter("always")
            rect.set_width(4.0)   # устаревший стиль: работает, но выдаёт DeprecationWarning
            print("legacy warning =", [str(x.message)[:24] for x in w])   # взглянуть на текст предупреждения
        win.play(Wait(0.5))   # пауза 0.5 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: на экране появляется полупрозрачный синий прямоугольник. `rect.animate.set(width=5.0, color=ORANGE)` объединяет «стать шире» и «стать оранжевым» в **одну** анимацию-переход; затем `rect.set(fill_opacity=1.0)` без `animate` — это прямое присваивание, которое действует мгновенно. Консоль печатает прочитанные обратно `width` / `color`, чтобы проверить изменение. Наконец, устаревший `rect.set_width(4.0)` один раз меняет ширину, а текст `DeprecationWarning`, который он выдаёт, перехватывается и печатается.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set.mp4" controls width="560"></video>

> Примечание: атрибуты в `.animate.set(...)` должны допускать интерполяцию между начальным и конечным состоянием (числа и цвета подойдут); строковый атрибут может только мгновенно перескочить. `set` не выполняет проверку корректности, поэтому имя атрибута с опечаткой — это просто обычное динамическое присваивание: никакой реакции на экране и никакой ошибки, по которой можно искать причину. Если не уверены, существует ли атрибут, запустите `dir(mob)` и посмотрите.

### set_default (метод класса)

```python
def set_default(**kwargs: Any) -> None
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `**kwargs` | any | — | именованные аргументы `__init__`, которые нужно переопределить, например `side_length=1.0` |

> **Возвращает**: `None`. Меняет значения по умолчанию для последующих созданий **этого класса**; влияет только на объекты, созданные после этого, и никогда — на существующие. Вызов без аргументов **восстанавливает исходные значения по умолчанию**.

#### Пример: `set_default` меняет длину стороны по умолчанию

Создать квадрат → изменить длину стороны по умолчанию у `Square` на 1, а цвет — на жёлтый → создать ещё один (с новыми значениями по умолчанию) → вызвать без аргументов, чтобы восстановить → создать ещё один; три квадрата выстраиваются в ряд для сравнения.

```python
from real_time_manim import Scene, VGroup, Square, \
    YELLOW, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        before = Square()   # квадрат по умолчанию: длина стороны 2, белый
        Square.set_default(side_length=1.0, color=YELLOW)   # изменить длину стороны по умолчанию у "Square" на 1 и цвет по умолчанию на жёлтый
        after = Square()   # новый объект использует новые значения по умолчанию
        Square.set_default()   # вызов без аргументов: восстановить исходные значения по умолчанию
        back = Square()   # создать ещё один: снова значения по умолчанию
        trio = VGroup(before, after, back)   # три квадрата как одна группа
        trio.arrange(RIGHT, buff=0.8)   # выстроить их, чтобы разница в размере была очевидна
        self.add(trio)   # добавить их в сцену
        print("side length:", before.width, after.width, back.width)   # 2.0 1.0 2.0
        win.play(FadeIn(trio), run_time=0.6)   # плавно показать всю группу
        win.play(Wait(0.5))   # пауза 0.5 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала из значений по умолчанию создаётся белый квадрат (длина стороны `Square` по умолчанию — **2**), затем `Square.set_default(side_length=1.0, color=YELLOW)` меняет умолчания конструирования `Square`, и созданный сразу после этого квадрат оказывается маленьким жёлтым. Вызов `Square.set_default()` без аргументов одним махом восстанавливает исходные значения по умолчанию, и третий квадрат снова становится большим белым. Три квадрата выстраиваются в ряд и плавно появляются, а консоль печатает длины сторон `2.0 1.0 2.0` — уже созданные объекты не затрагиваются, новые умолчания используют только объекты, созданные после.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set_default.mp4" controls width="560"></video>

> Примечание:
>
> - `set_default` — это **глобальное изменение на уровне класса**, и оно продолжает влиять на весь последующий код; не забудьте восстановить значения с помощью `set_default()` или вручную передать старые значения обратно.
> - На существующие объекты это не влияет; чтобы массово изменить существующие объекты, используйте метод экземпляра, например `set` или `set_color`.
> - Длина стороны `Square` по умолчанию — 2, а не 1; не рассчитывайте раскладку на предполагаемый размер.

### reset_points / generate_points / init_colors

```python
def reset_points() -> Self
def generate_points() -> Self
def init_colors(propagate_colors: bool = True) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `propagate_colors` | `bool` | `True` | только для `init_colors`: передавать ли цвет вниз по семейству |

> **Возвращает**: все возвращают `self`. Это три хука, вызываемые по порядку внутри конструктора: очистить `points` → сгенерировать форму → инициализировать стиль из `color`. **Их нужно переопределять только при написании пользовательского подкласса `Mobject`**; обычные скрипты никогда их не вызывают.

#### Пример: пользовательский подкласс и три хука

Пользовательский `WideCircle` переопределяет `generate_points`, чтобы растянуть окружность в широкий эллипс; обычную окружность для сравнения вручную проводят через «очистить → сгенерировать заново → перекрасить», наблюдая, как она исчезает и появляется в начале координат.

```python
from real_time_manim import Scene, VGroup, Circle, \
    GREEN, BLUE, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class WideCircle(Circle):   # пользовательский подкласс: изменить форму в хуке конструирования
    def generate_points(self):   # конструктор вызывает это для генерации формы
        super().generate_points()   # сначала сгенерировать форму "Circle" по умолчанию
        self.stretch(1.6, 0)   # затем растянуть её горизонтально в "широкий эллипс"


class HooksDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        wc = WideCircle(radius=0.9, color=GREEN)   # пользовательский подкласс: растягивается после генерации
        c = Circle(radius=0.9, color=BLUE)   # обычная окружность для сравнения
        duo = VGroup(wc, c)   # две окружности как одна группа
        duo.arrange(DOWN, buff=0.6)   # расположить их вертикально
        self.add(duo)   # добавить их в сцену
        win.play(FadeIn(duo), run_time=0.5)   # плавное появление: широкий эллипс сверху
        c.reset_points()   # очистить все вершины: окружность исчезает
        win.play(Wait(0.5))   # пауза 0.5 с, чтобы увидеть исчезновение
        c.generate_points()   # сгенерировать форму заново: окружность по умолчанию снова появляется в начале координат
        c.init_colors()   # повторно инициализировать стиль из "color"
        win.play(Wait(0.5))   # пауза 0.5 с, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: пользовательский `WideCircle` переопределяет `generate_points`, сначала генерируя окружность по умолчанию, а затем растягивая её в 1,6 раза по горизонтали, поэтому сверху на экране широкий эллипс, а снизу простая окружность для сравнения. Затем на простой окружности по порядку вызываются три хука:

- `reset_points()` очищает вершины (окружность исчезает на месте).
- `generate_points()` заново генерирует форму.
- `init_colors()` перекрашивает её из `color`.

Окружность появляется в **начале координат** (`generate_points` генерирует форму вокруг начала координат и не помнит старое положение).

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-hooks.mp4" controls width="560"></video>

> Примечание: `generate_points` работает только там, где подкласс **действительно переопределяет** его: `Circle` / `Arc` генерируют свою форму в хуке, поэтому и переопределение, и повторный вызов работают; `Square` / `Triangle` / `Polygon` задают свои точки прямо в `__init__`, а `generate_points` базового класса — пустая операция (no-op), поэтому вызов `reset_points()`, а затем `generate_points()` у них **не** вернёт форму (проверено на 0.21). Кроме того, заново сгенерированная форма находится в начале координат, и её расположение вершин может измениться; чтобы сохранить положение и стиль, добавьте `move_to` / `init_colors` самостоятельно.

---

См. также: [Конструирование и контейнеры](01-Construction-and-Containers.md) · [Стиль и цвет](05-Style-and-Color.md)