# Circumscribe и Focus (Circumscribe, FocusOn, Wiggle)

Три анимации привлечения внимания: временная рамка, рисуемая вокруг объекта, свечение, сжимающееся к фокусу, и быстрое «встряхивание» объекта.

## Параметры

### `Circumscribe` 

```python
Circumscribe(mobject, shape=Rectangle, fade_in=False, fade_out=False, time_width=0.3,
             buff=SMALL_BUFF, color=PURE_YELLOW, run_time=1, stroke_width=DEFAULT_STROKE_WIDTH, **kwargs)
```

**Рисует временную рамку вокруг объекта, а затем стирает её**; **обратите внимание, что `shape` принимает класс, а не экземпляр**.

Две версии проверяют `shape` по-разному:

- **Версия CE** принимает только `Rectangle` / `Circle` и для всего остального выбрасывает `ValueError("shape should be either Rectangle or Circle.")`.
- **Собственная версия RTM не выбрасывает исключение**: при `shape is Rectangle` используется `SurroundingRectangle`, а **всё остальное трактуется как `Circle`** (передача `Dot` или подобного молча рисует круг).

**Наследует** `Circumscribe(Succession)` ← `AnimationGroup` ← `Animation` (собственная цепочка RTM изоморфна цепочке CE).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательно) | объект, вокруг которого рисуется рамка |
| `shape` | `type[Rectangle] \| type[Circle]` | `Rectangle` | **класс** формы рамки (`Rectangle` или `Circle`) |
| `fade_in` | `bool` | `False` | рамка появляется с плавным проявлением (и направление рисования меняется на обратное) |
| `fade_out` | `bool` | `False` | рамка исчезает с плавным затуханием |
| `time_width` | `float` | `0.3` (значение по умолчанию — sentinel) | теперь подключён (2026-10-16, тест `tests/test_gap_indication_fade.py`): если передан **явно** (включая явный `0.3`), ветка без затухания переключается на семантику луча `ShowPassingFlash` (в каждом кадре подсвечивается только короткий участок шириной `time_width`); **если не передан, сохраняется старое прогрессивное рисование `Create`** (существующие рендеры остаются покадрово неизменными; значение по умолчанию определяется sentinel-объектом, а `signature` по-прежнему печатает `0.3`); ветка `fade_in`/`fade_out=True` **игнорирует** этот параметр (оба примера на этой странице используют ветку затухания) |
| `buff` | `float` | `SMALL_BUFF` | зазор между рамкой и объектом |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | цвет рамки. Собственная версия RTM записывает `None` как значение по умолчанию и внутренне откатывается к **`YELLOW`** из manim (более кремовый оттенок) |
| `run_time` | `float` | `1` | общая длительность (в режиме затухания она делится поровну между двумя половинами) |
| `stroke_width` | `float` | `DEFAULT_STROKE_WIDTH (=4)` | ширина обводки рамки |
| `**kwargs` | … | — | передаются во внутренний `Succession` и его под-анимации |

> **Возвращает**: экземпляр `Circumscribe`.

Однострочник:

```python
lbl = Tex("Circumscribe").scale(2)
win.play(Circumscribe(lbl, Circle, fade_out=True))
```

### `FocusOn` 

```python
FocusOn(focus_point, opacity=0.2, color=GREY, run_time=2, **kwargs)
```

Эффект «фокуса», при котором **большое свечение сжимается к целевой точке** и оставляет маленькую яркую точку (внутри сначала создаётся большой `Dot` с радиусом = радиус экрана, затем он преобразуется в маленькую точку, привязанную к цели); по завершении он автоматически удаляется (`remover=True`). **Наследует** `FocusOn(Transform)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `focus_point` | `Point3DLike \| Mobject` | — (обязательно) | точка фокуса; если передан mobject, используется его центр |
| `opacity` | `float` | `0.2` | непрозрачность свечения после фокусировки |
| `color` | `ParsableManimColor` | `GREY` | цвет свечения |
| `run_time` | `float` | `2` | длительность |
| `**kwargs` | … | — | общие параметры `Transform`/`Animation` |

> **Возвращает**: экземпляр `FocusOn`.

Однострочник:

```python
win.play(FocusOn(Dot(color=PURE_YELLOW).shift(DOWN)))
```

### `Wiggle` 

```python
Wiggle(mobject, scale_value=1.1, rotation_angle=0.01 * TAU, n_wiggles=6,
       scale_about_point=None, rotate_about_point=None, run_time=2, **kwargs)
