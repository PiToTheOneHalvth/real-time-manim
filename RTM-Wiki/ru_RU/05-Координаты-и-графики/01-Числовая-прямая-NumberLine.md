# Числовая прямая NumberLine

`NumberLine` — это прямая с делениями, и она лежит в основе реализации каждой оси `Axes` / `NumberPlane` / `BarChart`. Её также можно использовать отдельно как временную шкалу или для анимации точки, движущейся вдоль числовой прямой. На этой странице описаны параметры конструктора; методы (`n2p`, `add_numbers`, `add_labels`, …) приведены в разделе [Методы числовой прямой](01b-Методы-числовой-прямой-преобразование-подписи-и-деления.md).

## Параметры

### класс NumberLine

```python
def __init__(self, x_range: Sequence[float] | None = None, length: float | None = None,
             unit_size: float = 1, include_ticks: bool = True, tick_size: float = 0.1,
             numbers_with_elongated_ticks: Iterable[float] | None = None,
             longer_tick_multiple: int = 2, exclude_origin_tick: bool = False,
             rotation: float = 0, stroke_width: float = 2.0, include_tip: bool = False,
             tip_width: float = 0.35, tip_height: float = 0.35,
             tip_shape: type[ArrowTip] | None = None, include_numbers: bool = False,
             font_size: float = 36, label_direction: Point3DLike = DOWN,
             label_constructor: type = MathTex, scaling: _ScaleBase = LinearBase(),
             line_to_number_buff: float = 0.25, decimal_number_config: dict | None = None,
             numbers_to_exclude: Iterable[float] | None = None,
             numbers_to_include: Iterable[float] | None = None, **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]`; в кортеже из двух элементов `step=1` подставляется автоматически; `step` задаёт плотность делений / числовых подписей |
| `length` | `float \| None` | `None` | общая длина числовой прямой (в единицах Manim); если задана, переопределяет `unit_size`, который вычисляется обратно |
| `unit_size` | `float` | `1` | расстояние между соседними целочисленными делениями; действует, когда `length` не задан |
| `include_ticks` | `bool` | `True` | рисовать ли отметки делений |
| `tick_size` | `float` | `0.1` | длина отметки деления |
| `numbers_with_elongated_ticks` | `Iterable[float] \| None` | `None` | значения, деления для которых нужно удлинить, например `[-2, 4]` |
| `longer_tick_multiple` | `int` | `2` | во сколько раз удлинённое деление длиннее обычного |
| `exclude_origin_tick` | `bool` | `False` | убрать ли деление в точке 0 (в линейных осях `Axes` по умолчанию установлено `True`) |
| `rotation` | `float` | `0` | угол поворота всей числовой прямой (в радианах) |
| `stroke_width` | `float` | `2.0` | ширина обводки |
| `include_tip` | `bool` | `False` | добавлять ли стрелку на конце |
| `tip_width` | `float` | `0.35` | ширина стрелки |
| `tip_height` | `float` | `0.35` | высота стрелки |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | класс наконечника стрелки (например, `StealthTip`); `None` использует наконечник по умолчанию |
| `include_numbers` | `bool` | `False` | показывать ли числовые подписи в направлении `label_direction` |
| `font_size` | `float` | `36` | размер шрифта чисел / подписей |
| `label_direction` | `Point3DLike` | `DOWN` | направление подписей относительно числовой прямой |
| `label_constructor` | `type` | `MathTex` | класс текста подписи (`MathTex`/`Tex`/`Text`…) |
| `scaling` | `_ScaleBase` | `LinearBase()` | режим масштабирования делений; передайте `LogBase()` для логарифмической прямой (см. [Деления и масштабирование](10-Деления-и-масштабирование.md)) |
| `line_to_number_buff` | `float` | `0.25` | расстояние между подписями и числовой прямой |
| `decimal_number_config` | `dict \| None` | автоматически | передаётся в `DecimalNumber`; по умолчанию число десятичных знаков выводится из `step` |
| `numbers_to_exclude` | `Iterable[float] \| None` | `None` | не подписывать эти значения |
| `numbers_to_include` | `Iterable[float] \| None` | `None` | подписывать только эти значения (при передаче автоматически добавляются числа, `include_numbers=True` не требуется) |
| `**kwargs` | — | — | передаются в `Line` (`color`, `stroke_opacity`, …) |

> **Возвращает**: экземпляр `NumberLine` (`VMobject`). Часто используемые атрибуты после создания: `numbers` (группа чисел), `labels`, `ticks`, `x_range`/`x_min`/`x_max`/`x_step`, `unit_size`, `scaling`.

> Если `x_range` содержит и положительные, и отрицательные значения, деления отсчитываются от 0, и деление в `min`/`max` **не обязательно** присутствует (это зависит от `step`).

#### Пример: базовая конструкция с `x_range`/`length`/`include_tip`/`include_numbers`

