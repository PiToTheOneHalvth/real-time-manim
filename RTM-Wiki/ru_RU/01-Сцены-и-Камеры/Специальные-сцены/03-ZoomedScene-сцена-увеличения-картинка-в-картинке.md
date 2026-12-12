# ZoomedScene (сцена увеличения «картинка в картинке»)

Сцена увеличения «картинка в картинке»: подкласс `MovingCameraScene` со встроенной «камерой увеличения» (`self.zoomed_camera`, сама по себе `MovingCamera`) и небольшим окном, показывающим увеличенный результат (`self.zoomed_display`); `setup()` автоматически создаёт оба объекта.

Как только увеличение включено, небольшое окно продолжает показывать то, что захватывает камера увеличения, — поместите кадр вида над небольшой целью, и эта цель вырастет в окне. При тестировании RTM вся цепочка «картинка в картинке» работает (включая входную анимацию при `animate=True` и ручную последовательность).

## Параметры

### class ZoomedScene

```python
def __init__(self, camera_class: type[Camera] = MultiCamera, zoomed_display_height: float = 3, zoomed_display_width: float = 3, zoomed_display_center: Point3DLike | None = None, zoomed_display_corner: Vector3D = UP + RIGHT, zoomed_display_corner_buff: float = DEFAULT_MOBJECT_TO_EDGE_BUFFER, zoomed_camera_config: dict[str, Any] = {"default_frame_stroke_width": 2, "background_opacity": 1}, zoomed_camera_image_mobject_config: dict[str, Any] = {}, zoomed_camera_frame_starting_position: Point3DLike = ORIGIN, zoom_factor: float = 0.15, image_frame_stroke_width: float = 3, zoom_activated: bool = False, **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MultiCamera` | класс основной камеры. **Не рекомендуется** менять: регистрация небольшого окна в основной камере опирается на `add_image_mobject_from_camera` из `MultiCamera` |
| `zoomed_display_height` | `float` | `3` | высота окна увеличения (экранное пространство, без пропорциональной связи с основным кадром); **принимает** любое положительное число |
| `zoomed_display_width` | `float` | `3` | ширина окна увеличения; **принимает** любое положительное число, в примере 2 используется `4` |
| `zoomed_display_center` | `Point3DLike \| None` | `None` | координата центра небольшого окна; при `None` (по умолчанию) оно позиционируется по `corner`, обычно оставляйте пустым |
| `zoomed_display_corner` | `Vector3D` | `UP + RIGHT` | в каком углу находится небольшое окно; **принимает** `UP + RIGHT` (верхний правый, по умолчанию), `DOWN + LEFT` (нижний левый) и другие комбинации направлений |
| `zoomed_display_corner_buff` | `float` | `DEFAULT_MOBJECT_TO_EDGE_BUFFER` (`0.4`) | зазор между небольшим окном и углом; **принимает** положительные числа, в примере 2 используется `0.3` |
| `zoomed_camera_config` | `dict` | `{"default_frame_stroke_width": 2, "background_opacity": 1}` | конфигурация камеры увеличения (кадр вида), обычно не трогайте |
| `zoomed_camera_image_mobject_config` | `dict` | `{}` | конфигурация `ImageMobject` изображения небольшого окна, обычно оставляйте пустой |
| `zoomed_camera_frame_starting_position` | `Point3DLike` | `ORIGIN` | начальное положение кадра вида увеличения (определяет, что увеличивается сразу после включения); его можно менять, но в примерах его перемещают на месте через `frame.move_to()` |
| `zoom_factor` | `float` | `0.15` | величина, обратная коэффициенту увеличения: размер кадра вида = небольшое окно × `zoom_factor`, поэтому **чем меньше, тем больше увеличение**; **принимает** `0.05` ~ `0.5`, в примерах сравниваются `0.15` и `0.08` |
| `image_frame_stroke_width` | `float` | `3` | ширина обводки белой рамки небольшого окна; **принимает** `0` (без рамки) ~ `6` |
| `zoom_activated` | `bool` | `False` | **не рекомендуется задавать вручную**: управляется `activate_zooming()`; установка в `True` вручную лишь пропускает шаг регистрации и сразу приводит к сбою |
| `**kwargs` | `Any` | — | передаётся в `MovingCameraScene.__init__` (кадр вида и т. д., см. [MovingCameraScene](01-MovingCameraScene-панорамирование-и-масштабирование-камеры.md)) |

