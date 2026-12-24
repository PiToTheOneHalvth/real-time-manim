# Остальная часть API: редко используемые, но публичные

Завершающие мелочи: экспорт растрового изображения, переупорядочивание submobject, операции над всем семейством и взятие точек вдоль пути. У каждой из трёх отрисовываемых групп есть примеры видео; у двух, которые **невозможно отрендерить**, причина указана в разделе, без пустого слота для видео.

## Параметры

### get_image / show / save_image — невозможно отрендерить

```python
def get_image(camera: Camera | None = None) -> Image.Image
def show(camera: Camera | None = None) -> None
def save_image(name: str | None = None) -> None
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `camera` | `Camera` или `None` | `None` | пользовательская камера |
| `name` | `str` или `None` | `None` | имя файла (без расширения); по умолчанию — имя объекта |

> **Возвращает**: `get_image` возвращает PIL `Image`; `show` открывает окно просмотра изображений; `save_image(name)` сохраняет в `name.png` в текущем `video_dir`. Как задумано в документации, они подходят для отладки вопроса «как это на самом деле выглядит».

**Почему нет видео**: в реализации manim 0.21 эти три метода внутренне ссылаются на `Camera`, **не импортируя его** (ошибка в upstream), поэтому прямой вызов приводит к `NameError: name 'Camera' is not defined` — RTM и штатный движок в тестах **падают одинаково**, картинки для рендеринга нет, поэтому в этом разделе нет видео.

Обходной путь: для растрового изображения используйте вывод конвейера рендеринга напрямую (записанный кадр RTM / сохранённый кадр `manim` с `-s`) или нарисуйте сами из массива точек.

```python
from real_time_manim import Square
Square().get_image()   #NameError: name 'Camera' is not defined (одинаково на обоих движках)
```

### sort / shuffle / invert

```python
def sort(point_to_num_func: Callable[[Point3DLike], float] = lambda p: p[0],
         submob_func: Callable[[Mobject], Any] | None = None) -> Self
def shuffle(recursive: bool = False) -> Self
def invert(recursive: bool = False) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `point_to_num_func` | вызываемый объект | `lambda p: p[0]` | вычисляет ключ сортировки по точке (`sort`) |
| `submob_func` | вызываемый объект или `None` | `None` | вычисляет ключ сортировки непосредственно по submobject, **имеет приоритет** |
| `recursive` | bool | `False` | нужно ли рекурсивно обходить submobject |

> **Возвращает**: сам объект. Он переупорядочивает список `submobjects`, что напрямую влияет на порядок отрисовки и порядок, который использует `arrange`: `sort` по умолчанию сортирует по координате x центра, `shuffle` перемешивает случайно, `invert` обращает порядок.

#### Пример: четыре переупорядочивания подряд

Пять разбросанных цветных квадратов: `sort` (по позиции) → `invert` (обратный порядок) → `shuffle` с заданным seed (случайно) → `sort(submob_func=...)` (по имени цвета), а `arrange` показывает новый порядок после каждого шага.

