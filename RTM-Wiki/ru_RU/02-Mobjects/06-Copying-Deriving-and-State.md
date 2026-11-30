# Копирование, порождение и состояние

В этом разделе рассматриваются копирование объектов, превращение одного объекта в другой, сохранение и восстановление состояния, а также интерфейсы интерполяции и выравнивания, лежащие в основе `Transform`.

Из этих методов, кроме `copy` (возвращает новый объект) и `generate_target` (возвращает `self.target`), все возвращают self и могут объединяться в цепочки.

## Параметры

### copy

```python
def copy() -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| (нет параметров) | — | — | глубокая копия (включая все подобъекты и стили) |

> **Возвращает**: новый независимый объект. Новая копия **не появляется в сцене автоматически** — добавьте её вручную через `self.add(...)` или передайте в анимацию; последующие изменения оригинала не влияют на копию.

#### Пример: глубокая копия оставляет объекты независимыми

Синий квадрат копируется в красного «двойника», после чего оригинал становится зелёным — двойник остаётся красным, что доказывает полную независимость двух объектов.

```python
from real_time_manim import Scene, Square, \
    BLUE, RED, GREEN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CopyDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6).shift(LEFT * 3.5)   # оригинал
        self.add(sq)   # добавить в сцену
        twin = sq.copy()   # глубокая копия: независимая копия, которая не попадает в сцену автоматически
        twin.set_color(RED).shift(RIGHT * 2.0)   # перекрасить копию и отодвинуть её: независимо от оригинала
        self.add(twin)   # добавить копию в сцену
        win.play(FadeIn(twin), run_time=0.5)   # плавно показать копию
        win.play(sq.animate.set_color(GREEN), run_time=0.5)   # перекрасить оригинал: копия вообще не двигается
        win.play(Wait(0.4))   # подождать 0,4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: синий квадрат слева сначала вызывает `copy()`, создавая двойника, которого сразу перекрашивают в красный и сдвигают вправо до добавления в сцену (сам `copy` не добавляет объект в сцену).

Затем **оригинал** проигрывает анимацию превращения в зелёный — копия справа вообще не двигается и остаётся красной. Именно это и означает «глубокая копия»: вершины, цвета и подобъекты полностью независимы, поэтому изменение одного никогда не влияет на другой.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-copy.mp4" controls width="560"></video>

> Примечание: `copy` — это **глубокая** копия, поэтому копия также клонирует все updater'ы, так что не забудьте вызвать `clear_updaters` перед её использованием.
>
> Для «двух одинаковых копий, которые меняются синхронно» используйте ссылку / `VGroup`; применяйте `copy`, только когда нужны независимые изменения.

### become

```python
def become(mobject: Mobject, match_height: bool = False, match_width: bool = False,
           match_depth: bool = False, match_center: bool = False,
           stretch: bool = False) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | целевая форма |
| `match_height` / `match_width` / `match_depth` | `bool` | `False` | сохранять **собственные** высоту/ширину/глубину (масштабируя цель пропорционально) |
| `match_center` | `bool` | `False` | сохранять собственную позицию центра (иначе также принимается позиция цели) |
| `stretch` | `bool` | `False` | игнорирует три `match_*` и **растягивает цель по каждому из трёх измерений** до собственных высоты/ширины/глубины (искажает) |

> **Возвращает**: self. `become` изменяет форму **мгновенно** — прямой вызов не даёт перехода; только с `.animate` получается анимация.

#### Пример: позиция и `stretch` в `become`

Круг сначала напрямую выполняет `become` для прямоугольника справа (переносятся и форма, и позиция); затем выполняет `become` для маленького круга слева с `match_center=True, stretch=True` — маленький круг растягивается в эллипс 3.0×1.4, а позиция остаётся на месте.

```python
from real_time_manim import Scene, Circle, Rectangle, \
    ORANGE, PURPLE, TEAL, RIGHT, LEFT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BecomeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        circ = Circle(radius=0.9, color=ORANGE, fill_opacity=0.7)   # круг
        self.add(circ)   # добавить в сцену
        rect = Rectangle(width=3.0, height=1.4, color=PURPLE, fill_opacity=0.7).shift(RIGHT * 3.2)   # целевой прямоугольник справа
        win.play(circ.animate.become(rect), run_time=0.6)   # и форма, и позиция становятся как у цели
        print("after become: width =", round(circ.width, 2), "position =", circ.get_center().round(2))   # 3.0, объект сдвинулся вправо
        dot = Circle(radius=0.3, color=TEAL).shift(LEFT * 3.2)   # целевой маленький круг слева
        win.play(circ.animate.become(dot, match_center=True, stretch=True),
                 run_time=0.5)   # stretch растягивает цель до собственных 3.0×1.4 (маленький круг → эллипс), match_center сохраняет позицию на месте
        print("after stretch+center:", round(circ.width, 2), round(circ.height, 2), circ.get_center().round(2))   # 3.0 1.4, позиция без изменений
        win.play(Wait(0.4))   # подождать 0,4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: первый `become(rect)` оранжевого круга — вершины и цвет полностью заменяются на фиолетовый прямоугольник справа, и даже **позиция** переносится (в консоли `width=3.0`, центр сместился вправо).

