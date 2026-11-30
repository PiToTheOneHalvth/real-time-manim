# Кадр и координаты

**Логическая система координат** изображения: по умолчанию её высота — 8.0, ширина — 14.222..., то есть 8×16/9, а центр находится в начале координат — координаты вроде `to_edge(UP)` и `[7.11, 0, 0]` вычисляются внутри этого прямоугольника.

Этот набор ключей служит в RTM **опорными значениями для компоновки**: их можно читать (функции компоновки работают как обычно, и изображения двух движков совпадают), но **их запись не контролируется** — формирование изображения в RTM не гарантированно совпадает с ManimCE (прежняя ошибка «кривые не масштабируются вместе с прямыми» была исправлена 2026-10-16, но два движка всё ещё читают эти ключи в разное время, см. примеры ниже).

Если нужно переместить камеру, используйте `self.camera.frame` у `MovingCameraScene` (см. [Специальные сцены / 01-MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md)).

## Параметры

### `frame_width` / `frame_height` / `frame_x_radius` / `frame_y_radius` (логический размер кадра)

```python
config.frame_width: float = 14.222222   # логическая ширина изображения; frame_x_radius = половина от неё
config.frame_height: float = 8.0        # логическая высота изображения; frame_y_radius = половина от неё
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | логическая высота изображения (в единицах manim). Доступна для чтения: отступы `to_edge` / `next_to` вычисляются из неё. **Не рекомендуется записывать**: CE читает её при создании камеры, RTM — только при преобразовании изображения, поэтому изображения двух движков не гарантированно совпадают (см. пример ниже; ошибка, из-за которой кривые и прямые масштабировались несогласованно, исправлена 2026-10-16) |
| `frame_width` | `float` | `14.222...` (= 8×16/9) | логическая ширина изображения. Доступна для чтения; **не рекомендуется записывать**, как выше |
| `frame_y_radius` | `float` | `4.0` | `frame_height/2`. Запись также изменяет `frame_height`, та же проблема, что выше |
| `frame_x_radius` | `float` | `7.111...` | `frame_width/2`. Запись также изменяет `frame_width`, та же проблема, что выше |

#### Пример: кадр по умолчанию

Разместите красные точки в четырёх углах изображения, а в середине — квадрат и круг: красные точки располагаются ровно по четырём углам кадра, квадрат остаётся квадратным, а круг — круглым: видимая область представляет собой прямоугольник 14.222×8.0 с соотношением 16:9, а преобразование координат равномерное и без искажений.

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        edge_x = 14.222222 / 2   # x правого края изображения: = "frame_width" / 2 = "frame_x_radius"
        edge_y = 8.0 / 2   # y верхнего края изображения: = "frame_height" / 2 = "frame_y_radius"
        label = Text("frame_width=14.222  frame_height=8.0", font_size=34,
                     color=WHITE).to_edge(UP, buff=0.3)   # подписать размер кадра на экране
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (edge_x - 0.25), sy * (edge_y - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # красная точка в каждом углу: четыре угла кадра
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # квадрат: доказательство отсутствия искажений кадра
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # круг: то же, что выше
        self.add(label)   # добавить подпись в сцену
        win.play(FadeIn(corners), run_time=0.6)   # плавно показать красные точки в четырёх углах
        win.play(Create(sq), Create(circ), run_time=0.8)   # нарисовать квадрат и круг
        win.play(Wait(0.5))   # подождать 0.5 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала он вычисляет четыре угла видимой области по `frame_width/2 ≈ 7.111` и `frame_height/2 = 4.0` и ставит в каждый по красной точке; затем рисует квадрат и круг посередине.

Если бы соотношение сторон кадра было неверным, круг растянулся бы в эллипс, а квадрат — в прямоугольник; на видео обе фигуры имеют стандартную форму, а красные точки стоят ровно в четырёх углах, показывая, что видимая область — это прямоугольник 14.222×8.0 с соотношением 16:9. Текст вверху выводит текущий размер кадра.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_layout.mp4" controls width="560"></video>

> Примечание: константы вроде `edge_x = 14.222222 / 2`, вписанные прямо в код, наиболее надёжны (они совпадают со значениями по умолчанию `config` в manim); можно также напрямую читать `config.frame_x_radius`, что при значениях по умолчанию даёт тот же результат.
>
> Красные точки сдвинуты внутрь на 0.25, поэтому они только обозначают границу, не выходя за экран — если придвинуть их слишком близко, край экрана обрежет половину точки.

#### Пример: перезапись кадра (два движка ведут себя по-разному)

Тот же код уменьшает `config.frame_x_radius` / `frame_y_radius` вдвое в `__init__` (кадр 7.11×4.0), а затем размещает те же объекты.

- **В ManimCE поле зрения действительно уменьшается вдвое** (камера читает config при создании, а изображение увеличивается, чтобы заполнить весь экран).
- **В RTM прямые и кривые масштабируются на один и тот же коэффициент** (ошибка преобразования кривых исправлена 2026-10-16; RTM читает тот же ключ `config` при преобразовании изображения).

В итоге обе стороны согласованы; это видео примера было перерендерено 2026-10-17 (`mean|diff|` 0.417, `frames>4.0: 0`).

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameOverrideDemo(Scene):
    def __init__(self, **kwargs):
        self._saved = (config.frame_x_radius, config.frame_y_radius)   # сначала запомнить два радиуса по умолчанию
        config.frame_x_radius = 3.555   # перезаписать "frame_x_radius": ширина изображения становится 7.11
        config.frame_y_radius = 2.0     # перезаписать "frame_y_radius": высота изображения становится 4.0
        super().__init__(**kwargs)   # здесь создаётся камера, CE читает изменённый кадр

    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        label = Text("frame_x_radius=3.555  frame_y_radius=2.0", font_size=34,
                     color=WHITE).to_edge(UP, buff=0.3)   # подписать перезаписанные радиусы на экране
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (3.555 - 0.25), sy * (2.0 - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # красные точки по углам, размещённые для перезаписанного кадра
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # квадрат: как в предыдущем примере
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # круг: как в предыдущем примере
        self.add(label)   # добавить подпись в сцену
        win.play(FadeIn(corners), run_time=0.6)   # плавно показать красные точки в четырёх углах
        win.play(Create(sq), Create(circ), run_time=0.8)   # нарисовать квадрат и круг
        win.play(Wait(0.5))   # подождать 0.5 с
        win.close()   # закрыть окно RTM
        config.frame_x_radius, config.frame_y_radius = self._saved   # восстановить значения по умолчанию, чтобы последующие примеры не пострадали
```

