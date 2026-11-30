# Основы сцены

Скрипт RTM = класс, наследующий `Scene`, + переопределённый `construct()`. Сначала выполняется `setup()` — для подготовки общих объектов; затем выполняется `construct()`, и вся ваша анимация находится здесь.

RTM управляет этим процессом напрямую из модуля записи — он не проходит через командную строку `manim` и не использует `Scene.render`.

## Параметры

### Класс Scene (`__init__`)

```python
def __init__(self, renderer: CairoRenderer | OpenGLRenderer | None = None, camera_class: type[Camera] = Camera, always_update_mobjects: bool = False, random_seed: int | None = None, skip_animations: bool = False) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` | `None` | **не передавайте**: RTM сам управляет окном и записью, поэтому пользовательский renderer не имеет смысла |
| `camera_class` | `type[Camera]` | `Camera` | класс камеры, используемый этой сценой. **принимает** любой подкласс `Camera`; специальные сцены подставляют его автоматически (например, [MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md) использует `MovingCamera`); обычно его не передают вручную |
| `always_update_mobjects` | `bool` | `False` | **не рекомендуется менять**: влияет только на решение RTM о «статическом Wait» (заморозка или пошаговый подсчёт кадров); по результатам измерений разницы нет |
| `random_seed` | `int \| None` | `None` (берёт `config.seed`) | начальное значение генератора случайных чисел; жёстко задайте число для воспроизводимости. **принимает** любое целое число; картинка меняется вместе с seed (см. пример) |
| `skip_animations` | `bool` | `False` | **не рекомендуется менять**: RTM не использует путь пропуска из manim, `animate` выполняется как обычно; по результатам измерений разницы нет |

> **Возвращает**: ничего (создаётся экземпляр). **Не** переопределяйте `__init__` в своей сцене без необходимости: переопределяйте его только когда нужно передать параметры конструктора (например, `random_seed`), и вызывайте `super().__init__(...)`; всю остальную подготовку помещайте в `setup()`.

#### Пример: параметры конструктора `Scene.__init__`

Из пяти параметров напрямую виден только `random_seed`: измените только это число в той же сцене, и порядок цветов пяти квадратов изменится. Текущие значения `camera_class` / `always_update_mobjects` / `skip_animations` также выводятся на экран.

```python
import random

from real_time_manim import (
    Scene,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    SEED = 1   #начальное значение генератора: измените его на 7 и запустите снова; порядок цветов пяти квадратов изменится

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   #передайте "random_seed" в Scene.__init__

    def construct(self):
        win = MLWindow(960, 540)   #создайте окно RTM
        win.scene = self   #привяжите manim-сцену с именем "self" к окну RTM с именем "win"
        info = VGroup(
            Text("random_seed=%d" % self.SEED, font_size=36, color=YELLOW),
            Text("camera_class=%s" % type(self.camera).__name__, font_size=28, color=WHITE),
            Text("always_update_mobjects=%s  skip_animations=%s" % (
                self.always_update_mobjects, self.skip_animations), font_size=22, color=GREEN),
        ).arrange(DOWN, buff=0.15).to_edge(UP)   #три строки подписей: выведите текущие значения параметров конструктора на экран
        order = [0, 1, 2, 3, 4]   #подготовьте список индексов 0..4
        random.shuffle(order)   #перемешайте; результат определяется только "random_seed"
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   #пять цветов
        row = VGroup(*[Square(color=colors[i], side_length=0.9) for i in order])   #создайте квадраты в порядке перемешанных индексов
        row.arrange(RIGHT, buff=0.3).to_edge(DOWN)   #расположите слева направо в ряд; порядок цветов = порядок после перемешивания
        self.add(info, row)   #добавьте подписи и этот ряд квадратов в сцену
        win.play(FadeIn(row), run_time=0.5)   #плавно проявите весь ряд
        win.play(Wait(0.5))   #подождите 0,5 с
        win.close()   #закройте окно RTM
```

«Что делает этот код»: он переопределяет `__init__`, чтобы передать `SEED` в `random_seed` у `Scene.__init__`; затем в `construct` использует случайную последовательность, определяемую этим seed, чтобы перемешать `[0, 1, 2, 3, 4]` и плавно проявить ряд из пяти цветных квадратов в перемешанном порядке. В верхней части экрана отображаются текущие `random_seed`, `camera_class` и два других логических параметра.

