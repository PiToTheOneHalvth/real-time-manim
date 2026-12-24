# Updaters: методы Mobject

Прикрепите к объекту функцию, которая «выполняется каждый кадр»: следование, накопление движения, живые показания.

## Параметры

### add_updater

```python
def add_updater(update_function: _Updater, index: int | None = None,
                call_updater: bool = False) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `update_function` | callable | — | `f(mob)` — форма без зависимости от времени, один раз за кадр; `f(mob, dt)` — форма с зависимостью от времени, где `dt` — секунды с предыдущего кадра |
| `index` | `int` или `None` | `None` | позиция вставки; `None` добавляет в конец (это определяет порядок выполнения) |
| `call_updater` | `bool` | `False` | при `True` он выполняется один раз сразу после прикрепления (`dt=0`) |

> **Возвращает**: self. **Объект с updater должен быть добавлен в сцену через `self.add(...)`, чтобы им управляли** (`ValueTracker` ничем не отличается, см. [ValueTracker](10-ValueTracker-анимируемые-числа.md)). Updater-функции продолжают работать во время анимаций.

#### Пример: с зависимостью от времени vs. без зависимости от времени

Вращающийся квадрат несёт один updater с зависимостью от времени (`f(mob, dt)`); метка несёт две updater-функции без зависимости от времени — одна каждый кадр записывает фиксированную длину стороны `1.00` (она не читает ширину ограничивающего прямоугольника, меняющуюся при вращении, поэтому число остаётся стабильным и не дрожит), другая использует `index=0, call_updater=True`, чтобы сразу пристыковаться к нижней стороне квадрата и следовать за ним всё время.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   #синий квадрат
        self.add(sq)   #добавить в сцену (объект с updater должен быть в сцене, чтобы управляться)
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #с зависимостью от времени f(mob, dt): поворот на 90° в секунду
        sq.add_updater(spin)   #прикрепить updater
        lbl = DecimalNumber(1.0, num_decimal_places=2, color=YELLOW).scale(0.7).shift(LEFT * 3.5 + DOWN * 1.6)   #метка показаний
        val = lambda d: d.set_value(round(float(sq.side_length), 2))   #non-time-based f(mob): read the square's bounding-box width every frame
        pos = lambda d: d.next_to(sq, DOWN, buff=0.3)   #без зависимости от времени: метка следует за квадратом
        lbl.add_updater(val)   #по умолчанию добавляется в конец списка
        lbl.add_updater(pos, index=0, call_updater=True)   #вставить в начало и сразу выполнить один раз при прикреплении
        self.add(lbl)   #добавить метку в сцену
        win.play(Wait(1.7))   #удерживать 1.7 секунду: квадрат продолжает вращаться, а число — обновляться
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=1.0)   #updater-функции продолжают работать во время анимации
        win.play(Wait(1.6))   #ждать 1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: синий квадрат несёт **updater с зависимостью от времени** — `f(mob, dt)`, поворачивающий на `dt × 90°` за кадр (ровно 90° за секунду), — и вращается с заметно постоянной скоростью во время `Wait` длительностью 1.7 секунды.

Пока квадрат вращается, ширина его ограничивающего прямоугольника могла бы постоянно меняться, но updater жёлтой числовой метки каждый кадр записывает фиксированную `sq.side_length` (`1.00`), поэтому число стоит на месте и больше не скачет; другой updater без зависимости от времени удерживает метку прикреплённой под квадратом. `index=0` вставляет updater позиции в начало списка выполнения, а `call_updater=True` ставит его на место сразу при прикреплении.

Во время финальной анимации `animate.shift` вращение продолжается, метка перемещается вместе с квадратом, а число остаётся стабильным `1.00`.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-add_updater.mp4" controls width="560"></video>

> Примечание: **не кешируйте значения в параметрах** updater-функции без зависимости от времени — именно запись `d.next_to(sq, UP, buff=0.3)`, при которой позиция `sq` читается заново каждый раз, позволяет не отставать; то же касается синтаксического сахара `always.next_to`.
>
> Забыть `self.add` для объекта — самая частая причина того, что «updater ничего не делает».

### remove_updater / clear_updaters

```python
def remove_updater(update_function: _Updater) -> Self
def clear_updaters(recursive: bool = True) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `update_function` | callable | — | передаваемое значение должно быть **тем же объектом функции** (сохраните его в переменной) |
| `recursive` | `bool` | `True` | только для `clear_updaters`: очищать ли также подобъекты |

> **Возвращает**: self. `remove_updater` удаляет **один** updater по ссылке; `clear_updaters` очищает все (если одна и та же функция была прикреплена несколько раз, удаляются все).

#### Пример: прикрепление, удаление, повторное прикрепление, очистка

