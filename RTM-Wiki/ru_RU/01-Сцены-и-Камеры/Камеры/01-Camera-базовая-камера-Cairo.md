# Camera (базовая камера Cairo)

Базовая камера, которая незаметно выполняет работу за каждой сценой: RTM создаёт её для вас из окна, и вам вряд ли когда-либо придётся конструировать её вручную. В повседневном использовании реально доступны только три вещи: цвет фона, проверка `is_in_frame` и порядок отрисовки `use_z_index`.

Остальные параметры конструктора и половина API, связанная с «чтением пикселей / ручным захватом кадров», относятся к пиксельному конвейеру Cairo — RTM рендерит через Vulkan и не имеет для них подключения (отмечено ниже).

## Параметры

### class Camera (параметры конструктора)

```python
def __init__(self, background_image: str | None = None, frame_center: Point3D = ORIGIN, image_mode: str = "RGBA", n_channels: int = 4, pixel_array_dtype: str = "uint8", cairo_line_width_multiple: float = 0.01, use_z_index: bool = True, background: PixelArray | None = None, pixel_height: int | None = None, pixel_width: int | None = None, frame_height: float | None = None, frame_width: float | None = None, frame_rate: float | None = None, background_color: ParsableManimColor | None = None, background_opacity: float | None = None, **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `background_image` | `str \| None` | `None` | путь к фоновому изображению; **не подключено**: фоновые изображения относятся к пиксельной композиции Cairo, которую векторный рендеринг RTM не распознаёт |
| `frame_center` | `Point3D` | `ORIGIN` | центр изображения; **не рекомендуется менять**: CE сдвигает изображение на него, тогда как изображение RTM остаётся неподвижным в центре (он меняет только центр, используемый проверкой `is_in_frame`), поэтому два движка различаются |
| `image_mode` | `str` | `"RGBA"` | пиксельный режим; **не подключено** (только для пиксельного массива; у RTM нет `pixel_array`) |
| `n_channels` | `int` | `4` | количество пиксельных каналов; **не подключено**, как выше |
| `pixel_array_dtype` | `str` | `"uint8"` | тип данных пиксельного массива; **не подключено**, как выше |
| `cairo_line_width_multiple` | `float` | `0.01` | множитель ширины линии Cairo; **не подключено**: RTM сам растеризует обводки и не использует этот коэффициент |
| `use_z_index` | `bool` | `True` | сортировать ли отрисовку по `z_index`; **принимает** `True`/`False`, действует в обоих движках (изменение атрибута во время выполнения тоже работает, см. пример 3) |
| `background` | `PixelArray \| None` | `None` | начальный пиксельный массив фона; **не подключено**, только для пиксельного массива |
| `pixel_height` | `int \| None` | `None` → берётся из `config` | высота в пикселях, записываемая камерой Cairo; **не определяет вывод RTM**: высота вывода берётся из `MLWindow(w, h)` / `width=`/`height=` рекордера (по умолчанию 1080), поэтому изменение этого значения не меняет картинку |
| `pixel_width` | `int \| None` | `None` → берётся из `config` | ширина в пикселях, записываемая камерой Cairo; аналогично, ширина вывода берётся из `MLWindow(w, h)` (по умолчанию 1920) |
| `frame_height` | `float \| None` | `None` → берётся из `config` | логическая высота кадра (по умолчанию 8.0); **не рекомендуется менять**: координаты следуют кадру из `config`, а параметры конструктора всё равно не доходят до камеры |
| `frame_width` | `float \| None` | `None` → берётся из `config` | логическая ширина кадра (по умолчанию 14.222, обновляется по соотношению пиксельных сторон `MLWindow`); как выше |
| `frame_rate` | `float \| None` | `None` → берётся из `config` | частота кадров, записываемая камерой Cairo; **не определяет вывод RTM**: частота кадров берётся из `MLWindow(..., fps=)` / `fps=` рекордера (по умолчанию 60) |
| `background_color` | `ParsableManimColor \| None` | `None` → `config.background_color` | цвет фона; принимается любой цвет, но параметр конструктора не может быть передан (см. ниже), поэтому свойство — более прямой путь (пример 1) |
| `background_opacity` | `float \| None` | `None` → `config.background_opacity` | непрозрачность фона 0–1; доступна для чтения и записи, но вывод не меняется (пример 1) |
| `**kwargs` | `Any` | — | дополнительные именованные параметры (перечислены в сигнатуре) |

**Возвращает**: ничего (создаёт экземпляр). Каждый параметр со значением `None` автоматически берёт одноимённое значение из `config`.

Почему в этом разделе нет видео: `Scene` хранит только **класс** `camera_class`, а рендерер создаёт камеру вызовом `camera_class()` без аргументов — параметры конструктора просто не могут быть переданы (чтобы передать их, нужно использовать `functools.partial(Camera, ...)` или подкласс, переопределяющий значения по умолчанию).

И ни один из этих параметров не оправдывает усилий:

- параметры пиксельного конвейера, которые RTM вообще не использует;
- два параметра, связанные с фоном, — меняйте свойство напрямую (пример 1);
- `use_z_index` — изменение атрибута во время выполнения работает так же хорошо (пример 3).

### Camera.background_color / Camera.background_opacity (свойства)

```python
def background_color(self) -> ManimColor:
def background_color(self, color: ManimColor) -> None:
def background_opacity(self) -> float:
def background_opacity(self, alpha: float) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `color` | `ManimColor` | — | присваивание сразу перестраивает фон; **принимает** любую строку цвета или константу (`"#1E3A5F"`, `BLUE`, …) |
| `alpha` | `float` | — | 0–1; **доступно для чтения и записи, но выходное изображение не меняется** — видео хранит только RGB, без альфа-канала |