> **Возвращает**: ничего (создаёт экземпляр).

#### Пример: изменение параметров конструктора

Одна и та же сцена и один и тот же набор анимаций, только с четырьмя изменёнными параметрами конструктора: вариант по умолчанию (`0.15`, `3×3`, верхний правый) и более резкий (`0.08`, `4×2.5`, нижний левый).

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # a "small and dense" target: small text and dots, unreadable without zooming
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # very small title text
        Dot(radius=0.04, color=GREEN),              # two small dots
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # place it lower-left of centre in the frame

class ZoomBase(ZoomedScene):
    LABEL = ""   # subclasses fill in this clip's title text
    KW = {}      # subclasses fill in the constructor parameters to pass to ZoomedScene.__init__

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # pass the keys in "KW" to ZoomedScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        target = make_target()   # the small target to zoom in on
        self.add(target)   # add it to the scene (it is too small to read here)
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # top title shows the current constructor parameters
        self.add(cap)   # add it to the scene (in a 2D scene text is pinned to the screen by default)
        self.activate_zooming(animate=False)   # switch zooming on: the small window appears instantly, no animation
        self.zoomed_camera.frame.move_to(target)   # put the magnifier's view frame over the target
        win.play(Wait(0.8))   # pause 0.8s to see the zoomed result
        win.play(target.animate.shift(RIGHT * 1.2), run_time=1.2)   # move the target right, out of the view frame
        win.play(self.zoomed_camera.frame.animate.move_to(target), run_time=0.8)   # the view frame follows it
        win.play(Wait(0.4))   # pause 0.4s and finish
        win.close()   # close the RTM window


class ZoomA(ZoomBase):
    LABEL = "zoom_factor=0.15 display 3x3 corner=UP+RIGHT"   # the default step: frame at 15%
    KW = {"zoom_factor": 0.15,
          "zoomed_display_height": 3, "zoomed_display_width": 3,
          "zoomed_display_corner": UP + RIGHT}


class ZoomB(ZoomBase):
    LABEL = "zoom_factor=0.08 display 4x2.5 corner=DOWN+LEFT"   # the harsher step: frame at 8% = about 12x zoom
    KW = {"zoom_factor": 0.08,
          "zoomed_display_height": 2.5, "zoomed_display_width": 4,
          "zoomed_display_corner": DOWN + LEFT, "zoomed_display_corner_buff": 0.3}
