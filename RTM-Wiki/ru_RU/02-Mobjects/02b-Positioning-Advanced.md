# Позиционирование (продвинутое)

Упорядочивание, сетки, охват и тонкая настройка координат — инструменты размещения, которые лучше работают массово, чем `next_to`. Все методы ниже возвращают `self`.

## Параметры

### align_on_border

```python
def align_on_border(direction: Vector3DLike, buff: float = 0.5) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `direction` | vector | — | направление к краю/углу, **не обязан быть единичным вектором**. **Принимает** направления краёв, такие как `UP` / `LEFT` (привязка к краю), или диагональные направления, такие как `UL` / `DR` (привязка к углу) |
| `buff` | `float` | `0.5` | отступ. Фактическое смещение вычитает `buff * direction`, поэтому неединичное направление масштабирует отступ покомпонентно |

> **Возвращает**: `self`. Выравнивает собственную критическую точку по `direction` на `sign(direction) × (frame_x_radius, frame_y_radius)` — `to_edge` / `to_corner` (см. [02-Позиционирование](02-Positioning.md)) — две обёртки над ним.

#### Пример: привязка `align_on_border` к краю и углу

Красный квадрат привязывается к верхнему краю, а синий — к правому нижнему углу, оба с отступом 0.4.

```python
from real_time_manim import Scene, Square, \
    RED, BLUE, UP, DR, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        a = Square(color=RED, side_length=0.9)   # квадрат на верхней границе
        b = Square(color=BLUE, side_length=0.9)   # квадрат в правом нижнем углу
        a.align_on_border(UP, buff=0.4)   # критическая точка привязывается к верхней границе, отступ 0.4
        b.align_on_border(DR, buff=0.4)   # критическая точка привязывается к правому нижнему углу
        self.add(a, b)   # добавить их в сцену
        win.play(FadeIn(a), FadeIn(b), run_time=0.6)   # плавное появление обоих квадратов
        win.play(Wait(0.4))   # пауза 0.4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: два квадрата одинакового размера каждый привязывается к своему месту — `direction=UP` красного квадрата перемещает середину его верхнего края на 0.4 внутрь верхней границы кадра; `direction=DR` синего квадрата привязывает его правый нижний угол к границе в правом нижнем направлении. Именно это `to_edge` / `to_corner` делают под капотом, только здесь направление задаётся сразу, а не разбивается на два метода.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-border.mp4" controls width="560"></video>

> Примечание: деталь реализации `buff * direction` означает, что неединичный вектор (например, `UP * 2`) удваивает отступ; если вы используете вектор направления только ради его знака, не забудьте нормализовать. В повседневном использовании проще сразу перейти к `to_edge` / `to_corner`.

### set_coord / set_x / set_y / set_z

```python
def set_coord(value: float, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def set_x(x: float, direction: Vector3DLike = ORIGIN) -> Self
def set_y(y: float, direction: Vector3DLike = ORIGIN) -> Self
def set_z(z: float, direction: Vector3DLike = ORIGIN) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `value` / `x` / `y` / `z` | `float` | — | целевая координата (абсолютное значение, не смещение) |
| `dim` | `int` | — | **только** `0`=x, `1`=y, `2`=z (только для `set_coord`) |
| `direction` | vector | `ORIGIN` | какая критическая точка нацеливается на эту координату: по умолчанию центр; `LEFT` означает «задать x левого края равным этому значению» |

> **Возвращает**: `self`. `set_x` / `set_y` / `set_z` — это `set_coord` с фиксированным `dim`. Меняется только одна ось, остальные остаются на месте; удобно вместе с `get_x` при написании updater'ов.

#### Пример: задание координат по осям с помощью `set_x` / `set_y` / `set_coord`

В три шага квадрат задаёт x = -3, y = 1.5, затем с помощью `set_coord` задаёт x = 2.5; наконец `direction=LEFT` учитывает только левый край, а изменение z выводится в консоль.

```python
from real_time_manim import Scene, Square, \
    BLUE, LEFT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # синий квадрат
        self.add(sq)   # добавить его в сцену
        win.play(sq.animate.set_x(-3.0), run_time=0.5)   # set_x: x задаётся равным -3, y не меняется
        win.play(sq.animate.set_y(1.5), run_time=0.5)   # set_y: y задаётся равным 1.5, x не меняется
        win.play(sq.animate.set_coord(2.5, 0), run_time=0.5)   # set_coord: dim=0, то есть x задаётся равным 2.5
        sq.set_x(0.0, direction=LEFT)   # direction=LEFT: задать x левого края равным 0 (центр остановится на 0.6)
        sq.set_z(0.5)   # set_z: изменить координату z, невидимую в 2D-кадре
        print("get_z =", sq.get_z())   # проверить, что z действительно стало 0.5
        win.play(Wait(0.5))   # пауза 0.5 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: у синего квадрата координаты «задаются» в три шага — `set_x(-3)` меняет только x, `set_y(1.5)` — только y, `set_coord(2.5, 0)` эквивалентно `set_x(2.5)`; затем `set_x(0.0, direction=LEFT)` меняет поведение так, чтобы на 0 нацеливался x **левого края**, поэтому центр квадрата останавливается на 0.6, а не на 0. Наконец `set_z(0.5)` меняет ось z — невидимую в 2D-кадре, а консоль печатает `get_z`, чтобы проверить, что это действительно сработало.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-coords.mp4" controls width="560"></video>