Что делает этот код: он размещает ровно те же объекты, что и предыдущий пример, только сначала меняет два радиуса кадра на 3.555 / 2.0 в `__init__` (то есть кадр 7.11×4.0) перед созданием сцены, а в конце восстанавливает их.

Изменение целиком относится к формированию изображения: ManimCE читает новый кадр, поле зрения уменьшается вдвое, и те же объекты заполняют весь экран; RTM читает тот же `config.frame_height` при преобразовании изображения, прямые и кривые масштабируются на один и тот же коэффициент, и итоговое изображение совпадает с ManimCE (несогласованность преобразования кривых/прямых исправлена 2026-10-16, клип перерендерен 2026-10-17).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_override.mp4" controls width="560"></video>

> Примечание:
>
> - **Не настраивайте кадр, изменяя ключи кадра в `config`** — у CE и RTM своё понимание (CE читает их при создании камеры, RTM — при преобразовании изображения), и изображения не гарантированно совпадают.
> - Для нужного поля зрения используйте `self.camera.frame.animate.set(width=...)` из `MovingCameraScene` ([Специальные сцены / 01-MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md)); этот путь согласован в обоих движках.
> - `config` глобален: не забудьте восстановить его после примера, иначе компоновка каждой последующей сцены тоже уменьшится.

### `top` / `bottom` / `left_side` / `right_side` (середины краёв), `aspect_ratio` / `frame_size` (только для чтения)

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `top` / `bottom` | `Vector3D` | `[0, ±4, 0]` | только для чтения: координаты середины верхнего/нижнего края; при размещении подписей просто используйте `move_to(config.top)` |
| `left_side` / `right_side` | `Vector3D` | `[±7.111..., 0, 0]` | только для чтения: координаты середины левого/правого края, как выше |
| `aspect_ratio` | `float` | `1.777...` | только для чтения: соотношение сторон пикселей = 16/9. Запись невозможна: вывод RTM жёстко зафиксирован на 1920×1080, кадр всегда 16:9 |
| `frame_size` | `tuple[int, int]` | `(1920, 1080)` | только для чтения: `(pixel_width, pixel_height)`, как выше |

