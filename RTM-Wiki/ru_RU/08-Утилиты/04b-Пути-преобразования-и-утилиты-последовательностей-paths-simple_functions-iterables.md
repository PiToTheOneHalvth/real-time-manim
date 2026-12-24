# Пути преобразования и утилиты последовательностей: paths, simple_functions, iterables

Три небольших служебных модуля: траектории преобразования, небольшие математические функции и работа с последовательностями; все доступны через `from manim import ...`, если не указано иное. RTM напрямую повторно использует реализацию manim — хук `path_func` у `Transform` и операции с последовательностями numpy побитово идентичны. Два примера на этой странице демонстрируют три траектории `path_along_arc` и замкнутые рёбра `adjacent_pairs` + значения трёх небольших математических функций; все они отрендерены в RTM.

## `path_along_arc` — преобразование вдоль дуги (`utils/paths.py`)

```python
path_along_arc(arc_angle: float, axis: Vector3DLike = OUT) -> PathFuncType
```

Для `Transform(m1, m2, path_func=...)`: заставляет каждую точку двигаться по дуге, поворачиваясь на `arc_angle` радиан, чтобы достичь конца (вокруг `axis`). `arc_angle=TAU/2` — это пол-оборота, `-TAU/2` — обратное; при `|arc_angle| < 0.01` автоматически вырождается в прямой путь.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `arc_angle` | `float` | required | угол, который проходит каждая точка (радианы, может быть отрицательным) |
| `axis` | `Vector3DLike` | `OUT` | ось вращения |

> **Возвращает**: `PathFuncType` с сигнатурой `(start_points, end_points, alpha) -> points`; передавайте его напрямую в `Transform(..., path_func=...)`.

#### Пример: три траектории преобразования одной и той же хорды

У трёх дорожек одинаковые начальная и конечная точки (одна и та же хорда), и они стартуют вместе: верхняя дорожка `path_along_arc(-TAU / 2)` выгибается над хордой, средняя — прямой путь по умолчанию, а нижняя `path_along_arc(TAU / 2)` выгибается под хордой — дуга пол-оборота представляет собой ровно полуокружность с хордой в качестве диаметра.

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathArcDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("04b-path_along_arc", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        xs0, xs1 = -1.8, 1.8   # общие начальная и конечная x трёх дорожек (одинаковая длина хорды)
        lanes = [
            (1.1, GREEN, "path_along_arc(-TAU/2)", -TAU / 2),   # верх: пол-оборота назад (дуга выгибается вверх)
            (-0.2, BLUE, "straight (default)", None),   # середина: прямой путь по умолчанию
            (-1.4, RED, "path_along_arc(TAU/2)", TAU / 2),   # низ: пол-оборота вперёд (дуга выгибается вниз)
        ]
        movers = []
        for y, c, nm, arc in lanes:
            track = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            track.set_stroke(opacity=0.3)   # хорда (эталонная прямая, полупрозрачная)
            lab = Text(nm, font_size=16, color=c).next_to(track, UP, buff=0.15)   # название дорожки над треком
            s0 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs0, y, 0])   # начальное кольцо
            s1 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs1, y, 0])   # конечное кольцо
            dot = Dot([xs0, y, 0], radius=0.14, color=c)   # стартующая точка
            target = Dot([xs1, y, 0], radius=0.14, color=c)   # целевая точка в конце
            win.play(FadeIn(VGroup(track, lab, s0, s1)), run_time=0.9)   # сначала позиции дорожек
            movers.append((dot, target, arc))
        win.play(FadeIn(VGroup(*[m for m, _, _ in movers])), run_time=0.8)   # три точки занимают позиции
        win.play(*[Transform(m, t, path_func=path_along_arc(a) if a else None,
                             run_time=2.5)
                   for m, t, a in movers])   # одна хорда × три path_func, стартующие вместе
        note = Text("Transform(..., path_func=path_along_arc(arc))",
                    font_size=18, color=YELLOW).to_edge(DOWN)   # нижняя заметка
        win.play(FadeIn(note), run_time=0.8)   # заметка появляется
        win.play(Wait(1.6))   # ждать 1.6s
        win.close()   # закрыть окно RTM