Именованная `spin` прикрепляется и вращает; `remove_updater(spin)` снимает её по тому же объекту функции; анонимная функция подставляется, чтобы заставить квадрат падать, и наконец `clear_updaters()` стирает всё разом — каждый шаг проверяется выводом количества.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveClearDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #зелёный квадрат
        spin = lambda m, dt: m.rotate(dt * 120 * DEGREES)   #оставить именованной: для удаления нужен тот же объект функции
        sq.add_updater(spin)   #прикрепить
        self.add(sq)   #добавить в сцену
        print("updaters after attach =", len(sq.get_updaters()))   #1
        win.play(Wait(1.2))   #он начинает вращаться
        sq.remove_updater(spin)   #удалить по тому же объекту функции
        print("updaters after remove =", len(sq.get_updaters()))   #0
        sq.add_updater(lambda m, dt: m.shift(DOWN * dt))   #прикрепить другую анонимную функцию: падение на 1 в секунду
        win.play(Wait(1.0))   #он падает
        sq.clear_updaters()   #очистить все updater-функции (рекурсивно)
        print("updaters after clear =", len(sq.get_updaters()))   #0
        win.play(Wait(1.6))   #ждать 1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: зелёный квадрат сначала прикрепляет именованную `spin` и вращается 1.2 с (в консоли `updaters after attach = 1`); `remove_updater(spin)` передаёт **тот же объект функции**, чтобы снять её, и квадрат сразу останавливается (`0`); затем прикрепляется анонимная функция, заставляющая его равномерно падать в течение 1.0 с; наконец `clear_updaters()` очищает всё, и падение тоже прекращается (`0`).

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-remove_clear.mp4" controls width="560"></video>

> Примечание: `remove_updater` требует ту же функцию по **равенству ссылок** — на анонимную `lambda m, dt: ...` нельзя сослаться снова, поэтому сохраните её в переменной, если хотите её удалить.
>
> `clear_updaters(recursive=True)` рекурсивно очищает подобъекты; передайте `recursive=False`, чтобы очистить только собственные.

### suspend_updating / resume_updating / update

```python
def suspend_updating(recursive: bool = True) -> Self
def resume_updating(recursive: bool = True) -> Self
def update(dt: float = 0, recursive: bool = True) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `recursive` | `bool` | `True` | применять ли рекурсивно к подобъектам |
| `dt` | `float` | `0` | только для `update`: секунды, передаваемые updater-функциям с зависимостью от времени |

> **Возвращает**: self. `suspend_updating` приостанавливает выполнение, но **функция остаётся в списке**; `resume_updating` при возобновлении сразу выполняет её один раз с `dt=0`; `update(dt)` запускает её один раз вручную — обычно его вызывает цикл рендеринга, и он нужен только вне `Scene` (интерактивные скрипты, модульные тесты); пока выполнение приостановлено, `update` полностью его пропускает.

#### Пример: вращение → остановка → снова вращение → запуск вручную

Вращающийся квадрат работает 1.0 с, затем приостанавливается (стоит 1.0 с), снова вращается после возобновления 0.8 с и наконец один раз запускается вручную через `update(dt=0)`.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SuspendDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=RED, side_length=1.0, fill_opacity=0.6).shift(UP * 1.5)   #красный квадрат
        sq.add_updater(lambda m, dt: m.rotate(dt * 120 * DEGREES))   #поворот на 120° в секунду
        self.add(sq)   #добавить в сцену
        win.play(Wait(1.0))   #он начинает вращаться
        sq.suspend_updating(recursive=True)   #пауза: функция всё ещё в списке, просто не выполняется
        win.play(Wait(1.0))   #он перестаёт вращаться
        sq.resume_updating(recursive=True)   #возобновление: сразу выполнить один раз с dt=0
        win.play(Wait(0.8))   #он снова вращается
        sq.update(dt=0, recursive=True)   #запустить один раз вручную (нужно только вне цикла рендеринга)
        win.play(Wait(1.6))   #ждать 1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: после того как красный квадрат прикрепляет updater вращения, он проходит четыре этапа.

- Во время первого `Wait` он вращается с постоянной скоростью.
- Во время второго `Wait`, после `suspend_updating(recursive=True)`, он полностью останавливается (updater всё ещё прикреплён к списку, просто не выполняется).
- `resume_updating` возобновляет его, и на третьем этапе он снова вращается.
- Наконец `sq.update(dt=0, recursive=True)` запускает его один раз вручную (`dt=0`, поэтому видимого эффекта нет — этот API предназначен для использования вне цикла рендеринга, а видео показывает, что это не нарушает нормальный ритм).

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-suspend.mp4" controls width="560"></video>

> Примечание:
>
> - Типичное использование — `suspend_updating` **во время анимации**, чтобы updater не мешал интерполяции, а затем `resume_updating` по её окончании.
> - При возобновлении он один раз запускает updater-функции без зависимости от времени с `dt=0`, поэтому следующие метки сразу возвращаются на место.
> - `update` нужен редко — RTM автоматически управляет каждым кадром.

### always (свойство)

```python
def always.method(*args, **kwargs) -> _UpdaterBuilder
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*args`, `**kwargs` | `Any` | — | параметры, передаваемые напрямую целевому методу |

> **Возвращает**: `_UpdaterBuilder` (действует сразу после прикрепления). `t.always.next_to(sq, UP)` эквивалентно `t.add_updater(lambda m: m.next_to(sq, UP), call_updater=True)`; каждый метод в цепочке — это **свой независимый** updater. Не пишите методы только для чтения вроде `mob.always.get_value(...)` — параметры вычисляются один раз при прикреплении, поэтому для значений, которые нужно пересчитывать каждый кадр, используйте `add_updater`.

#### Пример: следующая метка

Одна строка, `tag.always.next_to(sq, UP, buff=0.3)`, настраивает следование — пока квадрат движется, метка всё время остаётся приклеенной над ним.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.0)   #синий квадрат
        self.add(sq)   #добавить в сцену
        tag = Text("tag", font_size=28, color=YELLOW)   #следующая метка
        tag.always.next_to(sq, UP, buff=0.3)   #синтаксический сахар: эквивалентно add_updater(..., call_updater=True)
        self.add(tag)   #добавить в сцену
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   #метка следует всё время
        win.play(Wait(1.6))   #ждать 1.6 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: одна строка, `tag.always.next_to(sq, UP, buff=0.3)`, прикрепляет «метка всегда на 0,3 прямо над квадратом» как updater (она выполняется один раз при прикреплении, поэтому с самого начала находится в нужном месте); в течение 1.5 с квадрат движется вправо, а жёлтая `tag` всё время остаётся приклеенной к нему. Это синтаксический сахар для `add_updater(lambda m: m.next_to(...), call_updater=True)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-always.mp4" controls width="560"></video>

