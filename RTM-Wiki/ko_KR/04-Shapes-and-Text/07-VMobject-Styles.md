# VMobject 스타일 (1): 채우기, 획 및 전체 객체 스타일

다음 메서드는 `mobject/types/vectorized_mobject.py`의 `VMobject`에 정의되어 있으며, **모든 도형 / 텍스트 / 행렬 / 표에 공통으로 적용됩니다** (`Mobject` 계층의 `scale`/`rotate`/`shift`는 이 페이지의 범위 밖입니다). 이러한 스타일 채널은 실제 렌더링으로 검증되었습니다: 핵심 `set_fill` / `set_stroke` / `set_color` 클래스가 작동하고, `set_style`의 멀티 스톱 그라데이션과 광택이 적용되며, `background_image` 텍스처 채우기만 적용되지 않습니다.

## VMobject 생성자 스타일 매개변수 (채우기/획 항목)
`VMobject(fill_color=None, fill_opacity=0.0, stroke_color=None, stroke_opacity=1.0, stroke_width=4, background_stroke_color=BLACK, background_stroke_opacity=1.0, background_stroke_width=0, sheen_factor=0.0, joint_type=None, sheen_direction=UL, close_new_points=False, cap_style=CapStyleType.AUTO, **kwargs)`: 임의의 벡터 클래스를 생성할 때 직접 전달할 수 있는 스타일 매개변수입니다; 이들은 `**kwargs`를 통해 구체적인 도형까지 전달됩니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor` | `None` | 채우기 색상 |
| `fill_opacity` | `float` | `0.0` | 채우기 불투명도 (기본적으로 채우기 없음) |
| `stroke_color` | `ManimColor` | `None` | 획 색상 |
| `stroke_opacity` | `float` | `1.0` | 획 불투명도 |
| `stroke_width` | `float` | `4` | 획 두께 (전역 기본값은 `DEFAULT_STROKE_WIDTH = 4`입니다) |
| `background_stroke_color` | `ManimColor` | `BLACK` | 배경 획 색상 (어두운 배경 위에 겹쳐지는 외곽 획) |
| `background_stroke_opacity` | `float` | `1.0` | 배경 획 불투명도 |
| `background_stroke_width` | `float` | `0` | 배경 획 두께 |
| `sheen_factor` | `float` | `0.0` | 광택 / 그라데이션 강도 |
| `sheen_direction` | `array-like` | `UL` | 광택 방향 |
| `joint_type` | `str \| None` | `None` | 모서리 결합 스타일 (`round`/`miter`/`bevel`) |
| `close_new_points` | `bool` | `False` | 새 점이 닫히는지 여부 |
| `cap_style` | `int \| str` | `AUTO` | 끝 마무리 스타일 (`round`/`square`/`projecting`) |

## VMobject.set_fill
`set_fill(color=None, opacity=None, family=True)`: 채우기 색상과 불투명도를 설정합니다; `opacity=None`은 불투명도를 변경하지 않음을 의미합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `color` | `ManimColor \| list \| None` | `None` | 채우기 색상 (색상 리스트를 주면 여러 색상 채우기가 됩니다) |
| `opacity` | `float \| None` | `None` | 채우기 불투명도 (0에서 1 사이) |
| `family` | `bool` | `True` | 하위 객체에도 적용할지 여부 |

관련 읽기: `get_fill_color()`, `get_fill_opacity()`.

## VMobject.set_stroke
`set_stroke(color=None, width=None, opacity=None, background=False, family=True)`: 획 색상, 두께, 불투명도를 설정합니다; `background=True`로 하면 "배경 획"을 변경합니다. 크기를 조정할 때 획 두께가 함께 조정되기를 원하지 않으면 `mob.scale(2, scale_stroke=True)`을 사용하세요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `color` | `ManimColor \| None` | `None` | 획 색상 |
| `width` | `float \| None` | `None` | 획 두께 |
| `opacity` | `float \| None` | `None` | 획 불투명도 |
| `background` | `bool` | `False` | 배경 획을 변경할지 여부 |
| `family` | `bool` | `True` | 하위 객체에도 적용할지 여부 |

관련 읽기: `get_stroke_width()`, `get_stroke_color()`, `get_stroke_opacity()`.

## VMobject.set_style (`background_image`만 적용되지 않음)
`set_style(fill_color=None, fill_opacity=None, stroke_color=None, stroke_width=None, stroke_opacity=None, background_stroke_color=None, background_stroke_width=None, background_stroke_opacity=None, sheen_factor=None, sheen_direction=None, background_image=None, family=True)`: 전체 벡터 스타일을 한 번에 설정합니다 (`set_fill` + `set_stroke` + 광택을 합친 버전); 매개변수가 `None`인 항목은 원래 값을 유지합니다.

> 참고: 광택 (`sheen_factor`/`sheen_direction`)과 **여러 색상 / 멀티 스톱 그라데이션 채우기**는 RTM의 Vulkan 경로에서 적용됩니다 — 멀티 스톱 그라데이션은 더 이상 단일 색상으로 평균화되지 않고, 첫 번째와 마지막 스톱을 취해 네이티브 선형 그라데이션을 실행합니다 (`render/util.py:220-351` 참조, 전용 테스트 `tests/test_gradient_fill_stops.py`). `background_image` (텍스처 채우기)만 RTM에서 적용되지 않습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor \| None` | `None` | 채우기 색상 |
| `fill_opacity` | `float \| None` | `None` | 채우기 불투명도 |
| `stroke_color` | `ManimColor \| None` | `None` | 획 색상 |
| `stroke_width` | `float \| None` | `None` | 획 두께 |
| `stroke_opacity` | `float \| None` | `None` | 획 불투명도 |
| `background_stroke_color` | `ManimColor \| None` | `None` | 배경 획 색상 |
| `background_stroke_width` | `float \| None` | `None` | 배경 획 두께 |
| `background_stroke_opacity` | `float \| None` | `None` | 배경 획 불투명도 |
| `sheen_factor` | `float \| None` | `None` | 광택 강도 |
| `sheen_direction` | `array-like \| None` | `None` | 광택 방향 |
| `background_image` | `str \| None` | `None` | 배경 텍스처 이미지 경로 — **RTM의 Vulkan 경로가 이에 연결되어 있지 않아 채워도 시각적 효과가 없습니다** |
| `family` | `bool` | `True` | 하위 객체에도 적용할지 여부 |

관련 읽기: `get_style(simple=False)`, `match_style(vmobject, family=True)`.

## VMobject.set_color
`set_color(color, family=True)`: 색상을 일괄적으로 변경합니다 (채우기와 획에 동시에 영향을 주는 편리한 진입점, `Text`/`Dot` 등에서 가장 두드러집니다).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `color` | `ManimColor` | required | 새 색상 |
| `family` | `bool` | `True` | 하위 객체에도 적용할지 여부 |

관련 읽기: `get_color()`.

## 예제

```python
sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)
sq.set_stroke(color=YELLOW, width=8)          # ManimCE 동등 표현: sq.set_stroke(...)
sq.set_color(GREEN)
```

관련: [VMobject 스타일 (2)](07b-VMobject-Styles-Advanced.md) · [기본 도형](01-Basic-Shapes.md) · [컨테이너 및 그룹화](06-Containers-and-Grouping.md)