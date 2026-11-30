# Базовые фигуры (1): дуги, окружности и точки

В этом разделе рассматривается самый базовый набор фигур в геометрии: семейство дуг (`Arc` / `ArcBetweenPoints` / `TangentialArc`), изогнутая стрелка между двумя точками, а также окружности и залитые точки.

Все эти классы определены в `mobject/geometry/arc.py`, цепочка наследования: `Arc → TipableVMobject → VMobject`. Поэтому они из коробки могут принимать наконечник стрелки (см. [Наконечники стрелок](02b-Arrow-Tips.md)), а также стили заливки и обводки (см. [Стили VMobject](07-VMobject-Styles.md)).

Все три примера на этой странице отрендерены и проверены в RTM.

## Параметры

### Arc, ArcBetweenPoints (в `01-Basic-Shapes-arc.mp4`), TangentialArc (в `01-Basic-Shapes-arc.mp4`)

```python
def __init__(self, radius: float | None = 1.0, start_angle: float = 0,
             angle: float = TAU / 4, num_components: int = 9,
             arc_center: Point3DLike = ORIGIN, **kwargs: Any) -> None:  # Arc

def __init__(self, start: Point3DLike, end: Point3DLike,
             angle: float = TAU / 4, radius: float | None = None,
             **kwargs: Any) -> None:  # ArcBetweenPoints

def __init__(self, line1: Line, line2: Line, radius: float,
             corner: Any = (1, 1), **kwargs: Any) -> None:  # TangentialArc
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `1.0` (`Arc`) | радиус дуги, любое положительное число; в `ArcBetweenPoints` по умолчанию `None` (выводится из `angle`) |
| `start_angle` | `float` | `0` | (`Arc`) начальный угол (в радианах): 0 — направление строго вправо, положительное направление — против часовой стрелки |
| `angle` | `float` | `TAU/4` (90°) | угол поворота (в радианах): отрицательный идёт по часовой стрелке; `ArcBetweenPoints` / `TangentialArc` используют его для управления направлением и величиной изгиба |
| `num_components` | `int` | `9` | (`Arc`) количество сегментов дуги; чем больше, тем глаже; **не изменяйте**, значения по умолчанию уже достаточно |
| `arc_center` | `Point3DLike` | `ORIGIN` | (`Arc`) координаты центра |
| `start` / `end` | `Point3DLike` | обязательный | (`ArcBetweenPoints`) координаты двух концов дуги |
| `line1` / `line2` | `Line` | обязательный | (`TangentialArc`) два **объекта `Line`**, участвующие в пересечении (пересечение вычисляется внутри, чтобы задать центр дуги), а не векторы направления |
| `radius` | `float` | обязательный | (`TangentialArc`) радиус угловой дуги, **без значения по умолчанию, его нужно передать** |
| `corner` | `tuple[int,int]` | `(1, 1)` | (`TangentialArc`) выберите одно из `(±1, ±1)`, задающее угол в одном из четырёх квадрантов пересечения |

> **Возвращает**: объект дуги (подкласс `Arc`). Часто используемые методы только для чтения: `get_start()` / `get_end()` / `get_center()` (`Arc`), `get_arc_angle()` (фактический угол поворота).

#### Пример: три дуги подряд

Показать три класса дуг в одном видео:

- `Arc` задаёт центр напрямую через `arc_center`, очерчивает верхнюю полуокружность и отмечает точкой положение центра.
- `ArcBetweenPoints` использует пару положительного / отрицательного значения `angle`, чтобы показать, «в какую сторону идёт изгиб».
- `TangentialArc` сначала рисует две пересекающиеся штриховые линии, затем строит дугу скругления в точке пересечения.

```python
from real_time_manim import Scene, Arc, ArcBetweenPoints, TangentialArc, DashedLine, \
    Dot, Text, BLUE, GREEN, ORANGE, TEAL, YELLOW, GREY_B, UP, DOWN, PI, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArcDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01-Arc family", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # нарисовать заголовок

        # —— Arc: radius / start_angle / angle / arc_center ——
        arc = Arc(radius=1.2, start_angle=0, angle=PI, color=BLUE, stroke_width=8,
                  arc_center=[-4.6, -1.0, 0])   # радиус 1.2, развёртка на 180° против часовой стрелки от направления строго вправо
        cdot = Dot([-4.6, -1.0, 0], radius=0.06, color=YELLOW)   # точка в центре = arc_center
        l1 = Text("Arc(angle=PI)", font_size=24, color=GREY_B)   # подпись для дуги
        l1.next_to(arc, DOWN, buff=0.3)   # разместить её сразу под дугой
        win.play(Create(arc), FadeIn(cdot), run_time=0.8)   # нарисовать дугу и отметить центр точкой
        win.play(FadeIn(l1), run_time=0.3)   # плавно показать подпись

        # —— ArcBetweenPoints: angle управляет направлением и величиной изгиба ——
        ab1 = ArcBetweenPoints([-1.7, -0.3, 0], [1.7, -0.3, 0], angle=PI / 2,
                               color=GREEN, stroke_width=8)   # положительный angle (против часовой стрелки): прогибается вниз, образуя «долину»
        ab2 = ArcBetweenPoints([-1.7, -2.1, 0], [1.7, -2.1, 0], angle=-PI / 2,
                               color=ORANGE, stroke_width=8)   # отрицательный angle (по часовой стрелке): выгибается вверх, образуя «холм»
        lu = Text("angle=+PI/2", font_size=24, color=GREY_B).next_to(ab1, UP, buff=0.15)
        ld = Text("angle=-PI/2", font_size=24, color=GREY_B).next_to(ab2, DOWN, buff=0.15)
        win.play(Create(ab1), FadeIn(lu), run_time=0.7)   # дуга с положительным углом + верхняя подпись
        win.play(Create(ab2), FadeIn(ld), run_time=0.7)   # дуга с отрицательным углом + нижняя подпись

        # —— TangentialArc: дуга скругления для двух пересекающихся линий (corner задаёт квадрант) ——
        ln1 = DashedLine([3.1, -1.0, 0], [6.1, -1.0, 0], color=GREY_B)   # горизонтальная линия, участвующая в пересечении
        ln2 = DashedLine([4.6, -2.7, 0], [4.6, 0.7, 0], color=GREY_B)   # вертикальная линия, участвующая в пересечении
        ta = TangentialArc(ln1, ln2, radius=0.9, corner=(1, 1), color=TEAL)   # дуга скругления в точке пересечения
        lt = Text("TangentialArc(corner=(1,1))", font_size=22, color=GREY_B)
        lt.next_to(ln1, DOWN, buff=0.25)   # разместить её под горизонтальной штриховой линией, чтобы она не перекрывала вспомогательные линии
        win.play(Create(ln1), Create(ln2), run_time=0.6)   # сначала нарисовать две вспомогательные линии
        win.play(Create(ta), FadeIn(lt), run_time=0.7)   # затем дугу скругления + подпись
        win.play(Wait(0.6))   # пауза 0.6 с
        win.close()   # закрыть окно RTM
