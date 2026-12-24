# Цвета (1): объект ManimColor и преобразования цвета

`ManimColor` — унифицированный объект цвета в Manim; почти каждый параметр `color=` / `fill_color=` принимает его напрямую. Он довольно снисходителен к тому, как записан цвет: строки с именами цветов, hex, целые числа и кортежи — всё работает.

Он находится в `utils/color/core.py`, и всё доступно через `from manim import ...`. Для цветов, задаваемых вручную, предпочитайте предопределённые константы (`RED`, `BLUE_C`, …) и работайте с ним напрямую только тогда, когда нужны вычисления, градиенты или программная генерация.

Все три примера на этой странице отрендерены в RTM (в RTM нет отдельного модуля цвета; цвета передаются вместе с векторной геометрией через общий рендеринг).

## Параметры

### `ManimColor(value, alpha)`

```python
ManimColor(value: ParsableManimColor | None, alpha: float = 1.0)
```

Внутри это четыре float от 0 до 1: `[r, g, b, a]`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `value` | `ParsableManimColor \| None` | обязателен (`None` = чистый чёрный) | Что можно передать, указано в таблице ниже: сам `ManimColor`, строка с предопределённым именем цвета, hex-строка, int, кортеж int/float… |
| `alpha` | `float` | `1.0` | Непрозрачность от 0 до 1; если `value` уже содержит 8-значный hex или 4-кортеж, alpha уже включена — **повторная передача `alpha` переопределяет её** |

> **Возвращает**: экземпляр `ManimColor`.

**Поддерживаемые формы `value` (`ParsableManimColor`)**:

| Форма | Пример | Описание |
| --- | --- | --- |
| `ManimColor` | `ManimColor(RED)` | напрямую повторно использует внутреннее значение |
| строка с предопределённым именем цвета | `"RED"`, `"blue_e"` | без учёта регистра; неизвестное имя вызывает `ValueError` |
| hex-строка | `"#FF8800"`, `"0xFF8800"`, `"#F80"`, `"#FF880080"` | 3/4-значные формы автоматически разворачиваются; последние две из 8 цифр — alpha |
| int | `0xFF8800`, `16744448` | интерпретируется как `0xRRGGBB` |
| кортеж/массив int | `(255, 0, 0)`, `np.array([255,0,0])` | интерпретируется как 0-255 |
| кортеж/массив float | `(1.0, 0.0, 0.0)`, `(1.0, 0.0, 0.0, 0.5)` | интерпретируется как 0-1; 4-кортеж включает alpha |
| объект с `get_hex()` | — | вызывает его, затем разбирает как hex |

**Статические / классовые методы для создания**:

| Сигнатура | Значение |
| --- | --- |
| `ManimColor.parse(color, alpha=1.0) -> ManimColor \| list[ManimColor]` | один цвет → один `ManimColor`; последовательность → `list` (**кортеж рассматривается как последовательность** и разбирается поэлементно) |
| `ManimColor.from_rgb(rgb, alpha=1.0)` | создать из 3-элементного RGB (int или float определяется автоматически) |
| `ManimColor.from_rgba(rgba)` | создать из 4-элементного RGBA |
| `ManimColor.from_hex(hex_str, alpha=1.0)` | создать из `"#XXXXXX"` |
| `ManimColor.from_hsv(hsv, alpha=1.0)` | создать из `[h, s, v]` (каждый 0-1); проверено в RTM: **передавайте кортеж** — `list` ошибочно разбирается как массив int RGB и даёт неправильный цвет |
| `ManimColor.from_hsl(hsl, alpha=1.0)` | создать из `[h, l, s]` (каждый 0-1) |

#### Пример: пять форм `value` и `to_hex`

Пять блоков в ряд, каждый построен с другой формой `value`; над каждым блоком — исходная форма, под ним — вывод `to_hex()`. Последний блок также демонстрирует полупрозрачный эффект параметра `alpha`.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorParseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("01-ManimColor", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        vals = [ManimColor("#FF8800"), ManimColor((255, 0, 0)), ManimColor(0x00FF00),   # hex-строка / кортеж int 0-255 / int
                ManimColor("RED"), ManimColor("BLUE", alpha=0.4)]   # предопределённое имя цвета / имя цвета + параметр "alpha"
        labs = ["'#FF8800'", "(255, 0, 0)", "0x00FF00", "'RED'", "alpha=0.4"]   # как каждый цвет записан в исходнике
        sw = VGroup(*[Square(side_length=1.0, stroke_width=2).set_fill(c, 1) for c in vals])   # пять цветных блоков, заполнение 0.9, непрозрачные
        sw.arrange(RIGHT, buff=0.5).move_to(UP * 0.55)   # расположить слева направо в ряд
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.18)
                       for s, m in zip(labs, sw)])   # над каждым блоком: как записано значение
        hx = VGroup(*[Text(c.to_hex(), font_size=16, color=WHITE).next_to(m, DOWN, buff=0.18)
                      for c, m in zip(vals, sw)])   # под каждым блоком: результат to_hex()
        hint = Text("to_hex() -> '#RRGGBB'", font_size=22, color=YELLOW).to_edge(DOWN)   # примечание: нижняя строка получена из to_hex
        self.add(sw, src, hx, hint)   # добавить блоки, обе строки подписей и подсказку в сцену
        win.play(FadeIn(sw), run_time=1.2)   # появляется весь ряд блоков
        win.play(FadeIn(src), FadeIn(hx), run_time=1.2)   # появляются строки исходных форм и hex-результатов
        win.play(Wait(1.6))   # подождать 0,1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: пять блоков построены из hex-строки, кортежа int `0-255`, int, строки с именем цвета и имени цвета + `alpha=0.4`, расположенных в ряд.

