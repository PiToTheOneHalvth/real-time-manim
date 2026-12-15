# Семейство Fade: FadeIn / FadeOut

Наиболее часто используемые анимации появления и исчезновения: `FadeIn` проявляет объект из состояния «полностью прозрачный + (необязательное) смещение/масштаб» до нормального состояния, `FadeOut` выполняет обратное затухание и автоматически удаляет объект из сцены; `shift` / `target_position` / `scale` объединяются в составной эффект смещения, масштабирования и прозрачности.

## Параметры

### `FadeIn`

```python
FadeIn(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> В исходниках `FadeIn.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)` (собственная реализация RTM, `real_time_manim/animations/fade_in.py`). Строка выше — **фактически используемая объединённая сигнатура**, одинаковая в обеих версиях.

Наследует `FadeIn(Animation)`. Три необязательных параметра, каждый отвечает за своё:

- `shift` задаёт направление;
- `target_position` задаёт начальную позицию;
- `scale` задаёт начальный размер.

На стороне RTM `introducer` **не фиксирован** (по умолчанию `False`; явная передача `True` действует и безвредна).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(обязательный) | один или несколько (при количестве больше 1 оборачиваются в `Group`). Передайте хотя бы один: версия CE вызывает `ValueError("At least one mobject must be passed.")`, а собственная версия RTM при пустом `mobjects` не выдаёт ошибку и просто не имеет объекта для анимации |
| `shift` | `np.ndarray \| None` | `None` | вектор смещения при появлении (входит из `-shift`). **принимает** `UP`/`DOWN`/`LEFT`/`RIGHT`/любой вектор; если `None` и `target_position` не задан, используется `ORIGIN` (чистое изменение прозрачности) |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | начальная позиция появления. **принимает** координаты или mobject (берётся его **центр**, и автоматически вычисляется `shift = target_position - mobject.get_center()`) |
| `scale` | `float` | `1` | начальный коэффициент масштаба: появляется, масштабируясь от `scale`-кратного размера обратно к исходному. **принимает** любое положительное число. С 2026-10-16 он также действует на **листовые VMobject** (`Circle`/`Square`/`Dot`) (раньше он работал только на контейнерах с подобъектами, а листья молча игнорировались) |
| `introducer` | `bool` | `False` | **не фиксирован** на стороне RTM и может передаваться (по умолчанию `False`) |
| rest | — | — | общие параметры `Animation` (`run_time=1.0`, `rate_func=smooth`, `lag_ratio=0`, `name`, `suspend_mobject_updating`, `reverse_rate_function`, `use_override`). Собственный `FadeIn` RTM **не является подклассом `Transform`** и не имеет параметров `path_arc` / `path_func` (при передаче они поглощаются `**kwargs` и не дают эффекта) |

> **Возвращает**: экземпляр `FadeIn`.

#### Пример: три стиля появления shift / scale / target_position

Квадрат `FadeIn(sq, shift=DOWN, scale=0.5, ...)` вырастает на место снизу в половинном размере, а круг `FadeIn(ci, target_position=ORIGIN, ...)` вплывает из центра картинки.

В той же строке перечисляются общие параметры `Animation` `run_time` / `lag_ratio` / `name` и т. д., а оба `FadeIn` помещаются в один `win.play`, чтобы завершиться вместе.

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    smooth, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем manim-сцену "self" к окну RTM "win"
        title = Text("01-FadeIn", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   #write the title
        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=24, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')",
                  font_size=24, color=GREY_B)
        l3 = Text("FadeIn(c, target_position=ORIGIN)", font_size=24, color=GREY_B)
        lab1 = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #two-line "FadeIn" signature label

        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # демонстрационный объект "sq"
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # демонстрационный объект "ci"
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # подпись появляется снизу
        win.play(
            FadeIn(sq,                               # один из "*mobjects"
                   shift=DOWN,                       # параметр "shift": входит снизу
                   scale=0.5,                        # параметр "scale": вырастает от половинного размера до полного
                   run_time=1.8,                     # параметр "run_time"
                   lag_ratio=0.0,                    # параметр "lag_ratio"
                   name="FadeIn(Square)",            # параметр "name"
                   suspend_mobject_updating=True,    # параметр "suspend_mobject_updating"
                   reverse_rate_function=False,      # параметр "reverse_rate_function"
                   use_override=True),               # параметр "use_override"
            FadeIn(ci,                               # второй из "*mobjects" (другой экземпляр)
                   target_position=ORIGIN,           # параметр "target_position": вплывает из центра
                   run_time=1.8),                    # параметр "run_time"
            run_time=1.8, rate_func=smooth,          # "rate_func" уровня play
        )
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрываем окно RTM
```

Что делает этот код: сначала подпись выкладывает полный вызов, затем два объекта появляются по отдельности.

- Квадрат «вырастает» на место снизу в половинном размере — `shift` задаёт направление, `scale` — начальный размер.
- Круг вплывает из центра картинки `ORIGIN` — `target_position` задаёт начальную точку.

