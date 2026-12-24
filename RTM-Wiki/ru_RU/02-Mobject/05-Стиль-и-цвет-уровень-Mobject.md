# Стиль и цвет (уровень Mobject)

Точки входа стиля, которые предоставляет сам `Mobject`; `set_fill` / `set_stroke` / `set_opacity` определены на `VMobject`, см. [04 Фигуры и текст](../04-Фигуры-и-текст/07-Стили-VMobject-1-заливка-обводка-и-стиль-всего-объекта.md). Все методы ниже возвращают `self`.

## Параметры

### set_color

```python
def set_color(color: ParsableManimColor = PURE_YELLOW, alpha: Any = None,
              family: bool = True) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `color` | строка цвета / `ManimColor` | `PURE_YELLOW` | **можно передать** `"red"`, `"#ff0000"`, `RED`, `ManimColor("#83c167")` |
| `alpha` | любой | `None` | существует только в сигнатуре базового класса `Mobject`; у `VMobject.set_color` **нет такого параметра**, поэтому передача его векторному объекту сразу вызывает `TypeError` |
| `family` | `bool` | `True` | `False` изменяет только собственные атрибуты и **не рекурсирует** в подмобъекты |

> **Возвращает**: self. По умолчанию рекурсивно обходит все подмобъекты; `color=` также обновляет `self.color` (которое позже использует `to_original_color` для сброса).

#### Пример: `family` у `set_color`

Маленький жёлтый квадрат (подмобъект), вложенный в большой синий квадрат: `set_color(ORANGE)` по умолчанию изменяет всю группу, включая подмобъекты; `set_color(GREEN, family=False)` изменяет только собственные атрибуты группы — подмобъект остаётся оранжевым (сама группа не отрисовывается, поэтому картинка не меняется).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetColorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE, side_length=2.2, fill_opacity=0.7)   #синий квадрат
        kid = Square(color=YELLOW, side_length=0.8, fill_opacity=0.9)   #маленький жёлтый квадрат
        g = Group(sq, kid)   #поместить маленький квадрат в группу как подмобъект
        self.add(g)   #добавить в сцену
        win.play(g.animate.set_color(ORANGE), run_time=1.2)   #по умолчанию family=True: изменить всю группу, включая подмобъекты
        win.play(g.animate.set_color(GREEN, family=False), run_time=1.2)   #family=False: изменить только собственные атрибуты группы
        print("sq =", sq.get_color(), "| kid =", kid.get_color())   #подмобъект остаётся оранжевым: family=False не распространяется вниз
        win.play(Wait(1.6))   #ждать 0,1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: при конфигурации «большой квадрат вокруг маленького» первый `set_color(ORANGE)` использует значение по умолчанию `family=True`, и вся группа из синей становится оранжевой (маленький квадрат тоже); второй `set_color(GREEN, family=False)` делает зелёным только собственный атрибут цвета `Group` — но сам контейнер не отрисовывается, поэтому ни один квадрат не меняется на экране, а консоль выводит `sq = #FF862F | kid = #FF862F`, доказывая, что подмобъект остался оранжевым и изменение с `family=False` не распространилось вниз.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-set_color.mp4" controls width="560"></video>

> Примечание: параметр `alpha` существует только в сигнатуре базового класса `Mobject`, у `VMobject.set_color` **его нет** — передача `set_color(RED, alpha=0.5)` квадрату сразу вызывает `TypeError` (проверено на 0.21). Чтобы изменить непрозрачность, используйте `set_fill(opacity=...)` / `fade_to`. Использование `family=False` для контейнера (`Group`) практически ничего не меняет — то, что вы изменили, не участвует в отрисовке.

### set_color_by_gradient / set_submobject_colors_by_gradient / радиальные градиенты

```python
def set_color_by_gradient(*colors: ParsableManimColor) -> Self
def set_submobject_colors_by_gradient(*colors: ParsableManimColor) -> Self
def set_colors_by_radial_gradient(center: Point3DLike | None = None, radius: float = 1,
                                  inner_color: ParsableManimColor = WHITE,
                                  outer_color: ParsableManimColor = BLACK) -> Self
def set_submobject_colors_by_radial_gradient(center=None, radius=1,
                                             inner_color=WHITE, outer_color=BLACK) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*colors` | цвета | — | конечные цвета линейного градиента, минимум 1, обычно 2–3 |
