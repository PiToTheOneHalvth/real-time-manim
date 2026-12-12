# MovingCamera (подвижная камера)

Камера, следящая за видоискателем `frame`: где бы ни находился `frame` и каким бы большим он ни был, изображение показывает именно этот участок пространства. На этой странице описаны **собственные** параметры конструктора камеры, её атрибуты и `auto_zoom`; анимация видоискателя для панорамирования/масштабирования/наклона (`frame.animate`, `Restore`) описана на странице [MovingCameraScene](../Специальные-сцены/01-MovingCameraScene-панорамирование-и-масштабирование-камеры.md).

## Параметры

### class MovingCamera (параметры конструктора)

```python
def __init__(self, frame: Mobject | None = None, fixed_dimension: int = 0, default_frame_stroke_color: ManimColor = WHITE, default_frame_stroke_width: int = 0, **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `frame` | `Mobject \| None` | `None` → `ScreenRectangle(height=config.frame_height)` | mobject-видоискатель; **не передавайте**: даже если передать, `Camera.__init__` сбросит его к значению по умолчанию — в конце конструирования он по очереди записывает `frame_height`/`frame_width`/`frame_center`, возвращая пользовательский видоискатель к 8.0×14.222 и перемещая его обратно в начало координат; измерения показали, что передать его — то же самое, что не передавать (байт-в-байт идентичные картинки в обоих движках) |
| `fixed_dimension` | `int` | `0` | какая сторона фиксирована при подгонке кадра (0 = высота выводится из ширины); **не передавайте**: в 0.21 он сохраняется, но не используется (код, который его читает, закомментирован), так что что бы вы ни передали, картинка не изменится |
| `default_frame_stroke_color` | `ManimColor` | `WHITE` | цвет обводки видоискателя; влияет на собственную обводку видоискателя: по умолчанию кадр не входит в сцену, и ни то ни другое не рисуется; когда вы явно делаете `self.add(self.camera.frame)` и обводка видима, **RTM теперь тоже её рисует** |
| `default_frame_stroke_width` | `int` | `0` | ширина обводки видоискателя; как выше (по умолчанию `0` = без вывода пикселей, нулевое изменение для существующих рендеров) |
| `**kwargs` | `Any` | — | передаются в `Camera.__init__` (например, `background_color`, см. [Camera](01-Camera-базовая-камера-Cairo.md)) |

**Возвращает**: ничего (создаёт экземпляр). Общие атрибуты (все доступны для чтения/записи, см. следующий раздел): `frame_height`, `frame_width`, `frame_center`; сам `frame` — это mobject-видоискатель (панорамирование/масштабирование/наклон путём его изменения, см. страницу MovingCameraScene).

Почему в этом разделе нет видео: `frame` возвращается к значению по умолчанию в `Camera.__init__`, а `fixed_dimension` сохраняется, но не используется (в обоих движках одинаково); два параметра обводки рисуют видоискатель, только если вы явно добавляете `self.camera.frame` в сцену, а кадр с шириной обводки по умолчанию 0 и заливкой 0 не даёт вывода пикселей ни в одном из движков, поэтому рендер сегмента со значениями по умолчанию не показывает разницы.

Кстати, `camera_class` у `Scene` принимает только **класс**, а рендерер создаёт камеру вызовом `camera_class()` без аргументов. Чтобы действительно передать параметры конструктора, нужно использовать `functools.partial(MovingCamera, ...)` или подкласс, переопределяющий значения по умолчанию — для этих параметров овчинка выделки не стоит.

### MovingCamera.frame_height / frame_width / frame_center (свойства)

```python
def frame_height(self) -> float:
def frame_height(self, frame_height: float) -> None:
def frame_width(self) -> float:
def frame_width(self, frame_width: float) -> None:
def frame_center(self) -> Point3D:
def frame_center(self, frame_center: Point3DLike | Mobject) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | текущая высота изображения (в единицах manim); **принимает** любое положительное число; назначение его **вместе с** `frame_width` в паре 16:9 и даёт пропорциональное увеличение |
| `frame_width` | `float` | `14.222` | текущая ширина изображения; **принимает** любое положительное число; изменение его / `frame_height` по отдельности искажает изображение (см. примечание) |
| `frame_center` | `Point3DLike` или `Mobject` | `[0, 0, 0]` (центр изображения) | центр видоискателя; **принимает** любые координаты, или можно передать mobject напрямую (камера панорамирует к нему) |

