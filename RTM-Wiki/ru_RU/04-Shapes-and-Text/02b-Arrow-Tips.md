# Линии и стрелки (2): базовый класс наконечника и семь форм наконечников стрелок

Продолжая [Линии и стрелки (1)](02-Lines-and-Arrows.md): `TipableVMobject` — базовый класс каждого объекта, который «может принимать наконечник стрелки» (`Line` / `Arrow` / `Arc` / `Circle` все наследуют его). На этой странице сначала рассматриваются три параметра его конструктора и два метода `add_tip` / `get_tip`, затем приводятся семь сменных форм наконечников (`mobject/geometry/tips.py`).

Наконечники — это пользовательские кривые, проходящие через общий резервный путь bezier, — базовый класс наконечника и семь форм наконечников стрелок проверены рендерингом (2026-10-11), и оба примера на этой странице отрендерены и проверены.

## Параметры

### TipableVMobject: tip_length / add_tip / get_tip

```python
def __init__(self, tip_length: float = 0.35,
             normal_vector: Vector3DLike = [0, 0, 1],
             tip_style: dict | None = None, **kwargs: Any) -> None:  # TipableVMobject

def add_tip(self, tip: ArrowTip | None = None,
            tip_shape: type[ArrowTip] | None = None,
            tip_length: float | None = None,
            tip_width: float | None = None,
            at_start: bool = False) -> Self:  # TipableVMobject.add_tip

def get_tip(self) -> VMobject:  # TipableVMobject.get_tip
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `tip_length` | `float` | `0.35` | длина наконечника (задаётся при создании; `add_tip(tip_length=)` может её переопределить) |
| `normal_vector` | `array-like` | `OUT` (`[0,0,1]`) | нормальный вектор плоскости, в которой лежит наконечник; **не изменяйте** |
| `tip_style` | `dict \| None` | `None` | словарь переопределений стиля наконечника; обычно оставляют `None` |
| `tip` | `ArrowTip \| None` | `None` | (`add_tip`) передать **готовый экземпляр наконечника** напрямую — выбирайте что-то одно из этого и `tip_shape` |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | (`add_tip`) передать **сам класс** (без скобок), например `ArrowSquareTip` |
| `tip_length` | `float \| None` | `None` | (`add_tip`) переопределить длину наконечника, заданную при создании |
| `tip_width` | `float \| None` | `None` | (`add_tip`) переопределить ширину наконечника |
| `at_start` | `bool` | `False` | `True` = установить наконечник на **начальном** конце (по умолчанию он ставится на дальнем конце) |

> **Возвращает**: `add_tip(...)` возвращает сам объект (поддерживает цепочки вызовов, работает с `.animate`); `get_tip()` возвращает объект наконечника — обратите внимание, он принимает **никаких аргументов** (это не `get_tip(0)`), а при двух наконечниках возвращает дальний; чтобы получить все сразу, используйте `get_tips()` (возвращаются в порядке установки). `TipableVMobject` обычно не создают напрямую; вместо этого вызывайте его методы у готового объекта, например `Line` / `Arc`.

#### Пример: установка, получение и замена наконечников на линиях и дугах

Пять строк:

- первая — голая линия **без наконечника**;
- вторая создаётся с `tip_length=0.6`, затем `add_tip()` устанавливает наконечник, а `get_tip()` получает его обратно и окрашивает в жёлтый (доказывая, что он получен);
- третья устанавливает наконечник на левом конце с `at_start=True`;
- четвёртая передаёт готовый квадратный наконечник через `tip=`;
- справа у дуги также установлен наконечник на хвосте.

```python
from real_time_manim import Scene, Line, Arc, Text, \
    BLUE, RED, GREEN, TEAL, YELLOW, GREY_B, UP, DOWN, PI, \
    ArrowSquareTip, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipsBaseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену «self» к окну RTM «win»
        title = Text("02b-add_tip / get_tip / tip_length", font_size=30, color=YELLOW)
        title.to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        # —— у линий по умолчанию нет наконечника, add_tip() устанавливает его на месте ——
        ln1 = Line([-5.5, 2.0, 0], [0.5, 2.0, 0], color=BLUE, stroke_width=7)   # у Line по умолчанию нет наконечника
        c1 = Text("Line (no tip yet)", font_size=22, color=GREY_B).next_to(ln1, DOWN, buff=0.15)
        win.play(Create(ln1), FadeIn(c1), run_time=0.6)   # нарисовать голую линию + подпись

        # —— tip_length задаётся при создании; get_tip() получает объект наконечника обратно ——
        ln2 = Line([-5.5, 0.75, 0], [0.5, 0.75, 0], color=RED, stroke_width=7, tip_length=0.6)   # задать tip_length при создании
        c2 = Text("tip_length=0.6 + add_tip() + get_tip()", font_size=20, color=GREY_B)
        c2.next_to(ln2, DOWN, buff=0.15)   # подпись снизу
        win.play(Create(ln2), run_time=0.5)   # сначала нарисовать голую линию
        win.play(ln2.animate.add_tip(), run_time=0.5)   # установить наконечник с tip_length=0.6
        tip = ln2.get_tip()   # получить обратно только что установленный наконечник (get_tip не принимает аргументов)
        win.play(tip.animate.set_color(YELLOW), FadeIn(c2), run_time=0.4)   # окрасить наконечник в жёлтый, чтобы доказать, что он получен

        # —— at_start: установить наконечник на начальном конце ——
        ln3 = Line([-5.5, -0.5, 0], [0.5, -0.5, 0], color=GREEN, stroke_width=7)   # начало слева
        c3 = Text("add_tip(at_start=True)", font_size=22, color=GREY_B).next_to(ln3, DOWN, buff=0.15)
        win.play(Create(ln3), run_time=0.4)   # сначала нарисовать голую линию
        win.play(ln3.animate.add_tip(at_start=True), FadeIn(c3), run_time=0.5)   # установить наконечник на левом конце

        # —— tip=: передать готовый экземпляр наконечника напрямую ——
        ln4 = Line([-5.5, -1.75, 0], [0.5, -1.75, 0], color=TEAL, stroke_width=7)   # сейчас установим квадратный наконечник
        c4 = Text("add_tip(tip=ArrowSquareTip(...))", font_size=18, color=GREY_B)
        c4.next_to(ln4, DOWN, buff=0.15)   # подпись снизу
        win.play(Create(ln4), run_time=0.4)   # сначала нарисовать голую линию
        win.play(ln4.animate.add_tip(tip=ArrowSquareTip(length=0.42)), FadeIn(c4), run_time=0.5)   # установить готовый экземпляр квадратного наконечника

        # —— любая дуга тоже может принять наконечник (наконечник стрелки на хвосте дуги) ——
        arc = Arc(radius=1.1, start_angle=-PI / 4, angle=PI / 2, color=YELLOW, stroke_width=7)
        arc.shift([4.6, 1.0, 0])   # дуга в правом верхнем углу
        c5 = Text("arc.add_tip(tip_length=0.3)", font_size=22, color=GREY_B).move_to([4.6, -0.6, 0])
        win.play(Create(arc), run_time=0.5)   # сначала нарисовать дугу
        win.play(arc.animate.add_tip(tip_length=0.3), FadeIn(c5), run_time=0.5)   # установить наконечник на хвосте дуги + подпись
        win.play(Wait(0.6))   # пауза 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: первые четыре строки демонстрируют четыре способа использования `add_tip`.

