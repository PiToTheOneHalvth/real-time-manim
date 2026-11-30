# 확률과 표본 공간 SampleSpace

RTM은 일반 벡터 폴백 렌더러를 사용합니다 (2026-10-11 실제 렌더링으로 확인됨; 폴백이 올바르게 그려집니다). 실제로 핸드북 9장에는 `SampleSpace` 항목 하나만 있습니다 (`Tree`와 `Bayes` 같은 다른 확률 mobject는 포함되지 않습니다).

## SampleSpace

`SampleSpace(height=3, width=3, fill_color=DARK_GREY, fill_opacity=1, stroke_width=0.5, stroke_color=LIGHT_GREY, default_label_scale_val=1)`

확률 영상에서 사용되는 2D 직사각형 '표본 공간' 블록(확률 비디오에서 사용되는 상자)입니다. 확률 목록에 따라 가로/세로로 하위 블록으로 분할할 수 있으며, 중괄호와 텍스트 라벨이 붙습니다. `Rectangle`의 하위 클래스이고, `sample_space[i]`는 i번째 블록을 인덱싱합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `height` / `width` | `float` | `3` / `3` | 크기 |
| `fill_color` | `ParsableManimColor` | `DARK_GREY` | 채우기 색상 |
| `fill_opacity` | `float` | `1` | 불투명도 |
| `stroke_width` | `float` | `0.5` | 획 두께 |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | 획 색상 |
| `default_label_scale_val` | `float` | `1` | 라벨 크기 비율 |

## 메서드 개요

| 메서드 | 시그니처 | 빈도 | 용도 |
| --- | --- | --- | --- |
| `add_title` | `(title="Sample space", buff=0.25) -> None` | 🟡 | 상단에 `Tex` 제목을 추가합니다 (너무 넓으면 상자 너비에 맞게 자동 축소) |
| `divide_horizontally` | `(*args, **kwargs) -> None` | 🟡 | 가로로 분할합니다; 결과는 `horizontal_parts`에 저장되고 자기 자신에 `add`됩니다 |
| `divide_vertically` | `(*args, **kwargs) -> None` | 🟡 | 세로로 분할합니다; 결과는 `vertical_parts`에 저장됩니다 |
| `get_horizontal_division` | `(p_list, colors=[GREEN_E, BLUE_E], vect=DOWN) -> VGroup` | ⚪ | 가로 조각만 생성하고 추가하지 않습니다 |
| `get_vertical_division` | `(p_list, colors=[MAROON_B, YELLOW], vect=RIGHT) -> VGroup` | ⚪ | 세로 조각만 생성하고 추가하지 않습니다 |
| `get_division_along_dimension` | `(p_list, dim, colors, vect) -> VGroup` | ⚪ | 일반 분할 (`dim`: 0=세로, 1=가로) |
| `complete_p_list` | `(p_list) -> list[float]` | ⚪ | 확률 합이 1보다 작을 때 나머지를 자동으로 채웁니다 |
| `add_label` | `(label) -> None` | ⚪ | `self.label`에 라벨 문자열을 기록합니다 (mobject를 생성하지 않음) |
| `get_side_braces_and_labels` | `(labels, direction=LEFT, **kwargs) -> VGroup` | 지원되지 않음 | `horizontal_parts`에 중괄호와 라벨을 추가합니다. **상위 manim 0.21에 버그가 있습니다; 호출하면 충돌합니다** (아래 참조) |
| `get_top_braces_and_labels` | `(labels, **kwargs) -> VGroup` | 지원되지 않음 | 위와 동일 (`vertical_parts` 상단에 중괄호 추가) |
| `get_bottom_braces_and_labels` | `(labels, **kwargs) -> VGroup` | 지원되지 않음 | 위와 동일 (하단) |
| `get_subdivision_braces_and_labels` | `(parts, labels, direction, buff=0.1, min_num_quads=1) -> VGroup` | 지원되지 않음 | 세 가지의 일반화 버전; 충돌의 원인입니다 (아래 참조) |
| `add_braces_and_labels` | `() -> None` | ⚪ | 이미 생성된 중괄호와 라벨을 자기 자신에 병합합니다 |

> **위의 네 가지 '중괄호 + 라벨' 도우미는 모두 manim 0.21에서 사용할 수 없습니다** (두 엔진 모두 동일):
> `get_subdivision_braces_and_labels`는 `min_num_quads`를 `Brace(...)`에 전달합니다
> (`manim/mobject/graphing/probability.py:159`), 하지만 0.21의 `Brace`에는 더 이상 해당 형식 매개변수가 없어서
> `TypeError: Mobject.__init__() got an unexpected keyword argument 'min_num_quads'`가 발생합니다.
> 중괄호 라벨을 얻으려면 **`Brace(part, direction)` + `brace.get_text(...)`로 직접 구현**하세요. 이것이 바로 이 페이지의 예제들이 하는 방식입니다.

## 매개변수 (분할용)

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `p_list` | `float \| Iterable[float]` | 필수 | 각 블록의 비율 (합이 1보다 작으면 `1-sum` 자동 채움) |
| `colors` | `Sequence[ParsableManimColor]` | 메서드 표 참조 | 색 구성표 (`color_gradient` 적용) |
| `vect` | `Vector3D` | 메서드 표 참조 | 분할/라벨의 방향 |
| `labels` | `list[str \| VMobject]` | 필수 | 각 블록의 라벨 |
| `buff` | `float` | `0.1` | 중괄호 간격 |
| `min_num_quads` | `int` | `1` | 중괄호 세분화 세그먼트 수 |

## 예제 1: `divide_vertically` + 중괄호 라벨

