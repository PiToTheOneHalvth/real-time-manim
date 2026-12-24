# Create и семейство рисования: Create / Write / DrawBorderThenFill / ShowPartial

В этом разделе рассматриваются классы, относящиеся к категории «нарисовать штрих за штрихом»: все они отслеживают векторный путь и создают объект из ничего.

- `Create`: самая стандартная анимация рисования.
- `Write`: наиболее часто используемая вступительная анимация.
- `DrawBorderThenFill`: хорошо подходит для фигур, имеющих заливку.
- `ShowPartial`: их общий абстрактный базовый класс.

## Параметры

### `Create`

```python
Create(mobject, run_time=1.0, lag_ratio=1.0, **kwargs)
```

Наследует `Create(Animation)` (собственная реализация RTM, `real_time_manim/animations/create.py`; **не** является подклассом `ShowPartial`). Он постепенно рисует **от начала до конца** вдоль векторного пути — самая стандартная «рисующая» анимация. Версия RTM **не выполняет проверку типов**; значение по умолчанию `lag_ratio=1.0` заставляет несколько подштрихов завершаться **один за другим**.

> **Обновление от 2026-10-17 · импорт**: сигнатура на этой странице описывает **собственный** `Create` из RTM, который необходимо импортировать через `from real_time_manim.vulkan_bind import Create` (или `real_time_manim.animations`).
>
> Пример кода импортирует из **верхнего уровня** `real_time_manim`, поэтому получает **встроенную версию ManimCE 0.21**:
>
> - `Create(ShowPartial)`
> - `introducer` зафиксирован на `True`
> - для невекторных объектов возникает `TypeError`
>
> Обе версии имеют одинаковое имя, одинаковые параметры и одинаковое использование; примеры не зависят от этого различия.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(обязательно) | объект для рисования. **принимает** любой `VMobject`: `Square`/`Circle`/`Text`/`MathTex`/`Arrow`…; собственная версия RTM не выполняет проверку типов, поэтому обычный `Mobject` также создаётся (картинка всё равно продвигается штрих за штрихом) |
| `run_time` | `float` | `1.0` | количество секунд, необходимое для завершения рисования; **принимает** любое положительное число |
| `lag_ratio` | `float` | `1.0` | коэффициент смещения подштрихов; **принимает** `0`~`1`, `1.0` = рисовать один за другим, `0` = все штрихи растут одновременно |
| `introducer` | `bool` | `False` | добавить объект в сцену перед воспроизведением. Собственный `Create` из RTM **не фиксирует** этот параметр (используется значение по умолчанию `False` от `Animation`; явная передача `True` действует). Пример явно передаёт `True`, поэтому обе версии эквивалентны |
| rest | — | — | наследует `rate_func`/`remover`/`name`/`suspend_mobject_updating`/`reverse_rate_function`/`use_override` от `Animation` (см. [Жизненный цикл и общие параметры](../Общее/01-Жизненный-цикл-анимации-и-общие-параметры-конструктора.md)) |

> **Возвращает**: экземпляр `Create`.

#### Пример: все общие параметры, буквы рисуются одна за другой благодаря lag_ratio

