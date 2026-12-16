# Изображения и SVG

Входные классы для помещения растровых фотографий и векторных SVG-файлов в сцену. По одному примеру на класс, и каждый пример меняет каждый из **заполняемых параметров** этого класса один раз (`ImageMobjectFromCamera` и `VMobjectFromSVGPath` раньше были «не снимались отдельно», а теперь добавлены).

> **Три простые ловушки (все проверены в примерах, одинаково на обоих движках)**
> 1. Имя класса — **`ImageMobject`** (со строчной `m`), а не `ImageMObject` из старых документаций; `real_time_manim` экспортирует `ImageMobject`, `ImageMobjectFromCamera`, `SVGMobject`, `VMobjectFromSVGPath` и `Camera` на верхнем уровне; `AbstractImageMobject` **не** находится на верхнем уровне, и его нужно импортировать из `manim.mobject.types.image_mobject` (обычно вы не создаёте его напрямую).
> 2. `SVGMobject(..., svg_default={...})` — это **вся** таблица стилей по умолчанию: каждый ключ должен присутствовать (`color` / `fill_color` / `fill_opacity` / `stroke_color` / `stroke_opacity` / `stroke_width` / `opacity`), а если какой-то ключ отсутствует, возникает `KeyError: 'color'`.
> 3. `VMobjectFromSVGPath(path_obj, ...)` ожидает **уже разобранный `svgelements.Path`** (`se.Path("M 0 0 L 2 0 L 2 2 Z")`); передача строки `d` напрямую вызывает `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` — `str`, указанный в старой таблице на странице, неверен.

## Параметры

### `ImageMobject`

```python
def __init__(self, filename_or_array: StrPath | np.ndarray, scale_to_resolution: int = 1080, invert: bool = False, image_mode: str = "RGBA", **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `filename_or_array` | `str \| Path \| np.ndarray` | обязательный | путь к изображению (png/jpg…) или массив пикселей; в примере используется `../../en_US/04-Shapes-and-Text/assets/demo_photo.png` |
| `scale_to_resolution` | `int` | `1080` | целевая высота разрешения, к которой масштабируется изображение; установите `120` с `NEAREST`, и оно заметно пикселизуется |
| `invert` | `bool` | `False` | инверсия цветов (обычно для сканов/изображений с тёмным фоном) |
| `image_mode` | `str` | `'RGBA'` | режим пикселей (`'RGBA'` с альфа-каналом, `'RGB'` без него) |

Методы: `set_opacity(alpha)`, `get_pixel_array()` (возвращает массив `uint8` формы `(H, W, 4)`), `set_resampling_algorithm(algorithm)`.

#### Пример: по умолчанию / низкое разрешение + NEAREST / `invert` / `set_opacity` + `image_mode` / чтение массива пикселей

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("15-ImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок
        photo = os.path.join(ASSETS, "demo_photo.png")   # параметр "filename_or_array": путь к изображению

        # —— по умолчанию: scale_to_resolution=1080 ——
        a = ImageMobject(photo).scale_to_fit_width(3.6).move_to([-4.4, 0.9, 0])
        cap = Text("default", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.3)
        win.play(FadeIn(a), FadeIn(cap), run_time=1.0)

        # —— scale_to_resolution уменьшен + ресемплинг NEAREST: пикселизация ——
        b = ImageMobject(photo, scale_to_resolution=120)   # параметр "scale_to_resolution"
        b.set_resampling_algorithm(Image.Resampling.NEAREST)   # метод "set_resampling_algorithm"
        b.scale_to_fit_width(3.6).move_to([0, 0.9, 0])
        cap2 = Text("scale_to_resolution=120 + NEAREST", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.3)
        win.play(FadeIn(b), FadeIn(cap2), run_time=1.0)

        # —— invert=True: инвертировать цвета ——
        c = ImageMobject(photo, invert=True).scale_to_fit_width(3.6).move_to([4.4, 0.9, 0])   # the "invert" parameter
        cap3 = Text("invert=True", font_size=18, color=GREY_B).next_to(c, DOWN, buff=0.3)
        win.play(FadeIn(c), FadeIn(cap3), run_time=1.0)

        # —— set_opacity + image_mode: наложить полупрозрачно на другое изображение ——
        d = ImageMobject(photo, image_mode="RGB").scale_to_fit_width(3.0).move_to([-1.4, -1.9, 0])   # the "image_mode" parameter
        e = ImageMobject(photo).scale_to_fit_width(3.0).move_to([-0.2, -1.9, 0])   # the one underneath
        d.set_opacity(0.5)   # метод "set_opacity(alpha)"
        cap4 = Text("set_opacity(0.5)  image_mode='RGB'", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.3)
        win.play(FadeIn(e), FadeIn(d), FadeIn(cap4), run_time=1.2)

        # —— get_pixel_array: вывести форму массива пикселей как показание ——
        arr = d.get_pixel_array()   # метод "get_pixel_array()"
        cap5 = Text("pixel_array %s %s" % (arr.shape, arr.dtype),
                    font_size=18, color=GREY_B).next_to(e, DOWN, buff=1.0)
        win.play(FadeIn(cap5), run_time=0.9)
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 2: ImageMobjectFromCamera —— использование изображения с камеры как картинки
```