Во всей сцене нет другого источника случайности, поэтому порядок цветов этого ряда полностью определяется одним числом `random_seed` — в первой половине видео `SEED = 1` (зелёный, жёлтый, белый, синий, красный), а во второй половине `SEED = 7` (белый, синий, жёлтый, красный, зелёный).

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-ctor.mp4" controls width="560"></video>

> Примечание: `random.seed` / `np.random.seed` уже инициализируются внутри `Scene.__init__`, и любой последующий случайный вызов в вашем коде использует это начальное значение; чтобы получать одинаковый результат при каждом запуске, жёстко задайте `SEED`.
>
> По умолчанию используется `camera_class=Camera` — это `Camera`, отображаемая на экране; для специальной камеры, например `MovingCamera`, см. [MovingCamera](../Cameras/02-MovingCamera.md).

### Жизненный цикл сцены: `Scene.setup` / `Scene.construct` / `Scene.tear_down`

```python
def setup(self) -> None:
def construct(self) -> None:
def tear_down(self) -> None:
```

| Метод | Когда выполняется | RTM вызывает его? | Описание |
| --- | --- | --- | --- |
| `setup()` | перед `construct()` | да | без параметров, без возвращаемого значения. Здесь размещайте подготовку общих объектов (квадраты, графики, настройка камеры); он же инициализирует подклассы, такие как `MovingCameraScene` и `ZoomedScene` |
| `construct()` | после `setup()` | да | без параметров, без возвращаемого значения. Здесь находится весь ваш анимационный код: добавляйте объекты на экран через `add(...)`, запускайте анимации через `win.play(...)`, убирайте их через `remove(...)` |
| `tear_down()` | при завершении сцены | да | без параметров, без возвращаемого значения. manim вызывает его в конце `Scene.render()`; RTM вызывает его из жизненного цикла записи (`scene_lifecycle` в `real_time_manim/record.py`) внутри try/finally, гарантируя выполнение **один раз** как при нормальном завершении, так и при исключении, и он запускает только ваш хук, не вызывая повторную очистку средства записи файла (это проверено pytest `tests/test_gap_wait_timeline.py`). Также можно разместить завершающую очистку в конце `construct()` (даже после `win.close()`) |

#### Пример: скелет скрипта (setup → construct)

Квадрат, подготовленный в `setup`, рисуется в `construct`, что доказывает: `setup` действительно выполняется первым; вывод в `tear_down` появляется при завершении сцены.

```python
from real_time_manim import Scene, Square, Text, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class LifeDemo(Scene):
    def setup(self):
        self.square = Square(color=BLUE)   #setup выполняется до construct; используйте его для подготовки общих объектов

    def tear_down(self):
        print("tear_down ran")   #(RTM также вызывает это с 2026-10-16: try/finally жизненного цикла записи гарантирует один запуск)

    def construct(self):
        win = MLWindow(960, 540)   #создайте окно RTM
        win.scene = self   #привяжите manim-сцену с именем "self" к окну RTM с именем "win"
        title = Text("setup -> construct", font_size=40, color=YELLOW).to_edge(UP)   #заголовок на экране
        self.add(title)   #добавьте заголовок в сцену
        win.play(Create(self.square), run_time=0.8)   #нарисуйте квадрат, подготовленный в setup()
        win.play(Wait(0.5))   #подождите 0,5 с
        win.close()   #закройте окно RTM
```

«Что делает этот код»: `setup()` создаёт синий квадрат и сохраняет его в `self.square`; `construct()` открывает окно RTM, размещает сверху строку заголовка, затем рисует этот квадрат с помощью `Create` и в конце ждёт 0,5 секунды для завершения.

То, что квадрат можно нарисовать, доказывает, что `setup()` выполняется до `construct()`. `tear_down()` выполняется при завершении сцены и выводит `tear_down ran` в консоль — запустите один раз, чтобы убедиться.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-life.mp4" controls width="560"></video>

> Примечание: `MLWindow(960, 540)` принудительно приводится к 1920×1080 и выводит строку-подсказку; это не ошибка, и менять размер не нужно.
>
> Любую подготовку, общую для нескольких сцен, помещайте в `setup()` — RTM добавил для этого отдельный вызов жизненного цикла, а видоискатель `self.camera.frame` у `MovingCameraScene` создаётся в `setup()`.

### `Scene.render`