| `center` | точка или `None` | `None` | центр градиента; `None` использует собственный центр (только для радиального) |
| `radius` | `float` | `1` | расстояние, на котором достигается внешний цвет (только для радиального) |
| `inner_color` / `outer_color` | цвета | `WHITE` / `BLACK` | внутренний / внешний цвет радиального градиента |

> **Возвращает**: self. Обе версии `set_*` распределяют сплошные цвета между **потомками, имеющими вершины**, по порядку или по расстоянию — цвет задаётся **для каждого объекта**, а не является настоящим градиентом внутри одной фигуры. `set_color_by_gradient` внутри вызывает `set_submobject_colors_by_gradient`; аналогично для двух радиальных методов.

#### Пример: линейный и радиальный градиенты

Четыре ряда маленьких фигур, по одному методу на ряд: линейный градиент (синий→красный, зелёный→фиолетовый) и радиальный градиент (белый внутри / синий снаружи, жёлтый внутри / красный снаружи) — каждый ряд берёт цвета из порядка подмобъектов или их расстояния от центра.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        r1 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   #ряд из четырёх квадратов
        r1.arrange(RIGHT, buff=0.25).shift(UP * 2.2)
        self.add(r1)   #добавить в сцену
        win.play(r1.animate.set_color_by_gradient(BLUE, RED), run_time=1.0)   #градиент по группе: четыре квадрата по очереди получают промежуточные цвета
        r2 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   #второй ряд
        r2.arrange(RIGHT, buff=0.25).shift(UP * 0.7)
        self.add(r2)   #добавить в сцену
        win.play(r2.animate.set_submobject_colors_by_gradient(GREEN, PURPLE), run_time=1.0)   #напрямую раскрасить подмобъекты по одному (эквивалентная реализация)
        r3 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   #третий ряд: круги разного размера
        r3.arrange(RIGHT, buff=0.35).shift(DOWN * 1.0)
        self.add(r3)   #добавить в сцену
        win.play(r3.animate.set_colors_by_radial_gradient(radius=1.6, inner_color=WHITE, outer_color=BLUE), run_time=1.0)   #радиальный: цвета берутся по расстоянию от центра
        r4 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   #четвёртый ряд
        r4.arrange(RIGHT, buff=0.35).shift(DOWN * 2.4)
        self.add(r4)   #добавить в сцену
        win.play(r4.animate.set_submobject_colors_by_radial_gradient(radius=1.6, inner_color=YELLOW, outer_color=RED), run_time=1.0)   #то же, что выше
        win.play(Wait(1.6))   #ждать 0,1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: четыре ряда маленьких фигур демонстрируют quartet градиентов. Первый ряд из четырёх квадратов `set_color_by_gradient(BLUE, RED)` получает промежуточные цвета от синего к красному слева направо (измерено `#58C4DD → #8EA3AF → #C58282 → #FC6255`); второй ряд использует `set_submobject_colors_by_gradient` для точно такого же результата — первый внутри вызывает второй. Третий ряд из трёх кругов разного размера использует `set_colors_by_radial_gradient`, беря цвета между белым внутри и синим снаружи по **расстоянию каждого подмобъекта от центра** (средний круг самый белый); четвёртый ряд — соответствующая версия `set_submobject_colors_by_radial_gradient`, жёлтый внутри и красный снаружи.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-gradient.mp4" controls width="560"></video>

> Примечание: это распределяет сплошные цвета **по подмобъектам**, а не создаёт настоящий градиент внутри одной фигуры — если в группе только один подмобъект, вы увидите один сплошной цвет. Чтобы сделать градиент **внутри одной фигуры**, используйте что-то помимо `set_fill(color1, opacity).set_style(...)` (покомпонентные цвета вершин `VMobject`) или переключитесь на текстурную/шаблонную заливку; слой `Mobject` ничего этого не предоставляет. `radius` / `center` имеют значение только для радиальных версий.

### fade_to / fade