> Примечание: это **абсолютные координаты** (`set_x(2)` = x становится 2); не путайте их с относительным смещением `shift`. `direction` позволяет нацеливаться по краю/углу, что удобно для раскладки вроде «положить левый край на направляющую»; если ничего не передано, используется центр.

### arrange

```python
def arrange(direction: Vector3DLike = RIGHT, buff: float = 0.25,
            center: bool = True, **kwargs: Any) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `direction` | vector | `RIGHT` | направление упорядочивания. **Принимает** `RIGHT` (строка), `DOWN` (столбец) и т. д. |
| `buff` | `float` | `0.25` | промежуток между соседями |
| `center` | `bool` | `True` | нужно ли после этого переместить всю группу в начало координат; передайте `False`, чтобы сохранить позицию |
| `**kwargs` | `Any` | — | передаётся в каждый `next_to` (например, `aligned_edge=`) |

> **Возвращает**: `self`. Каждый дочерний элемент по очереди вызывается `next_to` относительно предыдущего; первый выбор для массовой раскладки.

#### Пример: `arrange` в строку и в столбец, а также `center`

Три квадрата сначала выстраиваются в центрированную строку, затем анимированно перестраиваются в столбец (интервал 0.6), и наконец `center=False` выстраивает их обратно в строку на месте.

```python
from real_time_manim import Scene, VGroup, Square, \
    RED, BLUE, GREEN, RIGHT, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrangeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        row = VGroup(*[Square(color=c, side_length=0.8) for c in (RED, BLUE, GREEN)])   # три квадрата
        row.arrange(RIGHT, buff=0.35)   # по умолчанию center=True: центрировать всю группу
        self.add(row)   # добавить её в сцену
        win.play(FadeIn(row), run_time=0.5)   # плавное появление ряда
        win.play(row.animate.arrange(DOWN, buff=0.6), run_time=0.6)   # перестроить в столбец, интервал 0.6
        win.play(row.animate.arrange(RIGHT, buff=1.0, center=False), run_time=0.6)   # center=False: не центрировать заново
        win.play(Wait(0.4))   # пауза 0.4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: три квадрата сначала выстраиваются в строку с параметрами по умолчанию (`center=True`, строка перемещается в центр кадра); затем проигрывается `arrange(DOWN, buff=0.6)`, и три квадрата сдвигаются друг к другу, превращаясь в столбец; наконец `arrange(RIGHT, buff=1.0, center=False)` выстраивает их обратно в строку — обратите внимание, что при `center=False` строка **не** центрируется заново, а расширяется на месте, оставаясь там, где был столбец.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-arrange.mp4" controls width="560"></video>

> Примечание: `arrange` всегда раскладывает элементы в **текущем** порядке дочерних элементов — чтобы зафиксировать порядок, сначала вызовите `sort` или упорядочьте их при создании (см. [11b-Разные-API](11b-Misc-APIs.md)). `**kwargs` передаётся в `next_to` каждой соседней пары, поэтому `aligned_edge=DOWN` и подобные параметры могут выровнять всю строку по нижнему краю.

### arrange_in_grid

