# Обратное удаление: Uncreate / Unwrite / Add

В этом разделе описаны классы, относящиеся к «обратному удалению»:

- `Uncreate`: `Create`, воспроизведённый в обратном направлении.
- `Unwrite`: имитирует стирание текста вручную.
- `Add`: анимированная версия «помещения в сцену» — ничего не стирает, но, как и два предыдущих, управляет появлением и исчезновением объектов на сцене через анимацию и может выстраиваться в последовательность на таймлайне.

## Параметры

### `Uncreate`

```python
Uncreate(mobject, run_time=1.0, lag_ratio=1.0, remover=True,
         rate_func=None, reverse_rate_function=True, **kwargs)
```

Наследует `Uncreate(Create)`. Это `Create`, воспроизведённый в обратном направлении: он **стирает вдоль пути в обратном порядке** уже нарисованный объект и по умолчанию удаляет объект со сцены по завершении. Отличие от `FadeOut`: это «обратная перерисовка», которая показывает путь обводки, тогда как `FadeOut` плавно уменьшает прозрачность всего объекта.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(required) | векторный объект для стирания |
| `reverse_rate_function` | `bool` | `True` | воспроизведение в обратном направлении. С 2026-10-16 по умолчанию используется кривая CE `smooth(1-t)` (этот параметр можно передать явно); это больше не линейный реверс |
| `remover` | `bool` | `True` | удалять со сцены по завершении; **не рекомендуется** менять на `False` (после стирания оставаться на сцене обычно нежелательно) |
| `introducer` | `bool` | `False` | версия RTM **принимает** его (используется значение по умолчанию `False` из `Animation`; явная передача `True` работает) |
| `run_time` / `lag_ratio` | `float` | `1.0` / `1.0` | те же значения по умолчанию, что и в `Create` |
| остальное | — | — | общие параметры `Create`/`Animation` (`rate_func=smooth` и т.д.) |

> **Возвращает**: экземпляр `Uncreate`.

#### Пример: сначала нарисовать, затем стереть в обратном направлении вдоль пути

