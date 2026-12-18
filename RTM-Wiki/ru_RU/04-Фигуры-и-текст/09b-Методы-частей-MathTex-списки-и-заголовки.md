# Методы частей MathTex, списки и заголовки

Продолжая [LaTeX](09-LaTeX.md): методы окрашивания / извлечения / прозрачности для частей формул, а также маркированный список LaTeX и заголовок страницы. По одному примеру на метод, каждый из которых один раз меняет **каждый заполняемый параметр** этого метода.

> **Как разделяются части**: маркер `{{ }}` действует только **внутри одного строкового аргумента**; `MathTex("{{x}}^2+{{y}}^2={{z}}^2")` фактически разделяется всего на две части — `x` и `^2+{{y}}^2={{z}}^2` (это согласуется в обоих движках при тестировании). Чтобы окрашивать или извлекать по части, записывайте каждую часть как **отдельный аргумент**: `MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2")`. Каждый пример ниже использует последнюю форму.

## Параметры

### `MathTex.set_color_by_tex`

```python
def set_color_by_tex(self, tex: str, color: ParsableManimColor, **kwargs) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `tex` | `str` | обязательно | текст части (должен быть **точно равен** `tex_string` этой части, например `"x"`); в примере по очереди окрашиваются `x`/`y`/`z` |
| `color` | `ManimColor` | обязательно | целевой цвет; одну и ту же часть можно окрашивать по-разному в разных формулах (последняя формула в примере дважды связывает `x→ORANGE`, `z→PURPLE`) |

#### Пример: поочерёдное окрашивание x / y / z + двойное связывание

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("09b-set_color_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # записать заголовок

        # —— одна и та же формула, каждая из трёх частей окрашена один раз (по одной паре "tex / color" за раз) ——
        pairs = [("x", RED), ("y", GREEN), ("z", BLUE)]   # параметры "tex / color"
        for i, (tex, col) in enumerate(pairs):
            eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
            eq.set_color_by_tex(tex, col)   # параметры "tex = текст части / color = целевой цвет"
            eq.move_to([-4.2 + i * 4.2, 0.9, 0])
            cap = Text('set_color_by_tex("%s")' % tex, font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
            win.play(Write(eq), FadeIn(cap), run_time=1.2)   # по очереди окрасить x в красный, y в зелёный, z в синий

        # —— одну часть можно окрашивать по-разному в разных формулах ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
        eq2.set_color_by_tex("x", ORANGE)   # тот же "x", на этот раз оранжевый
        eq2.set_color_by_tex("z", PURPLE)   # ещё раз, фиолетовый
        eq2.move_to([-1.6, -1.7, 0])
        cap2 = Text('x->ORANGE  z->PURPLE', font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # связаны дважды
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: set_color_by_tex_to_color_map —— окрасить много частей сразу
```

Что делает этот код: один и тот же набор формул рисуется трижды, и каждый раз окрашивается ровно одна часть (`x` — красный, `y` — зелёный, `z` — синий), а подпись называет использованный в этот раз `tex`. Последняя формула вызывает `set_color_by_tex` дважды подряд для **одного и того же объекта**, делая `x` оранжевым, а `z` фиолетовым, тогда как `y` остаётся белым, — то есть цвет меняется на месте, и вызовы можно связывать в цепочку.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colorbytex.mp4" controls width="560"></video>

> Примечание: `tex` должен быть **точно равен** `tex_string` части (без поиска подстроки и без допуска различий в пробелах); окрашивание меняет только цвет, а не геометрию, поэтому оно не влияет на поиск через `get_part_by_tex`.

### `MathTex.set_color_by_tex_to_color_map`

