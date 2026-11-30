# Линии и стрелки (1): отрезки, штриховые линии и стрелки

«Линии» и «стрелки» — это два вида базовых строительных блоков: семейство `Line` (прямые линии, кривые линии, штриховые линии, касательные, прямоугольные уголки) и семейство `Arrow` (одно- и двуглавые стрелки, векторы). Все эти классы определены в `mobject/geometry/line.py` и все принимают стили заливки и обводки (см. [VMobject styles](07-VMobject-Styles.md)); у стрелок также можно менять форму наконечника (см. [Arrow tips](02b-Arrow-Tips.md)).

На пути рендеринга:

- `Line` / `DashedLine` / `Arrow` используют нативный путь (основные классы уже проверены рендерингом, 2026-10-11);
- `TangentLine` (`line.py:413`, подкласс `Line`) использует нативный `_send_line` (`paint.py:996`);
- `Vector` / `DoubleArrow` (`line.py:714/819`, подклассы `Arrow`) используют нативный `_send_arrow` (`paint.py:967`; для `DoubleArrow` также есть отдельный `tests/test_double_arrow.py`);
- только `Elbow` (`line.py:465`, прямой потомок `VMobject`) попадает на общий резервный путь.

Все четыре отрисованы и проверены с помощью двух примеров.

## Параметры

### Line, DashedLine, TangentLine (в `02-Lines-and-Arrows-lines.mp4`), Elbow (в `02-Lines-and-Arrows-lines.mp4`, общий резервный путь)

```python
def __init__(self, start: Point3DLike | Mobject = [-1, 0, 0],
             end: Point3DLike | Mobject = [1, 0, 0], buff: float = 0,
             path_arc: float = 0, **kwargs: Any) -> None:  # Line

def __init__(self, *args: Any, dash_length: float = 0.05,
             dashed_ratio: float = 0.5, **kwargs: Any) -> None:  # DashedLine

def __init__(self, vmob: VMobject, alpha: float, length: float = 1,
             d_alpha: float = 1e-06, **kwargs: Any) -> None:  # TangentLine

def __init__(self, width: float = 0.2, angle: float = 0,
             **kwargs: Any) -> None:  # Elbow
```

Отрезки и штриховые линии (позиционные аргументы `DashedLine` совпадают с аргументами `Line`):

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `start` / `end` | `Point3DLike \| Mobject` | `[-1,0,0]` / `[1,0,0]` | начало / конец; **принимает** координаты, а также `Mobject` (линия автоматически привязывается к объекту) |
| `buff` | `float` | `0` | отступ на обоих концах |
| `path_arc` | `float` | `0` | угол (в радианах), изгибающий отрезок в дугу; `0` — прямая линия, а знак задаёт направление изгиба |
| `dash_length` | `float` | `0.05` | (`DashedLine`) длина каждого сплошного штриха |
| `dashed_ratio` | `float` | `0.5` | (`DashedLine`) **доля сплошной части периода «штрих + промежуток»**: `0.5` делает штрихи и промежутки равными, а чем ближе к 1, тем более непрерывной она выглядит |

> **Возвращает Line / DashedLine**: объект линии (`Line` наследует `VMobject`). Начиная с 0.21 у `DashedLine` есть только два параметра штриха, указанные выше — никакого `num_dashes=` нет (не копируйте старые примеры, он либо проглатывается `**kwargs`, либо вызывает ошибку).

Касательные и прямые углы:

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | обязательный | (`TangentLine`) кривая, касательная к которой строится (подойдёт любой `VMobject`) |
| `alpha` | `float` | обязательный | (`TangentLine`) доля положения вдоль кривой; `0` — начало, `1` — конец, середина — `0.5` |
| `length` | `float` | `1` | (`TangentLine`) полная длина отрезка касательной |
| `d_alpha` | `float` | `1e-06` | (`TangentLine`) шаг численного дифференцирования; **не меняйте** |
| `width` | `float` | `0.2` | (`Elbow`) длина двух коротких отрезков |
| `angle` | `float` | `0` | (`Elbow`) общий поворот (в радианах); `PI/2` поворачивает его на 90°, меняя ориентацию |

> **Возвращает TangentLine / Elbow**: объект отрезка.

#### Пример: прямая, кривая, штриховая, а также касательная и прямой угол