> Примечание: параметры `.always.method(...)` **вычисляются один раз при прикреплении** — запись `t.always.next_to(sq, UP)` нормальна (`sq` является ссылкой, поэтому её позиция читается заново при каждом запуске), но не ожидайте, что она будет пересчитывать выражения параметров каждый кадр; для динамических параметров на каждый кадр честно используйте `add_updater(lambda m: m.next_to(target(), UP))`.
>
> Это не то же самое, что функция `always` уровня модуля (см. [Утилиты updater](08b-Утилиты-updater-уровень-модуля.md)).

### get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters

```python
def get_updaters() -> list[_Updater]
def get_time_based_updaters() -> list[_TimeBasedUpdater]
def has_time_based_updater() -> bool
def match_updaters(mobject: Mobject) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | только для `match_updaters`: копирует список его updater-функций (только собственных у этого объекта) |

> **Возвращает**: первые три возвращают списки / `bool` (настоящая находка для отладки); `match_updaters` возвращает self.

#### Пример: запросы и копирование

После того как квадрат прикрепляет вращение, выводятся три результата запросов; после того как `match_updaters(square)` красной точки копирует их, она тоже вращается.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class QueryMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #создать окно RTM
        win.scene = self   #привязать окно manim с именем "self" к окну RTM с именем "win"
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #зелёный квадрат
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #оставить именованной
        sq.add_updater(spin)   #прикрепить
        self.add(sq)   #добавить в сцену
        print("get_updaters =", len(sq.get_updaters()))   #1
        print("get_time_based_updaters =", len(sq.get_time_based_updaters()))   #1
        print("has_time_based_updater =", sq.has_time_based_updater())   #True
        d2 = Dot(color=RED, radius=0.1).shift(RIGHT * 3.0)   #красная точка
        d2.match_updaters(sq)   #скопировать список updater-функций sq (только собственные у sq)
        self.add(d2)   #добавить в сцену
        print("d2 updaters =", len(d2.get_updaters()))   #1
        win.play(Wait(1.6))   #оба вращаются
        win.close()   #закрыть окно RTM
```

Что делает этот код: после того как зелёный квадрат прикрепляет зависящую от времени `spin`, все три запроса проходят — `get_updaters` имеет длину 1, `get_time_based_updaters` имеет длину 1, а `has_time_based_updater` равно `True`.

Один вызов `match_updaters(sq)` у красной точки справа копирует список updater-функций квадрата (`d2 updaters = 1`), поэтому она тоже равномерно вращается — два объекта разделяют один и тот же объект функции, и оба корректно вращаются.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-query_match.mp4" controls width="560"></video>

> Примечание: `match_updaters` копирует только **собственный** список другого объекта (он не рекурсирует в подобъекты); копируется ссылка на функцию — когда одна и та же функция выполняется на двух объектах, каждый получает свой собственный `mob`, без перекрёстного влияния.
>
> Чтобы отладить «действительно ли updater прикреплён», достаточно вывода этих трёх родственных методов.

---

См. также: [Утилиты updater](08b-Утилиты-updater-уровень-модуля.md) | [ValueTracker](10-ValueTracker-анимируемые-числа.md)