```python
def arrange_in_grid(rows: int | None = None, cols: int | None = None,
                    buff: float | tuple[float, float] = 0.25,
                    cell_alignment: Vector3DLike = ORIGIN,
                    row_alignments: str | None = None,
                    col_alignments: str | None = None,
                    row_heights: Iterable[float | None] | None = None,
                    col_widths: Iterable[float | None] | None = None,
                    flow_order: str = "rd", **kwargs: Any) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `rows` / `cols` | `int` или `None` | `None` | количество строк / столбцов; задайте только одно, и второе будет заполнено автоматически; не задавайте ни одного — будет выведено близкое к квадратному; вызывает `ValueError`, когда `rows*cols` не может вместить всё |
| `buff` | `float` или кортеж `(row, col)` | `0.25` | интервал между ячейками; форма кортежа задаёт интервалы строк и столбцов отдельно |
| `cell_alignment` | vector | `ORIGIN` | выравнивание элемента внутри его ячейки |
| `row_alignments` | `str` или `None` | `None` | выравнивание по строкам: `"u"` верх / `"c"` центр / `"d"` низ |
| `col_alignments` | `str` или `None` | `None` | выравнивание по столбцам: `"l"` лево / `"c"` центр / `"r"` право |
| `row_heights` | iterable или `None` | `None` | высота каждой строки; `None` использует самый высокий элемент в этой строке |
| `col_widths` | iterable или `None` | `None` | ширина каждого столбца; `None` использует самый широкий элемент в этом столбце |
| `flow_order` | `str` | `"rd"` | порядок заполнения. **Принимает** `rd`/`dr`/`ld`/`dl`/`ru`/`ur`/`lu`/`ul` (r=вправо, l=влево, d=вниз, u=вверх) |

> **Возвращает**: `self`. Дочерние элементы по одному помещаются в ячейки сетки согласно «порядку заполнения»; порядок цветов — это порядок заполнения.

#### Пример: сетки `arrange_in_grid` и `flow_order`

Шесть разноцветных квадратов сначала выстраиваются в 2×3 (интервал между строками 0.4, между столбцами 0.8), затем анимированно перестраиваются в 3×2 с заполнением по столбцам — то, куда попадёт каждый цвет, определяется `flow_order`.

```python
from real_time_manim import Scene, VGroup, Square, \
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class GridDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        colors = (RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE)   # шесть цветов = порядок заполнения
        cells = VGroup(*[Square(color=c, side_length=0.7) for c in colors])   # шесть квадратов
        cells.arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))   # 2 строки 3 столбца, интервал между строками 0.4, между столбцами 0.8
        self.add(cells)   # добавить их в сцену
        win.play(FadeIn(cells), run_time=0.6)   # плавное появление сетки: красный, оранжевый, жёлтый в первой строке
        win.play(cells.animate.arrange_in_grid(rows=3, cols=2, flow_order="dr"), run_time=0.7)   # 3 строки 2 столбца, заполнение по столбцам
        win.play(Wait(0.4))   # пауза 0.4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: шесть цветных квадратов входят в группу в порядке «красный, оранжевый, жёлтый, зелёный, синий, фиолетовый»; первый `arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))` заполняет сначала строки с параметром по умолчанию `flow_order="rd"` — красный, оранжевый, жёлтый в первой строке; второй анимирует в `rows=3, cols=2, flow_order="dr"`, сначала по столбцам и вниз, поэтому красный и зелёный образуют один столбец, оранжевый и синий — другой, жёлтый и фиолетовый — третий. Чтобы проверить порядок заполнения, проще всего смотреть, куда попадает каждый цвет.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-grid.mp4" controls width="560"></video>

> Примечание:
>
> - `rows*cols` должно вмещать всех дочерних элементов, иначе сразу вызывается `ValueError`.
> - Если элементы разного размера, настройте их с помощью `row_heights` / `col_widths` или `cell_alignment`, иначе ячейки подстраиваются под самый крупный элемент.
> - Если `buff` — кортеж, это «(интервал между строками, интервал между столбцами)»; не считайте, что это `(col, row)`.

### surround / replace

```python
def surround(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False,
             buff: float = 0.25) -> Self
def replace(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | цель, которую нужно охватить / на которую нужно ориентироваться |
| `dim_to_match` | `int` | `0` | какое измерение сопоставлять: `0` ширина, `1` высота, `2` глубина |
| `stretch` | `bool` | `False` | `False` масштабирует равномерно для сопоставления; `True` растягивает ширину и высоту независимо (искажает) |
| `buff` | `float` | `0.25` | отступ охвата (только для `surround`) |

> **Возвращает**: `self`. `surround` заставляет self охватывать цель (тот же центр, размер равен целевому плюс отступ по `dim_to_match`); `replace` делает self того же размера и с тем же центром, что и цель (часто используется как подложка).

#### Пример: `surround` для рамки и `replace` для подложки

Текст сначала охватывается красной рамкой с помощью `surround`, затем синий квадрат растягивается через `replace` в полупрозрачную подложку того же размера.

```python
from real_time_manim import Scene, Rectangle, Text, \
    RED, BLUE, YELLOW
