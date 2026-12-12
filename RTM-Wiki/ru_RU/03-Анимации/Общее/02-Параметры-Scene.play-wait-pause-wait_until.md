# Параметры Scene.play / wait / pause / wait_until

Точка входа, которая управляет каждой анимацией. Сцена RTM не использует рендерер manim; воспроизведение единообразно записывается как `win.play(...)`, а для ожидания рекомендуемая форма — `win.play(Wait(...))`.

## Параметры

### `Scene.play` (форма RTM: `win.play(...)`)

```python
Scene.play(*anims, subcaption=None, subcaption_duration=None, subcaption_offset=0, **kwargs)
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*anims` | `Animation` / конструктор `.animate` | — | может быть **несколько объектов анимации** (воспроизводятся параллельно, общая длительность = наибольший `run_time`), либо конструктор `.animate`. **Не принимает** непосредственно переданный метод (`win.play(sq.shift, RIGHT)` вызывает `TypeError`), а также mobject без обёртки |
| `subcaption` | `str \| None` | `None` | субтитр уровня play: `win.play` в RTM собирает текст субтитров в памяти в паре с `subcaption_duration`; по окончании записи `export_srt()` автоматически записывает `.srt` рядом с mp4 (демонстрация в [Субтитры и звук](../../01-Сцены-и-Камеры/Сцены/04-Разделы-субтитры-и-звук.md)). Прямой вызов `Scene.add_subcaption` пишет в то же хранилище и также попадает в `.srt` (проверено 2026-10-19, `tests/test_wiki_marked_gaps.py`) |
| `subcaption_duration` | `float \| None` | `None` | сколько секунд держится каждый субтитр (используется с `subcaption`; видео на этой странице нет) |
| `subcaption_offset` | `float` | `0` | смещение субтитра в секундах относительно начала анимации (как указано выше) |
| `**kwargs` | `Any` | — | ключевые слова, которые действуют: `run_time=` переопределяет длительность **каждой** анимации в этом play, `rate_func=` переопределяет кривую rate (setattr для каждого экземпляра анимации), а `path_arc=` / `path_arc_axis=` / `path_arc_centers=` / `path_func=` (с 2026-10-17; `apply_*` из manim распространяет угол дуги через `play(...)`). Другие ключевые слова (например, `lag_ratio=` уровня play) **не поддерживаются**: теперь они выводят явное предупреждение (с указанием нераспознанного элемента + "RTM does not support this parameter") вместо тихого проглатывания; задавайте каскадное смещение в конструкторе анимации или в `AnimationGroup` |

> **Возвращает**: ничего. Ключевой момент: общая длительность одного `play` = `max(anim.run_time)`; можно воспроизвести список/генератор сразу: `win.play(*[FadeIn(m) for m in mobs])`.

### `Wait` / `Scene.wait`

```python
# RTM's wait animation (imported from real_time_manim.vulkan_bind); the same parameters as manim's Wait
Wait(run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs)

def wait(self, duration=DEFAULT_WAIT_TIME, stop_condition=None, frozen_frame=None) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | длительность ожидания в секундах. **Что можно передать**: любое положительное число; рекомендуемая форма — `win.play(Wait(1.2))`, а `Scene.wait(1.2)` эквивалентен (внутри он воспроизводит `Wait`) |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | вычисляется каждый кадр: вызывается один раз после отрисовки каждого кадра; когда условие истинно, ожидание завершается досрочно. Взаимоисключающий с `frozen_frame=True`; при передаче обоих возникает `ValueError`. См. [Play и wait (глава Scene)](../../01-Сцены-и-Камеры/Сцены/03-Проигрывание-и-ожидание-семейство-play-wait.md) |
| `frozen_frame` | `bool \| None` | `None` | `True` = во время ожидания updater'ы вообще не продвигаются, а изображение заморожено; `False` = покадровое продвижение как обычно; `None` (по умолчанию) выбирается автоматически — замораживает, если updater'ов нет, иначе продвигает покадрово |

> **Возвращает**: ничего.

### `Scene.pause` / `Scene.wait_until`

```python
def pause(self, duration=DEFAULT_WAIT_TIME) -> None:
def wait_until(stop_condition, max_time=60) -> None:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `duration` (pause) | `float` | `1.0` | `pause` = `wait(..., frozen_frame=True)`: принудительная пауза на неподвижном кадре, во время которой updater'ы не продвигаются, а изображение заморожено |
| `stop_condition` (wait_until) | `Callable[[], bool]` | — | вычисляется каждый кадр; когда условие истинно, ожидание немедленно завершается (не достигая `max_time`). Действует только при воспроизведении вперёд; при произвольном извлечении кадров всё равно рендерится полная длительность |
| `max_time` | `float` | `60` | верхняя граница ожидания; если `stop_condition` срабатывает раньше, эта длительность не достигается |

> **Возвращает**: ничего.

#### Пример: параллельные/переопределяющие параметры win.play и Wait

