# Специальные входы: Broadcast

Раздел руководства «7.4 Специальные входы» здесь охватывает только один класс, `Broadcast`: он испускает копии, распространяющиеся кольцо за кольцом из фокальной точки, создавая эффект ряби радара/сонара.

Проверено, что это рендерится — `Broadcast` отсутствует в собственном списке экспорта анимаций RTM; в примерах используется собственный `Broadcast` manim, отрендеренный через таймлайн RTM, причём работу обеспечивает патч `_spec.Broadcast` в RTM. У каждого из двух наборов параметров есть свой клип.

## Параметры

### Broadcast

```python
Broadcast(mobject, focal_point=ORIGIN, n_mobs=5, initial_opacity=1, final_opacity=0,
          initial_width=0.0, remover=True, lag_ratio=0.2, run_time=3, **kwargs)
```

Наследует `Broadcast(LaggedStart) ← AnimationGroup`, из `animation/specialized.py`. Из `focal_point` он **испускает `n_mobs` копий фигуры, распространяющихся кольцо за кольцом**: каждая копия выполняет `Restore` от `initial_width` до своего исходного размера, а её непрозрачность меняется от `initial_opacity` до `final_opacity`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | фигура, которая транслируется (внутренне копируется `n_mobs` раз, оригинал не затрагивается). **принимает** любой векторный объект, например `Circle`, `Dot` |
| `focal_point` | `Sequence[float]` | `ORIGIN` | центр испускания. **принимает** координатную точку — как именованные, так и позиционные значения строго применяются (исправлено 2026-10-16: явное `focal_point=ORIGIN` даёт семантику руководства, а позиционная форма `Broadcast(mob, ORIGIN, 3)` больше не вызывает `TypeError`). Если он не передан, патч RTM по-прежнему берёт центр mobject (существовавшее ранее отличие; значение по умолчанию оставлено без изменений, чтобы существующие рендеры не менялись; оба примера передают его явно) |
| `n_mobs` | `int` | `5` | количество копий |
| `initial_opacity` | `float` | `1` | начальная непрозрачность (0–1) |
| `final_opacity` | `float` | `0` | конечная непрозрачность (0–1) |
| `initial_width` | `float` | `0.0` | начальная ширина (`0` — старт из точки, `0.2` — старт из маленького круга) |
| `remover` | `bool` | `True` | удалять копии по завершении |
| `lag_ratio` | `float` | `0.2` | коэффициент запаздывания между кольцами (чем он больше, тем сильнее выражено «одно за другим») |
| `run_time` | `float` | `3` | общая длительность |
| `**kwargs` | `Any` | — | передаются в `LaggedStart`/`AnimationGroup` (например, `rate_func`) |

> **Возвращает**: `Animation` (передайте его в `play`, чтобы воспроизвести). Он опирается на `LaggedStart` — RTM также рендерит его собственным классом manim (см. измерения в [Композиция](../Композиция/01-AnimationGroup-и-коэффициенты-задержки-LaggedStart-LaggedStartMap.md)).

#### Пример: радиоволна из 6 колец, распространяющаяся из фокальной точки в прозрачность