Что делает этот код: один и тот же файл отрисовывается пять раз.

- Первый использует значение по умолчанию (`scale_to_resolution=1080`).
- Второй сжимает разрешение до 120 и переключает алгоритм ресемплинга на `NEAREST`, из-за чего при увеличении картинка выглядит как мозаика.
- Третий — `invert=True`, инвертирующий все цвета.
- Четвёртый — `image_mode='RGB'` с `set_opacity(0.5)`, полупрозрачно наложенный на другую копию того же изображения, так что видно просвечивающее нижнее.
- Наконец, форма и dtype массива `get_pixel_array()` выводятся как показания.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-image.mp4" controls width="560"></video>

> Примечание: `scale_to_resolution` определяет, «насколько сильно уменьшаются пиксели при загрузке», а то, насколько крупным изображение выглядит на экране, определяется через `.scale()`/`.set(height=…)`; мозаика видна только когда оба значения малы, поэтому в примере намеренно уменьшены оба направления.

### `ImageMobjectFromCamera`

```python
def __init__(self, camera: MovingCamera, default_display_frame_config: dict | None = None, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `camera` | `Camera` | обязательный | исходная камера; в сцене это `self.camera`, и сначала нужно вызвать `capture_mobject(...)`, чтобы захватить изображение в `pixel_array`, иначе содержимого не будет |
| `default_display_frame_config` | `dict \| None` | `{"stroke_width": 3, "stroke_color": WHITE, "buff": 0}` | стиль внешней рамки по умолчанию; в примере задаётся толстая жёлтая рамка `{"stroke_width": 6, "stroke_color": YELLOW, "buff": 0}` |

Методы: `add_display_frame(**kwargs)` (добавить/изменить внешнюю рамку после создания; kwargs переопределяют `default_display_frame_config`), `get_pixel_array()`.

#### Пример: `capture_mobject` + рамка из конструктора + `add_display_frame`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageFromCameraDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("15-ImageMobjectFromCamera", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— сначала разместить несколько объектов в сцене, затем "сфотографировать" их камерой ——
        sq = Square(side_length=1.5, color=BLUE).move_to([-2.4, 1.4, 0])
        tri = Triangle(color=GREEN).scale(0.9).move_to([0.4, 1.4, 0])
        dot = Dot([2.6, 1.4, 0], color=ORANGE, radius=0.35)
        win.play(Create(sq), Create(tri), FadeIn(dot), run_time=1.0)
        self.camera.capture_mobject(VGroup(sq, tri, dot))   # отрисовать эти три объекта в массив пикселей камеры

        # —— default_display_frame_config: задать стиль рамки при создании ——
        img = ImageMobjectFromCamera(self.camera,
                                     default_display_frame_config={"stroke_width": 6, "stroke_color": YELLOW, "buff": 0})   # параметры "camera / default_display_frame_config"
        img.set(height=2.4).move_to([-3.6, -1.3, 0])
        win.play(FadeIn(img), run_time=1.3)   # рамка — толстая жёлтая

        # —— add_display_frame: добавить рамку после создания (можно переопределить стиль) ——
        img2 = ImageMobjectFromCamera(self.camera)   # параметр "camera"
        img2.set(height=2.4).move_to([0.8, -1.3, 0])
        img2.add_display_frame(stroke_color=TEAL, buff=0.1)   # метод "add_display_frame(**kwargs)"
        win.play(FadeIn(img2), run_time=1.3)
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 3: AbstractImageMobject —— три метода массива пикселей ===
```

