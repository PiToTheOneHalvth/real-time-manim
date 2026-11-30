# Базовые фигуры (2): точки-аннотации, кольцевые секторы и свободные кривые

Продолжая тему семейства дуг и окружностей из [Базовых фигур (1)](01-Basic-Shapes.md): эта страница охватывает три группы объектов — акцентные точки / точки с подписями и эллипсы, кольцевые секторы и кольца в стиле круговых диаграмм, а также нарисованные от руки кубические кривые Безье и многоугольники, у которых «рёбра — это дуги между вершинами».

Те, что проходят по **нативному** пути:

- `Ellipse` (подкласс `Circle`, базовый класс уже проверен рендерингом, 2026-10-11);
- `AnnotationDot` / `LabeledDot` (подклассы `Dot`, `arc.py:826/846` → нативный `_send_dot`);
- семейство кольцевых секторов `AnnularSector` / `Sector` / `Annulus` (подклассы `Arc` / `Circle` → нативный `_send_arc`, с отдельными `tests/test_arc_fill.py` и `tests/test_passing_flash_and_fill.py`).

`CubicBezier` / `ArcPolygon` / `ArcPolygonFromArcs` — прямые наследники `VMobject` и проходят через общий запасной путь, но уже корректно отрисовываются с примерами этой страницы. Оба примера на этой странице отрисованы и проверены в RTM.

## Параметры

### AnnotationDot (в `01b-Basic-Shapes-Advanced-dots_ellipse.mp4`), LabeledDot (в `01b-Basic-Shapes-Advanced-dots_ellipse.mp4`), Ellipse

```python
def __init__(self, radius: float = 0.104, stroke_width: float = 5,
             stroke_color: ParsableManimColor = WHITE,
             fill_color: ParsableManimColor = BLUE,
             **kwargs: Any) -> None:  # AnnotationDot

def __init__(self, label: str | SingleStringMathTex | Text | Tex,
             radius: float | None = None, buff: float = 0.1,
             **kwargs: Any) -> None:  # LabeledDot

def __init__(self, width: float = 2, height: float = 1,
             **kwargs: Any) -> None:  # Ellipse
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `radius` | `float` | `0.104` | (`AnnotationDot`) радиус — в 1,3 раза больше значения по умолчанию у `Dot`; **принимает** любое положительное число |
| `stroke_width` | `float` | `5` | (`AnnotationDot`) ширина обводки; `0` убирает белую окантовку |
| `stroke_color` | `ManimColor` | `WHITE` | (`AnnotationDot`) цвет обводки |
| `fill_color` | `ManimColor` | `BLUE` | (`AnnotationDot`) цвет заливки; **принимает** любую строку цвета / `ManimColor` |
| `label` | `str \| MathTex \| Text \| Tex` | обязательно | (`LabeledDot`) подпись в центре точки; строка автоматически рендерится как `MathTex` (математический курсив), поэтому передайте объект `Text` напрямую, если нужен обычный шрифт |
| `radius` | `float \| None` | `None` | (`LabeledDot`) радиус; при `None` подстраивается под размер подписи |
| `buff` | `float` | `0.1` | (`LabeledDot`) зазор между подписью и краем точки; применяется только при `radius=None`, и тогда подстраивается автоматически |
| `width` | `float` | `2` | (`Ellipse`) длина горизонтальной оси |
| `height` | `float` | `1` | (`Ellipse`) длина вертикальной оси |

> **Возвращает**: объект точки / эллипса (подкласс `Dot` или `Circle`). `AnnotationDot` отличается от `Dot` ровно тем, что у него «белая обводка + синяя заливка + на один размер больше»; `LabeledDot` помещает `label` в центр точки и автоматически масштабирует её.

#### Пример: акцентные точки, точки с подписями и два эллипса

Слева сначала сравниваются `AnnotationDot` и стандартный `Dot` (какая из них «акцентная точка», очевидно с первого взгляда); в середине размещены один `LabeledDot`, радиус которого подстраивается под подпись, и один с заданным вручную `radius`; справа нарисованы два эллипса — плоский и высокий — с помощью `width` / `height`.

```python
from real_time_manim import Scene, AnnotationDot, LabeledDot, Ellipse, Dot, Text, \
    PURPLE, TEAL, YELLOW, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class DotsEllipseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("01b-AnnotationDot / LabeledDot / Ellipse", font_size=30, color=YELLOW)
        title.to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        # —— AnnotationDot: акцентная точка с белой обводкой (в сравнении со стандартным Dot) ——
        ad = AnnotationDot().move_to([-4.2, 0.6, 0])   # по умолчанию: синяя заливка, белая обводка 5, радиус 0.104 (нет позиционного аргумента, перемещайте после создания)
        d = Dot([-2.7, 0.6, 0])   # для сравнения: стандартная маленькая белая точка (радиус 0.08, без обводки)
        l1 = Text("AnnotationDot vs Dot", font_size=22, color=GREY_B)
        l1.move_to([-3.45, -0.15, 0])   # центрировать подпись под двумя точками
        win.play(FadeIn(ad), FadeIn(d), run_time=0.5)   # плавно показать обе точки вместе
        win.play(FadeIn(l1), run_time=0.3)   # плавно показать подпись

        # —— LabeledDot: точка с подписью в центре (строка автоматически рендерится как MathTex) ——
        ld1 = LabeledDot("x").shift([0, 0.7, 0])   # радиус подстраивается под подпись
        ld2 = LabeledDot("42", radius=0.55).shift(DOWN * 1.15)   # радиус задан вручную
        l2 = Text("LabeledDot(label, radius)", font_size=22, color=GREY_B)
        l2.move_to([0, -2.35, 0])   # разместить подпись под двумя точками с подписями
        win.play(FadeIn(ld1), run_time=0.5)   # точка с подписью и адаптивным радиусом
        win.play(FadeIn(ld2), run_time=0.5)   # точка с подписью и ручным радиусом
        win.play(FadeIn(l2), run_time=0.3)   # плавно показать подпись

        # —— Ellipse: width / height, две длины осей ——
        e1 = Ellipse(width=4.2, height=1.6, color=PURPLE).shift([4.3, 0.9, 0])   # плоский эллипс
        e2 = Ellipse(width=1.6, height=3.0, color=TEAL).shift([4.3, -1.4, 0])   # высокий эллипс
        l3 = Text("Ellipse(width=, height=)", font_size=22, color=GREY_B)
        l3.move_to([4.3, -3.4, 0])   # разместить подпись под двумя эллипсами
        win.play(Create(e1), run_time=0.6)   # нарисовать плоский эллипс
        win.play(Create(e2), run_time=0.6)   # нарисовать высокий эллипс
        win.play(FadeIn(l3), run_time=0.3)   # плавно показать подпись
        win.play(Wait(0.6))   # пауза 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: кадр разделён на три блока слева направо.