from real_time_manim.vulkan_bind import MLWindow, Wait

class SurroundReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        txt = Text("target", font_size=36, color=YELLOW)   # текст, который заключается в рамку
        self.add(txt)   # добавить его в сцену
        frame = Rectangle(color=RED)   # пустой прямоугольник
        frame.surround(txt, buff=0.25)   # surround: заключить текст по ширине, отступ 0.25
        self.add(frame)   # добавить его в сцену
        win.play(FadeIn(frame), run_time=0.5)   # плавное появление рамки
        panel = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   # маленький квадрат
        panel.replace(txt, stretch=True)   # replace: тот же центр, ширина и высота независимо растягиваются под текст
        self.add(panel)   # добавить его в сцену
        win.play(FadeIn(panel), run_time=0.5)   # плавное появление подложки
        win.play(Wait(0.4))   # пауза 0.4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: после того как жёлтый текст `target` появляется на экране, пустой красный прямоугольник `surround(txt, buff=0.25)` становится рамкой, охватывающей текст (сопоставление по ширине, по умолчанию равномерное масштабирование); затем маленький синий квадрат `replace(txt, stretch=True)` **отдельно** растягивает ширину и высоту под ограничивающий прямоугольник текста, центры совпадают, и он становится полупрозрачной подложкой позади текста. Оба метода «используют другой объект как линейку, чтобы измерить себя».

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-surround_replace.mp4" controls width="560"></video>

> Примечание:
>
> - При `stretch=False` (по умолчанию) масштабирование равномерное, поэтому `surround` широкого плоского текста даст рамку намного выше текста; для плотного прилегания используйте `stretch=True` (рамка исказится) или настройте через `dim_to_match=0` и `buff`.
> - У `replace` нет `buff`; для подложки чуть большего размера сначала вызовите `replace`, а затем `stretch_to_fit_width(width + 2*buff)`.

### put_start_and_end_on

```python
def put_start_and_end_on(start: Point3DLike, end: Point3DLike) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `start` | point | — | целевая начальная координата |
| `end` | point | — | целевая конечная координата |

> **Возвращает**: `self`. Внутри выполняется трио «масштабировать по длине + повернуть на угол между направлениями + переместить», чтобы закрепить собственные начало и конец **точно** на двух точках. Для замкнутого пути (start=end, например `Circle`) он только перемещается в `start` и выдаёт предупреждение — направления для сопоставления нет.

#### Пример: закрепление обоих концов с помощью `put_start_and_end_on`

Два конца горизонтальной линии точно закрепляются на двух красных точках (масштабирование + поворот + перемещение за один вызов).

```python
from real_time_manim import Scene, Line, Dot, \
    BLUE, RED, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class PutEndsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        line = Line(LEFT * 2, RIGHT * 2, color=BLUE)   # изначально: горизонтальная линия длиной 4
        p1 = Dot(color=RED, radius=0.1).move_to(LEFT * 3 + DOWN * 1.5)   # целевое начало
        p2 = Dot(color=RED, radius=0.1).move_to(RIGHT * 1 + UP * 2)   # целевой конец
        self.add(line, p1, p2)   # добавить их в сцену
        win.play(line.animate.put_start_and_end_on(p1.get_center(), p2.get_center()), run_time=0.7)   # масштабировать + повернуть + переместить, чтобы закрепить оба конца в двух точках
        win.play(Wait(0.4))   # пауза 0.4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: горизонтальная синяя линия длиной 4, две красные точки отмечают целевые начало и конец. `put_start_and_end_on(p1, p2)` делает три вещи за один вызов: равномерно масштабирует по «целевая длина / текущая длина», поворачивает вокруг начала в целевое направление, затем перемещает так, чтобы начало попало на p1 — когда анимация заканчивается, два конца линии лежат точно на двух красных точках.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-put_ends.mp4" controls width="560"></video>

> Примечание: порядок — «масштабировать относительно начала → повернуть относительно начала → переместить», что наиболее эффективно для **путеподобных** объектов (`Line`, `Arrow`, `Arc`); у замкнутого пути вроде `Circle` `get_start()==get_end()`, поэтому он только перемещается и печатает предупреждение `put_start_and_end_on has been called on a closed loop`; чтобы изменить размер круга, используйте `scale` / `surround`.

### shift_onto_screen / is_off_screen

