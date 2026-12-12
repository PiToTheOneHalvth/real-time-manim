# Сетки и комплексная плоскость (NumberPlane / ComplexPlane)

Наложение фоновой сетки на `Axes` даёт самую привычную «холст»-систему координат: `NumberPlane` предоставляет миллиметровку, а `ComplexPlane` — её версию для комплексных чисел (подписи по оси y несут `i`). `c2p`/`n2p`/`plot`/`add_coordinates` работают на обоих; параметры см. в [2D coordinate systems](02-Двумерная-система-координат-Axes.md).

## NumberPlane

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             background_line_style: dict | None = None, faded_line_style: dict | None = None,
             faded_line_ratio: int = 1, make_smooth_after_applying_functions: bool = True,
             **kwargs: Any) -> None:
```

По умолчанию нет ни чисел на делениях, ни наконечников стрелок; подписи осей направлены вниз-вправо; `c2p`/`plot`/`add_coordinates` наследуются из `Axes`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `x_range` / `y_range` | `Sequence[float] \| None` | `±frame_x_radius` / `±frame_y_radius`, шаг 1 | то же, что у `Axes`; по умолчанию используются **неокруглённые** радиусы кадра |
| `x_length` / `y_length` | `float \| None` | `None` | `None` ⇒ 1 единица данных = 1 единица Manim (сетка заполняет экран) |
| `background_line_style` | `dict \| None` | `{"stroke_color": BLUE_D, "stroke_width": 2, "stroke_opacity": 1}` | стиль основных линий сетки (`stroke_color`/`stroke_width`/`stroke_opacity` — все настраиваемы) |
| `faded_line_style` | `dict \| None` | основной стиль с уменьшенными вдвое числами | стиль бледных линий подразбиения |
| `faded_line_ratio` | `int` | `1` | плотность подразбиения: `2` → 4 части на ячейку, `3` → 9 частей, `0` — бледные линии не рисуются |
| `make_smooth_after_applying_functions` | `bool` | `True` | в настоящее время не оказывает эффекта, оставьте значение по умолчанию |
| `**kwargs` | — | — | передаются в `Axes` (`axis_config`, `y_axis_config`, `tips`…) |

> **Возвращает**: экземпляр `NumberPlane`. После создания `background_lines` и `faded_lines` (оба — `VGroup`) можно извлечь отдельно.

#### Пример: сетка-холст с `background_line_style` / `faded_line_ratio`

Основные линии сетки становятся полупрозрачными толстыми бирюзовыми линиями (`stroke_opacity=0.6`, `stroke_width=4`), а `faded_line_ratio=2` снова подразбивает каждую ячейку на бледные линии 2×2, так что весь экран превращается в один равномерно разбитый лист миллиметровки.

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("04-NumberPlane", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # выводим заголовок

        plane = NumberPlane(
            background_line_style={"stroke_color": TEAL, "stroke_width": 4, "stroke_opacity": 0.6},   # параметр "background_line_style": стиль основных линий сетки
            faded_line_ratio=2,   # параметр "faded_line_ratio": подразбиваем каждую ячейку на бледные линии 2x2
        )
        lab = Text("faded_line_ratio=2  (each cell -> 4)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # метка-сводка параметров
        win.play(Create(plane), run_time=1.2)   # рисуем основную сетку + бледные линии подразбиения
        win.play(FadeIn(lab), run_time=0.3)   # метка-сводка появляется с плавным проявлением
        win.play(Wait(0.6))   # ждём 0.6 с
        win.close()   # закрываем окно RTM
```

Что делает этот код: `NumberPlane()` без переданных диапазонов — это «лист миллиметровки по умолчанию, заполняющий экран»; `background_line_style` меняет только цвет/толщину/прозрачность основных линий сетки, а `faded_line_ratio` управляет плотностью подразбиения каждой ячейки (задайте `0`, чтобы рисовать только основные линии). `Create` рисует основную сетку и бледные линии вместе, по порядку.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-numberplane.mp4" controls width="560"></video>

> Примечание: по умолчанию у `NumberPlane` `x_length=None` (1 единица данных = 1 единица Manim), поэтому изменение `x_range` напрямую меняет плотность сетки; чтобы зафиксировать пропорции на экране, задайте `x_length`/`y_length` явно, так же как у `Axes`.

## ComplexPlane

```python
def __init__(self, **kwargs: Any) -> None:
```

`NumberPlane`, адаптированный для комплексных чисел: подписи по оси y автоматически несут `i` (`1i, 2i, -1i…`), а все параметры наследуются из `NumberPlane` (`x_range`, `y_range`, `background_line_style`…).

