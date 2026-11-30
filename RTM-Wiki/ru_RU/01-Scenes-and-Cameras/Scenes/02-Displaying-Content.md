# Отображение содержимого: добавление / удаление и z-порядок

Размещайте объекты на экране, убирайте их и настраивайте порядок их перекрытия. RTM рисует каждый кадр в соответствии с порядком `scene.mobjects`, поэтому порядок добавления — это порядок отрисовки: добавленные раньше находятся ниже, более поздние их перекрывают. Список переднего плана (`foreground_mobjects`) всегда рисуется поверх.

## Параметры

### `Scene.add`

```python
def add(self, *mobjects: Mobject | OpenGLMobject) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | объекты, которые нужно поместить на экран; можно передать несколько сразу. **принимает** любой `Mobject`; рисуются от фона к переднему плану в порядке добавления (добавленные раньше ниже), а также возвращает сам `Scene` для цепочки вызовов. Объект, уже находящийся в сцене и добавленный повторно через `add`, перемещается наверх |

#### Пример: `Scene.add`

Три фигуры добавляются по одной, так что сразу видно, кто кого перекрывает; объект, только что добавленный анимацией (маленький зелёный квадрат), сразу оказывается наверху.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Text,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создать окно RTM
        win.scene = self   #привязать manim-сцену с именем "self" к окну RTM с именем "win"
        back = Square(color=BLUE, side_length=2.5)   #первый добавленный квадрат
        mid = Circle(color=RED, radius=1.6)   #второй добавленный круг
        top = Triangle(color=YELLOW).scale(1.3).shift(RIGHT * 2.2)   #третий добавленный треугольник
        self.add(back)   #добавленные раньше рисуются внизу
        self.add(mid, top)   #добавленные позже перекрывают их; можно передать несколько сразу
        self.add(Text("add order = paint order", font_size=36, color=WHITE).to_edge(UP))   #текст, добавленный последним, находится наверху
        win.play(Wait(0.5))   #подождать 0.5 с, чтобы увидеть, кто кого перекрывает
        win.play(FadeIn(Square(color=GREEN, side_length=1.2)), run_time=0.5)   #объект, только что добавленный анимацией, сразу оказывается наверху
        win.play(Wait(0.5))   #подождать ещё 0.5 с
        win.close()   #закрыть окно RTM
```

Что делает этот код: сначала добавляется синий квадрат, затем красный круг, затем жёлтый треугольник и, наконец, строка заголовка. Поскольку отрисовка идёт снизу вверх в порядке добавления, круг перекрывает квадрат, треугольник перекрывает круг, а заголовок перекрывает все фигуры.

Затем `FadeIn` вводит маленький зелёный квадрат; он считается «объектом, только что добавленным анимацией» и точно так же сразу оказывается наверху. Во всём процессе нет ни одного вызова z-порядка — всё опирается на порядок `add`.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-add.mp4" controls width="560"></video>

> Примечание: добавление объекта через анимацию подчиняется тому же правилу: если `x` в `win.play(FadeIn(x))` отсутствует в сцене, он регистрируется и добавляется в конец списка (наверх); объект, уже находящийся в сцене (даже дочерний для какого-нибудь `Group`), не пересортировывается и остаётся на месте.

### `Scene.remove`

```python
def remove(self, *mobjects: Mobject) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | объекты, которые нужно убрать с экрана; можно передать несколько сразу; возвращает сам `Scene`. Работает и с дочерними объектами: удаление одного дочернего объекта из `Group` «растворяет» группу, а оставшиеся элементы остаются объектами верхнего уровня |

#### Пример: `Scene.remove`

Круг перекрывает квадрат; `remove` убирает круг, и квадрат под ним становится виден.

```python
from real_time_manim import Scene, Square, Circle, BLUE, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создать окно RTM
        win.scene = self   #привязать manim-сцену с именем "self" к окну RTM с именем "win"
        back = Square(color=BLUE, side_length=2.5)   #квадрат, который перекрывают
        front = Circle(color=RED, radius=1.6)   #круг сверху
        self.add(back, front)   #поместить на экран круг, перекрывающий квадрат
        win.play(Wait(0.5))   #сначала ясно увидеть, что "круг перекрывает квадрат"
        self.remove(front)   #убрать круг с экрана, открыв квадрат под ним
        win.play(Wait(0.5))   #подождать ещё 0.5 с, чтобы увидеть результат
        win.close()   #закрыть окно RTM
