# Синтаксис `.animate`

Превращение «любого метода, вызываемого у объекта» в анимацию перехода — самый распространённый приём в live-предпросмотре.

## Параметры

### `.animate` (свойство)

```python
def animate(**play_kwargs) -> _AnimationBuilder
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `**play_kwargs` | `Any` | — | ключевые слова сразу после `.animate(...)` — **не параметры `Scene.play`**; они устанавливаются через `setattr` на объект анимации после его создания (`run_time=`, `rate_func=`, `lag_ratio=`…); они **должны идти сразу после `.animate`, до вызова метода** |

> **Возвращает**: `_AnimationBuilder`, который `Scene.play` в итоге превращает в анимацию. `mob.set_fill(RED)` изменяет мгновенно, `mob.animate.set_fill(RED)` проигрывает анимацию перехода; несколько методов можно объединить в цепочку в **одну** анимацию.

**Три распространённые ловушки**

1. Один и тот же объект может присутствовать только один раз в рамках одного `play`: пишите `m.animate.shift(RIGHT).rotate(PI)`, а не разбивайте на две анимации.
2. `.animate` — это **линейная интерполяция между точками**, а не анимация по траектории; чтобы двигаться по пути или непрерывно поворачивать на угол, используйте `MoveAlongPath` / `Rotate` / `Rotating`.
3. Чтобы отслеживать непрерывные изменения `ValueTracker`, используйте updater, а не `.animate`.

#### Пример: сдвиг, цепочки, параметры play и `set`

Красный квадрат выполняет обычный сдвиг, объединяет «масштабирование + поворот» в одну двухэтапную анимацию, затем передаёт параметры play через `animate(run_time=..., rate_func=there_and_back)`.

Оранжевый прямоугольник демонстрирует `set` с `animate`.

```python
from real_time_manim import Scene, Square, Rectangle, \
    RED, ORANGE, DOWN, LEFT, RIGHT, PI, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimateBasicDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать RTM-окно
        win.scene = self   # привязать manim-окно с именем "self" к RTM-окну с именем "win"
        s = Square(color=RED, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   # красный квадрат
        self.add(s)   # добавить в сцену
        win.play(s.animate.shift(RIGHT * 1.6), run_time=0.5)   # самый простой ".animate": сдвиг
        win.play(s.animate.scale(1.5).rotate(PI / 6), run_time=0.6)   # цепочка: одна анимация в два этапа
        win.play(s.animate(run_time=0.8, rate_func=there_and_back).shift(DOWN), run_time=0.8)   # параметры play сразу после ".animate"
        rect = Rectangle(width=2.0, height=1.0, color=ORANGE, fill_opacity=0.6).shift(RIGHT * 3.5)   # оранжевый прямоугольник
        self.add(rect)   # добавить в сцену
        win.play(rect.animate.set(width=5.0), run_time=0.5)   # set через animate: подгонка под целевые размеры
        win.play(Wait(0.4))   # подождать 0,4 с
        win.close()   # закрыть RTM-окно
```

Что делает этот код: красный квадрат выполняет три шага.

- `animate.shift`: самый простой вариант — сдвиг.
- `animate.scale(1.5).rotate(PI / 6)`: объединяет масштабирование и поворот **вместе**, поэтому одна анимация плавно выполняет оба действия (если разбить на два play, сначала будет поворот, затем масштабирование — совершенно другой вид).
- `animate(run_time=0.8, rate_func=there_and_back).shift(DOWN)`: параметры play сразу после `.animate`, поэтому квадрат уходит вниз и возвращается.

Оранжевый прямоугольник справа демонстрирует `rect.animate.set(width=5.0)`: анимацию перехода, которая подгоняет объект под **целевые размеры** (а не масштабирует на коэффициент).

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-animate.mp4" controls width="560"></video>

> Примечание:
>
> - Параметры в скобках у `.animate(...)` **принимают только** атрибуты, допустимые для `setattr` на объекте анимации (`run_time` / `rate_func` / `lag_ratio` / `reverse_rate_function`…); если поместить их в позицию аргументов метода, они станут аргументами метода — `animate.shift(2)` и `animate(run_time=2)` — совершенно разные вещи.
> - Цепочка методов выполняется по порядку, а `run_time` — общая длительность **всей цепочки**.
> - `lag_ratio=0.3` не влияет на объект **без submobject'ов**; теперь RTM выдаёт `UserWarning`, чтобы явно сообщить об этом, а не молчать.

### `override_animate` (декоратор уровня модуля)

```python
def override_animate(method: types.MethodType) -> Callable[[types.MethodType], types.MethodType]
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `method` | несвязанный метод | — | переопределяемый метод (определённый в подклассе `Mobject`) |

> **Возвращает**: декоратор. Он задаёт для пользовательского метода, «какую анимацию проигрывать при вызове через `.animate`»: декорированный метод возвращает `Animation`, и `.animate.method(...)` проигрывает её вместо «выполнить напрямую, затем интерполировать». **Ограничение**: переопределённый метод **не может** находиться в одной цепочке с другими методами в том же `.animate`.

#### Пример: обычный вызов против вызова через `.animate`

`PulseSquare` определяет обычный метод `pulse` (масштабирует напрямую, мгновенно) и связывает его с анимацией `Transform` через `@override_animate(pulse)`.

Левый блок вызывается напрямую и растёт мгновенно; правый блок вызывается через `.animate` и растёт плавно.

```python
from real_time_manim import Scene, Square, \
    PURPLE, LEFT, RIGHT, Transform, override_animate
from real_time_manim.vulkan_bind import MLWindow, Wait

class PulseSquare(Square):   # пользовательский подкласс: связать обычный метод с выделенной анимацией
    def pulse(self, scale_factor):   # обычный вызов: масштабировать напрямую (мгновенно)
        self.scale(scale_factor)

    @override_animate(pulse)   # указать для "pulse", какую анимацию проигрывать при вызове через ".animate"
    def _pulse_animation(self, scale_factor, anim_args=None):   # параметры совпадают с исходным методом, плюс anim_args
        if anim_args is None:
            anim_args = {}
        target = self.copy().scale(scale_factor)   # целевая форма
        return Transform(self, target, **anim_args)   # вернуть анимацию: плавно преобразовать


class OverrideDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать RTM-окно
        win.scene = self   # привязать manim-окно с именем "self" к RTM-окну с именем "win"
        ds = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   # слева: прямой вызов
        ds2 = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(RIGHT * 3.5)   # справа: вызов через animate
        self.add(ds, ds2)   # добавить в сцену
        ds.pulse(1.4)   # прямой вызов → идёт через обычный метод (растёт мгновенно)
        win.play(Wait(0.5))   # увидеть мгновенное изменение
        win.play(ds2.animate.pulse(1.4), run_time=0.6)   # вызов ".animate" → заменяется возвращённой анимацией (плавно)
        win.play(Wait(0.4))   # подождать 0,4 с
        win.close()   # закрыть RTM-окно
```

Что делает этот код: `PulseSquare.pulse(1.4)` обычно — просто «прямой `scale`»; левый блок вызывается напрямую и вырастает за один кадр.

В том же классе метод, декорированный `@override_animate(pulse)`, определяет, «что проигрывать при вызове через `.animate`»: `ds2.animate.pulse(1.4)` у правого блока запускает его, метод возвращает `Transform` (снимок после масштабирования), и правый блок растёт **плавно**. Один метод, два стиля вызова, два поведения — в этом и суть переопределения.

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-override.mp4" controls width="560"></video>

> Примечание:
>
> - Метод-декоратор (`_xxx_animation`, начинающийся с подчёркивания) имеет сигнатуру из параметров исходного метода плюс `anim_args` (параметры play внутри `.animate(...)`); его возвращаемое значение должно быть `Animation`.
> - Переопределённый метод **нельзя** смешивать с другими методами в одной цепочке `.animate` (это даёт ошибку или обходит переопределение).
> - Прямой вызов всегда идёт через исходную реализацию; сохраняйте оба поведения, различая их с помощью этого декоратора.

### `add_animation_override` / `animation_override_for` (методы класса)

```python
def add_animation_override(animation_class: type[Animation],
                           override_func: FunctionOverride) -> None
def animation_override_for(animation_class: type[Animation]) -> FunctionOverride | None
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | заменяемый класс анимации, например `FadeIn` |
| `override_func` | вызываемый объект | — | функция, возвращающая новую анимацию и принимающая параметры конструктора |

> **Возвращает**: `None` для первого; зарегистрированную функцию или `None` для второго. Позволяет программно регистрировать/запрашивать «заменяющую реализацию класса анимации для этого подкласса» — слой под `@override_animate`. Действует **только для текущего класса** (не для подклассов); повторная регистрация одного и того же класса анимации вызывает `MultiAnimationOverrideException`.

#### Пример: регистрация FadeIn → FadeOut

Зарегистрируйте «`FadeIn` становится `FadeOut`» для `FlashSquare`: выведите результат поиска в реестре, и проигрывание `FadeIn(sq)` фактически выполнит fade-out — видимый квадрат исчезнет на месте.

```python
from real_time_manim import Scene, Square, \
    TEAL, FadeIn, FadeOut, Transform
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlashSquare(Square):   # просто класс-носитель для реестра
    pass


class AddOverrideDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать RTM-окно
        win.scene = self   # привязать manim-окно с именем "self" к RTM-окну с именем "win"
        FlashSquare.add_animation_override(FadeIn, lambda mobject, **kwargs: FadeOut(mobject))   # регистрация: FadeIn становится FadeOut
        print("override_for(FadeIn) =", FlashSquare.animation_override_for(FadeIn))   # поиск: получить зарегистрированную функцию
        print("override_for(Transform) =", FlashSquare.animation_override_for(Transform))   # не зарегистрировано: None
        sq = FlashSquare(color=TEAL, side_length=1.4, fill_opacity=0.7)   # бирюзовый квадрат
        self.add(sq)   # добавить в сцену
        win.play(FadeIn(sq), run_time=0.6)   # в коде указан FadeIn; реестр подменяет его на FadeOut (видимый объект исчезает на месте)
        win.play(Wait(0.4))   # подождать 0,4 с
        win.close()   # закрыть RTM-окно
```

Что делает этот код: всего три шага.

- Сначала зарегистрируйте правило для класса `FlashSquare` — «когда этому классу встречается `FadeIn`, подставить функцию, возвращающую `FadeOut`».
- `animation_override_for(FadeIn)` находит только что зарегистрированную функцию, а `animation_override_for(Transform)` ничего не находит и возвращает `None`.
- Затем для бирюзового квадрата, **уже находящегося на экране**, вызывается `win.play(FadeIn(sq))` — реестр срабатывает, фактически выполняется `FadeOut`, и квадрат исчезает на месте.

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-add_override.mp4" controls width="560"></video>

> Примечание: регистрация выполняется **на уровне класса** и **не наследуется подклассами**; повторная регистрация одного и того же класса анимации вызывает `MultiAnimationOverrideException` (удалите старую перед изменением).
>
> Этот API ниже уровнем, чем `@override_animate`: он заменяет **по классу анимации**, тогда как `@override_animate` заменяет **по методу**; для повседневных пользовательских анимаций предпочитайте второй вариант.

---

См. также: [Копирование, производные и состояние](06-Copying-Deriving-and-State.md) | [Анимации с updater](09-Updater-Animations.md)