Один Text принимает весь набор общих параметров `Animation`: `lag_ratio=0.3` заставляет буквы смещаться и появляться одна за другой, а остальные называются по одному.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01-Create", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        l1 = Text("Create(mobject, lag_ratio=0.3, introducer=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.1, rate_func=smooth, remover=False, ...)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # two-line "Create" signature label
        obj1 = Text("Create", font_size=52, color=BLUE).next_to(lab1, DOWN, buff=0.7)   # the letters drawn stroke by stroke
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # label fades in from below
        win.play(
            Create(obj1,                               # parameter "mobject"
                   lag_ratio=0.3,                      # parameter "lag_ratio": letters are drawn one after another
                   introducer=True,                    # parameter "introducer"
                   run_time=2.1,                       # parameter "run_time"
                   rate_func=smooth,                   # parameter "rate_func"
                   remover=False,                      # parameter "remover": kept after drawing
                   name="Create(Text)",                # parameter "name"
                   suspend_mobject_updating=True,      # parameter "suspend_mobject_updating"
                   reverse_rate_function=False,        # parameter "reverse_rate_function"
                   use_override=True),                 # parameter "use_override"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Что делает этот код: он передаёт весь набор общих параметров `Animation` в `Create` за один раз; обратите особое внимание на `lag_ratio=0.3`.

- `lag_ratio=0.3`: каждая буква Text рисуется со смещением 30% по очереди (по умолчанию `1.0` — одна за другой, а `0` — все штрихи растут одновременно).
- `rate_func=smooth`: в завершении есть смягчение.
- `remover=False`: буквы остаются на экране после рисования.
- `introducer=True`: объект не нужно добавлять в сцену вручную перед воспроизведением.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-create.mp4" controls width="560"></video>

### `Write`

```python
Write(mobject, rate_func=linear, reverse=False, run_time=None, lag_ratio=None, **kwargs)
```

Наследует `Write(DrawBorderThenFill) ← DrawBorderThenFill(Animation)`. Он имитирует «письмо от руки / рисование от руки»: сначала обводит контур, затем заливает, появляясь штрих за штрихом — наиболее часто используемая вступительная анимация; `Text`, `Tex`, `MathTex` и любой `VMobject` работают.

Скорость по умолчанию — `linear`. `run_time` и `lag_ratio` по умолчанию равны `None` и выбираются автоматически из сложности объекта (`run_time=1` при `length < 15`, иначе `2`; `lag_ratio = min(4/length, 0.2)`); укажите их явно, и ваши значения победят. `reverse=True` превращает это в «письмо в обратном порядке» и автоматически устанавливает `remover=True`, `introducer=False`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | —(обязательно) | объект для написания |
| `rate_func` | `Callable` | `linear` | **не рекомендуется менять**: именно постоянная скорость соответствует интуиции письма от руки |
| `reverse` | `bool` | `False` | `True` пишет в обратном порядке и по умолчанию использует `remover=True` (удаляется после написания) |
| `run_time` | `float \| None` | `None` | **принимает** любое положительное число; если не передан, выбирается из длины как `1` или `2` |
| `lag_ratio` | `float \| None` | `None` | **принимает** `0`~`1`; если не передан, равно `min(4/max(1,length), 0.2)` |
| rest | — | — | общие параметры `Animation` + `stroke_width=2`/`stroke_color=None` из `DrawBorderThenFill` |

> **Возвращает**: экземпляр `Write`.

#### Пример: рукописное письмо с постоянной скоростью linear, переопределяющее автоматические run_time / lag_ratio

«Hello Manim» пишется с помощью `Write`, где `run_time=1.5` / `lag_ratio=0.2` переопределяют значение по умолчанию, основанное на длине.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01-Write", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        l3 = Text("Write(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.4, lag_ratio=0.2, stroke_width=2, ...)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # two-line "Write" signature label
        obj2 = Text("Hello Manim", font_size=48, color=GREEN).next_to(lab2, DOWN, buff=0.7)   # the text being written
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # label fades in from below
        win.play(
            Write(obj2,                                # parameter "vmobject"
                  rate_func=linear,                    # parameter "rate_func": constant-speed handwriting
                  reverse=False,                       # parameter "reverse": write in forward order
                  run_time=2.4,                        # parameter "run_time": overrides the automatic value
                  lag_ratio=0.2,                       # parameter "lag_ratio": overrides the automatic value
                  stroke_width=2,                      # parameter "stroke_width"
                  stroke_color=None),                  # parameter "stroke_color"
            run_time=2.4,
        )
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Что делает этот код: `Write(obj2, rate_func=linear, run_time=1.5, lag_ratio=0.2, ...)` сначала обводит контур, затем заливает, записывая «Hello Manim» штрих за штрихом. Только постоянная скорость `linear` выглядит как письмо от руки; явная передача `run_time` / `lag_ratio` переопределяет логику по умолчанию, основанную на длине (см. примечание).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-write.mp4" controls width="560"></video>

> Примечание: когда `run_time` / `lag_ratio` не переданы, `Write` выбирает их из количества букв (`length<15` → `run_time=1`, иначе `2`; `lag_ratio=min(4/max(1,length), 0.2)`) — передайте их явно, чтобы точно контролировать; пример делает именно это.

### `DrawBorderThenFill`

```python
DrawBorderThenFill(mobject, run_time=2.0, stroke_width=2, stroke_color=None,
                   rate_func=double_smooth, introducer=True, **kwargs)
```

Наследует `DrawBorderThenFill(Animation)` (собственная реализация RTM). Это **двухэтапная анимация, которая сначала рисует контур, а затем показывает заливку**, и она также является непосредственным родителем `Write`; но у неё нет собственной логики автоматического `lag_ratio`, и она не подразделяет штрих за штрихом, поэтому подходит для появления «фигуры с заливкой» целиком. Собственная версия RTM **не выполняет проверку типов**.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(обязательно) | векторный объект, анимируемый; собственная версия RTM не выполняет проверку типов |
| `run_time` | `float` | `2` | общая длительность (разделяемая двумя этапами). **принимает** любое положительное число |
| `rate_func` | `Callable` | `double_smooth` | каждый из двух этапов получает один проход сглаживания, давая ощущение «пауза, затем заливка»; **не рекомендуется менять** |
| `stroke_width` | `float` | `2` | ширина контура на первом этапе. **принимает** любое положительное число |
| `stroke_color` | `str \| None` | `None` | цвет контура; при значении `None` берётся собственный цвет обводки объекта (или его цвет заливки, если обводки нет) |
| `introducer` | `bool` | `True` | добавить в сцену перед воспроизведением (собственная версия RTM делает его явным параметром, по умолчанию `True`, и `False` можно передать) |
| rest | — | — | общие параметры `Animation` |

> **Возвращает**: экземпляр `DrawBorderThenFill`.

#### Пример: синий контур stroke_width=6 + заливка с запинкой double_smooth

Оранжевый сплошной квадрат проходит оба этапа: сначала обводится толстый контур с `stroke_width=6`, `stroke_color=BLUE`, затем следует пауза перед заливкой оранжевым.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderFillDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01-DrawBorderThenFill", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        l5 = Text("DrawBorderThenFill(vmobject, run_time=2.9,",
                  font_size=30, color=GREY_B)
        l6 = Text("    rate_func=double_smooth, stroke_width=6,",
                  font_size=30, color=GREY_B)
        l7 = Text("    stroke_color=BLUE, introducer=True)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # three-line signature label
        obj3 = (Square(side_length=1.8, color=ORANGE)
                .set_fill(ORANGE, 1.0).next_to(lab3, DOWN, buff=0.6))   # the filled orange square
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # label fades in from below
        win.play(
            DrawBorderThenFill(                        # parameter "vmobject"
                obj3,
                run_time=2.9,                          # parameter "run_time"
                rate_func=double_smooth,               # parameter "rate_func": one smoothing pass per stage
                stroke_width=6,                        # parameter "stroke_width": a thicker outline
                stroke_color=BLUE,                     # parameter "stroke_color": a blue outline
                introducer=True),                      # parameter "introducer"
            run_time=2.9,
        )
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Что делает этот код: два этапа — `DrawBorderThenFill` сначала обводит контур квадрата синей линией с `stroke_width=6` (`stroke_color=BLUE`), `double_smooth` заставляет его делать паузу между двумя этапами, затем появляется оранжевая заливка. В отличие от `Write`, он не подразделяет штрих за штрихом; весь контур появляется за один раз.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-border_fill.mp4" controls width="560"></video>

### `ShowPartial` (абстрактный базовый класс, не рекомендуется использовать напрямую)

```python
ShowPartial(mobject, **kwargs)
```

Наследует `ShowPartial(Animation)` (**это класс ManimCE**: `ShowPartial` отсутствует в списке экспорта собственных 39 анимаций RTM, поэтому он поставляется со встроенным ManimCE, импортируемым из верхнего уровня `real_time_manim`).

Это **абстрактный базовый класс**, и в CE он является родителем анимаций, которые «показывают только часть штриха каждый кадр» (`Create`, `ShowPassingFlash`). При конструировании он проверяет, есть ли у объекта метод `pointwise_become_partial`, и если его нет, вызывает `TypeError`.

Прямое создание экземпляра при воспроизведении выдаёт `NotImplementedError("Please use Create or ShowPassingFlash")`, поэтому **пользователям не следует использовать его напрямую**; он приведён здесь только для объяснения цепочки наследования на стороне CE.

**Собственные** `Create` / `ShowPassingFlash` из RTM **не** являются его подклассами (каждый напрямую наследует `Animation`). Под RTM его фактически можно воспроизвести, передав напрямую: `real_time_manim/compat.py` патчит `_get_bounds`, выполняя рендеринг с границами в стиле Create.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `VMobject \| OpenGLVMobject \| OpenGLSurface` | —(обязательно) | анимируемый объект |
| rest | — | — | общие параметры `Animation` (у этого класса нет дополнительных параметров) |

> **Возвращает**: экземпляр `ShowPartial` (**не воспроизводите его напрямую**, используйте `Create` / `ShowPassingFlash`).

#### Пример: прямой запуск абстрактного базового класса, круг рисуется вдоль своего пути

`ShowPartial(obj4, run_time=1.3, introducer=True)` создаётся и воспроизводится один раз, чтобы увидеть эффект «рисования части», общий с `Create` (воспроизводимый под RTM благодаря патчу совместимости).

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShowPartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01-ShowPartial", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title

        l8 = Text("ShowPartial(mobject, run_time=2.1, introducer=True)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # signature label
        obj4 = Circle(radius=0.7, color=GREEN).next_to(l8, DOWN, buff=0.7)   # the circle drawn frame by frame
        win.play(FadeIn(l8, shift=DOWN), run_time=0.9)   # label fades in from below
        win.play(
            ShowPartial(obj4,                          # parameter "mobject"
                        run_time=2.1,                  # parameter "run_time"
                        introducer=True),              # parameter "introducer"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

Что делает этот код: абстрактный базовый класс `ShowPartial(obj4, run_time=1.3)` воспроизводится напрямую — зелёный круг рисуется вдоль своего пути от начальной точки до конечной, то же семейство, что и `Create`; его ценность в том, что он является родителем `Create` / `ShowPassingFlash`, поэтому обычный код не должен использовать его напрямую.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-showpartial.mp4" controls width="560"></video>

---

См. также: [Жизненный цикл и общие параметры](../Общее/01-Жизненный-цикл-анимации-и-общие-параметры-конструктора.md) · [Обратное удаление](02-Обратное-удаление-Uncreate-Unwrite-Add.md) · [Раскрытие подмножеств](03-Раскрытие-submobject-по-одному-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md)