```python
def fade_to(color: ParsableManimColor, alpha: float, family: bool = True) -> Self
def fade(darkness: float = 0.5, family: bool = True) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `color` | цвет | — | целевой цвет (только `fade_to`) |
| `alpha` | `float` | — | доля смешивания 0–1 (только `fade_to`) |
| `darkness` | `float` | `0.5` | насколько темнее / бледнее (только `fade`) |
| `family` | `bool` | `True` | выполнять ли рекурсию в подмобъекты |

> **Возвращает**: self. `fade_to` смешивает цвет с целевым в пропорции `alpha` (`alpha=0.7` = семь десятых нового цвета); настоящая логика `fade` находится в `VMobject.fade` — **он изменяет непрозрачность, а не цвет** — и работает с векторными объектами, но не с чистым `Mobject`.

#### Пример: смешивание `fade_to` и затухание `fade`

Два синих квадрата: `fade_to(RED, 0.7)` левого смешивает его с красным; `fade(darkness=0.6)` правого делает его бледнее (`get_color` по-прежнему синий).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        f1 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(LEFT * 2.5)   #слева: смешивание цветов
        f2 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(RIGHT * 2.5)   #справа: затухание
        self.add(f1, f2)   #добавить в сцену
        win.play(f1.animate.fade_to(RED, 0.7), run_time=1.2)   #смешать на 70% с красным
        win.play(f2.animate.fade(darkness=0.6), run_time=1.2)   #сделать векторный объект бледнее на 60%
        print("f1 =", f1.get_color(), "| f2 =", f2.get_color())   #проверить, прочитав цвета
        win.play(Wait(1.6))   #ждать 0,1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: два одинаковых синих квадрата, по одному методу на каждый. `fade_to(RED, 0.7)` левого смешивает цвет на 70% с красным, выводя `#CA7F7D` (примерно семь частей красного, три части синего); `fade(darkness=0.6)` правого заметно делает квадрат бледнее, но `get_color` по-прежнему читает **синий** `#58C4DD` — потому что `VMobject.fade` изменяет канал непрозрачности и не трогает атрибут цвета.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-fade.mp4" controls width="560"></video>

> Примечание: `fade_to` изменяет цвет, а `fade` — непрозрачность; они не симметричны, поэтому не путайте их; для анимации исчезновения используйте сразу `FadeOut`. Чем больше `darkness`, тем бледнее (`1.0` = полностью исчез); для чистого `Mobject`, у которого нет понятия цвета заливки/обводки, `fade` ничего не делает.

### get_color / match_color / to_original_color

```python
def get_color() -> ManimColor
def match_color(mobject: Mobject) -> Self
def to_original_color() -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | эталонный объект (только `match_color`) |

> **Возвращает**: `get_color` возвращает `ManimColor`, два других возвращают self. `match_color` устанавливает и `self.color`, и цвет в соответствии с эталонным объектом (**старый `self.color` тоже перезаписывается**); `to_original_color` проталкивает `self.color` обратно вниз по всему семейству — его реальное применение — очистка **индивидуальных цветов подмобъектов** у таких объектов, как `Text`.

#### Пример: чтение, копирование и очистка цветов подмобъектов

Красный квадрат с помощью `match_color` получает цвет зелёного квадрата; у белого текста только первые две буквы окрашены в красный, и `to_original_color()` одним разом очищает индивидуальные цвета глифов.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        a = Square(color=RED, side_length=1.4).shift(LEFT * 3.0 + UP * 1.2)   #красный квадрат
        b = Square(color=GREEN, side_length=1.4).shift(RIGHT * 3.0 + UP * 1.2)   #зелёный квадрат
        self.add(a, b)   #добавить в сцену
        print("a =", a.get_color())   #прочитать текущий цвет
        win.play(a.animate.match_color(b), run_time=1.2)   #установить цвет a равным цвету b
        print("after match: a =", a.get_color(), "b =", b.get_color())
        w = Text("color", font_size=38, color=WHITE).shift(DOWN * 1.6)   #белый текст: глифы можно окрашивать по отдельности
        w[0:2].set_color(RED)   #окрасить только первые две буквы в красный
        self.add(w)   #добавить в сцену
        win.play(FadeIn(w), run_time=0.9)   #плавно показать текст
        win.play(Wait(1.0))   #увидеть, что первые две буквы красные
        w.to_original_color()   #сбросить всё на self.color: индивидуальные цвета глифов очищаются
        print("after reset w =", w.get_color())   #атрибут печатается чёрным (цвет Text по умолчанию чёрный)
        win.play(Wait(1.6))   #увидеть, что все глифы восстановлены
        win.close()   #закрыть окно RTM
```

Что делает этот код: в верхнем ряду красный квадрат сначала читает собственный цвет как красный (`#FC6255`) с помощью `get_color()`, а после `match_color(b)` совпадает с зелёным квадратом (`#83C167`). Обратите внимание: этот шаг также перезаписывает `self.color` у `a`, поэтому последующий `to_original_color()` не сделает его снова красным.

