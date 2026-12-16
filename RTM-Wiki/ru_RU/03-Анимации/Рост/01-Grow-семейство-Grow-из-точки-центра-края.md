# Grow: семейство Grow (из точки / центра / края)

В RTM-нативной реализации всё семейство наследуется от `GrowFromPoint(GrowArrow) ← GrowArrow(Animation)`, с одним общим смыслом: **рост из нулевого размера в заданной точке** с возможностью задать начальный цвет через `point_color`. Три представителя отличаются только тем, «откуда растут»: из заданной точки, из собственного центра объекта или из одного края ограничивающего прямоугольника.

## Параметры

### `GrowFromPoint`

```python
GrowFromPoint(mobject, point, point_color=None, **kwargs)
```

Объект появляется масштабированием из **заданной точки** до полного размера (начальное состояние выполняет `scale(0)` для объекта и `move_to(point)`); это общая форма семейства, а `point` может быть координатой или mobject.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательно) | объект, который появляется |
| `point` | `Point3DLike` | — (обязательно) | источник роста. **принимает** массив координат (например, `ORIGIN`) или mobject (берётся его центр) |
| `point_color` | `ParsableManimColor \| None` | `None` | начальный цвет; `None` сохраняет собственный цвет объекта (то же, что не передавать его). **принимает** любой цвет |
| `**kwargs` | `Any` | — | общие параметры `Animation` (`run_time=1.0`, `rate_func`…). RTM-нативное семейство Grow **не является подклассом `Transform`**: переданные `path_arc` / `path_func` поглощаются `**kwargs` и **вообще ничего не делают** — чтобы настроить путь появления, используйте `Transform` или `MoveAlongPath` (см. [Ядро Transform](../Преобразования/01-Ядро-Transform-превращение-A-в-B.md)) |

> **Возвращает**: экземпляр `GrowFromPoint`.

### `GrowFromCenter`

```python
GrowFromCenter(mobject, point_color=None, **kwargs)
```

Растёт из **собственного центра** объекта; одна из самых часто используемых анимаций появления (воспринимается как более основательная, чем `FadeIn`). `point` автоматически подставляется из центра.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательно) | объект, который появляется |
| `point_color` | `ParsableManimColor \| None` | `None` | начальный цвет; `None` сохраняет собственный цвет объекта |
| `**kwargs` | `Any` | — | как в `GrowFromPoint` (`point` автоматически подставляется из центра) |

> **Возвращает**: экземпляр `GrowFromCenter`.

### `GrowFromEdge`

```python
GrowFromEdge(mobject, edge, point_color=None, **kwargs)
```

Растёт из **одного края** ограничивающего прямоугольника объекта (критическая точка в направлении `edge`); хорошо подходит для столбчатых диаграмм и для подписей, разворачивающихся от края.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательно) | объект, который появляется |
| `edge` | `Vector3DLike` | — (обязательно) | направление края, из которого растёт объект. **принимает** векторы направления, такие как `DOWN`/`RIGHT`/`UR` |
| `point_color` | `ParsableManimColor \| None` | `None` | начальный цвет; `None` сохраняет собственный цвет объекта |
| `**kwargs` | `Any` | — | как в `GrowFromPoint` |

> **Возвращает**: экземпляр `GrowFromEdge`.

#### Пример: три источника роста — Point / Center / Edge

`GrowFromPoint` (два источника: координата `point=ORIGIN` и `point=another mobject` / `point_color=RED` и `BLUE`), `GrowFromCenter` (`point_color=GREEN`) и `GrowFromEdge` (`edge=RIGHT` / `point_color=ORANGE`).

