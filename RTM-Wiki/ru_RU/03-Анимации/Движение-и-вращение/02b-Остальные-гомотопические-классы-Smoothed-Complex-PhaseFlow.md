# Остальные гомотопические классы: Smoothed / Complex / PhaseFlow

Три класса из раздела «7.3 Homotopy» руководства помимо `Homotopy`: сглаженное поточечное переотображение, управление комплексной функцией и векторное поле, накапливающее смещение.

Все три класса проверены на возможность рендеринга (сигнатуры скопированы из руководства, исходник — `animation/movement.py`), и для каждого из трёх примеров есть собственный клип. `SmoothedVectorizedHomotopy` требует обходного решения из-за ошибки upstream при обычном рендеринге из командной строки (см. пример и примечание).

## Параметры

### SmoothedVectorizedHomotopy

```python
SmoothedVectorizedHomotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

Наследует `SmoothedVectorizedHomotopy(Homotopy)` (**без собственного `__init__`**, сигнатура полностью наследуется от `Homotopy`), из `animation/movement.py` (без docstring; структура восстановлена по исходному коду). Используется как `Homotopy`, но каждый кадр вызывает `make_smooth()` для результата, чтобы кривая оставалась гладкой (допустимо только для `VMobject`, иначе срабатывает `assert`).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | на вход принимает старые координаты и время, на выходе — новые координаты (как в `Homotopy`). **принимает** любую функцию с четырьмя аргументами |
| `mobject` | `Mobject` | — | деформируемый объект, **должен быть `VMobject`** (векторный объект) |
| `run_time` | `float` | `3` | длительность (секунды) |
| `apply_function_kwargs` | `dict \| None` | `None` | параметры, передаваемые в `Mobject.apply_function`. Исправлено (2026-10-16, тест `tests/test_gap_transform_motion.py`): настоящей причиной было то, что в upstream `VMobject.apply_function` объявлялись `about_point` / `about_edge`, но не передавались в родительский класс (так было во всех версиях 0.19–0.21), и RTM исправляет это однострочным изменением во встроенной копии плюс идемпотентным runtime-патчем (который также действует для уже импортированного внешнего manim) |
| `**kwargs` | `Any` | — | общие параметры `Animation` (`rate_func`…) |

> **Возвращает**: `Animation` (передайте его в `play`, чтобы проиграть).

#### Пример: круг, который плавно сжимается, а затем растягивается

Синий круг поточечно отображается функцией `squash(x, y, z, t)`: с ростом `t` он растягивается вдоль x и сжимается вдоль y, а его контур всё время остаётся гладким.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SmoothedHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем окно manim с именем "self" к окну RTM с именем "win"
        title = Text("02b-SmoothedVectorizedHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # выводим заголовок

        l1 = Text("SmoothedVectorizedHomotopy(squash, c, run_time=2.9,", font_size=30, color=GREY_B)
        l2 = Text("                            rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # подпись сигнатуры
        c = Circle(radius=1.0, color=BLUE).set_fill(BLUE, 0.4).shift(DOWN * 1.5)   # синий круг
        win.play(FadeIn(sig, shift=DOWN), FadeIn(c), run_time=0.9)   # плавно показываем подпись и круг

        def squash(x, y, z, t):   # параметр "homotopy": растягиваем x, сжимаем y
            return (x * (1.0 + 0.9 * t), y * (1.0 - 0.45 * t), z)
        note = Text("resampled every frame: edges slide along the curve -- inherent to the Smoothed class",
                    font_size=22, color=GREY_B).to_edge(DOWN)   #say it up front so it does not look like a bug
        self.add(note)
        win.play(SmoothedVectorizedHomotopy(squash, c, run_time=2.9, rate_func=linear))
        win.play(Wait(1.6))   #hold to view the result

        win.close()   # закрываем окно RTM
```

Что делает этот код: `squash(x, y, z, t)` отображает каждую точку в `(x*(1+0.9t), y*(1-0.45t))` — за 1,8 секунды синий круг растягивается вбок в 1,9 раза, одновременно сжимаясь по высоте вдвое.

`SmoothedVectorizedHomotopy` каждый кадр вызывает `make_smooth()` для результата, поэтому при растяжении контур остаётся гладкой кривой и никогда не образует углов.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-smoothed.mp4" controls width="560"></video>

> Примечание: в upstream manim 0.21 `SmoothedVectorizedHomotopy.interpolate_submobject` использует `VMobject`, не импортируя его, поэтому в чистом manim первая интерполяция вызывает `NameError`; добавление `movement.VMobject = VMobject` исправляет это (в RTM `compat.py` уже содержит это исправление, и пример рендерится нормально).

### ComplexHomotopy

```python
ComplexHomotopy(complex_homotopy, mobject, **kwargs)
```

Наследует `ComplexHomotopy(Homotopy)`, из `animation/movement.py`. Описывает деформацию комплексной функцией `C × [0,1] -> C`: внутри она трактует `(x, y)` как комплексное число `z`, вычисляет `complex_homotopy(complex(x, y), t)`, а затем берёт действительную и мнимую части (координата `z` не меняется).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `complex_homotopy` | `Callable[[complex, float], complex]` | — | на вход принимает комплексное число и время, на выходе — новое комплексное число. **принимает**, например, `lambda z, t: z * np.exp(1j * t * PI / 2)` (поворот в комплексной плоскости) |
| `mobject` | `Mobject` | — | деформируемый объект |
| `**kwargs` | `Any` | — | `run_time=3` и `apply_function_kwargs` из `Homotopy`, а также общие параметры `Animation` |

> **Возвращает**: `Animation` (передайте его в `play`, чтобы проиграть).

#### Пример: умножение на e^(i*t*PI/2) поворачивает фигуру на 90° на месте в комплексной плоскости

