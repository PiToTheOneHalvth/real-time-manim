# Проходы и волны (ShowPassingFlash, ApplyWave)

Три анимации «бегущего огня / возмущения»: луч, который проносится вдоль обводки, и рябь, пересекающая объект.

## Параметры

### `ShowPassingFlash`

```python
ShowPassingFlash(mobject, time_width=0.1, run_time=1.0, remover=True, **kwargs)
```

В каждом кадре отображается только небольшой «скользящий луч», пробегающий вдоль обводки (а не постепенное её прорисовывание); по завершении объект обрабатывается в соответствии с `remover`. Хорошо подходит для придания контуру или кривой эффекта «протекающей энергии». **Наследует** `ShowPassingFlash(Animation)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | — (обязательный) | векторный объект, вдоль которого проходит луч |
| `time_width` | `float` | `0.1` | длина луча как доля всей обводки (`1` = одна целая обводка, `2` = вдвое длиннее) |
| `run_time` | `float` | `1.0` | длительность |
| `remover` | `bool` | `True` | удалять ли объект из сцены по завершении. Начиная с 2026-10-16 **можно явно передать `False`** (раньше всегда было `True`): при `False` объект остаётся в сцене, и его полная обводка восстанавливается |
| `**kwargs` | … | — | общие параметры `Animation` (`rate_func`, `lag_ratio`, …) |

> **Возвращает**: экземпляр `ShowPassingFlash`.

Однострочник:

```python
win.play(ShowPassingFlash(RegularPolygon(5, color=DARK_GRAY).scale(2), time_width=0.5))
```

### `ShowPassingFlashWithThinningStrokeWidth`

```python
ShowPassingFlashWithThinningStrokeWidth(vmobject, n_segments=10, time_width=0.1, remover=True, **kwargs)
```

Проигрывает `n_segments` анимаций `ShowPassingFlash` с убывающей толщиной обводки и убывающей шириной луча, наложенных друг на друга, создавая проход, у которого «хвост кометы постепенно утончается» (у этого класса **нет docstring**; это собрано из исходного кода). **Наследует** `ShowPassingFlashWithThinningStrokeWidth(AnimationGroup)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — (обязательный) | векторный объект, вдоль которого проходит луч |
| `n_segments` | `int` | `10` | количество сегментов |
| `time_width` | `float` | `0.1` | начальная ширина луча |
| `remover` | `bool` | `True` | удалять ли объект по завершении |
| `**kwargs` | … | — | передаются в `ShowPassingFlash` каждого сегмента (его `time_width` сначала извлекается) |

> **Возвращает**: экземпляр `ShowPassingFlashWithThinningStrokeWidth`.

Однострочник:

```python
win.play(ShowPassingFlashWithThinningStrokeWidth(Circle(stroke_width=8), run_time=2))
```

### `ApplyWave`

```python
ApplyWave(mobject, direction=UP, amplitude=0.2, wave_func=smooth, time_width=1,
          ripples=1, run_time=2, **kwargs)
```