Один `play` воспроизводит несколько анимаций; параметры уровня play `run_time=1.6` / `rate_func=linear` поочерёдно применяются через setattr к каждой анимации; затем список распаковывается с помощью `win.play(*[FadeIn(m) for m in dots])`. Наконец, `win.play(Wait(1.2))` удерживает неподвижность 1,2 секунды.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    PURPLE,
    RED,
    RIGHT,
    UP,
    YELLOW,
    Circle,
    Dot,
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
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_02_play_and_wait_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w / h / hidden
        win.scene = self                          # параметр win.scene

        title = Text("02-Scene.play / wait parameters (win.play equivalent)", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # —— Шаг 1: один play с несколькими анимациями + run_time / rate_func уровня play ——
        l1 = Text("win.play(Create(sq), FadeIn(ci, scale=0.5),", font_size=30, color=GREY_B)
        l2 = Text("         run_time=1.6, rate_func=linear)   # setattr on each", font_size=30, color=GREY_B)
        sig1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 2.4 + DOWN * 2.0)
        ci = Circle(radius=0.68, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 2.4 + DOWN * 2.0)
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.4)
        win.play(
            Create(sq),                          # параметр *anims: Create
            FadeIn(ci, scale=0.5),               # параметр *anims: FadeIn(scale)
            run_time=1.6,                        # параметр **kwargs: run_time (обе анимации растягиваются до 1.6 с)
            rate_func=linear,                    # параметр **kwargs: rate_func
        )
        win.play(FadeOut(VGroup(sig1, sq, ci)), run_time=0.4)

        # —— Шаг 2: распаковка списка: win.play(*[FadeIn(m) for m in dots]) ——
        l3 = Text("win.play(*[FadeIn(m, shift=DOWN) for m in dots])",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        cols = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE]
        dots = VGroup(*[Dot(radius=0.16, color=c).shift(LEFT * 5 + RIGHT * 2 * i + DOWN * 1.9)
                        for i, c in enumerate(cols)])
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(*[FadeIn(m, shift=DOWN) for m in dots])          # параметр *anims (список/генератор распакован)
        win.play(Wait(0.4))
        win.play(FadeOut(VGroup(l3, dots)), run_time=0.4)

        # —— Шаг 3: Wait(duration): ≈ Scene.wait(duration) ——
        l4 = Text("win.play(Wait(1.2))   #  ≡  self.wait(1.2)", font_size=30, color=GREY_B)
        l4.to_edge(UP).shift(DOWN * 1.05)
        tr = Triangle(color=ORANGE).scale(0.8).set_fill(ORANGE, 0.5).shift(DOWN * 1.9)
        txt = Text("still for 1.2 seconds", font_size=30, color=GREY_B).next_to(tr, DOWN, buff=0.45)
        win.play(FadeIn(l4, shift=DOWN), FadeIn(tr), FadeIn(txt), run_time=0.4)
        win.play(Wait(1.2))                                        # параметр duration=1.2
        win.play(Wait(0.4))

        win.play(FadeOut(VGroup(title, l4, tr, txt)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_play_and_wait_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-play-and-wait-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Что делает этот код: три шага —

- ① один `win.play` одновременно выполняет `Create(sq)` и `FadeIn(ci, scale=0.5)`, а параметры уровня play `run_time=1.6, rate_func=linear` растягивают обе анимации до 1,6 секунды с постоянной скоростью (эффект setattr для каждой);
- ② распаковка списка одновременно проявляет шесть цветных точек (`*anims` принимает генератор/список);
- ③ размещаются треугольник и подпись "still for 1.2 seconds", а `win.play(Wait(1.2))` ждёт полные 1,2 секунды, при этом изображение вообще не движется.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/02-play-and-wait-Parameters.mp4" controls width="560"></video>

> Примечание: среди ключевых слов `win.play(...)` действуют `run_time` / `rate_func`, а также `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` (с 2026-10-17; `apply_*` из manim использует их для передачи угла дуги). Другие ключевые слова выводят явное предупреждение "RTM does not support this parameter" (больше не проглатываются молча) — если вы видите это предупреждение, проверьте, не задали ли вы параметр на уровне play по ошибке.
>
> Используйте `Wait` из `real_time_manim.vulkan_bind`, а не `Wait` из manim.

> **Обновление от 2026-10-16**:
>
> - три параметра `subcaption` уровня play подключены (сбор в памяти + `export_srt()`, который записывает `.srt` рядом с mp4 по окончании записи; прямой вызов `Scene.add_subcaption` пишет в то же хранилище, проверено 2026-10-19);
> - нераспознанные ключевые слова уровня play теперь выводят явное предупреждение вместо тихого игнорирования;
> - `Scene.pause` (= `wait(..., frozen_frame=True)`, настоящий неподвижный кадр) и `Scene.wait_until` (условие вычисляется каждый кадр и прерывает ожидание, когда истинно) оба реализованы.

Не продемонстрировано:

- `subcaption` / `subcaption_duration` / `subcaption_offset` — три параметра уровня play поддерживаются (сбор в памяти + `export_srt`, который записывает `.srt` рядом с mp4 по окончании записи), здесь не продемонстрированы; см. [Субтитры и звук](../../01-Сцены-и-Камеры/Сцены/04-Разделы-субтитры-и-звук.md); прямой вызов `Scene.add_subcaption` пишет в то же хранилище (проверено 2026-10-19);
- `Scene.pause` / `Scene.wait_until` и `stop_condition` / `frozen_frame` у `Wait` — поддерживаются, здесь не продемонстрированы; см. [Play и wait (глава Scene)](../../01-Сцены-и-Камеры/Сцены/03-Проигрывание-и-ожидание-семейство-play-wait.md);
- `lag_ratio` уровня play — без видео: `win.play` в RTM переопределяет ключевые слова `run_time` / `rate_func` (а с 2026-10-17 — `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func`); при ошибочной передаче выводится предупреждение "RTM does not support this parameter" (больше не молча), а каскадное смещение нужно задавать в конструкторе анимации или в `AnimationGroup`.

---

См. также: [Жизненный цикл и общие параметры](01-Жизненный-цикл-анимации-и-общие-параметры-конструктора.md) · [Синтаксис .animate](03-Синтаксис-.animate-и-generate_target-MoveToTarget.md) · [Play и wait (глава Scene)](../../01-Сцены-и-Камеры/Сцены/03-Проигрывание-и-ожидание-семейство-play-wait.md)
