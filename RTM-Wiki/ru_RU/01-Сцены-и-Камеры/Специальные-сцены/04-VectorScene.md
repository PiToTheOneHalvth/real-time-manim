# VectorScene

Линейно-алгебраическая обучающая сцена для рисования векторов, записи координат и подписей базисных векторов на плоскости с числовой прямой; для воспроизведения преобразования сетки см. [LinearTransformationScene](05-LinearTransformationScene.md). В тестировании RTM каждый метод с воспроизводимой анимацией работает.

Сначала одно общее предварительное условие: плоскость, возвращаемая `add_plane()`, **не** прикрепляется автоматически к `self.plane`, тогда как `get_vector` / `add_vector` должны читать `self.plane`.

Поэтому после каждого `add_plane` в примерах сразу идёт `self.plane = plane`, чтобы прикрепить её вручную, и в вашем собственном коде следует делать то же самое.

## Параметры

### class VectorScene

```python
def __init__(self, basis_vector_stroke_width: float = 6.0, **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `basis_vector_stroke_width` | `float` | `6.0` | толщина обводки базисных векторов (`i_hat` / `j_hat`, создаваемых `get_basis_vectors`); **принимает** положительные числа, в примерах сравниваются `6.0` и `2.0`, меньшее значение — тоньше |
| `**kwargs` | `Any` | — | передаётся в `Scene.__init__` (`random_seed` и т. п., см. [Основы сцены](../Сцены/01-Основы-сцены.md)) |

> **Возвращает**: ничего (создаёт экземпляр).

### add_plane / add_axes

```python
def add_plane(self, animate: bool = False, **kwargs: Any) -> NumberPlane:
def add_axes(self, animate: bool = False, color: ParsableManimColor | Iterable[ParsableManimColor] = WHITE) -> Axes:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | при `True` воспроизводит вход сетки / осей с помощью `Create` (внутри вызывается `self.play`, поэтому под RTM сначала задайте `self.play = win.play`) |
| `color` | `ParsableManimColor \| Iterable[...]` | `WHITE` | только для `add_axes`: цвет осей, **принимает** любой цвет |
| `**kwargs` | `Any` | — | только для `add_plane`: передаётся в `NumberPlane` (например, `x_range`, `y_range`) |

> **Возвращает**: `add_plane` возвращает `NumberPlane` (не забудьте вручную выполнить `self.plane = ...`), `add_axes` возвращает `Axes`.

#### Пример: изменение параметров конструктора и `add_plane`

Одна и та же сцена запускается дважды, меняется только параметр конструктора `basis_vector_stroke_width`: сначала `Create` сетки, затем переключение на рисование осей и, наконец, вывод базисных векторов на экран, чтобы увидеть разницу в толщине обводки.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # мгновенно заменить текст верхней подписи, не тратя время анимации
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class PlaneAxesBase(VectorScene):
    STROKE = 6.0   # подклассы уменьшают его, чтобы увидеть, как базисные векторы становятся тоньше
    TAG = ""       # подклассы вписывают номер толщины обводки для заголовка

    def __init__(self, **kwargs):
        super().__init__(basis_vector_stroke_width=self.STROKE, **kwargs)   # передать "basis_vector_stroke_width" в VectorScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # add_plane / add_axes внутри вызывают self.play, поэтому сначала подключите его к окну
        cap = Text("", font_size=28, color=YELLOW)   # текст верхней подписи (содержимое заменяется позже)
        cap.to_edge(UP)   # переместить заголовок в верхнюю часть кадра
        self.add(cap)   # добавить его в сцену

        say(cap, "add_plane(animate=True)")
        plane = self.add_plane(animate=True)   # нарисовать сеточную плоскость с помощью Create
        self.plane = plane   # get_vector / add_vector обе читают self.plane, поэтому прикрепите её вручную
        win.play(Wait(1.2))   # пауза 1.2 с

        say(cap, "add_axes(animate=True, color=WHITE)")
        self.remove(plane)   # убрать сетку
        self.add_axes(animate=True, color=WHITE)   # нарисовать оси с помощью Create
        win.play(Wait(0.9))   # пауза 0.9 с

        say(cap, "get_basis_vectors() stroke=%.1f" % self.STROKE)
        self.add(self.get_basis_vectors())   # вывести i_hat / j_hat на экран с толщиной обводки из конструктора
        win.play(Wait(1.6))   # пауза 1.6 с и завершение
        win.close()   # закрыть окно RTM