- Слева синяя и белая точки стоят рядом: у `AnnotationDot` синяя заливка и белая обводка, и она на один размер больше стандартного `Dot` рядом, поэтому сразу понятно, какая из них «акцентная точка».
- В середине сначала появляется `LabeledDot("x")` с радиусом, подстраивающимся под подпись, затем `LabeledDot("42")` с заданным вручную `radius=0.55`.
- Справа один за другим рисуются «плоский» и «высокий» эллипсы, наглядно показывая, какую ось растягивают `width` / `height`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-dots_ellipse.mp4" controls width="560"></video>

> Примечание:
>
> - Строковая подпись у `LabeledDot` проходит через `MathTex` (математический курсив); чтобы использовать обычный шрифт (например, основной текст), передайте объект `Text("label")` напрямую.
> - У конструктора `AnnotationDot` **нет позиционного аргумента** — первый позиционный аргумент — это `radius`. Если записать координаты как `AnnotationDot([-4.2, 0.6, 0])`, они будут восприняты как радиус, и в начале координат нарисуется огромный странный круг (пример на этой странице столкнулся с этим при тестировании); вместо этого перемещайте объект через `.move_to(...)` / `.shift(...)`.
> - Синяя заливка `AnnotationDot` по умолчанию может конфликтовать с другими синеватыми фигурами, поэтому не забывайте менять `fill_color=`, когда на рисунке уже есть доминирующий цвет.

### AnnularSector / Sector / Annulus (нативный `_send_arc`, в `01b-Basic-Shapes-Advanced-sectors.mp4`), CubicBezier / ArcPolygon / ArcPolygonFromArcs (общий запасной путь, в том же видео)

```python
def __init__(self, inner_radius: float = 1, outer_radius: float = 2,
             angle: float = TAU / 4, start_angle: float = 0,
             fill_opacity: float = 1, stroke_width: float = 0,
             color: ParsableManimColor = WHITE,
             **kwargs: Any) -> None:  # AnnularSector

def __init__(self, radius: float = 1, **kwargs: Any) -> None:  # Sector

def __init__(self, start_anchor: Point3DLike, start_handle: Point3DLike,
             end_handle: Point3DLike, end_anchor: Point3DLike,
             **kwargs: Any) -> None:  # CubicBezier

def __init__(self, *vertices: Point3DLike, angle: float = TAU / 4,
             radius: float | None = None, arc_config: list[dict] | None = None,
             **kwargs: Any) -> None:  # ArcPolygon

def __init__(self, *arcs: Arc | ArcBetweenPoints, **kwargs: Any) -> None:  # ArcPolygonFromArcs
```