Бирюзовое кольцо копируется 6 раз; копии ступенчато увеличиваются от маленького круга и исчезают, образуя кольцо за кольцом волны, распространяющейся наружу.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("03-Broadcast", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        l1 = Text("Broadcast(ring, focal_point=ORIGIN, n_mobs=6,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.3, run_time=3.7)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # метка сигнатуры
        focal = Dot(point=DOWN * 1.4, radius=0.07, color=TEAL_A)   # центр испускания
        ring = Circle(radius=2.0, color=TEAL_A).move_to(focal)   # кольцо, которое транслируется
        win.play(FadeIn(sig, shift=DOWN), FadeIn(focal), run_time=0.9)   # плавно показать метку и фокальную точку
        win.play(Broadcast(ring, focal_point=focal.get_center(), n_mobs=6,   # параметр "focal_point / n_mobs"
                           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,   # параметр "opacity / initial_width"
                           lag_ratio=0.3, run_time=3.7))   # параметр "lag_ratio / run_time"
        win.play(Wait(1.6))   # удерживать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: он помещает большое кольцо на бирюзовую фокальную точку внизу кадра, и `Broadcast` копирует его 6 раз; каждая копия увеличивается от маленького круга `initial_width=0.2` обратно до полного размера, с запаздыванием `lag_ratio=0.3`, пока её непрозрачность падает с 1 до 0 — кольцо за кольцом радиоволны, распространяющейся наружу.

`remover=True` очищает копии по завершении, оставляя только фокальную точку.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast.mp4" controls width="560"></video>

> Примечание: если `focal_point` не передан, значением по умолчанию по-прежнему остаётся центр mobject (существовавшее ранее отличие RTM, оставленное без изменений, чтобы существующие рендеры не менялись); только **явное** значение соответствует семантике руководства — и теперь как именованные, так и позиционные значения строго применяются (оба примера передают его явно как именованный аргумент).

#### Пример: набор для сравнения с другой фокальной точкой, меньшим числом колец и полупрозрачным завершением

Второй набор параметров: 4 кольца, более широкий старт, завершение на 40% непрозрачности, большее запаздывание и `rate_func=smooth`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastTunedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        title = Text("03-BroadcastTuned", font_size=34, color=YELLOW).to_edge(UP)   # заголовок страницы
        win.play(Write(title), run_time=1.0)   # вывести заголовок

        l1 = Text("Broadcast(ring, focal_point=SPOT, n_mobs=4,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.5, run_time=3.4, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # метка сигнатуры
        spot = Dot(point=LEFT * 2.6 + DOWN * 1.4, radius=0.09, color=GREY_B)   # новый центр испускания
        ring = Circle(radius=1.5, color=TEAL_A).move_to(spot)   # кольцо меньшего размера
        win.play(FadeIn(sig, shift=DOWN), FadeIn(spot), run_time=0.9)   # плавно показать метку и фокальную точку
        win.play(Broadcast(ring, focal_point=spot.get_center(), n_mobs=4,   # параметр "n_mobs=4" (меньше колец)
                           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,   # параметр "opacity / initial_width" (полупрозрачное завершение)
                           lag_ratio=0.5, run_time=3.4, rate_func=smooth))   # параметр "lag_ratio / rate_func"
        win.play(Wait(1.6))   # удерживать, чтобы увидеть результат
        win.close()   # закрыть окно RTM
```

Что делает этот код: фокальная точка перемещается на серую точку слева в кадре, радиус кольца становится 1.5, и весь набор параметров заменяется:

- всего 4 кольца;
- старт уже шириной в полкольца (`initial_width=0.5`);
- в конце останавливается на 40% непрозрачности;
- запаздывание увеличено до `lag_ratio=0.5`;
- `rate_func=smooth`.

Рябь получается малочисленнее, медленнее и «бледнее». При просмотре рядом два примера показывают, как каждый параметр из таблицы выше действует сам по себе.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast_tuned.mp4" controls width="560"></video>

Не показано: `remover` у `Broadcast` — видео нет: в конце удаляются внутренние копии, которые после `final_opacity=0` неотличимы на экране. В разделе руководства нет других пунктов.

> **Обновление 2026-10-16**: значение `focal_point` по умолчанию по-прежнему остаётся центром mobject (существовавшее ранее отличие RTM; значение по умолчанию не изменено, чтобы существующие рендеры оставались прежними), но явное значение теперь строго применяется — именованный аргумент `focal_point=ORIGIN` даёт семантику руководства, а позиционная форма `Broadcast(mob, ORIGIN, 3)` больше не вызывает `TypeError` сразу (раньше это приводило к сбою).

---

См. также: [AnimationGroup и коэффициенты запаздывания](../Композиция/01-AnimationGroup-и-коэффициенты-задержки-LaggedStart-LaggedStartMap.md) · [Анимации вращения](01-Анимации-вращения-Rotate-и-Rotating.md)
