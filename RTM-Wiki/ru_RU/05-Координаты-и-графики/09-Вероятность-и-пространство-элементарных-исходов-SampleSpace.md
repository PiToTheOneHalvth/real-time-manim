# Вероятность и пространство элементарных исходов SampleSpace

RTM использует универсальный резервный рендерер векторов (проверено реальным рендером 2026-10-11; резервный вариант рисует корректно). На практике в разделе 9 справочника есть только одна запись — `SampleSpace` (другие вероятностные mobject, такие как `Tree` и `Bayes`, не включены).

## SampleSpace

`SampleSpace(height=3, width=3, fill_color=DARK_GREY, fill_opacity=1, stroke_width=0.5, stroke_color=LIGHT_GREY, default_label_scale_val=1)`

2D прямоугольный блок «пространство элементарных исходов» (рамка, используемая в видео по вероятности); его можно разделить горизонтально / вертикально на подблоки с помощью списка вероятностей, с фигурными скобками и текстовыми метками. Это подкласс `Rectangle`, а `sample_space[i]` индексирует i-й блок.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `height` / `width` | `float` | `3` / `3` | размер |
| `fill_color` | `ParsableManimColor` | `DARK_GREY` | цвет заливки |
| `fill_opacity` | `float` | `1` | непрозрачность |
| `stroke_width` | `float` | `0.5` | ширина обводки |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | цвет обводки |
| `default_label_scale_val` | `float` | `1` | коэффициент масштаба метки |

## Обзор методов

| Метод | Сигнатура | Частота | Назначение |
| --- | --- | --- | --- |
| `add_title` | `(title="Sample space", buff=0.25) -> None` | 🟡 | добавляет заголовок `Tex` сверху (слишком широкий автоматически сжимается до ширины блока) |
| `divide_horizontally` | `(*args, **kwargs) -> None` | 🟡 | делит горизонтально; результат сохраняется в `horizontal_parts` и добавляется к самому себе через `add` |
| `divide_vertically` | `(*args, **kwargs) -> None` | 🟡 | делит вертикально; результат сохраняется в `vertical_parts` |
| `get_horizontal_division` | `(p_list, colors=[GREEN_E, BLUE_E], vect=DOWN) -> VGroup` | ⚪ | только создаёт горизонтальные части, не добавляя их |
| `get_vertical_division` | `(p_list, colors=[MAROON_B, YELLOW], vect=RIGHT) -> VGroup` | ⚪ | только создаёт вертикальные части, не добавляя их |
| `get_division_along_dimension` | `(p_list, dim, colors, vect) -> VGroup` | ⚪ | универсальное разделение (`dim`: 0=вертикальное, 1=горизонтальное) |
| `complete_p_list` | `(p_list) -> list[float]` | ⚪ | автоматически дополняет остаток, когда сумма вероятностей меньше 1 |
| `add_label` | `(label) -> None` | ⚪ | записывает строку метки в `self.label` (не создаёт mobject) |
| `get_side_braces_and_labels` | `(labels, direction=LEFT, **kwargs) -> VGroup` | не поддерживается | добавляет скобки и метки к `horizontal_parts`. **В оригинальном manim 0.21 есть баг; вызов приводит к падению** (см. ниже) |
| `get_top_braces_and_labels` | `(labels, **kwargs) -> VGroup` | не поддерживается | то же, что выше (добавляет скобки сверху `vertical_parts`) |
| `get_bottom_braces_and_labels` | `(labels, **kwargs) -> VGroup` | не поддерживается | то же, что выше (снизу) |
| `get_subdivision_braces_and_labels` | `(parts, labels, direction, buff=0.1, min_num_quads=1) -> VGroup` | не поддерживается | универсальная версия этих трёх; именно она вызывает падение (см. ниже) |

> **Все четыре помощника «скобки + метки» выше непригодны в manim 0.21** (одинаково в обоих движках):
> `get_subdivision_braces_and_labels` передаёт `min_num_quads` в `Brace(...)`
> (`manim/mobject/graphing/probability.py:159`), но в `Brace` из 0.21 больше нет этого формального параметра,
> поэтому возникает `TypeError: Mobject.__init__() got an unexpected keyword argument 'min_num_quads'`.
> Чтобы получить метки скобок, **сделайте это самостоятельно с помощью `Brace(part, direction)` + `brace.get_text(...)`** — именно так поступают примеры на этой странице.
| `add_braces_and_labels` | `() -> None` | ⚪ | добавляет к себе уже созданные скобки и метки |

## Параметры (для разделения)

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `p_list` | `float \| Iterable[float]` | обязательный | доля каждого блока (автоматически дополняет `1-sum`, когда сумма < 1) |
| `colors` | `Sequence[ParsableManimColor]` | см. таблицу методов | цветовая схема (применяется `color_gradient`) |
| `vect` | `Vector3D` | см. таблицу методов | направление разделения/меток |
| `labels` | `list[str \| VMobject]` | обязательный | метка каждого блока |
| `buff` | `float` | `0.1` | отступ скобки |
| `min_num_quads` | `int` | `1` | количество сегментов подразделения скобки |

## Пример 1: `divide_vertically` + метки скобок

