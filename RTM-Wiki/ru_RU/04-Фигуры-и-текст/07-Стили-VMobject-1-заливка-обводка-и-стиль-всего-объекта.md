# Стили VMobject (1): заливка, обводка и стиль всего объекта

Следующие методы определены в `VMobject` в `mobject/types/vectorized_mobject.py` и **общие для всех фигур / текста / матриц / таблиц** (`scale`/`rotate`/`shift` на уровне `Mobject` выходят за рамки этой страницы). Эти каналы стиля проверены реальным рендерингом: базовые классы `set_fill` / `set_stroke` / `set_color` работают, многоступенчатый градиент и блеск `set_style` вступают в силу, и только текстурная заливка `background_image` не работает.

## Параметры стиля конструктора VMobject (элементы заливки/обводки)
`VMobject(fill_color=None, fill_opacity=0.0, stroke_color=None, stroke_opacity=1.0, stroke_width=4, background_stroke_color=BLACK, background_stroke_opacity=1.0, background_stroke_width=0, sheen_factor=0.0, joint_type=None, sheen_direction=UL, close_new_points=False, cap_style=CapStyleType.AUTO, **kwargs)`: параметры стиля, которые можно передать напрямую при создании любого векторного класса; они проходят через `**kwargs` в конкретную фигуру.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor` | `None` | цвет заливки |
| `fill_opacity` | `float` | `0.0` | непрозрачность заливки (по умолчанию без заливки) |
| `stroke_color` | `ManimColor` | `None` | цвет обводки |
| `stroke_opacity` | `float` | `1.0` | непрозрачность обводки |
| `stroke_width` | `float` | `4` | толщина обводки (глобальное значение по умолчанию — `DEFAULT_STROKE_WIDTH = 4`) |
| `background_stroke_color` | `ManimColor` | `BLACK` | цвет фоновой обводки (внешняя обводка, накладываемая на тёмный фон) |
| `background_stroke_opacity` | `float` | `1.0` | непрозрачность фоновой обводки |
| `background_stroke_width` | `float` | `0` | толщина фоновой обводки |
| `sheen_factor` | `float` | `0.0` | сила блеска / градиента |
| `sheen_direction` | `array-like` | `UL` | направление блеска |
| `joint_type` | `str \| None` | `None` | стиль соединения углов (`round`/`miter`/`bevel`) |
| `close_new_points` | `bool` | `False` | замыкаются ли новые точки |
| `cap_style` | `int \| str` | `AUTO` | стиль концов (`round`/`square`/`projecting`) |

## VMobject.set_fill
`set_fill(color=None, opacity=None, family=True)`: задать цвет и непрозрачность заливки; `opacity=None` означает не менять непрозрачность.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `color` | `ManimColor \| list \| None` | `None` | цвет заливки (список цветов даёт многоцветную заливку) |
| `opacity` | `float \| None` | `None` | непрозрачность заливки (от 0 до 1) |
| `family` | `bool` | `True` | применять ли к подобъектам |

Парные чтения: `get_fill_color()`, `get_fill_opacity()`.

## VMobject.set_stroke
`set_stroke(color=None, width=None, opacity=None, background=False, family=True)`: задать цвет, толщину и непрозрачность обводки; при `background=True` меняется «фоновая обводка». Если вы не хотите, чтобы толщина обводки масштабировалась вместе с объектом, используйте `mob.scale(2, scale_stroke=True)`.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `color` | `ManimColor \| None` | `None` | цвет обводки |
| `width` | `float \| None` | `None` | толщина обводки |
| `opacity` | `float \| None` | `None` | непрозрачность обводки |
| `background` | `bool` | `False` | менять ли фоновую обводку |
| `family` | `bool` | `True` | применять ли к подобъектам |

Парные чтения: `get_stroke_width()`, `get_stroke_color()`, `get_stroke_opacity()`.

## VMobject.set_style (не действует только `background_image`)
`set_style(fill_color=None, fill_opacity=None, stroke_color=None, stroke_width=None, stroke_opacity=None, background_stroke_color=None, background_stroke_width=None, background_stroke_opacity=None, sheen_factor=None, sheen_direction=None, background_image=None, family=True)`: задать весь векторный стиль за один раз (объединённая версия `set_fill` + `set_stroke` + блеск); элементы, параметр которых равен `None`, сохраняют исходные значения.

> Примечание: блеск (`sheen_factor`/`sheen_direction`) и **многоцветная / многоступенчатая градиентная заливка** действуют на Vulkan-пути RTM — многоступенчатый градиент больше не усредняется в один цвет, а берёт первую и последнюю ступени и запускает нативный линейный градиент (см. `render/util.py:220-351`, специальный тест `tests/test_gradient_fill_stops.py`). Только `background_image` (текстурная заливка) не действует под RTM.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor \| None` | `None` | цвет заливки |
| `fill_opacity` | `float \| None` | `None` | непрозрачность заливки |
| `stroke_color` | `ManimColor \| None` | `None` | цвет обводки |
| `stroke_width` | `float \| None` | `None` | толщина обводки |
| `stroke_opacity` | `float \| None` | `None` | непрозрачность обводки |
| `background_stroke_color` | `ManimColor \| None` | `None` | цвет фоновой обводки |
| `background_stroke_width` | `float \| None` | `None` | толщина фоновой обводки |
| `background_stroke_opacity` | `float \| None` | `None` | непрозрачность фоновой обводки |
| `sheen_factor` | `float \| None` | `None` | сила блеска |
| `sheen_direction` | `array-like \| None` | `None` | направление блеска |
| `background_image` | `str \| None` | `None` | путь к изображению фоновой текстуры — **Vulkan-путь RTM для него не подключён, поэтому его указание не даёт визуального эффекта** |
| `family` | `bool` | `True` | применять ли к подобъектам |

Парные чтения: `get_style(simple=False)`, `match_style(vmobject, family=True)`.

## VMobject.set_color
`set_color(color, family=True)`: единообразно изменить цвет (удобная точка входа, влияющая на заливку и обводку сразу, наиболее заметно на `Text`/`Dot` и подобных).

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `color` | `ManimColor` | required | новый цвет |
| `family` | `bool` | `True` | применять ли к подобъектам |

Парные чтения: `get_color()`.

## Пример

```python
sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)
sq.set_stroke(color=YELLOW, width=8)          # Эквивалент в ManimCE: sq.set_stroke(...)
sq.set_color(GREEN)
```

См. также: [Стили VMobject (2)](07b-Стили-VMobject-2-непрозрачность-блик-и-работа-с-путями.md) · [Базовые фигуры](01-Базовые-фигуры-1-дуги-окружности-и-точки.md) · [Контейнеры и группировка](06-Контейнеры-VGroup-и-группировка.md)