**Возвращает**: геттер возвращает `float` / `Point3D`; сеттер ничего не возвращает (применяется немедленно).

#### Пример: frame_height / frame_width / frame_center

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameScaleDemo(MovingCameraScene):
    HEIGHT = 4.0   #the picture height you want to see: change it to 2.0 and run again to zoom in 4×

    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        cam = self.camera   #MovingCameraScene's built-in movable camera
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5)   #the target on the left
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #the target on the right
        info = Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6)   #the viewfinder's height and width (placed inside the picture: after zooming in, an edge-hugging label goes off screen)
        self.add(a, b, info)   #add the two squares and the reading to the scene
        win.play(FadeIn(a, b), run_time=0.5)   #the two squares fade in: at this point still the default frame
        win.play(Wait(0.4))   #hold 0.4s
        cam.frame_height = self.HEIGHT   #change the height
        cam.frame_width = self.HEIGHT * 16 / 9   #change the width to match at 16:9: only a paired assignment gives a proportional zoom
        info.become(Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6))   #refresh the reading
        win.play(Wait(1.0))   #hold 1.0s to see the zoomed-in picture
        win.close()   #close the RTM window


class FrameCenterDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        cam = self.camera   #MovingCameraScene's built-in movable camera
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 4)   #the target on the left
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 4)   #the target on the right
        info = Text("frame_center = ORIGIN", font_size=28, color=WHITE).to_edge(UP)   #viewfinder center
        self.add(a, b, info)   #add the two squares and the reading to the scene
        win.play(FadeIn(a, b), run_time=0.5)   #the two squares fade in
        win.play(Wait(0.4))   #hold 0.4s
        cam.frame_center = b   #move the viewfinder center onto the red square (a coordinate array is accepted too)
        info.become(Text("frame_center = red square", font_size=28, color=WHITE).to_edge(UP))   #refresh the reading
        win.play(Wait(1.0))   #hold 1.0s: the camera pans to the right
        win.close()   #close the RTM window
