# Углы и выносные блоки (2): подписанные аннотации

Классы линий/многоугольников с подписями определены в `mobject/geometry/labeled.py` и все основаны на `Label` (трёхслойная комбинация «текст + фоновая плашка + рамка»). Для каждого класса есть один пример, и каждый пример один раз меняет каждый **настраиваемый параметр** этого класса.

> **Словари конфигурации действуют только тогда, когда подпись является строкой**: `label_config` / `box_config` / `frame_config` используются только когда `label` — это `str` (строка рендерится через `MathTex`); если вы передаёте готовый объект `Text`/`MathTex` напрямую, три словаря игнорируются и побеждает собственный стиль объекта (первый блок примера это демонстрирует).

## Параметры

### `Label`

```python
def __init__(self, label: str | ManimTextLabel, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | required | содержимое подписи; **строка** рендерится через `MathTex` (и только тогда действуют три словаря ниже), либо можно передать готовый объект напрямую |
| `label_config` | `dict \| None` | `None` | конфигурация, передаваемая подписи (действует только для строк; по умолчанию `color=WHITE`, `font_size=48`), например `{"color": RED, "font_size": 72}` |
| `box_config` | `dict \| None` | `None` | конфигурация, передаваемая фоновой плашке, например `{"color": TEAL, "fill_opacity": 0.8}` |
| `frame_config` | `dict \| None` | `None` | конфигурация, передаваемая рамке, например `{"color": ORANGE, "stroke_width": 6}` |

Возвращает `VGroup` (рамка + фоновая плашка + текст, три слоя), который можно целиком `.scale()` и `.move_to()`.

#### Пример: по умолчанию / каждый из трёх словарей изменён один раз / передача готового объекта

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabelDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("04b-Label", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— по умолчанию: белый текст + фоновая плашка по умолчанию ——
        l1 = Label("x")   # параметр "label": строка рендерится через MathTex
        l1.move_to([-4.2, 1.2, 0])
        cap1 = Text('Label("x")', font_size=18, color=GREY_B).next_to(l1, DOWN, buff=0.3)
        win.play(FadeIn(l1), FadeIn(cap1), run_time=0.5)

        # —— label_config: действует только для строковых подписей (цвет / размер шрифта) ——
        l2 = Label("y", label_config={"color": RED, "font_size": 72})   # параметр "label_config"
        l2.move_to([-0.6, 1.2, 0])
        cap2 = Text('label_config={"color": RED, "font_size": 72}', font_size=18, color=GREY_B).next_to(l2, DOWN, buff=0.3)
        win.play(FadeIn(l2), FadeIn(cap2), run_time=0.5)

        # —— box_config: цвет и непрозрачность фоновой плашки ——
        l3 = Label("z", box_config={"color": TEAL, "fill_opacity": 0.8})   # параметр "box_config"
        l3.move_to([3.0, 1.2, 0])
        cap3 = Text('box_config={"color": TEAL, "fill_opacity": 0.8}', font_size=18, color=GREY_B).next_to(l3, DOWN, buff=0.3)
        win.play(FadeIn(l3), FadeIn(cap3), run_time=0.5)

        # —— frame_config: цвет и толщина обводки рамки ——
        l4 = Label("w", frame_config={"color": ORANGE, "stroke_width": 6})   # параметр "frame_config"
        l4.move_to([-4.2, -1.0, 0])
        cap4 = Text('frame_config={"color": ORANGE, "stroke_width": 6}', font_size=18, color=GREY_B).next_to(l4, DOWN, buff=0.3)
        win.play(FadeIn(l4), FadeIn(cap4), run_time=0.5)

        # —— когда label не строка, *_config не читается: используем готовый mobject как подпись ——
        l5 = Label(Text("hi", color=YELLOW, font_size=40),
                   label_config={"color": RED})   # параметр "label" задан Mobject: конфигурация игнорируется
        l5.move_to([-0.6, -1.0, 0])
        cap5 = Text("Label(Text(...))  config ignored", font_size=18, color=GREY_B).next_to(l5, DOWN, buff=0.3)
        win.play(FadeIn(l5), FadeIn(cap5), run_time=0.5)
        win.play(Wait(0.4))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: LabeledLine —— подпись на линии ===========================
```