```

«Что делает этот код»: он последовательно рисует на кадре три вида дуг.

- Слева `Arc` получает центр `arc_center=[-4.6, -1.0, 0]`, радиус 1.2 и развёртку `PI`, рисует верхнюю полуокружность и отмечает центр жёлтой точкой.
- В середине пара `ArcBetweenPoints` имеет общие концы, при этом `angle` у одной положительный, а у другой отрицательный: положительный угол идёт против часовой стрелки от начала, давая «долину», высокую по краям и низкую в середине; отрицательный угол идёт по часовой стрелке, давая «холм», высокий в середине и низкий по краям.
- Справа сначала рисуются две пересекающиеся серые штриховые линии, затем `TangentialArc` строит дугу скругления радиусом 0.9 в точке пересечения.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-arc.mp4" controls width="560"></video>

> **Примечание:**
>
> - `TangentialArc` принимает два **объекта `Line`** (он вычисляет пересечение внутри, чтобы задать центр дуги); не передавайте векторы направления. У его `radius` нет значения по умолчанию, и если забыть его, сразу возникнет `TypeError`.
> - Чтобы нарисовать `Arc` в другом месте, `arc_center=` интуитивнее, чем рисовать его, а затем применять `shift`.
> - Правило изгиба для `ArcBetweenPoints`: когда оба конца находятся на одной высоте и смотреть слева направо, положительный `angle` идёт против часовой стрелки и даёт «долину снизу», а отрицательный `angle` идёт по часовой стрелке и даёт «холм сверху».

### CurvedArrow (в `01-Basic-Shapes-curved.mp4`), CurvedDoubleArrow (в `01-Basic-Shapes-curved.mp4`)

```python
def __init__(self, start_point: Point3DLike, end_point: Point3DLike,
             **kwargs: Any) -> None:  # CurvedArrow / CurvedDoubleArrow
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `start_point` / `end_point` | `Point3DLike` | обязательный | начало / конец изогнутой стрелки |
| `angle` | `float` | `TAU/4` | (наследуется от `ArcBetweenPoints`) угол изгиба: положительный = дуга против часовой стрелки, отрицательный = изгиб в другую сторону |
| `radius` | `float \| None` | `None` | (наследуется) явный радиус; `None` означает вывод из `angle` |
| `**kwargs` | — | — | всё остальное передаётся дуге и наконечнику: `color`, `stroke_width`, …; чтобы изменить форму наконечника, см. [Наконечники стрелок](02b-Arrow-Tips.md) |