```

Что делает этот код: в первом клипе (толщина обводки 6.0) используется `add_plane(animate=True)` для `Create` сетки, и она вручную прикрепляется к `self.plane`; затем после удаления сетки оси рисуются через `add_axes(animate=True, color=WHITE)`, и в конце на экран выводятся стандартные `i_hat`/`j_hat` — толщина базисных векторов задаётся параметром конструктора. Второй клип дословно такой же, только толщина обводки равна `2.0`, и два клипа склеены в одно видео для сравнения.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-plane.mp4" controls width="560"></video>

> **Примечание**: не забудьте `self.plane = plane` (`get_vector` / `add_vector` / `label_vector` все читают её). После того как `add_axes` рисует оси, пример намеренно выполняет `self.remove(plane)` перед их рисованием, чтобы два шага не накладывались в кадре. `basis_vector_stroke_width` влияет только на `get_basis_vectors()` (и на базисные векторы, автоматически выводимые на экран при запуске сцены), но не на толщину обводки осей.

### add_vector / get_vector

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = True, **kwargs: Any) -> Arrow:
def get_vector(self, numerical_vector: Vector3DLike, **kwargs: Any) -> Arrow:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | вектор: список координат `[2, 1]` или готовый объект `Arrow` |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | цвет вектора, **принимает** любой цвет |
| `animate` | `bool` | `True` | входит ли он с помощью `GrowArrow` (внутри вызывается `self.play`, поэтому под RTM сначала задайте `self.play = win.play`) |
| `numerical_vector` | `Vector3DLike` | — | только для `get_vector`: построить `Arrow` из координат |
| `**kwargs` | `Any` | — | передаётся в `Arrow` / анимацию |

> **Возвращает**: оба возвращают `Arrow`; `add_vector` добавляет его в сцену и регистрирует в `moving_vectors`, тогда как `get_vector` **только строит его и не добавляет** — когда вызывать `self.add`, решаете вы.

#### Пример: изменение `add_vector` / `get_vector`

На одной сетке: `add_vector` добавляет жёлтый вектор, который появляется автоматически, а `get_vector` строит другой вектор, который вы добавляете вручную через `self.add`.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # мгновенно заменить текст верхней подписи, не тратя время анимации
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorAddDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # add_vector внутри вызывает self.play, поэтому сначала подключите его к окну
        cap = Text("", font_size=28, color=YELLOW)   # текст верхней подписи (содержимое заменяется позже)
        cap.to_edge(UP)   # переместить заголовок в верхнюю часть кадра
        self.add(cap)   # добавить его в сцену
        plane = self.add_plane(animate=False)   # сразу вывести сетку на экран
        self.plane = plane   # get_vector / add_vector обе читают self.plane, поэтому прикрепите её вручную

        say(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        self.add_vector([2, 1], color=YELLOW, animate=True)   # построить вектор из координат, вход с помощью GrowArrow
        win.play(Wait(1.5))   # пауза 1.5 с

        say(cap, "get_vector([-2, 1]) -> self.add(arrow)")
        arrow = self.get_vector([-2, 1])   # только построить Arrow: не добавляется в сцену и не регистрируется
        self.add(arrow)   # сами решите, когда его добавить
        win.play(Wait(1.6))   # пауза 1.6 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: после вывода сетки на экран и прикрепления её к `self.plane` он сначала вызывает `add_vector([2, 1], animate=True)` — строит жёлтую стрелку из координат и выращивает её с помощью `GrowArrow`; затем `get_vector([-2, 1])` только строит объект белой стрелки, и в сцене ничего не меняется, пока вручную не вызван `self.add(arrow)`, после чего она появляется. В итоге два вектора стоят рядом в одном кадре, наглядно показывая разницу между двумя методами: «добавляет ли он, воспроизводит ли анимацию».

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-addvec.mp4" controls width="560"></video>

> **Примечание**: `animate` у `add_vector` по умолчанию равен `True` (`get_vector` вообще не воспроизводит анимацию); для варианта «сначала построить, потом вывести на экран» используйте `get_vector` + собственный `self.add`. `color` действует только при передаче координат (а не готового `Arrow`). Оба метода читают `self.plane`, поэтому не забывайте прикреплять её вручную.

### write_vector_coordinates, label_vector, get_vector_label

```python
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def label_vector(self, vector: Vector, label: ManimTextLabel | str, animate: bool = True, **kwargs: Any) -> ManimTextLabel:
def get_vector_label(self, vector: Vector, label: ManimTextLabel | str, at_tip: bool = False, direction: str = "left", rotate: bool = False, color: ParsableManimColor | None = None, label_scale_factor: float = LARGE_BUFF - 0.2) -> ManimTextLabel:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vector` | `Vector` | — | вектор, который нужно подписать / для которого нужно записать координаты (`Arrow`, уже находящийся в сцене) |
| `label` | `ManimTextLabel \| str` | — | содержимое подписи; **одиночный символ вёрстывается как буква со стрелкой** (`v` в примере), несколько символов располагаются горизонтально как обычно |
| `animate` | `bool` | `True` | только для `label_vector`: входит ли он с помощью `Write` (внутри вызывается `self.play`, поэтому под RTM сначала задайте `self.play = win.play`) |
| `at_tip` | `bool` | `False` | только для `get_vector_label`: разместить подпись на конце стрелки |
| `direction` | `str` | `"left"` | только для `get_vector_label`: с какой стороны вектора её разместить, `"left"` / `"right"` |
| `rotate` | `bool` | `False` | только для `get_vector_label`: наклонять ли её вдоль направления вектора |
| `color` | `ParsableManimColor \| None` | `None` (следует за вектором) | только для `get_vector_label`: цвет подписи |
| `label_scale_factor` | `float` | `LARGE_BUFF - 0.2` | только для `get_vector_label`: масштаб подписи, в примере используется `1.0` |
| `**kwargs` | `Any` | — | передаётся в `Matrix` / создание подписи / анимацию |

> **Возвращает**: `write_vector_coordinates` возвращает `Matrix` (столбцовую матрицу, также добавляемую на передний слой); `label_vector` / `get_vector_label` возвращают mobject подписи — первый воспроизводит анимацию и регистрирует его, второй **только строит его**, поэтому добавьте его через `self.add` сами.

#### Пример: изменение `write_vector_coordinates` / `label_vector`

Один вектор последовательно делает три вещи: записывает столбцовую матрицу `[2, 1]`, выводит подпись через `label_vector` (одиночный символ вёрстывается как буква со стрелкой) и строит ещё одну подпись на конце через `get_vector_label`, добавляя её вручную.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # мгновенно заменить текст верхней подписи, не тратя время анимации
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorLabelDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # несколько методов ниже внутри вызывают self.play, поэтому сначала подключите его к окну
        cap = Text("", font_size=28, color=YELLOW)   # текст верхней подписи (содержимое заменяется позже)
        cap.to_edge(UP)   # переместить заголовок в верхнюю часть кадра
        self.add(cap)   # добавить его в сцену
        plane = self.add_plane(animate=False)   # сразу вывести сетку на экран
        self.plane = plane   # add_vector читает self.plane, поэтому прикрепите её вручную
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # сначала нужен объект вектора

        say(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # записать столбцовую матрицу [2, 1] и зарегистрировать её на переднем слое
        win.play(Wait(1.5))   # пауза 1.5 с

        say(cap, "label_vector(v, 'v')")
        self.label_vector(v, "v")   # записать подпись рядом с вектором с помощью Write; одиночный символ вёрстывается как буква со стрелкой v
        win.play(Wait(1.5))   # пауза 1.5 с

        say(cap, "get_vector_label(v, 'w', at_tip=True, ...)")
        lab = self.get_vector_label(   # только строит подпись, не воспроизводит анимацию; здесь все параметры
            v, "w", at_tip=True, direction="right",
            rotate=False, color=GREEN, label_scale_factor=1.0)
        self.add(lab)   # добавьте её в сцену сами
        win.play(Wait(1.6))   # пауза 1.6 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала добавляется жёлтый вектор `[2, 1]`, затем по очереди выводятся три аннотации.

- (1) `write_vector_coordinates(v)` записывает столбцовую матрицу `★[2, 1]` рядом с вектором
- (2) `label_vector(v, "v")` с помощью `Write` пишет подпись рядом с вектором, причём одиночный символ `v` вёрстывается как буква со стрелкой
- (3) `get_vector_label(v, "w", at_tip=True, ...)` только строит зелёную `w` на конце стрелки, которая появляется после ручного `self.add`

Все три аннотации в итоге оказываются на одном экране.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-labels.mp4" controls width="560"></video>

> **Примечание**: `label_vector` воспроизводит анимацию (`animate=True` по умолчанию), поэтому под RTM сначала напишите `self.play = win.play`; `get_vector_label` не воспроизводит анимацию и является «строителем», поэтому не забывайте про `self.add`. Вёрстка одиночного символа `label` как буквы со стрелкой — это правило вёрстки upstream, а не проблема рендеринга.
>
> `at_tip=True` помещает подпись на конце стрелки — если рядом есть ещё и матрица, они оказываются довольно близко, поэтому для их разнесения используйте значения по умолчанию `at_tip=False` + `direction="left"`.

### get_basis_vectors / get_basis_vector_labels

```python
def get_basis_vectors(self, i_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = X_COLOR, j_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = Y_COLOR) -> VGroup:
def get_basis_vector_labels(self, **kwargs: Any) -> VGroup:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `i_hat_color` | `ParsableManimColor \| Iterable[...]` | `X_COLOR` (that is `GREEN_C`) | цвет `î`; **принимает** любой цвет, в примере подставляется стандартный `GREEN` (всего на один оттенок глубже, незаметная разница в кадре) |
| `j_hat_color` | `ParsableManimColor \| Iterable[...]` | `Y_COLOR` (that is `RED_C`) | цвет `ĵ`; в примере подставляется `RED` |
| `**kwargs` | `Any` | — | только для `get_basis_vector_labels`: передаётся в создание подписи |

