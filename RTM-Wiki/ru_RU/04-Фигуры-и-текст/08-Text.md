# Text

Три класса текста `Text` / `MarkupText` / `Paragraph`, плюс `register_font` (временно регистрирует файл шрифта). По одному примеру для каждого из четырёх.

> **`remove_invisible_chars` недоступен**: текущая версия не экспортирует эту функцию из `real_time_manim` (`from real_time_manim import remove_invisible_chars` сразу вызывает `ImportError`); если нужно удалить невидимые символы, фильтруйте по глифам самостоятельно.

## Параметры

### `Text`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = 48, line_spacing: float = -1, font: str = "", slant: str = "NORMAL", weight: str = "NORMAL", t2c: dict | None = None, t2f: dict | None = None, t2w: dict | None = None, t2s: dict | None = None, disable_ligatures: bool = False, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `text` | `str` | обязательный | содержимое текста; `\n` для переноса строки |
| `font` | `str` | `""` (шрифт по умолчанию) | имя семейства шрифтов; в примере используется `"Arial"` |
| `font_size` | `float` | `48` | размер шрифта; в примере используются 40 / 34 |
| `weight` | `str` | `"NORMAL"` | насыщенность шрифта; в примере используется `"BOLD"` |
| `slant` | `str` | `"NORMAL"` | наклон (курсив); в примере используется `"ITALIC"` |
| `color` | `ManimColor \| None` | `None` | общий цвет; в примере используется `TEAL` |
| `line_spacing` | `float` | `-1` (автоматически) | межстрочный интервал; в примере используется `1.2` |
| `t2c` | `dict \| None` | `None` | подстрока → цвет (`{"red": RED}`) |
| `t2f` / `t2w` / `t2s` | `dict \| None` | `None` | подстрока → шрифт / насыщенность / наклон |
| `fill_opacity` / `stroke_width` | `float` | `1` / `0` | заливка и обводка |

