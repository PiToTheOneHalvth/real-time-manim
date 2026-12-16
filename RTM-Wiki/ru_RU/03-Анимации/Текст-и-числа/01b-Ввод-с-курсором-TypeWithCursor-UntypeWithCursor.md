# Ввод с курсором: TypeWithCursor / UntypeWithCursor

Эффект печатной машинки, при котором mobject-курсор следует за концом по мере ввода каждого символа, и его версия с обратным воспроизведением.

## Параметры

### `TypeWithCursor`

```python
TypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
               time_per_char=0.1, run_time=None, **kwargs)
```

Печатает символ за символом, пока **курсор следует за концом**, перемещаясь вправо по мере вывода символов (`buff` управляет промежутком); по завершении можно оставить курсор или скрыть его. Часто используется вместе с `Blink` для полноценного эффекта ввода (см. [01-Indicate-и-Flash-Indicate-Flash-Blink](../Акцентирование-и-выделение/01-Indicate-и-Flash-Indicate-Flash-Blink.md)).

**Наследует** `TypeWithCursor(ShowIncreasingSubsets) ← Animation`. При `run_time=None` он вычисляется автоматически как `time_per_char × number of characters` (0.14×9=1.26 с в комментариях к примеру — это ровно этот случай).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `text` | `Text` | — | вводимый текст |
| `cursor` | `Mobject` | — (обязательный, без значения по умолчанию) | курсор (например, тонкий прямоугольник / нижнее подчёркивание); во время анимации его положение временно меняется |
| `buff` | `float` | `0.1` | промежуток между курсором и последним символом |
| `keep_cursor_y` | `bool` | `True` | `True` удерживает y курсора в центре всего текста, иначе он следует за центром текущего символа |
| `leave_cursor_on` | `bool` | `True` | оставлять ли курсор после окончания анимации (`False` скрывает его) |
| `time_per_char` | `float` | `0.1` | интервал на символ (также определяет автоматическую длительность при `run_time=None`) |
| `run_time` | `float \| None` | `None` (→ `time_per_char × number of characters`) | явная передача переопределяет автоматическое значение |
| `rate_func` | `Callable` | `smooth` (`Animation` default) | Собственная версия RTM **не имеет** значения по умолчанию `linear`, которое есть у `AddTextLetterByLetter` в CE |
| `reverse_rate_function` | `bool` | `False` | обратное направление (передаётся в `Animation` через `**kwargs`, **не является явным параметром**) |
| `introducer` | `bool` | `False` (`Animation` default) | Собственная версия RTM **не фиксирует его** (используется значение по умолчанию `False` из `Animation`; можно явно передать `True`, как в примере) |
| `**kwargs` | — | — | Общие параметры `Animation` (`suspend_mobject_updating`, …). В версии RTM нет значений по умолчанию `int_func` / `suspend_mobject_updating=False`, которые есть у `AddTextLetterByLetter` в CE |

> **Возвращает**: экземпляр `TypeWithCursor`.

Короткий пример:

```python
text = Text("Inserting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
win.play(TypeWithCursor(text, cursor))
win.play(Blink(cursor, blinks=2))
```

### `UntypeWithCursor` 

```python
UntypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
                 time_per_char=0.1, run_time=None, **kwargs)
```