Второй вызов объединяет `match_center=True, stretch=True`: `stretch` растягивает целевой маленький круг в эллипс вдоль **его собственных текущих 3.0×1.4**, а `match_center` фиксирует позицию на месте — поэтому цель-маленький круг слева превращается в бирюзовый эллипс в правой верхней части.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-become.mp4" controls width="560"></video>

> Примечание: при `stretch=True` **все три измерения** подтягиваются к собственным, и три `match_*` больше не действуют (в исходном коде ветка `stretch` полностью их перезаписывает); без `stretch` `match_*` масштабирует цель **пропорционально**.
>
> Прямой вызов `become` — это мгновенный скачок; для перехода используйте `animate.become(...)` или `Transform`.

### save_state / restore

```python
def save_state() -> Self
def restore() -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| (оба без параметров) | — | — | первый сохраняет позицию/размер/цвет/структуру в `self.saved_state`; второй восстанавливает через `become(saved_state)` |

> **Возвращает**: self. Вызов `restore` без предварительного сохранения вызывает исключение; можно многократно вызывать `save_state`, чтобы перезаписывать снимок.

#### Пример: сохранение и восстановление

Квадрат в левом верхнем углу сначала вызывает `save_state`, затем увеличивается, становится зелёным и сдвигается вправо, а `animate.restore()` возвращает его полностью к сохранённому состоянию.

```python
from real_time_manim import Scene, Square, \
    BLUE, GREEN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class SaveRestoreDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.7).shift(LEFT * 3.0)   # синий квадрат
        self.add(sq)   # добавить в сцену
        sq.save_state()   # сохранить позицию/размер/цвет/структуру в saved_state
        win.play(sq.animate.scale(1.8).set_color(GREEN).shift(RIGHT * 3.0), run_time=0.7)   # увеличить, перекрасить в зелёный, сдвинуть вправо
        win.play(sq.animate.restore(), run_time=0.6)   # восстановить состояние на момент сохранения
        win.play(Wait(0.4))   # подождать 0,4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: синий квадрат слева сначала вызывает `save_state()` для всего набора — «позиция, размер, цвет, структура вершин»; затем за один раз он масштабируется в 1.8 раза, становится зелёным и сдвигается вправо на 3 (три изменения складываются в одну цепочку `animate`); наконец `sq.animate.restore()` проигрывает анимацию восстановления — размер, цвет и позиция возвращаются к моменту сохранения. Это стандартный паттерн «вышел поиграть, а потом одним щелчком вернулся домой».

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-save_restore.mp4" controls width="560"></video>

> Примечание: `save_state` — это **снимок по ссылке** (семантика `become`), поэтому структурные изменения тоже восстанавливаются; `restore()` без снимка сразу вызывает исключение, так что не полагайтесь на него в условной ветке. Несколько вызовов `save_state` перезаписывают старый снимок; для нескольких слотов храните несколько копий самостоятельно.

### generate_target