#### Пример: шрифт / размер шрифта / насыщенность / наклон / межстрочный интервал / цвет отдельных подстрок

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("08-Text", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   #write the title
        cap_line = Text("", font_size=24, color=GREY_B).to_edge(DOWN)   #bottom caption (changes per step)
        self.add(cap_line)
        t1 = Text("Hello RTM").move_to([0, 1.5, 0])   #param "text"
        cap_line.become(Text('Text("Hello RTM")', font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t1), run_time=1.2)

        # —— по умолчанию: одна строка текста ——

        # —— font / font_size / weight / slant ——
        t2 = Text("Arial 40 bold italic", font="Arial", font_size=40,
                  weight="BOLD", slant="ITALIC").move_to([0, 0.45, 0])   #param "font / font_size / weight / slant"
        cap_line.become(Text('font="Arial"  weight=BOLD  slant=ITALIC',
                             font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t2), run_time=1.3)

        # —— color / line_spacing: общий цвет и межстрочный интервал двух строк ——
        t3 = Text("first line\nsecond line", font_size=34, color=TEAL,
                  line_spacing=1.2).move_to([0, -0.75, 0])   #param "color / line_spacing"
        cap_line.become(Text("color=TEAL,  line_spacing=1.2", font_size=24,
                             color=GREY_B).to_edge(DOWN))
        win.play(Write(t3), run_time=1.3)

        # —— t2c: окрасить заданную подстроку отдельно ——
        t4 = Text("red green blue", font_size=34,
                  t2c={"red": RED, "green": GREEN, "blue": BLUE}).move_to([0, -1.95, 0])   #param "t2c"
        cap_line.become(Text('t2c={"red": RED, "green": GREEN, "blue": BLUE}',
                             font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t4), run_time=1.3)
        win.play(Wait(1.6))   #hold to view the result
        win.close()   # закрыть окно RTM


# ===== Пример 2: MarkupText —— текст разметки Pango ==========================
```

«Что делает этот код»: каждая из четырёх строк текста демонстрирует одну группу параметров.

- Первая строка — текст по умолчанию.
- Во второй одновременно заданы `font="Arial"`, `font_size=40`, `weight="BOLD"` и `slant="ITALIC"`.
- Третья — две строки текста, где `color=TEAL` и `line_spacing=1.2` показывают межстрочный интервал.
- В четвёртой с помощью `t2c` слова `red`/`green`/`blue` окрашены соответственно в красный, зелёный и синий.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-text.mp4" controls width="560"></video>

> Примечание: ключи `t2c`/`t2f`/`t2w`/`t2s` — это **подстроки**, и сопоставление идёт в порядке появления; `line_spacing=-1` означает «автоматически», поэтому множителем считается только явно заданное положительное число.

### `MarkupText`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = DEFAULT_FONT_SIZE, line_spacing: float = -1, font: str = "", slant: str = NORMAL, weight: str = NORMAL, justify: bool = False, gradient: Iterable[ParsableManimColor] | None = None, tab_width: int = 4, height: int | None = None, width: int | None = None, should_center: bool = True, disable_ligatures: bool = False, warn_missing_font: bool = True, **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `text` | `str` | обязательный | текст разметки Pango; в примере используются только `<b>` / `<i>` |
| `font_size` | `float` | `48` | размер шрифта; в примере используются 36 / 32 / 30 |
| `color` | `ManimColor \| None` | `None` | общий цвет; в примере используется `TEAL` |
| `line_spacing` | `float` | `-1` | межстрочный интервал; в примере используется `1.4` |
| `font` / `weight` / `slant` | `str` | по умолчанию / `NORMAL` | как в `Text` |
| `justify` | `bool` | `False` | выравнивание Pango по обоим краям (многострочный текст) |
| `gradient` | `Iterable[color] \| None` | `None` | цветовой градиент по всей строке |
| `height` / `width` | `int \| None` | `None` | вписать текст в заданный размер (центрированием управляет `should_center`) |
| `tab_width` | `int` | `4` | количество пробелов на `\t` |
| `warn_missing_font` | `bool` | `True` | предупреждать, если `font` не удаётся загрузить |

#### Пример: `<b>`/`<i>` / общий цвет / межстрочный интервал

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MarkupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("08-MarkupText", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— синтаксис разметки: <b> / <i> / <span foreground=…> ——
        m1 = MarkupText('<b>bold</b> and <i>italic</i>',
                        font_size=36).move_to([0, 1.3, 0])   # параметр "text" (разметка Pango)
        win.play(Write(m1), FadeIn(cap('MarkupText("<b>…</b> <i>…</i>")', m1)), run_time=1.5)

        # —— color / font_size: общий цвет и размер шрифта (цвета в разметке имеют приоритет) ——
        m2 = MarkupText('colored markup text',
                        font_size=32, color=TEAL).move_to([0, 0.0, 0])   # параметры "color / font_size"
        win.play(Write(m2), FadeIn(cap("color=TEAL", m2)), run_time=1.5)

        # —— line_spacing / justify: несколько строк и выравнивание ——
        m3 = MarkupText("line one\nline two is longer", font_size=30,
                        line_spacing=1.4).move_to([0, -1.5, 0])   # параметр "line_spacing"
        win.play(Write(m3), FadeIn(cap("line_spacing=1.4", m3)), run_time=1.5)
        win.play(Wait(1.6))   # задержка, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: Paragraph —— несколько текстовых блоков, выровненных построчно ===
```

«Что делает этот код»: первая строка использует теги `<b>` и `<i>` для полужирного начертания и курсива; вторая окрашивает всю строку в `TEAL`; третья — две строки текста с `line_spacing=1.4`, которые разнесены друг от друга.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-markup.mp4" controls width="560"></video>

> Примечание: RTM разбирает разметку через путь Pango→SVG, и **атрибуты вроде `<span foreground=…>` не разбираются** (`ElementTree.ParseError: no element found`, поэтому в примере используются только `<b>`/`<i>`); чтобы окрасить отдельный фрагмент, задайте `color` для всей строки или используйте `t2c` в `Text`.

### `Paragraph`

```python
def __init__(self, *text: str, line_spacing: float = -1, alignment: str | None = None, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*text` | `str...` | обязательный | каждый позиционный аргумент — один блок; в примере используются 3 блока / 2 блока |
| `line_spacing` | `float` | `-1` | интервал между блоками; в примере используется `0.6` |
| `alignment` | `str \| None` | `None` | выравнивание всего блока (`left`/`center`/`right`); в примере используются `"left"` / `"center"` |
| `**kwargs` | `Any` | — | передаются в текст (`font_size` / `color` / `font`); в примере используются `color=ORANGE, font="Arial"` |

#### Пример: три блока с выравниванием по левому краю / интервал между блоками 0.6 / прокинутые цвет и шрифт

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class ParagraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("08-Paragraph", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— каждый позиционный аргумент — один блок; alignment управляет всем блоком ——
        p1 = Paragraph("first paragraph", "second paragraph", "third",
                       alignment="left", font_size=32,
                       line_spacing=1.0).move_to([-0.6, 0.9, 0])   # параметры "*text / alignment"
        win.play(Write(p1), FadeIn(cap('alignment="left"', p1)), run_time=1.5)

        # —— line_spacing: интервал между блоками ——
        p2 = Paragraph("tight", "spacing", line_spacing=0.6,
                       alignment="center", font_size=32).move_to([-0.6, -1.4, 0])   # параметр "line_spacing"
        win.play(Write(p2), FadeIn(cap("line_spacing=0.6", p2)), run_time=1.5)

        # —— прокинутые **kwargs: цвет / шрифт ——
        p3 = Paragraph("colored", "paragraph", font_size=32, color=ORANGE,
                       font="Arial").move_to([2.6, -1.4, 0])   # параметры "**kwargs (color / font)"
        win.play(Write(p3), FadeIn(cap("color=ORANGE, font=Arial", p3)), run_time=1.5)
        win.play(Wait(1.6))   # задержка, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 4: register_font —— временно зарегистрировать файл шрифта ========
```

«Что делает этот код»: слева вверху — три текстовых блока с `alignment="left"`; два нижних уменьшают `line_spacing` до 0.6 и переключаются на центрирование; второй блок справа прокидывает `color=ORANGE` и `font="Arial"` на весь блок через `**kwargs`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-paragraph.mp4" controls width="560"></video>

> Примечание: `alignment` выравнивает **весь блок**, а не каждый блок по отдельности; интервал между блоками задаётся через `line_spacing`, а не `\n` (`\n` становится переносом строки внутри того же блока).

### `register_font` ✅

```python
@contextmanager
def register_font(font_file: str | Path) -> Iterator[None]:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `font_file` | `str \| Path` | обязательный | путь к файлу шрифта; в примере используется `C:\Windows\Fonts\arial.ttf` |

**Контекстный менеджер**: регистрация внутри блока `with register_font(path):` означает, что `Text`, созданный внутри блока, может использовать шрифт по имени семейства.

#### Пример: регистрация внутри блока `with` + повторное использование снаружи + запасной вариант без регистрации

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class RegisterFontDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("08-register_font", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— использование: зарегистрировать файл шрифта внутри блока with; Text, созданный в блоке, может использовать это имя семейства ——
        font_file = r"C:\Windows\Fonts\arial.ttf"   # параметр "font_file": путь к файлу шрифта
        with register_font(font_file):   # параметр "font_file"
            t1 = Text("Registered: Arial", font="Arial", font_size=44).move_to([0, 0.9, 0])
            win.play(Write(t1), FadeIn(cap("with register_font(arial.ttf): Text(..., font=\"Arial\")", t1)), run_time=1.5)

        # —— то же имя семейства вне блока: уже в кэше шрифтов, поэтому по-прежнему раскладывается ——
        t2 = Text("outside the with-block", font="Arial", font_size=36,
                  color=TEAL).move_to([0, -0.8, 0])
        win.play(Write(t2), FadeIn(cap("same family name outside the block", t2)), run_time=1.5)

        # —— контрольный случай без регистрации: отсутствующее в системе имя семейства вызывает предупреждение и запасной шрифт ——
        t3 = Text("fallback family", font_size=36, color=GREY_B).move_to([0, -2.2, 0])
        win.play(Write(t3), FadeIn(cap("an unregistered family falls back to the default font", t3)), run_time=1.5)
        win.play(Wait(1.6))   # задержка, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

«Что делает этот код»: внутри `with register_font(r"C:\Windows\Fonts\arial.ttf"):` строка раскладывается с `font="Arial"`; после выхода из блока `with` то же имя семейства по-прежнему раскладывается (кэш шрифтов уже его знает); в последней строке `font` опущен — используется шрифт по умолчанию в качестве контроля, что показывает: регистрируется сопоставление имени семейства с файлом.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-registerfont.mp4" controls width="560"></video>

> Примечание: регистрация действует по **имени семейства внутри файла шрифта** (а не по имени файла); блок `with` влияет только на момент регистрации, но не на последующее использование (в пределах одного процесса оно кэшируется), поэтому в другом процессе регистрацию нужно выполнять заново. В примере используется путь к шрифту Windows `C:\Windows\Fonts\arial.ttf`; в macOS используйте, например, `/System/Library/Fonts/Supplemental/Arial.ttf`, а в Linux укажите путь к установленному Arial или Liberation Sans (например, `/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf`).

---

См. также: [LaTeX](09-LaTeX.md) · [Typst](10-Typst.md) · [Containers and grouping](06-Контейнеры-VGroup-и-группировка.md)