**Возвращает**: геттер возвращает `ManimColor` / `float`; сеттер ничего не возвращает, и присваивание вступает в силу немедленно (не нужно ждать анимации следующего кадра).

#### Пример: background_color / background_opacity

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE).set_fill(BLUE, 0.8)   # синий квадрат для ориентира
        cap = Text("default background", font_size=32, color=YELLOW).to_edge(UP)   # подпись вверху
        self.add(sq, cap)   # добавить квадрат и подпись в сцену
        win.play(FadeIn(sq), run_time=1.0)   # квадрат появляется: в этот момент фон всё ещё чёрный по умолчанию
        win.play(Wait(0.9))   # удерживать 0.9 с
        self.camera.background_color = "#1E3A5F"   # изменить цвет фона: присваивание применяется сразу
        cap.become(Text("background_color = '#1E3A5F'", font_size=32, color=YELLOW).to_edge(UP))   # заменить текст подписи на цвет фона
        win.play(Wait(1.5))   # удерживать 1.5 с, чтобы увидеть тёмно-синий фон
        self.camera.background_opacity = 0.6   # изменить непрозрачность фона: доступно для чтения и записи
        info = Text("background_opacity = 0.6 (video unchanged)", font_size=26, color=WHITE).next_to(cap, DOWN)   # прочитать непрозрачность обратно: на выходе непрозрачный MP4
        self.add(info)   # добавить показание в сцену
        win.play(Wait(1.6))   # удерживать 1.6 с: изображение не становится прозрачным
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала он размещает синий квадрат; в этот момент фон всё ещё чёрный по умолчанию в manim.

Затем одна строка `self.camera.background_color = "#1E3A5F"` переключает фон на тёмно-синий — не нужно проигрывать никакую анимацию; изображение меняется в момент присваивания, и в видео хорошо видно, как фон скачком меняет цвет.

Затем он записывает `background_opacity = 0.6` и выводит текущее значение на экран: значение можно читать и записывать, но вывод — непрозрачный MP4 (только RGB), поэтому изображение во второй половине не меняется.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-background.mp4" controls width="560"></video>

> Примечание:
>
> - цвет фона можно менять в любой момент, и он применяется сразу, поэтому «переход со сменой цвета» не требует дополнительной анимации.
> - `background_opacity` — это просто число, записанное на камере, и при экспорте видео оно отбрасывается — для полупрозрачного эффекта задайте `fill_opacity` у самого mobject и не ждите, что фон станет прозрачным.
> - `MLWindow(w, h)` выводит ровно запрошенный размер; допустимая, но непроверенная комбинация печатает одну строку-подсказку, а размер за пределами допустимого вызывает `OutputFormatError`.

### Camera.is_in_frame(mobject)

