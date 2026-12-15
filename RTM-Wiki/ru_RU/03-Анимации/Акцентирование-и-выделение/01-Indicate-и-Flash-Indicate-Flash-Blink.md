# Indicate и Flash (Indicate, Flash, Blink)

Три анимации, которые ненадолго привлекают внимание зрителя к объекту: акцент масштабированием и подсветкой (`Indicate`), расходящаяся искра (`Flash`) и мигание вкл./выкл. (`Blink`).

## Параметры

### `Indicate`

```python
Indicate(mobject, scale_factor=1.2, color=PURE_YELLOW, rate_func=there_and_back, **kwargs)
```

Ненадолго **увеличивает объект, окрашивает его в цвет подсветки, а затем возвращает к обычному виду** (`rate_func=there_and_back` гарантирует движение «туда и обратно»); это самая распространённая анимация «обратите внимание сюда». **Наследует** `Indicate(Animation)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательно) | объект, на который делается акцент |
| `scale_factor` | `float` | `1.2` | коэффициент масштабирования во время акцента |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | цвет во время акцента (после завершения восстанавливается исходный цвет). В собственной версии RTM по умолчанию используется manim-овский **`YELLOW`** (`#F7D96F`, кремовый, а не чистый жёлтый) — у двух версий разные цвета по умолчанию; передайте значение явно, чтобы они совпали |
| `rate_func` | `RateFunction` | `there_and_back` | кривая прогресса «туда-обратно» |
| `run_time` | `float` | `1.0` (фиксировано) | `kwargs.pop('run_time')` в конструкторе **полностью отбрасывается**: `Indicate(sq, run_time=3)` не даёт эффекта, длительность всегда `1.0`; чтобы изменить длительность, её можно передать только **на уровне play** (`win.play(Indicate(...), run_time=1.4)` переопределяет её через setattr) |
| `**kwargs` | … | — | общие параметры `Animation` (`reverse_rate_function`, `name`, …). Собственный `Indicate` в RTM **не является подклассом `Transform`**, поэтому передача, например, `path_arc` не даёт эффекта (она поглощается `**kwargs`) |

> **Возвращает**: экземпляр `Indicate`.

Однострочник:

```python
win.play(Indicate(Tex("Indicate").scale(3)))
```

### `Flash`

```python
Flash(point, line_length=0.2, num_lines=12, flash_radius=0.1, line_stroke_width=3,
      color=PURE_YELLOW, time_width=1, run_time=1.0, **kwargs)
```