```

Что делает этот код: первый сегмент сначала показывает два квадрата на расстоянии 5 единиц при кадре по умолчанию (`8.00 × 14.22`), затем задаёт `frame_height` = 4.0 и `frame_width` = 7.11 в пропорции 16:9 — назначение обоих и даёт одно чистое пропорциональное увеличение, изображение мгновенно становится 2× крупным планом, а показания обновляются синхронно.

Второй сегмент демонстрирует панорамирование: `cam.frame_center = b` перемещает центр всего видоискателя на красный квадрат (эта строка также принимает массив координат, например `cam.frame_center = [4, 0, 0]`), изображение панорамирует вправо, красный квадрат оказывается в центре, а синий уходит из поля зрения.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-frame_props.mp4" controls width="560"></video>

> Примечание:
>
> - `frame_height`/`frame_width` — два **независимых** сеттера — изменение **одного** из них в отдельности растягивает видоискатель в сторону от 16:9: CE масштабирует каждую из двух осей отдельно (искажая изображение), а RTM масштабирует пропорционально по высоте и полностью игнорирует ширину, так что движки различаются.
> - для безопасного пропорционального увеличения: назначайте пару в пропорции 16:9 (как в примере) или используйте `frame.animate.set(width=...)` (он автоматически фиксируется на 16:9, см. страницу MovingCameraScene).
> - размещение текста с показаниями внутри изображения (`move_to(UP * 1.6)`) — тоже небольшая ловушка: после увеличения текст, прижатый к краю через `to_edge(UP)`, уходит прямо за экран.

### MovingCamera.auto_zoom(mobjects, margin, only_mobjects_in_frame, animate)

```python
def auto_zoom(self, mobjects: Iterable[Mobject], margin: float = 0, only_mobjects_in_frame: bool = False, animate: bool = True) -> _AnimationBuilder | Mobject:
```

Автоматически наводит камеру на группу объектов и масштабирует так, чтобы точно их обрамить. Допустимо только для 2D-содержимого в плоскости XY (неточно, если камера была повёрнута).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | объекты, на которых нужно сфокусироваться; работает и одиночный mobject, и список |
| `margin` | `float` | `0` | дополнительный отступ видоискателя (в единицах manim); любое неотрицательное число; **добавляется только на «более тесную» сторону** (размер определяется тем из ширины/высоты, у которого большее соотношение) |
| `only_mobjects_in_frame` | `bool` | `False` | `True`: учитывать только объекты, **находящиеся сейчас на экране**, и игнорировать находящиеся за экраном |
| `animate` | `bool` | `True` | `True` возвращает проигрываемый построитель анимации (для передачи в `win.play`); `False` применяется сразу, изображение перескакивает прямо туда |

**Возвращает**: при `animate=True` — проигрываемый построитель анимации; иначе — обновлённый видоискатель.

#### Пример: auto_zoom

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AutoZoomAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        cam = self.camera   #MovingCameraScene's built-in movable camera
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #the square on the left
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #the circle on the right
            Dot(color=YELLOW).shift(DOWN * 2),   #the small dot below
        )   #the three objects as one group
        self.add(group)   #add the three objects to the scene
        win.play(cam.auto_zoom(group, margin=0.5), run_time=1.0)   #zoom in with an animation to exactly frame the three objects
        win.play(Wait(0.6))   #hold 0.6s
        win.close()   #close the RTM window


class AutoZoomNoAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        cam = self.camera   #MovingCameraScene's built-in movable camera
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #the square on the left
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #the circle on the right
            Dot(color=YELLOW).shift(DOWN * 2),   #the small dot below
        )   #the three objects as one group
        self.add(group)   #add the three objects to the scene
        cam.auto_zoom(group, margin=0.5, animate=False)   #animate=False: takes effect at once, the picture jumps straight there
        win.play(Wait(1.0))   #hold 1.0s
        win.close()   #close the RTM window


class AutoZoomOnlyDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        cam = self.camera   #MovingCameraScene's built-in movable camera
        sq = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 5)   #a square far to the left
        circ = Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #the circle on the right
        self.add(sq, circ)   #add the square and the circle to the scene
        win.play(cam.auto_zoom(circ, margin=0.4), run_time=0.8)   #zoom in on the circle first: the square leaves the frame
        win.play(cam.auto_zoom([circ, sq], margin=0.4, only_mobjects_in_frame=True), run_time=0.8)   #the square is off screen and ignored: the camera does not move
        win.play(Wait(0.5))   #hold 0.5s
        win.play(cam.auto_zoom([circ, sq], margin=0.4), run_time=0.8)   #with no restriction: the square counts too, so the camera zooms out
        win.play(Wait(0.5))   #hold 0.5s and wrap up
        win.close()   #close the RTM window
```

Что делает этот код: видео содержит три сегмента по порядку.

- первый собирает три объекта (квадрат, круг, маленькую точку) в одну группу; `cam.auto_zoom(group, margin=0.5)` возвращает анимацию, которая «вписывает видоискатель вокруг них», а проигрывание её через `win.play` — это плавное увеличение плюс пол-единицы отступа.
- второй использует ту же группу и тот же margin, но с `animate=False` — анимация не возвращается, и изображение перескакивает прямо к целевому виду в момент вызова.
- третий охватывает `only_mobjects_in_frame`: сначала он увеличивает масштаб на круге справа (выталкивая квадрат слева из кадра), затем вызывает `[circle, square]` с `only_mobjects_in_frame=True` — квадрат за экраном и игнорируется, поэтому камера не двигается; наконец тот же вызов без ограничения учитывает и квадрат, так что камера отдаляется, чтобы вместить оба.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-auto_zoom.mp4" controls width="560"></video>

> Примечание:
>
> - `auto_zoom` возвращает построитель анимации `frame.animate`, и его **нужно** передать в `win.play`, чтобы сдвинуть (при `animate=False` он просто исправляет видоискатель и возвращается, так что не оборачивайте его в `play`).
> - `margin` не добавляется по половине к каждой из четырёх сторон — он добавляется целиком к размеру той стороны, которая пропорционально более тесная.
> - типичное применение `only_mobjects_in_frame=True` — «сфокусироваться на том, что уже есть в текущем кадре, не дёргать камеру, чтобы дотянуться до объектов за экраном».

---

См. также: [Camera](01-Camera-базовая-камера-Cairo.md), [MovingCameraScene](../Специальные-сцены/01-MovingCameraScene-панорамирование-и-масштабирование-камеры.md), [ZoomedScene](../Специальные-сцены/03-ZoomedScene-сцена-увеличения-картинка-в-картинке.md), [Scene basics](../Сцены/01-Основы-сцены.md)