**Обратный ввод** с курсором (символы исчезают с конца один за другим, курсор следует за ними), по завершении удаляется из сцены — для кадра, где «этот ввод удаляется». **Наследует** `UntypeWithCursor(Animation)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `text` | `Text` | — | текст, удаляемый символ за символом |
| `cursor` | `VMobject` | — (**обязательный, без значения по умолчанию**) | в собственной версии RTM `cursor` — **второй позиционный обязательный параметр**, без значения по умолчанию `None` |
| `buff` | `float` | `0.1` | промежуток между курсором и последним символом |
| `keep_cursor_y` | `bool` | `True` | фиксирует y курсора |
| `leave_cursor_on` | `bool` | `True` | оставлять ли курсор по завершении |
| `time_per_char` | `float` | `0.1` | интервал на символ |
| `run_time` | `float \| None` | `None` (→ `time_per_char × number of characters`) | явная передача переопределяет автоматическое значение |
| `reverse_rate_function` / `remover` | — | — | В собственной версии RTM **нет ни одного из этих параметров** (как и `introducer`); обратное направление жёстко задано в классе (`index = n - floor(alpha*n)`), поэтому `remover`/`introducer` можно передать только через `**kwargs` в `Animation`, а `clean_up_from_scene` — это `pass` базового класса, поэтому по завершении он фактически ничего не удаляет из сцены. Только версия ManimCE имеет эти два явных параметра |
| `**kwargs` | — | — | Общие параметры `Animation` (`rate_func` и т. д.) |

> **Возвращает**: экземпляр `UntypeWithCursor`.

Короткий пример:

```python
text = Text("Deleting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
self.add(text)
win.play(UntypeWithCursor(text, cursor))
```

#### Пример: TypeWithCursor / UntypeWithCursor демонстрируются по пунктам

В клипе со страницы демонстрируются TypeWithCursor (включая двукратное мигание курсора после завершения) → UntypeWithCursor в указанном порядке, по одному сегменту, причём на экране подписан каждый параметр.

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    UP,
    Rectangle,
    Scene,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    TypeWithCursor,
    UntypeWithCursor,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  используется __main__ в конце файла


class Page_01b_Typing_with_a_Cursor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w=1280 / h=720 / hidden=True
        win.scene = self                          # параметр win.scene

        title = Text("TypeWithCursor / UntypeWithCursor",
                     font_size=34, color=GREEN).to_edge(UP)   #title использует только ASCII: резервный шрифт остаётся надёжным в обоих движках
        win.play(Write(title), run_time=1.5)

        # —— шаг 1: TypeWithCursor(text, cursor, buff, keep_cursor_y,
        #                           leave_cursor_on, time_per_char, ...) ——
        s1a = Text("TypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s1b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s1c = Text("    time_per_char=0.14, reverse_rate_function=False,",
                   font_size=28, color=GREY_B)
        s1d = Text("    introducer=True)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c, s1d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt01 = Text("Inserting", color=PURPLE, font_size=52).next_to(sig1, DOWN, buff=0.6)
        cur01 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,   # цвет курсора: задаётся при создании курсора
                          height=1.0, width=0.14).move_to(txt01[0])
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            TypeWithCursor(
                txt01,                                # параметр text ✓
                cur01,                                # параметр cursor ✓ (тонкий прямоугольный курсор, RED)
                buff=0.12,                            # параметр buff=0.12 ✓ (по умолчанию 0.1: промежуток между курсором и последним символом)
                keep_cursor_y=True,                   # параметр keep_cursor_y=True ✓ (y зафиксирован в центре всего текста)
                leave_cursor_on=True,                 # параметр leave_cursor_on=True ✓ (курсор остаётся по завершении)
                time_per_char=0.14,                   # параметр time_per_char=0.14 ✓ (по умолчанию 0.1)
                reverse_rate_function=False,          # параметр reverse_rate_function=False ✓
                introducer=True,                      # параметр introducer=True ✓ (добавляется в сцену перед воспроизведением)
            ),
            Wait(2.5),                                # немного длиннее автоматического run_time (=0.14*9=1.26s), чтобы последний кадр достиг alpha 1
        )
        win.play(                                     # пример со страницы: мигнуть курсором дважды после ввода
            Blink(
                cur01,                                # параметр mobject ✓
                time_on=0.3,                          # параметр time_on=0.3 ✓
                time_off=0.3,                         # параметр time_off=0.3 ✓
                blinks=2,                             # параметр blinks=2 ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig1), FadeOut(txt01), FadeOut(cur01), run_time=1.0)

        # —— шаг 2: UntypeWithCursor(text, cursor, ..., reverse_rate_function=True,
        #                             introducer=False, remover=True) ——
        s2a = Text("UntypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s2b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s2c = Text("    time_per_char=0.14, reverse_rate_function=True,",
                   font_size=28, color=GREY_B)
        s2d = Text("    introducer=False, remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt02 = Text("Deleting", color=PURPLE, font_size=52).next_to(sig2, DOWN, buff=0.6)
        cur02 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,
                          height=1.0, width=0.14).move_to(txt02[0])
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(txt02, cur02)                        # параметр introducer=False → сначала добавлено в сцену вручную
        win.play(
            UntypeWithCursor(
                txt02,                                # параметр text ✓
                cur02,                                # параметр cursor ✓
                buff=0.12,                            # параметр buff ✓ (унаследован от TypeWithCursor)
                keep_cursor_y=True,                   # параметр keep_cursor_y ✓
                leave_cursor_on=True,                 # параметр leave_cursor_on ✓
                time_per_char=0.14,                   # параметр time_per_char=0.14 ✓
                reverse_rate_function=True,           # параметр reverse_rate_function=True ✓ (в отличие от False у родителя)
                introducer=False,                     # параметр introducer=False ✓ (в отличие от True у родителя)
                remover=True,                         # параметр remover=True ✓ (удаляется из сцены по завершении)
            ),
            Wait(2.5),                                # как выше: растягиваем длительность, чтобы последний кадр достиг alpha 1
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Typing_with_a_Cursor,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Typing-with-a-Cursor.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Что делает этот код: два сегмента — один печатает в прямом направлении, другой удаляет в обратном.

- Первый сегмент — печатная машинка: тонкий красный прямоугольный курсор прикреплён к началу "Inserting"; `TypeWithCursor` печатает его символ за символом с `time_per_char=0.14`, пока курсор движется вправо позади него (`buff=0.12` оставляет промежуток); когда ввод заканчивается, курсор остаётся (`leave_cursor_on=True`), и `Blink` мигает им дважды; `Wait(1.6)` растягивает этот такт за пределы автоматической длительности (0.14×9=1.26 с), чтобы последний кадр достиг прогресса 1.
- Второй сегмент воспроизводится в обратном направлении: "Deleting" и курсор сначала добавляются в сцену через `self.add` (`introducer=False`); `UntypeWithCursor` удаляет символы с конца один за другим, пока курсор оттягивается вместе с ними, а по завершении весь текст удаляется из сцены.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01b-Typing-with-a-Cursor.mp4" controls width="560"></video>

> Примечание:
>
> - Курсор — это обычный mobject, поэтому **его цвет/толщина задаются при создании** (в примере используется тонкий красный прямоугольник); в сигнатуре анимации нет параметра цвета.
> - `introducer` у `UntypeWithCursor` **не является явным параметром** в собственной версии RTM (он попадает в `Animation` через `**kwargs`, по умолчанию `False`) — без предварительного `self.add(text, cursor)` объект не находится в сцене, и анимация крутится впустую.
> - Если вы хотите, чтобы ритм ввода был детерминированным, не сжимайте анимацию, которая имеет собственную общую длительность, например `Blink`, с помощью `run_time` на уровне play: они по-разному обрабатывают «сокращённую семантику», и фаза мигания смещается (в примере `Blink(..., run_time=1.2)` — ровно этот случай, см. примечание о сравнении).

Не демонстрируется:

- «цвет» курсора отсутствует в сигнатуре анимации — `cursor` это просто mobject, и его цвет задаётся при создании прямоугольника (в примере используется RED, в примере со страницы — GREY_A).
- `UntypeWithCursor(reverse_rate_function=...)` / `(remover=...)` — в собственной версии RTM **нет ни одного из этих параметров** (обратное направление жёстко задано в классе, и `remover` не удаляет объект из сцены, даже если его передать).
- остальные общие параметры в `**kwargs` не дают визуального эффекта.

См. также: [Написание и стирание](01-Посимвольное-написание-и-стирание-AddTextLetterByLetter-и-компания.md) · [Анимации чисел](02-Анимации-чисел-ChangingDecimal-ChangeDecimalToValue.md)
