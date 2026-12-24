# AnimationGroup и коэффициенты задержки: LaggedStart / LaggedStartMap

Первая половина раздела «8. Композиция анимаций» руководства: базовый инструмент композиции, который проигрывает несколько анимаций как одну, плюс два его потоковых ступенчатых варианта.

`AnimationGroup` использует собственную реализацию RTM. `LaggedStart` / `LaggedStartMap` отсутствуют в собственном списке экспорта RTM; они используют нативные классы manim, отрисовываемые через временную шкалу RTM, причём как потоковый ступенчатый запуск, так и пакетная анимация показали идентичные результаты.

## Параметры

### AnimationGroup

```python
AnimationGroup(*animations, group=None, run_time=None, rate_func=linear, lag_ratio=0, **kwargs)
```

Наследует `AnimationGroup(Animation)`, источник `animation/composition.py`. Он проигрывает несколько анимаций **как одну анимацию**: при `run_time=None` общая длительность автоматически равна максимальному времени окончания временной шкалы, выстроенной по `lag_ratio`; если `run_time` задан, всё растягивается/сжимается до этой длительности. `lag_ratio` определяет, **на какой доле предыдущей анимации начинается следующая** (`start[i+1] = start[i] + run_time[i] * lag_ratio`).

Дочерними элементами могут быть любые анимации или конструктор `.animate`, а `AnimationGroup` могут быть **вложенными**.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | дочерние анимации (списки/генераторы автоматически разворачиваются; каждая проходит через `prepare_animation`). **Что можно передавать**: любую анимацию и конструктор `.animate` |
| `group` | `Group \| None` | `None` | вручную задать контейнер для всей группы; по умолчанию mobject всех дочерних анимаций, не являющихся introducer, собираются в один `Group`. Принимается с семантикой CE (mobject-контейнеры собираются в группу и возвращаются `get_all_mobjects()`) |
| `run_time` | `float \| None` | `None` | общая длительность; `None` = вычисляется автоматически из дочерней временной шкалы. Теперь поддерживается передача в конструктор: если значение не `None`, дочерняя временная шкала растягивается/сжимается целиком с семантикой CE; присваивание атрибута `ag.run_time = 1.8` по-прежнему работает (используется в примере) |
| `rate_func` | `Callable` | `linear` | **групповой** rate function (применяется ко всей временной шкале; у дочерних анимаций по-прежнему есть собственный `rate_func`). **Что можно передавать**: `linear`, `smooth`, … |
| `lag_ratio` | `float` | `0` | `0` — все стартуют вместе; `0.5` — следующая начинается, когда предыдущая выполнена наполовину; `1` — полностью последовательно |
| `**kwargs` | `Any` | — | общие параметры `Animation` (`name`, `remover`, `introducer`, `suspend_mobject_updating`, …); `synchronize_with_wall_clock` не поддерживается и **явно отклоняется**: `True` вызывает `ValueError` |

> **Возвращает**: `Animation` (передайте его в `play`).

Советы по композиции (тот же раздел руководства):

- передача `run_time=1.5` на уровне `play` равномерно выравнивает несколько анимаций;
- `lag_ratio=0.3` даёт эффект «запуска по очереди»;
- при вложенности внешний уровень задаёт крупный ритм, а внутренний — мелкие движения;
- внешний `lag_ratio=1` означает «предыдущая группа полностью завершается, прежде чем начнётся следующая».

#### Пример: три конструктора .animate стартуют по очереди, вся ось растянута до 1,8 секунды