`divide_vertically(p_list, colors, vect)` разделяет блок вертикально на несколько частей по списку вероятностей; результат сохраняется в `poly.vertical_parts` и добавляется к самому себе через `add`; `poly[i]` также напрямую индексирует i-й блок. В примере блок делится на три части 0.37 / 0.13 / 0.50, затем к первой и последней частям прикрепляются `Brace` + метка значения.

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class VerticalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать manim-окно с именем "self" к RTM-окну с именем "win"
        title = Text("09-SampleSpace", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=0.5)   #вывести заголовок

        poly = SampleSpace(width=2, height=2, stroke_width=5, fill_opacity=0.1)   #блок пространства элементарных исходов
        poly.divide_vertically(   #"divide_vertically": разделить вертикально по списку вероятностей
            p_list=np.array([0.37, 0.13, 0.5]),   #параметр "p_list": доля каждого блока (автоматически дополняет остаток, когда сумма меньше 1)
            colors=[BLACK, WHITE, GRAY],   #параметр "colors": цветовая схема (градиент применяется автоматически)
            vect=RIGHT)   #параметр "vect": направление разделения
        poly.add_title("Sample space")   #"add_title": заголовок над блоком
        win.play(Create(poly), run_time=0.8)   #нарисовать блок и разделённые части
        win.play(Wait(0.5))   #подождать 0.5 с

        b0 = Brace(poly.vertical_parts[0], LEFT)   #прикрепить скобку слева от блока 0
        t0 = b0.get_text("0.37")   #"get_text": метка рядом со скобкой
        b2 = Brace(poly.vertical_parts[2], RIGHT)   #прикрепить скобку справа от крайнего правого блока
        t2 = b2.get_text("0.50")
        win.play(FadeIn(b0), FadeIn(t0), run_time=0.4)   #две метки появляются одна за другой
        win.play(FadeIn(b2), FadeIn(t2), run_time=0.4)
        win.play(Wait(0.6))   #подождать 0.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код:

- `divide_vertically` делит ширину согласно соотношениям в `p_list`; в `colors` всего 3 элемента → по одному цвету на блок (при более чем 3 блоках интерполирует через `color_gradient`).
- `add_title` пишет заголовок над блоком с помощью `Tex` (слишком широкий автоматически сжимается до ширины блока).
- Скобки — стандартные `Brace`, прикреплённые слева / справа от `vertical_parts[i]`, а `get_text` даёт строку метки рядом с ними.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-basic.mp4" controls width="560"></video>

> Примечание:
>
> - `add_title` внутри использует `Tex(title)`, поэтому **не помещайте `_` в заголовок** (нижний индекс в математическом режиме, вызывает `Missing $ inserted`); чтобы получить подчёркивание, экранируйте его или используйте `Text`.
> - Пока сумма `p_list` ≤1, `complete_p_list` автоматически добавляет недостающее в последний блок.

## Пример 2: `divide_horizontally` + автодополнение недостающего

`divide_horizontally` — горизонтальная версия той же логики; результат сохраняется в `grid.horizontal_parts`. В примере заданы только `[0.4, 0.25]`; оставшиеся 0.35 автоматически добавляются как третий блок.

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HorizontalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать manim-окно с именем "self" к RTM-окну с именем "win"
        title = Text("09-divide_horizontally", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=0.5)   #вывести заголовок

        grid = SampleSpace(height=2.5, width=3, fill_opacity=0.6)   #более плоский блок пространства элементарных исходов
        grid.divide_horizontally(   #"divide_horizontally": разделить горизонтально по списку вероятностей
            p_list=[0.4, 0.25],   #только два блока = 0.65; оставшиеся 0.35 добавляются как третий блок через complete_p_list
            colors=[GREEN_E, BLUE_E],
            vect=DOWN)   #параметр "vect": направление разделения
        grid.add_title("horizontal division")   #заголовок указывает метод разделения (не помещайте `_` в Tex)
        win.play(Create(grid), run_time=0.8)   #нарисовать три блока
        win.play(Wait(0.5))   #подождать 0.5 с

        labels = ["0.40", "0.25", "0.35"]
        braces = [Brace(grid.horizontal_parts[i], LEFT) for i in range(3)]   #по одной скобке слева от каждой строки
        texts = [braces[i].get_text(labels[i]) for i in range(3)]
        win.play(*[FadeIn(b) for b in braces], run_time=0.4)   #три скобки появляются вместе
        win.play(*[FadeIn(t) for t in texts], run_time=0.4)   #три метки появляются вместе
        win.play(Wait(0.6))   #подождать 0.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: после горизонтального разделения `horizontal_parts` располагаются сверху вниз; `colors=[GREEN_E, BLUE_E]` задаёт только два цвета → три блока окрашиваются градиентом. `complete_p_list` добавляет недостающую до 1 часть в конец, поэтому метка третьего блока — автоматически вычисленное `0.35`.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-horizontal.mp4" controls width="560"></video>

> Примечание:
>
> - `horizontal_parts[i]` — это **mobject подблока**, поэтому к нему можно напрямую применить `Brace` / окрашивание / анимацию.
> - `parts.braces` и `parts.labels` записываются только при использовании тех четырёх помощников (сломаны в 0.21).

См. также: [Столбчатая диаграмма BarChart](08-Столбчатая-диаграмма-BarChart.md) · [Контейнеры и группировка](../04-Фигуры-и-текст/06-Контейнеры-VGroup-и-группировка.md) · [Булевы операции](../04-Фигуры-и-текст/05-Булевы-операции.md)