Посылает **рябь через объект**, периодически смещая его множество точек вдоль заданного направления и затем возвращая их обратно (в итоге форма полностью восстанавливается); `ripples` управляет числом гребней, а `time_width` — длиной волны относительно ширины объекта. **Наследует** `ApplyWave(Animation)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (обязательный) | объект, который подвергается возмущению |
| `direction` | `Vector3DLike` | `UP` | направление, в котором волна толкает точки (нормализуется) |
| `amplitude` | `float` | `0.2` | максимальное смещение |
| `wave_func` | `RateFunction` | `smooth` | функция формы отдельного гребня |
| `time_width` | `float` | `1` | длина волны как доля ширины объекта |
| `ripples` | `int` | `1` | количество рябей |
| `run_time` | `float` | `2` | длительность |
| `**kwargs` | … | — | общие параметры `Animation`. Собственный `ApplyWave` из RTM **не имеет `apply_function_kwargs`** (он не является подклассом `Homotopy`, поэтому этот kwarg поглощается `**kwargs` и не оказывает эффекта) |

> **Возвращает**: экземпляр `ApplyWave`.

Однострочник:

```python
win.play(ApplyWave(Tex("WaveWaveWave").scale(2), ripples=3, amplitude=0.3))
```

#### Пример: ShowPassingFlash / утончающийся хвост кометы / ApplyWave — поэлементная демонстрация

Клип на странице демонстрирует ShowPassingFlash → ShowPassingFlashWithThinningStrokeWidth → ApplyWave в указанном порядке, по одному сегменту на каждую, с подписью каждого параметра на экране.

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    RegularPolygon,
    Scene,
    ShowPassingFlashWithThinningStrokeWidth,
    Text,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    ApplyWave,
    FadeIn,
    FadeOut,
    ShowPassingFlash,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  используется __main__ в конце файла


class Page_01b_Sweeps_and_Waves(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # параметры w=1280 / h=720 / hidden=True
        win.scene = self                          # параметр win.scene

        title = Text("ShowPassingFlash / ApplyWave",
                     font_size=36, color=GREEN).to_edge(UP)   # заголовок использует только ASCII: резервный шрифт надёжно работает в обоих движках
        win.play(Write(title), run_time=1.5)

        # —— шаг 1: ShowPassingFlash(mobject, time_width, **kwargs) ——
        sig1 = Text("ShowPassingFlash(poly, time_width=0.5, run_time=2.5)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        poly = RegularPolygon(5, color=DARK_GRAY).scale(1.6).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlash(
                poly,                                    # параметр mobject ✓
                time_width=0.5,                          # параметр time_width=0.5 ✓ (по умолчанию 0.1: луч покрывает 50% всей обводки)
                run_time=2.5,                            # параметр **kwargs(run_time) ✓
            ),
            run_time=2.5,
        )
        # Версия из RTM по умолчанию использует remover=True, удаляя mobject из сцены по завершении, поэтому пятиугольник повторно не FadeOut-ится
        #(начиная с 2026-10-16 remover можно явно передать False, оставив объект в сцене).
        win.play(FadeOut(sig1), run_time=1.0)

        # —— шаг 2: ShowPassingFlashWithThinningStrokeWidth(
        #                vmobject, n_segments, time_width, remover, **kwargs) ——
        s2a = Text("ShowPassingFlashWithThinningStrokeWidth(", font_size=28, color=GREY_B)
        s2b = Text("    ring, n_segments=12, time_width=0.15,", font_size=28, color=GREY_B)
        s2c = Text("    remover=True, run_time=2.9)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        ring = Circle(radius=1.2, stroke_width=10, color=BLUE).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlashWithThinningStrokeWidth(
                ring,                                    # параметр vmobject ✓
                n_segments=12,                           # параметр n_segments=12 ✓ (по умолчанию 10)
                time_width=0.15,                         # параметр time_width=0.15 ✓ (по умолчанию 0.1)
                remover=True,                            # параметр remover=True ✓ (значение по умолчанию, передано явно)
                run_time=2.9,                            # параметр **kwargs(run_time) ✓
            ),
            run_time=2.9,
        )
        win.play(FadeOut(sig2), FadeOut(ring), run_time=1.0)

        # —— шаг 3: ApplyWave(mobject, direction, amplitude, wave_func,
        #                      time_width, ripples, run_time) ——
        s3a = Text("ApplyWave(txt, direction=UP, amplitude=0.35,", font_size=30, color=GREY_B)
        s3b = Text("           wave_func=smooth, time_width=1,", font_size=30, color=GREY_B)
        s3c = Text("           ripples=3, run_time=3.2)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        wtxt = Text("WaveWaveWave", font_size=46, color=YELLOW).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        win.play(
            ApplyWave(
                wtxt,                                    # параметр mobject ✓
                direction=UP,                            # параметр direction=UP ✓ (явно: направление, в котором волна толкает)
                amplitude=0.35,                          # параметр amplitude=0.35 ✓ (по умолчанию 0.2)
                wave_func=smooth,                        # параметр wave_func=smooth ✓ (форма отдельного гребня)
                time_width=1,                            # параметр time_width=1 ✓ (доля длины волны)
                ripples=3,                               # параметр ripples=3 ✓ (по умолчанию 1)
                run_time=3.2,                              # параметр run_time=2 ✓
            ),
        )
        win.play(FadeOut(sig3), FadeOut(wtxt), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Sweeps_and_Waves,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Sweeps-and-Waves.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

**Что делает этот код**: сначала выводит заголовок, затем демонстрирует три сегмента.

- Сегмент 1: тёмно-серый пятиугольник; `ShowPassingFlash` один раз проводит луч, покрывающий 50% всей обводки, по его рёбрам (1.6 с).
- Сегмент 2: синее кольцо; `ShowPassingFlashWithThinningStrokeWidth` накладывает 12 проходов с убывающей толщиной обводки, создавая «утончающийся хвост кометы».
- Сегмент 3: жёлтый текст «WaveWaveWave»; `ApplyWave` проводит через него 3 гребня снизу вверх, и по завершении форма полностью восстанавливается.

Каждый сегмент по завершении очищает сцену; в конце окно закрывается.

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01b-Sweeps-and-Waves.mp4" controls width="560"></video>

> **Примечание:**
>
> - У `ShowPassingFlash` параметр `remover` по умолчанию равен `True` (для обратной совместимости): по завершении объект **удаляется из сцены** (в примере используется значение по умолчанию, поэтому пятиугольник повторно не `FadeOut`-ится); при явном `remover=False` объект остаётся в сцене, и его полная обводка восстанавливается (`_restore_full_stroke`).
> - У `ApplyWave` параметры `time_width`/`ripples` оба задаются относительно **ширины** объекта; примените те же параметры к более широкому объекту — и волна будет более пологой.

Не демонстрируется: поведение `ShowPassingFlash` «восстановить полную обводку» (`remover=False`) после завершения — оно реализовано (параметр `remover` был доработан 2026-10-16, тест `tests/test_gap_indication_fade.py`): при `remover=True` (значение по умолчанию) `clean_up_from_scene` удаляет пятиугольник из сцены; пример демонстрирует только сам проход, поэтому на этой странице пока нет видео с `remover=False`.
См. также: [Indicate и Flash](01-Indicate-и-Flash-Indicate-Flash-Blink.md), [Circumscribe и Focus](02-Circumscribe-и-Focus-Circumscribe-FocusOn-Wiggle.md), [Ядро Transform](../Преобразования/01-Ядро-Transform-превращение-A-в-B.md)