Сначала `Create` рисует синий квадрат, затем пять параметров `Uncreate` называются по одному, чтобы воспроизвести его в обратном направлении и стереть, удаляя со сцены по завершении.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UncreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("02-Uncreate", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        l1 = Text("Uncreate(mobject, reverse_rate_function=True, remover=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         lag_ratio=1.0, run_time=2.0, rate_func=smooth)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # двухстрочная метка с сигнатурой "Uncreate"
        sq = Square(side_length=1.6, color=BLUE).next_to(lab1, DOWN, buff=0.6)   # синий квадрат, который сначала рисуем, а затем стираем
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # метка появляется снизу с затуханием
        win.play(Create(sq, run_time=1.7), run_time=1.7)   # сначала рисуем квадрат
        win.play(
            Uncreate(sq,                            # параметр "mobject"
                     reverse_rate_function=True,    # параметр "reverse_rate_function": воспроизведение в обратном направлении
                     remover=True,                  # параметр "remover": удаляется со сцены после стирания
                     lag_ratio=1.0,                 # параметр "lag_ratio"
                     run_time=2.0,                  # параметр "run_time"
                     rate_func=smooth),             # параметр "rate_func"
            run_time=2.0,
        )
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

«Что делает этот код»: сначала `Create(sq, run_time=1.0)` полностью рисует синий квадрат, затем `Uncreate(sq, reverse_rate_function=True, remover=True, lag_ratio=1.0, run_time=1.2, rate_func=smooth)` стирает его обратно вдоль того же пути — на экране он «исчезает штрих за штрихом», и после стирания весь квадрат покидает сцену. Обратное воспроизведение обеспечивается `reverse_rate_function=True` (это значение по умолчанию; здесь оно указано явно для наглядности).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-uncreate.mp4" controls width="560"></video>

### `Unwrite`

```python
Unwrite(mobject, rate_func=linear, reverse=True, run_time=1.0, **kwargs)
```

Наследует `Unwrite(Write) ← DrawBorderThenFill(Animation)`. Он имитирует стирание текста/фигур вручную: изображение переходит **из полного → в отсутствующее** (`_apply_two_phase` вручную вычисляет `rate_func(1 - sub_alpha)`).

`reverse` определяет только **с какого конца стирать** — `True` (по умолчанию) стирает последний submobject первым, `False` начинает с первого submobject. `run_time` **явно по умолчанию равен `1.0`** (версия RTM не использует «выбор из длины», как в `Write`), а `lag_ratio` по-прежнему выбирается автоматически как `min(4/length, 0.2)`, если не передан.

Унаследованный `DrawBorderThenFill.interpolate` **читает `reverse_rate_function`** (сначала инвертирует `alpha`, затем передаёт его в вышеописанное обратное вычисление), поэтому передача `True` ещё раз переворачивает изображение.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(required) | объект для стирания |
| `rate_func` | `Callable` | `linear` | **не рекомендуется менять**: стирание с постоянной скоростью лучше всего соответствует интуитивному «стиранию вручную» |
| `reverse` | `bool` | `True` | `True`: стирать с последнего submobject; `False`: с первого. В версии RTM `reverse` **больше не тянет за собой `remover`** (`remover` находится на следующей строке) |
| `run_time` | `float` | `1.0` | **принимает** любое положительное число. Версия RTM **жёстко задаёт значение по умолчанию `1.0`** и не выбирает из длины |
| `lag_ratio` | `float \| None` | `None` (→ automatic) | **принимает** `0`~`1`; если не передан, равен `min(4/max(1,length), 0.2)` |
| `remover` | `bool` | `False` | В версии RTM он **всегда `False`** по умолчанию и **больше не связан с `reverse`**. На стороне RTM прогресс обводки/submobject устанавливается в 0, поэтому объект становится невидимым, но у `Unwrite` нет собственного `clean_up_from_scene` (в базовом классе `pass`), поэтому **он не отсоединяется от сцены по завершении** — даже явная передача `remover=True` не может его отсоединить, меняется только значение атрибута |
| `reverse_rate_function` | `bool` | `False` | измерено, что **работает** (унаследованный `DrawBorderThenFill.interpolate` сначала инвертирует по нему `alpha`, а затем передаёт в обратное вычисление): значение по умолчанию `False` = стирание из полного в отсутствующее; передача `True` переворачивает ещё раз, так что изображение возвращается к «из ничего в полное». В версии RTM по умолчанию `False`, в ManimCE — `True` (эти значения противоположны); готовый `unwrite` на этой странице использует **версию CE, импортированную на верхнем уровне** (см. примечание об «импорте» выше), поэтому он покадрово совпадает с CE и не подразумевает, что промежуточные кадры версии RTM тоже совпадают покадрово |
| остальное | — | — | общие параметры `Write`/`DrawBorderThenFill`/`Animation` |

> **Возвращает**: экземпляр `Unwrite`.

#### Пример: ручное стирание с постоянной скоростью (linear), reverse=False стирает с начала

Сначала выводится «Goodbye Manim», затем используется нестандартное `reverse=False`, чтобы стереть вручную с первой буквы, при этом `run_time`/`lag_ratio` явно переопределяют автоматические значения.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UnwriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("02-Unwrite", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        l3 = Text("Unwrite(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.3, lag_ratio=0.2)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # двухстрочная метка с сигнатурой "Unwrite"
        txt = Text("Goodbye Manim", font_size=44, color=GREEN).next_to(lab2, DOWN, buff=0.6)   # текст, который сначала пишем, а затем стираем
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # метка появляется снизу с затуханием
        win.play(Write(txt, rate_func=linear, run_time=1.7), run_time=1.7)   # сначала пишем текст
        win.play(
            Unwrite(txt,                            # параметр "vmobject"
                    rate_func=linear,               # параметр "rate_func": ручное стирание с постоянной скоростью
                    reverse=False,                  # параметр "reverse": не по умолчанию, стирание с начала
                    run_time=2.3,                   # параметр "run_time"
                    lag_ratio=0.2),                 # параметр "lag_ratio"
            run_time=2.3,
        )
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

«Что делает этот код»: сначала `Write(txt, rate_func=linear, run_time=1.0)` выводит «Goodbye Manim», затем `Unwrite(txt, rate_func=linear, reverse=False, run_time=1.4, lag_ratio=0.2)` стирает вручную; `reverse=False` — нестандартное направление — стирание с **первого** submobject (по умолчанию `True` стирает с последнего). Версия RTM **не** удаляет его со сцены автоматически по завершении (`remover` всегда `False`, он только устанавливает прогресс в 0), поэтому текст остаётся на экране после стирания.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-unwrite.mp4" controls width="560"></video>

> Примечание: Обратное воспроизведение `Unwrite` вычисляется вручную внутри класса как `rate_func(1-alpha)`. Хотя `reverse_rate_function` не является параметром самого `Unwrite`, цепочка наследования читает его: значение по умолчанию `False` стирает из полного в отсутствующее, а передача `True` переворачивает ещё раз (см. таблицу параметров). В версии RTM `run_time` **по умолчанию жёстко задан как `1.0`** и не выбирается из длины; `lag_ratio` по-прежнему автоматический, если не передан.
>
> Демонстрационные `Uncreate` / `Unwrite` / `Create` / `Write` на этой странице импортируются с **верхнего уровня** `real_time_manim`; **версия RTM должна использовать `from real_time_manim.vulkan_bind import`**, и у двух версий есть несколько противоположных значений по умолчанию. В примере явно переданы `run_time=1.4, lag_ratio=0.2` и `reverse=False`, поэтому направление изображения одинаковое.

### `Add`

```python
Add(*mobjects, run_time=0.0, **kwargs)
```

Наследует `Add(Animation)`. Это анимированная версия **мгновенного помещения** одного или нескольких mobject'ов **в сцену**, эквивалентная `Scene.add`, но, поскольку это анимация, её можно комбинировать с помощью `Succession`/`AnimationGroup` и выстраивать в последовательность на таймлайне. Несколько mobject'ов объединяются в один `Group`; значение по умолчанию `run_time=0.0` означает «вставка — это завершение», а `run_time>0` превращает его в «оставаться столько-то после добавления».

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(required) | один или несколько; более 1 оборачивается в `Group` внутри |
| `run_time` | `float` | `0.0` | сколько оставаться после добавления (сама вставка мгновенна). **принимает** `0` или любое положительное число |
| `introducer` | `bool` | `False` | собственный `Add` в RTM **не фиксирует** этот параметр (используется значение по умолчанию `False` из `Animation`; явная передача `True` работает) |
| остальное | — | — | общие параметры `Animation` |

> **Возвращает**: экземпляр `Add`.

#### Пример: Add в последовательности Succession на таймлайне, мгновенное добавление против полусекундного удержания

Три точки в жёлтой рамке появляются на сцене двумя партиями: зелёная точка с `run_time=0.0` добавляется мгновенно, а через 0,4 секунды красная и синяя точки оборачиваются в `Group`, добавляются вместе и удерживаются полсекунды — всё выстроено в одну последовательность на таймлайне `Succession`.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("02-Add", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        l5 = Text("Add(*mobjects, run_time=0.0 instant / 0.5 hold) in Succession",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # метка с сигнатурой
        rect = (Rectangle(width=3.4, height=1.4, color=YELLOW)
                .next_to(l5, DOWN, buff=0.6))   # жёлтая рамка, содержащая точки
        dot_a = Circle(radius=0.16, color=GREEN).move_to(rect.get_left() + RIGHT * 0.7)   # первая добавляемая точка
        dot_b = Circle(radius=0.16, color=RED).move_to(rect.get_center() + RIGHT * 0.7)   # вторая добавляемая точка
        dot_c = Circle(radius=0.16, color=BLUE).move_to(rect.get_right() + LEFT * 0.7)   # добавляется в той же группе, что и "dot_b"
        win.play(FadeIn(l5, shift=DOWN), run_time=0.9)   # метка появляется снизу с затуханием
        win.play(Create(rect, run_time=1.5), run_time=1.5)   # рисуем жёлтую рамку
        win.play(
            Succession(
                Add(dot_a, run_time=0.0),           # параметр "run_time=0.0": добавляется мгновенно
                Wait(0.9),                          # пауза 0.9 с
                Add(dot_b, dot_c, run_time=1.0),    # более 1 оборачивается в Group; run_time=0.5 удерживается полсекунды
            ),
        )
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

«Что делает этот код»: после того как нарисована жёлтая рамка, одна `Succession` выстраивает три шага — `Add(dot_a, run_time=0.0)` мгновенно вводит зелёную точку на сцену (вставка — это завершение), `Wait(0.4)` ждёт 0.4 секунды, а `Add(dot_b, dot_c, run_time=0.5)` оборачивает красную и синюю точки в `Group`, добавляет их вместе и удерживает полсекунды. Три точки появляются только тогда, когда каждая достигает своего слота, что наглядно противопоставляет `run_time=0` (мгновенно) и `run_time>0` (удержание после добавления).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-add.mp4" controls width="560"></video>

> Примечание: два или более mobject'ов оборачиваются `Add` в `Group` и воспроизводятся как одна анимация (в примере — `dot_b` и `dot_c`).
>
> Демонстрация на этой странице сохраняет стиль импорта `Add` / `Succession` из `real_time_manim.vulkan_bind`. Более ранняя проблема совместимости — «manim `Succession`, содержащий RTM `Wait`, вызывал `TypeError`, а manim `Add` не регистрировался в сцене» — **была исправлена** (`window/patches.py`: перепривязка `prepare_animation` в модулях композиции/сцены + семантический мост `_RtmAnimationAdapter` + распознавание manim `Add`, тест `tests/test_gap_interop.py`), и теперь импорт обоих из `manim` тоже работает. Прямой вызов `win.play(Add(x))` эквивалентен `self.add(x)`, но может принимать `run_time`.

---

См. также: [Create и семейство рисования](01-Create-и-семейство-рисования-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Раскрытие подмножеств](03-Раскрытие-submobject-по-одному-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md) · [Семейство Fade](../Затухания/01-Семейство-Fade-FadeIn-FadeOut.md)