Что делает этот код: первый блок — стиль по умолчанию. Следующие три блока меняют только один словарь, и подпись под каждым говорит, какой параметр меняет этот блок:

- `label_config` (красный текст, размер 72);
- `box_config` (бирюзовая полупрозрачная подложка);
- `frame_config` (толстая оранжевая рамка).

Последний блок передаёт `Text` напрямую как подпись и всё равно задаёт `label_config={"color": RED}`, но на экране остаётся собственный маленький жёлтый текст `Text` — показывая, что словарь действует только для строковых подписей.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-label.mp4" controls width="560"></video>

> **Примечание**: чтобы изменить стиль готового `Text`/`MathTex`, задавайте его на самом объекте (`Text("hi", color=YELLOW)`) и не ожидайте, что это сделает `label_config`.

### `LabeledLine`

```python
def __init__(self, label: str | ManimTextLabel, label_position: float = 0.5, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, *args, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | required | подпись на линии (строка рендерится через `MathTex`) |
| `label_position` | `float` | `0.5` | доля положения подписи вдоль линии (0 — начало, 1 — конец); в примере по очереди сравниваются 0.2 / 0.5 / 0.8 |
| `label_config` | `dict \| None` | `None` | конфигурация подписи (действует только для строковых подписей) |
| `box_config` | `dict \| None` | `None` | конфигурация фоновой плашки |
| `frame_config` | `dict \| None` | `None` | конфигурация рамки |
| `*args` / `**kwargs` | — | — | **`start`/`end` должны быть записаны как именованные аргументы** (`LabeledLine("3cm", start=..., end=...)`): первые 5 позиционных параметров сигнатуры заняты `label` / `label_position` / `label_config` / `box_config` / `frame_config`, поэтому передача 2-го–6-го параметров позиционно сдвигает их все (это попадает в баг upstream manim, отмеченный в 98-Feature-List §5.2) |

#### Пример: три значения `label_position` + три конфигурации + готовый объект как подпись

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledLineDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("04b-LabeledLine", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— label_position: доля положения подписи вдоль линии (0 — начало, 1 — конец) ——
        for i, pos in enumerate([0.2, 0.5, 0.8]):   # параметр "label_position"
            ln = LabeledLine("3cm", start=[-4.4, 1.5 - i * 1.5, 0], end=[-0.4, 1.5 - i * 1.5, 0],
                             label_position=pos)   # параметры "start / end должны быть именованными"
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=0.5)   # подпись скользит вдоль линии

        # —— три конфигурации label_config / box_config / frame_config ——
        ln2 = LabeledLine("L", start=[1.6, 0.4, 0], end=[5.4, 0.4, 0],
                          label_config={"color": RED, "font_size": 64},
                          box_config={"color": TEAL, "fill_opacity": 0.8},
                          frame_config={"color": ORANGE, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(ln2, DOWN, buff=0.4)
        win.play(Create(ln2), FadeIn(cap2), run_time=0.6)

        # —— та же линия также может принимать готовый mobject как подпись ——
        ln3 = LabeledLine(Text("Tetra", color=YELLOW, font_size=32),
                          start=[1.6, -1.4, 0], end=[5.4, -1.4, 0], label_position=0.35)
        cap3 = Text("label=Text(...)  label_position=0.35", font_size=18, color=GREY_B).next_to(ln3, DOWN, buff=0.4)
        win.play(Create(ln3), FadeIn(cap3), run_time=0.6)
        win.play(Wait(0.4))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: LabeledArrow —— версия со стрелкой ==========================
```

Что делает этот код: рисунок делится на левый и правый блоки.

