# Посимвольное написание и стирание: AddTextLetterByLetter и компания

Три класса анимации, которые показывают/скрывают `Text` по одному символу за раз. `AddTextLetterByLetter` и `RemoveTextLetterByLetter` прошли проверку рендеринга (покадрово согласованы в обоих движках); `AddTextWordByWord` — сломанная upstream-реализация, не рекомендуется (см. ниже).

Про эффект печатной машинки с курсором см. [01b-Ввод-с-курсором-TypeWithCursor-UntypeWithCursor](01b-Ввод-с-курсором-TypeWithCursor-UntypeWithCursor.md). `Write`/`Unwrite` — это «написать/стереть одним штрихом», они относятся к главе о создании и удалении, см. [Создание и семейство рисования](../Создание-и-удаление/01-Create-и-семейство-рисования-Create-Write-DrawBorderThenFill-ShowPartial.md) и [Обратное удаление](../Создание-и-удаление/02-Обратное-удаление-Uncreate-Unwrite-Add.md); на этой странице они не рассматриваются.

## Параметры

### `AddTextLetterByLetter` 

```python
AddTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                      rate_func=linear, time_per_char=0.1, run_time=None,
                      reverse_rate_function=False, introducer=True, **kwargs)
```

Заставляет `Text` **выскакивать по одной букве** (показывает его символ за символом, а не проявляет плавно); `time_per_char` управляет скоростью набора. Если `run_time` не передан, он вычисляется автоматически как `max(1/frame rate, time_per_char) * number of characters`. **Поддерживает только `Text`, не `MathTex`**; пустой текст вызывает `ValueError`. **Наследует** `AddTextLetterByLetter(ShowIncreasingSubsets)` ← `Animation`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `text` | `Text` | — | текст, раскрываемый по одной букве (должен быть непустым) |
| `suspend_mobject_updating` | `bool` | `False` | приостанавливать ли updater'ы |
| `int_func` | `Callable` | `np.ceil` | функция округления прогресса (`ceil` = показать, как только достигнуто) |
| `rate_func` | `Callable` | `linear` | равномерная скорость набора |
| `time_per_char` | `float` | `0.1` | минимальный интервал показа одного символа (в секундах) |
| `run_time` | `float \| None` | `None` | если не передан, автоматически = `max(1/frame_rate, time_per_char) * len(text)` |
| `reverse_rate_function` | `bool` | `False` | если `True`, набирает в обратном порядке |
| `introducer` | `bool` | `True` | добавить в сцену перед проигрыванием |
| `**kwargs` | — | — | общие параметры `ShowIncreasingSubsets`/`Animation` |

> **Возвращает**: экземпляр `AddTextLetterByLetter`.

Однострочный вариант:

```python
t = Text("Typing...", font_size=48)
win.play(AddTextLetterByLetter(t, time_per_char=0.15))
```

### `RemoveTextLetterByLetter` 

```python
RemoveTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                         rate_func=linear, time_per_char=0.1, run_time=None,
                         reverse_rate_function=True, introducer=False, remover=True, **kwargs)
```

Обратное воспроизведение родителя — **исчезает по одной букве** и по завершении удаляется из сцены. Единственное отличие от родителя — значения по умолчанию, которые уже видны в сигнатуре. **Наследует** `RemoveTextLetterByLetter(AddTextLetterByLetter)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `text` | `Text` | — | текст, удаляемый по одной букве |
| `suspend_mobject_updating` | `bool` | `False` | приостанавливать ли updater'ы |
| `int_func` | `Callable` | `np.ceil` | функция округления прогресса |
| `rate_func` | `Callable` | `linear` | равномерная |
| `time_per_char` | `float` | `0.1` | интервал на один символ (в секундах) |
| `run_time` | `float \| None` | `None` | вычисляется автоматически так же, как у родителя |
| `reverse_rate_function` | `bool` | `True` | проигрывать в обратном порядке (в отличие от `False` у родителя) |
| `introducer` | `bool` | `False` | не добавляется в сцену перед проигрыванием (в отличие от `True` у родителя) |
| `remover` | `bool` | `True` | удалить из сцены по завершении |
| `**kwargs` | — | — | общие параметры `ShowIncreasingSubsets`/`Animation` |

> **Возвращает**: экземпляр `RemoveTextLetterByLetter`.

Однострочный вариант:

```python
t = Text("Vanishing")
self.add(t)
win.play(RemoveTextLetterByLetter(t))
```

### `AddTextWordByWord` (сломанная upstream-реализация, не рекомендуется)

```python
AddTextWordByWord(text_mobject, run_time=None, time_per_char=0.06, **kwargs)
```

Он задуман так, чтобы появляться «по одному слову за раз», но в исходнике upstream стоит пометка `# TODO, this is broken...`, а в его docstring также сказано *в настоящее время сломан*: разбиение простого `Text` на слова ничего не даёт, поэтому отрисовывается статичный кадр — тот же результат; это баг upstream, а не пробел в RTM. **Не рекомендуется в новых скриптах**; для эффекта «слово за словом» используйте построчное разбиение `Text` вместе с `LaggedStart(FadeIn)`. **Наследует** `AddTextWordByWord(Succession)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `text_mobject` | `Text` | — | текст, раскрываемый слово за словом |
| `run_time` | `float \| None` | `None` | общая длительность (вычисляется из внутренней последовательности, если не передан) |
| `time_per_char` | `float` | `0.06` | интервал на одно слово |
| `**kwargs` | — | — | общие параметры `Succession`/`AnimationGroup` |