```

Объект **слегка масштабируется и `n_wiggles` раз покачивается влево-вправо** на месте, затем возвращается в нормальное состояние (используется rate function `wiggle`), как будто его «встряхнули»; отличие от `ApplyWave` в том, что `Wiggle` покачивает весь объект, а `ApplyWave` распространяет волну через его внутреннюю часть. **Наследует** `Wiggle(Animation)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательно) | объект, который встряхивается |
| `scale_value` | `float` | `1.1` | величина временного увеличения |
| `rotation_angle` | `float` | `0.01*TAU (=3.6°)` | угол одного покачивания |
| `n_wiggles` | `int` | `6` | количество покачиваний |
| `scale_about_point` | `Point3DLike \| None` | `None` | центр масштабирования; `None` использует центр объекта |
| `rotate_about_point` | `Point3DLike \| None` | `None` | центр вращения; `None` использует центр объекта |
| `run_time` | `float` | `2` | длительность |
| `**kwargs` | … | — | общие параметры `Animation` |

> **Возвращает**: экземпляр `Wiggle`.

Однострочник:

```python
win.play(Wiggle(Tex("Wiggle").scale(3)))
```

#### Пример: обе рамки Circumscribe / FocusOn / Wiggle показаны по пунктам

В ролике страницы показаны Circumscribe (прямоугольник) → Circumscribe (круг) → FocusOn → Wiggle в этом порядке, по одному сегменту, причём каждый параметр подписан на экране.