```python
def set_color_by_tex_to_color_map(self, texs_to_color_map: dict[str, ParsableManimColor], **kwargs) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `texs_to_color_map` | `dict[str, color]` | обязательно | словарь «часть → цвет», окрашивающий много частей сразу; эквивалентно повторным вызовам `set_color_by_tex`. Его также можно передать аргументом конструктора `MathTex(..., tex_to_color_map={...})` (пример демонстрирует оба способа) |

#### Пример: форма метода + форма аргумента конструктора

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("09b-set_color_by_tex_to_color_map", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # записать заголовок

        # —— форма метода: передать один словарь сразу ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_color_by_tex_to_color_map({"x": RED, "y": GREEN, "z": BLUE})   # параметр "texs_to_color_map"
        eq.move_to([0, 0.9, 0])
        cap = Text("set_color_by_tex_to_color_map({...})", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)   # окрасить три части сразу

        # —— форма аргумента конструктора: полностью эквивалентна, просто записывается в MathTex(...) ——
        eq2 = MathTex("{{a}}^2", "+", "{{b}}^2", "=", "{{c}}^2", font_size=72,
                      tex_to_color_map={"a": ORANGE, "b": TEAL, "c": PURPLE})   # параметр "tex_to_color_map"
        eq2.move_to([0, -1.7, 0])
        cap2 = Text("MathTex(..., tex_to_color_map={...})", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # окрашено при создании
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: get_part_by_tex —— извлечение одной части =====================
```

Что делает этот код: формула выше передаёт `{"x": RED, "y": GREEN, "z": BLUE}` в форме метода, окрашивая три части сразу; формула ниже записывает тот же словарь в аргумент конструктора `tex_to_color_map=` с точно таким же эффектом — разница только в том, задаётся ли он при создании объекта или после.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colormap.mp4" controls width="560"></video>

> Примечание: части, названные в словаре, но отсутствующие в формуле, **молча игнорируются** (без ошибки), поэтому опечатка в ключе не приведёт к падению, но и ничего не окрасит — после этого безопаснее всего взглянуть на кадр.

### `MathTex.get_part_by_tex`

```python
def get_part_by_tex(self, tex: str, **kwargs) -> Mobject:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `tex` | `str` | обязательно | текст части; **возвращает `None`, если совпадений нет** (ошибки не возникает — `AttributeError` появляется только при последующем использовании `part.width`, это согласуется в обоих движках при тестировании) |

Возвращает подобъект соответствующей части.

#### Пример: извлечение части, чтобы обвести её рамкой / переместить отдельно

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetPartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("09b-get_part_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # записать заголовок

        # —— извлечённый подобъект можно анимировать отдельно (здесь — обведён рамкой) ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72).move_to([0, 0.9, 0])
        part = eq.get_part_by_tex("y")   # параметр "tex = текст части"
        box = Rectangle(width=part.width + 0.3, height=part.height + 0.3,
                        color=YELLOW).move_to(part.get_center())   # обвести рамкой только "y"
        win.play(Write(eq), run_time=1.2)   # сначала записать формулу
        win.play(Create(box), run_time=1.0)   # обвести рамкой извлечённую часть

        # —— извлечённую часть также можно перемещать отдельно ——
        eq2 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72).move_to([0, -1.7, 0])
        part2 = eq2.get_part_by_tex("b")
        win.play(Write(eq2), run_time=1.2)
        win.play(part2.animate.shift(UP * 1.2), run_time=1.2)   # поднять "b" отдельно
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 4: set_opacity_by_tex —— выделить одну, приглушить остальные =========
```

Что делает этот код: первая формула извлекает часть `y` и строит по её ширине и высоте жёлтую рамку, точно подходящую к ней; вторая извлекает часть `b` и с помощью `.animate.shift(UP * 1.2)` поднимает её **отдельно** — оба примера показывают, что вы получаете настоящий подобъект, который можно измерять и анимировать независимо.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-getpart.mp4" controls width="560"></video>

> Примечание: возвращается **сам подобъект в сцене** (не копия), поэтому его преобразование напрямую меняет формулу на экране; если совпадений нет, вы получаете `None`, поэтому перед использованием проверяйте на null.

### `MathTex.set_opacity_by_tex`