```python
import os
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    Dot,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    GrowFromEdge,
    GrowFromPoint,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_The_Grow_Family(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметр w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow family: Point / Center / Edge", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=1.5), run_time=1.5)

        # --- 1. GrowFromPoint: рост из заданной точки (point может быть координатой или mobject) ---
        l1 = Text("GrowFromPoint(mobject, point, point_color, run_time=2.1)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.4, color=BLUE).next_to(l1, DOWN, buff=0.7).shift(LEFT * 2.6)
        anchor = Dot(radius=0.1, color=GREY_B).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 1.4)
        tri = Triangle(color=RED).scale(0.8).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 3.4)
        win.play(FadeIn(VGroup(l1, anchor), shift=DOWN), run_time=0.9)
        win.play(
            GrowFromPoint(                          # параметр mobject=sq
                sq,
                ORIGIN,                              # параметр point=ORIGIN (координата как источник)
                point_color=RED,                     # параметр point_color=RED (источник красный)
                run_time=2.1,                        # параметр **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(
            GrowFromPoint(                          # параметр mobject=tri
                tri,
                anchor,                              # параметр point=another mobject (берётся его центр)
                point_color=BLUE,                    # параметр point_color=BLUE
                run_time=2.1,                        # параметр **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(l1, sq, anchor, tri)), run_time=1.0)

        # --- 2. GrowFromCenter: рост из собственного центра объекта ---
        l2 = Text("GrowFromCenter(mobject, point_color=GREEN, run_time=2.1)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        ci = Circle(radius=0.85, color=GREEN).next_to(l2, DOWN, buff=0.7)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.9)
        win.play(
            GrowFromCenter(                         # параметр mobject
                ci,                                 # (point автоматически подставляется из собственного центра)
                point_color=GREEN,                  # параметр point_color=GREEN
                run_time=2.1,                       # параметр **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(l2, ci)), run_time=1.0)

        # --- 3. GrowFromEdge: рост из одного края ограничивающего прямоугольника ---
        l3 = Text("GrowFromEdge(mobject, edge=RIGHT, point_color=ORANGE)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        rect = (Rectangle(width=3.4, height=1.1, color=ORANGE)
                .next_to(l3, DOWN, buff=0.8))
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)
        win.play(
            GrowFromEdge(                           # параметр mobject
                rect,
                RIGHT,                              # параметр edge=RIGHT (растёт из правого края)
                point_color=ORANGE,                 # параметр point_color=ORANGE
                run_time=2.1,                       # параметр **kwargs(run_time)
            ),
            run_time=2.1,
        )

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(l3, rect)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_The_Grow_Family,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-The-Grow-Family.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Что делает этот код: три сегмента по очереди.

- (1) `GrowFromPoint(sq, ORIGIN, point_color=RED, run_time=1.3)` выращивает синий квадрат из центра кадра (координата как источник) с красным градиентом; затем `GrowFromPoint(tri, anchor, point_color=BLUE, run_time=1.3)` выращивает красный треугольник из серой точки `anchor` (mobject как источник, берётся его центр).
- (2) `GrowFromCenter(ci, point_color=GREEN, run_time=1.3)` выращивает зелёный круг из его собственного центра.
- (3) `GrowFromEdge(rect, RIGHT, point_color=ORANGE, run_time=1.3)` выращивает оранжевую полосу из правого края его ограничивающего прямоугольника.

Между сегментами подпись и объект исчезают вместе, сохраняя кадр чистым.

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01-The-Grow-Family.mp4" controls width="560"></video>

> Примечание:
>
> - `point_color=None` (по умолчанию) — то же самое, что не передавать его: в обоих случаях сохраняется собственный цвет объекта; если нужен эффект «перекрашенного источника», задайте цвет явно.
> - Если `point` — это mobject, берётся его **центр**, поэтому не передавайте объект, который ещё не позиционирован.

---

См. также: [Стрелки и рост со Spin-In](01b-Grow-GrowArrow-SpinInFromNothing.md) · [Акцентирование и вспышки](../Акцентирование-и-выделение/01-Indicate-и-Flash-Indicate-Flash-Blink.md) · [Ядро Transform](../Преобразования/01-Ядро-Transform-превращение-A-в-B.md)
