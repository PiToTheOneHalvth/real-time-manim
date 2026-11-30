# Цвета (2): интерполяция и инструменты уровня модуля

Продолжение раздела [Цвета](01-Colors.md): двухцветная интерполяция для `ManimColor`, краткая таблица методов по каналам, а также интерполяция / усреднение / случайный выбор цвета плюс набор функций преобразования цвет↔float — всё доступно через `from manim import ...`. Оба примера на этой странице отрендерены в RTM (в примере со случайным цветом используется фиксированный seed, чтобы оба движка рисовали одинаковые цвета).

## Параметры

### `ManimColor.interpolate`

```python
ManimColor.interpolate(other: Self, alpha: float) -> Self
```

Линейная интерполяция в пространстве RGBA: `alpha=0` — это self, `alpha=1` — это `other`; градиенты, окраска по значению и анимированные переходы цвета опираются на неё.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `other` | `ManimColor` | обязательно | целевой цвет; подходит любой парсируемый цвет |
| `alpha` | `float` | обязательно | позиция интерполяции 0-1; 0 = self, 1 = целевой, линейно между ними |

> **Возвращает**: новый `ManimColor` (исходный не изменяется).

#### Пример: полоса интерполяции `RED → BLUE` из девяти шагов

`alpha` равномерно делится на 9 шагов от 0 до 1, и блоки загораются один за другим; средний блок переключается на форму уровня модуля `interpolate_color(...)` — его цвет побитово идентичен `interpolate`.

```python
from real_time_manim import Scene, Square, Text, VGroup, ManimColor, interpolate_color, \
    RED, BLUE, YELLOW, WHITE, GREY_B, UP, DOWN, RIGHT, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorInterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создаём окно RTM
        win.scene = self   #привязываем окно manim с именем "self" к окну RTM с именем "win"
        title = Text("01b-interpolate", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=0.5)   #выводим заголовок

        cols = [RED.interpolate(BLUE, i / 8) for i in range(9)]   #alpha равномерно делится на 9 шагов от 0 до 1
        sq = VGroup(*[Square(side_length=0.85, stroke_width=1).set_fill(c, 1) for c in cols])   #9 цветных блоков
        sq.arrange(RIGHT, buff=0.12).move_to(UP * 0.55)   #выстраиваем в полосу интерполяции слева направо
        sq[4].set_fill(interpolate_color(RED, BLUE, 0.5), 1)   #средний блок переключается на функцию; цвет побитово идентичен interpolate
        lab = Text("RED.interpolate(BLUE, i / 8)", font_size=18, color=GREY_B)
        lab.next_to(sq, UP, buff=0.3)   #подписываем вызов над полосой
        l0 = Text("alpha=0  RED", font_size=16, color=GREY_B).next_to(sq[0], DOWN, buff=0.22)   #левый конец = self
        l1 = Text("alpha=1  BLUE", font_size=16, color=GREY_B).next_to(sq[-1], DOWN, buff=0.22)   #правый конец = целевой цвет
        lm = Text("interpolate_color(RED, BLUE, 0.5)", font_size=16, color=WHITE)
        lm.next_to(sq[4], DOWN, buff=0.55)   #средний блок = тот же результат, что и у функции
        self.add(lab, l0, l1, lm)   #сначала добавляем подписи в сцену (блоки проявляются позже по одному)
        for m in sq:   #проявляем блок за блоком по возрастанию alpha, чтобы изменение цвета было видно
            win.play(FadeIn(m), run_time=0.12)
        win.play(FadeIn(lab), FadeIn(l0), FadeIn(l1), FadeIn(lm), run_time=0.5)   #проявляются три подписи
        win.play(Wait(0.6))   #ждём 0.6 с
        win.close()   #закрываем окно RTM
```

Что делает этот код: девять блоков загораются один за другим от красного к синему при `alpha = 0, 1/8, …, 1`; средний блок намеренно переписан как `interpolate_color(RED, BLUE, 0.5)` — разницы в цвете не видно, что доказывает одинаковый результат обеих форм. Левый конец подписан `alpha=0` (исходный), правый — `alpha=1` (целевой), показывая пошаговую интерполяцию на одну ступень за раз.

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-interpolate.mp4" controls width="560"></video>

> Примечание: `interpolate` интерполирует в пространстве **RGBA** — когда у концов разная непрозрачность, промежуточный `alpha` тоже сдвигается линейно; чтобы изменить только цвет, а не непрозрачность, сочетайте её с `opacity(...)`.

### Другие часто используемые методы `ManimColor` (краткая таблица)

Поддерживаются операторы `+ - * / // % **`, `~color`, `int()`, `color[i]` и `==` (индексация и сравнение); записи, отмеченные как покрытые, встречаются в двух примерах ниже.