```

Что делает этот код: сначала он помещает квадрат и круг в сцену (круг добавлен позже и перекрывает квадрат) и ждёт 0.5 секунды, чтобы вы увидели перекрытие; затем `remove` убирает круг с экрана — перекрытый синий квадрат сразу становится полностью виден — и ждёт ещё 0.5 секунды до завершения.

`remove` срабатывает мгновенно и не требует анимации.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-remove.mp4" controls width="560"></video>

> Примечание: объект, переданный в `remove`, должен находиться в сцене (иначе ничего не произойдёт). Внутри RTM идёт через тот же вход: анимации «исчезновения», такие как `Uncreate`, `FadeOut`, при завершении вызывают `scene.remove`, чтобы убрать объект.

### `Scene.clear`

```python
def clear(self) -> Self:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| (нет параметров) | — | — | очистка в одно действие: опустошает оба списка — `mobjects` и `foreground_mobjects`. Возвращает сам `Scene`. Часто используется для переключения сцен «как перелистывание страницы» |

#### Пример: `Scene.clear`

После очистки экрана ставится новый заголовок — прямо как при перелистывании страницы.

```python
from real_time_manim import Scene, Square, Circle, Text, BLUE, RED, YELLOW, GREEN, LEFT, RIGHT, UP
from real_time_manim.vulkan_bind import MLWindow, Wait

class ClearDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создать окно RTM
        win.scene = self   #привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.add(Square(color=BLUE, side_length=2).shift(LEFT * 2))   #разместить квадрат
        self.add(Circle(color=RED, radius=1.2).shift(RIGHT * 2))   #разместить круг
        self.add(Text("before clear", font_size=40, color=YELLOW).to_edge(UP))   #добавить заголовок
        win.play(Wait(0.5))   #сначала посмотреть, что на экране
        self.clear()   #очистка в одно действие: и mobjects, и foreground_mobjects уходят с экрана
        self.add(Text("after clear", font_size=40, color=GREEN).to_edge(UP))   #разместить новый заголовок
        win.play(Wait(0.5))   #на экране остаётся только новый заголовок
        win.close()   #закрыть окно RTM
```

Что делает этот код: сначала он размещает квадрат, круг и жёлтый заголовок и ждёт 0.5 секунды, чтобы увидеть содержимое; затем `clear()` убирает всё с экрана сразу (заодно очищая список переднего плана), ставит новый зелёный заголовок и ждёт 0.5 секунды — экран переходит от «трёх объектов» к «одному заголовку», то есть происходит одно перелистывание страницы.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-clear.mp4" controls width="560"></video>

> Примечание: `clear()` лишь убирает объекты из сцены, но не уничтожает сами объекты; чтобы использовать их снова, достаточно ещё раз вызвать `add`. Он очищает и `foreground_mobjects`, поэтому после очистки передний план нужно регистрировать заново.

### Настройка z-порядка: `bring_to_front` / `bring_to_back` / `add_foreground_mobject(s)` / `remove_foreground_mobject(s)`

