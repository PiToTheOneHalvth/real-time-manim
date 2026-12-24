# MovingCameraScene (панорамирование и масштабирование камеры)

Сцена, камера которой может двигаться: кадр обзора `self.camera.frame` — это `ScreenRectangle`, и его анимация панорамирует и масштабирует изображение. Пока `frame` движется, вся сцена считается «в движении» и перерисовывается кадр за кадром.

## Параметры

### класс MovingCameraScene

```python
def __init__(self, camera_class: type[Camera] = MovingCamera, **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MovingCamera` | класс камеры. **Можно передать**: `MovingCamera` (по умолчанию), `MultiCamera` (у него тоже есть `frame`, плюс одна дополнительная камера масштабирования), любой другой подкласс `Camera`; **не рекомендуется**: `Camera` — у него нет `frame`, и всё панорамирование и масштабирование перестаёт работать |
| `**kwargs` | `Any` | — | передаётся в `Scene.__init__`; **можно передать только четыре ключевых слова ниже** (`camera_class` уже занят одноимённым параметром в строке выше), всё остальное вызывает `TypeError` |

> **Возвращает**: ничего (создаёт экземпляр).

Четыре ключевых слова, которые принимает `**kwargs`:

| Ключевое слово | Тип / по умолчанию | Допустимые значения | Стоит ли менять? |
| --- | --- | --- | --- |
| `random_seed` | `int \| None` / `None` (берёт `config.seed`) | любое целое число | можно менять; жёстко задайте одно число для воспроизводимости; различия кадров показаны в примере ниже |
| `always_update_mobjects` | `bool` / `False` | `True`, `False` | **не стоит менять**: RTM запускает updater'ы каждый кадр, и в тестировании оба значения дают идентичный рендер |
| `skip_animations` | `bool` / `False` | `True`, `False` | **не стоит менять**: RTM не использует путь пропуска manim, `animate` выполняется как обычно, и в тестировании кадры идентичны |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` / `None` | обычно оставляют пустым | **не стоит менять**: RTM сам управляет окном и записью; пользовательский renderer не проверялся, так что не наступайте на эти грабли |

#### Пример: изменение `camera_class`

Кадр обзора `self.camera.frame` существует только когда `camera_class` — `MovingCamera` (по умолчанию); переключитесь на обычную `Camera`, и `frame` исчезнет, поэтому всё панорамирование и масштабирование перестанет работать.

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CameraClassDemo(MovingCameraScene):
    CAM = MovingCamera   # класс камеры: измените на "Camera" и перезапустите, кадр обзора исчезнет

    def __init__(self, **kwargs):
        super().__init__(camera_class=self.CAM, **kwargs)   # передать "camera_class" в Scene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        left = Square(color=BLUE, side_length=2).shift(LEFT * 4)   # синий квадрат слева от кадра
        right = Square(color=RED, side_length=2).shift(RIGHT * 4)   # красный квадрат справа от кадра
        head = VGroup(
            Text(type(self.camera).__name__, font_size=16, color=YELLOW),   # строка 1: имя текущего класса камеры
            Text("frame=%s" % hasattr(self.camera, "frame"), font_size=12, color=GREEN),   # строка 2: есть ли кадр обзора
        ).arrange(DOWN, buff=0.08)   # расположить две строки вертикально
        head.move_to(left)   # поместить две строки внутрь левого квадрата; они тоже увеличиваются при приближении камеры
        self.add(left, right, head)   # добавить три объекта в сцену
        win.play(FadeIn(left), run_time=0.9)   # проявить левый квадрат
        if hasattr(self.camera, "frame"):   # только у "MovingCamera" есть "frame"; обычная "Camera" никогда не заходит в эту ветку
            win.play(self.camera.frame.animate.set(width=5.5).move_to(left), run_time=1.5)   # уменьшить кадр до 4 и сдвинуть влево = приближение
            win.play(self.camera.frame.animate.set(width=14.0).move_to(ORIGIN), run_time=1.5)   # увеличить кадр до 14 и вернуть в центр = обратное отдаление
        win.play(Wait(1.6))   # подождать 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала он открывает окно RTM и привязывает текущую сцену к нему, затем помещает по одному квадрату с каждой стороны кадра и размещает две строки текста — «какая камера используется» и «есть ли у этой камеры кадр обзора» — внутри левого квадрата.

Во время воспроизведения он проявляет левый квадрат, затем проверяет, есть ли у `self.camera` атрибут `frame`: если да, уменьшает кадр до 4 и перемещает его к левому квадрату (приближение), затем увеличивает до 14 и возвращает в центр (обратное отдаление); если нет, ничего не делает и просто ждёт 0.5 с. Поэтому измените `CAM` на `Camera`, перезапустите — панорамирование и масштабирование так и не произойдут, а две строки сменятся с `frame=True` на `frame=False`.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_class.mp4" controls width="560"></video>

> **Примечание**: `MLWindow(w, h)` выводит ровно запрошенный размер; допустимая, но непроверенная комбинация печатает одну строку-подсказку, а размер за пределами допустимого вызывает `OutputFormatError`.
>
> Две метки находятся **внутри** квадрата (мировые координаты), поэтому они увеличиваются вместе с ним при приближении камеры — это как раз доказательство того, что «камера действительно движется».
>
> Кроме того, после переключения на `Camera` `self.camera.frame` не существует, и пример полагается на ветку с `hasattr` — если ваш собственный код обращается к `self.camera.frame` напрямую, он вызовет `AttributeError`.

#### Пример: изменение `**kwargs`

`**kwargs` передаётся в `Scene.__init__` как есть. `random_seed` меняет случайную последовательность, что видно непосредственно; в тестировании `always_update_mobjects` / `skip_animations` не меняют кадры RTM (см. таблицу `**kwargs` в начале этого раздела).

```python
import random
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class RandomSeedDemo(MovingCameraScene):
    SEED = 1   # случайное зерно: измените на 7 и перезапустите, порядок цветов в ряду квадратов изменится

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   # передать "random_seed" в Scene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        tag = Text("random_seed=%d" % self.SEED, font_size=40, color=YELLOW).to_edge(UP)   # показать текущее зерно вверху экрана
        order = [0, 1, 2, 3, 4]   # подготовить список индексов 0~4
        random.shuffle(order)   # перемешать; результат определяется параметром конструктора "random_seed"
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   # пять цветов
        g = VGroup(*[Square(color=colors[i], side_length=1.1) for i in order])   #create squares in shuffled order
        g.arrange(RIGHT, buff=0.3).next_to(tag, DOWN, buff=1.0)   #lay out left to right; colour order = shuffled order
        order_txt = Text("shuffle order = %s" % " ".join(str(i) for i in order),
                         font_size=24, color=WHITE).next_to(g, DOWN, buff=0.7)   #print the order too, so it is easy to compare
        self.add(tag, g, order_txt)   #add the label, the row of squares and the order note
        print("random_seed=%d shuffled order =" % self.SEED, order)   # вывести порядок в консоль для сравнения
        win.play(FadeIn(g), run_time=1.0)   # проявить весь ряд
        win.play(Wait(1.6))   # подождать 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: он перемешивает `[0, 1, 2, 3, 4]` с помощью случайной последовательности, определяемой `random_seed`, затем проявляет пять цветных квадратов, расположенных слева направо в перемешанном порядке, а текущее зерно показывается вверху экрана и результат перемешивания также выводится в консоль.