```python
def set_opacity_by_tex(self, tex: str, opacity: float = 0.5, remaining_opacity: float | None = None, **kwargs) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `tex` | `str` | обязательно | часть, для которой задаётся прозрачность |
| `opacity` | `float` | `0.5` | прозрачность этой части; в примере сначала используется значение по умолчанию 0.5, затем явно задаётся `1.0` |
| `remaining_opacity` | `float \| None` | `None` | прозрачность остальных частей; не указывайте его, чтобы «изменить только эту», или укажите, чтобы «выделить одну и приглушить остальные» (в примере используются `0.25` / `0.3`) |

#### Пример: значение по умолчанию / явное выделение / смена фокуса

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("09b-set_opacity_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # записать заголовок

        # —— opacity по умолчанию равна 0.5; без remaining_opacity ничего больше не меняется ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_opacity_by_tex("y")   # только параметр "tex": opacity=0.5 по умолчанию
        eq.move_to([-2.2, 0.9, 0])
        cap = Text("set_opacity_by_tex('y')", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)

        # —— opacity явно + remaining_opacity: фокус яркий, остальное темнее ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq2.set_opacity_by_tex("y", opacity=1.0, remaining_opacity=0.25)   # параметры "opacity / remaining_opacity"
        eq2.move_to([2.2, 0.9, 0])
        cap2 = Text("opacity=1.0 remaining=0.25", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.4)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)

        # —— два вызова для одной формулы: по очереди выделяются разные части ——
        eq3 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72)
        eq3.set_opacity_by_tex("b", opacity=1.0, remaining_opacity=0.3)
        eq3.move_to([0, -1.7, 0])
        cap3 = Text("highlight 'b'", font_size=18, color=GREY_B).next_to(eq3, DOWN, buff=0.35)
        win.play(Write(eq3), FadeIn(cap3), run_time=1.2)
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 5: MathTexPart —— перебор частей и чтение tex_string =====
```

Что делает этот код:

- В левом примере задан только `tex="y"`, поэтому `y` становится прозрачным до значения по умолчанию 0.5, а остальные части не меняются.
- В правом примере заданы и `opacity=1.0`, и `remaining_opacity=0.25`, поэтому `y` самый яркий, а всё остальное приглушено («выделение фокуса»).
- Нижний пример повторяет то же использование на другой формуле.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-opacitybytex.mp4" controls width="560"></video>

> Примечание: `remaining_opacity` и `opacity` — **два независимых** значения: если не указывать первое, остальные части остаются как есть; если указать — они меняются; последовательные вызовы перезаписывают значения, заданные для этих частей в прошлый раз.

### `MathTexPart`

```python
# не создаётся напрямую: внутренний класс, представляющий одну часть после разделения в MathTex
```

| Элемент | Тип | Описание |
| --- | --- | --- |
| `.tex_string` | `str` | LaTeX-текст этой части, используемый для сопоставления / отображения |
| (не создаётся напрямую) | — | экземпляры создаются внутри `MathTex`; вы встречаете их при переборе `MathTex.submobjects` или `.family_members_with_points()` |