- Слева три одинаковые линии по очереди получают `label_position` 0.2 / 0.5 / 0.8, и подпись скользит вдоль линии слева направо.
- Справа верхняя линия задаёт `label_config` / `box_config` / `frame_config` вместе (красный текст, бирюзовая подложка, оранжевая рамка).
- Нижняя передаёт `Text` как подпись и задаёт `label_position` равным 0.35.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledline.mp4" controls width="560"></video>

> **Примечание**: при `label_position=0` / `1` подпись находится точно на конце отрезка (оставляйте место на концах при рисовании линии); параметры, отличные от `start`/`end`, например цвет и толщина обводки, всё равно передаются базовой `Line` как именованные аргументы.

### `LabeledArrow`

```python
def __init__(self, *args, **kwargs) -> None:   # перенаправляет в LabeledLine / Arrow; сигнатура такая же, как у LabeledLine
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `label` / `label_position` / `label_config` / `box_config` / `frame_config` | — | same as `LabeledLine` | точно такой же набор параметров, как у `LabeledLine` |
| `start` / `end` | `array-like` | required | также **должны быть именованными аргументами** |
| `**kwargs` | — | — | всё остальное продолжает перенаправляться в `Arrow` (в примере задаётся `color=GOLD`) |

#### Пример: два значения `label_position` + три конфигурации

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledArrowDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("04b-LabeledArrow", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— тот же набор параметров, что у LabeledLine, только форма — стрелка ——
        for i, pos in enumerate([0.2, 0.6]):   # параметр "label_position"
            arr = LabeledArrow("5m", start=[-4.4, 1.2 - i * 1.9, 0], end=[0.4, 1.2 - i * 1.9, 0],
                               label_position=pos, color=GOLD)   # цвет и подобное продолжают перенаправляться в Arrow
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(arr, DOWN, buff=0.35)
            win.play(Create(arr), FadeIn(cap), run_time=0.6)

        # —— три конфигурации работают и здесь ——
        arr2 = LabeledArrow("A", start=[2.0, 0.2, 0], end=[5.6, 0.2, 0],
                            label_config={"color": RED, "font_size": 60},
                            box_config={"color": PURPLE, "fill_opacity": 0.8},
                            frame_config={"color": YELLOW, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(arr2, DOWN, buff=0.4)
        win.play(Create(arr2), FadeIn(cap2), run_time=0.6)
        win.play(Wait(0.4))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 4: LabeledPolygram —— находит положение внутри многоугольника ===
```

Что делает этот код: две золотые стрелки сверху различаются только `label_position` (0.2 / 0.6); нижняя задаёт всю тройку конфигураций — красный текст, фиолетовая подложка, жёлтая рамка — доказывая, что это тот же интерфейс конфигурации, что у `LabeledLine`, только форма — стрелка.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledarrow.mp4" controls width="560"></video>

> **Примечание**: ширина наконечника стрелки «съедает» длину линии, поэтому при одинаковом `label_position` подпись выглядит немного дальше по направлению, чем в версии с линией; для точного управления воспринимайте `label_position` как «долю», а не как процентную шкалу.

### `LabeledPolygram`

