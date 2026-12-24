# LaTeX

В этом разделе рассматриваются три класса вёрстки `Tex` / `MathTex` / `SingleStringMathTex`: смешивание обычного текста с формулами, чистые формулы (с разбиваемыми частями) и легчайшая формула из одной строки. Для каждого класса приводится один пример.

> **И RTM, и ManimCE работают через LaTeX**: `Tex` / `MathTex` требуют наличия работоспособного дистрибутива LaTeX на машине; если вы не хотите устанавливать LaTeX, используйте [Typst](10-Typst.md) (`Typst` / `TypstMath` или просто пишите `MathTex`, и RTM направит его автоматически).
>
> **Первый рендер ожидает компилятор**: при холодном кэше компиляция LaTeX может занять 1–2 секунды; при видимом окне RTM показывает небольшое уведомление «компиляция формулы» (см. [Быстрый старт](../00-Начало-работы/02-Быстрый-старт.md)); это не зависание.

## Параметры

### `Tex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, tex_environment: str = "document", **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | required | смешивание обычного текста с формулами; формулы заключаются в `$...$`, например `r"The area is $A = \pi r^2$."` из примера |
| `font_size` | `float` | `48` | размер шрифта; в примере используются 40 / 48 / 36 |
| `color` | `ManimColor \| None` | `None` | общий цвет (обычный текст и формулы меняются вместе); в примере используется `TEAL` |
| `tex_environment` | `str` | `"document"` | внешнее окружение LaTeX; в примере переключается на `"align*"` (математическое окружение) |

