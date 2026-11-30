# Блоки кода

`Code` рендерит фрагмент исходного кода в **блок кода с подсветкой синтаксиса** (на основе Pygments, 50 цветовых схем) для показа кода на экране. По одному примеру для каждой из двух функций.

> **Два способа создать его**: `code_string=` принимает строку исходного кода напрямую (используется во всех примерах), а `code_file=` принимает путь к файлу (и читает файл); выберите один из двух. Если `language` не указан, он определяется по расширению файла, поэтому при создании из строки лучше указать его явно.

## Параметры

### `Code`

```python
def __init__(self, code_file: StrPath | None = None, code_string: str | None = None, language: str | None = None, formatter_style: str | Style = "vim", tab_width: int = 4, add_line_numbers: bool = True, line_numbers_from: int = 1, background: Literal["rectangle", "window"] = "rectangle", background_config: dict | None = None, paragraph_config: dict | None = None) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `code_file` | `str \| Path \| None` | `None` | читать файл как источник; альтернатива `code_string` |
| `code_string` | `str \| None` | `None` | передать строку исходного кода напрямую (используется в примере; `\n` для переноса строки, `\t` для отступа) |
| `language` | `str \| None` | `None` | имя языка для подсветки синтаксиса (`"python"`, `"javascript"`…); если не указано, определяется по расширению файла |
| `formatter_style` | `str \| Style` | `"vim"` | цветовая схема; в примере используются `"vim"` / `"monokai"`; варианты см. в `Code.get_styles_list()` |
| `tab_width` | `int` | `4` | ширина табуляции (сколько символов занимает один `\t`); в примере используется `8` |
| `add_line_numbers` | `bool` | `True` | показывать ли номера строк |
| `line_numbers_from` | `int` | `1` | номер первой строки; в примере начинается с `10` |
| `background` | `"rectangle" \| "window"` | `"rectangle"` | стиль фона: `rectangle` — плоский цветной блок, `window` — выглядит как окно со строкой заголовка |
| `background_config` | `dict \| None` | `None` | стиль, передаваемый прямоугольнику фона (например, `{"stroke_color": TEAL, "fill_opacity": 0.3}`) |
| `paragraph_config` | `dict \| None` | `None` | конфигурация, передаваемая внутреннему `Paragraph` (например, шрифт) |

Возвращает `Code` (объект `VGroup`: фон плюс каждая строка текста), который можно `scale`/`move_to` целиком или получать подобъекты по строкам, чтобы раскрашивать их по отдельности.

#### Пример: language / номера строк / табуляция / стиль фона / цветовая схема / обе конфигурации

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CodeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("11-Code", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # записать заголовок

        # —— code_string + language: по умолчанию tab_width=4, номера строк включены, прямоугольный фон ——
        c1 = Code(code_string="def f(x):\n    return x ** 2\n\nprint(f(3))",
                  language="python")   # параметры "code_string / language"
        c1.scale(0.75).move_to([0, 0.9, 0])
        win.play(Write(c1), FadeIn(cap('language="python"', c1)), run_time=0.8)

        # —— tab_width / add_line_numbers / line_numbers_from ——
        c2 = Code(code_string="a = 1\nif a:\n\tprint(a)",
                  language="python", tab_width=8,   # параметр "tab_width"
                  add_line_numbers=True, line_numbers_from=10)   # параметры "add_line_numbers / line_numbers_from"
        c2.scale(0.75).move_to([-3.6, -1.9, 0])
        win.play(Write(c2), FadeIn(cap("tab_width=8, line numbers from 10", c2)), run_time=0.7)

        # —— background="window" + formatter_style: фон в стиле окна и цветовая схема ——
        c3 = Code(code_string="x = [1, 2, 3]\nprint(sum(x))",
                  language="python", background="window",   # параметр "background"
                  formatter_style="monokai")   # параметр "formatter_style"
        c3.scale(0.75).move_to([3.4, -1.9, 0])
        win.play(Write(c3), FadeIn(cap('background="window", style="monokai"', c3)), run_time=0.7)

        # —— background_config / paragraph_config: передача стилей ——
        c4 = Code(code_string="s = 'hi'",
                  language="python",
                  background_config={"stroke_color": TEAL, "fill_opacity": 0.3},   # параметр "background_config"
                  paragraph_config={"font": "monospace"})   # параметр "paragraph_config"
        c4.scale(0.75).move_to([0, -3.2, 0])
        win.play(Write(c4), run_time=0.6)
        win.play(Wait(0.5))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: Code.get_styles_list —— доступные цветовые схемы =====
```