> **Возвращает**: объект дуги с наконечником стрелки. У `CurvedDoubleArrow` наконечники на обоих концах, в остальном он полностью совпадает с `CurvedArrow`.

#### Пример: изогнутые стрелки с одним и двумя наконечниками

Три изогнутые стрелки рядом: изгиб по умолчанию (положительный `angle`, прогиб вниз в «долину»), отрицательный `angle`, изгибающий в другую сторону (подъём вверх в «холм»), и `CurvedDoubleArrow` с наконечниками на обоих концах.

```python
from real_time_manim import Scene, CurvedArrow, CurvedDoubleArrow, Text, \
    BLUE, RED, GREEN, YELLOW, GREY_B, UP, TAU, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class CurvedArrowDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01-CurvedArrow / CurvedDoubleArrow", font_size=32, color=YELLOW)
        title.to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # нарисовать заголовок

        ca1 = CurvedArrow([-3.2, 1.4, 0], [3.2, 1.4, 0], color=BLUE, stroke_width=6)   # angle=TAU/4 по умолчанию: прогибается вниз, образуя «долину»
        l1 = Text("CurvedArrow (default angle)", font_size=24, color=GREY_B)
        l1.next_to(ca1, UP, buff=0.1)   # разместить подпись над стрелкой
        win.play(Create(ca1), FadeIn(l1), run_time=0.8)   # нарисовать изогнутую стрелку с изгибом по умолчанию

        ca2 = CurvedArrow([-3.2, -0.4, 0], [3.2, -0.4, 0], angle=-TAU / 4,
                          color=GREEN, stroke_width=6)   # отрицательный angle: изгиб меняется на противоположный (выгибается вверх, образуя «холм»)
        l2 = Text("CurvedArrow(angle=-TAU/4)", font_size=24, color=GREY_B)
        l2.next_to(ca2, DOWN, buff=0.15)   # разместить подпись снизу (кривая высокая в середине и низкая по краям)
        win.play(Create(ca2), FadeIn(l2), run_time=0.8)   # нарисовать изогнутую стрелку с обратным изгибом

        cda = CurvedDoubleArrow([-3.2, -2.3, 0], [3.2, -2.3, 0], color=RED, stroke_width=6)   # наконечники на обоих концах
        l3 = Text("CurvedDoubleArrow", font_size=24, color=GREY_B)
        l3.next_to(cda, UP, buff=0.2)   # разместить подпись внутри «долины» (с вогнутой стороны, чтобы она оставалась на экране)
        win.play(Create(cda), FadeIn(l3), run_time=0.8)   # нарисовать двунаправленную изогнутую стрелку
        win.play(Wait(0.6))   # пауза 0.6 с
        win.close()   # закрыть окно RTM
```

