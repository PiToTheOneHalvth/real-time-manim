# Проигрывание и ожидание: семейство play / wait

Ядро управления анимацией. В RTM воспроизведение всегда записывается как `win.play(...)`, а ожидания лучше всего записывать как `win.play(Wait(...))`. Формы manim `self.wait` / `self.pause` / `self.wait_until` тоже работают, но сначала нужно связать `self.play` с `win.play`.

## Параметры

### `Scene.play` (форма RTM: `win.play(...)`)

```python
def play(self, *args: Animation | Mobject | _AnimationBuilder, subcaption: str | None = None, subcaption_duration: float | None = None, subcaption_offset: float = 0, **kwargs: Any) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*args` | `Animation \| Mobject \| _AnimationBuilder` | — | анимации для проигрывания; допускается несколько (**проигрываются параллельно**, общая длительность равна наибольшему `run_time`); построители `.animate...` разрешаются автоматически |
| `subcaption` | `str \| None` | `None` | текст субтитра: субтитр этого play записывается от «времени старта play + `subcaption_offset`»; по завершении записи рядом с выходным mp4 автоматически создаётся `.srt` с тем же именем (см. [Субтитры и звук](04-Разделы-субтитры-и-звук.md)) |
| `subcaption_duration` | `float \| None` | `None` | как долго показывается субтитр (в секундах); если не указано — фактическая длительность этого play |
| `subcaption_offset` | `float` | `0` | начальное смещение (в секундах): время субтитра = время старта play + это смещение |
| `**kwargs` | `Any` | — | распознаются только два: `run_time=seconds` (переопределяет длительность каждой анимации в этом play), `rate_func=function` (переопределяет кривую скорости); на остальные ключевые слова выводится предупреждение, а не молчаливое проглатывание |

> **Возвращает**: ничего. В RTM оконный метод — `win.play(...)`; если ваш метод сцены внутри вызывает `self.play` (например, `move_camera`, внутреннее воспроизведение `Write`), сначала выполните `self.play = win.play`, чтобы связать его.

#### Пример: параллелизм / run_time / rate_func / `.animate` в `win.play`

Две анимации в одном `play` — это параллельность; `rate_func=linear` — постоянная скорость, а если не указать, по умолчанию используется плавная (медленно на обоих концах, быстро в середине).

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlayDemo(Scene):
    RUN_TIME = 0.6   #длительность анимации: измените на 1.2, чтобы увидеть полускоростную версию

    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать сцену manim с именем "self" к окну RTM с именем "win"
        a = Circle(color=RED).shift(LEFT * 2.5)   #круг слева
        b = Square(color=GREEN).shift(RIGHT * 2.5)   #квадрат справа
        self.add(a, b)   #поместить оба объекта на экран
        win.play(FadeIn(a), FadeIn(b), run_time=self.RUN_TIME)   #несколько анимаций в одном play = проигрываются параллельно
        win.play(a.animate.shift(RIGHT * 1.2), run_time=self.RUN_TIME, rate_func=linear)   #построитель ".animate" + линейная скорость
        win.play(a.animate.shift(LEFT * 1.2), run_time=self.RUN_TIME)   #плавная скорость по умолчанию: медленно на обоих концах, быстро в середине
        win.play(Write(Text("win.play", font_size=42, color=YELLOW).to_edge(DOWN)), run_time=self.RUN_TIME)   #анимация письма Write
        win.play(Wait(0.4))   #подождать 0,0.4 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: сначала он одновременно выполняет `FadeIn` для круга и квадрата (две анимации в одном `play` = параллельно, общая длительность равна `RUN_TIME`); затем с помощью `.animate` двигает круг вправо с постоянной скоростью и обратно с плавной скоростью по умолчанию — одинаковое смещение, разные кривые скорости; наконец `Write` пишет строку текста, а затем ожидание 0,4 секунды для завершения.