В скобках `run_time` / `lag_ratio` / `name` / `suspend_mobject_updating` / `reverse_rate_function` / `use_override` — все это общие параметры `Animation`; построчное объяснение см. в [Жизненный цикл и общие параметры](../Общее/01-Жизненный-цикл-анимации-и-общие-параметры-конструктора.md). Когда появление завершается, объекты остаются в сцене без изменений.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadein.mp4" controls width="560"></video>

### `FadeOut`

```python
FadeOut(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> Как и `FadeIn`: собственный `FadeOut.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)` в RTM, три необязательных параметра берутся из родительского класса `_Fade`. Строка выше — **фактически используемая объединённая сигнатура**, одинаковая в обеих версиях.

Наследует `FadeOut(Animation)`. Объект **затухает** до полного исчезновения и по завершении автоматически удаляется из сцены.

`remover=True` — **фиксированное значение** в собственной версии RTM: сначала вызывается `super.__init__`, а затем `self.remover = True` перезаписывается, поэтому передача `remover=False` будет переопределена.

Что-то вроде `shift=UP*2` может дать эффект «уплывания», а `target_position=other` — затухание объекта в сторону другого объекта.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(обязательный) | один или несколько (при количестве больше 1 оборачиваются в `Group`). Передайте хотя бы один: версия CE вызывает `ValueError`, а собственная версия RTM не выдаёт ошибку, но не имеет объекта для анимации |
| `shift` | `np.ndarray \| None` | `None` | вектор смещения при затухании (уплывает в этом направлении). **принимает** то же, что и `FadeIn`; если `None` и `target_position` не задан, используется `ORIGIN` (затухание на месте) |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | конечная позиция затухания. **принимает** координаты или mobject (берётся центр и автоматически вычисляется `shift`) |
| `scale` | `float` | `1` | конечный коэффициент масштаба: сжимается до `scale`-кратного размера во время затухания. **принимает** любое положительное число. С 2026-10-16 он также действует на **листовые VMobject** (так же, как `FadeIn`) |
| rest | — | — | как у `FadeIn`: общие параметры `Animation` (`introducer` по умолчанию `False` и может передаваться, `remover` **фиксирован на `True`**). Собственная версия RTM имеет дополнительный внутренний метод `_park_opacity(mob, value)` (он привязывает прозрачность анимации к узлу, который обходит обходчик отрисовки, поэтому переопределять его нужно только подклассам с отдельными обёртками) — непубличный параметр |

> **Возвращает**: экземпляр `FadeOut`.

#### Пример: уплывание shift / сжатие scale / затухание target_position

Квадрат и круг, оставшиеся от предыдущего фрагмента, сначала статически помещаются в сцену, а затем демонстрируются двумя `FadeOut`:

- `FadeOut(sq, shift=UP, ...)` заставляет квадрат уплыть вверх;
- `FadeOut(ci, scale=0.3, target_position=ORIGIN, ...)` заставляет круг сжаться до 30% и затухнуть в сторону центра.

Подпись для замены также меняется на новую с помощью `FadeOut`.

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    linear, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeOutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем manim-сцену "self" к окну RTM "win"
        title = Text("01-FadeOut", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # выводим заголовок

        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=30, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')   FadeIn(c, target_position=ORIGIN)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # подпись с сигнатурой, оставшаяся от предыдущего фрагмента
        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # объект "sq" для затухания
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # объект "ci" для затухания
        self.add(lab1, sq, ci)   # сначала статически помещаем демонстрационные объекты в сцену (главный герой этого примера — "FadeOut")
        l3 = Text("FadeOut(sq, shift=UP, run_time=1.7)   FadeOut(ci, scale=0.3, ...)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # подпись для замены (в том же слоте, что и lab1)
        win.play(FadeOut(lab1), FadeIn(l3, shift=DOWN), run_time=0.9)   # старая подпись затухает, а новая сменяет её на месте
        win.play(
            FadeOut(sq,                              # один из "*mobjects"
                    shift=UP,                        # параметр "shift": уплывает вверх
                    run_time=1.7,                    # параметр "run_time"
                    lag_ratio=0.0),                  # параметр "lag_ratio"
            FadeOut(ci,                              # второй из "*mobjects"
                    scale=0.3,                       # параметр "scale": сжимается до 0.3 раза во время затухания
                    target_position=ORIGIN,          # параметр "target_position": затухает в сторону центра
                    run_time=1.7,                    # параметр "run_time"
                    name="FadeOut(Circle)"),         # параметр "name"
            run_time=1.7, rate_func=linear,          # "rate_func" уровня play
        )
        win.play(FadeOut(l3), run_time=0.9)   # подпись тоже затухает
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрываем окно RTM
```

Что делает этот код: «результат» предыдущего фрагмента помещается прямо в сцену через `self.add` (главный герой этого фрагмента — затухание, поэтому не нужно ещё раз разыгрывать появление), а один `FadeOut(lab1)` в начале меняет старую подпись на новую.