«Что делает этот код»: три изогнутые стрелки располагаются сверху вниз.

- Первая использует значения по умолчанию (`angle=TAU/4`, движение против часовой стрелки) и прогибается вниз в «долину» между двумя концами.
- Вторая получает `angle=-TAU/4`: те же концы, но изгиб меняется на противоположный и выгибается вверх в «холм».
- Третья, `CurvedDoubleArrow`, имеет ту же форму, что и первая, но с дополнительным наконечником на каждом конце, означающим «двустороннюю связь»; её подпись находится с вогнутой стороны «долины».

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-curved.mp4" controls width="560"></video>

> **Примечание:** для прямой стрелки используйте `Arrow` (см. [Линии и стрелки](02-Lines-and-Arrows.md)); `CurvedArrow` — версия «с искривлением», и изгиб определяется только знаком и величиной `angle`. Чтобы сделать изгиб более заметным, увеличьте `angle` (например, до `PI`) или передайте `radius` напрямую.

### Circle, Dot

```python
def __init__(self, radius: float | None = None,
             color: ParsableManimColor = RED, **kwargs: Any) -> None:  # Circle

def __init__(self, point: Point3DLike = ORIGIN, radius: float = 0.08,
             stroke_width: float = 0, fill_opacity: float = 1.0,
             color: ParsableManimColor = WHITE, **kwargs: Any) -> None:  # Dot
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `None` (воспринимается как `1.0`) | (`Circle`) радиус; любое положительное число |
| `color` | `ManimColor` | `RED` | (`Circle`) цвет обводки — обратите внимание, что по умолчанию он **красный**, и по умолчанию **заливки нет** |
| `point` | `Point3DLike` | `ORIGIN` | (`Dot`) центр точки |
| `radius` | `float` | `0.08` | (`Dot`) радиус; `0.12` ~ `0.2` обычно используется для аннотаций |
| `stroke_width` | `float` | `0` | (`Dot`) толщина обводки; по умолчанию обводки нет |
| `fill_opacity` | `float` | `1.0` | (`Dot`) непрозрачность заливки; `<1` даёт полупрозрачную точку |
| `color` | `ManimColor` | `WHITE` | (`Dot`) цвет заливки |

> **Возвращает**: объект окружности / точки. Частые методы `Circle`: `surround(mobject)` (масштабировать, пока объект не будет охвачен), `point_at_angle(angle)` (взять точку на окружности), `Circle.from_three_points(p1, p2, p3)` (окружность через три точки).

#### Пример: `surround` и выбор точки на окружности, красная окружность по умолчанию и три точки

Слева маленькая окружность с помощью `animate.surround()` охватывает квадрат, а на окружности под углом 45° закреплена жёлтая точка; в центре `Circle()` без аргументов показывает «радиус по умолчанию 1, красная обводка»; справа три `Dot` демонстрируют стиль по умолчанию, увеличенную и перекрашенную точку и полупрозрачную точку.

```python
from real_time_manim import Scene, Circle, Dot, Square, Text, GREEN, BLUE, \
    YELLOW, ORANGE, TEAL, GREY_B, UP, DOWN, LEFT, RIGHT, DEGREES, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class CircleDotDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01-Circle / Dot", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # нарисовать заголовок

        # —— Circle.surround(): масштабировать окружность, пока она не охватит любой объект ——
        sq = Square(side_length=1.3, color=GREEN, fill_opacity=0.4).shift(LEFT * 4.2)   # квадрат, который нужно охватить
        cir = Circle(radius=0.55, color=BLUE, stroke_width=7).shift(LEFT * 4.2 + UP * 1.7)   # изначально окружность его не охватывает
        l1 = Text("Circle.surround()", font_size=24, color=GREY_B)
        l1.next_to(sq, DOWN, buff=0.5)   # разместить подпись под квадратом
        self.add(sq)   # сначала статически добавить квадрат в сцену
        win.play(FadeIn(cir), run_time=0.5)   # сначала показать маленькую окружность, которая ничего не охватывает
        win.play(cir.animate.surround(sq), run_time=0.8)   # окружность перемещается и масштабируется, пока не охватит квадрат впритык (с запасом 1.2x)
        win.play(FadeIn(l1), run_time=0.3)   # плавно показать подпись
        pdot = Dot(cir.point_at_angle(45 * DEGREES), radius=0.07, color=YELLOW)   # взять точку под углом 45° на окружности
        win.play(FadeIn(pdot), run_time=0.3)   # отметить эту точку на окружности

        # —— Circle по умолчанию: radius=None означает 1, color=RED ——
        red_c = Circle().shift(RIGHT * 3.0)   # по умолчанию: радиус 1, красная обводка
        l2 = Text("Circle() default: r=1, RED", font_size=24, color=GREY_B)
        l2.next_to(red_c, DOWN, buff=0.35)   # разместить подпись под красной окружностью
        win.play(Create(red_c), FadeIn(l2), run_time=0.7)   # нарисовать красную окружность по умолчанию

        # —— Dot: point / radius / color / fill_opacity ——
        d1 = Dot(point=[0.6, -2.5, 0])   # по умолчанию: радиус 0.08, белая заливка
        d2 = Dot(point=[2.2, -2.5, 0], radius=0.2, color=ORANGE)   # более крупная оранжевая точка
        d3 = Dot(point=[3.8, -2.5, 0], radius=0.12, color=TEAL, fill_opacity=0.5)   # полупрозрачная бирюзовая точка
        l3 = Text("Dot(radius=...)", font_size=24, color=GREY_B)
        l3.next_to(d2, DOWN, buff=0.4)   # разместить подпись под средней точкой (чтобы не пересекалась с подписью красной окружности)
        win.play(FadeIn(d1), FadeIn(d2), FadeIn(d3), run_time=0.5)   # плавно показать все три точки вместе
        win.play(FadeIn(l3), run_time=0.3)   # плавно показать подпись
        win.play(Wait(0.6))   # пауза 0.6 с
        win.close()   # закрыть окно RTM
