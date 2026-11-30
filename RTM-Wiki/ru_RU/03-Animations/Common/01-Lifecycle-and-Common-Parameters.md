# Жизненный цикл анимации и общие параметры конструктора

Каждый класс анимации (`Create`/`FadeIn`/…) наследует четырёхфазный жизненный цикл `Animation` и разделяет один набор общих параметров конструктора; `win.play(...)` в RTM принимает эти именованные аргументы. Разберитесь в этих двух вещах — и многие «почему» объяснятся сами собой.

## Параметры

### `Animation` (базовый класс анимации: жизненный цикл + общие параметры конструктора)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,
          reverse_rate_function=False, name=None, remover=False,
          suspend_mobject_updating=True, introducer=False, use_override=True)
```

Каждый объект анимации проходит четыре фазы за один `win.play(...)`; **вам не нужно переопределять их**, но понимание этих фаз объясняет множество «почему»:

| Фаза | Когда | Что делает |
| --- | --- | --- |
| `begin()` | однократная инициализация перед воспроизведением | сохраняет `starting_mobject = mobject.copy()`, строит целевой объект и при необходимости приостанавливает updater (когда `suspend_mobject_updating=True`) |
| `interpolate(alpha)` | вызывается один раз за кадр, `alpha` 0 → 1 | собственно интерполяция; здесь действуют и `rate_func`, и `lag_ratio` (`get_sub_alpha()` вычисляет собственный прогресс каждого submobject) |
| `finish()` | когда воспроизведение заканчивается | принудительно вызывает `interpolate(1)` и восстанавливает updater |
| `_setup_scene()` / `clean_up_from_scene(scene)` | перед началом / после завершения | добавляет mobject **introducer** в сцену перед началом; удаляет mobject **remover** из сцены после завершения |

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject \| None` | `None` | анимируемый объект; **что можно передать**: любой `Mobject`. При `None` используется пустой `Mobject` (обычно его передают для всего, кроме `Wait`/`Add`) |
| `run_time` | `float` | `1.0` | общая длительность анимации (в секундах). **Что можно передать**: любое положительное число. **Собственные классы RTM не выполняют проверку при создании** (значение сохраняется напрямую; отрицательное/0 не вызывает ошибку); **версия ManimCE** выбрасывает `ValueError("The run_time of Animation cannot be negative...")` при создании (`0` не вызывает ошибку). Запасной механизм RTM находится в `win.play`: он выбрасывает `ValueError` для **всего play, у которого суммарный `run_time <= 0`** (`window/play.py:_validate_play_run_time`, что соответствует `Scene.validate_run_time` в CE), а положительное значение меньше одного кадра повышается до одного кадра с предупреждением |
| `lag_ratio` | `float` | `0.0` | коэффициент запаздывания submobject: прогресс submobject `i` = `rate_func`, применённая к `alpha*full_length - i*lag_ratio`, где `full_length = (n-1)*lag_ratio + 1`; он не меняет общую длительность, а только перераспределяет её между `n` submobject |
| `rate_func` | `Callable` | `smooth` | rate function, которая определяет отображение «прогресс ↔ время». **Что можно передать**: `linear`, `smooth`, `there_and_back`, `rush_into`, `rush_from`, `double_smooth`, `exponential_decay`, … (см. [Rate functions](../../08-Utilities/02-Rate-Functions.md)) |
| `reverse_rate_function` | `bool` | `False` | `True` обращает rate function (ощущение «перемотки назад»). **Не рекомендуется** использовать в качестве `remover`/`introducer`: это не меняет эти два флага |
| `name` | `str \| None` | `None` | имя, отображаемое в журнале рендеринга, по умолчанию `<class name>(<Mobject name>)`. **Не рекомендуется менять**: оно влияет только на журнал, изображение не меняется |
| `remover` | `bool` | `False` | `True` удаляет mobject из сцены по завершении воспроизведения |
| `introducer` | `bool` | `False` | `True` добавляет mobject в сцену перед воспроизведением |
| `suspend_mobject_updating` | `bool` | `True` | приостанавливает собственный updater mobject во время анимации (чтобы updater не перезаписывал интерполяцию). **Не рекомендуется менять**: для mobject без updater оба значения дают идентичное изображение |
| `use_override` | `bool` | `True` | использовать ли переопределённую версию, если тип mobject переопределил этот класс анимации с помощью `override_animation`. Механизм переопределения подключён (`Animation.__new__` обращается к реестру переопределений, `animation_override_for` поддерживает запасной вариант с тем же именем в разных пространствах имён, а `False` сохраняет исходный класс анимации). **Не рекомендуется менять**: в повседневной работе это не понадобится |