Затем квадрат с `shift=UP` уплывает вверх, а круг с `scale=0.3` сжимается до 30% и с `target_position=ORIGIN` затухает в сторону центра.

Когда `FadeOut` завершается, он автоматически удаляет объект из сцены (`remover=True`), поэтому после затухания подписи в конце картинка закрывается чисто.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadeout.mp4" controls width="560"></video>

### Ручной «обмен страницами»: `AnimationGroup` один к одному

Классический идиом обмена страницами из руководства: `AnimationGroup(FadeOut(old, shift=UP), FadeIn(new1, new2, shift=UP), lag_ratio=0.0)` меняет старый объект вверх, пока новые объекты одновременно сменяют его снизу (о собственных параметрах `AnimationGroup` и других способах использования см. в [AnimationGroup и коэффициенты задержки](../Композиция/01-AnimationGroup-и-коэффициенты-задержки-LaggedStart-LaggedStartMap.md)).

`AnimationGroup`, импортированный с верхнего уровня `real_time_manim`, нормально работает под RTM, и пример его использует. **Собственная версия** RTM раньше делала это сочетание «меняется как обычно, но смена внутрь отсутствует»; это было исправлено 2026-10-16, и теперь работают обе версии (см. примечание ниже).

#### Пример: один уплывает, другой появляется

Сначала с помощью `Create` рисуется красный квадрат, затем один `AnimationGroup(FadeOut(x, shift=UP), FadeIn(ya, yb, shift=UP), lag_ratio=0.0)` меняет его на «жёлтый круг + зелёный треугольник».

```python
from real_time_manim import Scene, Square, Circle, Triangle, Text, \
    RED, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, \
    AnimationGroup, Create, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class SwapGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем manim-сцену "self" к окну RTM "win"
        title = Text("01-AnimationGroup swap", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # выводим заголовок

        l4 = Text("AnimationGroup(FadeOut(x, shift=UP), FadeIn(y1, y2, shift=UP))",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # подпись с комбинированной сигнатурой
        x = (Square(side_length=1.2, color=RED).set_fill(RED, 0.6)
             .next_to(l4, DOWN, buff=0.7).shift(LEFT * 2.0))   # красный квадрат "x", который нужно убрать
        ya = Circle(radius=0.5, color=YELLOW).move_to(x)   # первый объект для появления: размещён на исходной позиции "x"
        yb = (Triangle(color=GREEN).scale(0.9)
              .next_to(l4, DOWN, buff=0.7).shift(RIGHT * 2.0))   # второй объект для появления
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)   # подпись появляется снизу
        win.play(Create(x), run_time=1.3)   # сначала рисуем квадрат, который нужно убрать
        win.play(
            AnimationGroup(
                FadeOut(x, shift=UP),                # убираем: уплывает вверх
                FadeIn(ya, yb, shift=UP),            # появляем: новые объекты проявляются снизу
                lag_ratio=0.0,                       # параметр "lag_ratio": убывание и появление одновременно
            ),
            run_time=2.0,
        )
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрываем окно RTM
```

Что делает этот код: `AnimationGroup` помещает «убирание» и «появление» в один `win.play`, а `lag_ratio=0.0` заставляет обе половины происходить одновременно — в видео, пока красный квадрат уплывает вверх, жёлтый круг и зелёный треугольник проявляются снизу на исходной позиции «x», визуально как замена старой карточки новыми.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-swap.mp4" controls width="560"></video>

> Примечание:
>
> - `introducer`/`remover` у `FadeIn`/`FadeOut` **в версии CE** — фиксированные значения конструктора, поэтому не передавайте их явно (это `TypeError`); собственная версия RTM принимает `FadeIn(introducer=...)`.
> - `FadeTransform` / `FadeTransformPieces` относятся к главе «преобразования» и на этой странице не рассматриваются.

Не демонстрируется:

- `introducer`: собственный `FadeIn` RTM **не фиксирует** его, и его можно передавать (по умолчанию `False`); только версия CE фиксирует его на `True`, и передача даёт `TypeError`; разницы в картинке между версиями нет. `remover` у `FadeOut` фиксирован на `True` с обеих сторон, разницы нет.
- `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` / `replace_mobject_with_target_in_scene`: собственные `FadeIn`/`FadeOut` RTM не являются подклассами `Transform` и не имеют этих параметров (при передаче они поглощаются и не видны в чистом появлении/затухании).
- пустой `*mobjects`: версия CE вызывает `ValueError`, собственная версия RTM не выдаёт ошибку, и ни в том, ни в другом случае нет видимой картинки.

---

См. также: [Жизненный цикл и общие параметры](../Общее/01-Жизненный-цикл-анимации-и-общие-параметры-конструктора.md) · [Create и семейство рисования](../Создание-и-удаление/01-Create-и-семейство-рисования-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Обратное удаление](../Создание-и-удаление/02-Обратное-удаление-Uncreate-Unwrite-Add.md)