> **Возвращает**: оба возвращают `VGroup` (они только строят его и не добавляют в сцену, поэтому добавьте через `self.add` сами); толщина обводки определяется параметром конструктора `basis_vector_stroke_width`.

#### Пример: изменение `get_basis_vectors`

На одном экране сначала базисные векторы + подписи в цветах по умолчанию (`X_COLOR` / `Y_COLOR`), затем они меняются на `GREEN` / `RED` для сравнения.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # мгновенно заменить текст верхней подписи, не тратя время анимации
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class BasisDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        cap = Text("", font_size=28, color=YELLOW)   # текст верхней подписи (содержимое заменяется позже)
        cap.to_edge(UP)   # переместить заголовок в верхнюю часть кадра
        self.add(cap)   # добавить его в сцену
        plane = self.add_plane(animate=False)   # сразу вывести сетку на экран
        self.plane = plane   # к векторам отношения не имеет, просто фон

        say(cap, "get_basis_vectors() default X_COLOR / Y_COLOR")
        basis = self.get_basis_vectors()   # по умолчанию: i_hat зелёный (X_COLOR), j_hat красный (Y_COLOR)
        labels = self.get_basis_vector_labels()   # подписи MathTex для i_hat / j_hat
        self.add(basis, labels)   # добавить их в сцену вместе
        win.play(Wait(1.6))   # пауза 1.6 с

        self.remove(basis, labels)   # убрать базисные векторы цвета по умолчанию
        say(cap, "get_basis_vectors(i_hat_color=GREEN, j_hat_color=RED)")
        basis2 = self.get_basis_vectors(   # подставить стандартные GREEN / RED из manim (отличаются от значений по умолчанию)
            i_hat_color=GREEN, j_hat_color=RED)
        self.add(basis2, labels)   # повторно использовать подписи, изменились только цвета
        win.play(Wait(1.6))   # пауза 1.6 с и завершение
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала вызывает `get_basis_vectors()` для `î`/`ĵ` цвета по умолчанию (`GREEN_C`/`RED_C` соответственно) и выводит их на экран вместе с подписями `MathTex` из `get_basis_vector_labels()`; через 0.9 секунды убирает их и подставляет версию с явно переданными `GREEN`/`RED` (повторно используя подписи), затем наблюдает ещё 0.9 секунды.