#### Пример: перебор частей и вывод `tex_string` каждой

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("09b-MathTexPart", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # записать заголовок

        # —— перебор подобъектов: каждый MathTexPart несёт собственный .tex_string ——
        eq = MathTex(r"{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=64)
        eq.move_to([0, 1.4, 0])
        win.play(Write(eq), run_time=1.5)   # сначала записать формулу

        labels = VGroup()   # по очереди вывести tex_string каждой части ниже
        for i, part in enumerate(eq.submobjects):
            txt = getattr(part, "tex_string", "(no tex_string)")   # атрибут "tex_string"
            labels.add(Text("%d: %s" % (i, txt), font_size=18, color=GREY_B))
        labels.arrange(DOWN, buff=0.08).next_to(eq, DOWN, buff=0.35)
        win.play(FadeIn(labels), run_time=1.2)   # перечислить тексты частей по одному
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 6: BulletedList —— маркированный список =========================
```

Что делает этот код: он перебирает `submobjects` формулы по одному, читает `tex_string` каждого `MathTexPart` и размещает их ниже в виде списка подписей — на экране видны пары вроде `0: x`, `1: ^2`, `2: +`… и именно этот текст методы выше используют для сопоставления частей.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-parts.mp4" controls width="560"></video>

> Примечание: **порядок `submobjects` — это порядок записи в LaTeX** (включая небуквенные части, такие как `^2` и `+`), поэтому при поиске по индексу считайте в этом порядке.

### `BulletedList`

```python
def __init__(self, *items: str, buff: float = MED_LARGE_BUFF, dot_scale_factor: float = 2, tex_environment: str | None = None, dot_buff: float = SMALL_BUFF, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*items` | `str...` | обязательно | по одной строке на элемент; в примере используется три / три элемента |
| `buff` | `float` | `MED_LARGE_BUFF` (0.5) | расстояние между элементами; в примере для сравнения оно уменьшено до `0.6 ×` |
| `dot_scale_factor` | `float` | `2` | масштаб маркера-точки; в примере он увеличен до 4 |
| `tex_environment` | `str \| None` | `None` | **не изменять**: внешнее окружение LaTeX; обычно просто оставьте значение по умолчанию (изменение подменяет окружение вёрстки всего списка) |
| `fade_all_but(index_or_string, opacity=0.5)` | метод | — | поддерживаются только **индексы**: передача строки вызывает `Exception: Could not locate part by provided tex string '…'` (у `tex_string` элемента `BulletedList` в конце стоит разрыв строки `\\`, поэтому не совпадает ни обычный текст, ни `\item x`; **согласуется в обоих движках**). В примере используются только индексы |

#### Пример: расстояние по умолчанию / уменьшенное расстояние + увеличенная точка / `fade_all_but` меняет фокус

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BulletedListDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("09b-BulletedList", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # записать заголовок

        # —— buff по умолчанию, dot_scale_factor по умолчанию равен 2 ——
        bl = BulletedList("first item", "second item", "third item",
                          font_size=40)   # параметр "*items"
        bl.move_to([-3.2, 0.9, 0])
        win.play(Write(bl), run_time=1.3)   # расстояние и размер точки по умолчанию

        # —— buff уменьшен + dot_scale_factor увеличен ——
        bl2 = BulletedList("tight", "spacing", "list", font_size=40,
                           buff=MED_LARGE_BUFF * 0.6,   # параметр "buff": расстояние между элементами
                           dot_scale_factor=3,
                           dot_buff=SMALL_BUFF * 2.0)   # параметр "dot_scale_factor": увеличение точки
        bl2.move_to([2.6, 0.9, 0])
        cap2 = Text("buff=0.6x  dot_scale_factor=3", font_size=18, color=GREY_B).next_to(bl2, DOWN, buff=0.4)
        win.play(Write(bl2), FadeIn(cap2), run_time=1.3)

        # —— fade_all_but: приглушить все элементы, кроме одного, по "индексу" ——
        bl3 = BulletedList("alpha", "beta", "gamma", font_size=40).move_to([-1.6, -1.3, 0])
        win.play(Write(bl3), run_time=1.2)
        cap3 = Text("fade_all_but(1, opacity=0.25)", font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45)
        bl3.fade_all_but(1, opacity=0.25)   # параметр "index_or_string=1": только элемент 1 остаётся как есть
        win.play(FadeIn(cap3), run_time=0.9)
        bl3.fade_all_but(2, opacity=0.25)   # переключить параметр на 2: теперь приглушаются элементы 0 и 1
        cap3.become(Text("fade_all_but(2, opacity=0.25)",
                         font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45))
        win.play(Wait(0.9))
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 7: Title —— заголовок страницы и его подчёркивание ==========
```

Что делает этот код:

- Слева — список с параметрами по умолчанию.
- Справа `buff` уменьшен до 0.6×, а `dot_scale_factor` увеличен до 4, поэтому элементы расположены плотнее, а точки крупнее.
- Нижний пример демонстрирует два индекса `fade_all_but`: сначала `1` (яркий только `beta`), затем `2` (приглушены и `alpha`, и `beta`, остаётся только `gamma`).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-bulletedlist.mp4" controls width="560"></video>

> Примечание: `fade_all_but` меняет до заданной `opacity` только **приглушаемые** элементы; элементы, приглушённые раньше и не входящие в «остальные» этого вызова, **не восстанавливаются автоматически** (после второго вызова в примере `beta` всё ещё приглушён); чтобы восстановить их по одному, вызовите `set_opacity` для каждого элемента самостоятельно.

### `Title`

```python
def __init__(self, *text_parts: str, include_underline: bool = True, match_underline_width_to_text: bool = False, underline_buff: float = MED_SMALL_BUFF, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*text_parts` | `str...` | обязательно | текст заголовка; его можно разделить на несколько частей (чтобы окрашивать их отдельно); в примере приведены четыре варианта с одной частью |
| `include_underline` | `bool` | `True` | рисовать ли подчёркивание; `False` означает, что линии вообще нет |
| `match_underline_width_to_text` | `bool` | `False` | ширина подчёркивания: `False` — на всю ширину экрана, `True` — по ширине текста |
| `underline_buff` | `float` | `MED_SMALL_BUFF` (0.25) | зазор между подчёркиванием и текстом; в примере используется `0.55` для заметно большего зазора |

#### Пример: четыре комбинации (по умолчанию / полоса по ширине текста / без подчёркивания / широкий зазор)

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TitleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"

        # —— по умолчанию: идёт с подчёркиванием на всю ширину экрана ——
        t1 = Title("Chapter 1")   # параметр "*text_parts"
        win.play(Write(t1), run_time=1.2)   # подчёркивание по умолчанию занимает всю ширину экрана
        win.play(FadeOut(t1), run_time=0.8)

        # —— match_underline_width_to_text: подчёркивание только по ширине текста ——
        t2 = Title("Chapter 2", match_underline_width_to_text=True)   # параметр "match_underline_width_to_text=True"
        win.play(Write(t2), run_time=1.2)
        win.play(FadeOut(t2), run_time=0.8)

        # —— include_underline=False: подчёркивания нет вообще ——
        t3 = Title("Chapter 3", include_underline=False)   # параметр "include_underline=False"
        win.play(Write(t3), run_time=1.2)
        win.play(FadeOut(t3), run_time=0.8)

        # —— underline_buff: зазор между подчёркиванием и текстом ——
        t4 = Title("Chapter 4", match_underline_width_to_text=True,
                   underline_buff=0.55)   # параметр "underline_buff=0.55" (по умолчанию MED_SMALL_BUFF)
        win.play(Write(t4), run_time=1.5)   # подчёркивание заметно дальше от текста
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: по очереди появляются четыре заголовка, которые затем исчезают.

- Первый не передаёт ничего, поэтому подчёркивание занимает всю ширину экрана.
- Второй использует `match_underline_width_to_text=True`, поэтому подчёркивание совпадает с шириной текста.
- Третий использует `include_underline=False`, поэтому подчёркивания нет.
- Четвёртый увеличивает `underline_buff` до 0.55, заметно расширяя зазор от текста.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-title.mp4" controls width="560"></video>

> Примечание: по умолчанию `Title` прилегает к **верхнему краю** экрана и занимает всю ширину, поэтому работает как заголовок страницы; несколько текстовых частей (`Title("A", "B")`) объединяются в одну строку и могут быть окрашены отдельно.

---

См. также: [LaTeX](09-LaTeX.md) · [Text](08-Text.md) · [Фигурные скобки](16-Аннотации-фигурными-скобками.md)