```python
def bring_to_front(self, *mobjects: Mobject) -> Scene:
def bring_to_back(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobjects(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobject(self, mobject: Mobject) -> Scene:
def remove_foreground_mobjects(self, *to_remove: Mobject) -> Scene:
def remove_foreground_mobject(self, mobject: Mobject) -> Scene:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*mobjects` / `mobject` | `Mobject` | — | объекты, чей z-порядок нужно изменить. `bring_to_front` повторно `add`-ит их наверх; `bring_to_back` перемещает их вниз; оба возвращают сам `Scene` |
| `*to_remove` / `mobject` | `Mobject` | — | объекты, которые нужно зарегистрировать/снять с регистрации как передний план. Объекты переднего плана всегда рисуются поверх (даже когда позже добавляются другие объекты или появляются и исчезают объекты анимации); удобно для заголовков, легенд, рамок увеличителя |

#### Пример: настройка z-порядка

Квадрат меняет слой, а большой круг пролетает по заголовку: сначала видно, как «кто сверху» меняется с помощью `bring_to_front` / `bring_to_back`, затем — как заголовок, будучи зарегистрирован как передний план, перекрывает большой круг, а после снятия регистрации снова оказывается перекрыт им.

```python
from real_time_manim import Scene, Square, Circle, Text, BLUE, RED, GREEN, YELLOW, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZorderDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создать окно RTM
        win.scene = self   #привязать manim-сцену с именем "self" к окну RTM с именем "win"
        self.play = win.play   #правило отрисовки поверх пересортировывает объекты внутри win.play, поэтому сначала подключите его
        blue = Square(color=BLUE, side_length=2.2).shift(LEFT * 0.6)   #синий квадрат, добавленный первым
        red = Square(color=RED, side_length=2.2).shift(RIGHT * 0.6)   #красный квадрат, добавленный позже и перекрывающий синий
        title = Text("z-order", font_size=40, color=YELLOW).to_edge(UP)   #заголовок, который нужно вывести поверх
        self.add(blue, red)   #красный сверху, синий снизу
        win.play(Wait(0.5))
        self.bring_to_front(blue)   #переместить синий квадрат наверх
        win.play(Wait(0.5))
        self.bring_to_back(blue)   #вернуть синий квадрат на самый низ
        win.play(Wait(0.5))
        self.add(title)   #сначала поместить заголовок на экран как обычный объект
        sweep = Circle(color=GREEN, radius=2.8, fill_opacity=1).shift(LEFT * 9 + UP * 3.5)   #сплошной большой круг, который пролетит по заголовку
        self.add(sweep)   #круг, добавленный позже и перекрывающий заголовок
        win.play(sweep.animate.shift(RIGHT * 8), run_time=0.8)   #большой круг пролетает и перекрывает заголовок
        self.add_foreground_mobject(title)   #зарегистрировать заголовок как передний план: он сразу всплывает наверх
        win.play(Wait(0.5))   #подождать 0.5 с: заголовок перекрывает круг
        self.remove_foreground_mobject(title)   #снять регистрацию переднего плана; но заголовок уже был перемещён в конец списка функцией add, поэтому остаётся наверху
        self.bring_to_back(title)   #чтобы вернуть его вниз, нужно всё равно отправить его назад вручную
        win.play(Wait(0.5))   #подождать 0.5 с: заголовок снова перекрыт кругом
        win.close()   #закрыть окно RTM
```

Что делает этот код: два перекрывающихся квадрата; `bring_to_front(blue)` заставляет синий квадрат перекрыть красный, а `bring_to_back(blue)` отправляет его обратно под красный — принадлежность области перекрытия соответственно меняется.

Затем сплошной зелёный круг пролетает слева направо по заголовку и перекрывает его; в этот момент `add_foreground_mobject(title)` регистрирует заголовок как передний план, и он сразу всплывает над зелёным кругом. Наконец, `remove_foreground_mobject(title)` снимает регистрацию переднего плана, а `bring_to_back(title)` отправляет его обратно вниз, так что заголовок снова перекрыт зелёным кругом.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-zorder.mp4" controls width="560"></video>