```python
import random
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SortShuffleInvertDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # пять цветов
        spots = (LEFT * 3.5 + UP * 1.4, RIGHT * 2.0 + UP * 0.6, LEFT * 1.0 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.6, LEFT * 2.4)   # пять различных разбросанных позиций
        v = VGroup(*[Square(color=c, side_length=0.8).shift(p) for c, p in zip(colors, spots)])   # сначала разбросать их
        self.add(v)   # добавить в сцену
        win.play(Wait(0.9))   # пауза, чтобы увидеть начальные разбросанные позиции
        v.sort()   #sort: переупорядочить список слева направо по текущей координате x центра
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # выстроить их в порядке списка: цвета упорядочены по позиции
        v.invert(recursive=False)   #invert: обратить порядок списка
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # порядок полностью обращён
        random.seed(7)   # зафиксировать случайное зерно для воспроизводимости
        v.shuffle(recursive=False)   #shuffle: перемешать случайно
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # случайный порядок
        v.sort(submob_func=lambda m: str(m.color))   #submob_func имеет приоритет: сортировка по имени цвета
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # имена цветов от A до Z
        win.play(Wait(1.6))   # пауза 0,1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: пять цветных квадратов сначала разбрасываются по сетке, затем порядок списка меняется четыре раза подряд.

- `sort()` переупорядочивает список по текущей **координате x центра**, поэтому после `arrange` цвета слева направо совпадают с позициями слева направо.
- `invert()` разворачивает весь список; после повторного выстраивания порядок зеркально меняется.
- `shuffle()` перемешивает случайно (в примере сначала фиксируется случайная последовательность через `random.seed(7)`, поэтому два движка / два запуска дают одинаковый результат).
- Наконец, `sort(submob_func=lambda m: str(m.color))` использует **более приоритетный** ключ по submobject — сортировка по имени цвета в алфавитном порядке: BLUE→GREEN→PURPLE→RED→YELLOW.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-sort_shuffle_invert.mp4" controls width="560"></video>

> Примечание: эти три метода меняют **порядок списка** (это влияет и на порядок отрисовки, и на `arrange`) и никогда не трогают координаты; `shuffle` без seed каждый раз даёт другой результат.
>
> `recursive=True` также переупорядочивает списки внутри submobject.

### apply_to_family

```python
def apply_to_family(func: Callable[[Mobject], None]) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `func` | `Callable[[Mobject], None]` | — | вызывается один раз для каждого потомка **с точками** |

> **Возвращает**: сам объект. Он вызывает `func` для себя и для каждого потомка с точками, что удобнее, чем писать цикл.

#### Пример: массовая смена стиля

Три квадрата и два круга массово меняют стиль своей обводки одной строкой `apply_to_family` — на три строки меньше, чем цикл `for m in ...`.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyFamilyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        v = VGroup(*[Square(color=BLUE, side_length=0.9) for _ in range(3)])   # три квадрата
        v.arrange(RIGHT, buff=0.3).shift(UP * 1.5)
        self.add(v)   # добавить в сцену
        v.apply_to_family(lambda m: m.set_stroke(width=6))   # вызывается один раз для каждого члена с точками
        win.play(FadeIn(v), run_time=0.9)   # квадраты с толстой обводкой появляются
        g = Group(Circle(radius=0.45), Circle(radius=0.45)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.5)   # два круга
        self.add(g)   # добавить в сцену
        g.apply_to_family(lambda m: m.set_stroke(color=RED, width=6))   # работает и для кругов
        win.play(FadeIn(g), run_time=0.9)   # круги с красной толстой обводкой появляются
        win.play(Wait(1.6))   # пауза 0,1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: ряд из трёх квадратов получает утолщённые обводки сразу с помощью `apply_to_family(lambda m: m.set_stroke(width=6))`; два круга ниже также получают красные толстые обводки одной строкой. Callback передаётся **только членам с точками** (сами контейнеры его не получают), что эквивалентно ручному циклу `for m in v.family_members_with_points(): f(m)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-apply_family.mp4" controls width="560"></video>

> Примечание: callback получает **каждый член семейства, у которого есть точки**, — включая сам объект (когда у него есть точки). Он не возвращает новый объект; он изменяет состояние на месте.
>
> Для «массовых изменений каждый кадр» используйте updater.

### get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point

