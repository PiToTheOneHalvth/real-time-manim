# Направления и математические константы

Константы находятся в `constants.py` и все доступны через `from manim import ...`; таблицы ниже охватывают все 64 экспортируемых имени. Константы направления — это `numpy.ndarray`, поэтому их можно складывать и умножать на скаляры напрямую (`2 * UP + 3 * RIGHT`).

RTM напрямую переиспользует модуль констант manim; значения побитово идентичны оригиналу.

Оба примера — построение направлений и деление окружности — отрендерены в RTM; чисто числовые константы, такие как размеры, качество и толщина шрифта, не имеют отдельного визуального представления и собраны в таблицах во второй половине страницы.

## Векторы направления и осей (14)

| Константа | Значение | Смысл |
| --- | --- | --- |
| `ORIGIN` | `[0, 0, 0]` | начало координат |
| `UP` | `[0, 1, 0]` | +Y на одну единицу |
| `DOWN` | `[0, -1, 0]` | −Y на одну единицу |
| `RIGHT` | `[1, 0, 0]` | +X на одну единицу |
| `LEFT` | `[-1, 0, 0]` | −X на одну единицу |
| `IN` | `[0, 0, -1]` | −Z на одну единицу (**вглубь экрана**) |
| `OUT` | `[0, 0, 1]` | +Z на одну единицу (**из экрана**, ось по умолчанию в 3D) |
| `X_AXIS` | `[1, 0, 0]` | базисный вектор X |
| `Y_AXIS` | `[0, 1, 0]` | базисный вектор Y |
| `Z_AXIS` | `[0, 0, 1]` | базисный вектор Z |
| `UL` | `UP + LEFT` = `[-1, 1, 0]` | диагональ влево-вверх |
| `UR` | `UP + RIGHT` = `[1, 1, 0]` | диагональ вправо-вверх |
| `DL` | `DOWN + LEFT` = `[-1, -1, 0]` | диагональ влево-вниз |
| `DR` | `DOWN + RIGHT` = `[1, 1, 0]` | диагональ вправо-вниз |

#### Пример: восемь направлений и построение диагоналей

Точка отмечает начало координат; четыре основные стрелки рисуются по очереди вправо → вверх → влево → вниз, затем четыре диагональные стрелки проявляются все сразу; примечание внизу объясняет, как строятся диагонали, и смысл `IN` / `OUT` вдоль оси Z.

```python
from real_time_manim import Scene, Text, VGroup, Dot, Arrow, BLUE, GREEN, RED, \
    ORANGE, PURPLE, YELLOW, GREY_B, WHITE, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    UL, UR, DL, DR, FadeIn, Write, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class DirectionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создаём окно RTM
        win.scene = self   #привязываем окно manim с именем "self" к окну RTM с именем "win"
        title = Text("03-direction constants", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=0.5)   #выводим заголовок

        origin = Dot(ORIGIN, radius=0.07, color=WHITE)   #начало координат ORIGIN
        win.play(FadeIn(origin), run_time=0.3)   #сначала показываем начало координат
        lab0 = Text("ORIGIN", font_size=16, color=WHITE).next_to(origin, DOWN, buff=0.2)
        win.play(FadeIn(lab0), run_time=0.25)   #подпись начала координат

        mains = [("RIGHT", RIGHT, BLUE), ("UP", UP, GREEN),   #четыре основные направления
                 ("LEFT", LEFT, RED), ("DOWN", DOWN, ORANGE)]
        for nm, d, c in mains:   #рисуем стрелки по очереди вправо → вверх → влево → вниз
            ar = Arrow(ORIGIN, 2.0 * d, buff=0, color=c, stroke_width=6)   #стрелка направления длиной в одну единицу
            lb = Text(nm, font_size=20, color=c).next_to(ar.get_end(), d, buff=0.2)   #пишем имя константы снаружи стрелки
            win.play(Create(ar), run_time=0.45)   #рисуем стрелку
            win.play(FadeIn(lb), run_time=0.2)   #затем добавляем её имя

        diags = [("UR", UR), ("UL", UL), ("DL", DL), ("DR", DR)]   #четыре диагональных направления
        dgrp = VGroup()
        for nm, d in diags:   #диагональ = сумма двух основных направлений, все сразу
            ar = Arrow(ORIGIN, 1.7 * d, buff=0, color=PURPLE, stroke_width=5)
            lb = Text(nm, font_size=18, color=PURPLE).next_to(ar.get_end(), d, buff=0.18)
            dgrp.add(ar, lb)
        win.play(FadeIn(dgrp), run_time=0.5)   #вся группа диагональных стрелок проявляется
        note = Text("UR = UP + RIGHT   |   IN / OUT = Z axis", font_size=18,
                    color=GREY_B).to_edge(DOWN)   #примечание о построении диагоналей и оси Z
        win.play(FadeIn(note), run_time=0.35)   #примечание проявляется
        win.play(Wait(0.6))   #ждём 0.6с
        win.close()   #закрываем окно RTM
```