Четыре самых используемых параметра сразу: диапазон данных `[-4,4]`, общая длина `8`, со стрелкой и с числами; красная точка движется вдоль оси с помощью `n2p`.

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberLineBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01-NumberLine", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        line = NumberLine(x_range=[-4, 4, 1], length=8,   # параметр "x_range": диапазон данных и шаг; "length": общая длина 8
                         include_numbers=True, include_tip=True)   # параметры "include_numbers"/"include_tip": числовые подписи + стрелка на конце
        dot = Dot(line.n2p(2), color=RED)   # использовать "n2p", чтобы превратить значение 2 в точку сцены (см. 01b)
        lab = Text("x_range=[-4,4,1]  length=8  tip+numbers",
                   font_size=26, color=GREY_B).next_to(line, DOWN, buff=0.6)   # подпись с описанием параметра
        win.play(Create(line), run_time=1.5)   # нарисовать всю числовую прямую (деления, числа, стрелка)
        win.play(FadeIn(dot), FadeIn(lab), run_time=0.9)   # красная точка и подпись появляются с плавным проявлением
        win.play(dot.animate.move_to(line.n2p(-3)), run_time=1.7)   # переместить красную точку вдоль оси к значению -3
        win.play(dot.animate.move_to(line.n2p(3.5)), run_time=1.7)   # затем к значению 3.5 (она может остановиться между делениями)
        win.play(Wait(1.6))   # подождать 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала рисует числовую прямую от -4 до 4 длиной 8 единиц Manim. `x_range` задаёт диапазон данных и шаг делений, `length` задаёт длину на экране, и вместе они фиксируют масштаб; `include_numbers=True` автоматически размещает числа под осью, а `include_tip=True` добавляет стрелку на правом конце.

Затем красная точка попадает на значение 2 с помощью `n2p(2)` и поочерёдно перемещается к -3 и 3.5 — `n2p` это преобразователь «значение → точка сцены».

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-basic.mp4" controls width="560"></video>

> Примечание:
>
> - После задания `length` не стоит беспокоиться о `unit_size`; он вычисляется обратно и переопределяется.
> - Стрелка рисуется за `x_max`, поэтому не размещайте красную точку / подпись ровно на `x_max`, иначе они перекроют стрелку.
> - Числа на числовой прямой по умолчанию используют `MathTex`: **при установленном дополнении `real-time-manim[typst]` (и если `RTM_TYPST=0` не задан) они компилируются бэкендом Typst, иначе используется настоящий LaTeX**; для обычного текстового вида передайте `label_constructor=Text`.

### UnitInterval

```python
def __init__(self, unit_size: float = 10, numbers_with_elongated_ticks: list[float] | None = None,
             decimal_number_config: dict | None = None, **kwargs: Any) -> None:
```

Числовая прямая, специализированная для интервала `[0, 1]`; это подкласс `NumberLine`, и он имеет все его методы. Шаг по умолчанию — 0.1 с одним десятичным знаком, а деления в точках 0 и 1 удлинены — строительный блок для вероятностных интервалов и байесовских диаграмм.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `unit_size` | `float` | `10` | длина единицы (длиннее, чем у обычной числовой прямой, заполняет кадр) |
| `numbers_with_elongated_ticks` | `list[float] \| None` | `[0, 1]` | позиции удлинённых делений |
| `decimal_number_config` | `dict \| None` | `{"num_decimal_places": 1}` | формат чисел |
| `**kwargs` | — | — | передаются в `NumberLine` (`x_range` и т. п. также передаются и переопределяются) |

> **Возвращает**: экземпляр `UnitInterval`.

#### Пример: внешний вид `UnitInterval` по умолчанию

Значения по умолчанию работают сразу: 0~1 заполняет 10 единиц, шаг делений 0.1, подписи с одним десятичным знаком и удлинённые деления на обоих концах.

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UnitIntervalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01-UnitInterval", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        line = UnitInterval(unit_size=10)   # параметр "unit_size": 0~1 заполняет 10 единиц Manim
        line.add_numbers()   # шаг 0.1 автоматически даёт подписи с одним десятичным знаком, а деления 0/1 удлинены
        lab = Text("UnitInterval(unit_size=10)", font_size=28,
                   color=GREY_B).next_to(line, DOWN, buff=0.6)   # подпись с описанием параметра
        win.play(Create(line), run_time=1.5)   # нарисовать числовую прямую для [0,1]
        win.play(FadeIn(lab), run_time=0.9)   # подпись появляется с плавным проявлением
        win.play(Wait(1.6))   # подождать 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: `UnitInterval(unit_size=10)` рисует числовую прямую, предназначенную для [0,1], а `add_numbers()` размещает число с одним десятичным знаком под каждым делением 0.1, при этом деления в точках 0 и 1 по умолчанию удлинены вдвое. По сравнению с ручной записью `NumberLine(x_range=[0,1,0.1], ...)` здесь по умолчанию настроена пара «удлинённые концевые деления + десятичные подписи».

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-unitinterval.mp4" controls width="560"></video>

> Примечание:
>
> - `x_range` у `UnitInterval` всё ещё можно переопределить через `**kwargs`, но после переопределения это уже не «единичный интервал», и тогда лучше использовать `NumberLine` напрямую.
> - Числа на оси используют `MathTex` (**при установленном дополнении `real-time-manim[typst]` и если `RTM_TYPST=0` не задан, они компилируются бэкендом Typst, иначе используется настоящий LaTeX**); небольшое отличие от буквенных форм LaTeX в CE — это нормально.

---

См. также: [Методы числовой прямой](01b-Методы-числовой-прямой-преобразование-подписи-и-деления.md) · [Двумерная система координат](02-Двумерная-система-координат-Axes.md) · [Деления и масштабирование](10-Деления-и-масштабирование.md)
