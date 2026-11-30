# Деления и масштабирование

RTM использует универсальный векторный резервный рендерер (проверено реальным рендерингом 2026-10-11; резервный вариант рисует корректно). Параметр `scaling=` принимает подкласс `_ScaleBase` и определяет нелинейное отображение делений числовой прямой.

## LogBase

`LogBase(base=10, custom_labels=True)`

Объект логарифмического масштаба; передайте его в `NumberLine(scaling=...)` или `Axes(y_axis_config={"scaling": LogBase(...)})`, чтобы превратить линейный шаг в десятичные деления `base**k` и генерировать LaTeX-подписи вида `10^2`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `base` | `float` | `10` | основание логарифма |
| `custom_labels` | `bool` | `True` | использовать ли пользовательские подписи вида `10^k` (`False` показывает обычные числа) |

Три основных метода (все вызываются системой автоматически и могут вызываться вручную):

| Метод | Сигнатура | Описание |
| --- | --- | --- |
| `function` | `(value) -> float` | `base ** value`: превращает «экспоненту» в реальное значение |
| `inverse_function` | `(value) -> float` | реальное значение → экспонента; **`value <= 0` вызывает `ValueError`** |
| `get_custom_labels` | `(val_range, unit_decimal_places=0, **base_config) -> list[Integer]` | генерирует подписи `10^k` |

## LinearBase

`LinearBase(scale_factor=1.0)`

Линейный масштаб по умолчанию (`function = scale_factor * value`); это стандартное значение `scaling` для каждой оси. Передавать его явно нужно только тогда, когда требуется умножить все деления на коэффициент.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `scale_factor` | `float` | `1.0` | наклон; те же методы, что у `LogBase` (`function`/`inverse_function`), `custom_labels=False` |

## _ScaleBase (точка расширения пользовательского масштаба)

```python
class _ScaleBase:
    def __init__(self, custom_labels: bool = False)
    def function(self, value) -> float            # необходимо переопределить
    def inverse_function(self, value) -> float    # необходимо переопределить
    def get_custom_labels(self, val_range, **kw_args) -> Iterable[VMobject]   # можно переопределить
```

Несмотря на ведущее подчёркивание, это **публичная точка расширения**: любой параметр `scaling=` принимает её подклассы (в руководстве нет `SqrtBase`; для масштабов квадратного корня / квадрата создайте подкласс самостоятельно).

- `function`: значение → «логическая позиция» на оси (`NumberLine` внутренне пропускает весь `x_range` через неё).
- `inverse_function`: обратная к `function`; `n2p`/`p2c` используют её для восстановления реального значения.
- `get_custom_labels(val_range)`: возвращает подписи во взаимно однозначном соответствии с `val_range`; используется только вместе с `custom_labels=True`.

## Пример 1: переключение оси y у `Axes` на `LogBase`

Это фактически отрендеренная версия `Example` со страницы: `Axes` переводит **только ось y** в логарифмический масштаб и выполняет `plot` для `y=x²`. Та же кривая быстро взлетает на линейной оси y, а на логарифмической оси y она сжимается в плавно возрастающую кривую.

```python
from real_time_manim import (
    Axes, Create, DOWN, FadeIn, GREY_B, LEFT, LinearBase, LogBase,
    NumberLine, Scene, Text, UP, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LogBaseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создаём окно RTM
        win.scene = self   # привязываем окно manim с именем "self" к окну RTM с именем "win"
        title = Text("10-LogBase", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # выводим заголовок

        ax = Axes(x_range=[0, 10, 1], y_range=[-2, 6, 1], tips=False,   # диапазон данных обеих осей
                  axis_config={"include_numbers": True},   # на обеих осях есть числовые деления
                  y_axis_config={"scaling": LogBase(custom_labels=True)})   # параметр "scaling": переводим ось y в логарифмический масштаб
        graph = ax.plot(lambda x: x**2,   # строим y=x^2: на логарифмической оси y кривая "сжимается" в возрастающую
                        x_range=[0.001, 10],   # x_min должен быть > 0 (inverse_function у LogBase выбрасывает ValueError при ≤0)
                        use_smoothing=False)
        lab = Text("y_axis_config={'scaling': LogBase()}",
                   font_size=24, color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   # размещаем подпись под заголовком
        win.play(Create(ax), FadeIn(lab), run_time=0.8)   # оси и подпись появляются вместе
        win.play(Create(graph), run_time=0.8)   # рисуем кривую
        win.play(Wait(0.8))   # ждём 0.8 с
        win.close()   # закрываем окно RTM
```