Два цветовых шага различаются всего на один оттенок, поэтому сравнение на глаз незаметно — для явно видимой разницы просто передайте свои цвета (например, `BLUE`/`ORANGE`).

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-basis.mp4" controls width="560"></video>

> **Примечание**: значения по умолчанию — `X_COLOR = GREEN_C` и `Y_COLOR = RED_C`, всего на один оттенок отличаются от `GREEN`/`RED`, поэтому два клипа выглядят почти одинаково — подставьте сильно контрастные цвета для очевидной разницы. Оба метода только строят и не добавляют в сцену. Подписи — это `MathTex` (рендерятся через путь преобразования Typst в RTM), а толщина обводки определяется исключительно `basis_vector_stroke_width`.

### vector_to_coords

```python
def vector_to_coords(self, vector: Vector3DLike, integer_labels: bool = True, clean_up: bool = True) -> tuple[Matrix, Line, Line]:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | — | координаты для разложения, например `[-1, 2]`, `[1.5, -1]` |
| `integer_labels` | `bool` | `True` | показывать подписи, округлённые до целых (`-1` вместо `-1.0`); **принимает** `False`, чтобы увидеть десятичные подписи |
| `clean_up` | `bool` | `True` | восстановить сцену после завершения (линии разложения и матрица автоматически исчезают) |

> **Возвращает**: тройка `(matrix, x line, y line)` (метод сам воспроизводит анимацию, поэтому под RTM сначала задайте `self.play = win.play`; этот метод не принимает `run_time`, его темп фиксирован — примерно 6 секунд на вызов).

#### Пример: изменение `vector_to_coords`

Одна сцена разлагает дважды подряд: целочисленный вектор `[-1, 2]` (`integer_labels=True`) и десятичный вектор `[1.5, -1]` (`integer_labels=False`).

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # мгновенно заменить текст верхней подписи, не тратя время анимации
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class CoordsDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   # vector_to_coords внутри вызывает self.play, поэтому сначала подключите его к окну
        cap = Text("", font_size=28, color=YELLOW)   # текст верхней подписи (содержимое заменяется позже)
        cap.to_edge(UP)   # переместить заголовок в верхнюю часть кадра
        self.add(cap)   # добавить его в сцену
        plane = self.add_plane(animate=False)   # сразу вывести сетку на экран
        self.plane = plane   # к векторам отношения не имеет, просто фон
        say(cap, "vector_to_coords(Vector([-1, 2]), integer_labels=True)")
        arrow = Vector([-1, 2], stroke_width=3,
                       max_tip_length_to_length_ratio=0.15)   #build a thin arrow: the default head is too wide at an angle
        self.vector_to_coords(arrow, integer_labels=True, clean_up=True)   #vector -> coords decomposition; restores state when done
        win.play(Wait(1.0))   #hold 1.7s


        say(cap, "vector_to_coords([1.5, -1], integer_labels=False)")
        arrow2 = Vector([1.5, -1], stroke_width=3,
                        max_tip_length_to_length_ratio=0.15)
        self.vector_to_coords(arrow2, integer_labels=False, clean_up=True)   #non-integers show decimal labels
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # закрыть окно RTM
```