В левой колонке сверху вниз расположены четыре линии: прямая линия по умолчанию, дуга, изогнутая из тех же концов с помощью `path_arc=0.6`, и бирюзовая штриховая линия с `dash_length=0.15`; вверху справа на дуге построена красная касательная в её середине, а внизу справа нарисованы два `Elbow` с `angle=0` и `angle=PI/2`.

```python
from real_time_manim import Scene, Line, DashedLine, TangentLine, Elbow, Arc, Text, \
    BLUE, YELLOW, ORANGE, TEAL, GREEN, RED, GREY_B, UP, DOWN, PI, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("02-Line / DashedLine / TangentLine / Elbow", font_size=28, color=YELLOW)
        title.to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # пишем заголовок

        # —— Line: начало и конец + path_arc изгибает «прямую линию» ——
        ln = Line([-5.6, 2.2, 0], [0.4, 2.2, 0], stroke_width=6, color=YELLOW)   # по умолчанию path_arc=0: прямая
        c1 = Text("Line(start, end)", font_size=22, color=GREY_B).next_to(ln, DOWN, buff=0.15)
        win.play(Create(ln), FadeIn(c1), run_time=0.6)   # рисуем прямую линию + подпись

        ln2 = Line([-5.6, 0.9, 0], [0.4, 0.9, 0], path_arc=0.6, stroke_width=6, color=ORANGE)   # те же концы, path_arc≠0 изгибает её в дугу
        c2 = Text("Line(path_arc=0.6)", font_size=22, color=GREY_B).next_to(ln2, DOWN, buff=0.15)
        win.play(Create(ln2), FadeIn(c2), run_time=0.6)   # рисуем дугу + подпись

        # —— DashedLine: dash_length / dashed_ratio ——
        dl = DashedLine([-5.6, -0.7, 0], [0.4, -0.7, 0], dash_length=0.15,
                       dashed_ratio=0.55, color=TEAL, stroke_width=5)   # штрих 0.15, доля сплошной части 0.55
        c3 = Text("DashedLine(dash_length=0.15)", font_size=22, color=GREY_B).next_to(dl, DOWN, buff=0.15)
        win.play(Create(dl), FadeIn(c3), run_time=0.6)   # рисуем штриховую линию + подпись

        # —— TangentLine: касательная к кривой в точке alpha ——
        arc = Arc(radius=1.0, start_angle=-PI / 3, angle=2 * PI / 3, color=BLUE, stroke_width=6)
        arc.shift([4.6, 1.9, 0])   # помещаем дугу в правый верхний угол
        tl = TangentLine(arc, 0.5, length=2.4, color=RED, stroke_width=6)   # касательная в середине дуги (alpha=0.5)
        c4 = Text("TangentLine(arc, 0.5)", font_size=22, color=GREY_B).move_to([4.6, 0.3, 0])   # под касательной
        win.play(Create(arc), run_time=0.5)   # сначала рисуем дугу
        win.play(Create(tl), FadeIn(c4), run_time=0.6)   # затем касательную + подпись

        # —— Elbow: прямой угол (angle поворачивает направление) ——
        e1 = Elbow(width=0.5, angle=0, color=GREEN, stroke_width=6).shift([3.8, -1.9, 0])   # исходная ориентация
        e2 = Elbow(width=0.5, angle=PI / 2, color=GREEN, stroke_width=6).shift([5.4, -1.9, 0])   # повёрнут на 90°
        c5 = Text("Elbow(angle=0 / PI/2)", font_size=22, color=GREY_B).move_to([4.6, -2.9, 0])
        win.play(FadeIn(e1), FadeIn(e2), run_time=0.5)   # оба уголка появляются вместе
        win.play(FadeIn(c5), run_time=0.3)   # проявляем подпись
        win.play(Wait(0.6))   # пауза 0.6 с
        win.close()   # закрываем окно RTM
```

Что делает этот код: кадр разбит на три блока.

- У трёх линий в левой колонке одна пара концов: первая использует значения по умолчанию (прямая жёлтая линия), вторая лишь добавляет `path_arc=0.6` и изгибается в оранжевую дугу, а третья — `DashedLine` — вытягивает бирюзовую штриховую линию с `dash_length=0.15`.
- Вверху справа сначала рисуется синяя дуга, затем в середине дуги (`alpha=0.5`) создаётся красная касательная длиной 2.4.
- Внизу справа два прямых уголка — один в исходной ориентации, другой повёрнут на 90° — напрямую сопоставляют эффект `angle`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-lines.mp4" controls width="560"></video>