**Излучает кольцо коротких вспыхивающих линий** наружу из точки (каждая линия — это один `ShowPassingFlash`, объединяемый через `AnimationGroup`); `point` может быть координатной точкой или mobject (автоматически берётся его центр). **Наследует** `Flash(AnimationGroup)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `point` | `Point3DLike \| Mobject` | — (обязательно) | центр вспышки |
| `line_length` | `float` | `0.2` | длина каждой линии |
| `num_lines` | `int` | `12` | количество линий |
| `flash_radius` | `float` | `0.1` | расстояние от центра до начала линий |
| `line_stroke_width` | `int` | `3` | ширина линии |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | цвет линий |
| `time_width` | `float` | `1` | ширина луча, передаваемая в `ShowPassingFlash` |
| `run_time` | `float` | `1.0` | длительность |
| `**kwargs` | … | — | сохраняются как `animation_config` и передаются в `ShowPassingFlash` каждой линии (например, `rate_func=rush_from`) |

> **Возвращает**: экземпляр `Flash`.

Однострочник:

```python
win.play(Flash(Dot(color=PURE_YELLOW).shift(DOWN), num_lines=30, color=RED))
```

### `Blink`

```python
Blink(mobject, time_on=0.5, time_off=0.5, blinks=1, hide_at_end=False, **kwargs)
```

Заставляет объект **мигать**: он повторно показывается `time_on` секунд / скрывается `time_off` секунд, `blinks` раз; часто используется вместе с `TypeWithCursor` для мигающего курсора (см. [01b-Печать-с-курсором](../Текст-и-числа/01b-Ввод-с-курсором-TypeWithCursor-UntypeWithCursor.md)). **Наследует** `Blink(Succession)` ← `AnimationGroup` ← `Animation`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательно) | объект, который мигает |
| `time_on` | `float` | `0.5` | длительность видимого состояния каждый раз |
| `time_off` | `float` | `0.5` | длительность скрытого состояния каждый раз |
| `blinks` | `int` | `1` | количество миганий |
| `hide_at_end` | `bool` | `False` | если `True`, в конце остаётся скрытым |
| `run_time` | `float` | вычисляется из `time_on`/`time_off`/`blinks` | `kwargs.pop('run_time')` **полностью отбрасывается**: фактическая длительность всегда `blinks × (time_on + time_off)` (`hide_at_end=False` добавляет ещё один `time_on`); передача `run_time=` в конструкторе не даёт эффекта |
| `**kwargs` | … | — | передаются внутреннему `Succession` (кроме `run_time`, см. строку выше) |

> **Возвращает**: экземпляр `Blink`.

Однострочник:

```python
win.play(Blink(Text("Blinking").scale(1.5), blinks=3))
```

#### Пример: Indicate / Flash / Blink демонстрируются по пунктам

Клип на странице демонстрирует Indicate → Flash → Blink в указанном порядке, по одному сегменту на каждую, причём каждый параметр подписан на экране.

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    Dot,
    Flash,
    Scene,
    Square,
    Text,
    VGroup,
    rush_from,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    Indicate,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  используется __main__ в конце файла


class Page_01_Indicate_and_Flash(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w=1280 / h=720 / hidden=True
        win.scene = self                          # параметр win.scene

        title = Text("Indicate / Flash / Blink",
                     font_size=38, color=GREEN).to_edge(UP)   # заголовок использует только ASCII: резервный шрифт надёжно работает в обоих движках
        win.play(Write(title), run_time=1.5)

        # —— шаг 1: Indicate(mobject, scale_factor, color, rate_func, **kwargs) ——
        s1a = Text("Indicate(sq, scale_factor=1.6,", font_size=32, color=GREY_B)
        s1b = Text("          color=RED, rate_func=there_and_back)", font_size=32, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.5).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            Indicate(
                sq,                                      # параметр mobject ✓
                scale_factor=1.6,                        # параметр scale_factor=1.6 ✓ (по умолчанию 1.2)
                color=RED,                               # параметр color=RED ✓ (по умолчанию PURE_YELLOW)
                rate_func=there_and_back,                # параметр rate_func ✓ (явно: уходит туда и возвращается)
            ),
            run_time=2.3,                                # параметр **kwargs(run_time): переопределён на уровне play ✓
        )
        win.play(FadeOut(sig1), FadeOut(sq), run_time=1.0)

        # —— шаг 2: Flash(point, line_length, num_lines, flash_radius,
        #                   line_stroke_width, color, time_width, run_time, **kwargs) ——
        s2a = Text("Flash(dot, line_length=0.3, num_lines=30,", font_size=30, color=GREY_B)
        s2b = Text("        flash_radius=0.18, line_stroke_width=5,", font_size=30, color=GREY_B)
        s2c = Text("        color=RED, time_width=1.5, rate_func=rush_from)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=DARK_GRAY).next_to(sig2, DOWN, buff=1.0)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            Flash(
                dot,                                     # параметр point (передача mobject → его центр) ✓
                line_length=0.3,                         # параметр line_length=0.3 ✓ (по умолчанию 0.2)
                num_lines=30,                            # параметр num_lines=30 ✓ (по умолчанию 12)
                flash_radius=0.18,                       # параметр flash_radius=0.18 ✓ (по умолчанию 0.1)
                line_stroke_width=5,                     # параметр line_stroke_width=5 ✓ (по умолчанию 3)
                color=RED,                               # параметр color=RED ✓ (по умолчанию PURE_YELLOW)
                time_width=1.5,                          # параметр time_width=1.5 ✓ (по умолчанию 1)
                run_time=2.0,                            # параметр run_time=1.2 ✓ (по умолчанию 1.0)
                rate_func=rush_from,                     # параметр **kwargs → передаётся в ShowPassingFlash каждой линии ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig2), FadeOut(dot), run_time=1.0)

        # —— шаг 3: Blink(mobject, time_on, time_off, blinks, hide_at_end, **kwargs) ——
        s3a = Text("Blink(txt, time_on=0.35, time_off=0.25,", font_size=32, color=GREY_B)
        s3b = Text("        blinks=3, hide_at_end=True)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        txt = Text("Blinking", font_size=48, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(txt)                                  #Blink не добавляет объект в сцену: сначала добавьте его в сцену, иначе он не сможет мигать
        win.play(
            Blink(
                txt,                                     # параметр mobject ✓
                time_on=0.35,                            # параметр time_on=0.35 ✓ (по умолчанию 0.5)
                time_off=0.25,                           # параметр time_off=0.25 ✓ (по умолчанию 0.5)
                blinks=3,                                # параметр blinks=3 ✓ (по умолчанию 1)
                hide_at_end=True,                        # параметр hide_at_end=True ✓ (по умолчанию False: в конце остаётся скрытым)
            ),
        )
        win.play(FadeOut(sig3), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Indicate_and_Flash,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Indicate-and-Flash.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Что делает этот код: открывает окно RTM, привязывает к нему сцену, сначала выводит заголовок, затем демонстрирует три сегмента.

- Сегмент 1: появляются подпись с параметрами и синий квадрат, затем `Indicate` увеличивает квадрат в 1.6×, окрашивает его в красный и возвращает к обычному виду.
- Сегмент 2: из центра тёмно-серой точки `Flash` излучает 30 коротких линий (`rate_func=rush_from` заставляет лучи выстреливать наружу).
- Сегмент 3: зелёный текст «Blinking» сначала добавляется в сцену через `self.add`, затем мигает 3 раза с `time_on=0.35` / `time_off=0.25`; `hide_at_end=True` оставляет его скрытым по завершении.

Каждый сегмент по завершении плавно убирает подпись и объект; в конце заголовок удаляется, а окно закрывается.

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01-Indicate-and-Flash.mp4" controls width="560"></video>

> Примечание:
>
> - `Blink` **не добавляет объект в сцену** — если забыть сначала выполнить `self.add(txt)`, получите чёрный экран, на котором ничего не мигает (пример спасает именно эта строка).
> - Не забудьте оставить **возвратную** кривую, например `there_and_back`, в `rate_func` у `Indicate`: половина «возврата» — именно её работа; если заменить её однонаправленной кривой, объект остановится в увеличенном и подсвеченном состоянии.
> - `**kwargs` у `Flash` напрямую передаются в `ShowPassingFlash` каждой линии; чтобы изменить ритм лучей, поместите `rate_func` внутрь `Flash(...)`.
> - `Blink` по умолчанию использует `hide_at_end=False`, поэтому после мигания объект остаётся; передайте `True`, чтобы объект «исчез после завершения».

См. также: [Circumscribe и Focus](02-Circumscribe-и-Focus-Circumscribe-FocusOn-Wiggle.md), [Развёртки и волны](01b-Проходы-и-волны-ShowPassingFlash-ApplyWave.md), [Семейство Grow](../Рост/01-Grow-семейство-Grow-из-точки-центра-края.md)
