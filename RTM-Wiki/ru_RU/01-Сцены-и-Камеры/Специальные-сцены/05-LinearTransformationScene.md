# LinearTransformationScene

Обучающая сцена с собственными сетками (серой фоновой сеткой и бирюзовой сеткой переднего плана, которая подвергается преобразованию), базисными векторами `î`/`ĵ` и системой меток; семейство методов `apply_*` используется для проигрывания анимаций матричных и функциональных преобразований; если нужно только нарисовать векторы без преобразования сетки, используйте [VectorScene](04-VectorScene.md).

В RTM проверено, что всё это работает (переключатели конструктора, четыре вида `apply_*` и автоматически переписываемые метки преобразований).

## Параметры

### class LinearTransformationScene

```python
def __init__(self, include_background_plane: bool = True, include_foreground_plane: bool = True, background_plane_kwargs: dict[str, Any] | None = None, foreground_plane_kwargs: dict[str, Any] | None = None, show_coordinates: bool = False, show_basis_vectors: bool = True, basis_vector_stroke_width: float = 6, i_hat_color: ParsableManimColor = X_COLOR, j_hat_color: ParsableManimColor = Y_COLOR, leave_ghost_vectors: bool = False, **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `include_background_plane` | `bool` | `True` | добавлять ли серую фоновую сетку; если отключить только этот параметр, **сетка в кадре** всё равно останется (у плоскости переднего плана есть собственная), и чтобы полностью её убрать, нужно отключить и следующий параметр (пример 1, третий фрагмент) |
| `include_foreground_plane` | `bool` | `True` | добавлять ли бирюзовую сетку переднего плана, которая подвергается преобразованию; если отключить, `self.plane` будет `None`, и `apply_*` будет преобразовывать только базисные векторы |
| `background_plane_kwargs` | `dict \| None` | `None` (встроенный стиль серых тонких линий) | переопределить параметры фоновой `NumberPlane`; обычно оставляют пустым |
| `foreground_plane_kwargs` | `dict \| None` | `None` (встроенные `x/y_range=±frame_width`, `faded_line_ratio=1`) | переопределить параметры передней `NumberPlane`; обычно оставляют пустым |
| `show_coordinates` | `bool` | `False` | фоновая сетка показывает числа делений; **принимает** `True` (пример 1, второй фрагмент) |
| `show_basis_vectors` | `bool` | `True` | показывать ли `î`/`ĵ`; **принимает** `False`, чтобы скрыть базисные векторы |
| `basis_vector_stroke_width` | `float` | `6` | толщина обводки базисных векторов, тот же параметр, что в [VectorScene](04-VectorScene.md) |
| `i_hat_color` | `ParsableManimColor` | `X_COLOR` (`GREEN_C`) | цвет `î`; **принимает** любой цвет |
| `j_hat_color` | `ParsableManimColor` | `Y_COLOR` (`RED_C`) | цвет `ĵ`; **принимает** любой цвет |
| `leave_ghost_vectors` | `bool` | `False` | сохранять «призрак» старого положения базисных векторов после преобразования; **принимает** `True` (пример 1, четвёртый фрагмент) |
| `**kwargs` | `Any` | — | передаётся в `VectorScene.__init__` → `Scene.__init__` (см. [Основы сцены](../Сцены/01-Основы-сцены.md)) |

> **Возвращает**: ничего (создаёт экземпляр). Сетки и базисные векторы автоматически добавляются методом `setup()` при запуске сцены и готовы к использованию в `construct`.

#### Пример: изменение параметров конструктора

Четыре фрагмента, каждый меняет один шаг параметров конструктора: стандартная компоновка, `show_coordinates=True`, обе плоскости отключены (остаются только базисные векторы) и `leave_ghost_vectors=True` (с одним сдвигом, чтобы увидеть «призрак»).

```python
from real_time_manim import LinearTransformationScene, Text, \
    Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorBase(LinearTransformationScene):
    KW = {}            # подклассы заполняют параметры конструктора, передаваемые в LinearTransformationScene.__init__
    LABEL = ""         # подклассы заполняют текст заголовка этого фрагмента
    NOTE = ""          #subclasses fill in what to look at
    TRANSFORM = False  # подклассы со значением True проигрывают один сдвиг в конце

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # передаёт ключи из "KW" в LinearTransformationScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # apply_* вызывает self.play внутри, поэтому сначала подключите его к окну
        cap = Text(self.LABEL, font_size=26, color=YELLOW)   # верхний заголовок показывает текущие параметры конструктора
        cap.to_edge(UP)   # переместить заголовок в верхнюю часть кадра
        cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
        cap.set_z_index(10, family=True)
        self.add(cap)   # добавить его в сцену (setup автоматически добавляет сетки и базисные векторы)
        if self.NOTE:
            note = Text(self.NOTE, font_size=22, color=GREY_B).next_to(cap, DOWN, buff=0.25)   #second line: what this option changes
            note.add_background_rectangle(color="#000000", opacity=1.0, buff=0.1)
            note.set_z_index(10, family=True)
            self.add(note)
        win.play(Wait(2.1))   #hold 2.1s to see the default stage
        if self.TRANSFORM:
            self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # один горизонтальный сдвиг: только тогда виден переключатель «призрака»
            win.play(Wait(1.6))   # пауза 0,1.6 с, чтобы увидеть «призрак»
        win.close()   # закрыть окно RTM








