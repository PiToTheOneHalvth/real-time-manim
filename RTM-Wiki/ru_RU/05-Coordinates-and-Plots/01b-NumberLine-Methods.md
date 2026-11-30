# Методы числовой прямой (преобразование, подписи и деления)

Здесь собраны все часто используемые методы `NumberLine`, кроме параметров его конструктора:

- Двустороннее преобразование значения ⇄ точки сцены: `n2p` / `p2n`
- Добавление чисел и произвольных подписей после создания: `add_numbers` / `add_labels`
- Добавление делений и их одновременное перекрашивание: `add_ticks` / `get_tick_marks`
- Вращение относительно значения: `rotate_about_number`

## Методы

### n2p / p2n (значение ⇄ точка сцены)

```python
def number_to_point(number: float | np.ndarray) -> np.ndarray:   # псевдоним n2p
def point_to_number(point: Point3DLike) -> float:                # псевдоним p2n
```

Двустороннее преобразование «значение ↔ координата сцены» на числовой прямой и единственный правильный способ разместить любой элемент (`Dot`, `Text`, `next_to`); масштабированная числовая прямая (`LogBase`) сначала проходит через `scaling.inverse_function`. Также поддерживается форма `number_line @ value`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `number` | `float \| np.ndarray` | обязательный | значение на числовой прямой; можно передать массив, чтобы преобразовать несколько сразу |
| `point` | `Point3DLike` | обязательный | точка сцены `[x, y, z]`; также можно передать массив точек |

> **Возвращает**: `n2p` → точку сцены `np.ndarray`; `p2n` → `float` (при вводе массива возвращается `np.ndarray`).

#### Пример: двустороннее преобразование с `n2p`/`p2n`/`@`

Красная точка сначала появляется через `n2p(1.5)`, а затем движется вдоль оси; когда она прибывает, `p2n` считывает координату сцены обратно в числовой текст. Жёлтая точка демонстрирует форму `@` — `number_line @ value`.

```python
from real_time_manim import Scene, NumberLine, Dot, Text, \
    YELLOW, RED, GREEN, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class N2PP2NDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01b-n2p-p2n", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # числовая прямая с шагом пол-единицы
        line.add_numbers(x_values=[-2, 0, 2])   # подписать только -2/0/2
        lab = Text("n2p/p2n  value <-> point", font_size=28,
                   color=GREY_B).next_to(line, DOWN, buff=0.6)   # подпись с описанием метода
        win.play(Create(line), run_time=0.8)   # нарисовать числовую прямую
        win.play(FadeIn(lab), run_time=0.3)   # подпись появляется

        red = Dot(line.n2p(1.5), color=RED)   # "n2p": значение 1.5 -> точка сцены
        readout = Text("p2n=0.00", font_size=28, color=GREEN).next_to(lab, DOWN, buff=0.35)
        win.play(FadeIn(red), FadeIn(readout), run_time=0.4)   # красная точка и подпись-считыватель появляются
        win.play(red.animate.move_to(line.n2p(-1.5)), run_time=1.0)   # переместить красную точку к значению -1.5
        point = red.get_center()   # взять текущую координату сцены красной точки
        readout.become(Text("p2n=%.2f" % line.p2n(point),   # "p2n": точка сцены -> значение, считанное обратно как текст
                            font_size=28, color=GREEN).next_to(lab, DOWN, buff=0.35))
        win.play(Wait(0.6))   # пауза 0.6 с, чтобы увидеть результат обратного считывания

        yel = Dot(line @ 3, color=YELLOW)   # форма "@": эквивалентна n2p(3)
        tag = Text("line @ 3", font_size=28, color=YELLOW).next_to(yel, UP, buff=0.3)
        win.play(FadeIn(yel), FadeIn(tag), run_time=0.4)   # жёлтая точка и подпись появляются
        win.play(Wait(0.6))   # подождать 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: красная точка создаётся в `n2p(1.5)` (точка сцены для значения 1.5); после её перемещения в -1.5 `p2n(red.get_center())` обратно преобразует её координату сцены в значение, и `-1.50` отображается прямо внизу экрана — эти два метода обратны друг другу. Жёлтая точка использует `line @ 3`, чтобы оказаться при значении 3, с точно таким же эффектом, как `n2p(3)`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-n2p_p2n.mp4" controls width="560"></video>

> Примечание: `number_line @ value` принимает только скалярное значение; в обратную сторону `point @ number_line` может принимать только обычный `list`/`tuple` — `np.ndarray` перехватывается numpy и интерпретируется как матричное умножение, что вызывает ошибку; для надёжности используйте `p2c`/`p2n`.

### add_numbers / add_labels

```python
def add_numbers(self, x_values: Iterable[float] | None = None, excluding: Iterable[float] | None = None,
                font_size: float | None = None, label_constructor: type | None = None,
                **kwargs) -> Self