> Примечание:
>
> - Когда `start` / `end` заданы как `Mobject`, линия привязывается к объекту (очень часто для «соединительных линий»).
> - Направление изгиба `path_arc` определяется знаком — положительный и отрицательный изгибают в противоположные стороны.
> - `alpha` у `TangentLine` — это **доля параметра кривой**, а не координата x — если кривая уходит далеко, «середина» не обязательно совпадает с геометрической серединой.
> - `Elbow` по умолчанию имеет длину всего 0.2; это маленькая угловая метка, а не координатная ось.

### Arrow, Vector (в `02-Lines-and-Arrows-arrows.mp4`), DoubleArrow (в `02-Lines-and-Arrows-arrows.mp4`, отдельный `tests/test_double_arrow.py`)

```python
def __init__(self, *args: Any, stroke_width: float = 6, buff: float = 0.25,
             max_tip_length_to_length_ratio: float = 0.25,
             max_stroke_width_to_length_ratio: float = 5,
             **kwargs: Any) -> None:  # Arrow

def __init__(self, direction: array-like = RIGHT, buff: float = 0,
             **kwargs: Any) -> None:  # Vector

def __init__(self, *args: Any, **kwargs: Any) -> None:  # DoubleArrow
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*args` | — | `[-1,0,0]`, `[1,0,0]` | (`Arrow` / `DoubleArrow`) первые два позиционных аргумента — это `start` и `end`, то есть `Arrow(LEFT*2, RIGHT*2)`; также подойдёт `Mobject` |
| `stroke_width` | `float` | `6` | ширина линии (включая древко) |
| `buff` | `float` | `0.25` | отступ на обоих концах — обратите внимание, у `Arrow` по умолчанию **0.25** (у `Line` — 0), поэтому наконечник останавливается полностью внутри конечной точки |
| `max_tip_length_to_length_ratio` | `float` | `0.25` | верхняя граница отношения длины наконечника к длине стрелки; чем короче стрелка, тем сильнее автоматически ужимается наконечник, **не подстраивайте это вручную** |
| `max_stroke_width_to_length_ratio` | `float` | `5` | верхняя граница отношения ширины обводки к длине стрелки, чтобы короткая стрелка не превратилась в «толстый комок»; **не подстраивайте это вручную** |
| `direction` | `array-like` | `RIGHT` | (`Vector`) направление / конечные координаты, отсчитываемые от начала координат |
| `buff` | `float` | `0` | (`Vector`) отступ начала; по умолчанию он начинается прямо в начале координат |

> **Возвращает**: линию с наконечником стрелки. Частые методы: `Arrow.scale(factor, scale_tips=True)` (масштабируется ли наконечник вместе со стрелкой), `Arrow.get_normal_vector()`; `Vector.coordinate_label(integer_labels=True, n_dim=2, color=None)` возвращает подпись конечных координат (объект `Matrix`). `DoubleArrow` принимает точно такие же параметры, как `Arrow`, просто у него наконечник на обоих концах.

#### Пример: обычная стрелка, короткая толстая, двуглавая и подпись координат вектора

Четыре группы стрелок:

- синий `Arrow` обычной длины;
- красная стрелка, короткая и толстая — ограничения `max_*_ratio` автоматически уменьшают наконечник и ограничивают ширину обводки, поэтому головка и тело остаются пропорциональными;
- пурпурный `DoubleArrow`, показывающий размерную линию;
- два `Vector` внизу; правый помечает `(2, 1)` рядом со своим концом с помощью `coordinate_label()`.