```python
def get_start() -> Point3D    def get_end() -> Point3D    def get_start_and_end() -> tuple
def get_pieces(n_pieces: float) -> Group
def point_from_proportion(alpha: float) -> Point3D
def proportion_from_point(point: Point3DLike) -> float
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `n_pieces` | `float` | — | количество сегментов, на которое нужно разрезать (`get_pieces`) |
| `alpha` | `float` | — | доля пути от 0 до 1 (`point_from_proportion`) |
| `point` | точка | — | целевая точка, которую нужно обратно преобразовать в долю (`proportion_from_point`) |

> **Возвращает**: `get_start` / `get_end` возвращают **первую / последнюю вершину**; `point_from_proportion` / `proportion_from_point` — общие точки входа для «взятия точки вдоль кривой», причём **базовый класс вызывает `NotImplementedError`**, а `Line` / `Arc` / `VMobject` и другие реализуют их; `get_pieces(n)` разрезает объект на группу из n сегментов. Первые несколько методов без аргументов возвращают `np.ndarray` / `tuple`.

#### Пример: точки вдоль линии и разрезание на сегменты

Первая и последняя вершины линии, красная точка на 25%, `get_pieces(4)` — разрезание на четыре сегмента с градиентной окраской; на круге берётся точка 25% и обратно преобразуется в долю с помощью `proportion_from_point` (`0.25`).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        line = Line(LEFT * 3.5, RIGHT * 0.5, color=YELLOW).shift(UP * 1.5)   # отрезок
        self.add(line)   # добавить в сцену
        print("get_start =", line.get_start().round(2))   # первая вершина
        print("get_end =", line.get_end().round(2))   # последняя вершина
        p = line.point_from_proportion(0.25)   # 25% вдоль пути
        self.add(Dot(color=RED, radius=0.09).move_to(p))   # отметить точкой
        print("point_from_proportion(0.25) =", p.round(2))
        pieces = line.get_pieces(4)   # разрезать на 5.5 сегмента
        pieces.set_color_by_gradient(RED, BLUE)
        self.add(pieces)   # добавить в сцену
        win.play(FadeIn(pieces), run_time=1.0)   # появляются четыре градиентных сегмента
        c = Circle(radius=0.9, color=ORANGE).shift(RIGHT * 3.0 + DOWN * 1.2)   # круг: брать точку на кривой интуитивнее
        self.add(c)   # добавить в сцену
        q = c.point_from_proportion(0.25)
        print("circle 25% =", q.round(2))
        print("proportion_from_point =", round(c.proportion_from_point(q), 4))   # обратно к доле
        win.play(FadeIn(c), run_time=0.9)   # круг появляется
        win.play(Wait(1.6))   # пауза 0,1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: `get_start` / `get_end` жёлтой линии печатают координаты первой и последней вершины; `point_from_proportion(0.25)` берёт точку на 25% пути и отмечает её красной точкой (на четверти пути от левого конца линии); `get_pieces(4)` разрезает линию на четыре сегмента, окрашивает их градиентом и плавно показывает — все четыре сегмента разного цвета.

Круг в правом нижнем углу демонстрирует взятие точки на кривой и её **обратное преобразование**: `point_from_proportion(0.25)` берёт точку, а `proportion_from_point(q)` вычисляет долю `0.25` обратно точно.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-path.mp4" controls width="560"></video>

> Примечание: `get_start` / `get_end` вызывают ошибку для объектов без точек (пустой `Group`); сначала проверьте `has_points()`.
>
> `point_from_proportion` берёт точку по **накопленной длине дуги**, что совпадает с интуицией для равномерных путей вроде `Line` / `Arc` / `Circle`; `proportion_from_point` требует, чтобы точка **действительно лежала на пути** (на `Circle` она возвращает 0.25 как измерено, но даже при небольшом отклонении вызывает `ValueError: does not lie on this curve`).

### Фабрики базовых классов рендерера в mobject/utils.py — без визуализации

```python
def get_mobject_class() -> type           # базовый класс Mobject текущего рендерера
def get_vectorized_mobject_class() -> type  # VMobject
def get_point_mobject_class() -> type     # PMobject
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| (нет параметров) | — | — | возвращает соответствующий базовый класс для текущего рендерера |

**Почему нет видео**: эти три функции возвращают **объекты классов** (`Mobject` / `VMobject` / `PMobject`) и сами по себе не создают изображения; они годятся только для печати. Они существуют для собственного кода Manim и авторов плагинов, а **обычным анимационным скриптам они не нужны и не следует их вызывать**:

```python
from real_time_manim import get_mobject_class, get_vectorized_mobject_class, get_point_mobject_class
print(get_mobject_class(), get_vectorized_mobject_class(), get_point_mobject_class())
#<class 'manim.mobject.mobject.Mobject'> <class '...VMobject'> <class '...PMobject'>
```

---

См. также: [Измерение](03-Измерение-чтение-размеров-и-позиций.md) | [Экранная рамка и баннеры](11-Экранные-рамки-и-фирменный-баннер.md)