Семейство кольцевых секторов (`Sector` и `Annulus` используют следующие параметры совместно с `AnnularSector`):

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `inner_radius` | `float` | `1` | внутренний радиус; у `Sector` такого параметра нет (это частный случай `inner_radius=0`, и он принимает только `radius`) |
| `outer_radius` | `float` | `2` | внешний радиус (то же для `Annulus`); **принимает** любое положительное число, большее внутреннего радиуса |
| `radius` | `float` | `1` | (`Sector`) радиус сектора |
| `angle` | `float` | `TAU/4` (90°) | угол развёртки (радианы); отрицательное значение разворачивает его в обратную сторону |
| `start_angle` | `float` | `0` | начальный угол (радианы) |
| `fill_opacity` | `float` | `1` | непрозрачность заливки; по умолчанию плоский сплошной цвет |
| `stroke_width` | `float` | `0` | ширина обводки; по умолчанию **без обводки**; задайте её самостоятельно, если нужен контур |
| `color` | `ManimColor` | `WHITE` | цвет (по умолчанию белый; не забывайте менять его на сценах с диаграммами) |
| `mark_paths_closed` | `bool` | `False` | (`Annulus`) флаг замкнутости пути, **не изменять** |

Нарисованные от руки кривые и дуговые многоугольники:

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `start_anchor` / `end_anchor` | `Point3DLike` | обязательно | (`CubicBezier`) начало / конец кривой (якоря лежат на кривой) |
| `start_handle` / `end_handle` | `Point3DLike` | обязательно | (`CubicBezier`) управляющие точки в начале / конце (эти точки не лежат на кривой, они только «тянут» её) |
| `*vertices` | `Point3DLike...` | обязательно | (`ArcPolygon`) координаты вершин — **одна группа на параметр? Нет — каждый позиционный аргумент — это одна вершина** |
| `angle` | `float` | `TAU/4` | (`ArcPolygon`) угол изгиба, общий для каждого ребра (радианы) |
| `radius` | `float \| None` | `None` | (`ArcPolygon`) изгиб с фиксированным радиусом; игнорируется, если задан `angle` |
| `arc_config` | `list[dict] \| None` | `None` | (`ArcPolygon`) индивидуальный изгиб для каждого ребра (один словарь `{"radius":..., "arc_center":...}` на ребро); выбирайте что-то одно: это или `angle` |
| `*arcs` | `Arc \| ArcBetweenPoints...` | обязательно | (`ArcPolygonFromArcs`) уже нарисованные дуги, которые должны быть **соединены конец в конец** (предыдущий `end` == следующий `start`) |

> **Возвращает**: объект заполненного блока / кривой. `Sector` ≡ `AnnularSector(inner_radius=0)`; `CubicBezier` наследует `VMobject`, а его конечные точки можно прочитать через `get_start()` / `get_end()`.

#### Пример: семейство кольцевых секторов из трёх элементов, кривая Безье и многоугольник с дуговыми рёбрами

В верхнем ряду слева направо расположены три заполненные фигуры: `AnnularSector` с настраиваемым внутренним и внешним радиусом, `Sector` в стиле круговой диаграммы и `Annulus` в форме пончика; в нижнем ряду — три «линии»: S-образная `CubicBezier`, построенная по четырём точкам, `ArcPolygon`, три вершины которого соединены рёбрами с изгибом `PI/6`, и `ArcPolygonFromArcs`, собранный из двух дуг, соединённых конец в конец.