def add_labels(self, dict_values: dict[float, str | float | VMobject], direction: Point3DLike | None = None,
               buff: float | None = None, font_size: float | None = None,
               label_constructor: type | None = None) -> Self
```

`add_numbers` размещает подписи `DecimalNumber` у заданных значений; при `x_values=None` используются все значения делений из `get_tick_range()`, а после создания к ним можно обратиться через `self.numbers`. `add_labels` размещает произвольные подписи в заданных позициях с помощью словаря `{value: label}` (внутри его вызывает `Axes.add_coordinates(dict)`), а группа подписей сохраняется в `self.labels`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float] \| None` | `None` | значения, которые нужно подписать; по умолчанию все деления |
| `excluding` | `Iterable[float] \| None` | `numbers_to_exclude` | значения, которые нужно исключить |
| `dict_values` | `dict[float, str \| float \| VMobject]` | обязательный | например, `{1: "Monday"}`; `str` передаётся в `label_constructor` |
| `direction` | `Point3DLike \| None` | `label_direction` | направление размещения подписей относительно числовой прямой |
| `buff` | `float \| None` | `line_to_number_buff` | расстояние до числовой прямой |
| `font_size` | `float \| None` | `font_size` | размер шрифта (у подписи должен быть атрибут `font_size`, иначе возникает `AttributeError`) |
| `label_constructor` | `type \| None` | `label_constructor` числовой прямой | класс, используемый для рендеринга подписей `str` |
| `**kwargs` | — | — | `add_numbers` передаёт их в `get_number_mobject` (например, `num_decimal_places`) |

> **Возвращает**: `Self` (поддерживает цепочки).

#### Пример: `add_numbers` с явными значениями + произвольный `add_labels`

На той же числовой прямой с шагом пол-единицы: `add_numbers([-2,0,2], num_decimal_places=1)` подписывает только три значения с одним знаком после запятой, а `add_labels({0:"start", 3:"end"}, direction=UP)` размещает две текстовые подписи над осью.

```python
from real_time_manim import Scene, NumberLine, Text, \
    YELLOW, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddNumbersLabelsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01b-add_numbers-labels", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # числовая прямая с шагом пол-единицы
        line.add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)   # "add_numbers": подписать только заданные значения, сохраняя один знак после запятой
        line.add_labels({0: "start", 3: "end"}, direction=UP, font_size=28)   # "add_labels": заменить значения произвольными текстовыми подписями
        lab = Text("add_numbers([-2,0,2]) + add_labels({0:start,3:end})",
                   font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # подпись с описанием метода
        win.play(Create(line), run_time=0.8)   # нарисовать числовую прямую
        win.play(FadeIn(lab), run_time=0.4)   # подпись появляется
        win.play(Wait(0.6))   # подождать 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: на числовой прямой есть деления каждые 0.5, но `add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)` размещает числа только при -2.0, 0.0 и 2.0. Позиции чисел не обязаны взаимно однозначно соответствовать делениям; `num_decimal_places` передаётся генератору чисел через `**kwargs`.

Затем `add_labels({0: "start", 3: "end"}, direction=UP)` размещает два пользовательских текста **над** осью, причём ключи словаря определяют позицию, а значения являются именно отображаемым содержимым.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-addnumbers.mp4" controls width="560"></video>

> Примечание:
>
> - `add_labels` по умолчанию рендерит значения `str` с помощью `MathTex` (математический курсив); для прямого начертания передайте объект `Text` в качестве значения или измените на `label_constructor=Text`.
> - `font_size` требует, чтобы у объекта подписи был одноимённый атрибут; у `Text`/`MathTex`/`DecimalNumber` он есть, а у чистого `VMobject` его нет, и возникает `AttributeError`.

### Деления и вращение: get_tick_range / add_ticks / get_tick_marks / rotate_about_number / get_unit_size

```python
def get_tick_range(self) -> np.ndarray                  # вычислить массив значений делений из x_range
def add_ticks(self) -> None                             # нарисовать деления из x_range
def get_tick(self, x: float, size: float | None = None) -> Line
def get_tick_marks(self) -> VGroup                      # полная группа делений
def rotate_about_number(self, number: float, angle: float, axis: Vector3D = OUT, **kwargs) -> Self
def get_unit_size(self) -> float                        # сколько единиц Manim приходится на 1 единицу значения
def get_unit_vector(self) -> Vector3D                   # направленный шаг на единицу
```

`get_tick_range()` учитывает `exclude_origin_tick` и `scaling` и лежит в основе вычислений для `include_numbers`/`add_ticks`. `get_tick(x)` создаёт одно деление, а `get_tick_marks()` возвращает всю группу делений, чтобы можно было сразу перекрасить или анимировать её целиком. `rotate_about_number` вращает всю ось вокруг точки, соответствующей значению (в `ThreeDAxes` он также используется для размещения оси z).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x` / `number` | `float` | обязательный | значение, на котором находится деление / значение в центре вращения |
| `size` | `float \| None` | `tick_size` | масштабный коэффициент одного деления (только `get_tick`) |
| `angle` | `float` | обязательный | угол вращения (в радианах) |
| `axis` | `Vector3D` | `OUT` | ось вращения |