> **Возвращает**: экземпляр `AddTextWordByWord` (создавать не рекомендуется).

#### Пример: AddTextLetterByLetter / RemoveTextLetterByLetter с демонстрацией по пунктам

Клип на странице демонстрирует AddTextLetterByLetter → RemoveTextLetterByLetter в указанном порядке, по одному сегменту, с подписью каждого параметра на экране.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    AddTextLetterByLetter,
    RemoveTextLetterByLetter,
    Scene,
    Text,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  используется в __main__ в конце файла


class Page_01_Writing_and_Unwriting(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w=1280 / h=720 / hidden=True
        win.scene = self                          # параметр win.scene

        title = Text("AddTextLetterByLetter / RemoveTextLetterByLetter",
                     font_size=34, color=GREEN).to_edge(UP)   #заголовок использует только ASCII: подстановка шрифта надёжно работает в обоих движках
        win.play(Write(title), run_time=1.5)

        # —— шаг 1: AddTextLetterByLetter(...) ——
        s1a = Text("AddTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s1b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.25,",
                   font_size=28, color=GREY_B)
        s1c = Text("    run_time=3.7, reverse_rate_function=False, introducer=True)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        a01 = Text("Typing...", font_size=50, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            AddTextLetterByLetter(
                a01,                                   # параметр text ✓ (поддерживается только Text)
                suspend_mobject_updating=False,        # параметр suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # параметр int_func=np.ceil ✓ (показывается, как только достигнуто)
                rate_func=linear,                      # параметр rate_func=linear ✓ (равномерная скорость набора)
                time_per_char=0.25,                    # параметр time_per_char=0.25 ✓ (по умолчанию 0.1)
                run_time=3.7,                          # параметр run_time=2.4 ✓ (если не передан, вычисляется по числу символов)
                reverse_rate_function=False,           # параметр reverse_rate_function=False ✓
                introducer=True,                       # параметр introducer=True ✓ (добавляется в сцену перед проигрыванием)
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig1), FadeOut(a01), run_time=1.0)

        # —— шаг 2: RemoveTextLetterByLetter(...) ——
        s2a = Text("RemoveTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s2b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.2,",
                   font_size=28, color=GREY_B)
        s2c = Text("    run_time=3.2, reverse_rate_function=True, introducer=False,",
                   font_size=28, color=GREY_B)
        s2d = Text("    remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        b01 = Text("Vanishing", font_size=50, color=RED).next_to(sig2, DOWN, buff=0.7)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(b01)                                  # параметр introducer=False → сначала добавляется в сцену вручную
        win.play(
            RemoveTextLetterByLetter(
                b01,                                   # параметр text ✓
                suspend_mobject_updating=False,        # параметр suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # параметр int_func=np.ceil ✓
                rate_func=linear,                      # параметр rate_func=linear ✓
                time_per_char=0.2,                     # параметр time_per_char=0.2 ✓
                run_time=3.2,                          # параметр run_time=2.0 ✓
                reverse_rate_function=True,            # параметр reverse_rate_function=True ✓ (в отличие от False у родителя)
                introducer=False,                      # параметр introducer=False ✓ (в отличие от True у родителя)
                remover=True,                          # параметр remover=True ✓ (удаляется из сцены по завершении)
            ),
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Writing_and_Unwriting,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Writing-and-Unwriting.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Что делает этот код: сначала выводит заголовок, затем демонстрирует два сегмента набора текста.

- Сегмент 1: синий «Typing...» выскакивает по одному символу с `time_per_char=0.25` (`run_time=2.4` переопределяет автоматическую длительность).
- Сегмент 2: красный «Vanishing» сначала добавляется в сцену через `self.add` (`introducer=False` не добавляет его автоматически), затем исчезает по одному символу с конца при `reverse_rate_function=True`; `remover=True` удаляет весь текст из сцены по завершении.

После запуска в консоли это можно посчитать: число символов в каждом сегменте × `time_per_char` даёт его ритм.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01-Writing-and-Unwriting.mp4" controls width="560"></video>

> Примечание:
>
> - `RemoveTextLetterByLetter` по умолчанию использует `introducer=False`: **без предварительного `self.add(...)` объекта вообще нет в сцене**, и анимация крутится впустую; у родителя `AddTextLetterByLetter` всё наоборот (`introducer=True` добавляет его автоматически).
> - Оба класса **поддерживают только `Text`**; если передать им `MathTex`, всё сломается.
> - Что касается `run_time`: если нужен «равномерный набор», задайте его не меньше `time_per_char * число символов`; слишком маленькое значение — и символы выскакивают, сбиваясь в кучу.