Что делает этот код: сначала он размещает в сцене три объекта (квадрат, треугольник, точку) и с помощью `self.camera.capture_mobject(...)` «фотографирует» их в камеру. Затем одно и то же изображение с камеры превращается в два объекта-изображения — левому при создании задаётся толстая жёлтая рамка (`default_display_frame_config`), а правый использует рамку по умолчанию, после чего `add_display_frame(stroke_color=TEAL, buff=0.1)` меняет её на бирюзовую.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-imagefromcamera.mp4" controls width="560"></video>

> Примечание: он берёт `pixel_array` камеры в этот **момент**, поэтому порядок такой: «разместить объекты → `capture_mobject` → затем создать объект-изображение»; последующее изменение сцены не записывается обратно в эту картинку (это статический снимок).

### `AbstractImageMobject`

```python
def __init__(self, scale_to_resolution: int, pixel_array_dtype: str = "uint8", resampling_algorithm: Resampling = Resampling.BICUBIC, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `scale_to_resolution` | `int` | обязательный | целевая высота разрешения (конкретный класс `ImageMobject` подставляет `1080` за вас) |
| `pixel_array_dtype` | `str` | `'uint8'` | тип массива пикселей; в примере указано `"uint8"`, и он выводится как показание |
| `resampling_algorithm` | `Resampling` | `BICUBIC` | алгоритм ресемплинга, используемый при масштабировании; в примере сравниваются `Image.Resampling.BICUBIC` и `NEAREST` |

**Не создавайте его напрямую** (это абстрактный базовый класс, и он также не экспортируется на верхнем уровне): когда вам важны массив пикселей и ресемплинг, используйте его методы — `get_pixel_array()`, `set_resampling_algorithm(...)`, `set_color(...)`.

#### Пример: `NEAREST` + `set_color` + сравнение с `BICUBIC`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AbstractImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("15-AbstractImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок
        photo = os.path.join(ASSETS, "demo_photo.png")

        # —— абстрактный базовый класс не создаётся напрямую: возьмите конкретный экземпляр и используйте его методы ——
        img = ImageMobject(photo, scale_to_resolution=200, pixel_array_dtype="uint8")   # параметры "scale_to_resolution / pixel_array_dtype"
        img.set_resampling_algorithm(Image.Resampling.NEAREST)   # метод "set_resampling_algorithm"
        img.scale_to_fit_width(4.6).move_to([-3.4, 0.4, 0])   #fit to width: native width is pixels/100; scale(1.3) floods the screen
        arr = img.get_pixel_array()   # метод "get_pixel_array()"
        cap = Text("dtype=%s shape=%s" % (arr.dtype, arr.shape),
                   font_size=18, color=GREY_B).next_to(img, DOWN, buff=0.35)
        win.play(FadeIn(img), FadeIn(cap), run_time=1.2)

        # —— set_color: тонировать всё изображение ——
        img.set_color(RED)   # метод "set_color(color)"
        cap2 = Text("set_color(RED)", font_size=18, color=GREY_B).next_to(cap, DOWN, buff=0.2)
        win.play(FadeIn(cap2), run_time=0.9)

        # —— то же изображение с другим алгоритмом ресемплинга (BICUBIC): более гладкие края ——
        img2 = ImageMobject(photo, scale_to_resolution=200, resampling_algorithm=Image.Resampling.BICUBIC)   # параметр "resampling_algorithm"
        img2.set(height=img.height).move_to([2.6, 0.4, 0])
        cap3 = Text("resampling=BICUBIC", font_size=18, color=GREY_B).next_to(img2, DOWN, buff=0.35)
        win.play(FadeIn(img2), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 4: SVGMobject —— векторные файлы ===============================
```

Что делает этот код: он использует экземпляр `ImageMobject`, чтобы продемонстрировать интерфейс базового класса.