Нижний ряд показывает реальное применение `to_original_color`: у белого текста только первые две буквы окрашены в красный (глифы — это подмобъекты с собственными цветами), и `to_original_color()` сбрасывает все глифы к общему цвету за один раз — красные «co» на экране снова становятся белыми, и всё слово снова выглядит согласованно. Напечатанный в консоль `self.color` равен `#000000` (атрибут `color` у `Text` по умолчанию чёрный, что отличается от отрисовки глифов белым; фактическим цветом глифов управляет собственный `font_color` у `Text`).

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-get_match.mp4" controls width="560"></video>

> Примечание: после `match_color` не рассчитывайте, что `to_original_color` восстановит старый цвет — оригинал был перезаписан; чтобы восстановить его, сначала вызовите `save_state()` (см. [Копирование, наследование и состояние](06-Копирование-порождение-и-состояние.md)). `to_original_color` предназначен для случаев вроде «я окрасил некоторые глифы `Text` / `MathTex` и хочу откатить их одним щелчком».

### set_z_index / set_z_index_by_z_Point3D

```python
def set_z_index(z_index_value: float, family: bool = True) -> Self
def set_z_index_by_z_Point3D() -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `z_index_value` | `float` | — | любое число; больше — выше |
| `family` | `bool` | `True` | устанавливать ли все подмобъекты одновременно |

> **Возвращает**: self. **Порядок рендеринга определяется `z_index`, независимо от порядка `add`** (только при равных значениях `z_index` используется порядок вставки); последний метод устанавливает `z_index` в **z-координату центра**, для перекрытия дальних/ближних объектов в 3D-сценах.

#### Пример: `set_z_index` меняет порядок наложения

Два перекрывающихся красный и синий квадраты: по умолчанию синий, добавленный позже, находится сверху; после `zA.set_z_index(2)` красный обгоняет его; затем `set_z(3.0)` для синего и следующий за ним `set_z_index_by_z_Point3D()` устанавливает его уровень в 3 из его z-координаты, и он снова закрывает красный.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        zA = Square(color=RED, side_length=2.2, fill_opacity=0.85).shift(LEFT * 2.2)   #красный квадрат
        zB = Square(color=BLUE, side_length=2.2, fill_opacity=0.85).shift(LEFT * 1.3)   #синий квадрат
        self.add(zA, zB)   #синий, добавленный позже, сверху (при равных уровнях используется порядок вставки)
        win.play(Wait(1.0))   #сначала посмотреть на порядок по умолчанию
        zA.set_z_index(2)   #установить уровень красного в 2: он мгновенно переходит на верхний слой
        win.play(Wait(1.0))   #пауза, чтобы увидеть, как красный закрывает синий
        zB.set_z(3.0)   #задать синему z-координату (на 2D-холсте видимого изменения положения нет)
        zB.set_z_index_by_z_Point3D()   #уровень синего = z-координата центра = 3: он снова перекрывает
        print("z_index:", zA.z_index, zB.z_index)   #2 3
        win.play(Wait(1.6))   #пауза, чтобы увидеть, как синий закрывает красный
        win.close()   #закрыть окно RTM
```

Что делает этот код: два полупрозрачных квадрата перекрываются со смещением; первый `Wait` показывает правило по умолчанию — оба `z_index` равны 0, и **синий, добавленный позже, находится сверху**; затем `zA.set_z_index(2)` мгновенно поднимает уровень красного до 2, и на следующем отрезке картинки красный обгоняет и закрывает синий; наконец синему задаётся `set_z(3.0)` для z-координаты (на 2D-холсте видимого изменения положения нет), а `set_z_index_by_z_Point3D()` устанавливает его `z_index` в z-координату центра = 3, поэтому синий снова его закрывает. Консоль выводит `z_index: 2 3.0`.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-z_index.mp4" controls width="560"></video>

> Примечание:
>
> - `set_z_index` изменяет уровень **мгновенно**, без перехода; для постепенного изменения уровня напишите собственный updater.
> - Порядок `add` имеет значение, только когда два объекта имеют одинаковый `z_index`, поэтому «добавленный позже — сверху» — просто совпадение при равных значениях по умолчанию.
> - `set_z_index_by_z_Point3D` имеет смысл только в 3D-сцене (в 2D любая z равна 0).

### add_background_rectangle (и два рекурсивных варианта)