#### Пример: середины краёв

Четыре красные точки размещаются в позициях `top` / `bottom` / `left_side` / `right_side` и подписываются своими именами, а белый курсор ходит вокруг них по кругу — эти четыре координаты — самые полезные опорные точки при компоновке.

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgePointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        edge_x = 14.222222 / 2   # x правого края изображения: x-координата "right_side"
        edge_y = 8.0 / 2   # y верхнего края изображения: y-координата "top"
        pts = VGroup(
            Dot(color=RED, radius=0.12).move_to([0, edge_y - 0.3, 0]),   # top: середина верхнего края
            Dot(color=RED, radius=0.12).move_to([edge_x - 0.3, 0, 0]),   # right_side: середина правого края
            Dot(color=RED, radius=0.12).move_to([0, -edge_y + 0.3, 0]),   # bottom: середина нижнего края
            Dot(color=RED, radius=0.12).move_to([-edge_x + 0.3, 0, 0]),   # left_side: середина левого края
        )
        names = VGroup(
            Text("top", font_size=28, color=YELLOW).next_to(pts[0], DOWN, buff=0.15),
            Text("right_side", font_size=28, color=YELLOW).next_to(pts[1], LEFT, buff=0.25),
            Text("bottom", font_size=28, color=YELLOW).next_to(pts[2], UP, buff=0.15),
            Text("left_side", font_size=28, color=YELLOW).next_to(pts[3], RIGHT, buff=0.25),
        )
        walker = Dot(color=WHITE, radius=0.18).move_to(pts[3])   # курсор: начинает с "left_side"
        self.add(pts, names, walker)   # добавить четыре точки краёв, четыре подписи и курсор в сцену
        win.play(FadeIn(pts), FadeIn(names), run_time=0.6)   # плавно показать четыре точки краёв и подписи
        win.play(walker.animate.move_to(pts[0]), run_time=0.5)   # курсор идёт к "top"
        win.play(walker.animate.move_to(pts[1]), run_time=0.5)   # курсор идёт к "right_side"
        win.play(walker.animate.move_to(pts[2]), run_time=0.5)   # курсор идёт к "bottom"
        win.play(Wait(0.5))   # подождать 0.5 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: он размещает четыре красные точки в серединах верхнего, правого, нижнего и левого краёв соответственно (координаты `±frame_x_radius`, `±frame_y_radius`), подписывает их именами рядом, затем заставляет белый курсор начать с `left_side` и по очереди пройти к `top`, `right_side`, `bottom`.

На видео хорошо видно, что эти четыре опорные точки касаются точных середин четырёх краёв изображения — при написании компоновки используйте их, чтобы прижаться к краю, или просто `move_to(config.top)`.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-edge_points.mp4" controls width="560"></video>

> Примечание:
>
> - `top` / `bottom` / `left_side` / `right_side` — вычисляемые свойства только для чтения; не пытайтесь присваивать им значения. Чтобы поместить что-то у края, подойдёт либо `move_to(config.top)`, либо `to_edge(UP, buff=...)`.
> - `aspect_ratio` / `frame_size` также доступны только для чтения — «изменить кадр» нельзя; пиксельный вывод RTM всегда 1920×1080 (демонстрацию принудительной коррекции см. в примере с `MLWindow` в [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md)).

Из трёх примеров `frame_layout` и `edge_points` пиксель в пиксель идентичны (114 кадров / 1.90 с, 156 кадров / 2.60 с); у `frame_override` то же количество кадров (114 кадров), и обе стороны в итоге согласованы (ошибка несогласованности преобразования кривых/прямых исправлена 2026-10-16, клип перерендерен 2026-10-17); для сравнения см. `../../../en_US/01-Scenes-and-Cameras/Configuration/assets/README.md`.

---

См. также: [01-Quality-and-Output](01-Quality-and-Output.md) | [03-Paths-and-Windows](03-Paths-and-Windows.md) | [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md)