```python
def shift_onto_screen(**kwargs: Any) -> Self
def is_off_screen() -> bool
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | передаётся во внутренний `to_edge` (например, `buff=`); `is_off_screen` не принимает аргументов |

> **Возвращает**: `shift_onto_screen` возвращает `self`, `is_off_screen` возвращает `bool`. Первый возвращает в кадр только **выходящие за кадр** края (уже видимые стороны не трогаются); второй равен `True`, только когда объект **полностью** за кадром — любой видимый фрагмент считается `False`.

#### Пример: возврат в кадр и проверка

Квадрат сначала уводится далеко за кадр (`is_off_screen=True`), `shift_onto_screen` возвращает его внутрь левого края, и результат проверки снова выводится.

```python
from real_time_manim import Scene, Square, \
    RED, LEFT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class OffScreenDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=RED, side_length=1.2)   # красный квадрат
        sq.shift(LEFT * 12)   # сдвинуть далеко за кадр
        print("is_off_screen =", sq.is_off_screen())   # True: полностью за кадром
        self.add(sq)   # добавить его в сцену
        win.play(sq.animate.shift_onto_screen(buff=0.5), run_time=0.7)   # вернуть в кадр, отступ 0.5
        print("is_off_screen after pulling back =", sq.is_off_screen())   # False
        win.play(Wait(0.4))   # пауза 0.4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: красный квадрат сначала отбрасывается за кадр через `shift(LEFT * 12)` (в этот момент печатается `is_off_screen = True`, и на экране ничего не видно); проигрывание `shift_onto_screen(buff=0.5)` задвигает его обратно в кадр — этот метод перемещает только выходящие за границы края, поэтому квадрат останавливается с отступом 0.5 от левого края, а не прыгает в середину; после возврата снова печатается `is_off_screen = False`.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-off_screen.mp4" controls width="560"></video>

> Примечание:
>
> - `shift_onto_screen` не гарантирует «центрирование» или «полную видимость» — он возвращает край за краем **через середины краёв**, поэтому у слишком большого объекта после возврата все четыре стороны могут оставаться за кадром.
> - `is_off_screen` также основан на четырёх краях ограничивающего прямоугольника.
> - Они тоже относятся к кадру (`config`), а не к видоискателю камеры.

### space_out_submobjects

```python
def space_out_submobjects(factor: float = 1.5, **kwargs: Any) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `factor` | `float` | `1.5` | множитель промежутков: `>1` расширяет, `<1` сжимает |
| `**kwargs` | `Any` | — | передаётся во внутренний `scale` (например, `about_point=` задаёт точку опоры для расширения) |

> **Возвращает**: `self`. Реализация — «масштабировать всю группу на `factor` + масштабировать каждого потомка на `1/factor`»: **позиции** потомков масштабируются, а их **размеры** компенсируются, поэтому меняются только промежутки, а не размер.

#### Пример: расширение и сжатие `space_out_submobjects`

Три почти соприкасающихся квадрата сначала раздвигаются в 1.8× (размер не меняется), затем снова сжимаются в 0.5×.

```python
from real_time_manim import Scene, VGroup, Square, \
    BLUE, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpaceOutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        g = VGroup(*[Square(color=BLUE, side_length=0.7) for _ in range(3)])   # три квадрата
        g.arrange(RIGHT, buff=0.05)   # почти соприкасаются
        self.add(g)   # добавить их в сцену
        win.play(g.animate.space_out_submobjects(1.8), run_time=0.6)   # factor>1: увеличиваются только промежутки, квадраты не растут
        win.play(g.animate.space_out_submobjects(0.5), run_time=0.6)   # factor<1: сжать
        win.play(Wait(0.4))   # пауза 0.4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: три синих квадрата рядом друг с другом сначала проигрывают `space_out_submobjects(1.8)` — с центром всей группы в качестве точки опоры **позиции** потомков масштабируются в 1.8×, а их **размеры** в точности компенсируются, поэтому квадраты раздвигаются, не увеличиваясь; затем `factor=0.5` сжимает их обратно. Чтобы использовать угол как точку опоры для расширения, передайте `about_point=`, и он будет передан во внутренний `scale`.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-space_out.mp4" controls width="560"></video>

> Примечание: реализация сначала масштабирует всю группу, а затем масштабирует каждого потомка обратно, поэтому **относительная раскладка** между потомками равномерно масштабируется на `factor` — при раздвигании строки также масштабируется направление столбца; кроме того, собственное масштабирование потомка компенсируется, только если оба масштабирования используют одну и ту же точку опоры, поэтому следите за результатом, если добавляете аргументы масштабирования, отличные от `about_point`.

---

См. также: [Позиционирование](02-Positioning.md) · [Масштабирование, вращение и растяжение](04-Scaling-Rotation-and-Stretching.md)