- У голой линии нет наконечника.
- Наконечник длиной `0.6`, зафиксированной при создании (`get_tip()` получает его и окрашивает в жёлтый, так что видно, что он «был получен»).
- `at_start=True` устанавливает наконечник на другом конце.
- `tip=ArrowSquareTip(...)` устанавливает готовый экземпляр.

Правая часть показывает, что «наконечники бывают не только у линий»: у `Arc` появляется наконечник на хвосте, а подпись указывает `tip_length=0.3`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tips_base.mp4" controls width="560"></video>

> **Примечание:**
>
> - `get_tip()` принимает **никаких аргументов** (любая старая справка с `get_tip(0)` ошибочна); для всех наконечников используйте `get_tips()`.
> - `tip=` принимает **экземпляр**, а `tip_shape=` — **класс**: пишите `tip_shape=ArrowSquareTip` без скобок, а `tip=ArrowSquareTip(length=0.42)` — со скобками.
> - Когда одновременно присутствуют `tip_length` при создании и `add_tip(tip_length=)`, приоритет имеет последний.
> - `Line` по умолчанию голая и без наконечника; `Arrow` — это тот объект, который поставляется с наконечником; не ждите, что у `Line` наконечник появится сам по себе.

### Семь форм наконечников: допустимые значения для tip_shape