```

Что делает этот код: базовый класс собирает параметры конструктора в словарь `KW` и передаёт их в `LinearTransformationScene.__init__`, а четыре подкласса меняют по одному шагу.

- Первый ничего не передаёт, показывая стандартную компоновку (серая фоновая сетка + бирюзовая сетка переднего плана + зелёный `î`/красный `ĵ`)
- Второй — `show_coordinates=True`, и на фоновой сетке появляются числа делений
- Третий отключает обе плоскости, оставляя в кадре только два базисных вектора (самый резкий контраст)
- Четвёртый — `leave_ghost_vectors=True`: после одного горизонтального сдвига в конце базисные векторы оставляют «призрак» на старом месте

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-ctor.mp4" controls width="560"></video>

> Примечание: **если отключить только фоновую плоскость, сетка в кадре всё равно останется** (у бирюзовой плоскости переднего плана есть собственные линии сетки), и чтобы полностью её убрать, нужно отключить оба параметра — поэтому и существует третий фрагмент. «Призрак» относится только к **базисным векторам** (сетка призрака не оставляет), и он появляется только когда «происходит преобразование», поэтому статичная настройка ничего не показывает. Числа `show_coordinates` рисуются на фоновой плоскости, поэтому при её отключении они, естественно, тоже исчезают.

### apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose

Четыре точки входа для линейных преобразований; все они воздействуют на сетку переднего плана, базисные векторы и `moving_vectors` (включая единичный квадрат):

- `apply_matrix` применяет матрицу M
- `apply_inverse` применяет обратную матрицу M (отменяет преобразование)
- `apply_transposed_matrix` принимает M и фактически применяет её транспонированную версию
- `apply_inverse_transpose` применяет обратную к транспонированной

```python
def apply_matrix(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_transposed_matrix(self, transposed_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse_transpose(self, t_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list \| tuple` | — | матрица 2×2 (можно списком); **принимает** любую обратимую матрицу; `apply_inverse` требует, чтобы матрица была обратимой (для вырожденной матрицы возникает исключение) |
| `transposed_matrix` / `t_matrix` | `np.ndarray \| list \| tuple` | — | то же, что выше; вы передаёте исходную матрицу «до транспонирования» — фактически применяется её транспонированная версия (в примере передача `[[1,1],[0,1]]` на самом деле даёт вертикальный сдвиг) |
| `**kwargs` | `Any` | — | передаётся в `self.play`: `run_time` (в примере используется `1.2`), `path_arc` и т. д. `path_arc` передаётся через **распространение на уровне play** (именно так написан `apply_transposed_matrix` в manim); до 2026-10-17 `win.play()` в RTM передавал только `run_time`/`rate_func` и проглатывал его, теперь это исправлено (сеттер `Transform.path_arc` пересобирает `path_func`) |

> **Возвращает**: ничего (внутри проигрывает анимацию через `self.play`, поэтому в RTM нужно сначала задать `self.play = win.play`).

#### Пример: изменение семейства apply

Одна матрица сдвига проходит четыре шага: применение (горизонтальный сдвиг) → обратная матрица для отмены → транспонирование (становится вертикальным сдвигом) → обратная к транспонированной для отмены. Четыре проигрывания подряд, и направление изменения сетки видно невооружённым глазом.

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # мгновенно заменить текст верхней подписи, не тратя время анимации
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ApplyDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # каждый apply_* вызывает self.play внутри, поэтому сначала подключите его к окну
        cap = Text("", font_size=26, color=YELLOW)   # текст верхней подписи (содержимое заменяется позже)
        cap.to_edge(UP)   # переместить заголовок в верхнюю часть кадра
        self.add(cap)   # добавить его в сцену

        say(cap, "apply_matrix([[1, 1], [0, 1]])")
        self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # горизонтальный сдвиг: вся сетка наклоняется вверх и вправо
        win.play(Wait(1.0))   # пауза 0,7.0 с

        say(cap, "apply_inverse([[1, 1], [0, 1]])")
        self.apply_inverse([[1, 1], [0, 1]], run_time=2.0)   # обратить M и применить её, отменяя предыдущий шаг
        win.play(Wait(1.0))   # пауза 0,7.0 с

        say(cap, "apply_transposed_matrix([[1, 1], [0, 1]])")
        self.apply_transposed_matrix([[1, 1], [0, 1]], run_time=2.0)   # передать M, применить её транспонированную версию (вертикальный сдвиг)
        win.play(Wait(1.0))   # пауза 0,7.0 с

        say(cap, "apply_inverse_transpose([[1, 1], [0, 1]])")
        self.apply_inverse_transpose([[1, 1], [0, 1]], run_time=2.0)   # применить обратную к транспонированной, вернув исходную сетку
        win.play(Wait(1.6))   # пауза 0,1.6 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: он проходит полный цикл с одной матрицей `[[1, 1], [0, 1]]`.

- (1) `apply_matrix` сдвигает сетку горизонтально (наклоняет направление x)
- (2) `apply_inverse` возвращает её к ортогональной сетке
- (3) `apply_transposed_matrix` применяет транспонированную версию, превращая сетку в вертикальный сдвиг (заметно отличается от (1))
- (4) `apply_inverse_transpose` применяет обратную к транспонированной и снова возвращает исходную сетку

«Направление действия» четырёх методов можно сравнить друг за другом на одном экране.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-apply.mp4" controls width="560"></video>

> Примечание: параметры `apply_transposed_matrix` / `apply_inverse_transpose` — это **исходная матрица** (метод транспонирует её внутри), поэтому не передавайте уже транспонированную матрицу. `apply_inverse` для вырожденной матрицы (определитель 0) сразу выбрасывает `LinAlgError`. `run_time` передаётся в `self.play` и может быть передан всем четырём методам.

### apply_nonlinear_transformation / apply_function

Две точки входа для нелинейных преобразований: первый сначала разбивает сетку переднего плана (`prepare_for_nonlinear_transform`), а затем применяет функцию (плавные линии там, где она искривляется), второй применяет функцию по точкам (хорошо подходит для простого растяжения).

```python
def apply_nonlinear_transformation(self, function: Callable[[np.ndarray], np.ndarray], **kwargs: Any) -> None:
def apply_function(self, function: MappingFunction, added_anims: list[Animation] = [], **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | функция преобразования точки: принимает `[x, y, z]` и **должна возвращать три компоненты** `np.array([x', y', z'])` (не отбрасывайте `p[2]`); **принимает** любую поточечную функцию |
| `added_anims` | `list[Animation]` | `[]` | только `apply_function`: другие анимации, проигрываемые одновременно с преобразованием |
| `**kwargs` | `Any` | — | передаётся в `self.play`: `run_time` (в примере используется `1.6`) и т. д. |

> **Возвращает**: ничего (внутри проигрывает анимацию через `self.play`).

#### Пример: изменение нелинейных преобразований

Две поточечные функции, проигрываемые подряд: `swirl` (чем дальше от начала координат, тем сильнее поворот) и `squash` (вертикальное сплющивание с помощью `tanh`, которое сохраняет ограниченность).

```python
import math
import numpy as np

from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # мгновенно заменить текст верхней подписи, не тратя время анимации
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class NonlinearDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # каждый apply_* вызывает self.play внутри, поэтому сначала подключите его к окну
        cap = Text("", font_size=26, color=YELLOW)   # текст верхней подписи (содержимое заменяется позже)
        cap.to_edge(UP)   # переместить заголовок в верхнюю часть кадра
        self.add(cap)   # добавить его в сцену
        self.add_unit_square(animate=False)   # добавить единичный квадрат, чтобы изгиб был заметнее

        def swirl(p):   # поворот в зависимости от расстояния до начала координат: чем дальше, тем сильнее поворот
            x, y = p[0], p[1]
            a = 0.5 * math.hypot(x, y)   # поворот на 0,5 радиана на каждую единицу радиуса
            c, s = math.cos(a), math.sin(a)
            return np.array([x * c - y * s, x * s + y * c, p[2]])

        def squash(p):   # вертикальное сплющивание: чем дальше от оси x, тем сильнее сжатие
            return np.array([p[0], 3.0 * math.tanh(p[1] / 3.0), p[2]])   # tanh сохраняет ограниченность

        say(cap, "apply_nonlinear_transformation(swirl)")
        self.apply_nonlinear_transformation(swirl, run_time=2.5)   # сначала разбить плоскость, затем применить функцию
        win.play(Wait(1.2))   # пауза 0,6 с

        say(cap, "apply_function(squash)")
        self.apply_function(squash, run_time=2.5)   # применить функцию напрямую к каждой точке
        win.play(Wait(1.6))   # пауза 0,1.6 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала он выводит на экран единичный квадрат для ориентира, затем (1) `apply_nonlinear_transformation(swirl)` — каждая точка поворачивается на `0.5 × радиус` радиан вокруг начала координат, поэтому вся сетка закручивается в вихрь, а квадрат искривляется — его края становятся изогнутыми; (2) `apply_function(squash)` — координата y проходит через `3·tanh(y/3)`, поэтому чем дальше от оси x, тем сильнее сжатие (дальние линии сетки сбиваются в плотные полосы, а центр остаётся как был), и квадрат сплющивается по бокам.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-nonlinear.mp4" controls width="560"></video>

> Примечание: сигнатура функции — `p -> np.array([x', y', z'])`, и возвращаемое значение **должно иметь три компоненты** (`p[2]` — это z-компонента; просто скопируйте её), возврат двух компонент вызывает ошибку формы.
>
> `apply_nonlinear_transformation` сначала разбивает сетку (более плавные линии, более ресурсоёмкие кадры), а `apply_function` идёт по точкам (хорошо для мягких преобразований вроде `squash`). Оба одновременно воздействуют на сетку переднего плана, базисные векторы, единичный квадрат и `moving_vectors`.

### add_title / get_unit_square / add_unit_square

```python
def add_title(self, title: str | MathTex | Tex, scale_factor: float = 1.5, animate: bool = False) -> Self:
def get_unit_square(self, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, opacity: float = 0.3, stroke_width: float = 3) -> Rectangle:
def add_unit_square(self, animate: bool = False, **kwargs: Any) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `title` | `str \| MathTex \| Tex` | — | содержимое заголовка; `str` проходит через вёрстку `Tex`, автоматически получает фоновую полосу и присоединяется к слою переднего плана |
| `scale_factor` | `float` | `1.5` | масштаб только для заголовка-`str` (игнорируется, если это уже `Mobject`); заголовок фиксируется через `to_edge(UP)` у **верхнего края кадра** и перекрывает верхний контент (поэтому в примере 4 текст подписи размещён внизу) |
| `animate` | `bool` | `False` | при `True` внутри проигрывается `Write` (в RTM сначала задайте `self.play = win.play`) |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | только `get_unit_square`: цвет квадрата |
| `opacity` | `float` | `0.3` | только `get_unit_square`: непрозрачность заливки |
| `stroke_width` | `float` | `3` | только `get_unit_square`: толщина обводки |
| `**kwargs` | `Any` | — | только `add_unit_square`: передаётся в анимацию (`run_time` и т. д.) |

> **Возвращает**: `add_title` / `add_unit_square` возвращают `Self` (уже добавлены в сцену и зарегистрированы как преобразуемые); `get_unit_square` только создаёт `Rectangle`.

### add_vector / write_vector_coordinates / add_transformable_label

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = False, **kwargs: Any) -> Arrow:
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def add_transformable_label(self, vector: Vector, label: MathTex | str, transformation_name: str | MathTex = "L", new_label: str | MathTex | None = None, **kwargs: Any) -> MathTex:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | список координат (например, `[2, 1]`) или готовый `Arrow`; регистрируется в `moving_vectors`, чтобы `apply_*` преобразовывал его вместе с остальными |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | только `add_vector`: цвет вектора |
| `animate` | `bool` | `False` | только `add_vector`: в отличие от `VectorScene`, **по умолчанию анимация не проигрывается**; передайте `True` для появления через `GrowArrow` (пример 4) |
| `label` | `MathTex \| str` | — | только `add_transformable_label`: метка, автоматически переписываемая при преобразовании (`w` в примере) |
| `transformation_name` | `str \| MathTex` | `"L"` | только `add_transformable_label`: префикс после переписывания, `w` → `L(w)` |
| `new_label` | `str \| MathTex \| None` | `None` (автоматически строит `L(...)`) | только `add_transformable_label`: полностью настраиваемая переписанная метка |
| `label_scale_factor` | `float` | `0.8` | только `add_transformable_label`: масштаб метки |
| `**kwargs` | `Any` | — | передаётся в `Arrow` / анимацию / создание метки |

> **Возвращает**: `add_vector` возвращает `Arrow`; `write_vector_coordinates` возвращает `Matrix` (столбцовую матрицу, также добавляемую в слой переднего плана); `add_transformable_label` возвращает `MathTex`.

#### Пример: изменение композиции

Перечисленные методы выстраиваются в один полноценный «урок линейной алгебры»: заголовок → единичный квадрат → вектор → матрица координат → переписываемая метка → поворот на 90°, всё связано вместе.

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, DOWN, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # мгновенно заменить текст верхней подписи, не тратя время анимации
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

def say_low(cap, text):   # только для ComposeDemo: разместить подпись внизу, чтобы освободить место для add_title сверху
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(DOWN))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ComposeDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # add_title / add_unit_square / add_vector вызывают self.play внутри, поэтому сначала подключите его к окну
        cap = Text("", font_size=26, color=YELLOW)   # разместить подпись внизу, чтобы освободить место для заголовка сверху
        cap.to_edge(DOWN)   # переместить заголовок в нижнюю часть кадра
        self.add(cap)   # добавить его в сцену

        say_low(cap, "add_title('Linear Transformation', animate=True)")
        self.add_title("Linear Transformation",   # большой верхний заголовок (автоматически получает фоновую полосу и присоединяется к слою переднего плана)
                       scale_factor=0.9, animate=True)   # при animate=True внутри проигрывается Write
        self.title.background_rectangle.set_fill(opacity=1.0)
        win.play(Wait(1.3))   # пауза 0,7 с

        say_low(cap, "add_unit_square(animate=True)")
        self.add_unit_square(animate=True)   # нарисовать единичный квадрат (DrawBorderThenFill)
        win.play(Wait(1.0))   # пауза 0,7.0 с

        say_low(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # добавить вектор и зарегистрировать его в moving_vectors
        win.play(Wait(1.2))   # пауза 0,6 с

        say_low(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # записать координаты в виде столбцовой матрицы
        win.play(Wait(1.2))   # пауза 0,6 с

        say_low(cap, "add_transformable_label(v, 'w', ...)")
        self.add_transformable_label(v, "w",   # метка, автоматически переписываемая при преобразовании
                                     transformation_name="L",
                                     label_scale_factor=0.8)
        win.play(Wait(1.2))   # пауза 0,6 с

        say_low(cap, "apply_matrix([[0, -1], [1, 0]])  rotate 90°")
        self.apply_matrix([[0, -1], [1, 0]], run_time=2.3)   # поворот на 90°: квадрат становится вертикальным, метка переписывается с учётом матрицы
        win.play(Wait(1.6))   # пауза 0,1.6 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: весь фрагмент демонстрирует, «как связывается один набор обучающих элементов».

- (1) `add_title(..., animate=True)` проигрывает `Write` для большого заголовка вверху (фоновая полоса создаётся автоматически)
- (2) `add_unit_square(animate=True)` рисует единичный квадрат
- (3) `add_vector([2, 1], animate=True)` выращивает жёлтый вектор с помощью `GrowArrow` и регистрирует его в `moving_vectors`
- (4) `write_vector_coordinates(v)` записывает рядом столбцовую матрицу `★[2, 1]`
- (5) `add_transformable_label(v, "w", ...)` добавляет метку, которая переписывается при преобразовании
- (6) `apply_matrix` поворачивает на 90° — квадрат становится вертикальным, вектор указывает вверх и влево, метка `w` переписывается в `L(w)`, а матрица координат остаётся на месте (слой переднего плана не участвует в преобразовании)

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-compose.mp4" controls width="560"></video>

> Примечание: `add_title` фиксируется у **верхнего края кадра**, поэтому в этом примере текст подписи размещён внизу (`say_low`) — освобождайте место для заголовка так же и в собственных сценах.
>
> В `LinearTransformationScene` у `add_vector` **по умолчанию `animate=False`** (противоположно `True` в `VectorScene`), поэтому для анимации появления передайте его явно.
>
> Переписывание метки происходит во время проигрывания `apply_*` (в конце видео `w` → `L(w)`); столбцовая матрица находится на слое переднего плана и **не перемещается вместе с преобразованием**, и это сделано намеренно (значения координат относятся к состоянию до преобразования).

---

См. также: [VectorScene](04-VectorScene.md), [ThreeDScene](02-ThreeDScene-3D-сцена.md), [Основы сцены](../Сцены/01-Основы-сцены.md)