```

Что делает этот код: каждый клип размещает цель, слишком мелкую для чтения (небольшой текст + две маленькие точки), `activate_zooming(animate=False)` заставляет небольшое окно появиться мгновенно, а затем кадр вида увеличения через `move_to` перемещается на цель — небольшое окно сразу показывает увеличенную картинку. Затем цель уходит вправо за пределы кадра вида (окно становится пустым), а кадр вида перемещается за ней через `animate.move_to`, чтобы снова совместиться.

Единственное различие между двумя клипами — параметры конструктора: первый — вариант по умолчанию `0.15` / `3×3` / верхний правый, второй — `0.08` / `4×2.5` / нижний левый с отступом `0.3`, около 12-кратного увеличения.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-zoom.mp4" controls width="560"></video>

> Примечание: `zoom_factor` — это «кадр вида относительно небольшого окна», поэтому **чем меньше, тем больше увеличение** (`0.15` ≈ 6.7x, `0.08` ≈ 12.5x), а не «увеличение 0.15x».
>
> Кадр вида `self.zoomed_camera.frame` — это просто кадр вида `MovingCamera`; `.animate.move_to(...)` на нём заставляет лупу следовать за целью (дать цели сначала выскользнуть, а затем догнать её кадру — это доказательство того, что кадр вида движется).
>
> Ширина и высота небольшого окна вообще не имеют пропорциональной связи с основным кадром, так что ставьте любое значение; изменение угла меняет только `zoomed_display_corner`.

### ZoomedScene.activate_zooming

```python
def activate_zooming(self, animate: bool = False) -> None:
```

Включает увеличение: регистрирует небольшое окно в основной камере, помещает его на передний план и устанавливает `zoom_activated` в `True`. Только после этого `self.zoomed_camera.frame` становится «кадром вида лупы», и `animate`-ing его выбирает, где увеличивать.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | `False`: небольшое окно появляется за один кадр; `True`: сначала проигрывается «камера наезжает», а затем «небольшое окно выскакивает» как две входные анимации (внутри вызывается `self.play`, поэтому под RTM сначала задайте `self.play = win.play`) |

> **Возвращает**: ничего.

#### Пример: изменение `activate_zooming(animate)`

Одна и та же сцена с изменённым только параметром `animate`, выполненная как два клипа: мгновенное появление против появления с входными анимациями.

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # a "small and dense" target: small text and dots, unreadable without zooming
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # very small title text
        Dot(radius=0.04, color=GREEN),              # two small dots
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # place it lower-left of centre in the frame

class ZoomActivateBase(ZoomedScene):
    ANIMATE = False   # subclasses change it to True to see the small window's entrance animation
    LABEL = ""        # subclasses fill in this clip's title text

    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # both classes share the same zoom_factor and compare only animate

    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        self.play = win.play   # with animate=True, activate_zooming calls self.play internally, so wire it to the window first
        target = make_target()   # the small target to zoom in on
        self.add(target)   # add it to the scene
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # top title shows the value of animate
        self.add(cap)   # add it to the scene
        self.activate_zooming(animate=self.ANIMATE)   # False = the small window appears instantly; True = push the camera in first, then pop the window out
        self.zoomed_camera.frame.move_to(target)   # put the magnifier's view frame over the target
        win.play(Wait(0.8))   # pause 0.8s to see the zoomed result
        win.close()   # close the RTM window


class ZoomNoAnim(ZoomActivateBase):
    ANIMATE = False   # the small window appears directly
    LABEL = "activate_zooming(animate=False)"


class ZoomAnim(ZoomActivateBase):
    ANIMATE = True   # play the entrance animations
    LABEL = "activate_zooming(animate=True)"
```

Что делает этот код: базовый класс фиксирует `zoom_factor` на `0.15` и позволяет подклассам менять только `ANIMATE`. В первом клипе `animate=False`: небольшое окно появляется за один кадр, кадр вида сразу попадает на цель и начинает увеличивать; во втором `animate=True`: сначала проигрывается «камера наезжает» (кадр вида сжимается с полного экрана до размера увеличения), затем «небольшое окно выскакивает» (окно разворачивается из угла), и только после завершения анимаций оно совмещается с целью.

Оба клипа заканчиваются одним и тем же кадром; различие только в том, как небольшое окно появляется.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-activate.mp4" controls width="560"></video>

> Примечание: при `animate=True` `activate_zooming` проигрывает две анимации подряд, поэтому под RTM сначала нужно написать `self.play = win.play`, иначе анимации не проиграются.
>
> До `activate_zooming` небольшое окно ещё не зарегистрировано в основной камере и вообще не видно в кадре, поэтому `frame.move_to(target)` должен идти **после** него. Два подкласса различаются одним логическим значением, так что можно переключить `ANIMATE` и запустить их рядом.

### get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor

Они возвращают анимацию «камера наезжает», анимацию «небольшое окно выскакивает» и текущий коэффициент увеличения соответственно; когда вы хотите вручную упорядочить появление, используйте эту тройку вместо `activate_zooming(animate=True)`.