Что делает этот код: в первый раз он раскладывает `[-1, 2]` — вырастает белый вектор, затем рисуются зелёная линия x-компоненты (с подписью `-1`) и красная линия y-компоненты (с подписью `2`), после чего записывается столбцовая матрица `[-1, 2]`, и `clean_up=True` позволяет всему этому автоматически исчезнуть.

Во второй раз он подставляет десятичный вектор `[1.5, -1]` и отключает `integer_labels`, поэтому подписи показывают `1.5` и `-1.0` (а не округлённые `2` и `-1`). Два запуска показывают одну и ту же анимацию разложения при двух правилах подписи.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-coords.mp4" controls width="560"></video>

> **Примечание**: `vector_to_coords` последовательно воспроизводит несколько анимаций (вектор вырастает, рисуются линии и подписи компонент, затем записывается матрица-столбец) и **не имеет параметра `run_time`** (сигнатура фиксирована) — каждый вызов занимает примерно 5–6 секунд, поэтому клип, который вызывает его дважды, идёт чуть больше 10 секунд плюс финальная пауза.
>
> `clean_up=True` убирает линии разложения и матрицу в конце; передайте `False`, чтобы оставить процесс на экране.
>
> Обратное направление, `coords_to_vector` (матрица координат → вектор), имеет баг в upstream `manim` 0.21, см. следующий раздел.

### lock_in_faded_grid / coords_to_vector / show_ghost_movement

```python
def lock_in_faded_grid(self, dimness: float = 0.7, axes_dimness: float = 0.5) -> None:
def coords_to_vector(self, vector: Vector2DLike, coords_start: Point3DLike = 2 * RIGHT + 2 * UP, clean_up: bool = True) -> None:
def show_ghost_movement(self, vector: Arrow | Vector2DLike | Vector3DLike) -> None:
```

У этих трёх методов есть собственные баги в upstream `manim` 0.21, и **обычный рендеринг из командной строки падает точно так же**; это не проблема RTM, поэтому видео для них нет:

| Метод | Проблема в upstream | Статус |
| --- | --- | --- |
| `lock_in_faded_grid` | внутри вызывает `renderer.update_frame()` без аргумента `scene`, рядом в исходнике есть комментарий TODO | непригоден |
| `coords_to_vector` | `Matrix(vector)` вызывает `TypeError: 'numpy.float64' object is not iterable` | непригоден |
| `show_ghost_movement` | создание `VMobject(*Dots)` вызывает `ValueError` (в 0.20.1 было `Dot object has no attribute 'hex'`) | непригоден |

Если вам нужен только вид «выцветшей сетки», используйте вместо этого `add_plane(animate=False)`, а затем `plane.set_opacity(0.3)` или подобное; для вида «движущегося призрака» см. идею дугового пути у анимаций `apply_*` (см. [LinearTransformationScene](05-LinearTransformationScene.md)).

---

См. также: [LinearTransformationScene](05-LinearTransformationScene.md), [ThreeDScene](02-ThreeDScene-3D-сцена.md), [Основы сцены](../Сцены/01-Основы-сцены.md)
