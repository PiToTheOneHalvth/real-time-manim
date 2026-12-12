# Столбчатая диаграмма BarChart

RTM использует универсальный резервный отрисовщик векторной графики (проверено реальным рендером 2026-10-11; резервный режим рисует корректно). Столбчатые диаграммы наследуются от `Axes`, поэтому доступны `c2p`, `plot`, `get_area`, `x_axis_config` / `y_axis_config`.

## BarChart

`BarChart(values, bar_names=None, y_range=None, x_length=None, y_length=None, bar_colors=["#003f5c", "#58508d", "#bc5090", "#ff6361", "#ffa600"], bar_width=0.6, bar_fill_opacity=0.7, bar_stroke_width=3, **kwargs)`

Конструктор раскладывает столбцы, автоматически добавляет числа на ось y и подписи `bar_names` на ось x. Внутренне фиксируются `x_range=[0, len(values), 1]` и `tips=False`; для оси x по умолчанию `font_size=24` и `label_constructor=Tex`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `values` | `MutableSequence[float]` | required | значение каждого столбца, **может быть отрицательным** |
| `bar_names` | `Sequence[str] \| None` | `None` | подписи оси x; короче `values` — допустимо, **длиннее `values` приведёт к выходу за границы индексации**; подписи отрицательных столбцов автоматически размещаются над осью |
| `y_range` | `Sequence[float] \| None` | автоматически `[min(0,min(v)), max(0,max(v)), round(max(v)/y_length, 2)]` | диапазон и шаг оси y; при передаче 2-кортежа шаг заполняется автоматически |
| `x_length` | `float \| None` | `min(len(values), frame_width-2)` | длина оси x |
| `y_length` | `float \| None` | `frame_height - 4` (=4) | длина оси y |
| `bar_colors` | `Iterable[str]` | палитра из 5 цветов (см. сигнатуру) | цвет столбца; автоматически интерполирует градиент, если длина отличается от `values`; **должен быть списком** (передача `str` удалена после v0.17 и выдаёт предупреждение) |
| `bar_width` | `float` | `0.6` | ширина столбца (0~1, доля ячейки) |
| `bar_fill_opacity` | `float` | `0.7` | непрозрачность заливки |
| `bar_stroke_width` | `float` | `3` | ширина обводки столбца |
| `**kwargs` | — | — | передаются в `Axes`: `x_axis_config`, `y_axis_config`, `y_range` и т. д. |

Ключевые атрибуты: `bars` (`VGroup[Rectangle]`), `values`, `bar_names`, `bar_colors`, `x_labels`, `bar_labels`.

## BarChart.get_bar_labels

`BarChart.get_bar_labels(color=None, font_size=24, buff=0.25, label_constructor=Tex) -> VGroup`

Добавляет подпись значения над каждым столбцом (сверху для положительных столбцов, снизу для отрицательных). Метод **только возвращает значение; автоматически не добавляет** — нужно самостоятельно вызвать `self.add(...)`. Он также не записывает результат обратно в `chart.bar_labels` (этот атрибут при конструировании равен `None`); сохраните возвращаемое значение в переменной.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `color` | `ParsableManimColor \| None` | `None` (следует цвету заливки столбца) | цвет подписи |
| `font_size` | `float` | `24` | размер шрифта |
| `buff` | `float` | `0.25` | расстояние от столбца |
| `label_constructor` | `type[MathTex]` | `Tex` | класс текста (передайте `MathTex` для математического шрифта) |

## BarChart.change_bar_values

`BarChart.change_bar_values(values, update_colors=True) -> None`

**Изменяет высоты столбцов на месте** (без перестроения диаграммы); это основной метод для анимаций «роста значений» (`Transform` / `always_redraw`). Новые `values` не обязаны совпадать по длине со старыми (лишние элементы игнорируются); столбец, старая высота которого была 0, перестраивается.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `values` | `Iterable[float]` | required | новые значения столбцов |
| `update_colors` | `bool` | `True` | применять ли заново градиент `bar_colors` |

## Пример 1: конструирование + `get_bar_labels`