```python
from real_time_manim import Scene, AnnularSector, Sector, Annulus, CubicBezier, \
    ArcPolygon, ArcPolygonFromArcs, ArcBetweenPoints, Text, \
    ORANGE, RED, GREEN, BLUE, TEAL, PURPLE, YELLOW, GREY_B, \
    UP, DOWN, LEFT, RIGHT, PI, TAU, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class SectorsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("01b-AnnularSector / Sector / Annulus / Bezier / ArcPolygon",
                     font_size=24, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        # —— Первый ряд: три заполненных блока «кольцевой сектор / кольцо» ——
        asec = AnnularSector(inner_radius=0.5, outer_radius=1.2, angle=2.0,
                             start_angle=PI / 2, color=ORANGE).shift(LEFT * 4.4 + UP * 0.9)   # кольцевой сектор
        cap1 = Text("AnnularSector", font_size=20, color=GREY_B).next_to(asec, DOWN, buff=0.3)
        win.play(Create(asec), FadeIn(cap1), run_time=0.6)   # нарисовать кольцевой сектор

        sec = Sector(radius=0.95, angle=TAU / 3, color=RED).shift(UP * 0.9)   # сплошной сектор (один сегмент круговой диаграммы)
        cap2 = Text("Sector", font_size=20, color=GREY_B).next_to(sec, DOWN, buff=0.3)
        win.play(Create(sec), FadeIn(cap2), run_time=0.6)   # нарисовать сплошной сектор

        ann = Annulus(inner_radius=0.4, outer_radius=1.0, color=GREEN).shift(RIGHT * 4.4 + UP * 0.9)   # кольцо (пончик)
        cap3 = Text("Annulus", font_size=20, color=GREY_B).next_to(ann, DOWN, buff=0.3)
        win.play(Create(ann), FadeIn(cap3), run_time=0.6)   # нарисовать кольцо

        # —— Второй ряд: нарисованная от руки кривая Безье и многоугольник с дугами между вершинами ——
        cb = CubicBezier([-6.2, -2.6, 0], [-4.9, -0.9, 0], [-3.9, -3.5, 0], [-2.7, -1.8, 0],
                         color=PURPLE, stroke_width=6)   # два якоря + две управляющие точки
        cap4 = Text("CubicBezier(4 pts)", font_size=20, color=GREY_B).move_to([-4.45, -3.7, 0])
        win.play(Create(cb), FadeIn(cap4), run_time=0.6)   # нарисовать S-образную кривую Безье

        ap = ArcPolygon([-1.7, -2.9, 0], [0, -1.5, 0], [1.7, -2.9, 0],
                        angle=PI / 6, color=BLUE, stroke_width=6)   # три вершины, рёбра соединены дугами
        cap5 = Text("ArcPolygon(angle=PI/6)", font_size=20, color=GREY_B).move_to([0, -3.7, 0])
        win.play(Create(ap), FadeIn(cap5), run_time=0.6)   # нарисовать треугольник с дуговыми рёбрами

        a1 = ArcBetweenPoints([2.7, -2.9, 0], [4.4, -1.6, 0], angle=-PI / 3, color=TEAL)   # первая дуга, выгнутая вверх
        a2 = ArcBetweenPoints([4.4, -1.6, 0], [6.1, -2.9, 0], angle=PI / 3, color=TEAL)   # вторая дуга, прогнутая вниз
        apa = ArcPolygonFromArcs(a1, a2)   # соединить две дуги конец в конец в один объект
        cap6 = Text("ArcPolygonFromArcs", font_size=20, color=GREY_B).move_to([4.4, -3.7, 0])
        win.play(Create(a1), run_time=0.4)   # нарисовать первую дугу
        win.play(Create(a2), run_time=0.4)   # затем вторую
        win.play(FadeIn(cap6), run_time=0.3)   # плавно показать подпись
        win.play(Wait(0.6))   # пауза 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: в верхнем ряду один за другим рисуются три заполненные фигуры, каждая с небольшой подписью.

- Оранжевый кольцевой сектор: `inner_radius=0.5` вырезает центр.
- Красный сегмент круговой диаграммы: `Sector`, сплошной вплоть до центра.
- Зелёное кольцо: пончик с внутренним радиусом 0.4 и внешним радиусом 1.0.

В нижнем ряду один за другим рисуются три «линии»: сначала фиолетовая S-образная кубическая кривая Безье, построенная по четырём точкам, затем треугольник с дуговыми рёбрами, «три вершины которого соединены рёбрами с изгибом `angle=PI/6`», и наконец две `ArcBetweenPoints` (одна выгнута вверх, другая прогнута вниз), соединённые через `ArcPolygonFromArcs` в один непрерывный объект.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-sectors.mp4" controls width="560"></video>

> Примечание:
>
> - `Sector` — это сектор, «вырезанный вплоть до центра»; чтобы вырезать центр кольца, нужно использовать `AnnularSector`; у семейства кольцевых секторов по умолчанию `fill_opacity=1, stroke_width=0` (плоский цвет, без линий), поэтому добавьте `stroke_width=2` самостоятельно, если нужен каркасный вид.
> - `ArcPolygonFromArcs` требует, чтобы соседние дуги были **строго соединены конец в конец** (`end` первой дуги в той же точке, что и `start` второй); при небольшом смещении останется зазор.
> - Порядок четырёх позиционных аргументов `CubicBezier`: «начальный якорь → начальная управляющая точка → конечная управляющая точка → конечный якорь»; не меняйте местами якоря и управляющие точки — при перестановке кривая уходит за пределы ожидаемого диапазона.
> - Вогнутость каждого ребра `ArcPolygon` определяется **порядком записи вершин вместе со знаком `angle`**: в этом примере точки записаны «верх → лево → право», и получаются вогнутые внутрь дуговые рёбра (как у трёхконечной звезды); изменение порядка вершин или знака `angle` меняет вогнутость на противоположную.

---

См. также: [Базовые фигуры](01-Basic-Shapes.md) · [Линии и стрелки](02-Lines-and-Arrows.md) · [Многоугольники и звёзды](03-Polygons-and-Stars.md) · [Прямоугольники и особые многоугольники](03b-Rectangles-and-Special-Polygons.md)