Что делает этот код: он ставит белую точку в начале координат с подписью "ORIGIN", затем рисует по одной стрелке вдвое длиннее вправо → вверх → влево → вниз, с именем константы соответствующего цвета снаружи стрелки; четыре диагонали (`UR` / `UL` / `DL` / `DR`) группируются и проявляются все сразу, а примечание внизу объясняет «диагональ = сумма двух основных направлений» и что `IN` / `OUT` идут вдоль оси Z.

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-directions.mp4" controls width="560"></video>

> Примечание: константы направления — это `numpy.ndarray` **без** псевдонимов помимо `IN` / `OUT` — `IN = [0, 0, -1]` направлен вглубь экрана, `OUT = [0, 0, 1]` — из него; для диагонали можно просто написать `UP + RIGHT`, поскольку `UR` — лишь её готовый псевдоним.

## Математические константы `PI` / `TAU` / `DEGREES` и `compass_directions`

| Константа | Значение | Смысл |
| --- | --- | --- |
| `PI` | `3.14159265…` | π |
| `TAU` | `2 * PI = 6.28318530…` | длина окружности/радиус (радианы в одном полном обороте) |
| `DEGREES` | `TAU / 360 = 0.01745329…` | множитель градусы→радианы: `30 * DEGREES` |

`compass_directions(n, start_vect=RIGHT, clockwise=False)` поворачивает `start_vect` на `TAU / n` `n` раз, возвращая `n` векторов направления, равномерно распределённых по окружности (`dot[0]` — начальное направление); используйте её для компасов, делений и стрелок под равными углами.

#### Пример: деление окружности на 8 частей и три длины дуг

Левая половина использует `compass_directions(8, start_vect=RIGHT)`, чтобы разместить 8 равномерно распределённых точек направления на вспомогательной окружности (0-я помечена как начальное направление); правая половина накладывает три дуги с общим центром — `TAU` (полный оборот), `PI` (половина оборота) и `45 * DEGREES` (дуга 45°) — и перечисляет три значения ниже.

```python
from real_time_manim import Scene, Text, VGroup, Dot, Circle, Arc, BLUE, GREEN, \
    RED, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES, \
    compass_directions, FadeIn, Write, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class CompassMathDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создаём окно RTM
        win.scene = self   #привязываем окно manim с именем "self" к окну RTM с именем "win"
        title = Text("03-compass_directions", font_size=34, color=YELLOW).to_edge(UP)   #заголовок страницы
        win.play(Write(title), run_time=0.5)   #выводим заголовок

        # —— левая половина: compass_directions поворачивает start_vect n раз ——
        c = [-3.6, -0.4, 0]   #центр левой фигуры
        ring = Circle(radius=1.6, color=GREY_B, stroke_width=3).move_to(c)   #вспомогательная окружность
        pts = compass_directions(8, start_vect=RIGHT)   #начинаем справа и поворачиваем на TAU/8 каждый раз для 8 направлений
        dots = VGroup(*[Dot(1.6 * p + c, radius=0.07,
                            color=BLUE if i == 0 else YELLOW) for i, p in enumerate(pts)])   #индекс 0 — это start_vect
        lab_l = Text("compass_directions(8, start_vect=RIGHT)", font_size=15, color=GREY_B)
        lab_l.move_to([-3.6, 1.7, 0])   #заголовок левой фигуры
        lab_r = Text("dot[0] = start_vect", font_size=15, color=BLUE)
        lab_r.next_to(ring, DOWN, buff=0.35)   #синяя точка — это начальное направление
        win.play(Create(ring), FadeIn(lab_l), run_time=0.5)   #вспомогательная окружность и заголовок
        win.play(FadeIn(dots), FadeIn(lab_r), run_time=0.5)   #8 равномерно распределённых точек направления
        # —— правая половина: три математические константы TAU / PI / DEGREES ——
        cc = [3.0, 0.2, 0]   #центр правой фигуры
        full = Arc(radius=1.5, start_angle=0, angle=TAU, arc_center=cc,
                   color=BLUE, stroke_width=4)   #один полный оборот = TAU
        half = Arc(radius=1.5, start_angle=0, angle=PI, arc_center=cc,
                   color=GREEN, stroke_width=7)   #половина оборота = PI
        wedge = Arc(radius=1.5, start_angle=0, angle=45 * DEGREES, arc_center=cc,
                    color=RED, stroke_width=12)   #45° = 45 * DEGREES
        vals = VGroup(
            Text("TAU = 6.28319", font_size=17, color=BLUE),
            Text("PI = 3.14159", font_size=17, color=GREEN),
            Text("45 * DEGREES = 0.78540", font_size=17, color=RED),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)   #три строки значений, те же цвета, что и у трёх дуг
        vals.move_to([3.0, -2.4, 0])   #размещены под правой фигурой
        win.play(Create(full), run_time=0.7)   #сначала рисуем полный оборот
        win.play(Create(half), run_time=0.45)   #затем накладываем половину оборота
        win.play(Create(wedge), run_time=0.3)   #наконец дугу 45°
        win.play(FadeIn(vals), run_time=0.45)   #три строки значений проявляются
        win.play(Wait(0.6))   #ждём 0.6с
        win.close()   #закрываем окно RTM
```