Конструктор раскладывает столбцы, автоматически добавляет числа на ось y и подписи `bar_names` на ось x; `get_bar_labels` дополнительно **возвращает** подписи значений над столбцами. В примере используются `values` с отрицательными числами, чтобы отрицательные столбцы автоматически направлялись вниз, а `y_range` задан только 2-кортежем, чтобы шаг заполнился автоматически.

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("08-BarChart", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=0.5)   #вывести заголовок

        chart = BarChart(values=[-4, 6, -2, 3],   #параметр "values": может быть отрицательным; отрицательные столбцы автоматически направляются вниз
                         bar_names=["one", "two", "three", "four"],   #параметр "bar_names": подписи оси x
                         y_range=[-7, 9, 2],   #параметр "y_range": 2-кортеж, шаг заполняется автоматически
                         y_length=5.5, x_length=10,   #длина обеих осей на экране
                         x_axis_config={"font_size": 24})   #передаётся в Axes: размер шрифта делений оси x
        labels = chart.get_bar_labels(color=WHITE, font_size=24)   #"get_bar_labels": подписи значений над столбцами (только возвращает; добавьте их сами)
        win.play(FadeIn(chart), run_time=0.8)   #вся система координат и столбцы проявляются
        win.play(FadeIn(labels), run_time=0.4)   #подписи значений проявляются
        win.play(Wait(0.8))   #ждать 0.8 с
        win.close()   #закрыть окно RTM
```

Что делает этот код:

- `BarChart` наследуется от `Axes`; при конструировании он превращает `values` в ряд `Rectangle` (`chart.bars`), причём отрицательные столбцы рисуются вниз; числа делений оси y и подписи `bar_names` оси x генерируются вместе (`label_constructor` по умолчанию `Tex`).
- Затем `get_bar_labels()` генерирует `VGroup` подписей значений у вершины каждого столбца (у основания для отрицательных) — метод **только возвращает и ничего не помещает на экран автоматически**; в примере явно вызывается `FadeIn(labels)`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-basic.mp4" controls width="560"></video>

> Примечание:
>
> - `bar_names` **длиннее** `values` **приведёт к выходу за границы индексации** (короче — допустимо).
> - Возвращаемое значение `get_bar_labels` не записывается обратно в `chart.bar_labels` (этот атрибут при конструировании равен `None`); сохраните его в переменной самостоятельно, прежде чем размещать на экране.

## Пример 2: `change_bar_values` изменяет высоты столбцов на месте

`change_bar_values(values)` **изменяет высоты столбцов на месте** без перестроения диаграммы; воспроизведение через `.animate` даёт плавный рост / сжатие. В примере выполняется переход от `[3, 4, 2]` к `[7, 5, 3]`, а затем к `[1, 2, 9]`.

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeValuesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("08-change_bar_values", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=0.5)   #вывести заголовок

        chart = BarChart(values=[3, 4, 2],   #начальные высоты столбцов
                         bar_names=["A", "B", "C"],
                         y_range=[0, 10, 2],
                         y_length=5, x_length=9,
                         x_axis_config={"font_size": 24})
        lab = Text("chart.animate.change_bar_values(...)", font_size=24,
                   color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   #разместить подпись под заголовком
        win.play(FadeIn(chart), FadeIn(lab), run_time=0.8)   #система координат и подпись появляются вместе
        win.play(chart.animate.change_bar_values([7, 5, 3]),   #"change_bar_values": изменить высоты столбцов на месте
                 run_time=1.0)   #плавный переход через .animate
        win.play(chart.animate.change_bar_values([1, 2, 9]),
                 run_time=1.0)   #изменить их снова
        win.play(Wait(0.6))   #ждать 0.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: `change_bar_values` сам по себе является синхронным методом, поэтому прямой вызов лишь мгновенно применяет изменения в следующем кадре. В примере он обёрнут как анимация с помощью `chart.animate.change_bar_values(...)`, так что высоты и цвета столбцов непрерывно интерполируются за 1 секунду.

Это основной приём для анимаций «роста значений»; в сочетании с `always_redraw` / `ValueTracker` он может следовать покадрово.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-changevalues.mp4" controls width="560"></video>

> Примечание:
>
> - Длина новых `values` **не обязана** совпадать со старой (лишние элементы игнорируются; столбец, старая высота которого была 0, перестраивается).
> - `update_colors=True` (по умолчанию) применяет заново градиент `bar_colors`.

См. также: [Двумерная система координат](02-Двумерная-система-координат-Axes.md) · [Преобразование координат](03-Преобразование-координат-c2p-p2c-add_coordinates.md) · [Площади и прямоугольники Римана](06-Площади-и-прямоугольники-Римана.md)