- Сначала задаются `scale_to_resolution=200` и `pixel_array_dtype="uint8"` с ресемплингом `NEAREST`, после чего dtype/форма `get_pixel_array()` считываются один раз и выводятся ниже.
- Затем `set_color(RED)` тонирует всё изображение.
- Справа размещено то же изображение, но с `resampling_algorithm=BICUBIC`, и его края глаже, чем у левого.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-abstractimage.mp4" controls width="560"></video>

> Примечание: `set_color()` «накладывает слой цвета» на всё изображение (умножением), а не заменяет палитру; для появления/исчезновения естественнее использовать `set_opacity()`.

### `SVGMobject`

```python
def __init__(self, file_name: str | Path | None = None, should_center: bool = True, height: float | None = 2, width: float | None = None, color: ManimColor | None = None, opacity: float | None = None, fill_color: ManimColor | None = None, fill_opacity: float | None = None, stroke_color: ManimColor | None = None, stroke_opacity: float | None = None, stroke_width: float | None = None, svg_default: dict | None = None, path_string_config: dict | None = None, use_svg_cache: bool = True, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `file_name` | `str \| Path \| None` | `None` | путь к SVG-файлу (в примере используется `../../en_US/04-Shapes-and-Text/assets/demo_icon.svg`) |
| `should_center` | `bool` | `True` | перемещать ли фигуру в начало координат и центрировать; `False` сохраняет начало координат файла |
| `height` | `float \| None` | `2` | высота после загрузки (в примере используются `1.1`, `1.5`) |
| `width` | `float \| None` | `None` | масштабировать по ширине (выберите одно из `height` и `width`; в примере используется `2.2`) |
| `color` | `ManimColor \| None` | `None` | единый цвет для всего (меняются и заливка, и обводка); в примере используется `WHITE` |
| `opacity` | `float \| None` | `None` | общая непрозрачность; в примере используется `0.6` |
| `fill_color` | `ManimColor \| None` | `None` | цвет заливки; в примере используется `TEAL` |
| `fill_opacity` | `float \| None` | `None` | непрозрачность заливки; в примере используется `0.8` |
| `stroke_color` | `ManimColor \| None` | `None` | цвет обводки; в примере используется `ORANGE` |
| `stroke_opacity` | `float \| None` | `None` | непрозрачность обводки; в примере используется `1.0` |
| `stroke_width` | `float \| None` | `None` | ширина обводки; в примере используется `8` |
| `svg_default` | `dict \| None` | `None` | **вся** таблица стилей по умолчанию (каждый ключ должен присутствовать, иначе `KeyError: 'color'`); обычно проще использовать параметры `fill_*`/`stroke_*` выше |
| `path_string_config` | `dict \| None` | `None` | конфигурация, передаваемая в разбор каждого пути (например, `{"long_lines": True}`) |
| `use_svg_cache` | `bool` | `True` | повторно использовать кэш разбора для того же файла; отключите его при сравнении рисунков |

Возвращает `SVGMobject` (его подчинённые объекты — отдельные пути, каждый из которых можно перекрашивать/анимировать); сам `Text` является его подклассом.

#### Пример: по умолчанию / `height` + `color` / `width` / `should_center` / набор заливки и обводки / `svg_default` / перекраска путей по отдельности

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("15-SVGMobject", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок
        icon_path = os.path.join(ASSETS, "demo_icon.svg")   # параметр "file_name"

        # —— по умолчанию: height=2, should_center=True ——
        i1 = SVGMobject(icon_path).move_to([-5.4, 0.9, 0])
        win.play(FadeIn(i1), FadeIn(Text("default", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.2)), run_time=1.0)

        # —— height / color: просто изменить высоту и унифицировать цвет ——
        i2 = SVGMobject(icon_path, height=1.1, color=WHITE).move_to([-2.8, 0.9, 0])   # параметры "height / color"
        win.play(FadeIn(i2), FadeIn(Text("height=1.1 color=WHITE", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.2)), run_time=1.0)

        # —— width: масштабировать по ширине (выберите одно из height и width) ——
        i3 = SVGMobject(icon_path, width=2.2).move_to([0.2, 0.9, 0])   # параметр "width"
        win.play(FadeIn(i3), FadeIn(Text("width=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.2)), run_time=1.0)

        # —— should_center=False: больше не центрируется (начало координат остаётся в начале координат файла) ——
        i4 = SVGMobject(icon_path, height=1.1, should_center=False).move_to([2.6, 0.9, 0])   # параметр "should_center"
        win.play(FadeIn(i4), FadeIn(Text("should_center=False", font_size=18, color=GREY_B).next_to(i4, DOWN, buff=0.2)), run_time=1.0)

        # —— набор заливки/обводки + непрозрачность ——
        i5 = SVGMobject(icon_path, height=1.5, opacity=0.6, fill_color=TEAL, fill_opacity=0.8,
                        stroke_color=ORANGE, stroke_opacity=1.0, stroke_width=8,
                        use_svg_cache=False).move_to([-4.6, -2.0, 0])   # параметры "opacity / fill_* / stroke_* / use_svg_cache"
        win.play(FadeIn(i5), FadeIn(Text("fill/stroke set", font_size=18, color=GREY_B).next_to(i5, DOWN, buff=0.2)), run_time=0.6)

        # —— svg_default / path_string_config: переопределить стили по умолчанию внутри файла ——
        # svg_default — это **вся** таблица стилей по умолчанию (каждый ключ должен присутствовать; если одного нет — KeyError)
        i6 = SVGMobject(icon_path, height=1.5,
                        svg_default={"color": None, "fill_color": RED, "fill_opacity": 1.0,
                                     "stroke_color": YELLOW, "stroke_opacity": 1.0,
                                     "stroke_width": 6, "opacity": None},
                        path_string_config={"long_lines": True}).move_to([-1.4, -2.0, 0])   # параметры "svg_default / path_string_config"
        win.play(FadeIn(i6), FadeIn(Text("svg_default={full style table}", font_size=18, color=GREY_B).next_to(i6, DOWN, buff=0.2)), run_time=0.6)

        # —— подчинённые объекты — это отдельные пути: их можно перекрашивать по одному ——
        i7 = SVGMobject(icon_path, height=1.5).move_to([2.2, -2.0, 0])
        i7[0].set_color(PURPLE)   # первый путь (звезда)
        i7[1].set_color(GREEN)   # второй путь (круг)
        win.play(FadeIn(i7), FadeIn(Text("i7[0] / i7[1] recoloured", font_size=18, color=GREY_B).next_to(i7, DOWN, buff=0.2)), run_time=0.6)
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM


# ===== Пример 5: VMobjectFromSVGPath —— данные пути под рукой =================
```