Каждая точка красного квадрата рассматривается как комплексное число; после умножения на вращающий множитель квадрат поворачивается на 90° на месте.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем окно manim с именем "self" к окну RTM с именем "win"
        title = Text("02b-ComplexHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # выводим заголовок

        l1 = Text("ComplexHomotopy(lambda z, t: z*e^(i*t*PI/2), sq,", font_size=30, color=GREY_B)
        l2 = Text("                run_time=2.9)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # подпись сигнатуры
        sq = Square(side_length=1.6, color=RED).set_fill(RED, 0.4).shift(DOWN * 1.5)   # красный квадрат
        win.play(FadeIn(sig, shift=DOWN), FadeIn(sq), run_time=0.9)   # плавно показываем подпись и квадрат
        win.play(ComplexHomotopy(lambda z, t: z * np.exp(1j * t * np.pi / 2), sq,   # параметр "complex_homotopy" (поворот в комплексной плоскости)
                                 run_time=2.9))
        win.play(Wait(1.6))   # задерживаем, чтобы увидеть результат
        win.close()   # закрываем окно RTM
```

Что делает этот код: `lambda z, t: z * np.exp(1j * t * np.pi / 2)` — это «умножение комплексного числа на число с модулем 1, аргумент которого растёт от 0 до PI/2 вместе с `t`», что геометрически равно повороту каждой точки на 90° против часовой стрелки вокруг начала координат.

За 1,8 секунды красный квадрат завершает поворот на 90° на месте, а координата `z` (перпендикулярная странице) не меняется.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-complex.mp4" controls width="560"></video>

### PhaseFlow

```python
PhaseFlow(function, mobject, virtual_time=1, suspend_mobject_updating=False,
          rate_func=linear, **kwargs)
```

Наследует `PhaseFlow(Animation)`, из `animation/movement.py` (без docstring; структура восстановлена по исходному коду). Он **накапливает смещение кадр за кадром** вдоль векторного поля `function(point) -> velocity` (смещение за кадр `Δ = virtual_time * (rate_func(a2) - rate_func(a1)) * function(p)`), заставляя фигуру двигаться вдоль фазового потока.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | векторное поле: на вход принимает точку, на выходе — скорость. **принимает**, например, `lambda p: np.array([-p[1], p[0], 0])` (поле, вращающееся вокруг начала координат) |
| `mobject` | `Mobject` | — | объект, который перемещается под действием поля |
| `virtual_time` | `float` | `1` | множитель смещения |
| `suspend_mobject_updating` | `bool` | `False` | приостанавливать ли updater'ы (в сцене без updater'ов `True`/`False` выглядят одинаково) |
| `rate_func` | `Callable` | `linear` | функция прогресса |
| `**kwargs` | `Any` | — | общие параметры `Animation` |

> **Возвращает**: `Animation` (передайте его в `play`, чтобы проиграть).

#### Пример: точка, которую векторное поле толкает, заставляя описывать дугу вокруг центра

Серая точка под действием вращающегося векторного поля описывает дугу вокруг центра, расположенного в левом нижнем углу.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class PhaseFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаём окно RTM
        win.scene = self   # привязываем окно manim с именем "self" к окну RTM с именем "win"
        title = Text("02b-PhaseFlow", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # выводим заголовок

        l1 = Text("PhaseFlow(lambda p: [-p[1]-1.3, p[0], 0], dot,", font_size=30, color=GREY_B)
        l2 = Text("          virtual_time=1.2, run_time=3.2, rate_func=linear)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # подпись сигнатуры
        dot = Dot(radius=0.13, color=GREY_B).shift(LEFT * 1.9 + DOWN * 1.3)   # точка, которую толкает векторное поле
        center = Dot(radius=0.06, color=GREY_B).shift(DOWN * 1.3)   # центр вращения векторного поля
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(dot, center)), run_time=0.9)   # плавно показываем подпись и точки
        win.play(PhaseFlow(lambda p: np.array([-p[1] - 1.3, p[0], 0.0]), dot,   # параметр "function" (векторное поле)
                           virtual_time=1.2, run_time=3.2, rate_func=linear))   # параметр "virtual_time / run_time / rate_func"
        win.play(Wait(1.6))   # задерживаем, чтобы увидеть результат
        win.close()   # закрываем окно RTM
```

Что делает этот код: векторное поле `lambda p: [-p[1]-1.3, p[0], 0]` — это поле «вращения против часовой стрелки вокруг точки `(-1.3, 0)`»; `PhaseFlow` каждый кадр интегрирует один малый шаг с текущей скоростью, и серая точка, подталкиваемая полем, описывает дугу вокруг серой точки-центра внизу.

`virtual_time=1.2` — множитель шага (чем больше, тем быстрее), а `rate_func=linear` поддерживает постоянную скорость на всём протяжении.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-phaseflow.mp4" controls width="560"></video>

Не демонстрируется:

- `apply_function_kwargs` у `SmoothedVectorizedHomotopy` — исправлен и пригоден к использованию (2026-10-16, тест `tests/test_gap_transform_motion.py`); при значении по умолчанию `None` картинка совпадает со старой версией, поэтому отдельного клипа для него на этой странице нет.
- `suspend_mobject_updating` у `PhaseFlow` — без видео: в сцене без updater'ов передача `True`/`False` выглядит совершенно одинаково (у `PhaseFlow` вообще нет параметра `apply_function_kwargs`, см. строку `**kwargs`).

---

См. также: [Вдоль пути и гомотопия](02-Движение-по-пути-и-гомотопия-MoveAlongPath-Homotopy.md) · [Анимации поворота](01-Анимации-вращения-Rotate-и-Rotating.md)