#### Пример: размер шрифта / цвет / переключение окружения

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("09-Tex", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— по умолчанию: писать формулы в $...$ внутри обычного текста; font_size управляет общим размером ——
        t1 = Tex(r"The area is $A = \pi r^2$.", font_size=40).move_to([0, 1.5, 0])   # параметр "*tex_strings / font_size"
        win.play(Write(t1), FadeIn(cap("Tex(...font_size=40)", t1)), run_time=1.3)

        # —— color: общий цвет (обычный текст и формулы меняются вместе) ——
        t2 = Tex(r"$E = mc^2$", font_size=48, color=TEAL).move_to([0, 0.2, 0])   # параметр "color"
        win.play(Write(t2), FadeIn(cap("color=TEAL", t2)), run_time=1.3)

        # —— tex_environment: переключение на математическое окружение (по умолчанию document) ——
        t3 = Tex(r"a + b = c", font_size=36,
                 tex_environment="align*").move_to([0, -1.4, 0])   # параметр "tex_environment"
        win.play(Write(t3), FadeIn(cap('tex_environment="align*"', t3)), run_time=1.3)
        win.play(Wait(1.6))   # пауза, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: MathTex —— чистые формулы с разбиваемыми частями ===========
```

Что делает этот код:

- Первый — смешанный обычный текст (`$A = \pi r^2$` — встроенная формула, размер шрифта 40).
- Второй содержит только одну формулу, целиком окрашенную в `TEAL`.
- Третий переключает `tex_environment` на `"align*"`, чтобы увидеть, как тот же контент размещается в математическом окружении.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-tex.mp4" controls width="560"></video>

> Примечание: при `tex_environment="document"` **не** используйте `\\` для ручного разрыва строк (это не компилируется, что согласованно в обоих движках по результатам тестирования); чтобы получить разрыв строки, разделите на несколько объектов `Tex` или переключитесь на окружение вроде `align*`/`gather*`.

### `MathTex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | required | каждый позиционный аргумент — одна часть; затем `{{ }}` разбивает одну часть на несколько (см. [Part methods](09b-Методы-частей-MathTex-списки-и-заголовки.md)) |
| `font_size` | `float` | `48` | размер шрифта; в примере используются 48 / 44 |
| `color` | `ManimColor \| None` | `None` | общий цвет; в примере используется `ORANGE` |

#### Пример: целая строка формулы / раскраска явных частей / общий стиль

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MathTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("09-MathTex", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— по умолчанию: каждый позиционный аргумент — одна часть; одна строка может содержать несколько $...$ ——
        m1 = MathTex(r"x^2 + y^2 = z^2", font_size=48).move_to([0, 1.4, 0])   # параметр "*tex_strings"
        win.play(Write(m1), FadeIn(cap("MathTex(r\"x^2 + y^2 = z^2\")", m1)), run_time=1.5)

        # —— явные части: каждая часть — отдельная единица, удобно для последующей раскраски одной из них ——
        m2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=48).move_to([0, 0.0, 0])   # разбиение на части через "{{ }}"
        m2[0].set_color(RED)
        m2[2].set_color(GREEN)
        m2[4].set_color(BLUE)
        win.play(Write(m2), FadeIn(cap("each part coloured separately", m2)), run_time=1.5)

        # —— color / font_size: общий стиль ——
        m3 = MathTex(r"\int_0^1 x^2\,dx = \frac{1}{3}", font_size=44,
                     color=ORANGE).move_to([0, -1.6, 0])   # параметры "color / font_size"
        win.play(Write(m3), FadeIn(cap("color=ORANGE, font_size=44", m3)), run_time=1.5)
        win.play(Wait(1.6))   # пауза, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: SingleStringMathTex —— одна строка формулы ===========
```

Что делает этот код: первый записывает целую строку формулы напрямую; второй использует `{{ }}`, чтобы разбить `x^2+y^2=z^2` на пять частей, и окрашивает части `x`/`y`/`z` в красный, зелёный и синий; третий — определённый интеграл с `color=ORANGE` и размером шрифта 44.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-mathtex.mp4" controls width="560"></video>

> Примечание: внутри `MathTex` не пишите `$` снова (там уже математический режим); чтобы получить по части, разбивайте явно, поскольку `{{ }}` внутри одной строки выделяет только первую часть (это согласованно в обоих движках по результатам тестирования).

### `SingleStringMathTex`

```python
def __init__(self, tex_string: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `tex_string` | `str` | required | принимает только **одну** строку и не разбивает части; это глифовый лист `Text` / `MathTex` |
| `font_size` | `float` | `48` | размер шрифта; в примере используются 44 / 64 |
| `color` | `ManimColor \| None` | `None` | общий цвет; в примере используется `TEAL` |

#### Пример: сумма / раскраска всей строки / увеличение размера шрифта

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class SingleStringDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("09-SingleStringMathTex", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— принимает только одну строку: без разбиения на части, самый лёгкий объект формулы ——
        s1 = SingleStringMathTex(r"\sum_{i=1}^{n} i = \frac{n(n+1)}{2}",
                                 font_size=44).move_to([0, 1.2, 0])   # параметр "tex_string"
        win.play(Write(s1), FadeIn(cap("SingleStringMathTex(sum)", s1)), run_time=1.5)

        # —— отличие от MathTex: у него одна часть, поэтому нельзя получить по части ——
        s2 = SingleStringMathTex(r"[a, b] = [c, d]", font_size=44,
                                 color=TEAL).move_to([0, -0.4, 0])
        win.play(Write(s2), FadeIn(cap("one object for the whole string (color=TEAL)", s2)), run_time=1.5)

        # —— измените font_size ещё раз, чтобы увидеть масштабирование ——
        s3 = SingleStringMathTex(r"f(x) = e^{-x^2}", font_size=64).move_to([0, -2.2, 0])
        win.play(Write(s3), FadeIn(cap("font_size=64", s3)), run_time=1.5)
        win.play(Wait(1.6))   # пауза, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код:

- Первый — формула суммы (размер 44).
- Второй окрашивает всю строку в `TEAL`.
- Третий повышает `font_size` до 64, чтобы увидеть пропорциональное масштабирование — все три представляют собой одну часть без подчастей для разбиения.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-singlestring.mp4" controls width="560"></video>

> Примечание: `SingleStringMathTex` — самый лёгкий из трёх (один слой глифовых листьев) и подходит для случаев, когда формулу нужно только отобразить, а не разбивать на части; чтобы окрашивать по членам, используйте `MathTex` и разбивайте явно.

---

См. также: [Substrings and lists](09b-Методы-частей-MathTex-списки-и-заголовки.md) · [Typst](10-Typst.md) · [Text](08-Text.md)
