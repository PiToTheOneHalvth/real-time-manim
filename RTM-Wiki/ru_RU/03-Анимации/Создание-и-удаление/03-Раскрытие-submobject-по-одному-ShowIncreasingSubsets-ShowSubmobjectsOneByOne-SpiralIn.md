# Раскрытие submobject по одному: ShowIncreasingSubsets / ShowSubmobjectsOneByOne / SpiralIn

В этом разделе рассматриваются три класса из категории «раскрытие submobject по одному»; все они действуют на каждый submobject контейнера:

- `ShowIncreasingSubsets`: выскакивает один за другим, а предыдущие остаются.
- `ShowSubmobjectsOneByOne`: показывает только один за раз.
- `SpiralIn`: влетает по спиральной траектории.

## Параметры

### `ShowIncreasingSubsets`

```python
ShowIncreasingSubsets(group, suspend_mobject_updating=False, int_func=np.floor,
                      reverse_rate_function=False, **kwargs)
```

Наследует `ShowIncreasingSubsets(Animation)`. Раскрывает submobject **один за другим в такт, а уже раскрытые остаются на экране** (непрозрачность скачком меняется с 0 на 1, поэтому объект «выскакивает», а не проявляется плавно).

**Примечание**: при создании он сразу устанавливает всем submobject `set_opacity(0)`, поэтому либо сначала вызовите `self.add(group)`, а затем создавайте его, либо убедитесь, что он появляется в сцене только во время `play`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `group` | `Mobject` | —(обязательно) | контейнер, раскрываемый по одному (`VGroup` и т. п.) |
| `suspend_mobject_updating` | `bool` | `False` | **не рекомендуется изменять**: по умолчанию updater не приостанавливается (непрозрачность управляется извне) |
| `int_func` | `Callable` | `np.floor` | функция, которая округляет непрерывный прогресс до «количества раскрытых». **принимает** `np.floor`/`np.ceil`/пользовательский callable |
| `reverse_rate_function` | `bool` | `False` | `True` собирает в обратном порядке (от всех раскрытых до исчезновения по одному) |
| остальные | — | — | общие параметры `Animation` (`lag_ratio` в этом классе заменён на `int_func`) |

> **Возвращает**: экземпляр `ShowIncreasingSubsets`.

#### Пример: четыре фигуры выскакивают в такт, предыдущие остаются