> **Возвращает**: экземпляр `Animation`; передайте его напрямую в `win.play(...)`.

### `Animation.set_default`

```python
@classmethod
def set_default(cls, **kwargs) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | значения по умолчанию для массового переопределения (например, `run_time=2, rate_func=linear`); **что можно передать**: любой параметр конструктора из таблицы выше. Действует глобально, и **не рекомендуется** менять его в библиотечном коде; вызов без аргументов `set_default()` восстанавливает исходные значения по умолчанию |

> **Возвращает**: ничего (изменяет значения по умолчанию конструктора этого класса анимации на месте).

### `set_rate_func` (цепочный метод)

```python
def set_rate_func(self, rate_func: Callable[[float], float]) -> "Animation":
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | — | новая rate function (например, `linear`). Возвращает `self`, поэтому цепочка продолжается |

> **Возвращает**: `self` (изменяет `rate_func` на месте и возвращает себя). Цепочные методы, такие как `set_run_time` / `get_run_time` / `get_rate_func` / `set_name` / `is_introducer` / `is_remover` / `copy`, реализованы в собственном `Animation` RTM (тест `tests/test_gap_wait_timeline.py`).

#### Пример: общие параметры конструктора Animation по одному

Он явно передаёт параметры конструктора по одному: `run_time` / `lag_ratio` / `rate_func` / `reverse_rate_function` / `introducer` / `remover`, а также массовые значения по умолчанию `set_default` и цепочный метод `set_rate_func`.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Rotate,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_Lifecycle_and_Common_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w / h / hidden
        win.scene = self                          # параметр win.scene

        title = Text("01-Animation lifecycle and common parameters", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # —— подпись на экране: параметры конструктора, общие для всех анимаций ——
        s1 = Text("Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,", font_size=28, color=GREY_B)
        s2 = Text("           reverse_rate_function=False, name=None, remover=False,", font_size=28, color=GREY_B)
        s3 = Text("           introducer=False, use_override=True)", font_size=28, color=GREY_B)
        sig = VGroup(s1, s2, s3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.0)
        win.play(FadeIn(sig, shift=DOWN), run_time=0.5)

        # —— Шаг 1: run_time + rate_func ——
        l1 = Text("Create(sq, run_time=1.4, rate_func=linear)", font_size=30, color=GREY_B)
        l1.next_to(sig, DOWN, buff=0.35)
        sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.4 + DOWN * 2.4)
        ci = Circle(radius=0.62, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.4)
        tri = Triangle(color=ORANGE).scale(0.75).set_fill(ORANGE, 0.5).shift(RIGHT * 3.4 + DOWN * 2.4)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.4)
        win.play(Create(sq, run_time=1.4, rate_func=linear))    # параметры run_time / rate_func

        # —— Шаг 2: lag_ratio: Write с задержкой по глифам ——
        win.play(FadeOut(l1), run_time=0.3)
        l2 = Text("Write(txt, lag_ratio=0.5, run_time=1.6)", font_size=30, color=GREY_B)
        l2.next_to(sig, DOWN, buff=0.35)
        txt = Text("lag_ratio", font_size=40, color=YELLOW).shift(DOWN * 2.4)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.4)
        win.play(Write(txt, lag_ratio=0.5, run_time=1.6))       # параметр lag_ratio (глифы записываются по одному)
        win.play(FadeOut(VGroup(l2, txt)), run_time=0.3)

        # —— Шаг 3: introducer / remover: два хука жизненного цикла для входа в сцену и выхода из неё ——
        l3 = Text("FadeIn(sq2, introducer=True) / FadeOut(sq2, remover=True)",
                  font_size=30, color=GREY_B).next_to(sig, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.5).shift(DOWN * 2.4)
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(FadeIn(sq2, introducer=True, shift=UP, run_time=0.9))   # параметр introducer
        win.play(Wait(0.3))
        win.play(FadeOut(sq2, remover=True, run_time=0.9))               # параметр remover

        # —— Шаг 4: reverse_rate_function: перемотка назад ——
        win.play(FadeOut(l3), run_time=0.3)
        l4 = Text("Rotate(tri, PI/2, reverse_rate_function=True)", font_size=30, color=GREY_B)
        l4.next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.4)
        win.play(Rotate(tri, PI / 2, reverse_rate_function=True,
                        run_time=1.2, rate_func=linear))        # параметр reverse_rate_function (перематывает с PI/2 обратно к 0)
        win.play(FadeOut(l4), run_time=0.3)

        # —— Шаг 5: массовые значения по умолчанию set_default + цепочный метод set_rate_func ——
        l5 = Text("Rotate.set_default(run_time=1.2, rate_func=linear)", font_size=30, color=GREY_B)
        l6 = Text("  ->  win.play(Rotate(ci, PI/2))   # 1.2s linear from the defaults", font_size=28, color=GREY_B)
        l7 = Text("rot.set_rate_func(linear)  # chained method on RTM's Animation", font_size=28, color=GREY_B)
        sig5 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.4)
        Rotate.set_default(run_time=1.2, rate_func=linear)      # Animation.set_default(**kwargs)
        win.play(Rotate(ci, PI / 2))                            # параметры run_time=1.2 / rate_func=linear (из значений по умолчанию)
        Rotate.set_default()                                    # вызов без аргументов для восстановления значений по умолчанию
        rot = Rotate(ci, -PI / 2, run_time=0.8)
        rot.set_rate_func(linear)                               # метод set_rate_func
        win.play(rot)

        win.play(FadeOut(VGroup(title, sig, sq, ci, tri, sig5)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Lifecycle_and_Common_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Lifecycle-and-Common-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Что делает этот код: он начинается с записи заголовка и всей сигнатуры `Animation(...)`, затем демонстрирует в пять шагов —

- ① `Create(sq, run_time=1.4, rate_func=linear)` — длительность, отличная от значения по умолчанию, плюс постоянная скорость;
- ② `Write(txt, lag_ratio=0.5, run_time=1.6)` — с задержкой по глифам, записывается символ за символом;
- ③ `FadeIn(sq2, introducer=True)` / `FadeOut(sq2, remover=True)` — проходит через два хука входа в сцену и выхода из неё;
- ④ `Rotate(tri, PI/2, reverse_rate_function=True)` — поворачивает обратно из конечной точки;
- ⑤ `Rotate.set_default(run_time=1.2, rate_func=linear)` заставляет последующий `Rotate(ci, PI/2)` выполняться линейно в течение 1.2 секунды без каких-либо аргументов; в конце `set_default()` восстанавливает значения по умолчанию, а `set_rate_func(linear)` вручную меняет rate function для сравнения.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/01-Lifecycle-and-Common-Parameters.mp4" controls width="560"></video>

> Примечание:
>
> - `FadeOut` внутри фиксирует `remover=True` (передавать его или нет — без разницы).
> - `FadeIn`'s `introducer` **не фиксируется** в RTM: по умолчанию он равен `False`, и явная передача `introducer=True` принимается. Чтобы продемонстрировать «introducer/remover на любой анимации», надёжнее передать его в `Create` / пользовательскую анимацию.
> - `set_default` — это глобальный переключатель уровня класса; не забудьте восстановить его после использования.

Не продемонстрировано:

- `name` — влияет только на repr/журнал рендеринга, изображение не меняется;
- `suspend_mobject_updating` — нет видео: для mobject без updater значения True/False дают идентичное изображение;
- `use_override` — механизм переопределения подключён (реестр `override_animation` + запасной вариант `animation_override_for` с тем же именем в разных пространствах имён, `use_override=False` сохраняет исходный класс), но всё равно не продемонстрирован: требуется пользовательский подкласс `Mobject`, а видимой разницы в параметрах нет;
- `set_run_time` / `set_name` / `get_run_time` / `get_rate_func` / `is_introducer` / `is_remover` / `copy` — реализованы (тест `tests/test_gap_wait_timeline.py`), но всё равно не продемонстрированы: это чистый доступ к атрибутам, без разницы в изображении.

---

См. также: [параметры play и wait](02-play-and-wait-Parameters.md) · [синтаксис .animate](03-animate-Syntax.md) · [Семейство Fade](../Fades/01-The-Fade-Family.md)