Что делает этот код: семь вариантов одной и той же иконки.

- По умолчанию: высота 2, по центру.
- `height=1.1` плюс `color=WHITE`.
- `width=2.2`.
- `should_center=False`: видно, что фигура не возвращается в начало координат.
- `opacity` + `fill_color/fill_opacity` + `stroke_color/stroke_opacity/stroke_width` заданы вместе, при `use_svg_cache=False`.
- `svg_default` получает целую таблицу стилей (красная заливка, жёлтая обводка) вместе с `path_string_config`.
- Наконец, `i7[0]` (звезда) и `i7[1]` (круг) окрашиваются в фиолетовый и зелёный, что доказывает, что подчинённые объекты — это отдельные пути.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svg.mp4" controls width="560"></video>

> Примечание: `color` переопределяет и заливку, и обводку, поэтому если вы хотите разные цвета заливки и обводки, не используйте `color`, используйте `fill_color` + `stroke_color`; как только задан `svg_default`, он **заменяет** весь набор стилей по умолчанию (а не объединяется с ним), поэтому в примере записаны все семь ключей.

### `VMobjectFromSVGPath`

```python
def __init__(self, path_obj: svgelements.Path, long_lines: bool = False, should_subdivide_sharp_curves: bool = False, should_remove_null_curves: bool = False, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `path_obj` | `svgelements.Path` | обязательный | **уже разобранный** объект пути: `se.Path("M 0 0 L 2 0 L 2 2 Z")`; передача `str` вызывает `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` |
| `long_lines` | `bool` | `False` | как разбиваются длинные прямые сегменты (в примере сравнивается `True`) |
| `should_subdivide_sharp_curves` | `bool` | `False` | разбивать в острых углах (в примере используется `True`) |
| `should_remove_null_curves` | `bool` | `False` | удалять сегменты нулевой длины (в примере используется `True`; в путь намеренно добавлены две совпадающие точки) |

Каждый глиф-лист `Text` / `MathTex` является объектом этого типа (так что на самом деле он постоянно отрисовывается); создавать его вручную нужно только тогда, когда «у вас на руках есть только данные `d` и нет SVG-файла».

#### Пример: треугольник / `long_lines` / три переключателя / `d`, скопированный из SVG-файла

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        title = Text("15-VMobjectFromSVGPath", font_size=30, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.9)   # написать заголовок

        # —— path_obj должен быть уже разобранным svgelements.Path (передача строки напрямую вызывает ошибку) ——
        tri = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 Z"), color=TEAL).move_to([-4.4, 1.0, 0])   # параметр "path_obj"
        win.play(Create(tri), FadeIn(Text("se.Path(\"M 0 0 L 2 0 L 2 2 Z\")", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.25)), run_time=1.2)

        # —— long_lines: как разбиваются длинные прямые сегменты ——
        curve = VMobjectFromSVGPath(se.Path("M 0 0 C 1 0 2 1 2 2 L 5 2 Z"),
                                    long_lines=True, color=GOLD).move_to([-0.9, 1.0, 0])   # параметр "long_lines"
        win.play(Create(curve), FadeIn(Text("long_lines=True", font_size=18, color=GREY_B).next_to(curve, DOWN, buff=0.25)), run_time=1.2)

        # —— should_subdivide_sharp_curves: разбивать в острых углах ——
        sharp = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 L 0 2 Z"),
                                    should_subdivide_sharp_curves=True, color=ORANGE).move_to([2.8, 1.0, 0])   # параметр "should_subdivide_sharp_curves"
        win.play(Create(sharp), FadeIn(Text("should_subdivide_sharp_curves=True", font_size=18, color=GREY_B).next_to(sharp, DOWN, buff=0.25)), run_time=1.2)

        # —— should_remove_null_curves: удалять сегменты нулевой длины ——
        nulls = VMobjectFromSVGPath(se.Path("M 0 0 L 0 0 L 2 0 L 2 0 L 2 2 Z"),
                                    should_remove_null_curves=True, color=PURPLE).move_to([-3.0, -2.0, 0])   # параметр "should_remove_null_curves"
        win.play(Create(nulls), FadeIn(Text("should_remove_null_curves=True", font_size=18, color=GREY_B).next_to(nulls, DOWN, buff=0.25)), run_time=1.2)

        # —— d, скопированный из SVG-файла, можно использовать так же ——
        star = VMobjectFromSVGPath(se.Path("M 60 8 L 74 45 L 114 45 L 82 68 L 94 106 L 60 82 L 26 106 L 38 68 L 6 45 L 46 45 Z"),
                                   color=YELLOW).scale(0.02).move_to([1.2, -2.0, 0])
        win.play(Create(star), FadeIn(Text("d copied from demo_icon.svg", font_size=18, color=GREY_B).next_to(star, DOWN, buff=0.25)), run_time=0.6)
        win.play(Wait(1.6))   # задержать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: четыре строки `d` передаются в `se.Path(...)` для разбора, а затем — в `VMobjectFromSVGPath`.

- Треугольник: самое базовое использование.
- Путь с кривой: в паре с `long_lines=True`.
- Квадрат: в паре с `should_subdivide_sharp_curves=True`.
- Путь с повторяющимися точками: в паре с `should_remove_null_curves=True`.

Наконец, `d` звезды копируется из `demo_icon.svg` и рисуется так же.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svgpath.mp4" controls width="560"></video>

> Примечание: комментарии к трём переключателям `long_lines` / `should_subdivide_sharp_curves` / `should_remove_null_curves` говорят «эффективно только под рендерером OpenGL» — на не-OpenGL путях их передача **не** вызывает ошибку, форма просто не меняется, и в примере они все отрисовываются для удобного сравнения.

---

См. также: [Text](08-Text.md) · [Фигурные скобки](16-Аннотации-фигурными-скобками.md) · [Контейнеры и группировка](06-Контейнеры-VGroup-и-группировка.md)