Ряд из четырёх фигур сначала добавляется в сцену через `self.add`, затем по очереди указываются пять параметров — `int_func=np.floor` округляет прогресс до «количества раскрытых», и фигуры выскакивают одна за другой, при этом все остаются на экране.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IncreasingSubsetsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("03-ShowIncreasingSubsets", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        l1 = Text("ShowIncreasingSubsets(group, suspend_mobject_updating=False,",
                  font_size=30, color=GREY_B)
        l2 = Text("    int_func=np.floor, reverse_rate_function=False)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # двухстрочная подпись с сигнатурой
        g1 = VGroup(Circle(radius=0.35, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.6),
                    Circle(radius=0.35, color=RED),
                    ).arrange(RIGHT, buff=0.7).next_to(lab1, DOWN, buff=0.6)   # четыре фигуры, раскрываемые по одной
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # подпись появляется снизу
        self.add(g1)   # при создании submobject получают set_opacity(0), поэтому сначала добавить в сцену
        win.play(
            ShowIncreasingSubsets(                  # параметр "group"
                g1,
                suspend_mobject_updating=False,     # параметр "suspend_mobject_updating"
                int_func=np.floor,                  # параметр "int_func": округлить количество раскрытых
                reverse_rate_function=False,        # параметр "reverse_rate_function"
                run_time=3.2,                       # параметр "run_time"
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # пауза 0,1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: четыре фигуры выстраиваются в ряд, `self.add(g1)` сначала помещает их в сцену (создание `ShowIncreasingSubsets` уже установило submobject в `set_opacity(0)`), затем в такт запускается `ShowIncreasingSubsets(g1, suspend_mobject_updating=False, int_func=np.floor, reverse_rate_function=False, run_time=2.0)`. `int_func=np.floor` округляет непрерывный прогресс до «количества раскрытых»; фигуры выскакивают одна за другой, и все, что выскочили раньше, остаются на экране.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-increasing_subsets.mp4" controls width="560"></video>

> Примечание: `ShowIncreasingSubsets` при создании устанавливает всем submobject `set_opacity(0)` — строка `self.add(g1)` в примере нужна, чтобы «сначала добавить в сцену, затем запустить анимацию»; пропустите её, и объекты будут невидимы при появлении на экране.

### `ShowSubmobjectsOneByOne`

```python
ShowSubmobjectsOneByOne(group, int_func=np.ceil, **kwargs)
```

Наследует `ShowSubmobjectsOneByOne(ShowIncreasingSubsets) ← Animation`. Это противоположность `ShowIncreasingSubsets` — **он показывает только один** submobject за раз и автоматически скрывает предыдущие («мигание по очереди»). При создании он оборачивает переданный итерируемый объект в `Group`. Этот класс отсутствует в списке экспорта RTM; он поставляется с встроенным ManimCE, импортируемым из `real_time_manim`, и проверено, что он воспроизводится.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `group` | `Iterable[Mobject]` | —(обязательно) | итерируемый контейнер submobject (внутри преобразуется в `Group`) |
| `int_func` | `Callable` | `np.ceil` | функция округления прогресса. **принимает** то же, что указано выше |
| остальные | — | — | наследует от `ShowIncreasingSubsets` параметры `suspend_mobject_updating=False`, `reverse_rate_function=False` и общие параметры `Animation` |

> **Возвращает**: экземпляр `ShowSubmobjectsOneByOne`.

#### Пример: одновременно подсвечивается только один, четыре фигуры мигают по очереди

Та же группа фигур переключается на `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)` — `int_func=np.ceil` ровно противоположен предыдущему варианту; одновременно подсвечивается только один объект, а предыдущие автоматически скрываются. Снова сначала добавьте через `self.add`, затем запускайте.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class OneByOneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("03-ShowSubmobjectsOneByOne", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        l3 = Text("ShowSubmobjectsOneByOne(group, int_func=np.ceil, run_time=3.2)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # подпись с сигнатурой
        g2 = VGroup(Circle(radius=0.35, color=YELLOW),
                    Square(side_length=0.9, color=RED),
                    Triangle(color=BLUE).scale(0.6),
                    Circle(radius=0.35, color=GREEN),
                    ).arrange(RIGHT, buff=0.7).next_to(l3, DOWN, buff=0.6)   # четыре фигуры, мигающие по очереди
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # подпись появляется снизу
        self.add(g2)   # при создании обнуляются, поэтому сначала добавить в сцену
        win.play(
            ShowSubmobjectsOneByOne(                # параметр "group"
                g2,
                int_func=np.ceil,                   # параметр "int_func": функция округления
                run_time=3.2,                       # параметр "run_time"
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # пауза 0,1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: та же группа фигур переключается на `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)`. `int_func=np.ceil` округляет прогресс до «какая фигура должна быть подсвечена прямо сейчас»; одновременно подсвечивается только один submobject, а предыдущие автоматически скрываются, поэтому четыре фигуры мигают по очереди. Класс наследует `ShowIncreasingSubsets` и так же обнуляет submobject при создании, поэтому сначала также нужен `self.add(g2)`.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-one_by_one.mp4" controls width="560"></video>

> Примечание: `ShowSubmobjectsOneByOne` отсутствует в списке экспорта RTM; импортируйте его из `real_time_manim` (см. блок кода), и проверено, что он воспроизводится; замените `int_func` на другой callable — правило округления изменится вместе с ним.

### `SpiralIn`

```python
SpiralIn(shapes, scale_factor=8, fade_in_fraction=0.3, **kwargs)
```

Наследует `SpiralIn(Animation)`. **Каждый submobject** из `shapes` влетает на своё место по **спиральной траектории** из «позиции, отмасштабированной в `scale_factor` раз относительно центра всей группы», плавно проявляясь в течение первых `fade_in_fraction` прогресса; хорошо подходит как эффектное появление группы фигур.

**Подводный камень**: конструктор **сразу перемещает submobject** (в начальную точку спирали), поэтому не вызывайте `self.add(shapes)` заранее. Демонстрация на этой странице импортирует из верхнего уровня `real_time_manim`, поэтому объект появляется в сцене как introducer во время play.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `shapes` | `Mobject` | —(обязательно) | контейнер, к которому применяется анимация; **каждый submobject влетает отдельно** |
| `scale_factor` | `float` | `8` | во сколько раз начальная позиция разнесена наружу относительно центра всей группы. **принимает** любое положительное число (больше = влетает издалека) |
| `fade_in_fraction` | `float` | `0.3` | какая доля прогресса используется для проявления. **принимает** `0`~`1` |
| `introducer` | `bool` | `False` | собственная версия RTM **принимает** его (используется значение `False` по умолчанию из `Animation`; явная передача `True` работает) |
| остальные | — | — | общие параметры `Animation` |

> **Возвращает**: экземпляр `SpiralIn`.

#### Пример: четыре фигуры влетают по спиральной траектории

В `samples` значение `scale_factor=6` отличается от значения по умолчанию (8), а `fade_in_fraction=0.3` обеспечивает проявление в течение первых 30%; в этом фрагменте **нет** предварительного `self.add`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpiralInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("03-SpiralIn", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        l5 = Text("SpiralIn(shapes, scale_factor=6, fade_in_fraction=0.3,",
                  font_size=30, color=GREY_B)
        l6 = Text("        run_time=2.9)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # двухстрочная подпись с сигнатурой
        g3 = VGroup(Circle(radius=0.4, color=GREEN),
                    Square(side_length=1.0, color=BLUE),
                    Triangle(color=RED).scale(0.7),
                    Circle(radius=0.4, color=ORANGE),
                    ).arrange(RIGHT, buff=0.7).next_to(lab3, DOWN, buff=0.6)   # четыре фигуры, влетающие по спирали
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # подпись появляется снизу
        # не добавлять заранее: SpiralIn при создании перемещает submobject в начало спирали и появляется в сцене как introducer
        win.play(
            SpiralIn(g3,                            # параметр "shapes"
                     scale_factor=6,                # параметр "scale_factor": не по умолчанию 8
                     fade_in_fraction=0.3,          # параметр "fade_in_fraction"
                     run_time=2.9),                 # параметр "run_time"
            run_time=2.9,
        )
        win.play(Wait(1.6))   # пауза 0,1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: `SpiralIn(g3, scale_factor=6, fade_in_fraction=0.3, run_time=1.8)` заставляет четыре фигуры влететь на свои места по спиральной траектории из позиции, «разнесённой в 6 раз относительно центра всей группы», с проявлением в течение первых 30% прогресса. Обратите внимание, что в этом фрагменте нет предварительного `self.add` — `SpiralIn` при создании перемещает submobject в начало спирали, позволяя ему появиться в сцене как introducer во время play.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-spiral_in.mp4" controls width="560"></video>

> Примечание: `SpiralIn` противоположен первым двум — **не** вызывайте `self.add` заранее (при создании он перемещает submobject в начало спирали; преждевременное добавление вывело бы эту начальную позицию на экран напрямую).

Не демонстрируется:

- `introducer`: собственная версия `SpiralIn` в RTM **принимает** его; у `ShowIncreasingSubsets` такого параметра нет, и обе версии совпадают.
- проверка типов mobject: собственная версия RTM не выполняет проверку типов.

---

См. также: [Create и семейство рисующих анимаций](01-Create-и-семейство-рисования-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Обратное удаление](02-Обратное-удаление-Uncreate-Unwrite-Add.md) · [Жизненный цикл и общие параметры](../Общее/01-Жизненный-цикл-анимации-и-общие-параметры-конструктора.md)
