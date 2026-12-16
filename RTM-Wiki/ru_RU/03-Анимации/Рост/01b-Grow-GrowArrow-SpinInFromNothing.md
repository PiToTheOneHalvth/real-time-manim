# Grow: GrowArrow / SpinInFromNothing

Две специализации семейства Grow: `GrowArrow` выращивает стрелку от её начала к кончику, а `SpinInFromNothing` выращивает объект, пока тот вращается.

## Параметры

### `GrowArrow`

```python
GrowArrow(arrow, point_color=None, **kwargs)
```

Стрелка **растёт от своего начала к кончику**; это стандартный способ вводить стрелки и векторы. Начальное состояние выполняет `scale(0)` и `move_to(arrow.get_start)`, реализуемые каналами рендерера `_grow_scale` / `_grow_point`, поэтому кончик всегда растёт в направлении цели. Наследует `GrowArrow(Animation)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `arrow` | `Arrow` | — (обязательный) | объект-стрелка, который появляется |
| `point_color` | `ParsableManimColor \| None` | `None` | начальный цвет; `None` сохраняет собственный цвет объекта. **принимает** любой цвет |
| `**kwargs` | `Any` | — | общие параметры `Animation` (`run_time=1.0`, `rate_func`…). Не подкласс `Transform`, поэтому `path_arc`/`path_func` проглатываются и ничего не делают |

> **Возвращает**: экземпляр `GrowArrow`.

### `SpinInFromNothing`

```python
SpinInFromNothing(mobject, angle=PI / 2, point_color=None, **kwargs)
```

Растёт **из центра с одновременным вращением**: реализация RTM записывает `_grow_rot = angle * alpha` в рендерер и не использует path-функцию. `angle` — суммарный дополнительный поворот во время роста (`2*PI` = полный оборот). Наследует `SpinInFromNothing(GrowFromCenter) ← GrowArrow(Animation)` (цепочка, родная для RTM).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательный) | объект, который появляется |
| `angle` | `float` | `PI / 2` | суммарный дополнительный поворот во время роста. **принимает** любое значение в радианах (`2*PI` — полный оборот, `PI/2` — только 90°) |
| `point_color` | `ParsableManimColor \| None` | `None` | начальный цвет; `None` сохраняет собственный цвет объекта |
| `**kwargs` | `Any` | — | общие параметры `Animation`. Версия, родная для RTM, **вообще не имеет параметра `path_func`** (вращение выполняется каналом `_grow_rot`, а не интерполяцией пути), поэтому передача `path_func=` просто проглатывается `**kwargs` и ничего не делает |

> **Возвращает**: экземпляр `SpinInFromNothing`.

#### Пример: стрелка, растущая от начала / вкручивание под двумя углами

`GrowArrow` (`point_color=RED`, стрелка растёт от начала к кончику) и `SpinInFromNothing` (`angle=2*PI` — дополнительный полный оборот + `point_color=BLUE`, для контраста с малым поворотом при значении по умолчанию `angle=PI/2`).

```python
import os
from real_time_manim import (
    BLUE,
    GOLD,
    GREY_B,
    PURPLE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    PI,
    Arrow,
    Circle,
    Scene,
    Star,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowArrow,
    SpinInFromNothing,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01b_Arrows_and_Spin_In(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow: GrowArrow / SpinInFromNothing", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=1.5), run_time=1.5)

        # --- 1. GrowArrow: стрелка растёт от начала к кончику ---
        l1 = Text("GrowArrow(arrow, point_color=RED, run_time=2.6)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        arr = Arrow(ORIGIN + LEFT * 3.2 + DOWN * 1.0, ORIGIN + RIGHT * 1.2 + DOWN * 1.0,
                    buff=0, color=GOLD, stroke_width=6).next_to(l1, DOWN, buff=0.9).shift(LEFT * 1.0)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.9)
        win.play(
            GrowArrow(arr,                          # параметр arrow
                      point_color=RED,              # параметр point_color=RED (красноватая в начале, возвращается к золотому по мере роста)
                      run_time=2.6),                # параметр **kwargs(run_time)
            run_time=2.6,
        )
        win.play(FadeOut(VGroup(l1, arr)), run_time=1.0)

        # --- 2. SpinInFromNothing: рост с вращением (angle не по умолчанию: дополнительный полный оборот) ---
        l2 = Text("SpinInFromNothing(mobject, angle=2*PI, point_color=BLUE)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        star = Star(n=5, outer_radius=1.0, color=PURPLE).next_to(l2, DOWN, buff=0.8).shift(LEFT * 2.2)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.9)
        win.play(
            SpinInFromNothing(                      # параметр mobject
                star,
                angle=2 * PI,                       # параметр angle=2*PI (дополнительный полный оборот во время роста)
                point_color=BLUE,                   # параметр point_color=BLUE
                run_time=3.0),                      # параметр **kwargs(run_time)
            run_time=3.0,
        )
        # для контраста: малый поворот при значении по умолчанию angle=PI/2
        l3 = Text("SpinInFromNothing(mobject, angle=PI/2)   # default angle for comparison",
                  font_size=32, color=GREY_B).next_to(l2, DOWN, buff=1.9).shift(RIGHT * 2.4)
        ci = Circle(radius=0.6, color=GREY_B).next_to(l3, DOWN, buff=0.6)
        win.play(FadeIn(VGroup(l3, ci), shift=DOWN), run_time=0.9)
        win.play(
            SpinInFromNothing(                      # параметр mobject
                ci,
                angle=PI / 2,                       # параметр angle=PI/2 (= значение по умолчанию, только 90°)
                run_time=2.4),                      # параметр **kwargs(run_time)
            run_time=2.4,
        )

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(title, star, l3, ci)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01b_Arrows_and_Spin_In,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Arrows-and-Spin-In.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Что делает этот код: три сегмента по очереди.

- (1) `GrowArrow(arr, point_color=RED, run_time=1.7)` выращивает золотую стрелку от левого начала к правому кончику, с лёгким красным оттенком в начале.
- (2) `SpinInFromNothing(star, angle=2*PI, point_color=BLUE, run_time=1.9)` выращивает фиолетовую звезду, пока та делает полный дополнительный оборот, начиная с синеватого оттенка.
- (3) Контрольная группа `SpinInFromNothing(ci, angle=PI/2, run_time=1.5)` использует угол по умолчанию и поворачивается только на 90°; разница в числе оборотов бросается в глаза с первого взгляда.

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01b-Arrows-and-Spin-In.mp4" controls width="560"></video>

> Примечание:
>
> - `angle` влияет лишь на то, «насколько сильно объект поворачивается во время роста», а не на конечную позу (конечное состояние всегда — собственный угол объекта).
> - Чтобы настроить **путь появления** (влёт по кривой и т. п.), учтите, что собственные `SpinInFromNothing` / `GrowArrow` в RTM **не имеют `path_func`** (они не подклассы `Transform`, поэтому параметр проглатывается); используйте вместо этого `Transform(path_func=...)` или `MoveAlongPath`.

Не демонстрируется:

- `point_color=None`: отдельного клипа нет (значение по умолчанию = сохраняется собственный цвет объекта).
- Пользовательский путь через `path_func`: собственный `SpinInFromNothing` в RTM **не имеет такого параметра** (вращение выполняется через `_grow_rot`, а не интерполяцией пути), поэтому передача ничего не делает; только версия CE использует `spiral_path(angle)`, чтобы занять `path_func`.

Старая формулировка в docstring примеров следует линии CE; авторитетным является таблица параметров на этой странице.

---

См. также: [Семейство Grow (Point / Center / Edge)](01-Grow-семейство-Grow-из-точки-центра-края.md) · [Выделение и вспышки](../Акцентирование-и-выделение/01-Indicate-и-Flash-Indicate-Flash-Blink.md) · [Основы Transform](../Преобразования/01-Ядро-Transform-превращение-A-в-B.md)