В сцене нет другого источника случайности, поэтому порядок цветов в ряду полностью определяется одним числом `random_seed`.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-random_seed.mp4" controls width="560"></video>

> **Примечание**: `random_seed` влияет только на случайные числа, а не на саму анимацию; жёстко задайте `SEED`, если хотите, чтобы каждый запуск получался одинаковым, а другое целое число даст другое расположение. Кроме того, `Square` по умолчанию только с обводкой, без заливки; для сплошного добавьте `.set_fill(color, 0.6)` самостоятельно.

Если в одной и той же сцене изменить только это одно число, два видео различаются попиксельно — а если менять только другие параметры (например, `always_update_mobjects`, `skip_animations`), RTM выдаёт два кадра, побайтово идентичных:

| `**kwargs` | Измерение RTM |
| --- | --- |
| `random_seed` | кадры меняются вместе с зерном (таблица выше) |
| `always_update_mobjects` | без разницы: RTM запускает updater'ы каждый кадр, в отличие от manim, где «неподвижный Wait замораживает всё» |
| `skip_animations` | без разницы: RTM не использует путь пропуска manim, `animate` выполняется как обычно |

### self.camera.frame (кадр обзора)

**Что это делает**: mobject кадра обзора камеры (`ScreenRectangle`). Вызов `save_state()` / `animate.set(width=...)` / `Restore(...)` на нём панорамирует и масштабирует кадр; он предоставляется `MovingCamera` и не имеет собственного параметра конструктора.

Свойства, которые можно читать и записывать напрямую, приведены ниже (изменение их через `.animate` создаёт движение камеры):