```python
def render(self, preview: bool = False) -> bool:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `preview` | `bool` | `False` | при `True` открывает просмотрщик файлов после рендеринга |

Возвращает `bool` (`True` означает, что сцену нужно запустить повторно).

**RTM не проходит через `Scene.render`**: модуль записи (`fast_record_scene` / `record_scene`) напрямую управляет сценой как `setup` → `construct` и берёт запись на себя, поэтому завершающие действия в `render` (вызов `finish` у средства записи файла, «открыть просмотрщик файлов») никогда не выполняются — вместо этого `tear_down` теперь вызывается жизненным циклом записи при завершении (см. предыдущий раздел). Видео не создаётся; чтобы получить вывод, используйте `fast_record_scene(...)` из [Способы записи](../../00-Getting-Started/03-Recording-Methods.md).

### `Scene.camera` / `Scene.time`

```python
@property
def camera(self) -> Camera | OpenGLCamera: ...
@property
def time(self) -> float: ...
```

| Атрибут | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `self.camera` | `Camera \| OpenGLCamera` | экземпляр `camera_class` | напрямую читаемый атрибут: объект камеры текущей сцены. Панорамирование/масштабирование/наклон — это просто изменение её состояния (например, `self.camera.frame`); см. [Camera](../Cameras/01-Camera.md) |
| `self.time` | `float` | накапливается с отрисованными кадрами | **можно использовать**: каждый отрисованный кадр добавляет `dt` этого кадра (семантика совпадает с `add_frame` в manim; неотрисованный кадр ничего не добавляет). Чтобы узнать, «сколько секунд прошло», читайте его напрямую или сами накапливайте `run_time` |

#### Пример: чтение `Scene.time` кадр за кадром

Квадрат движется, и время идёт, а подпись обновляется каждый кадр — прямое доказательство того, что `self.time` накапливается с отрисованными кадрами.

```python
from real_time_manim import Scene, Square, Text, UP, DOWN, RIGHT, linear
from real_time_manim.vulkan_bind import MLWindow, Wait

class TimeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создайте окно RTM
        win.scene = self   #привяжите manim-сцену с именем "self" к окну RTM с именем "win"
        sq = Square(color=GREEN).shift(DOWN)   #квадрат, который движется, доказывая, что время действительно идёт
        label = Text("scene.time = 0.00", font_size=40, color=YELLOW).to_edge(UP)   #подпись, отображающая self.time

        def show_time(m):   #обновляйте "self.time" в подписи каждый кадр
            m.become(Text("scene.time = %.2f" % self.time, font_size=40, color=YELLOW).to_edge(UP))

        label.add_updater(show_time)   #updater на уровне mobject: RTM вызывает его каждый кадр
        self.add(sq, label)   #добавьте квадрат и подпись в сцену
        win.play(sq.animate.shift(RIGHT * 4), run_time=0.8, rate_func=linear)   #квадрат движется вправо с постоянной скоростью
        win.play(Wait(0.4))   #подождите 0,4 с
        win.close()   #закройте окно RTM
```

«Что делает этот код»: он прикрепляет к подписи updater уровня mobject, который каждый кадр обновляет текст значением `self.time`; тем временем квадрат движется вправо с постоянной скоростью в течение 0,8 секунды, поэтому время идёт, а подпись растёт вместе с ним.

`self.time` читает накапливающиеся часы рендерера: каждый кадр, отрисовываемый Timeline, добавляет `dt` одного кадра к `renderer.time` (неотрисованные кадры не учитываются), та же семантика, что у `add_frame` в manim.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-time.mp4" controls width="560"></video>

> Примечание: когда нужно узнать, «какая сейчас секунда», читайте `self.time` напрямую (он накапливается один раз за отрисованный кадр и не продвигается, если кадр не отрисован); чтобы показать его на экране, обновляйте `Text` через updater, как в примере, или используйте `ValueTracker`, чтобы превратить время в видимое значение.
>
> `self.camera` полностью пригоден для использования: это обычный объект камеры, и такие операции, как изменение `frame` или `set(width=...)`, распознаются RTM.

---

См. также: [Отображение содержимого](02-Displaying-Content.md) · [Воспроизведение и ожидание](03-Play-and-Wait.md) · [Быстрый старт](../../00-Getting-Started/02-Quickstart.md) · [Способы записи](../../00-Getting-Started/03-Recording-Methods.md)