```python
def generate_target(use_deepcopy: bool = False) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `use_deepcopy` | `bool` | `False` | `True` использует `deepcopy`; по умолчанию используется `copy()` |

> **Возвращает**: сам снимок `self.target` (не self!). Комбинируйте его с анимацией `MoveToTarget`, чтобы «превратить объект в него» — целевое состояние может менять что угодно: позицию, размер, цвет, подобъекты.

#### Пример: `generate_target` + `MoveToTarget`

Жёлтый квадрат создаёт снимок цели; снимок сдвигают вправо, увеличивают и перекрашивают, а `MoveToTarget` проигрывает анимацию превращения объекта в него.

```python
from real_time_manim import Scene, Square, \
    YELLOW, TEAL, LEFT, RIGHT, MoveToTarget
from real_time_manim.vulkan_bind import MLWindow, Wait

class TargetDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=YELLOW, side_length=1.2).shift(LEFT * 3.5)   # жёлтый квадрат
        self.add(sq)   # добавить в сцену
        sq.generate_target(use_deepcopy=False)   # создать снимок self.target (сам объект не исчезает)
        sq.target.shift(RIGHT * 3.0).scale(1.6).set_color(TEAL)   # настроить целевую форму на снимке
        win.play(MoveToTarget(sq), run_time=0.7)   # анимировать объект к целевой форме
        win.play(Wait(0.4))   # подождать 0,4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: после `generate_target()` жёлтый квадрат содержит дополнительный снимок `self.target` (сам объект всё ещё на экране); вносите любые изменения прямо в **снимок** — сдвиньте его вправо на 3, увеличьте в 1.6 раза, перекрасьте в бирюзовый; наконец `MoveToTarget(sq)` проигрывает анимацию «перехода объекта к целевому состоянию». Это интуитивнее, чем `Transform(object, copy)`: целевое состояние — просто снимок, который вы свободно редактируете.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-target.mp4" controls width="560"></video>

> Примечание: `generate_target` возвращает `self.target`, а не self (прямое присваивание подменило бы ваш объект), поэтому будьте осторожны с цепочками. `use_deepcopy=True` копирует глубже (включая неизменяемые атрибуты); по умолчанию `copy()` обычно достаточно.

### interpolate

```python
def interpolate(self, starting_mobject: Mobject, target_mobject: Mobject,
                alpha: float, *args, **kwargs) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `starting_mobject` / `target_mobject` | `Mobject` | — | начальное состояние / конечное состояние |
| `alpha` | `float` | — | 0 = начало, 1 = конец |
| `*args` / `**kwargs` | `Any` | — | передаются во внутренний оригинальный метод manim; `path_func` (`straight_path()`, семейство `arc_path`) по-прежнему работает |

> **Возвращает**: self. Слой под `Transform`: он **мгновенно** превращает объект в интерполированное состояние двух состояний при `alpha`. RTM переименовывает исходный метод в `original_interpolate` в `compat.py` и оборачивает его: при несовпадении количества точек теперь **автоматически** вызывается `align_points` (поведение дуги `path_func` оригинала не меняется).

#### Пример: получение интерполированного состояния вручную

Зелёный квадрат хранит по одной копии начального и конечного состояний; `interpolate(s1, s2, 0.5)` мгновенно получает среднее состояние, затем `become(s2)` сравнивает с конечным.

```python
from real_time_manim import Scene, Square, \
    GREEN, RIGHT, PI, straight_path
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=GREEN, side_length=1.2)   # зелёный квадрат
        self.add(sq)   # добавить в сцену
        win.play(Wait(0.4))   # увидеть начальное состояние
        s1 = sq.copy()   # начальное состояние
        s2 = sq.copy().shift(RIGHT * 2.5).scale(1.5).rotate(PI / 4)   # конечное состояние
        sq.interpolate(s1, s2, 0.5, path_func=straight_path())   # сразу получить интерполированное состояние при alpha=0.5 (мгновенно)
        win.play(Wait(0.5))   # увидеть среднее состояние
        win.play(sq.animate.become(s2), run_time=0.4)   # затем анимировать к конечному состоянию для сравнения
        win.play(Wait(0.3))   # подождать 0,3 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: зелёный квадрат в центре холста сначала делает паузу 0.4 с (начало), затем две операции `copy` задают начальное и конечное состояния (сдвиг вправо на 2.5, масштаб 1.5×, поворот на 45°); `interpolate(s1, s2, 0.5, straight_path())` **мгновенно** ставит его ровно посередине — позиция/размер/угол точно в средней точке; наконец `animate.become(s2)` анимирует его к концу, позволяя легко сравнить разницу положений между «средним состоянием» и «конечным состоянием».

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-interpolate.mp4" controls width="560"></video>