> **Возвращает**: см. сигнатуру; `rotate_about_number` возвращает `Self` (поддерживает цепочки).

#### Пример: `add_ticks`/`get_tick_marks` для добавления и перекрашивания делений, `rotate` относительно нуля

Сначала строится числовая прямая без делений, затем `add_ticks()` добавляет их после создания, `get_tick_marks()` захватывает все деления и окрашивает их в жёлтый, после чего отображается значение `get_unit_size()` и вся ось поворачивается на 0.5 радиана относительно значения 0.

```python
from real_time_manim import Scene, NumberLine, Text, VGroup, \
    YELLOW, GREEN, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class TicksRotateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01b-ticks-rotate", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # вывести заголовок

        line = NumberLine(x_range=[-2, 2, 1], length=6, include_ticks=False)   # изначально не рисовать деления
        line.add_ticks()   # "add_ticks": добавить деления после создания из x_range
        line.get_tick_marks().set_color(YELLOW)   # "get_tick_marks": захватить все деления и сразу их перекрасить
        lab1 = Text("add_ticks() + get_tick_marks().set_color(YELLOW)",
                    font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # подпись с описанием метода
        lab2 = Text("unit_size=%.2f" % line.get_unit_size(),   # "get_unit_size": длина 1 единицы значения на экране
                    font_size=26, color=GREEN).next_to(lab1, DOWN, buff=0.3)
        win.play(Create(line), run_time=0.8)   # нарисовать числовую прямую (включая добавленные жёлтые деления)
        win.play(FadeIn(VGroup(lab1, lab2)), run_time=0.4)   # две строки подписей появляются
        win.play(Wait(0.4))   # пауза, чтобы рассмотреть цвет делений
        win.play(line.animate(run_time=1.0).rotate(0.5, about_point=line.n2p(0)))   # повернуть всю ось вокруг точки для значения 0
        win.play(Wait(0.6))   # подождать 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: `include_ticks=False` создаёт ось без делений, `add_ticks()` затем добавляет деления обратно из `x_range`, а `get_tick_marks()` захватывает их все сразу и окрашивает в жёлтый (`get_tick(2.0)` также может создать или изменить одно деление). Внизу экрана отображается `get_unit_size()` — здесь `length=6` на диапазоне 4, то есть ровно 1.5 единицы Manim на единицу значения. Наконец, `rotate(0.5, about_point=line.n2p(0))` вращает всю ось вокруг точки сцены для значения 0 с тем же эффектом, что и `rotate_about_number(0, 0.5)`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-ticks.mp4" controls width="560"></video>

### Числовые mobject’ы: get_number_mobject / get_number_mobjects / get_labels (только таблица)

```python
def get_number_mobject(self, x: float, direction: Vector3D | None = None, buff: float | None = None,
                       font_size: float | None = None, label_constructor: type | None = None,
                       **number_config) -> VMobject
def get_number_mobjects(self, *numbers: float, **kwargs) -> VGroup
def get_labels(self) -> VGroup
```

Создаёт числовой mobject, уже размещённый в позиции, **не добавляя его** сразу к числовой прямой, что удобно для отдельной анимации одного числа; `get_labels()` эквивалентен `get_number_mobjects()` без аргументов.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x` | `float` | обязательный | значение, для которого создаётся подпись |
| `direction` | `Vector3D \| None` | `label_direction` | направление размещения |
| `buff` | `float \| None` | `line_to_number_buff` | расстояние до оси |
| `font_size` | `float \| None` | `font_size` | размер шрифта |
| `label_constructor` | `type \| None` | настройка числовой прямой | класс конструктора текста |
| `**number_config` | — | — | объединяется с `decimal_number_config`, например `num_decimal_places=2` |

---

См. также: [Числовая прямая NumberLine](01-NumberLine.md) · [Преобразование координат](03-Coordinate-Conversion.md) · [Деления и масштабирование](10-Ticks-and-Scaling.md)