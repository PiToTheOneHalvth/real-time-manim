# Сопоставление преобразований: TransformMatchingShapes / Tex

Это семейство преобразований разбивает и источник, и цель на «части», а затем сопоставляет их по ключу: каждая часть сначала получает **ключ**, части с одинаковым ключом преобразуются друг в друга с помощью `Transform`, а части с разными ключами исчезают / появляются (или принудительно преобразуются в зависимости от параметров).

Сцены вроде вывода формулы или перестановки букв, где «двигаются только изменяющиеся элементы», — его стихия.

## Параметры

### `TransformMatchingShapes`

```python
TransformMatchingShapes(mobject, target_mobject, transform_mismatches=False,
                        fade_transform_mismatches=False, key_map=None, **kwargs)
```

Сопоставляет по **форме**. Он берёт все субобъекты, содержащие точки, с обеих сторон, нормализует их (переносит в начало координат, задаёт высоту 1, сохраняет координаты с точностью до 3 знаков) и хеширует их: одинаковые хеши считаются «одной и той же формой» и преобразуются друг в друга; несопоставленные части источника исчезают, а части цели появляются.

Типичное применение — перестановка букв, например `Text("abcdef")` → `Text("uvwxyz")`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | источник (удаляется по завершении; `target_mobject` занимает его место) |
| `target_mobject` | `Mobject` | — | цель (добавляется на сцену по завершении) |
| `transform_mismatches` | `bool` | `False` | `True`: несопоставленные части тоже принудительно деформируются с помощью `Transform` |
| `fade_transform_mismatches` | `bool` | `False` | `True`: несопоставленные части переходят с помощью `FadeTransformPieces` |
| `key_map` | `dict \| None` | `None` | вручную задать «разные ключи, которые всё равно должны быть сопоставлены»: `{ключ источника: ключ цели}` |
| `**kwargs` | … | — | передаются в каждое внутреннее подпреобразование (обычно `path_arc=PI/2`), а также общие параметры `Animation` |

> **Возвращает**: экземпляр `TransformMatchingShapes`.

#### Пример: сопоставление одинаковых форм по умолчанию (`path_arc` по дуге)