Увеличьте `RUN_TIME`, и все четыре анимационных сегмента замедлятся вместе.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-play.mp4" controls width="560"></video>

> Примечание: `run_time` / `rate_func` — общие параметры этого play и переопределяют настройки **каждой** анимации; чтобы задать двум анимациям разные длительности, разделите их на два вызова `win.play`. Доступные кривые `rate_func` см. в [Кривые скорости](../../08-Утилиты/02-Rate-functions.md).

### Ожидание: `Wait` / `Scene.wait` / `Scene.pause` / `Scene.wait_until`

```python
# Wait из RTM (импортируется из real_time_manim.vulkan_bind), те же параметры, что у Wait в manim
class Wait(Animation):
    def __init__(self, run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs):
        ...

# формы ожидания manim (внутри все становятся одним воспроизведением, поэтому сначала свяжите self.play = win.play)
def wait(self, duration: float = DEFAULT_WAIT_TIME, stop_condition: Callable[[], bool] | None = None, frozen_frame: bool | None = None) -> None:
    ...
def pause(self, duration: float = DEFAULT_WAIT_TIME) -> None:
    ...
def wait_until(self, stop_condition: Callable[[], bool], max_time: float = 60) -> None:
    ...
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | длительность ожидания (в секундах); должна быть > 0, запись 0 или отрицательного значения сразу вызывает `ValueError`, как в manim (см. `validate_run_time`). Предпочтительнее `win.play(Wait(0.5))` (`Wait` из RTM); `self.wait(0.5)` эквивалентно |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | вычисляется каждый кадр: функция условия вызывается один раз после отрисовки каждого кадра, и если она истинна, ожидание завершается досрочно (тот же момент проверки, что и в manim). Примечание: действует только при прямом воспроизведении (`play` / `wait`); извлечение кадров с произвольным доступом (`FrameServer`) всё равно рендерит полную длительность. Если функция условия выбрасывает исключение, ожидание завершается корректно, а не обрушивает весь play. Взаимоисключающе с `frozen_frame=True`; передача обоих вызывает `ValueError` (та же ошибка, что и в manim) |
| `frozen_frame` | `bool \| None` | `None` | управляет тем, «заморожена» ли картинка или «шагает» во время ожидания: `True` = в течение всего ожидания updater-ы не запускаются и картинка заморожена (`self.pause` — это ровно оно); `False` = updater-ы в сцене по-прежнему запускаются кадр за кадром; `None` (по умолчанию) решает автоматически — заморожено, когда нет updater-а, функции обновления уровня сцены или `stop_condition`, иначе шагает. Те же правила, что в manim |
| `max_time` | `float` | `60` | только для `wait_until`: верхняя граница длительности ожидания; если `stop_condition` становится истинным раньше, ожидание останавливается, не достигая этой границы |

#### Пример: четыре способа ожидания

`win.play(Wait(...))`, `self.wait` и `self.pause` ведут себя одинаково (замороженная картинка, честная длительность). Условие `self.wait_until` вычисляется каждый кадр и завершается досрочно, как только становится истинным — `lambda: True` истинно уже после первого кадра, поэтому ожидание отрисовывает лишь один дополнительный кадр.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    FLAVOR = "play_wait"   #форма ожидания: четыре варианта, см. подклассы ниже

    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   #self.wait / self.pause / self.wait_until внутри вызывают self.play, поэтому сначала свяжите его
        tag = Text(self.FLAVOR, font_size=40, color=YELLOW).to_edge(UP)   #показать текущую форму в верхней части экрана
        sq = Square(color=BLUE).shift(DOWN)   #неподвижный квадрат, чтобы было видно, что картинка во время ожидания действительно не двигается
        self.add(tag, sq)   #добавить подпись и квадрат в сцену
        win.play(FadeIn(sq), run_time=0.3)   #сначала плавное появление за 0,4.6 с
        if self.FLAVOR == "play_wait":
            win.play(Wait(0.5))   #форма RTM: win.play(Wait(секунды))
        elif self.FLAVOR == "self_wait":
            self.wait(0.5)   #форма manim: перенаправляется через self.play, ждёт 0,7.0 с
        elif self.FLAVOR == "self_pause":
            self.pause(0.3)   #пауза, замораживающая картинку, ждёт 0,4.6 с
        else:
            self.wait_until(lambda: True, max_time=0.3)   #условное ожидание; условие истинно после первого кадра, поэтому ожидание заканчивается сразу
        win.close()   #закрыть окно RTM






```