Что делает этот код: каждый из четырёх блоков кода демонстрирует одну группу параметров.

- Первый — самый простой `language="python"` (табуляция шириной 4 по умолчанию, номера строк включены, прямоугольный фон).
- В нижнем левом `tab_width` равен 8, а нумерация строк начинается с 10.
- В нижнем правом `background="window"` сочетается с `formatter_style="monokai"`, наглядно показывая основу в стиле окна и тёмную схему.
- В последнем блоке передаются и `background_config` (бирюзовая обводка, заливка 0.3), и `paragraph_config` (моноширинный шрифт).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-code.mp4" controls width="560"></video>

> Примечание: делайте отступы строк внутри `code_string` либо пробелами, либо с помощью `\t` — их смешивание создаёт впечатление, что `tab_width` «не работает»; `background="window"` добавляет строку заголовка и занимает больше высоты, чем `rectangle`, поэтому при компоновке оставляйте немного больше места.

### `Code.get_styles_list`

```python
def get_styles_list() -> list[str]:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `(no parameters)` | — | — | возвращает имена всех доступных цветовых схем (сейчас 50, например `vim`, `monokai`, `friendly`…) |

Это **classmethod**: вызывайте его напрямую как `Code.get_styles_list()`; он возвращает список строк, показывающий, что принимает `formatter_style`.

#### Пример: вывод первых 6 + тот же код в трёх цветовых схемах

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class StylesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("11-Code.get_styles_list", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.4)   # записать заголовок

        styles = Code.get_styles_list()   # метод "get_styles_list()": возвращает имена всех доступных цветовых схем
        # —— первые шесть имён появляются на экране по одному (что также показывает, что их гораздо больше, чем обычно) ——
        names = VGroup(*[Text(s, font_size=22, color=GREY_B) for s in styles[:6]])
        names.arrange(DOWN, buff=0.18).move_to([-4.2, 0.4, 0])
        cnt = Text("%d styles" % len(styles), font_size=24, color=TEAL).next_to(names, DOWN, buff=0.4)
        win.play(FadeIn(names), FadeIn(cnt), run_time=0.7)

        # —— один и тот же блок кода в трёх стилях, чтобы сразу увидеть разницу ——
        for i, style in enumerate(("vim", "monokai", "friendly")):
            code = Code(code_string="def f(x):\n    return x ** 2",
                        language="python", formatter_style=style)   # параметр "formatter_style"
            code.scale(0.6).move_to([0.6 + (i % 2) * 3.2, 0.9 - i * 1.9, 0])
            win.play(Write(code), FadeIn(cap(style, code, buff=0.2, size=16)), run_time=0.6)
        win.play(Wait(0.5))   # подождать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: слева первые 6 имён из `get_styles_list()` выстроены в столбец, а под ними указано общее количество (сейчас 50); справа один и тот же фрагмент Python отрендерен в трёх `formatter_style` — `vim`, `monokai` и `friendly`, так что разница в цветовых схемах очевидна с первого взгляда.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-styles.mp4" controls width="560"></video>

> Примечание: список, возвращаемый `get_styles_list()`, зависит от версии Pygments, поэтому перед жёстким заданием имени запустите метод один раз, чтобы убедиться, что оно существует; в примере показаны только первые 6, чтобы не заполнять весь экран.

---

См. также: [Text](08-Text.md) · [LaTeX](09-LaTeX.md) · [Таблицы](14-Tables.md)