| Метод | Сигнатура | Описание |
| --- | --- | --- |
| `number_to_point` / `n2p` | `(number: float \| complex) -> np.ndarray` | `n2p(2 + 1j)` → точка сцены; комплексное число задаёт точку напрямую |
| `point_to_number` / `p2n` | `(point) -> complex` | точка сцены → комплексное число (обратное к `n2p`) |
| `get_coordinate_labels` | `(*numbers, **kwargs) -> VGroup` | по умолчанию создаёт вещественные подписи на оси x и `1i, 2i…` на оси y |
| `add_coordinates` | `(*numbers, **kwargs) -> Self` | добавляет подписи координат; передайте `[2, 1j, -3, -2j]` для настройки |

#### Пример: размещение комплексного числа через `n2p` + вектор через `get_vector`

На синей комплексной плоскости: жёлтая точка ставится напрямую через `n2p(2+1j)` и снабжается подписью `MathTex`, а зелёная стрелка идёт из начала координат к `1-2i` через `get_vector([1, -2])`.

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("04-ComplexPlane", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # выводим заголовок

        cplane = ComplexPlane(
            x_range=[-3, 3, 1], y_range=[-3, 3, 1],   # параметры диапазона/шага те же, что у NumberPlane
            background_line_style={"stroke_color": BLUE_E, "stroke_width": 2},   # переключаем линии сетки на синие
        ).add_coordinates()   # подписи по оси y автоматически несут i (1i, 2i…)
        d1 = Dot(cplane.n2p(2 + 1j), color=YELLOW)   # "n2p": преобразуем комплексное число 2+i сразу в точку сцены
        label = MathTex("2+i").next_to(d1, UR, buff=0.2)   # подпись комплексного числа
        vec = cplane.get_vector([1, -2], color=GREEN)   # "get_vector": стрелка из начала координат к (1,-2)
        lab = Text("n2p(2+1j) + get_vector([1,-2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # метка-сводка методов
        win.play(Create(cplane), run_time=1.0)   # рисуем комплексную плоскость (включая подписи с i)
        win.play(FadeIn(lab), run_time=0.3)   # метка-сводка появляется с плавным проявлением
        win.play(FadeIn(d1), Write(label), run_time=0.6)   # входят жёлтая точка и подпись "2+i"
        win.play(GrowArrow(vec), run_time=0.6)   # зелёная стрелка вырастает из начала координат
        win.play(Wait(0.6))   # ждём 0.6 с
        win.close()   # закрываем окно RTM
```

Что делает этот код: `ComplexPlane` — это просто `NumberPlane` с семантикой комплексных чисел. После `add_coordinates()` подписи по оси y становятся `1i/2i`; `n2p(2+1j)` преобразует комплексное число сразу в координаты сцены для жёлтой точки; `get_vector([1, -2])` вытягивает стрелку из начала координат к `1-2i` (координаты передаются в порядке x/y).

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-complexplane.mp4" controls width="560"></video>

> Примечание:
>
> - `get_vector` принимает **последовательность чисел x/y** `[1, -2]`, а не комплексное число; для комплексного числа сначала вызовите `n2p`, а затем рисуйте стрелку вручную.
> - подписи `i` на оси y проходят через `MathTex`; шрифт зависит от движка набора RTM/CE и представляет собой обычное отличие.

## NumberPlane.get_vector (только таблица)

```python
def get_vector(self, coords: Sequence[float], **kwargs) -> Arrow
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `coords` | sequence | обязательно | координаты данных (в порядке x, y); возвращает `Arrow` из **начала координат** к этой точке (`buff=0`) |
| `**kwargs` | — | — | передаются в `Arrow` (`color`, `stroke_width`, `max_stroke_width_to_length_ratio`…) |

> **Возвращает**: `Arrow`; пример см. в разделе ComplexPlane выше (`GrowArrow` вытягивает его).

## NumberPlane.prepare_for_nonlinear_transform (только таблица)

```python
def prepare_for_nonlinear_transform(self, num_inserted_curves: int = 50) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `num_inserted_curves` | `int` | `50` | минимальное число сегментов Безье, вставляемых в каждый путь, чтобы последующие нелинейные анимации, такие как `ApplyFunction`, были плавными; вызывайте один раз перед анимацией деформации |

---

См. также: [2D coordinate systems](02-Двумерная-система-координат-Axes.md) · [Coordinate conversion](03-Преобразование-координат-c2p-p2c-add_coordinates.md) · [Polar and 3D coordinate systems](07-Полярные-и-3D-координаты.md)