`divide_vertically(p_list, colors, vect)`는 확률 목록에 따라 상자를 세로로 여러 블록으로 분할합니다; 결과는 `poly.vertical_parts`에 저장되고 자기 자신에 `add`됩니다; `poly[i]`도 i번째 블록을 직접 인덱싱합니다. 이 예제는 0.37 / 0.13 / 0.50의 세 블록으로 분할한 후, 첫 번째와 마지막 블록에 `Brace` + 값 라벨을 부착합니다.

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class VerticalDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("09-SampleSpace", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        poly = SampleSpace(width=2, height=2, stroke_width=5, fill_opacity=0.1)   # 표본 공간 상자
        poly.divide_vertically(   # "divide_vertically": 확률 목록에 따라 세로로 분할
            p_list=np.array([0.37, 0.13, 0.5]),   # 매개변수 "p_list": 각 블록의 비율 (합이 1 미만이면 나머지 자동 채움)
            colors=[BLACK, WHITE, GRAY],   # 매개변수 "colors": 색 구성표 (자동으로 그라데이션 적용)
            vect=RIGHT)   # 매개변수 "vect": 분할 방향
        poly.add_title("Sample space")   # "add_title": 상자 위 제목
        win.play(Create(poly), run_time=0.8)   # 상자와 분할 블록 그리기
        win.play(Wait(0.5))   # 0.5초 대기

        b0 = Brace(poly.vertical_parts[0], LEFT)   # 블록 0 왼쪽에 중괄호 부착
        t0 = b0.get_text("0.37")   # "get_text": 중괄호 옆 라벨
        b2 = Brace(poly.vertical_parts[2], RIGHT)   # 가장 오른쪽 블록의 오른쪽에 부착
        t2 = b2.get_text("0.50")
        win.play(FadeIn(b0), FadeIn(t0), run_time=0.4)   # 두 라벨이 하나씩 페이드 인
        win.play(FadeIn(b2), FadeIn(t2), run_time=0.4)
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일:

- `divide_vertically`는 `p_list`의 비율에 따라 너비를 나눕니다; `colors`에는 3개의 항목만 있으므로 → 블록당 하나의 색상이 됩니다 (블록이 3개보다 많으면 `color_gradient`로 보간합니다).
- `add_title`은 `Tex`로 상자 위에 제목을 씁니다 (너무 넓으면 상자 너비에 맞게 자동 축소됩니다).
- 중괄호는 `vertical_parts[i]`의 왼쪽/오른쪽에 부착된 표준 `Brace`이며, `get_text`가 그 옆에 라벨 줄을 제공합니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-basic.mp4" controls width="560"></video>

> 참고:
>
> - `add_title`은 내부적으로 `Tex(title)`을 사용하므로 **제목에 `_`를 넣지 마세요** (수식 모드 아래첨자, `Missing $ inserted` 오류 발생); 밑줄을 표시하려면 이스케이프하거나 `Text`를 대신 사용하세요.
> - `p_list`의 합이 1 이하이면, `complete_p_list`는 부족분을 자동으로 마지막 블록에 채웁니다.

## 예제 2: `divide_horizontally` + 부족분 자동 채움

`divide_horizontally`는 동일한 로직의 가로 버전입니다; 결과는 `grid.horizontal_parts`에 저장됩니다. 이 예제는 `[0.4, 0.25]`만 제공하며, 나머지 0.35가 자동으로 세 번째 블록으로 채워집니다.

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HorizontalDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("09-divide_horizontally", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        grid = SampleSpace(height=2.5, width=3, fill_opacity=0.6)   # 더 납작한 표본 공간
        grid.divide_horizontally(   # "divide_horizontally": 확률 목록에 따라 가로로 분할
            p_list=[0.4, 0.25],   # 두 블록 = 0.65; 나머지 0.35는 complete_p_list에 의해 세 번째 블록으로 채워짐
            colors=[GREEN_E, BLUE_E],
            vect=DOWN)   # 매개변수 "vect": 분할 방향
        grid.add_title("horizontal division")   # 제목은 분할 방법을 나타냄 (Tex에 `_`를 넣지 마세요)
        win.play(Create(grid), run_time=0.8)   # 세 블록 그리기
        win.play(Wait(0.5))   # 0.5초 대기

        labels = ["0.40", "0.25", "0.35"]
        braces = [Brace(grid.horizontal_parts[i], LEFT) for i in range(3)]   # 각 행 왼쪽에 중괄호 하나씩
        texts = [braces[i].get_text(labels[i]) for i in range(3)]
        win.play(*[FadeIn(b) for b in braces], run_time=0.4)   # 세 중괄호 함께 페이드 인
        win.play(*[FadeIn(t) for t in texts], run_time=0.4)   # 세 라벨 함께 페이드 인
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 가로 분할 후, `horizontal_parts`는 위에서 아래로 배열됩니다; `colors=[GREEN_E, BLUE_E]`는 색상이 두 개뿐이므로 → 세 블록이 그라데이션으로 색칠됩니다. `complete_p_list`는 1 미만인 부분을 끝에 채우므로, 세 번째 블록의 라벨은 자동으로 계산된 `0.35`입니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-horizontal.mp4" controls width="560"></video>

> 참고:
>
> - `horizontal_parts[i]`는 **하위 블록 mobject**이므로 `Brace` / 색상 / 애니메이션을 직접 적용할 수 있습니다.
> - `parts.braces`와 `parts.labels`는 저 네 가지 도우미를 통해서만 기록됩니다 (0.21에서 고장남).

관련: [막대 차트 BarChart](08-BarChart.md) · [컨테이너와 그룹화](../04-Shapes-and-Text/06-Containers-and-Grouping.md) · [불리언 연산](../04-Shapes-and-Text/05-Boolean-Operations.md)