```python
def __init__(self, *vertex_groups: Point3DLike_Array, label: str | ManimTextLabel, precision: float = 0.01, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | required | **каждая группа вершин должна быть одним целым кольцом вершин**: `LabeledPolygram([v1, v2, v3], label=...)`. Передача трёх точек как трёх позиционных параметров (`LabeledPolygram(v1, v2, v3, ...)`) вызывает `IndexError: too many indices for array: array is 1-dimensional, but 2 were indexed` (проверено — одинаково на обоих движках); незамкнутое кольцо замыкается автоматически |
| `label` | `str \| Mobject` | required | подпись, размещаемая в «самой внутренней точке» многоугольника (полюс недоступности) |
| `precision` | `float` | `0.01` | точность алгоритма PolyLabel, и она **должна соответствовать масштабу фигуры**: значения по умолчанию достаточно, когда фигура занимает несколько единиц, но для фигуры размером в десятки тысяч единиц нужно от 1 до 10 (в примере сравнивается со значением 0.5) |
| `label_config` | `dict \| None` | `None` | конфигурация подписи |
| `box_config` | `dict \| None` | `None` | конфигурация фоновой плашки |
| `frame_config` | `dict \| None` | `None` | конфигурация рамки |

Размещает только **одну** подпись: когда несколько групп вершин переданы вместе, PolyLabel находит кольцо наибольшей площади среди всех и помещает подпись туда, а не по одной подписи на кольцо.

#### Пример: одно кольцо / `precision` / два кольца / три конфигурации

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledPolygramDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("04b-LabeledPolygram", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # записать заголовок

        # —— одна группа вершин (одно замкнутое кольцо): подпись автоматически попадает в «самое просторное» место внутри многоугольника ——
        ring = [[-5.4, -0.4, 0], [-3.4, -0.4, 0], [-4.4, 1.6, 0]]   # параметр "*vertex_groups": каждая группа — одно кольцо вершин
        tri = LabeledPolygram(ring, label="A", color=TEAL)   # параметр "label"
        win.play(Create(tri), FadeIn(Text("one ring, label=\"A\"", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— precision: точность поиска алгоритма PolyLabel, которая должна соответствовать масштабу фигуры ——
        square = [[-1.8, -0.6, 0], [1.4, -0.6, 0], [1.4, 1.6, 0], [-1.8, 1.6, 0]]
        big = LabeledPolygram(square, label="B", precision=0.5, color=GREEN)   # параметр "precision=0.5"
        win.play(Create(big), FadeIn(Text("precision=0.5", font_size=18, color=GREY_B).next_to(big, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— несколько групп вершин: каждое кольцо замыкается само, а подпись попадает в наибольшее ——
        two = LabeledPolygram([[3.2, 0.2, 0], [5.6, 0.2, 0], [4.4, 1.8, 0]],   # первое кольцо: большой треугольник
                              [[6.0, 0.2, 0], [6.8, 0.2, 0], [6.4, 0.8, 0]],   # второе кольцо: маленький треугольник
                              label="2x", color=ORANGE)   # параметр "*vertex_groups": два кольца
        win.play(Create(two), FadeIn(Text("two rings, label=\"2x\"", font_size=18, color=GREY_B).next_to(two, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— три конфигурации подписи: label_config / box_config / frame_config ——
        poly = LabeledPolygram([[-5.4, -2.6, 0], [-3.4, -2.6, 0], [-4.4, -1.0, 0]],
                               label="C",
                               label_config={"color": RED, "font_size": 60},
                               box_config={"color": TEAL, "fill_opacity": 0.8},
                               frame_config={"color": ORANGE, "stroke_width": 5})
        win.play(Create(poly), FadeIn(Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(poly, DOWN, buff=0.35)),
                 run_time=0.6)
        win.play(Wait(0.5))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: сравниваются четыре блока.

- Слева треугольнику задаётся только одно кольцо вершин (подпись автоматически попадает в самое просторное место внутри).
- У квадрата вверху по центру `precision` установлена в 0.5.
- Вверху справа передаются вместе **два целых кольца** вершин (большой треугольник + маленький треугольник), и подпись попадает в большее.
- Четвёртый треугольник внизу слева получает всю тройку конфигураций — красный текст, бирюзовая подложка, оранжевая рамка.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledpoly.mp4" controls width="560"></video>

> **Примечание**: задавайте каждую группу вершин как «одно кольцо» и не смешивайте координаты из разных колец в одном списке; когда `precision` больше масштаба фигуры, поиск становится грубым и положение подписи может смещаться, поэтому подсказка «precision соответствует масштабу» — самый безопасный выбор.

---

См. также: [Углы и выносные блоки](04-Angles-and-Callout-Boxes.md) · [Многоугольники и звёзды](03-Polygons-and-Stars.md) · [Стили VMobject](07-VMobject-Styles.md)