Красный квадрат, синий круг и зелёный треугольник получают по `.animate.shift`, упакованному в `AnimationGroup`; `lag_ratio=0.5` заставляет три действия стартовать по очереди; присваивание атрибута `ag.run_time = 1.8` растягивает всю временную шкалу до 1,8 секунды.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class AnimationGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("01-AnimationGroup", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=1.0)   #вывести заголовок

        l1 = Text("AnimationGroup(sq.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("              ci.animate.shift(DOWN), tr.animate.shift(UP),", font_size=28, color=GREY_B)
        l3 = Text("              lag_ratio=0.5, rate_func=linear);  ag.run_time = 1.8", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #подписи-сигнатуры
        sq = Square(side_length=1.2, color=RED).set_fill(RED, 0.5).shift(LEFT * 3.4 + DOWN * 1.6)   #красный квадрат
        ci = Circle(radius=0.65, color=BLUE).set_fill(BLUE, 0.5).shift(DOWN * 1.6)   #синий круг
        tr = Triangle(color=GREEN).scale(0.8).set_fill(GREEN, 0.5).shift(RIGHT * 3.4 + DOWN * 1.6)   #зелёный треугольник
        win.play(FadeIn(sig), FadeIn(VGroup(sq, ci, tr)), run_time=0.9)   #подписи и фигуры появляются
        ag = AnimationGroup(                                      #параметр "*animations" (3 конструктора .animate)
            sq.animate.shift(UP * 1.4),
            ci.animate.shift(DOWN * 1.4),
            tr.animate.shift(UP * 1.4),
            lag_ratio=0.5,                                        #параметр "lag_ratio" (красный → синий → зелёный стартуют по очереди)
            rate_func=linear,                                     #параметр "rate_func" (группового уровня)
        )
        ag.run_time = 1.8                                         #параметр "run_time" (присваивание атрибута растягивает всю ось до 1,8 с)
        win.play(ag)   #три действия стартуют по очереди
        win.play(Wait(1.6))   #пауза, чтобы увидеть результат
        win.close()   #закрыть окно RTM
```

Что делает этот код: сначала движется красный квадрат, синий круг начинает только когда красный квадрат выполнен наполовину, а зелёный треугольник ждёт ещё один раунд — `lag_ratio=0.5` означает «следующая начинается, когда предыдущая выполнена на 50 %».

После того как три действия собраны в один `play`, присваивание атрибута `ag.run_time = 1.8` растягивает всю временную шкалу до 1,8 секунды.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-animationgroup.mp4" controls width="560"></video>

> Примечание: `lag_ratio` — это «**на какой доле предыдущей анимации** начинается следующая», а не промежуток в секундах.
>
> - `0.5` = половина выполнена
> - `1` = полностью последовательно
> - `0` = все вместе
>
> Работают и передача `run_time` в конструктор, и присваивание атрибута `ag.run_time = 1.8`.

### LaggedStart

```python
LaggedStart(*animations, lag_ratio=0.05, **kwargs)
```

Наследует `LaggedStart(AnimationGroup)`, источник `animation/composition.py`. Это удобная версия `AnimationGroup`: `lag_ratio` по умолчанию равен **0.05**, то есть «следующая начинается после того, как предыдущая проиграла 5 %», используется для создания **потокового ступенчатого запуска**. Семантика точно такая же, как у `AnimationGroup`; отличается только значение по умолчанию: ступенчатый, а не одновременный запуск.

В примере используется собственный `LaggedStart` manim, отрисовываемый через временную шкалу RTM; ступенчатый запуск работает нормально.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | дочерние анимации, как в `AnimationGroup`. **Что можно передавать**: например, `*[FadeIn(d, shift=DOWN) for d in dots]` |
| `lag_ratio` | `float` | `0.05` | коэффициент задержки (отличается от `0` у `AnimationGroup`). **Что можно передавать**: 0~1 |
| `**kwargs` | `Any` | — | как в `AnimationGroup`: `group`, `run_time=None`, `rate_func=linear` и общие параметры `Animation` |

> **Возвращает**: `Animation` (передайте его в `play`).

#### Пример: 5 цветных точек появляются с потоковым ступенчатым запуском

Пять `FadeIn` разных цветов передаются в `LaggedStart`, коэффициент задержки повышен до 0.3; точки появляются одна за другой, как поток.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("01-LaggedStart", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=1.0)   #вывести заголовок

        l1 = Text("LaggedStart(*[FadeIn(d, shift=DOWN) for d in dots],", font_size=30, color=GREY_B)
        l2 = Text("            lag_ratio=0.3, run_time=2.5)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #подписи-сигнатуры
        cols = [RED, YELLOW, GREEN, BLUE, PURPLE]   #цвета 5 дорожек
        dots = VGroup(*[Dot(radius=0.18, color=c).shift(LEFT * 4.4 + RIGHT * 2.2 * i + DOWN * 1.8)   #5 цветных точек
                        for i, c in enumerate(cols)])
        win.play(FadeIn(sig, shift=DOWN), run_time=0.9)   #подписи появляются
        win.play(LaggedStart(                                    #параметр "*animations" (5 FadeIn разных цветов)
            *[FadeIn(d, shift=DOWN) for d in dots],
            lag_ratio=0.3,                                       #параметр "lag_ratio" (потоковый ступенчатый запуск)
            run_time=2.5,                                        #параметр "run_time"
        ))
        win.play(Wait(1.6))   #пауза, чтобы увидеть результат
        win.close()   #закрыть окно RTM
```

Что делает этот код: единственное отличие от `AnimationGroup` — значение по умолчанию: `LaggedStart` по умолчанию задаёт `lag_ratio` равным 0.05, а здесь оно повышено до 0.3. Пять точек появляются одна за другой, как поток, а `run_time=1.6` управляет общей длительностью группы.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstart.mp4" controls width="560"></video>

> Примечание: `LaggedStart` / `LaggedStartMap` отсутствуют в собственном списке экспорта RTM из 39 классов. В примере (см. блок кода) можно просто выполнить `from real_time_manim import LaggedStart`; вы получите **встроенную версию ManimCE** (верхний уровень = `from manim import *`, поэтому `from manim import LaggedStart` — тот же класс). Временная шкала управляет ею как обычно, покадрово идентично CE.

### LaggedStartMap

```python
LaggedStartMap(animation_class, mobject, arg_creator=None, run_time=2, lag_ratio=0.05, **kwargs)
```

Наследует `LaggedStartMap(LaggedStart)`, источник `animation/composition.py`. Для **каждого submobject** из `mobject` он создаёт один `animation_class` и проигрывает их ступенчато — это самый короткий способ «применить анимацию ко всему семейству по классу». `arg_creator(submob)` превращает submobject в список аргументов этой анимации; если он не задан, по умолчанию передаётся сам submobject.

Пример также использует собственный класс manim и был реально отрисован.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | класс анимации, экземпляры которого создаются массово. **Что можно передавать**: `FadeIn`, `ApplyMethod`, … |
| `mobject` | `Mobject` | — | контейнер, обходимый **по одному submobject** |
| `arg_creator` | `Callable \| None` | `None` | `submob -> (кортеж аргументов анимации)`; при `None` `submob` передаётся как единственный аргумент. **Что можно передавать**: например, `lambda m: (m.set_color, YELLOW)` |
| `run_time` | `float` | `2` | общая длительность группы |
| `lag_ratio` | `float` | `0.05` | коэффициент задержки (если он снова передан в `**kwargs`, он отбрасывается; приоритет у этого параметра) |
| `**kwargs` | `Any` | — | параметры, передаваемые **каждому** экземпляру `animation_class` (например, `rate_func=there_and_back`) |

> **Возвращает**: `Animation` (передайте его в `play`).

#### Пример: arg_creator по очереди окрашивает каждую букву в жёлтый, затем возвращает цвет

`arg_creator` превращает каждую букву «manim» в `ApplyMethod(set_color)`; каждая буква окрашивается в жёлтый, а затем через `there_and_back` возвращается к собственному цвету.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("01-LaggedStartMap", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=1.0)   #вывести заголовок

        l1 = Text("LaggedStartMap(ApplyMethod, words,", font_size=30, color=GREY_B)
        l2 = Text("   lambda m: (m.set_color, YELLOW),", font_size=30, color=GREY_B)
        l3 = Text("   lag_ratio=0.15, run_time=3.2, rate_func=there_and_back)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #подписи-сигнатуры
        words = Text("manim", font_size=64, color=GREY_B).shift(DOWN * 1.9)   #слово, окрашиваемое по буквам
        win.play(FadeIn(sig, shift=DOWN), FadeIn(words), run_time=0.9)   #подписи и слово появляются
        win.play(LaggedStartMap(                                 #параметр "animation_class / mobject / arg_creator"
            ApplyMethod, words,
            lambda m: (m.set_color, YELLOW),                     #параметр "arg_creator" (submob -> кортеж аргументов)
            lag_ratio=0.15,                                      #параметр "lag_ratio"
            run_time=3.2,                                        #параметр "run_time"
            rate_func=there_and_back,                            #параметр "**kwargs" (передаётся каждой дочерней анимации)
        ))
        win.play(Wait(1.6))   #пауза, чтобы увидеть результат
        win.close()   #закрыть окно RTM
```

Что делает этот код: не нужно вручную писать 5 `ApplyMethod` — `LaggedStartMap` обходит каждую букву «manim», а `arg_creator` превращает submobject в аргументы анимации (здесь — окрашивание в жёлтый). `there_and_back` передаётся каждой дочерней анимации через `**kwargs`, поэтому буква возвращается к исходному цвету после окрашивания.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstartmap.mp4" controls width="560"></video>

> Примечание: `**kwargs` у `LaggedStartMap` передаются **каждой дочерней анимации** (как `rate_func=there_and_back` здесь), а не являются групповыми параметрами; если `arg_creator` не задан, сам submobject используется как единственный аргумент.

---

См. также: [Succession](02-Succession-последовательное-воспроизведение.md) · [Особые входы](../Движение-и-вращение/03-Специальные-входы-Broadcast.md) · [Параметры play и wait](../Общее/02-Параметры-Scene.play-wait-pause-wait_until.md)