Что делает этот код: в верхней части экрана показывается, какая форма ожидания используется, квадрат плавно появляется за 0,3 секунды, затем по `FLAVOR` выбирается одно из четырёх ожиданий, во время которого картинка полностью заморожена.

Четыре видеосегмента идут в таком порядке:

- `win.play(Wait(0.5))` (48 кадров = 18 кадров появления + 30 кадров ожидания)
- `self.wait(0.5)` (48 кадров)
- `self.pause(0.3)` (36 кадров)
- `self.wait_until(lambda: True, max_time=0.3)` (19 кадров = 18 кадров появления + 1 кадр ожидания)

Условие последнего сегмента вычисляется каждый кадр и истинно после первого кадра, поэтому ожидание заканчивается, когда большая часть `max_time` ещё не истекла — это и есть ровно использование «ждать до некоторого условия».

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-wait.mp4" controls width="560"></video>

> Примечание: три подводных камня.
>
> - ① `self.wait` / `self.pause` / `self.wait_until` внутри вызывают `self.play`; забудьте про `self.play = win.play`, и они пойдут по собственному пути рендеринга manim, так что картинка не появится в окне RTM.
> - ② В семействе ожиданий только `win.play(Wait(...))` использует `Wait` из RTM; `self.wait` и компания используют `Wait` из manim, который несёт пустой `Mobject` и при каждом ожидании вталкивает один пустой объект в `scene.mobjects` (на картинку не влияет, но `len(self.mobjects)` становится больше).
> - ③ `stop_condition` вычисляется кадр за кадром только при прямом воспроизведении: извлечение кадров с произвольным доступом (`FrameServer` / `render_at`) всё равно рендерит полную длительность, так что не используйте его как синхронизацию событий, безопасную для произвольного доступа.

### `Scene.add_updater` / `Scene.remove_updater`

```python
def add_updater(self, func: Callable[[float], None]) -> None:
def remove_updater(self, func: Callable[[float], None]) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `func` | `Callable[[float], None]` | — | функция обновления уровня сцены, вызываемая каждый кадр с интервалом кадра `dt`; она выполняется после того, как отработали все updater-ы уровня mobject (тот же порядок, что в manim). `remove_updater` убирает её из списка, и сразу после этого она перестаёт выполняться |

Updater-ы уровня mobject (`mobject.add_updater`) тоже запускаются каждый кадр, см. [Updater-ы](../../02-Mobject/08-Updaters-методы-Mobject.md); обе формы можно смешивать.

#### Пример: updater уровня сцены против уровня mobject

В одном и том же `wait` синий квадрат (updater уровня mobject) и красный квадрат (updater уровня сцены) движутся вверх вместе со своими подписями; после удаления updater-ов во втором `wait` останавливаются и квадраты, и подписи.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать сцену manim с именем "self" к окну RTM с именем "win"
        self.play = win.play   #метод сцены внутри вызывает self.play, поэтому сначала свяжите его
        mob = Square(color=BLUE).shift(LEFT * 3 + DOWN * 2)   #квадрат, управляемый updater-ом уровня mobject
        via_scene = Square(color=RED).shift(RIGHT * 3 + DOWN * 2)   #квадрат, управляемый updater-ом уровня сцены
        lbl1 = Text("mobject.add_updater", font_size=24, color=BLUE).next_to(mob, UP, buff=0.35)   #put both squares on screen
        lbl2 = Text("scene.add_updater", font_size=24, color=RED).next_to(via_scene, UP, buff=0.35)   #label on the left
        self.add(mob, via_scene, lbl1, lbl2)   #label on the right
        mob.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #mobject level: moves up 1.8 units per second by time (frame-rate independent)
        lbl1.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #caption follows the square so it isn't covered

        def scene_updater(dt):   #уровень сцены: RTM запускает его каждый кадр
            via_scene.shift(UP * 1.8 * dt)
            lbl2.shift(UP * 1.8 * dt)   #caption moves with the square

        self.add_updater(scene_updater)   #зарегистрировать функцию на сцене
        win.play(Wait(0.5))   #подождать 0,5 с: синий квадрат и его подпись движутся вверх, красный квадрат и его подпись тоже
        self.remove_updater(scene_updater)   #remove the scene-level updater (the red square and right caption stop together)
        mob.clear_updaters()   #remove the mobject-level updater, the blue square stops
        lbl1.clear_updaters()   #also remove the left caption's updater so it does not keep drifting after its square stops
        win.play(Wait(0.5))   #wait another 0.5s: neither square nor caption moves
        win.close()   #закрыть окно RTM
```