Что делает этот код: слева рисуется вспомогательная окружность, и `compass_directions(8, start_vect=RIGHT)` размещает 8 равномерно распределённых точек направления, причём 0-я намеренно окрашена в синий, чтобы показать «это начальное направление».

Справа три дуги разной толщины рисуются с общим центром в порядке «полный оборот → половина оборота → 45°», а три строки значений тех же цветов ниже показывают фактические величины `TAU`, `PI` и `45 * DEGREES` — чтобы перевести градусы в радианы, просто умножьте на `DEGREES`.

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-compass_math.mp4" controls width="560"></video>

> Примечание:
>
> - `compass_directions` возвращает **векторы направления** (длины 1); чтобы разместить точки, вы всё равно сами умножаете на радиус (в примере `1.6 * p + c`); `clockwise=True` вращает в другую сторону.
> - `Arc(angle=...)` принимает **радианы** — пишите `45 * DEGREES`, а не `45`.

## Размеры по умолчанию, отступы и тайминг (19)

| Константа | Значение | Смысл | Константа | Значение | Смысл |
| --- | --- | --- | --- | --- | --- |
| `START_X` | `30` | начальная ширина холста (px, внутренняя) | `START_Y` | `20` | начальная высота холста (px, внутренняя) |
| `DEFAULT_DOT_RADIUS` | `0.08` | радиус `Dot` / `Dot3D` по умолчанию | `DEFAULT_SMALL_DOT_RADIUS` | `0.04` | уменьшенный радиус точки по умолчанию |
| `DEFAULT_DASH_LENGTH` | `0.05` | длина сегмента `DashedLine` по умолчанию | `DEFAULT_ARROW_TIP_LENGTH` | `0.35` | длина наконечника стрелки по умолчанию |
| `SMALL_BUFF` | `0.1` | наименьшая единица отступа | `MED_SMALL_BUFF` | `0.25` | малая-средняя единица отступа |
| `MED_LARGE_BUFF` | `0.5` | средняя-большая единица отступа | `LARGE_BUFF` | `1` | большая единица отступа |
| `DEFAULT_MOBJECT_TO_EDGE_BUFFER` | `0.5` (= `MED_LARGE_BUFF`) | отступ mobject→край кадра по умолчанию | `DEFAULT_MOBJECT_TO_MOBJECT_BUFFER` | `0.25` (= `MED_SMALL_BUFF`) | отступ между двумя mobject по умолчанию |
| `DEFAULT_POINTWISE_FUNCTION_RUN_TIME` | `3.0` | длительность (с) по умолчанию для анимаций типа `apply_points_function` | `DEFAULT_WAIT_TIME` | `1.0` | длительность `self.wait()` по умолчанию (с) |
| `DEFAULT_POINT_DENSITY_2D` | `25` | плотность дискретизации 2D-кривой | `DEFAULT_POINT_DENSITY_1D` | `10` | плотность дискретизации 1D-кривой |
| `DEFAULT_STROKE_WIDTH` | `4` | ширина обводки по умолчанию | `DEFAULT_FONT_SIZE` | `48` | размер шрифта по умолчанию |
| `SCALE_FACTOR_PER_FONT_POINT` | `1/960` | множитель пункт шрифта → масштаб | | | |