```python
StealthTip(fill_opacity=1, stroke_width=3, length=0.175, start_angle=PI, **kwargs)
ArrowTriangleTip(fill_opacity=0, stroke_width=3, length=0.35, width=0.35, start_angle=PI, **kwargs)
ArrowTriangleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowCircleTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowCircleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowSquareTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowSquareFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `fill_opacity` | `float` | полый `0` / залитый `1` | залит ли он; обратите внимание, `StealthTip` по умолчанию **залит** (`1`) |
| `stroke_width` | `float` | полый `3` / залитый `0` | ширина обводки, дополняющая заливку |
| `length` | `float` | `0.35` (`0.175` для `StealthTip`) | длина наконечника; в залитых версиях передаётся через `**kwargs` (проверено: `ArrowTriangleFilledTip(length=0.5)` работает) |
| `width` | `float` | `0.35` | ширина наконечника; только `ArrowTriangleTip` указывает её явно, остальные формы — «длина равна ширине» или принимают её через `**kwargs` |
| `start_angle` | `float` | `PI` | ориентация наконечника (радианы); **не изменяйте** |

> **Возвращает**: сам класс наконечника (подкласс `ArrowTip`; `ArrowTip` наследует `VMobject`). Семь форм идут парами — полые версии имеют `fill_opacity=0 + stroke_width=3`, а залитые — `fill_opacity=1 + stroke_width=0`; единственное исключение — `StealthTip`: у неё нет парной полой версии, она поставляется залитой и является более короткой и маленькой.

#### Пример: построчное сравнение семи наконечников

Семь синих стрелок с одинаковыми параметрами (`buff=0`, `stroke_width=6`), у каждой меняется только `tip_shape=`, а справа по вертикали перечислены имена классов. Обратите внимание: `tip_shape` принимает **класс** (без скобок); `StealthTip` — короткий залитый наконечник, а три группы `Arrow*Tip` образуют пары из полой и залитой версий.

```python
from real_time_manim import Scene, Arrow, Text, \
    StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip, \
    ArrowCircleTip, ArrowCircleFilledTip, ArrowSquareTip, ArrowSquareFilledTip, \
    YELLOW, GREY_B, UP, RIGHT, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipShapesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену «self» к окну RTM «win»
        title = Text("02b-7 tip shapes (tip_shape=...)", font_size=30, color=YELLOW)
        title.to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # написать заголовок

        names = ["StealthTip", "ArrowTriangleTip", "ArrowTriangleFilledTip",
                 "ArrowCircleTip", "ArrowCircleFilledTip",
                 "ArrowSquareTip", "ArrowSquareFilledTip"]   # имена семи классов наконечников
        shapes = [StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
                  ArrowCircleTip, ArrowCircleFilledTip,
                  ArrowSquareTip, ArrowSquareFilledTip]   # сами семь классов (передавайте классы, а не экземпляры)
        ys = [2.6, 1.7, 0.8, -0.1, -1.0, -1.9, -2.8]   # y-координаты семи строк
        for name, shape, y in zip(names, shapes, ys):   # рисовать построчно: стрелка + имя класса справа
            a = Arrow([-5.2, y, 0], [2.2, y, 0], buff=0, stroke_width=6,
                      tip_shape=shape)   # tip_shape принимает «класс», без скобок
            lab = Text(name, font_size=22, color=GREY_B).next_to(a, RIGHT, buff=0.3)
            win.play(Create(a), FadeIn(lab), run_time=0.45)   # нарисовать стрелку + подпись с именем класса
        win.play(Wait(0.6))   # пауза 0.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: `zip` сопоставляет три списка — имена классов, классы и y-координаты — и проходит циклом по семи строкам; каждая строка — синяя стрелка с одинаковыми параметрами, единственная переменная — `tip_shape=`, а имя класса закреплено справа. Они сравниваются с первого взгляда: `StealthTip` залит и имеет самый короткий наконечник; группы «треугольник / круг / квадрат» каждая ставит полую версию (тонкая обводка) сверху, а залитую (сплошную) — снизу.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tip_shapes.mp4" controls width="560"></video>

> **Примечание**: `tip_shape=` принимает **класс, а не экземпляр** — если вы написали `tip_shape=ArrowSquareTip()` (со скобками), следует перейти на `tip=ArrowSquareTip(...)`. Чтобы изменить стандартный наконечник `Arrow` на какую-то форму, просто используйте `Arrow(..., tip_shape=...)` (именно это и делает данный пример); при массовой смене стилей проще всего сохранить `tip_shape` в переменной и передавать её.

---

См. также: [Линии и стрелки](02-Lines-and-Arrows.md) · [Углы и выноски](04-Angles-and-Callout-Boxes.md) · [Стили VMobject](07-VMobject-Styles.md)