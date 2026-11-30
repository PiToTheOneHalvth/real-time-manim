# Экранные рамки и фирменный баннер

Прямоугольники-макеты компоновки и официальный баннер с логотипом Manim — низкочастотные визуальные объекты в `frame.py` / `logo.py`.

## Параметры

### ScreenRectangle

```python
def ScreenRectangle(aspect_ratio: float = 16.0 / 9.0, height: float = 4,
                    **kwargs: Any) -> None
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `aspect_ratio` | `float` | `16/9` | соотношение сторон |
| `height` | `float` | `4` | высота |
| `**kwargs` | `Any` | — | передаются в `Rectangle` (`color=`, `fill_opacity=`, …) |

> **Возвращает**: новый `ScreenRectangle` (наследует все методы `Rectangle`). Прямоугольник, построенный по «экранному соотношению», обычно обозначающий «экран / область компоновки», и размещаемый с помощью `arrange`, `to_edge`. **Дополнительное свойство для чтения/записи `aspect_ratio`**: присваивание ему автоматически вызывает `stretch_to_fit_width`, изменяя соотношение без изменения высоты.

#### Пример: макет экрана 16:9 и `aspect_ratio`

Два экранных прямоугольника 16:9 рядом; установка `aspect_ratio` правого в 1.0 сохраняет высоту и уменьшает ширину до значения, равного высоте.

```python
from real_time_manim import Scene, ScreenRectangle, \
    BLUE, GREEN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScreenRectDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        s1 = ScreenRectangle(height=2.6, color=BLUE)   # макет экрана, сгенерированный в 16:9
        s1.shift(LEFT * 3.4)   # разместить слева
        s2 = ScreenRectangle(height=2.6, color=GREEN).next_to(s1, RIGHT, buff=0.5)   # сравнение справа
        self.add(s1, s2)   # добавить в сцену
        print("s1 width, height =", round(s1.width, 2), round(s1.height, 2))   #16:9
        win.play(FadeIn(s1), FadeIn(s2), run_time=0.5)   # плавно проявить
        s2.aspect_ratio = 1.0   # дополнительное свойство для чтения/записи: становится квадратом, высота не меняется (применяется мгновенно)
        print("s2 after =", round(s2.aspect_ratio, 2), round(s2.width, 2), round(s2.height, 2))   #1.0 2.6 2.6
        win.play(Wait(0.5))   # пауза, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: два экранных прямоугольника высотой 2.6 плавно проявляются рядом — отношение ширины к высоте у `s1` равно 4.62 : 2.6 = 16 : 9 (это можно проверить в консоли).

Затем присваивание `s2.aspect_ratio = 1.0` напрямую заставляет сеттер `stretch_to_fit_width` уменьшить ширину до 2.6, при этом **высота остаётся прежней**, так что зелёный экран становится квадратом на экране. Это базовый строительный блок для «компоновки по экранному соотношению».

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-screen_rect.mp4" controls width="560"></video>

> Примечание: присваивание `aspect_ratio` происходит **мгновенно** (для перехода напишите `animate.set(aspect_ratio=...)`); оно изменяет только ширину и никогда не затрагивает `height`.
>
> Прямоугольник-макет представляет собой область в **мировых координатах**; не ожидайте, что он автоматически будет следовать за масштабированием камеры (см. примечание о привязке к краям в [02 Позиционирование](02-Positioning.md)).

### FullScreenRectangle

```python
def FullScreenRectangle(**kwargs: Any) -> None
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | передаются в `ScreenRectangle` (например, `fill_opacity=`, `color=`) |

> **Возвращает**: новый `FullScreenRectangle`. Прямоугольник, покрывающий весь экран (его высота берётся из `config.frame_height`), обычно используется как маска или затемнённый фон: `FullScreenRectangle(fill_opacity=0.7, color=BLACK)`.

#### Пример: полноэкранная затемняющая маска

Полупрозрачная чёрная маска накладывается на сцену с белым текстом и квадратом, затемняя всё; `remove` снимает маску и восстанавливает исходное изображение.

```python
from real_time_manim import Scene, Square, Text, FullScreenRectangle, \
    BLUE, WHITE, BLACK, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FullScreenDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        txt = Text("SCENE", font_size=48, color=WHITE)   # белый текст
        sq = Square(color=BLUE, side_length=1.5).shift(DOWN * 1.5)   # синий квадрат
        self.add(txt, sq)   # добавить в сцену
        win.play(FadeIn(txt), FadeIn(sq), run_time=0.4)   # плавно проявить содержимое
        mask = FullScreenRectangle(fill_opacity=0.7, color=BLACK)   # затемняющая маска, покрывающая весь экран
        self.add(mask)   # добавить в сцену
        win.play(FadeIn(mask), run_time=0.5)   # маска проявляется: весь экран затемняется
        win.play(Wait(0.4))   # пауза, чтобы увидеть эффект маски
        self.remove(mask)   # снять маску
        win.play(Wait(0.3))   # пауза 0.3 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: сначала плавно проявляются белый текст и синий квадрат, затем проявляется `FullScreenRectangle(fill_opacity=0.7, color=BLACK)` — он автоматически покрывает весь экран (размер рассчитывать не нужно), затемняя всё до 30% яркости.