Что делает этот код: он помещает по квадрату с каждой стороны; у левого есть updater уровня mobject (`shift(UP * 1.8 * dt)`, 1,8 единицы в секунду), а правый регистрирует ту же логику на сцене через `self.add_updater`.

В течение первого ожидания длиной 0,5 секунды оба квадрата и их подписи синхронно поднимаются на 0,9 единицы — скорость умножена на `dt`, поэтому не зависит от частоты кадров; оба вида updater-ов запускаются RTM каждый кадр, причём updater уровня сцены выполняется после updater-а уровня mobject (как в manim). После удаления updater-а сцены, updater-а квадрата и updater-а левой подписи оба квадрата и обе подписи неподвижны во время второго ожидания — левая подпись больше не продолжает уползать вверх после остановки своего квадрата.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-updater.mp4" controls width="560"></video>

> Примечание: сигнатура функции updater-а уровня mobject — на ваш выбор: `func()`, `func(m)`, `func(m, dt)` все работают (различаются по числу параметров); дочерние объекты, вложенные в `VGroup`, тоже запускаются по одному.
>
> Updater уровня сцены всегда принимает один параметр `dt`, и изменение других объектов внутри updater-а тоже работает нормально.

### `Scene.validate_run_time`

```python
@classmethod
def validate_run_time(cls, run_time: float, method: Callable[[Any], Any], parameter_name: str = "run_time") -> float:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `run_time` | `float` | — | проверяемая длительность (в секундах); должна быть положительной, иначе вызывается `ValueError` |
| `method` | `Callable` | — | метод, показываемый в сообщении об ошибке (например, `self.play`) |
| `parameter_name` | `str` | `"run_time"` | имя параметра, показываемое в сообщении об ошибке |

Возвращает прошедший проверку `float` (о значении короче одного кадра выводится предупреждение, и оно прижимается к одному кадру).

`win.play` **теперь** вызывает его за вас: запись `run_time` равным 0 или отрицательным сразу вызывает `ValueError` (дружественная ошибка manim), о значении короче одного кадра выводится предупреждение, и оно прижимается к одному кадру; `wait` / `wait_until` тоже проходят через `play` и защищены так же. Его можно вызывать и вручную при написании собственного класса анимации, которому нужно проверять длительность; без видео.

---

См. также: [Основы сцены](01-Основы-сцены.md) · [Субтитры и звук](04-Разделы-субтитры-и-звук.md) · [Параметры play и wait](../../03-Анимации/Общее/02-Параметры-Scene.play-wait-pause-wait_until.md) · [Updater-ы](../../02-Mobject/08-Updaters-методы-Mobject.md) · [Методы записи](../../00-Начало-работы/03-Методы-записи.md)