```

Что делает этот код: серая полупрозрачная хорда на каждой дорожке — это эталон «прямого расстояния», а три цветные точки одновременно выполняют `Transform` к одной и той же конечной точке — отличается только `path_func`. Зелёная и красная точки выгибаются полуокружностями по разные стороны хорды (`±TAU/2` — это ровно полуокружности с диаметром, равным хорде), а синяя точка идёт прямо по умолчанию. Возьмите любой кадр на середине — и увидите три точки на совершенно разных траекториях.

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-paths.mp4" controls width="560"></video>

> Примечание:
>
> - Дуга `path_along_arc` — это **дуга, заметаемая вокруг середины отрезка начало—конец**; при `±π` это полуокружность с хордой в качестве диаметра, а «высота выгиба» дуги равна половине длины хорды — слишком длинная хорда уводит дугу за экран, поэтому оставляйте достаточно места при кадрировании.
> - При малых углах (`< 0.01`) она автоматически вырождается в прямую и не будет дрожать из-за численных проблем.

## Другие функции путей (`utils/paths.py`)

| Сигнатура | Значение |
| --- | --- |
| `straight_path() -> PathFuncType` | прямой путь (поведение `Transform` по умолчанию) |
| `clockwise_path() -> PathFuncType` | полуокружность по часовой стрелке (= `path_along_arc(-π)`) |
| `counterclockwise_path() -> PathFuncType` | полуокружность против часовой стрелки (= `path_along_arc(π)`) |
| `path_along_circles(arc_angle, circles_centers, axis=OUT)` | каждая точка описывает окружность вокруг **своего** центра (не верхнего уровня; требуется `real_time_manim.manim.utils.paths.path_along_circles`) |
| `spiral_path(angle, axis=OUT)` | спиральный путь с вращением при сходимости к конечной точке (не верхнего уровня; требуется `real_time_manim.manim.utils.paths.spiral_path`) |
| `STRAIGHT_PATH_THRESHOLD = 0.01` | углы ниже этого значения автоматически вырождаются в прямой путь (не верхнего уровня) |

## `iterables` — помощники для последовательностей

> Элементы, помеченные ⚙, требуют `from real_time_manim.manim.utils.iterables import ...` (глубокий путь; алиасы RTM разрешаются в тот же встроенный модуль); остальные доступны через `from real_time_manim import ...`.

| Сигнатура | Частота | Значение |
| --- | --- | --- |
| `listify(obj) -> list` | 🟡 | умное приведение к списку: строка становится `[str]`, итерируемый объект — `list(...)`, всё остальное — `[obj]` |
| `tuplify(obj) -> tuple` | ⚪ | то же, но в кортеж |
| `adjacent_pairs(objects)` | 🟡 | циклические соседние пары: `[1,2,3,4] → (1,2),(2,3),(3,4),(4,1)` (обычно для рисования рёбер многоугольника) |
| `adjacent_n_tuples(objects, n)` | ⚪ | циклические кортежи длины `n` (обобщение `adjacent_pairs`) |
| `remove_nones(sequence) -> list` | 🟡 | удалить все «ложные» элементы (`None`, `""`, `0`, `False`, …) |
| `list_update(l1, l2) -> list` | 🟡 | слияние с дедупликацией, **сохраняя порядок l2** |
| `list_difference_update(l1, l2) -> list` | 🟡 | элементы `l1`, отсутствующие в `l2` |
| `concatenate_lists(*list_of_lists) -> list` | 🟡 | сгладить несколько списков в один |
| `remove_list_redundancies(lst) -> list` | 🟡 | дедупликация с сохранением **последнего** вхождения (порядок по последней позиции); заменяет `list(set(...))` |
| `make_even(i1, i2) -> tuple[list, list]` | ⚪ | дополнить более короткий, **повторяя предыдущие элементы**, до равной длины |
| `make_even_by_cycling(i1, i2) -> tuple[list, list]` | ⚪ | то же, но с дополнением **циклическим повторением** |
| `all_elements_are_instances(iterable, Class) -> bool` | ⚪ | все ли элементы принадлежат типу |
| `stretch_array_to_length(nparray, length)` | ⚪ | пересэмплировать массив по индексам до целевой длины |
| ⚙ `batch_by_property(items, property_func)` | ⚪ | разбить последовательность на непрерывные пакеты с одинаковым свойством |
| ⚙ `resize_array(nparray, length)` | ⚪ | циклически дополнить/обрезать до длины |
| ⚙ `resize_preserving_order(nparray, length)` | ⚪ | изменить размер, дублируя элементы (с сохранением порядка) |
| ⚙ `resize_with_interpolation(nparray, length)` | ⚪ | изменить размер линейной интерполяцией |
| ⚙ `uniq_chain(*args)` | ⚪ | генератор: выдаёт все элементы без дубликатов в заданном порядке |
| ⚙ `hash_obj(obj) -> int` | ⚪ | хеш для изменяемых контейнеров (dict/set/list) |

#### Пример: замкнутые рёбра `adjacent_pairs` и три небольшие математические функции

Слева четыре точки соединяются рёбрами по одному с помощью `adjacent_pairs` — обратите внимание, что четвёртое ребро автоматически идёт от последней точки **обратно к первой**, замыкая четырёхугольник; справа три строки дают фактические значения `choose(5, 2)` (набрано как `\binom{5}{2} = 10`), `clip(3.7, 0, 1)` и `sigmoid(0)`. Заголовок, три математические строки и нижнее примечание — всё набрано с помощью `MathTex` (маршрут Typst) со стрелками `\to` вместо обычного ASCII `->`.

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SequenceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("04b-iterables_functions", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        pts = [(-3.2, -0.9, 0), (-1.5, -2.0, 0),   # четыре точки слева (неправильный четырёхугольник)
               (-0.9, 0.5, 0), (-2.9, 1.4, 0)]
        head = MathTex(r"\text{adjacent_pairs: } 4 \text{ pts} \to 4 \text{ edges}",
                       font_size=24, color=GREY_B)
        head.move_to([-2.1, 2.1, 0])   # заголовок левого рисунка
        dots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   # четыре вершины
        win.play(FadeIn(head), FadeIn(dots), run_time=1.0)   # сначала заголовок и вершины
        edges = [Line(a, b, color=BLUE, stroke_width=4)   # соседние пары: (1,2)(2,3)(3,4)(4,1)
                 for a, b in adjacent_pairs(pts)]   # последняя пара (4,1) добавляется автоматически, замыкая четырёхугольник
        for e in edges:
            win.play(Create(e), run_time=0.8)   # рисовать четыре ребра по одному (четвёртое возвращается к началу)

        vals = VGroup(
            MathTex(r"\binom{5}{2} = %d" % choose(5, 2), font_size=27, color=WHITE),
            MathTex(r"\text{clip}(3.7, 0, 1) = %.1f" % clip(3.7, 0, 1), font_size=27, color=GREEN),
            MathTex(r"\text{sigmoid}(0) = %.3f" % sigmoid(0), font_size=27, color=TEAL),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)   # три строки значений справа
        vals.move_to([1.9, 0.3, 0])
        win.play(FadeIn(vals), run_time=1.2)   # три строки значений появляются
        note = MathTex(r"\text{remove_list_redundancies: } [1,2,1,3,2] \to [1,3,2]",
                       font_size=26, color=YELLOW).to_edge(DOWN)   #dedup keeping the last occurrence
        win.play(FadeIn(note), run_time=0.8)   # нижняя заметка появляется
        win.play(Wait(1.6))   # ждать 1.6s
        win.close()   # закрыть окно RTM
```