```python
from real_time_manim import Scene, Arrow, Vector, DoubleArrow, Text, \
    BLUE, RED, GREEN, TEAL, PURPLE, YELLOW, WHITE, GREY_B, UP, DOWN, UR, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создаём окно RTM
        win.scene = self   # привязываем сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("02-Arrow / Vector / DoubleArrow", font_size=30, color=YELLOW)
        title.to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # пишем заголовок

        # —— Arrow: отношения контролируются автоматически, короткая линия никогда не выглядит перегруженной головкой ——
        a1 = Arrow([-5.6, 2.0, 0], [0.6, 2.0, 0], color=BLUE, buff=0)   # обычная длина
        c1 = Text("Arrow(start, end, buff=0)", font_size=22, color=GREY_B).next_to(a1, DOWN, buff=0.15)
        win.play(Create(a1), FadeIn(c1), run_time=0.7)   # рисуем обычную стрелку + подпись

        a2 = Arrow([-5.6, 0.6, 0], [-2.4, 0.6, 0], color=RED, buff=0, stroke_width=14)   # короткая и толстая: отношение наконечника ограничивается автоматически
        c2 = Text("short arrow + stroke_width=14", font_size=22, color=GREY_B).next_to(a2, DOWN, buff=0.15)
        win.play(Create(a2), FadeIn(c2), run_time=0.7)   # рисуем короткую толстую стрелку + подпись

        # —— DoubleArrow: наконечник на обоих концах ——
        da = DoubleArrow([3.4, 2.0, 0], [6.6, 2.0, 0], color=PURPLE, buff=0)   # двуглавая (размерная линия, сдвинута вправо, чтобы освободить место для подписи координат)
        c3 = Text("DoubleArrow", font_size=22, color=GREY_B).next_to(da, DOWN, buff=0.15)
        win.play(Create(da), FadeIn(c3), run_time=0.7)   # рисуем двуглавую стрелку + подпись

        # —— Vector: начинается в начале координат + coordinate_label помечает координаты ——
        v = Vector([2.4, 1.4, 0], color=GREEN).shift([-4.8, -1.7, 0])   # вектор направления (от «начала координат» в сторону direction)
        c4 = Text("Vector([2.4, 1.4])", font_size=22, color=GREY_B).move_to([-4.4, -3.0, 0])
        win.play(Create(v), FadeIn(c4), run_time=0.7)   # рисуем вектор + подпись

        v2 = Vector([2, 1, 0], color=TEAL)   # помещаем в начало координат: coordinate_label округляет мировые координаты конца
        lab = v2.coordinate_label(color=WHITE).next_to(v2.get_end(), UR, buff=0.2)   # подпись (2, 1) рядом с концом
        c5 = Text("coordinate_label()", font_size=22, color=GREY_B).move_to([1.4, -0.9, 0])
        win.play(Create(v2), run_time=0.5)   # рисуем вектор
        win.play(FadeIn(lab), FadeIn(c5), run_time=0.5)   # подпись координат + подпись
        win.play(Wait(0.6))   # пауза 0.6 с
        win.close()   # закрываем окно RTM
```

Что делает этот код: четыре группы стрелок появляются одна за другой.

- Первый ряд — синяя обычная стрелка (`buff=0` заставляет наконечник совпасть с конечной точкой).
- Красная стрелка во втором ряду имеет длину всего 3.2, но ей задан `stroke_width=14` — ограничения `max_*_ratio` автоматически уменьшают наконечник и ограничивают ширину обводки, поэтому она всё равно выглядит сбалансированно.
- Пурпурный `DoubleArrow` вверху справа имеет наконечник на обоих концах и является стандартным способом обозначить «расстояние между двумя точками».
- Из двух `Vector` внизу второй помещает подпись координат `(2, 1)` рядом с наконечником с помощью `coordinate_label()`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-arrows.mp4" controls width="560"></video>

> Примечание:
>
> - `buff` у `Arrow` по умолчанию равен **0.25** (у `Line` — 0); чтобы наконечник примыкал ровно к конечной точке, укажите `buff=0` явно.
> - Два параметра `max_*_ratio` — это «защита от дурака» — только благодаря им короткая толстая стрелка не деформируется, поэтому **не** уменьшайте их.
> - `Vector` создаётся в начале координат с `buff=0`; чтобы его переместить, используйте `.shift(...)`; `coordinate_label()` возвращает обычную `Matrix`, поэтому размещаете её сами с помощью `.next_to(...)` (именно так и делает пример).
> - **Подводный камень**: `coordinate_label()` подписывает **текущие мировые координаты конечной точки** и округляет их, поскольку `integer_labels=True` — пример намеренно помещает вектор в начало координат, чтобы конец был ровно `(2,1)`; если вы выполните `.shift(...)` перед подписыванием, подписана будет сдвинутая координата (при тестировании на этой странице однажды получилась подпись `(5, -2)` после `shift([2.8,-2.6])`).

---

См. также: [Arrow tips](02b-Arrow-Tips.md) · [Angles and callout boxes](04-Angles-and-Callout-Boxes.md) · [VMobject styles](07-VMobject-Styles.md)