После паузы 0.4 секунды, чтобы увидеть эффект, `self.remove(mask)` снимает маску и восстанавливает исходное. Это стандартный способ сделать «затемнение для перехода».

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-fullscreen.mp4" controls width="560"></video>

> Примечание: маска строится по **размеру кадра** (`frame_height`/`frame_width`), в отличие от `ScreenRectangle`; `remove` снимает её мгновенно, поэтому для плавного исчезновения анимируйте её `fill_opacity`.
>
> Если вы `add`-ите несколько масок друг на друга, последняя добавленная рисуется сверху.

### ManimBanner

```python
def ManimBanner(dark_theme: bool = True)
def create(run_time: float = 2) -> AnimationGroup
def expand(run_time: float = 1.5, direction: str = "center") -> Succession
def scale(scale_factor: float, **kwargs: Any) -> Self
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `dark_theme` | `bool` | `True` | `True` — тёмная тема (светлый текст), `False` — светлая тема (тёмный текст) |
| `run_time` | `float` | `2` / `1.5` | длительность анимации `create` / `expand` |
| `direction` | `str` | `"center"` | направление, в которое уступает иконка при `expand`. Принимаются **только** `"left"` / `"right"` / `"center"`; любое другое значение вызывает `ValueError` |
| `scale_factor` | `float` | — | множитель масштаба |

> **Возвращает**: `create` возвращает `AnimationGroup` (форма логотипа влетает с вращением, а буква `M` плавно проявляется; это переопределение `Create`, поэтому работают и `banner.create()`, и `Create(banner)`); `expand` возвращает `Succession` (он разворачивает логотип только с иконкой в полный баннер «manim», и только после разворачивания группа букв `anim` добавляется через `add`); `scale` — переопределённая версия: она дополнительно записывает `self.scale_factor` и синхронно масштабирует ещё не смонтированную группу букв `anim`, сохраняя правильные интервалы при вызове `expand()` — **нужно использовать именно эту версию, не обходите её**. Общие атрибуты: `M`, `circle`, `square`, `triangle`, `shapes`, `anim` (появляется только после разворачивания), `font_color`, `scale_factor`.

#### Пример: create → expand → недопустимое направление

Баннер тёмной темы, масштабированный на 0.8, внизу: `create` проигрывает появление логотипа, а `expand` разворачивает его в полный фирменный текст; затем `try` демонстрирует недопустимое `direction`, вызывающее `ValueError`, и наконец печатается атрибут `anim`, чтобы подтвердить, что он смонтирован после разворачивания.

```python
from real_time_manim import Scene, ManimBanner, \
    DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BannerDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену manim с именем "self" к окну RTM с именем "win"
        banner = ManimBanner(dark_theme=True)   # баннер тёмной темы
        banner.scale(0.8)   # нужно использовать переопределённый scale: он синхронно масштабирует ещё не смонтированную группу букв
        banner.to_edge(DOWN, buff=0.8)   # разместить внизу
        print("font_color =", banner.font_color, "| scale_factor =", banner.scale_factor)   # общие атрибуты
        self.add(banner)   # добавить в сцену
        win.play(banner.create(run_time=1.2))   # форма логотипа влетает с вращением + буква M проявляется
        win.play(banner.expand(run_time=1.0, direction="center"))   # развернуть в полный баннер "manim"
        try:
            banner.expand(direction="up")   # недопустимое направление вызывает ValueError
        except ValueError as exc:
            print("expand illegal direction ->", str(exc)[:50])
        print("anim attribute =", getattr(banner, "anim", None) is not None)   # anim монтируется только после разворачивания
        win.play(Wait(0.4))   # пауза 0.4 с
        win.close()   # закрыть окно RTM
```

Что делает этот код: баннер тёмной темы `ManimBanner` сначала масштабируется через `scale(0.8)` (требуется переопределённая версия, иначе интервалы при `expand` будут неправильными) и размещается внизу; `banner.create(run_time=1.2)` проигрывает появление — форма логотипа влетает с вращением, а буква `M` плавно проявляется; затем `expand(run_time=1.0, direction="center")` заставляет иконку уступить и разворачивает её в полный фирменный текст «manim».

Наконец, `try` запускает недопустимый `expand(direction="up")`, и консоль печатает сообщение `ValueError` (принимаются только `left/right/center`); атрибут `anim` печатает `True` — группа букв монтируется только после разворачивания.

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-banner.mp4" controls width="560"></video>

> Примечание: `create`, затем `expand` — официально рекомендуемый порядок (`expand` предполагает, что логотип уже на экране); если сначала выполнить `expand`, иконка уступит ещё до того, как появилась.
>
> `banner.scale(...)` должен использовать собственную переопределённую версию баннера (она синхронно масштабирует ещё не смонтированную группу `anim`); прямой вызов `Mobject.scale(banner, ...)` нарушит интервалы между буквами при разворачивании.

---

См. также: [Прочие API](11b-Misc-APIs.md) | [Синтаксис animate](07-animate-Syntax.md)