```

«Что делает этот код»: кадр делится на три блока слева направо.

- Слева сначала появляется квадрат, сверху возникает маленькая окружность, которая «ничего не охватывает», затем `surround()` перемещает и масштабирует окружность, пока она не охватит квадрат впритык (оставляя стандартный запас 1.2x); после этого `point_at_angle(45°)` отмечает точку на окружности жёлтым.
- В центре `Circle()` вызывается вообще без аргументов, показывая вид по умолчанию: «радиус 1, красная обводка, без заливки».
- Справа три точки идут слева направо: белая точка по умолчанию, более крупная перекрашенная оранжевая точка и полупрозрачная бирюзовая точка.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-circle_dot.mp4" controls width="560"></video>

> **Примечание:**
>
> - У `Circle` по умолчанию **нет заливки**, только обводка; для залитой окружности вызовите `.set_fill(colour, opacity)` самостоятельно.
> - Цвет `Circle` по умолчанию — **красный**, поэтому не путайте его с «белым по умолчанию».
> - Радиус `Dot` по умолчанию всего 0.08, что на кадре 1080p очень мало; для концов и аннотаций узлов начинайте с `radius=0.12`.

---

См. также: [Продвинутые базовые фигуры](01b-Basic-Shapes-Advanced.md) · [Линии и стрелки](02-Lines-and-Arrows.md) · [Многоугольники и звёзды](03-Polygons-and-Stars.md) · [Стили VMobject](07-VMobject-Styles.md)