`abcdef` перестраивается в `uvwxyz`. При параметрах по умолчанию буквы одинаковой формы меняются местами по дуге, а части другой формы исчезают, и новые буквы появляются.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01-ShapesDefault", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        l1 = Text("TransformMatchingShapes(src, tar, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l2 = Text("    fade_transform_mismatches=False, key_map=None, path_arc=PI/2)",
                  font_size=28, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # двухстрочная метка сигнатуры
        src = Text("abcdef", font_size=44).next_to(lab1, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar = Text("uvwxyz", font_size=44).move_to(src)   # target: the rearranged sentence
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # метка появляется снизу
        self.add(src)   # сначала добавить источник на сцену (по завершении он удаляется, и цель занимает его место)
        win.play(
            TransformMatchingShapes(                # параметр "mobject" (источник, удаляется по завершении)
                src,
                tar,                                # параметр "target_mobject" (занимает сцену по завершении)
                transform_mismatches=False,         # параметр "transform_mismatches": False, части другой формы исчезают и появляются
                fade_transform_mismatches=False,    # параметр "fade_transform_mismatches": False
                key_map=None,                       # параметр "key_map": None, без ручного сопоставления
                path_arc=PI / 2,                    # параметр "path_arc" (**kwargs): части одинаковой формы движутся по дуге
            ),
            run_time=4.0,
        )
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

«Что делает этот код»: исходное предложение `src` сначала добавляется на сцену через `self.add`. `TransformMatchingShapes` нормализует каждую букву с обеих сторон, а затем сопоставляет их по хешу формы: буквы одинаковой формы `h`/`e`/`o`… движутся по дуге `path_arc=PI/2` к своим позициям в новых словах, а несовпавшие буквы исчезают на месте, тогда как буквы цели появляются. По завершении исходное предложение удаляется, и `tar` занимает сцену.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_default.mp4" controls width="560"></video>

#### Пример: `transform_mismatches=True` принудительно вызывает деформацию

То же предложение запускается снова с единственным отличием: `transform_mismatches=True`, поэтому несовпавшие части больше не исчезают и не появляются, а принудительно деформируются с помощью `Transform`.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesMismatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01-ShapesMismatch", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        l3 = Text("TransformMatchingShapes(src, tar, transform_mismatches=True, ...)",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # метка сигнатуры
        src2 = Text("abcdef", font_size=44).next_to(l3, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar2 = Text("uvwxyz", font_size=44).move_to(src2)   # target: the rearranged sentence
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # метка появляется снизу
        self.add(src2)   # сначала добавить источник на сцену (по завершении он удаляется, и цель занимает его место)
        win.play(
            TransformMatchingShapes(                # параметр "mobject" (источник, удаляется по завершении)
                src2,
                tar2,                               # параметр "target_mobject" (занимает сцену по завершении)
                transform_mismatches=True,          # параметр "transform_mismatches": True, части другой формы тоже принудительно деформируются
                fade_transform_mismatches=False,    # параметр "fade_transform_mismatches": False
                key_map=None,                       # параметр "key_map": None, без ручного сопоставления
                path_arc=PI / 2,                    # параметр "path_arc" (**kwargs): части одинаковой формы движутся по дуге
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

«Что делает этот код»: источник и цель те же, что в предыдущем примере, отличается только `transform_mismatches=True`, поэтому части, хеши которых не совпадают, тоже принудительно деформируются с помощью `Transform` (жёсткая деформация между формами), а не исчезают каждая сама по себе. Сравните два примера рядом, чтобы различить два способа завершения: «исчезновение и появление» против «жёсткой деформации».

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_mismatch.mp4" controls width="560"></video>

#### Пример: ручное сопоставление ключей с помощью `key_map`

`cat` → `hat`: `key_map` вручную сопоставляет исходную `"c"` другой формы с целевой `"h"`, поэтому меняется и преобразуется только первая буква.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesKeyMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01-ShapesKeyMap", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        l4 = Text("key_map = {shape_key('c'): shape_key('h')}  # manual key pairing",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # метка сигнатуры
        l5 = Text("TransformMatchingShapes(cat, hat, key_map=key_map, ...)",
                  font_size=28, color=GREY_B).next_to(l4, DOWN, buff=0.06)   # вторая строка сигнатуры
        lab2 = VGroup(l4, l5)
        src3 = Text("cat", font_size=52, color=GREY_B).next_to(lab2, DOWN, buff=0.8).shift(LEFT * 2.0)   # исходное слово cat
        tar3 = Text("hat", font_size=52, color=GREY_B).move_to(src3)   # целевое слово hat (меняется только первая буква)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # метка появляется снизу
        self.add(src3)   # сначала добавить источник на сцену (по завершении он удаляется, и цель занимает его место)
        key_map = {
            TransformMatchingShapes.get_mobject_key(src3[0]):   # ключ формы исходной буквы "c"
            TransformMatchingShapes.get_mobject_key(tar3[0]),   # ключ формы целевой буквы "h"
        }
        win.play(
            TransformMatchingShapes(                # параметр "mobject" (источник, удаляется по завершении)
                src3,
                tar3,                               # параметр "target_mobject" (занимает сцену по завершении)
                transform_mismatches=False,         # параметр "transform_mismatches": False
                fade_transform_mismatches=False,    # параметр "fade_transform_mismatches": False
                key_map=key_map,                    # параметр "key_map" (принудительное сопоставление "c" -> "h")
                path_arc=PI / 2,                    # параметр "path_arc" (**kwargs): части одинаковой формы движутся по дуге
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

«Что делает этот код»: `get_mobject_key(src3[0])` / `get_mobject_key(tar3[0])` вычисляют на месте ключи формы первой буквы источника `c` и первой буквы цели `h` (разные формы, поэтому, естественно, разные хеши). После того как оба ключа помещены в `key_map`, эта пара букв принудительно сопоставляется: меняется и преобразуется только первая буква, а `a`/`t` остаются на месте.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_keymap.mp4" controls width="560"></video>

### `TransformMatchingTex`

```python
TransformMatchingTex(mobject, target_mobject, transform_mismatches=False,
                     fade_transform_mismatches=False, key_map=None, **kwargs)
```

Сопоставляет по **`tex_string` фрагмента LaTeX**: если TeX-исходная строка некоторой подчасти совпадает с обеих сторон, они преобразуются друг в друга — отличный инструмент для случая «при выводе формулы двигаются только изменяющиеся элементы, а остальные остаются на месте». Для `Group`/`VGroup` он рекурсивно углубляется до частей, которые действительно несут `tex_string`. (Пример с MathTex измерен в RTM: MathTex проходит через канал преобразования Typst, и формула корректно отрисовывается посимвольно)

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | источник |
| `target_mobject` | `Mobject` | — | цель |
| `transform_mismatches` | `bool` | `False` | принудительно ли преобразуются несопоставленные части с помощью `Transform` |
| `fade_transform_mismatches` | `bool` | `False` | используют ли несопоставленные части `FadeTransformPieces` |
| `key_map` | `dict \| None` | `None` | ручное сопоставление ключей `{ключ источника: ключ цели}` |
| `**kwargs` | … | — | параметры внутренних подпреобразований и общие параметры `Animation` |

> **Возвращает**: экземпляр `TransformMatchingTex`.

#### Пример: сравнение `fade_transform_mismatches` с поведением по умолчанию

MathTex сопоставляет по `tex_string`; одна и та же формула запускается дважды, `x²+y²=z²` → `x²=z²−y²`, сначала с `fade_transform_mismatches=True`, затем для сравнения снова с поведением по умолчанию.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class MatchingTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("01-MatchingTex", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        l6 = Text("TransformMatchingTex(eq1, eq2, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l7 = Text("    fade_transform_mismatches=True, key_map=None)",
                  font_size=28, color=GREY_B)
        lab3 = VGroup(l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # двухстрочная метка сигнатуры
        eq1 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").next_to(lab3, DOWN, buff=0.8)   # исходная формула x²+y²=z²
        eq2 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # целевая формула x²=z²−y²
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # метка появляется снизу
        self.add(eq1)   # сначала добавить исходную формулу на сцену (по завершении она удаляется, и цель занимает её место)
        win.play(
            TransformMatchingTex(                  # параметр "mobject" (источник, удаляется по завершении)
                eq1,
                eq2,                                # параметр "target_mobject" (занимает сцену по завершении)
                transform_mismatches=False,         # параметр "transform_mismatches": False
                fade_transform_mismatches=True,     # параметр "fade_transform_mismatches": True, части другой формы используют FadeTransformPieces
                key_map=None,                       # параметр "key_map": None, без ручного сопоставления
            ),
            run_time=3.7,
        )
        # сравнение с поведением того же преобразования по умолчанию: части другой формы сразу исчезают / появляются
        eq3 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").move_to(eq1)   # сравнение: исходная формула возвращается
        eq4 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # сравнение: та же целевая формула
        l8 = VGroup(
            Text("(default) transform_mismatches=False,", font_size=28, color=GREY_B),
            Text("          fade_transform_mismatches=False", font_size=28, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #comparison label: two lines so it is not clipped
        win.play(FadeOut(VGroup(lab3, eq2)), FadeIn(l8, shift=DOWN), run_time=1.0)   #swap labels; the result makes room
        self.add(eq3)   # добавить исходную формулу сравнения на сцену
        win.play(
            TransformMatchingTex(                  # параметр "mobject" (источник, удаляется по завершении)
                eq3,
                eq4,                                # параметр "target_mobject" (занимает сцену по завершении)
                transform_mismatches=False,         # параметр "transform_mismatches": False
                fade_transform_mismatches=False,    # параметр "fade_transform_mismatches": False, части другой формы сразу исчезают и появляются
                key_map=None,                       # параметр "key_map": None, без ручного сопоставления
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # пауза 1.6 с
        win.close()   # закрыть окно RTM
```

«Что делает этот код»: `x²+y²=z²` преобразуется в `x²=z²−y²`. TeX-исходные строки `x²`/`=`/`z²` одинаковы с обеих сторон, поэтому они остаются на месте; двигаются только `+`/`y²` и `−`/`y²`.

В первом проходе задано `fade_transform_mismatches=True`, поэтому части другой формы переходят с помощью `FadeTransformPieces`; после смены метки второй проход использует поведение по умолчанию, при котором части другой формы исчезают, а новые части сразу появляются. Сравните два прохода рядом, чтобы увидеть разницу параметра.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-tex.mp4" controls width="560"></video>

> Примечание:
>
> - `TransformMatchingShapes` / `TransformMatchingTex` импортируются из `real_time_manim.vulkan_bind` (собственная реализация RTM, см. запись об исправлении в начале).
> - Ключи в `key_map` должны вычисляться на месте с помощью `Class.get_mobject_key(part)`, например `TransformMatchingShapes.get_mobject_key(src3[0])`; не забывайте сопоставлять ключ источника с ключом цели и не записывайте направление наоборот.
> - Не забудьте сначала добавить исходный объект на сцену через `self.add`: по завершении источник удаляется, и цель занимает его место.

### `TransformMatchingAbstractBase` (абстрактный базовый класс)

```python
TransformMatchingAbstractBase(mobject, target_mobject, transform_mismatches=False,
                              fade_transform_mismatches=False, key_map=None, **kwargs)
```

**Абстрактный базовый класс** двух классов выше; он определяет два статических хука: `get_mobject_parts` (разбиение на части) и `get_mobject_key` (вычисление ключей). При прямом создании экземпляра вызовы хуков `raise NotImplementedError`; нужно лишь наследоваться от него, чтобы настроить «сопоставление по текстовому содержимому / по пользовательскому атрибуту».

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | источник |
| `target_mobject` | `Mobject` | — | цель |
| `transform_mismatches` | `bool` | `False` | принудительно ли преобразуются несопоставленные части с помощью `Transform` |
| `fade_transform_mismatches` | `bool` | `False` | используют ли несопоставленные части `FadeTransformPieces` |
| `key_map` | `dict \| None` | `None` | ручное сопоставление ключей `{ключ источника: ключ цели}` |
| `**kwargs` | … | — | параметры внутренних подпреобразований и общие параметры `Animation` |

> **Возвращает**: экземпляр базового класса (**нельзя воспроизводить напрямую**).
>
> **Правила обработки несопоставленных частей** (общие для трёх классов):
>
> - `transform_mismatches=True` → использовать `Transform`;
> - `fade_transform_mismatches=True` → использовать `FadeTransformPieces`;
> - оба `False` (по умолчанию) → части источника выполняют `FadeOut` по направлению к цели, а части цели выполняют `FadeIn` по направлению к источнику.
>
> Чтобы настроить сопоставление, наследуйтесь от него и реализуйте два хука (пример из руководства `MatchByColor` использует `submobjects` + `str(get_color())` в качестве ключа).

### `TransformMatchingStrings` (упомянутое в руководстве «сопоставление по строке»)

Возможность сопоставления по содержимому строки уже покрыта `TransformMatchingTex` (по `tex_string`). Прямой импорт, как было измерено, вызывает:

```text
ImportError: cannot import name 'TransformMatchingStrings' from 'manim'
(C:\...\Lib\site-packages\manim\__init__.py). Did you mean: 'TransformMatchingShapes'?
```

Не поддаётся демонстрации: `TransformMatchingAbstractBase` — абстрактный базовый класс (`get_mobject_key` напрямую `raise NotImplementedError`) и не может воспроизводиться напрямую; пользовательское сопоставление (например, по цвету) требует наследования от него и реализации двух хуков. `TransformMatchingStrings` не существует ни в одном из текущих движков (см. подраздел выше и исходную ошибку).

---

См. также: [Create и семейство рисования](../Создание-и-удаление/01-Create-и-семейство-рисования-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Writing и Unwriting](../Текст-и-числа/01-Посимвольное-написание-и-стирание-AddTextLetterByLetter-и-компания.md)