```python
def is_in_frame(self, mobject: Mobject) -> bool:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | объект для проверки; **принимает** любой mobject (его дочерние элементы отдельно не учитываются) |

**Возвращает**: `bool`. Чисто математическая проверка относительно границ видоискателя: если объект целиком за экраном, возвращается `False`, а **даже крошечная видимая часть считается `True`** (в RTM видоискатель следует за текущим кадром: по умолчанию 1920×1080 соответствует 14.222×8, `config.frame_width` меняется вместе с соотношением сторон `MLWindow(w, h)`, центр `ORIGIN`; в `MovingCamera` он вычисляется из её `frame`).

#### Пример: is_in_frame

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IsInFrameDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        near = Square(color=BLUE).set_fill(BLUE, 0.8)   # квадрат в середине экрана: внутри видоискателя
        far = Circle(radius=0.8, color=RED).shift(RIGHT * 10)   # далёкий круг: вне видоискателя
        cap = Text("camera.is_in_frame(mobject) -> bool", font_size=30, color=YELLOW).to_edge(UP)   # подпись вверху
        info = Text("square=%s  circle=%s" % (self.camera.is_in_frame(near), self.camera.is_in_frame(far)),
                    font_size=28, color=WHITE).next_to(cap, DOWN)   # первый набор показаний: квадрат True, круг False
        self.add(near, far, cap, info)   # добавить четыре объекта в сцену
        win.play(FadeIn(near), run_time=1.0)   # квадрат появляется
        win.play(Wait(1.0))   # удерживать 1.0 с
        win.play(near.animate.shift(RIGHT * 8.5), run_time=1.5)   # вытолкнуть квадрат за пределы видоискателя
        info.become(Text("after move: square=%s" % self.camera.is_in_frame(near),
                    font_size=28, color=WHITE).next_to(cap, DOWN))   # второй набор показаний: квадрат становится False
        win.play(Wait(1.6))   # удерживать 1.6 с и завершить
        win.close()   # закрыть окно RTM
```

Что делает этот код: он размещает квадрат в середине экрана и круг далеко справа (настолько далеко, что он полностью невидим) и сначала выводит на экран набор результатов `is_in_frame` — квадрат `True`, круг `False`; затем сдвигает квадрат за пределы изображения и после анимации проверяет снова, и показание меняется на `False`.

Вся проверка — это чисто геометрическое вычисление, не затрагивающее рендеринг, поэтому вызов в любой момент возвращает результат мгновенно; её часто используют для логики вроде «переключить план, когда объект покидает кадр».

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-is_in_frame.mp4" controls width="560"></video>

> Примечание:
>
> - критерий — «пересекается ли объект с видоискателем», и объект, наполовину ушедший за экран, всё ещё возвращает `True`; круг, размещённый на `RIGHT * 10` и добавленный в сцену, полностью невидим, и это как раз эффект `False` — не нужно угадывать, есть ли что-то на экране, просто спросите об этом.
> - у обычной `Camera` видоискатель следует за текущим кадром (по умолчанию 14.222×8, обновляется по соотношению сторон `MLWindow`); `frame_center` сдвигает и центр проверки (но изображение не сдвинется, см. таблицу выше), поэтому если не уверены, не трогайте `frame_center`.

### Camera.use_z_index

**Что делает**: указывает, сортировать ли отрисовку по `z_index`. Атрибут доступен для чтения и записи (`True`/`False`), а изменение вступает в силу на следующем кадре.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `use_z_index` | `bool` | `True` | **принимает** `True` (сортировка по `z_index`, больший `z_index` рисуется сверху) / `False` (отрисовка в порядке добавления, более поздние добавления сверху) |

**Возвращает**: ничего (обычное присваивание атрибута).