> Примечание:
>
> - `interpolate` — **мгновенная** функция (результат появляется за один кадр); для непрерывного перехода передайте её в `Transform` / `MoveToTarget`, которые вызывают её один раз за кадр.
> - Несовпадение количества точек между тремя объектами вызывает ошибку — вызовите `align_points` перед интерполяцией между разными формами (см. ниже).
> - `alpha` может выходить за пределы 0–1 (экстраполяция), но обычно это не рекомендуется.

### match_dim_size / match_width / match_height / match_depth

```python
def match_dim_size(mobject: Mobject, dim: int, **kwargs: Any) -> Self
def match_width(mobject: Mobject, **kwargs: Any) -> Self
def match_height(mobject: Mobject, **kwargs: Any) -> Self
def match_depth(mobject: Mobject, **kwargs: Any) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | опорный объект |
| `dim` | `int` | — | только для `match_dim_size`: `0` — ширина, `1` — высота, `2` — глубина |
| `**kwargs` | `Any` | — | передаются в `rescale_to_fit`, например `stretch=True` |

> **Возвращает**: self. По умолчанию масштабирует **пропорционально** до того же размера, что и опорный объект (`match_width` меняет ширину и высоту вместе); `stretch=True` корректирует только это измерение.

#### Пример: пропорциональное и растянутое сопоставление

Серый прямоугольник служит линейкой: `match_width` синего квадрата пропорционально масштабирует его до той же ширины (высота становится 2.6); `match_dim_size(ref, 1, stretch=True)` красного квадрата сжимает только высоту для соответствия.

```python
from real_time_manim import Scene, Rectangle, Square, \
    BLUE, RED, GREY, UP, LEFT
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchSizeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        ref = Rectangle(width=2.6, height=1.0, color=GREY, fill_opacity=0.5).shift(UP * 1.6)   # опорный прямоугольник
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.0)   # сравнение с пропорциональным масштабированием
        m2 = Square(color=RED, side_length=1.8).shift(LEFT * 1.0)   # сравнение с растяжением
        self.add(ref, m1, m2)   # добавить в сцену
        win.play(m1.animate.match_width(ref), run_time=0.5)   # масштабировать пропорционально ширине опорного объекта
        print("after match_width:", round(m1.width, 2), round(m1.height, 2))   #2.6 2.6
        win.play(m2.animate.match_dim_size(ref, 1, stretch=True), run_time=0.5)   # match_dim_size: dim=1, сжать только это измерение
        print("after match_dim_size:", round(m2.width, 2), round(m2.height, 2))   #1.8 1.0
        m2.match_depth(ref)   # match_depth: безопасная no-op операция для плоских объектов (все длины измерений равны 0)
        print("after match_depth:", round(m2.width, 2), round(m2.height, 2))   # без изменений
        win.play(Wait(0.4))   # подождать 0,4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: серый прямоугольник (2.6×1.0) служит линейкой.

- `match_width(ref)` синего квадрата масштабирует его **пропорционально** до ширины 2.6, поэтому высота тоже становится 2.6 (в консоли `2.6 2.6`).
- `match_dim_size(ref, 1, stretch=True)` красного квадрата — `dim=1` означает высоту, а `stretch=True` сжимает только это измерение, превращая квадрат 1.8 в плоскую полосу 1.8×1.0.
- Наконец, `match_depth` — безопасная no-op операция для плоских объектов (ширина не меняется).

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_size.mp4" controls width="560"></video>

> Примечание: это семейство — версия `rescale_to_fit` с «использованием другого объекта как линейки» — `match_width` эквивалентен `rescale_to_fit(reference.width, 0)`. `match_width` / `match_height` по умолчанию пропорциональны; чтобы принудительно задать одно измерение, нужно явно передать `stretch=True`.

### match_coord / match_x / match_y / match_z / match_points / align_points