| Сигнатура | Частота | Значение |
| --- | --- | --- |
| `to_rgb() -> FloatRGB` | 🟡 | 3 float 0-1 |
| `to_int_rgb() -> IntRGB` | ⚪ | 3 int 0-255 |
| `to_rgba() -> FloatRGBA` | 🟡 | 4 float 0-1 (с alpha) |
| `to_int_rgba() -> IntRGBA` | ⚪ | 4 int 0-255 |
| `to_rgba_with_alpha(alpha) -> FloatRGBA` | ⚪ | массив RGBA с другой alpha |
| `to_int_rgba_with_alpha(alpha) -> IntRGBA` | ⚪ | то же, в int-форме |
| `to_integer() -> int` | ⚪ | int `0xRRGGBB` (отбрасывает alpha) |
| `to_hsv() -> FloatHSV` | 🟡 | `[h, s, v]`, каждое 0-1 |
| `to_hsl() -> FloatHSL` | ⚪ | `[h, l, s]`, каждое 0-1 |
| `invert(with_alpha=False) -> Self` | 🟡 | линейная инверсия по каналам (возвращает новый объект) — **показано в примере 2** |
| `opacity(opacity) -> Self` | 🟡 | заменяет только alpha, сохраняет цвет — **показано в примере 2** |
| `contrasting(threshold=0.5, light=None, dark=None) -> Self` | 🟡 | возвращает более читаемый из пары по яркости (по умолчанию белый/чёрный) — белый текст на тёмном фоне, чёрный текст на светлом — **показано в примере 2** |
| `into(class_type) -> Self` | ⚪ | преобразует в класс другого цветового пространства (например, `HSV`), внутреннее значение не меняется |
| `gradient(colors, length)` | ⚪ | **выбрасывает `NotImplementedError`** — используйте `color_gradient` уровня модуля |
| `ManimColorDType` | ⚪ | внутренний float dtype, только для работы на уровне numpy |

### `interpolate_color` / `average_color` / `random_color` / `random_bright_color`

```python
interpolate_color(color1: ManimColorT, color2: ManimColorT, alpha: float) -> ManimColorT
average_color(*colors: ParsableManimColor) -> ManimColor
random_color() -> ManimColor
random_bright_color() -> ManimColor
```

Функции выбора цвета каждая делает своё:

- `interpolate_color(c1, c2, alpha)` — функциональная форма `c1.interpolate(c2, alpha)`, удобна для `lambda`;
- `average_color(*colors)` усредняет по каналам для среднего цвета (**игнорирует alpha**; непрозрачность результата 1.0);
- `random_color()` выбирает один цвет случайно из всей палитры Manim;
- `random_bright_color()` — случайный цвет, наполовину смешанный с `WHITE` (**дорого** — не вызывайте массово внутри цикла).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `color1` / `color2` | `ManimColor` | обязательно | два конца интерполяции; подходит любой парсируемый цвет |
| `alpha` | `float` | обязательно | `0` = color1, `1` = color2 |
| `*colors` | `ParsableManimColor` | обязательно | цвета для усреднения (≥1) |

> **Возвращает**: `ManimColor`.

#### Пример: функции выбора цвета и три метода экземпляра вместе

Три ряда, каждый демонстрирует одну группу:

- Первый ряд — три функции выбора цвета (среднее / случайное / яркое случайное, причём случайная часть закреплена `random.seed(7)`);
- Второй ряд — `invert()` / `opacity(0.35)`;
- Третий ряд — цвет текста, который `contrasting()` автоматически выбирает на тёмной и светлой панелях.

```python
import random

from real_time_manim import Scene, Square, Rectangle, Text, VGroup, ManimColor, \
    average_color, random_color, random_bright_color, RED, BLUE, YELLOW, \
    WHITE, GREY_B, UP, DOWN, LEFT, RIGHT, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorHelpersDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создаём окно RTM
        win.scene = self   #привязываем окно manim с именем "self" к окну RTM с именем "win"
        title = Text("01b-ColorHelpers", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=0.5)   #выводим заголовок

        random.seed(7)   #закрепляем random seed, чтобы каждый запуск (на любом движке) рисовал одинаковые цвета
        # —— ряд 1: три функции выбора цвета ——
        gen = [average_color(RED, BLUE), random_color(), random_bright_color()]   #среднее / случайное / яркое случайное
        glab = ["average_color(RED, BLUE)", "random_color()", "random_bright_color()"]
        gsw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in gen])
        gsw.arrange(RIGHT, buff=1.2).move_to(UP * 1.7)   #три блока в ряд с промежутками для подписей
        gt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(glab, gsw)])   #имя функции под каждым блоком
        gh = VGroup(*[Text(c.to_hex(), font_size=15, color=WHITE).next_to(m, UP, buff=0.18)
                      for c, m in zip(gen, gsw)])   #hex-результат над каждым блоком
        # —— ряд 2: три метода экземпляра ——
        src = ManimColor("RED")
        meth = [src, src.invert(), src.opacity(0.35)]   #исходный / инверсия по каналам / замена только alpha
        mlab = ["'RED'", "invert()", "opacity(0.35)"]
        msw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in meth])
        msw.arrange(RIGHT, buff=1.2).move_to(DOWN * 0.35)   #три блока в ряд
        mt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(mlab, msw)])   #имя метода под каждым блоком
        # —— ряд 3: contrasting выбирает читаемый цвет текста ——
        dark = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#333333", 1)
        dark.set_stroke(GREY_B, 1).move_to(LEFT * 2.1 + DOWN * 2.5)   #тёмная фоновая панель
        dtx = Text("dark bg -> white text", font_size=20,
                   color=ManimColor("#333333").contrasting()).move_to(dark)   #выбирает белый текст на тёмной панели
        lite = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#DDDDDD", 1)
        lite.set_stroke(GREY_B, 1).move_to(RIGHT * 2.1 + DOWN * 2.5)   #светлая фоновая панель
        ltx = Text("light bg -> black text", font_size=20,
                   color=ManimColor("#DDDDDD").contrasting()).move_to(lite)   #выбирает чёрный текст на светлой панели
        self.add(gt, gh, mt)   #сначала добавляем подписи
        win.play(FadeIn(gsw), FadeIn(gt), FadeIn(gh), run_time=0.6)   #блоки и подписи ряда 1
        win.play(FadeIn(msw), FadeIn(mt), run_time=0.6)   #блоки и подписи ряда 2
        win.play(FadeIn(VGroup(dark, dtx, lite, ltx)), run_time=0.6)   #контрастные панели ряда 3
        win.play(Wait(0.6))   #ждём 0.6 с
        win.close()   #закрываем окно RTM
```