```python
def get_zoom_in_animation(self, run_time: float = 2, **kwargs: Any) -> ApplyMethod:
def get_zoomed_display_pop_out_animation(self, **kwargs: Any) -> ApplyMethod:
def get_zoom_factor(self) -> float:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `run_time` | `float` | `2` | длительность анимации наезда (только `get_zoom_in_animation`, в примере используется `1.2`) |
| `**kwargs` | `Any` | — | передаётся в `ApplyMethod` (принимается обоими методами анимации, например `run_time=0.8`) |

> **Возвращает**: оба метода анимации возвращают `ApplyMethod` (передайте его в `win.play`, чтобы проиграть); `get_zoom_factor` возвращает коэффициент увеличения `float` (без параметров), измеряемый как `= высота кадра вида ÷ высота небольшого окна`, что совпадает с параметром конструктора `zoom_factor`.

#### Пример: ручное создание `get_zoom_in_animation`

Выполните три шага из `activate_zooming(animate=True)` вручную, полностью контролируя темп, и выведите `get_zoom_factor()` в конце.

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # a "small and dense" target: small text and dots, unreadable without zooming
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # very small title text
        Dot(radius=0.04, color=GREEN),              # two small dots
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # place it lower-left of centre in the frame

class ManualZoomDemo(ZoomedScene):
    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # the default 0.15 step

    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        self.play = win.play   # all the animations sequenced by hand below go through win.play
        target = make_target()   # the small target to zoom in on
        self.add(target)   # add it to the scene

        # do the three steps of activate_zooming(animate=True) by hand, pacing them yourself:
        self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)   # (1) register the small window into the main camera
        win.play(self.get_zoom_in_animation(run_time=1.2))   # (2) "camera pushes in": the view frame shrinks from full screen to the zoom size
        win.play(self.get_zoomed_display_pop_out_animation(run_time=0.8))   # (3) "small window pops out": it unfolds from the window's position
        self.add_foreground_mobjects(self.zoomed_camera.frame, self.zoomed_display)   # put the view frame and the small window on top

        ratio = self.get_zoom_factor()   # zoom ratio = zoom view-frame height / small-window height
        print("get_zoom_factor() =", ratio)   # print the zoom ratio to the console
        cap = Text("get_zoom_factor() = %.2f" % ratio,   # show a copy at the top as well
                   font_size=28, color=YELLOW).to_edge(UP)
        self.add(cap)   # add it to the scene
        self.zoomed_camera.frame.move_to(target)   # put the magnifier's view frame over the target
        win.play(Wait(0.8))   # pause 0.8s to see the zoomed result
        win.close()   # close the RTM window
```

Что делает этот код: он разбирает `activate_zooming(animate=True)` и строит его сам — (1) `self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)` регистрирует небольшое окно в основной камере (это первое, что `activate_zooming` делает внутри), (2) проигрывает `get_zoom_in_animation(run_time=1.2)`, чтобы кадр вида сжался с полного экрана до размера увеличения, (3) проигрывает `get_zoomed_display_pop_out_animation(run_time=0.8)`, чтобы небольшое окно выскочило из угла, а затем `add_foreground_mobjects` помещает кадр вида и небольшое окно на верхний слой.

Затем `get_zoom_factor()` выводит коэффициент увеличения как в консоль, так и в верхнюю часть экрана, и наконец он совмещается с целью, чтобы показать увеличенный результат.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-manual.mp4" controls width="560"></video>

> Примечание: порядок трёх шагов нельзя менять — небольшое окно должно быть зарегистрировано до проигрывания двух анимаций, и в конце `add_foreground_mobjects(...)` помещает кадр вида и небольшое окно на верхний слой, иначе содержимое сцены давит на небольшое окно.
>
> `get_zoom_in_animation` по умолчанию использует `run_time=2`; при ручном упорядочивании передайте своё значение, чтобы соответствовать темпу.
>
> Измерено, что `get_zoom_factor()` возвращает `0.15`, ровно значение параметра конструктора `zoom_factor` (высота кадра вида ÷ высота небольшого окна).

---

См. также: [MovingCameraScene](01-MovingCameraScene-панорамирование-и-масштабирование-камеры.md), [MovingCamera](../Камеры/02-MovingCamera-подвижная-камера.md), [Scene Basics](../Сцены/01-Основы-сцены.md)