Верхняя строка — то, как каждый блок записан в исходнике; нижняя строка — `#RRGGBB`, выведенный `to_hex()`; два представления одного цвета совпадают по положению.

Последний блок заметно темнее на чёрном фоне из-за `alpha=0.4` — доказательство, что непрозрачность сработала.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-parse.mp4" controls width="560"></video>

> Примечание:
>
> - Параметр `alpha` конфликтует с любой alpha внутри `value`: в `ManimColor("#FF880080")` `80` уже является alpha, поэтому запись `alpha=0.9` переопределяет её.
> - Имена цветов нечувствительны к регистру (`"RED"`, `"blue_e"` оба работают); неправильное имя напрямую вызывает `ValueError`.

### `ManimColor.to_hex(with_alpha)`

```python
ManimColor.to_hex(with_alpha: bool = False) -> str
```

Выводит `"#RRGGBB"` в верхнем регистре; самое частое преобразование при печати / записи config / логировании. **Возвращает** `str`. Его визуальный эффект уже включён в предыдущий пример — строка под каждым блоком является его выводом.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `with_alpha` | `bool` | `False` | `False` выводит 6-значный `#RRGGBB`; `True` выводит 8-значный `#RRGGBBAA` |

### `ManimColor.darker` / `ManimColor.lighter`

```python
ManimColor.darker(blend: float = 0.2) -> Self
ManimColor.lighter(blend: float = 0.2) -> Self
```

`darker` интерполирует в сторону `BLACK` для более глубокого цвета; `lighter` интерполирует в сторону `WHITE` для более яркого цвета (использование полностью симметрично). **Возвращает новый объект, исходный не изменяет**, сохраняя непрозрачность. Самый простой способ построить оттенки в пределах одного тона (заголовки / ячейки / тени).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `blend` | `float` | `0.2` | `darker`: 0 = без изменений, 1 = чистый чёрный; `lighter`: 0 = без изменений, 1 = чистый белый. Подходит любой float 0-1 |

> **Возвращает**: новый `ManimColor` (исходный не изменяется).

#### Пример: оттенки в пределах одного тона

Начиная с `RED`, два шага в сторону более светлого и два в сторону более тёмного, оригинал остаётся посередине — градиент к белому / к чёрному очевиден с первого взгляда.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorDepthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("01-darker-lighter", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        base = ManimColor("RED")   # базовый цвет: предопределённое имя "RED"
        cols = [base.lighter(0.6), base.lighter(0.3), base,   # два шага к белому + оригинал
                base.darker(0.3), base.darker(0.6)]   # два шага к чёрному
        labs = ["lighter(0.6)", "lighter(0.3)", "'RED'", "darker(0.3)", "darker(0.6)"]   # откуда берётся каждый блок
        sw = VGroup(*[Square(side_length=1.1, stroke_width=2).set_fill(c, 1) for c in cols])   # пять цветных блоков
        sw.arrange(RIGHT, buff=0.45).move_to(UP * 0.55)   # расположить слева направо в ряд
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.2)
                       for s, m in zip(labs, sw)])   # подписать вызов blend над каждым блоком
        note = Text("new object, original unchanged", font_size=20, color=YELLOW).to_edge(DOWN)   # подчеркнуть, что "возвращается новый объект"
        self.add(sw, src, note)   # добавить блоки, подписи и примечание в сцену
        win.play(FadeIn(sw), run_time=1.2)   # появляется весь ряд блоков
        win.play(FadeIn(src), FadeIn(note), run_time=1.2)   # появляются подписи и примечание
        win.play(Wait(1.6))   # подождать 0,1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: при `ManimColor("RED")` в качестве базового два левых блока — `lighter(0.6)` / `lighter(0.3)` (чем левее, тем ближе к бледно-розовому), середина — сам оригинал, а два правых блока — `darker(0.3)` / `darker(0.6)` (чем правее, тем ближе к тёмно-красному). Средний блок остаётся чистым красным, показывая, что эти методы **возвращают новый объект** и никогда не изменяют сам `base`.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-depth.mp4" controls width="560"></video>

