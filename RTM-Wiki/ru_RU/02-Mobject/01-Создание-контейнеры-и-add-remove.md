# Создание, контейнеры и add/remove

`Mobject` — базовый класс каждого видимого объекта. Эта страница охватывает параметры его конструктора, контейнер `Group`, а также добавление, удаление и доступ к дочерним объектам по индексу — четыре точки входа, которых не избежать ни одному анимационному скрипту.

## Параметры

### class Mobject

```python
def __init__(self, color: ParsableManimColor | list[ParsableManimColor] = WHITE,
             name: str | None = None, dim: int = 3,
             target: Mobject | None = None, z_index: float = 0) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `color` | строка цвета / `ManimColor` / список цветов | `WHITE` | цвет объекта. **Принимает**: `"red"`, `"#ff0000"`, `RED`, `ManimColor("#83c167")`; также принимает список цветов (некоторые подклассы раскрашивают каждого потомка из списка). Подклассы используют его в `init_colors()` для настройки обводки и заливки |
| `name` | `str \| None` | `None` | имя объекта. **Принимает** любую строку; по умолчанию равно имени класса (например, `Square`); влияет только на отладочный вывод вроде `repr`, так что меняйте свободно |
| `dim` | `int` | `3` | размерность координат вершин. **Не меняйте**: на практике работает только `3`; любое другое значение приводит к несоответствию размерности массива точек. Чисто внутренний параметр пользовательских подклассов |
| `target` | `Mobject \| None` | `None` | слот кэша `.target`. **Не задавайте вручную**: он заполняется `generate_target()` (см. [06-Копирование-порождение-и-состояние](06-Копирование-порождение-и-состояние.md)); принудительная установка значения легко конфликтует с `MoveToTarget` |
| `z_index` | `float` | `0` | порядок отрисовки. **Принимает** любое число, большее лежит выше; не связано с порядком `add` (только при равных `z_index` вступает в силу порядок добавления) |

> **Возвращает**: ничего (создаёт экземпляр). Эти 5 параметров передаются через `**kwargs` без изменений каждым подклассом (`Square`, `Text`, `Circle`, …), поэтому вы можете указывать их в конструкторе **любого** подкласса.

#### Пример: изменение `color` / `name` / `z_index`

Два одинаковых квадрата, смещённых так, чтобы перекрываться: тот, что добавлен в сцену позже, — синий, но у красного больше `z_index=2`, поэтому в области перекрытия красный всегда лежит поверх синего — вот что делает `z_index`. `name` не меняет кадр, только имя объекта в выводе консоли. `dim` / `target` — внутренние параметры; пример просто выводит их текущие значения для наглядности.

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
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        front = Square(color=RED, side_length=2.4, fill_opacity=0.8, name="hero", z_index=2)   # name "hero", layer 2
        back = Square(color=BLUE, side_length=2.4, fill_opacity=0.8)   # everything else default: name taken from the class, z_index=0
        back.shift(RIGHT * 1.2)   # offset it right a little so the two squares overlap
        self.add(front, back)   # "front" added before "back", but the higher layer still shows on top
        print("color =", back.color, "| name =", back.name, "| dim =", back.dim)   # color, name, vertex-coordinate dimension
        print("target =", front.target, "| z_index =", front.z_index, back.z_index)   # the target cache is empty by default
        win.play(FadeIn(front), FadeIn(back), run_time=1.2)   # fade in both squares together
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Что делает этот код: сначала открывает окно RTM и привязывает к нему сцену, затем создаёт два одинаковых квадрата — красный называется `hero` со слоем 2, синий ничего не передаёт и берёт все значения по умолчанию. Синий смещён на 1.2 вправо, чтобы они перекрывались, затем оба добавляются в сцену: «сначала красный, потом синий».

Консоль выводит фактические значения параметров конструктора `color` / `name` / `dim` / `target` / `z_index`. На кадре видно, что хотя синий был добавлен в сцену позже, он **не** закрывает красный в области перекрытия — потому что больший `z_index` рендерится сверху.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-ctor.mp4" controls width="560"></video>

> Примечание:
>
> - У `Square` по умолчанию есть только обводка и нет заливки; пример явно передаёт `fill_opacity=0.8`, иначе оба квадрата были бы полыми и нельзя было бы понять, какой закрывает какой в области перекрытия.
> - `z_index` переходит к порядку добавления только при равенстве, так что «позже добавленный `add` сверху» — просто совпадение из-за того, что `z_index` по умолчанию у всех равен 0.
> - Не присваивайте `target` вручную; это территория `generate_target()`.

### class Group

```python
def Group(*mobjects: Mobject, **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*mobjects` | любой `Mobject` | — | объекты для помещения в группу; **принимает любой тип** (включая не чисто геометрические, такие как `Text`, `ImageMobject`) |
| `**kwargs` | `Any` | — | передаются в `Mobject.__init__`, поэтому 5 параметров из [предыдущего раздела](#class-mobject) (например, `color=`, `z_index=`) работают и здесь |

> **Возвращает**: новый `Group`, без собственных методов (он по-прежнему использует набор методов `Mobject`). Отличие от `VGroup`: `VGroup` принимает только векторные объекты (подклассы `VMobject`) и для всего остального возбуждает `TypeError`, а `Group` принимает всё. Повторное добавление одного и того же объекта в группу игнорируется (для двух копий сначала вызовите `.copy()`).

#### Пример: `Group` со смешиванием разных типов

Квадрат, текст и точка — три объекта разных типов — помещаются в один `Group`, затем размещаются и появляются как единый объект; пример также показывает, что повторное добавление игнорируется, а `VGroup` отвергает не векторные объекты.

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
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        sq = Square(color=BLUE, side_length=1.2)   # square
        label = Text("G", font_size=48, color=YELLOW)   # text: a different class from the square
        dot = Dot(color=GREEN, radius=0.35)   # dot: yet another type
        g = Group(sq, label, dot, z_index=1)   # "Group" accepts any type; "z_index" forwards to Mobject
        g.arrange(RIGHT, buff=0.6)   # line the three children up in a row
        self.add(g)   # add the whole group to the scene
        print("len(g) =", len(g), "| type =", [type(m).__name__ for m in g])   # all three children are there
        g.add(sq)   # add the same object again: ignored, only one copy kept
        print("len(g) after duplicate add =", len(g))   # still 3
        try:
            VGroup(Mobject())   # "VGroup" accepts only vector objects
        except TypeError as exc:   # a bare "Mobject" has no vector data
            print("VGroup rejects non-vector objects ->", exc)
        win.play(FadeIn(g), run_time=1.2)   # fade in the whole group
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Что делает этот код: помещает квадрат, текст `G` и точку — три объекта разных типов — в один `Group`, выстраивает их в ряд с помощью `arrange`, затем добавляет всю группу в сцену и проявляет её как единое целое. Консоль выводит, что группа содержит 3 потомка, и тип каждого. Затем квадрат `add`ится ещё раз — группа по-прежнему содержит только 3, дубликат игнорируется. Наконец, из «голого» `Mobject` строится `VGroup`, что возбуждает `TypeError`, доказывая, что `VGroup` принимает только векторные объекты.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-group.mp4" controls width="560"></video>

> Примечание: методы размещения вроде `Group.arrange` используют ограничивающий прямоугольник каждого потомка, так что смешивать текст и геометрические объекты допустимо; но срез `Group` (`g[1:3]`) тоже возвращает `Group`, никогда не `VGroup`. Для векторных операций вроде `set_fill` над всей группой удобнее `VGroup`.

### add / remove / add_to_back / insert

```python
def add(*mobjects: Mobject) -> Self
def remove(*mobjects: Mobject) -> Self
def add_to_back(*mobjects: Mobject) -> Self
def insert(index: int, mobject: Mobject) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | объекты для добавления/удаления (`add` / `remove` / `add_to_back`); `add` игнорирует дубликаты и печатает предупреждение, `remove` молча игнорирует отсутствующие объекты |
| `index` | `int` | — | позиция для `insert`; отрицательные индексы следуют правилам списков Python |
| `mobject` | `Mobject` | — | объект для вставки посредством `insert` |

> **Возвращает**: все возвращают `self` для цепочек. **Порядок рендеринга = порядок списка `submobjects`**: голова списка рисуется первой (снизу), хвост последним (покрывает).
>
> - `add` добавляет в хвост (сверху).
> - `add_to_back` добавляет в голову (снизу).
> - `insert` задаёт позицию точно.
>
> Когда родитель уже в сцене, добавленные потомки появляются автоматически.

#### Пример: `add` / `remove` / `add_to_back` / `insert`

Красный квадрат и синий диск многократно меняют порядок слоёв: добавленный в хвост покрывает квадрат, `remove` убирает его, оставляя только квадрат, `add_to_back` добавляет в голову, и он уходит под квадрат, а `insert(1, ...)` возвращает его в хвост.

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
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        box = Square(color=RED, side_length=2.6, fill_opacity=0.8)   # red square (with fill)
        disc = Circle(color=BLUE, radius=1.25, fill_opacity=0.8)   # blue disc (with fill)
        g = Group(box)   # put the square into a "Group" first
        g.add(disc)   # add: the disc appends to the tail, showing above the square
        self.add(g)   # add the whole group to the scene
        win.play(FadeIn(g), run_time=1.0)   # fade in: the disc covers the square's center
        g.remove(disc)   # remove: the disc leaves the group, only the square is left on screen
        win.play(Wait(0.9))   # pause 1.6s to see the result
        g.add_to_back(disc)   # add_to_back: the disc prepends to the head, showing below the square
        win.play(Wait(0.9))   # pause 1.6s to see the result
        g.remove(disc)   # take it off first: insert does not de-duplicate, an existing object gains a second reference
        g.insert(1, disc)   # insert: insert by index at the tail, the disc covers the square again
        win.play(Wait(1.6))   # pause 1.6s to see the result
        win.close()   # close the RTM window
```

Что делает этот код: красный квадрат и синий диск помещаются в `Group`, а несколько изменений порядка списка показывают, как меняется укладка слоёв.

- `add` добавляет диск в хвост, он покрывает квадрат.
- `remove` убирает его, на экране остаётся только квадрат.
- `add_to_back` добавляет его в голову, так что он уходит под квадрат (его центр закрыт красным квадратом).
- Наконец, сначала `remove`, а затем `insert(1, disc)` вставляет его по индексу в хвост, и диск снова поверх квадрата.

Первые два `Wait` дают паузу по 0.9 секунды каждый, а последний — 1.6 секунды, просто чтобы вы увидели результат каждого шага.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-add_remove.mp4" controls width="560"></video>

> Примечание:
>
> - Эти методы срабатывают **мгновенно**, без анимации перехода; чтобы придать «добавлению» процесс, используйте анимационный класс вроде `FadeIn` / `Write`.
> - `remove` лишь разрывает связь родитель-потомок; сам объект по-прежнему существует и может быть в любой момент `add`ен в другое место.
> - Повторное `add` одного и того же объекта игнорируется, но `insert` **не** выполняет дедупликацию — объект, уже присутствующий в списке, получает вторую ссылку, поэтому для перемещения сначала `remove`, затем `insert`.

### Индексация, срезы и итерация

```python
def __getitem__(value: int | slice) -> Mobject | Group
def __iter__() -> Iterator[Mobject]
def __len__() -> int
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `value` | `int` / `slice` | — | индекс потомка или срез; отрицательные индексы следуют правилам списков Python |

> **Возвращает**: индекс `int` возвращает потомка `Mobject`, `slice` возвращает новую группу **того же типа** (срез `VGroup` всё равно даёт `VGroup`), `len()` возвращает число потомков, а цикл `for` выдаёт прямых потомков по порядку. В основе лежит `split()` («self + прямые потомки»), и он не разворачивает более глубокие уровни автоматически.

#### Пример: `mob[i]` / `mob[a:b]` / итерация

Пять квадратов выстроены в ряд: индекс вытаскивает 3-й и поднимает его вверх, срез берёт два средних и перекрашивает их, и наконец вся группа итерируется для вывода типов.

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
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # five colors
        g = VGroup(*[Square(color=c, side_length=0.9) for c in colors])   # put five squares into a "VGroup"
        g.arrange(RIGHT, buff=0.35)   # line them up in a row
        self.add(g)   # add the whole group to the scene
        print("len(g) =", len(g))   # child count
        print("g[0] =", type(g[0]).__name__, "| g[1:3] =", type(g[1:3]).__name__)   # a slice returns a new group of the same type
        win.play(g[2].animate.shift(UP * 1.2), run_time=1.0)   # a child pulled out by index can be animated directly
        part = g[1:3]   # slice out the two middle squares
        win.play(part.animate.set_color(ORANGE), run_time=1.0)   # recolor only these two
        print("iteration =", [type(m).__name__ for m in g])   # a for loop yields the children in order
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Что делает этот код: пять разноцветных квадратов выстраиваются в ряд и появляются на экране. Сначала выводится `len(g)` для числа потомков и `type(g[1:3])`, чтобы увидеть, возвращает ли срез новую группу того же типа. Затем `g[2]` вытаскивает 3-й квадрат по индексу и проигрывает его `animate`, перемещая вверх; далее `g[1:3]` вырезает два средних (это ссылки на потомков исходной группы, а не копии) и перекрашивает оба в оранжевый. Наконец цикл `for` итерирует всю группу и выводит типы.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-indexing.mp4" controls width="560"></video>

> Примечание: срез даёт **ссылки на потомков**, а не копии, поэтому `part.animate.set_color(...)` изменяет именно те два квадрата в исходной группе; для независимых копий используйте `.copy()`. Кроме того, срезы и итерация видят только уровень «прямых потомков» — `VGroup`, вложенный в `VGroup`, не разворачивается автоматически, и его индекс остаётся единым целым.

---

См. также: [Позиционирование](02-Позиционирование.md) · [Копирование, порождение и состояние](06-Копирование-порождение-и-состояние.md)