## Качество рендеринга, рендерер и прочее (10)

| Константа | Значение/Тип | Смысл | Константа | Значение/Тип | Смысл |
| --- | --- | --- | --- | --- | --- |
| `QUALITIES` | `dict[str, QualityDict]` | таблица качества: `fourk_quality(3840×2160@60, k)`, `production_quality(2560×1440@60, p)`, `high_quality(1920×1080@60, h)`, `medium_quality(1280×720@30, m)`, `low_quality(854×480@15, l)`, `example_quality(854×480@30, no flag)` | `DEFAULT_QUALITY` | `"high_quality"` | качество по умолчанию (`-ql/-qm/-qh` переопределяют) |
| `EPILOG` | `str` | текст завершающих титров рендера | `CONTEXT_SETTINGS` | `cloup.Context.settings` | настройки группировки/отображения ограничений параметров CLI |
| `SHIFT_VALUE` | `65505` | код клавиши Shift клавиатуры (для привязок клавиш) | `CTRL_VALUE` | `65507` | код клавиши Ctrl клавиатуры |
| `RESAMPLING_ALGORITHMS` | `dict` | карта имён алгоритмов изменения размера изображения: `nearest/none→NEAREST`, `bilinear/linear→BILINEAR`, `bicubic/cubic→BICUBIC` | `RendererType` | `Enum` | `RendererType.CAIRO` (2D/вектор по умолчанию) и `RendererType.OPENGL`; `config.renderer = "cairo"/"opengl"` преобразует к нему |
| `LineJointType` | `Enum` | стиль соединения ломаной: `AUTO=0`, `ROUND=1`, `BEVEL=2`, `MITER=3` (используется через `joint_type=`) | `CapStyleType` | `Enum` | стиль концов линии: `AUTO=0`, `ROUND=1`, `BUTT=2`, `SQUARE=3` (используется через `cap_style=`) |

## Толщина/наклон текста (константы Pango; передаются в `Text(weight=, slant=)`) (14)

| Константа | Смысл | Константа | Смысл |
| --- | --- | --- | --- |
| `NORMAL` | обычный | `BOLD` | полужирный |
| `ITALIC` | курсив (родной для шрифта) | `THIN` | сверхтонкий (100) |
| `OBLIQUE` | наклонный | `ULTRALIGHT` | ультралёгкий (200) |
| `MEDIUM` | средний (500) | `LIGHT` | лёгкий (300) |
| `SEMIBOLD` | полужирный (600) | `SEMILIGHT` | полусветлый (250) |
| `ULTRABOLD` | ультражирный (800) | `BOOK` | книжная насыщенность (400) |
| `HEAVY` | тяжёлый (900) | `ULTRAHEAVY` | ультратяжёлый (950) |

## Сообщения CLI (4)

| Константа | Смысл | Константа | Смысл |
| --- | --- | --- | --- |
| `SCENE_NOT_FOUND_MESSAGE` | `"{} is not in the script"` — подсказка при неудачном поиске сцены | `CHOOSE_NUMBER_MESSAGE` | подсказка при интерактивном выборе сцены/параметра |
| `INVALID_NUMBER_MESSAGE` | подсказка о неверном номере сцены | `NO_SCENE_MESSAGE` | подсказка, когда в скрипте нет сцен |

Не продемонстрированы: `START_X` / `DEFAULT_DOT_RADIUS` / `SMALL_BUFF` / `QUALITIES` / `EPILOG` / `SHIFT_VALUE` / `NORMAL` / `SCENE_NOT_FOUND_MESSAGE` и остальные 47 чисто числовых или чисто текстовых констант — все они являются значениями по умолчанию и подсказками, которые можно лишь «попутно использовать» на экране, и они не показывают разницы сами по себе; значения берутся из того же исходного кода manim, и RTM переиспользует их побитово, поэтому они собраны в таблицах выше. Видимые части констант направления и математических констант уже покрыты двумя примерами.

---

См. также: [Функции скорости](02-Rate-Functions.md) | [Утилиты векторов и геометрии](04-Vector-and-Geometry-Utilities.md)