> Примечание: две ловушки.
>
> ① `add_foreground_mobject` внутри снова `add`-ит объект (`Scene.add` по пути применяет своё правило переднего плана и перемещает его в конец списка), поэтому он часто «попутно» оказывается наверху; `remove_foreground_mobject` **только удаляет из списка переднего плана**, объект остаётся в конце списка и по-прежнему рисуется поверх — чтобы действительно вернуть его вниз, нужно самому вызвать `bring_to_back` (последняя часть примера демонстрирует именно этот шаг).
>
> ② Каждый `win.play` подтягивает объекты переднего плана наверх в соответствии со списком переднего плана, поэтому заголовок переднего плана не будет перекрыт объектами анимации, добавленными позже.

### `Scene.replace` / утилиты запроса сцены

```python
def replace(self, old_mobject: Mobject, new_mobject: Mobject) -> None:
def get_attrs(self, *keys: str) -> list[Any]:
def get_top_level_mobjects(self) -> list[Mobject]:
def get_mobject_family_members(self) -> list[Mobject]:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `old_mobject` | `Mobject` | — | заменяемый объект; он уже должен находиться в сцене, иначе возбуждается `ValueError`. Если это дочерний объект какой-либо `Group`, он заменяется на месте внутри группы |
| `new_mobject` | `Mobject` | — | новый объект, встающий на его место; он не должен уже находиться в сцене. Возвращаемого значения нет; порядок отрисовки остаётся прежним, заменяется только это одно место |

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `*keys` | `str` | — | имена атрибутов (только для `get_attrs`). Три функции запроса возвращают соответственно список значений атрибутов, список объектов верхнего уровня и плоский список всех объектов и их дочерних объектов |

#### Пример: `Scene.replace`

Треугольник заменяется квадратом на месте, а красная точка рядом остаётся на месте — тот же порядок отрисовки, заменено одно место.

```python
from real_time_manim import Scene, Square, Triangle, Dot, GREEN, ORANGE, RED, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #создать окно RTM
        win.scene = self   #привязать manim-сцену с именем "self" к окну RTM с именем "win"
        tri = Triangle(color=GREEN).scale(1.3).shift(LEFT * 2.5)   #треугольник, который будет заменён
        dot = Dot(color=RED, radius=0.35).shift(RIGHT * 2.5)   #красная точка рядом, для контроля
        self.add(tri, dot)   #поместить оба объекта на экран
        print("before replace: top-level = %d" % len(self.get_top_level_mobjects()))   #запрос через утилиту get_top_level_mobjects
        win.play(Wait(0.5))
        self.replace(tri, Square(color=ORANGE, side_length=1.8).shift(LEFT * 2.5))   #заменить треугольник квадратом на месте
        print("after replace: top-level = %d" % len(self.get_top_level_mobjects()))   #количество не изменилось; замена произошла на месте
        win.play(Wait(0.5))
        win.close()   #закрыть окно RTM
```

Что делает этот код: он помещает зелёный треугольник слева и красную точку справа для контроля и сначала считает объекты верхнего уровня с помощью `get_top_level_mobjects()` (2). После ожидания 0.5 секунды он заменяет треугольник оранжевым квадратом на месте с помощью `replace` и снова считает — по-прежнему 2, что показывает: это лишь замена без добавления/удаления, и красная точка рядом совершенно не затронута.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-replace.mp4" controls width="560"></video>

> Примечание: после `replace` не ссылайтесь больше на старый объект (его больше нет в сцене).
>
> При подсчёте учитывайте: ожидания, идущие через manim-овский `Wait`, например `self.wait(...)`, оставляют пустой `Mobject` в `scene.mobjects` (поведение вышестоящей библиотеки), из-за чего `len(self.mobjects)` становится на 1 больше; `win.play(Wait(...))` так не делает (подробности см. в [Play и ожидание](03-Play-and-Wait.md)).

---

См. также: [Основы Scene](01-Scene-Basics.md) · [Play и ожидание](03-Play-and-Wait.md) · [Быстрый старт](../../00-Getting-Started/02-Quickstart.md) · [Синтаксис animate](../../02-Mobjects/07-animate-Syntax.md)