Что делает этот код: три ряда, каждый демонстрирует одну группу.

- Три блока первого ряда — это «красно-синее среднее» (розовато-фиолетовый), цвет, выбранный `random_color()`, и бледный цвет, который `random_bright_color()` получает наполовину смешав его с белым; над каждым блоком — его `to_hex()`.
- Второй ряд начинается с чистого красного: `invert()` даёт циан-синий комплемент, `opacity(0.35)` даёт полупрозрачный красный (тёмно-красный на чёрном фоне).
- Две панели третьего ряда — тёмная и светлая, и `contrasting()` выбирает для них белый и чёрный текст — однострочное решение «тёмный фон — белый текст; светлый фон — чёрный текст».

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-helpers.mp4" controls width="560"></video>

> Примечание:
>
> - `random_color()` / `random_bright_color()` используют глобальное случайное состояние Python, поэтому **цвета отличаются при каждом запуске** — `random.seed(7)` в начале примера стоит там, чтобы оба движка и каждый рендер рисовали одинаковые цвета; в реальных проектах не забывайте сами управлять seed.
> - `random_bright_color()` официально помечена как «дорогая» — не помещайте её в большой цикл.

### Другие инструменты цветового модуля

| Сигнатура | Значение |
| --- | --- |
| `color_to_rgb(color) -> FloatRGB` | любой парсируемый цвет → 3 float 0-1 |
| `color_to_rgba(color, alpha=1.0) -> FloatRGBA` | → 4 float 0-1 |
| `color_to_int_rgb(color) -> IntRGB` | → 3 int 0-255 |
| `color_to_int_rgba(color, alpha=1.0) -> IntRGBA` | → 4 int 0-255 |
| `rgb_to_color(rgb) -> ManimColor` | массив из 3 → цвет |
| `rgba_to_color(rgba) -> ManimColor` | массив из 4 → цвет |
| `rgb_to_hex(rgb) -> str` | массив из 3 → `"#RRGGBB"` |
| `hex_to_rgb(hex_code) -> FloatRGB` | `"#RRGGBB"` → 3 float |
| `invert_color(color) -> ManimColor` | функциональная форма `color.invert()` |
| `get_shaded_rgb(rgb, point, unit_normal_vect, light_source) -> FloatRGB` | затенение по ориентации поверхности относительно источника света (пользовательское 3D-затенение) |
| `HSV` | `HSV([h, s, v], alpha=1.0)` с атрибутами чтения/записи `hue/saturation/value` (псевдонимы `h/s/v`); `RGBA` — псевдоним `ManimColor` |
| `RandomColorGenerator(seed=None, sample_colors=None)` + `.next() -> ManimColor` | генератор цвета с seed; `sample_colors` ограничивает палитру кандидатов |

Не продемонстрировано: `to_rgb` / `to_int_rgb` / `to_rgba` / `to_int_rgba` / `to_rgba_with_alpha` / `to_integer` / `to_hsv` / `to_hsl` / `into` — все это чтения значений / смены представления, возвращающие числа и не дающие визуального результата.

`ManimColor.gradient` — всегда выбрасывает `NotImplementedError`; используйте вместо него `color_gradient`.

`color_to_*` / `rgb_to_*` / `hex_to_rgb` / `invert_color` / `get_shaded_rgb` / `HSV` / `RGBA` / `RandomColorGenerator` — побитово эквивалентны соответствующим методам, уже показанным в примерах (`RandomColorGenerator(seed=...)` — это просто управляемый `random_color()`), поэтому отдельный клип не несёт новой информации.

---

См. также: [Цвета](01-Colors.md) | [Rate-функции](02-Rate-Functions.md)