```python
from real_time_manim import (
    GREEN,
    GREY_B,
    PURE_YELLOW,
    PURPLE,
    SMALL_BUFF,
    TEAL,
    TAU,
    DOWN,
    UP,
    Circle,
    Dot,
    FocusOn,
    Rectangle,
    Scene,
    Text,
    VGroup,
    Wiggle,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Circumscribe,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  используется __main__ в конце файла


class Page_02_Circumscribe_and_Focus(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w=1280 / h=720 / hidden=True
        win.scene = self                          # параметр win.scene

        title = Text("Circumscribe / FocusOn / Wiggle",
                     font_size=36, color=GREEN).to_edge(UP)   # заголовок использует только ASCII: запасной шрифт остаётся надёжным в обоих движках
        win.play(Write(title), run_time=1.5)

        lbl = Text("Circumscribe", font_size=46, color=GREEN).shift(DOWN * 1.6)

        # —— шаг 1: Circumscribe(shape=Rectangle, fade_out=True) ——
        s1a = Text("Circumscribe(lbl, shape=Rectangle, fade_in=False,", font_size=28, color=GREY_B)
        s1b = Text("    fade_out=True, time_width=0.3, buff=SMALL_BUFF,", font_size=28, color=GREY_B)
        s1c = Text("    color=PURE_YELLOW, run_time=2.5, stroke_width=6)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig1), run_time=1.0)
        cs1 = Circumscribe(
            lbl,                                     # параметр mobject ✓
            shape=Rectangle,                         # параметр shape=Rectangle (класс, а не экземпляр) ✓
            fade_in=False,                           # параметр fade_in=False ✓
            fade_out=True,                           # параметр fade_out=True ✓ (по умолчанию False: рамка исчезает с затуханием)
            time_width=0.3,                          # параметр time_width=0.3 (здесь fade_out=True: ветка затухания игнорирует этот параметр)
            buff=SMALL_BUFF,                         # параметр buff=SMALL_BUFF ✓
            color=PURE_YELLOW,                       # параметр color=PURE_YELLOW ✓
            run_time=2.5,                            # параметр run_time=1.6 ✓ (в режиме затухания он делится поровну между двумя половинами)
            stroke_width=6,                          # параметр stroke_width=6 ✓ (по умолчанию 4)
        )
        # добавляем метку lbl в сцену вручную (у Circumscribe .mobject равен None и не содержит текста);
        # с 2026-10-16 рамка _frame также автоматически добавляется в сцену слоем play при «групповом представлении под-анимаций»,
        # поэтому self.add здесь становится идемпотентным запасным вариантом; clean_up_from_scene по-прежнему удаляет _frame по завершении.
        self.add(lbl, cs1._frame)
        win.play(cs1)
        if cs1._frame in self.mobjects:
            self.remove(cs1._frame)
        win.play(FadeOut(sig1), run_time=0.9)

        # —— шаг 2: Circumscribe(shape=Circle, fade_in=True) ——
        s2a = Text("Circumscribe(lbl, shape=Circle, fade_in=True,", font_size=30, color=GREY_B)
        s2b = Text("    buff=0.18, color=TEAL, stroke_width=6, run_time=2.5)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig2), run_time=0.9)
        cs2 = Circumscribe(
            lbl,                                     # параметр mobject ✓
            shape=Circle,                            # параметр shape=Circle ✓ (по умолчанию Rectangle)
            fade_in=True,                            # параметр fade_in=True ✓ (по умолчанию False: рамка проявляется)
            buff=0.18,                               # параметр buff=0.18 ✓ (по умолчанию SMALL_BUFF)
            color=TEAL,                              # параметр color=TEAL ✓ (по умолчанию PURE_YELLOW)
            stroke_width=6,                          # параметр stroke_width=6 ✓
            run_time=2.5,                            # параметр run_time=1.6 ✓
        )
        self.add(cs2._frame)
        win.play(cs2)
        if cs2._frame in self.mobjects:
            self.remove(cs2._frame)
        win.play(FadeOut(sig2), FadeOut(lbl), run_time=0.9)

        # —— шаг 3: FocusOn(focus_point, opacity, color, run_time) ——
        s3a = Text("FocusOn(dot, opacity=0.4,", font_size=32, color=GREY_B)
        s3b = Text("         color=PURPLE, run_time=2.3)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot = Dot(radius=0.1, color=PURPLE).next_to(sig3, DOWN, buff=1.2)
        win.play(FadeIn(sig3), run_time=0.9)
        self.add(dot)
        win.play(
            FocusOn(
                dot,                                   # параметр focus_point (передача mobject → его центр) ✓
                opacity=0.4,                           # параметр opacity=0.4 ✓ (по умолчанию 0.2)
                color=PURPLE,                          # параметр color=PURPLE ✓ (по умолчанию GREY)
                run_time=2.3,                          # параметр run_time=1.4 ✓ (по умолчанию 2)
            ),
        )
        win.play(FadeOut(sig3), FadeOut(dot), run_time=0.9)

        # —— шаг 4: Wiggle(mobject, scale_value, rotation_angle, n_wiggles,
        #                   scale_about_point, rotate_about_point, run_time) ——
        s4a = Text("Wiggle(wig, scale_value=1.35, rotation_angle=0.03*TAU,", font_size=28, color=GREY_B)
        s4b = Text("        n_wiggles=4, scale_about_point=None,", font_size=28, color=GREY_B)
        s4c = Text("        rotate_about_point=None, run_time=2.5)", font_size=28, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        wig = Text("Wiggle", font_size=52, color=GREEN).next_to(sig4, DOWN, buff=0.9)
        win.play(FadeIn(sig4), run_time=0.9)
        self.add(wig)
        win.play(
            Wiggle(
                wig,                                   # параметр mobject ✓
                scale_value=1.35,                      # параметр scale_value=1.35 ✓ (по умолчанию 1.1)
                rotation_angle=0.03 * TAU,             # параметр rotation_angle=0.03*TAU ✓ (по умолчанию 0.01*TAU)
                n_wiggles=4,                           # параметр n_wiggles=4 ✓ (по умолчанию 6)
                scale_about_point=None,                # параметр scale_about_point=None ✓ (использует центр объекта)
                rotate_about_point=None,               # параметр rotate_about_point=None ✓ (использует центр объекта)
                run_time=2.5,                          # параметр run_time=1.6 ✓ (по умолчанию 2)
            ),
        )
        win.play(FadeOut(sig4), FadeOut(wig), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Circumscribe_and_Focus,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Circumscribe-and-Focus.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Что делает этот код: он записывает заголовок, размещает зелёный текст «Circumscribe», затем демонстрирует четыре сегмента.

- Сегмент 1: рисуется жёлтая прямоугольная рамка, затем она исчезает с затуханием (`fade_out=True`), обводя текст.
- Сегмент 2: бирюзовая круглая рамка проявляется, а затем стирается (`fade_in=True` + `shape=Circle`).
- Сегмент 3: большое фиолетовое свечение сжимается до маленькой точки (`FocusOn`, `opacity=0.4`).
- Сегмент 4: текст «Wiggle» целиком увеличивается в 1,35 раза и покачивается 4 раза, после чего возвращается в нормальное состояние.

Именно `self.add(lbl, cs1._frame)` добавляет **метку** в сцену (`.mobject` у `Circumscribe` равен `None` и не содержит текста), а внутренняя рамка автоматически представляется слоем `play` (в комментарии к коду поясняется почему).

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/02-Circumscribe-and-Focus.mp4" controls width="560"></video>

> Примечание:
>
> - `shape` принимает **класс** (`Rectangle` / `Circle`), а не экземпляр; если передать **любой другой класс**, **версия CE выбрасывает `ValueError`**, а **собственная версия RTM не выбрасывает** (всё, что не `Rectangle`, рисуется как круг `Circle`, см. таблицу параметров).
> - `.mobject` у `Circumscribe` равен `None` и **не содержит текста, вокруг которого рисуется рамка**, поэтому в примере метка добавляется в сцену вручную через `self.add(lbl, ...)`; начиная с «группового представления под-анимаций» от 2026-10-16 (где `_ensure_animated_present` обходит один слой mobject'ов из `animations`) внутренняя рамка `_frame` также автоматически добавляется в сцену, поэтому `self.add(cs1._frame)` стал **идемпотентным запасным вариантом** — результат выглядит одинаково независимо от того, добавляете вы её или нет, а `clean_up_from_scene` очищает `_frame` по завершении.
> - `FocusOn` удаляет себя по завершении (`remover=True`), поэтому `FadeOut` для него не нужен.

См. также: [Indicate и Flash](01-Indicate-и-Flash-Indicate-Flash-Blink.md), [Sweeps и Waves](01b-Проходы-и-волны-ShowPassingFlash-ApplyWave.md), [Семейство Grow](../Рост/01-Grow-семейство-Grow-из-точки-центра-края.md)