| Параметр | Тип | По умолчанию | Допустимые значения | Стоит ли менять? |
| --- | --- | --- | --- | --- |
| `width` | `float` | `14.222` | любое положительное число, обычно `2` ~ `14` | можно менять (масштабирование — это именно оно); не делайте его настолько маленьким, чтобы не поместился ни один объект, иначе весь экран станет чёрным |
| `height` | `float` | `8.0` | любое положительное число | **не стоит задавать напрямую**: `width` / `height` жёстко связаны соотношением 16:9, измените одно — другое подстроится автоматически (`width=4` → `height=2.25`) |
| position (`move_to()` / `shift()`) | `Point3DLike` | `[0, 0, 0]` (центр кадра) | любые координаты | можно менять (панорамирование — это именно оно); учтите, что `center()` — это метод, и ему нельзя присвоить значение |

**Возвращает**: само свойство является `ScreenRectangle`; можно читать и записывать его позицию и размер (по умолчанию `height=8.0`, `width=14.222`).

#### Пример: `self.camera.frame`

`set(width=...)` меняет только масштаб, а `move_to(...)` — только центр; эти две задачи чётко разделены; `save_state()` + `Restore(...)` возвращает камеру к исходному полному виду.

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameDemo(MovingCameraScene):
    WIDTH = 4.0   # ширина кадра обзора: задайте 2.0 для более близкого шага, 14.0 для полного вида

    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать manim-сцену с именем "self" к окну RTM с именем "win"
        a = Square(color=BLUE, side_length=0.9).shift(LEFT * 0.55)   # левая цель
        b = Square(color=RED, side_length=0.9).shift(RIGHT * 0.55)   # правая цель
        t = Text("width=%.1f" % self.WIDTH, font_size=32, color=WHITE)   # показать текущую ширину кадра обзора

        def pin(m):   # удерживать метку у нижнего края кадра обзора и масштабировать её вместе с шириной кадра, чтобы её экранный размер не менялся
            m.width = self.camera.frame.width * 0.28
            m.move_to(self.camera.frame.get_bottom() + UP * (
                m.height * 0.5 + self.camera.frame.height * 0.08))

        t.add_updater(pin)   # прикрепить метку ширины к нижнему краю кадра обзора
        self.add(a, b, t)   # добавить три объекта в сцену
        print("initial frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # по умолчанию height 8.0, width 14.222
        self.camera.frame.save_state()   # запомнить текущее (полное) состояние, чтобы Restore мог позже его вернуть
        win.play(self.camera.frame.animate.set(width=self.WIDTH), run_time=1.5)   # изменить только width = только масштаб, центр кадра не двигается
        win.play(self.camera.frame.animate.move_to(a), run_time=1.5)   # изменить только центр = только панорамирование, масштаб не меняется
        print("after frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # ширина всё ещё равна заданному выше значению, центр переместился к a
        win.play(Restore(self.camera.frame), run_time=1.5)   # вернуться к полному виду из save_state
        win.play(Wait(1.6))   # подождать 1.6 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала он помещает по одному квадрату с каждой стороны и метку ширины, которая следует за камерой внизу, и печатает начальный размер кадра обзора (`height=8.0`, `width=14.222`), затем `save_state()` запоминает полный вид.

После этого он выполняет три шага по порядку — меняет только `width` (центр кадра не двигается, меняется только масштаб), меняет только `move_to` (масштаб не меняется, меняется только панорамирование) и делает `Restore` для возврата к исходному полному виду за один раз, затем ждёт 0.5 с и завершает работу. Консоль печатает размер до и после масштабирования, где видно, что ширина становится `WIDTH`, а высота автоматически подстраивается под 16:9.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_frame.mp4" controls width="560"></video>

> **Примечание**: кадр обзора имеет соотношение 16:9, поэтому `set(width=...)` сам вычисляет `height` (`width=4` → `height=2.25`); поэтому **не** меняйте `height` самостоятельно, иначе соотношение сторон нарушится.
>
> Также не увеличивайте слишком сильно — когда `width` настолько мал, что не помещается ни один объект, весь экран становится чёрным; в примере два квадрата стоят на `±1.5` именно для того, чтобы при `width=2.0` в кадре всё ещё что-то было.
>
> Метка ширины прикреплена к нижнему краю кадра обзора и масштабируется вместе с шириной кадра, поэтому она всегда выглядит одинаково по размеру на экране, как бы вы ни масштабировали.

Три ширины кадра обзора дают три визуально разных кадра; в каждом клипе `move_to(a)` перемещает только центр, а `Restore` сбрасывает и масштаб, и центр.

---

См. также: [MovingCamera](../Камеры/02-MovingCamera-подвижная-камера.md), [ZoomedScene](03-ZoomedScene-сцена-увеличения-картинка-в-картинке.md), [Основы Scene](../Сцены/01-Основы-сцены.md)