> Примечание:
>
> - `blend` больше 1 или меньше 0 не вызывает ошибку, но ограничивается эффектами конечных точек 0/1.
> - `darker` / `lighter` затрагивают только цвет, но не непрозрачность: цвет с alpha всё равно меняет оттенок, а его непрозрачность сохраняется как есть.

### `color_gradient(reference_colors, length_of_output)`

```python
color_gradient(reference_colors: Iterable[ParsableManimColor], length_of_output: int) -> list[ManimColor]
```

Равномерно разворачивает список опорных цветов в `length_of_output` цветов (линейная интерполяция между соседними точками); используйте для тепловых полос, цветовых шкал и поочерёдной раскраски `VGroup`. **Возвращает** `list[ManimColor]`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `reference_colors` | `Iterable[ParsableManimColor]` | обязателен | опорные цвета (≥1; единственный повторяется, чтобы заполнить вывод); подходит любой разбираемый цвет |
| `length_of_output` | `int` | обязателен | количество выходных цветов (`0` возвращает пустой список); подходит любое неотрицательное int |

#### Пример: одни и те же опорные цвета, два `length_of_output`

Три опорных цвета `RED → YELLOW → BLUE` разворачиваются в две шкалы из 6 и 14 цветов; отличается только количество.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorGradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("01-color_gradient", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        ramp6 = color_gradient([RED, YELLOW, BLUE], 6)   # развернуть три опорных цвета в 6
        sq6 = VGroup(*[Square(side_length=0.7, stroke_width=1).set_fill(c, 1) for c in ramp6])   # 6 крупных цветных блоков
        sq6.arrange(RIGHT, buff=0.08).move_to(UP * 1.0)   # расположить в толстую шкалу
        lab6 = Text("color_gradient([RED, YELLOW, BLUE], 6)", font_size=17, color=GREY_B)
        lab6.next_to(sq6, UP, buff=0.25)   # подписать вызов над толстой шкалой

        ramp14 = color_gradient([RED, YELLOW, BLUE], 14)   # те же опорные цвета, развёрнутые в 14
        sq14 = VGroup(*[Square(side_length=0.45, stroke_width=1).set_fill(c, 1) for c in ramp14])   # 14 мелких цветных блоков
        sq14.arrange(RIGHT, buff=0.05).move_to(DOWN * 0.7)   # расположить в тонкую шкалу
        lab14 = Text("color_gradient([RED, YELLOW, BLUE], 14)", font_size=17, color=GREY_B)
        lab14.next_to(sq14, UP, buff=0.22)   # подписать вызов над тонкой шкалой
        note = Text("same reference colors, different length_of_output", font_size=19,
                    color=YELLOW).to_edge(DOWN)   # два ряда отличаются только количеством
        win.play(FadeIn(sq6), FadeIn(lab6), run_time=1.2)   #coarse bar first
        win.play(FadeIn(sq14), FadeIn(lab14), FadeIn(note), run_time=1.2)   #fine bar and note next
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # закрыть окно RTM
```

Что делает этот код: одни и те же опорные цвета `[RED, YELLOW, BLUE]` проходят через `color_gradient` дважды — ряд из 6 ячеек сверху и ряд из 14 ячеек снизу, оба идут от красного через жёлтый к синему. Опорные цвета не меняются, варьируется только `length_of_output`, поэтому единственное, что меняется, — плотность выборки: больше ячеек означает более мелкие цветовые шаги, так что для тепловой полосы выбирайте настолько большое число, насколько плавной хотите получить шкалу.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-gradient.mp4" controls width="560"></video>

> Примечание: `color_gradient` — это **функция уровня модуля** (`from manim import color_gradient`); одноимённый метод `ManimColor.gradient(...)` напрямую вызывает `NotImplementedError` — не путайте их.

Не показаны: `ManimColor.parse` / `from_rgb` / `from_rgba` / `from_hex` / `from_hsv` / `from_hsl` — все шесть являются сокращениями конструктора, чьи цвета бит-в-бит совпадают с прямым вызовом `ManimColor(...)` (пример 1 уже охватывает конечный результат), поэтому отдельный ролик не несёт дополнительной информации.

`to_hex(with_alpha=True)` просто выводит ещё две цифры alpha и тоже не имеет самостоятельной визуализации; то, что имеет приоритет — `alpha` или 8-значный hex, — видно только в числах, а полупрозрачный блок в примере 1 уже даёт визуальный вывод.

---

См. также: [Продвинутые цвета](01b-Цвета-2-интерполяция-и-инструменты-уровня-модуля.md) | [Функции rate](02-Rate-functions.md)