Что делает этот код:

- `scaling=` — это параметр объекта оси (передаётся через `axis_config` / `x_axis_config` / `y_axis_config`); `LogBase(custom_labels=True)` превращает линейный шаг в десятичные деления `base**k` и генерирует подписи вида `10^2`.
- Каждый x из `plot` сначала проходит через `function`, чтобы получить свою позицию на оси.
- Обратите внимание: `LogBase.inverse_function(value<=0)` вызывает `ValueError: log(0) is undefined`, поэтому **нижняя граница `plot` / `x_range` должна быть > 0**.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-logbase.mp4" controls width="560"></video>

> **Не используйте `LogBase` напрямую в `NumberLine`**:
>
> - `NumberLine(x_range=[0, 6, 1], scaling=LogBase(base=10), include_numbers=True)` падает (`x_range` включает 0, что эквивалентно взятию логарифма от 0).
> - Даже с `x_range=[1, 6, 1]` manim размещает деления вне линии (при измерении с `length=9` деления попадают в x≈-6.3…-4.9, а `include_numbers` генерирует 0 подписей).
> - Чтобы продемонстрировать логарифмический масштаб, используйте `Axes(y_axis_config={"scaling": LogBase(...)})`; это работающий путь.

## Пример 2: `LinearBase`, умножающий все деления на коэффициент

`LinearBase(scale_factor)` — это просто `function(v) = scale_factor * v`; без аргумента он равен `1.0`, то есть это масштаб по умолчанию для всех осей. В примере накладываются две `NumberLine`, второй передаётся `1.5`, и расстояние между делениями меняется целиком.

```python
from real_time_manim import (
    Axes, Create, DOWN, FadeIn, GREY_B, LEFT, LinearBase, LogBase,
    NumberLine, Scene, Text, UP, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinearBaseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создаём окно RTM
        win.scene = self   # привязываем окно manim с именем "self" к окну RTM с именем "win"
        title = Text("10-LinearBase", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=0.5)   # выводим заголовок

        base = NumberLine(x_range=[0, 6, 1], length=9,   # масштаб по умолчанию: LinearBase(scale_factor=1.0)
                          include_numbers=True).shift(UP * 0.9 + LEFT * 0.6)
        wide = NumberLine(x_range=[0, 6, 1], length=9,   # параметр "scale_factor": умножаем все деления на 1.5
                          scaling=LinearBase(scale_factor=1.5),
                          include_numbers=True).shift(DOWN * 0.9)
        la = Text("LinearBase(scale_factor=1.0)  # default", font_size=22,
                  color=GREY_B).next_to(base, UP, buff=0.25)
        lb = Text("LinearBase(scale_factor=1.5)", font_size=22,
                  color=GREY_B).next_to(wide, DOWN, buff=0.25)
        win.play(Create(base), Create(wide), FadeIn(la), FadeIn(lb), run_time=0.8)   # две числовые прямые появляются вместе
        win.play(Wait(0.8))   # ждём 0.8 с
        win.close()   # закрываем окно RTM
```

Что делает этот код: положение деления `NumberLine` = `scaling.function(value)`, отображённое на ось, поэтому `scale_factor=1.5` сдвигает каждое деление наружу в 1.5× (точка 0 остаётся на месте), а значения подписей не меняются — визуально «деления растягиваются».

`inverse_function` — обратная к ней; `n2p` / `p2c` используют её для восстановления реального значения.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-linearbase.mp4" controls width="560"></video>

> Две числовые прямые используют **один и тот же `x_range` с изменённым только `scaling`**: при `scale_factor ≠ 1` деления больше не заполняют всю линию (manim не выполняет повторную нормализацию автоматически); это поведение вышестоящего кода, одинаковое в обоих движках.
>
> Чтобы настроить масштаб (например, ось квадратного корня / квадрата), создайте подкласс `_ScaleBase` и переопределите `function` / `inverse_function` (при необходимости `get_custom_labels`).

См. также: [Числовая прямая NumberLine](01-NumberLine.md) · [Двумерная система координат](02-Axes.md) · [Сетки и комплексная плоскость](04-Grids-and-Complex-Plane.md)