```python
def match_coord(mobject: Mobject, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def match_x(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_y(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_z(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_points(mobject: Mobject, copy_submobjects: bool = True) -> Self
def align_points(mobject: Mobject) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | опорный объект |
| `dim` | `int` | — | только для `match_coord`: `0`/`1`/`2` |
| `direction` | вектор | `ORIGIN` | по какой собственной ключевой точке выравнивать (`DOWN` = выравнивание по нижнему краю) |
| `copy_submobjects` | `bool` | `True` | параметр, сохранённый для совместимости сигнатуры |

> **Возвращает**: self. `match_coord` задаёт координату собственной ключевой точки по одному измерению равной координате опорного объекта (`match_x` и родственные методы — синтаксический сахар для него); `match_points` **полностью копирует вершины** (и форма, и размер становятся как у опорного объекта); `align_points` выравнивает только **количество вершин** (необходимое условие интерполяции `Transform`), не меняя видимый вид.

#### Пример: сопоставление координат, копирование вершин и выравнивание количества точек

Серый круг служит опорным объектом: `match_x` синего квадрата (выравнивание по x), `match_coord(ref, 1, direction=DOWN)` красного квадрата (выравнивание по нижнему краю); `match_points(ref)` маленького круга превращает его в такой же круг, как опорный, затем `align_points` выводит количество точек для обоих.

```python
from real_time_manim import Scene, Circle, Square, \
    BLUE, RED, TEAL, GREY, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchPosDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        ref = Circle(radius=0.8, color=GREY, fill_opacity=0.5).shift(UP * 1.5 + RIGHT * 2.0)   # опорный круг
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + DOWN * 1.5)   # сравнение с выравниванием по x
        m2 = Square(color=RED, side_length=1.0).shift(LEFT * 1.5 + DOWN * 1.5)   # сравнение с выравниванием по y-краю
        self.add(ref, m1, m2)   # добавить в сцену
        win.play(m1.animate.match_x(ref), run_time=0.5)   # match_x: выровнять x по центру опорного объекта
        win.play(m2.animate.match_coord(ref, 1, direction=DOWN), run_time=0.5)   # match_coord: dim=1, выровнять по нижнему краю
        print("ref centre =", ref.get_center().round(2), "| m1 centre =", m1.get_center().round(2))   # x совпадает
        mp = Circle(color=TEAL, radius=0.4).shift(LEFT * 3.5 + UP * 1.5)   # круг, который нужно изменить
        self.add(mp)   # добавить в сцену
        win.play(mp.animate.match_points(ref), run_time=0.5)   # match_points: полностью скопировать вершины опорного объекта (форма и размер меняются)
        print("after match_points width =", round(mp.width, 2))   # 1.6, как у опорного объекта
        mp.align_points(ref)   # align_points: выровнять количество вершин (необходимое условие интерполяции)
        print("points after align_points =", mp.get_num_points(), ref.get_num_points())   # оба одинаковы
        win.play(Wait(0.4))   # подождать 0,4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: серый круг в правом верхнем углу служит опорным объектом.

- `match_x(ref)` синего квадрата перемещает только x, чтобы совпасть с центром круга (y не меняется).
- `match_coord(ref, 1, direction=DOWN)` красного квадрата выравнивает y по ключевой точке `DOWN` — его **нижний край** совпадает с нижней границей круга (в консоли выводятся x/y обоих центров для проверки).
- Маленький круг в левом верхнем углу имеет лишь половину радиуса опорного объекта, а `match_points(ref)` целиком копирует **массив вершин** опорного объекта, поэтому маленький круг мгновенно становится таким же кругом, как опорный (ширина 1.6).
- `align_points(ref)` выравнивает количество вершин с обеих сторон, выводя по 32 точки — именно это делает `Transform` перед интерполяцией между разными формами.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_pos.mp4" controls width="560"></video>

> Примечание:
>
> - `match_coord` выравнивает координату **одного измерения**, а не всю позицию.
> - `match_points` копирует **все вершины** (всё вне цветовой структуры), поэтому круг в точности принимает форму другого круга.
> - `align_points` гарантирует только совпадение количества точек; внешний вид может кратковременно показать несовпадение заливки, поэтому обычно он используется только как предварительный шаг для анимаций.

---

См. также: [Синтаксис animate](07-animate-Syntax.md) | [Updater'ы](08-Updaters.md)