#### Пример: use_z_index

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UseZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        a = Square(color=BLUE).set_fill(BLUE, 0.9).shift(LEFT * 0.4)   # синий квадрат: добавлен в сцену первым
        a.z_index = 1   # высокий z-порядок: рисуется сверху, когда use_z_index=True
        b = Square(color=RED).set_fill(RED, 0.9).shift(RIGHT * 0.4)   # красный квадрат: добавлен в сцену позже
        b.z_index = 0   # низкий z-порядок: рисуется сверху только при отрисовке строго в порядке добавления
        cap = Text("use_z_index=True", font_size=32, color=YELLOW).to_edge(UP)   # подпись вверху
        self.add(a, b, cap)   # добавить a, затем b в сцену
        win.play(Wait(1.7))   # удерживать 1.7 с: синий сверху (отрисовка сортируется по z_index)
        self.camera.use_z_index = False   # отключить z-порядок: переключиться на отрисовку в порядке добавления
        cap.become(Text("use_z_index=False", font_size=32, color=YELLOW).to_edge(UP))   # соответственно заменить текст подписи
        win.play(Wait(1.7))   # удерживать 1.7 с: красный сверху (более поздние добавления рисуются сверху)
        win.close()   # закрыть окно RTM
```

Что делает этот код: два полупрозрачных квадрата, наложенных со смещением; синий добавлен первым, но имеет `z_index=1`, красный добавлен позже, но имеет `z_index=0`.

В первой половине при `use_z_index=True` (по умолчанию) отрисовка сортируется по `z_index`, и в области перекрытия синий лежит поверх красного; посередине одна строка `self.camera.use_z_index = False` отключает z-порядок и сразу переключает на отрисовку в порядке добавления, меняя перекрытие на красный поверх синего.

Та же пара объектов в том же положении; изменение одного этого булева значения полностью меняет порядок наложения.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-use_z_index.mp4" controls width="560"></video>

> Примечание: это атрибут времени выполнения, и камеру не нужно пересоздавать — параметры конструктора не могут попасть в `Camera` (см. начало этой страницы), поэтому просто напишите `self.camera.use_z_index = False`.
>
> Кроме того, когда у двух объектов одинаковый `z_index`, оба режима выглядят совершенно одинаково (оба следуют порядку добавления), поэтому чтобы увидеть разницу, нужно задать объектам разные значения `z_index`, как в примере.

### Чтение пикселей и ручной захват (capture_mobjects / capture_mobject / get_image / set_background_from_func)

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
def capture_mobject(self, mobject: Mobject, **kwargs: Any) -> None:
def get_image(self, pixel_array: PixelArray | list | tuple | None = None) -> Image.Image:
def set_background_from_func(self, coords_to_colors_func: Callable[[np.ndarray], np.ndarray]) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | `capture_mobjects`: объекты для захвата |
| `mobject` | `Mobject` | — | `capture_mobject`: объект для захвата |
| `**kwargs` | `Any` | — | передаются в `get_mobjects_to_display`, например `excluded_mobjects=[...]` |
| `pixel_array` | `PixelArray \| list \| tuple \| None` | `None` | `get_image`: если `None`, берётся текущий кадр |
| `coords_to_colors_func` | `Callable[[np.ndarray], np.ndarray]` | — | `set_background_from_func`: принимает пару координат (x,y) и возвращает массив из 4 элементов RGBA типа float |

**Возвращает**: `capture_mobjects` / `capture_mobject` / `set_background_from_func` ничего не возвращают; `get_image` возвращает `PIL.Image.Image`.

**Без видео**: эти четыре метода — API пиксельного конвейера Cairo: они рисуют изображение в `camera.pixel_array` и читают его обратно. RTM использует векторный рендеринг Vulkan и после отрисовки идёт сразу в окно/кодировщик, поэтому читаемого пиксельного массива вообще нет, и эти вызовы не могут получить изображение текущего кадра.

Чтобы «захватить кадр», используйте `fast_record_scene`, чтобы получить клип, а затем извлеките кадр с помощью ffmpeg.

**Ещё одно уточнение**: `background_image` **камеры** (параметр конструктора) не подключён в RTM (см. таблицу параметров в начале этой страницы); здесь имеется в виду `Mobject.color_using_background_image` для **mobject** — RTM берёт только средний цвет этого изображения как цвет обводки объекта (`real_time_manim/background_color.py:1-40`), что не имеет отношения к «захвату кадра как фона» и тоже не является методом захвата кадра.

---

См. также: [MovingCamera](02-MovingCamera-подвижная-камера.md), [ThreeDCamera](03-ThreeDCamera-3D-камера.md), [MovingCameraScene](../Специальные-сцены/01-MovingCameraScene-панорамирование-и-масштабирование-камеры.md), [Основы Scene](../Сцены/01-Основы-сцены.md)