Что делает этот код: четыре красные точки, поданные по порядку в `adjacent_pairs`, дают четыре пары `(1,2)(2,3)(3,4)(4,1)`. Четыре синих ребра рисуются по одному, и последнее естественным образом **замыкает** фигуру — в этом и смысл «циклических соседних пар» (рисование границы произвольного многоугольника одной строкой).

Три строки справа — это живые значения трёх небольших математических функций: биномиальный коэффициент `C(5,2)=10`, ограничение `clip(3.7,0,1)=1.0`, `sigmoid(0)=0.500`.

Нижняя строка поясняет, что функция дедупликации «сохраняет последнее вхождение» — последняя `2` стоит в конце, поэтому она идёт после `3`.

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-iterables.mp4" controls width="560"></video>

> Примечание:
>
> - `adjacent_pairs` возвращает **zip-итератор**, а не список (оберните в `list(...)`, чтобы повторно итерироваться или взять `len`).
> - `remove_list_redundancies` сохраняет **последнее** вхождение, поэтому `[1,2,1,3,2]` даёт `[1,3,2]`, а не `[1,2,3]` — для порядка по первому вхождению используйте `dict.fromkeys` самостоятельно.

## `simple_functions` — небольшие математические помощники (`utils/simple_functions.py`)

| Сигнатура | Частота | Значение |
| --- | --- | --- |
| `sigmoid(x) -> float` | 🟡 | логистическая функция `1/(1+e^-x)`; используется функцией `length_func` по умолчанию у `ArrowVectorField` для насыщения; в правой части примера 2 уже есть `sigmoid(0) = 0.500` |
| `clip(a, min_a, max_a)` | 🟡 | ограничивает `a` диапазоном `[min_a, max_a]`; работает с любыми сравнимыми объектами; в примере 2 есть `clip(3.7, 0, 1) = 1.0` |
| `choose(n, k) -> int` | ⚪ | биномиальный коэффициент `C(n,k)` (с `lru_cache`); в примере 2 есть `choose(5, 2) = 10` |
| `binary_search(function, target, lower_bound, upper_bound, tolerance=1e-4) -> float \| None` | ⚪ | численная бисекция: найти `x` на интервале, где `function(x) == target`, или `None`, если не найдено |

Не продемонстрированы: `listify` / `tuplify` / `adjacent_n_tuples` / `remove_nones` / `list_update` / `list_difference_update` / `concatenate_lists` / `make_even` / `resize_*` / `batch_by_property` / `uniq_chain` / `hash_obj` / `binary_search` / `straight_path` / `clockwise_path` / `counterclockwise_path` / `path_along_circles` / `spiral_path` — первые три группы — это чистые функции данных с входами и выходами в виде списков/кортежей/чисел, поэтому экран может лишь пересказать их результаты текстом (пример 2 уже даёт представителей тех же семейств).

`clockwise_path` / `counterclockwise_path` побитово идентичны `path_along_arc(±π)` из примера 1, а `straight_path` — это поведение средней дорожки по умолчанию в примере 1.

---

См. также: [Утилиты векторов и геометрии](04-Утилиты-векторов-и-геометрии-1-space_ops.md) | [Направления и константы](03-Направления-и-математические-константы.md)