```python
def add_background_rectangle(color: ParsableManimColor | None = None,
                             opacity: float = 0.75, **kwargs: Any) -> Self
def add_background_rectangle_to_submobjects(**kwargs: Any) -> Self
def add_background_rectangle_to_family_members_with_points(**kwargs: Any) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `color` | цвет или `None` | `None` | цвет фона |
| `opacity` | `float` | `0.75` | непрозрачность фона |
| `**kwargs` | `Any` | — | передаётся в `BackgroundRectangle` (два последних варианта принимают этот набор напрямую) |

> **Возвращает**: self. Подложка-прямоугольник добавляется в список подмобъектов (рисуется снизу), делая текст/фигуры легче читаемыми на пёстром фоне. Три версии: подложить одну под себя / подложить собственную под каждый прямой подмобъект / подложить собственную под каждого члена семейства, имеющего вершины.

#### Пример: подложки для текста и фигур

Белый текст на полосатом фоне: один блок позади всего слова через `add_background_rectangle`; буквы `A B` получают собственные через второй вариант; два круга получают собственные через третий вариант — всё на пёстром фоне читается.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BgRectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("add_background_rectangle variants", font_size=32, color=YELLOW)
        title.to_edge(UP, buff=0.25)
        win.play(Write(title), run_time=1.0)
        bg = VGroup(*[Rectangle(width=2.0, height=6.0, color=c, fill_opacity=1.0) for c in (RED, BLUE, GREEN)])   #три цветные вертикальные полосы
        bg.arrange(RIGHT, buff=0)
        txt = Text("READABLE", font_size=44, color=WHITE).shift(UP * 1.6)   #белый текст
        txt.add_background_rectangle(color=BLACK, opacity=0.95)   #поместить позади него полупрозрачный чёрный блок
        win.play(FadeIn(bg), FadeIn(txt), run_time=1.2)   #плавно показать фон и текст вместе
        duo = VGroup(Text("A", font_size=36), Text("B", font_size=36)).arrange(RIGHT, buff=0.9)
        duo.shift(UP * 0.1)
        duo.add_background_rectangle_to_submobjects(color=BLACK, opacity=0.95)   #дать каждой букве собственный блок
        rings = VGroup(Circle(radius=0.35), Circle(radius=0.35)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.8)
        rings.add_background_rectangle_to_family_members_with_points(color=BLACK, opacity=0.95)   #дать каждому члену с вершинами собственный блок
        win.play(FadeIn(duo), FadeIn(rings), run_time=1.0)   #плавно показать две группы
        cap = VGroup(
            Text("1. whole text: add_background_rectangle", font_size=20, color=WHITE),
            Text("2. each letter: add_background_rectangle_to_submobjects", font_size=20, color=WHITE),
            Text("3. each member: add_background_rectangle_to_family_members_with_points", font_size=20, color=WHITE),
        ).arrange(DOWN, buff=0.06, aligned_edge=LEFT).to_edge(DOWN, buff=0.16)
        cap.add_background_rectangle(color=BLACK, opacity=0.85)
        win.play(FadeIn(cap), run_time=0.8)
        win.play(Wait(2.4))
        win.close()   #закрыть окно RTM
```

Что делает этот код: сначала верхний заголовок сообщает, что этот раздел — о трёх вариантах `add_background_rectangle`; затем три вертикальные полосы — красная, синяя и зелёная — укладываются как «пёстрый фон», а сверху идёт белый текст `READABLE` — позади него чёрный блок (`add_background_rectangle(color=BLACK, opacity=0.95)`), поэтому части, пересекающие яркие полосы, всё равно хорошо читаются; `A B` посередине использует второй вариант `add_background_rectangle_to_submobjects`, подкладывая блок позади **каждой буквы**; два круга внизу используют третий вариант `add_background_rectangle_to_family_members_with_points`, подкладывая блок под каждого члена семейства, имеющего вершины. Три строки подписи внизу (`1.` / `2.` / `3.`) сопоставляют каждый вызов с его объектами, а роль подложки — заставить передний план выделяться на пёстром фоне.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-background.mp4" controls width="560"></video>

> Примечание: подложка-прямоугольник — **подмобъект объекта** и перемещается/масштабируется вместе с ним; подложка под весь `Text` заставляет прямоугольник охватывать **все глифы**, поэтому чтобы подложить блок только под некоторые цветные буквы, нарежьте глифы и используйте второй вариант. `opacity` по умолчанию равен 0.75, что может выглядеть слишком тёмным на сплошном фоне — уменьшите при необходимости.

---

См. также: [Конструирование и контейнеры](01-Создание-контейнеры-и-add-remove.md) | [Синтаксис animate](07-Синтаксис-.animate.md)
