# Синтаксис .animate и generate_target() / MoveToTarget

`Mobject.animate` — это синтаксический сахар для «измени свойство, и оно анимируется»; `win.play` / `AnimationGroup` / `Succession` в RTM явно распознают построитель `.animate` и автоматически преобразуют его, а `MoveToTarget` тоже поддерживается.

## Параметры

### `Mobject.animate` (`_AnimationBuilder`)

```python
@property
def animate(self) -> _AnimationBuilder: ...

win.play(sq.animate.shift(RIGHT))                    # сдвиг
win.play(sq.animate.set_fill(RED).set_opacity(0.5))  # цепочка: несколько методов создают одну анимацию
win.play(sq.animate(run_time=2).rotate(PI / 2))      # параметры анимации идут сразу после .animate(...), передаются только один раз
win.play(sq.animate(rate_func=there_and_back).shift(RIGHT))
```

`Mobject.animate` — это свойство, возвращающее `_AnimationBuilder`: внутри он сначала вызывает `generate_target()`, записывает каждый метод цепочки в список, а `win.play` компонует их в **одну** анимацию.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `**kwargs` (сразу после `.animate(...)`) | `Any` | — | **что можно передать**: атрибуты, которые можно установить через `setattr` на объект анимации: `run_time`, `rate_func`, `reverse_rate_function`, … **Можно передать только один раз, до обращения к любому методу**; запись их после метода в цепочке или повторная передача вызывает `ValueError`. `lag_ratio=...` не отбрасывается: он устанавливается через `setattr` на объект анимации на этапе сборки — при наличии подобъектов он выполняет каскад по семейству, и RTM рендерит нормально; для одиночной анимации без дочерних объектов параметр не даёт эффекта, но теперь явно вызывает `UserWarning` вместо молчаливого игнорирования |
| цепные вызовы методов | — | — | например, `.shift(RIGHT)`, `.set_fill(RED)`, `.rotate(PI/2)`: сами по себе не параметры; все записываются в список и компонуются `win.play` в одну анимацию |

> **Возвращает**: `_AnimationBuilder`; `win.play(...)` автоматически преобразует его в анимацию.

### `generate_target` / `MoveToTarget`

```python
def generate_target(self) -> None: ...
MoveToTarget(mobject, **kwargs)
```

`.animate` — это сахар для `generate_target()` + `MoveToTarget`; когда **целевое состояние требует сложных вычислений** (сначала разместить и выровнять `target`, затем воспроизвести), используйте явную форму: `c.generate_target()` копирует объект в `c.target`, свободно изменяйте `c.target` и в конце вызовите `win.play(MoveToTarget(c))`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательный) | объект, который движется к своему `target`; сначала нужно вызвать `generate_target()`, чтобы у него появился `target`. Воспроизведение без этого вызова: версия ManimCE вызывает `ValueError` при создании, а собственная версия RTM вызывает `AttributeError: 'NoneType' object has no attribute 'copy'` в `begin()` (встроенный `.target` у `Mobject` равен `None`) |
| `**kwargs` | `Any` | — | общие параметры `Animation` (`run_time`, `rate_func`, `lag_ratio`, …), без дополнительных параметров |

> **Возвращает**: `generate_target()` ничего не возвращает (он прикрепляет копию к `mobject.target`); `MoveToTarget(...)` возвращает экземпляр анимации для передачи в `win.play(...)`.

#### Пример: три формы .animate + generate_target / MoveToTarget

Пример демонстрирует три формы `.animate`, а также явные `generate_target()` + `MoveToTarget`:

- цепочный `.animate.shift(...)`;
- `.animate(run_time=1.3).set_color(RED).rotate(PI/5)` (kwargs сразу после `.animate(...)`, несколько методов компонуются в одну анимацию);
- `.animate(rate_func=there_and_back).scale(0.55)`;
- явные `ci.generate_target()` + `MoveToTarget(ci, run_time=1.2)`.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    RED,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    VGroup,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    MoveToTarget,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_03_animate_Syntax(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w / h / hidden
        win.scene = self                          # параметр win.scene

        title = Text("03-.animate syntax and MoveToTarget", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.2 + DOWN * 1.9)
        ci = Circle(radius=0.7, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 3.2 + DOWN * 1.9)

        # —— Шаг 1: sq.animate.shift(...) ——
        l1 = Text("win.play(sq.animate.shift(RIGHT * 1.6))", font_size=30, color=GREY_B)
        l1.to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l1, shift=DOWN), FadeIn(sq), FadeIn(ci), run_time=0.4)
        win.play(sq.animate.shift(RIGHT * 1.6))                  # параметр .animate + цепной метод shift
        win.play(Wait(0.2))

        # —— Шаг 2: kwargs сразу после .animate(...), несколько цепных методов ——
        win.play(FadeOut(l1), run_time=0.3)
        l2 = Text("win.play(sq.animate(run_time=1.3)", font_size=30, color=GREY_B)
        l3 = Text("              .set_color(RED).rotate(PI/5))", font_size=30, color=GREY_B)
        sig2 = VGroup(l2, l3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.4)
        win.play(sq.animate(run_time=1.3)                         # параметр .animate(run_time=…) (можно передать только один раз)
                 .set_color(RED)                                  # цепной метод 1
                 .rotate(PI / 5))                                 # цепной метод 2 (компонуется в одну анимацию)
        win.play(Wait(0.2))

        # —— Шаг 3: rate_func записан в .animate(...) ——
        win.play(FadeOut(sig2), run_time=0.3)
        l4 = Text("win.play(sq.animate(rate_func=there_and_back).scale(0.55))",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.4)
        win.play(sq.animate(rate_func=there_and_back).scale(0.55))   # параметр rate_func (туда и обратно)
        win.play(Wait(0.2))

        # —— Шаг 4: явные generate_target() + MoveToTarget ——
        win.play(FadeOut(l4), run_time=0.3)
        l5 = Text("ci.generate_target();  ci.target.set_fill(RED, 0.4)", font_size=28, color=GREY_B)
        l6 = Text("                 .shift(2 * RIGHT + UP).scale(0.5)", font_size=28, color=GREY_B)
        l7 = Text("win.play(MoveToTarget(ci, run_time=1.2))", font_size=28, color=GREY_B)
        sig4 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.4)
        ci.generate_target()                                      # параметр generate_target()
        ci.target.set_fill(RED, 0.4).shift(2 * RIGHT + UP).scale(0.5)
        win.play(MoveToTarget(ci, run_time=1.2))                  # параметр MoveToTarget(mobject, run_time)
        win.play(Wait(0.3))

        win.play(FadeOut(VGroup(title, sq, ci, sig4)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_03_animate_Syntax,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "03-animate-Syntax.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

«Что делает этот код»: четыре шага —

- ① `sq.animate.shift(RIGHT * 1.6)` — простейшее «измени свойство, и оно анимируется»;
- ② `sq.animate(run_time=1.3).set_color(RED).rotate(PI / 5)` — параметры анимации сразу после `.animate(...)` и ещё два цепных метода, скомпонованные в одну 1,3-секундную анимацию перекрашивания + вращения;
- ③ `sq.animate(rate_func=there_and_back).scale(0.55)` — rate function записывается в `.animate(...)`, поэтому масштабирование идёт «туда и обратно»;
- ④ `ci.generate_target()` создаёт целевую копию для круга; после изменения цвета/позиции/размера `ci.target` `MoveToTarget(ci, run_time=1.2)` перемещает его туда за один раз.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/03-animate-Syntax.mp4" controls width="560"></video>

> Примечание: у одного и того же mobject в рамках одного `play` может быть только один `.animate`; для нескольких шагов объединяйте их в цепочку. `.animate` интерполирует между «набором точек до изменения ↔ набором точек после изменения», поэтому вращение по сложной траектории или по длинному пути идёт по прямой, а не по дуге — для таких задач используйте `Rotate`, `MoveAlongPath` или `ValueTracker + updater`. Когда целевое состояние нужно вычислить до воспроизведения, `generate_target()` + `MoveToTarget` интуитивнее.

Не продемонстрировано: .animate(lag_ratio=...) — без видео: вывод расследования — параметр не отбрасывается (он устанавливается через `setattr` на объект анимации на этапе сборки), при наличии подобъектов он выполняет каскад по семейству, и RTM рендерит нормально; для одиночной анимации без дочерних объектов он не даёт эффекта, но теперь явно вызывает `UserWarning` вместо молчаливого игнорирования; `@override_animate` / `@override_animation` — подключены (`Animation.__new__` обращается к реестру переопределений + резервный поиск `animation_override_for` по тому же имени в пространствах имён, `use_override=False` сохраняет исходный класс, `.animate` проходит через регрессионную проверку `@override_animate`), всё ещё не продемонстрировано: требуется подкласс пользовательского Mobject.

---

См. также: [Жизненный цикл и общие параметры](01-Lifecycle-and-Common-Parameters.md) · [параметры play и wait](02-play-and-wait-Parameters.md) · [Create и семейство рисования](../Creation-and-Removal/01-Create-and-the-Drawing-Family.md)