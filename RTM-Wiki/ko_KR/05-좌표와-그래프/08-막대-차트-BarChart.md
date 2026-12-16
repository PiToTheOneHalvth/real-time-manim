# 막대 차트 BarChart

RTM은 일반 벡터 폴백 렌더러를 사용합니다(2026-10-11 실제 렌더링으로 확인함; 폴백이 올바르게 그립니다). 막대 차트는 `Axes`를 상속하므로 `c2p`, `plot`, `get_area`, `x_axis_config` / `y_axis_config`를 모두 사용할 수 있습니다.

## BarChart

`BarChart(values, bar_names=None, y_range=None, x_length=None, y_length=None, bar_colors=["#003f5c", "#58508d", "#bc5090", "#ff6361", "#ffa600"], bar_width=0.6, bar_fill_opacity=0.7, bar_stroke_width=3, **kwargs)`

생성 시 막대를 배치하고 y축에 숫자를, x축에 `bar_names` 레이블을 자동으로 추가합니다. 내부적으로 `x_range=[0, len(values), 1]`과 `tips=False`가 고정되어 있으며, x축은 기본값으로 `font_size=24`와 `label_constructor=Tex`를 사용합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `values` | `MutableSequence[float]` | 필수 | 각 막대의 값, **음수 가능** |
| `bar_names` | `Sequence[str] \| None` | `None` | x축 레이블; `values`보다 짧아도 괜찮고, **`values`보다 길면 인덱스 범위를 벗어납니다**; 음수 막대의 레이블은 자동으로 축 위에 배치됩니다 |
| `y_range` | `Sequence[float] \| None` | 자동 `[min(0,min(v)), max(0,max(v)), round(max(v)/y_length, 2)]` | y축 범위와 간격; 2-튜플을 전달하면 간격이 자동으로 채워집니다 |
| `x_length` | `float \| None` | `min(len(values), frame_width-2)` | x축 길이 |
| `y_length` | `float \| None` | `frame_height - 4` (=4) | y축 길이 |
| `bar_colors` | `Iterable[str]` | 5색 팔레트(시그니처 참조) | 막대 색상; 길이가 `values`와 다르면 자동으로 그라디언트를 보간합니다; **반드시 리스트여야 합니다** (`str`을 전달하면 v0.17 이후 제거되며 경고합니다) |
| `bar_width` | `float` | `0.6` | 막대 너비(0~1, 셀의 비율) |
| `bar_fill_opacity` | `float` | `0.7` | 채우기 불투명도 |
| `bar_stroke_width` | `float` | `3` | 막대 획 두께 |
| `**kwargs` | — | — | `Axes`로 전달됨: `x_axis_config`, `y_axis_config`, `y_range` 등 |

주요 속성: `bars` (`VGroup[Rectangle]`), `values`, `bar_names`, `bar_colors`, `x_labels`, `bar_labels`.

## BarChart.get_bar_labels

`BarChart.get_bar_labels(color=None, font_size=24, buff=0.25, label_constructor=Tex) -> VGroup`

각 막대 위에(양수 막대는 위쪽, 음수 막대는 아래쪽) 값 레이블을 추가합니다. **반환만 하며 자동으로 추가하지 않습니다** — 직접 `self.add(...)`를 호출해야 합니다. 또한 `chart.bar_labels`에 다시 기록하지 않습니다(해당 속성은 생성 시 `None`입니다). 반환값을 변수에 저장하세요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `color` | `ParsableManimColor \| None` | `None` (막대 채우기 색상을 따름) | 레이블 색상 |
| `font_size` | `float` | `24` | 글꼴 크기 |
| `buff` | `float` | `0.25` | 막대와의 거리 |
| `label_constructor` | `type[MathTex]` | `Tex` | 텍스트 클래스(수학 글꼴을 사용하려면 `MathTex`를 전달) |

## BarChart.change_bar_values

`BarChart.change_bar_values(values, update_colors=True) -> None`

**막대 높이를 제자리에서 업데이트합니다**(차트를 다시 빌드하지 않음). '값 성장' 애니메이션(`Transform` / `always_redraw`)의 핵심 메서드입니다. 새 `values`는 이전과 길이가 같을 필요가 없습니다(추가 항목은 무시됨). 이전 높이가 0이었던 막대는 다시 빌드됩니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `values` | `Iterable[float]` | 필수 | 새 막대 값 |
| `update_colors` | `bool` | `True` | `bar_colors` 그라디언트를 다시 적용할지 여부 |

## 예제 1: 생성 + `get_bar_labels`

생성 시 막대를 배치하고 y축에 숫자를, x축에 `bar_names` 레이블을 자동으로 추가하며, `get_bar_labels`는 추가로 막대 위의 값 레이블을 **반환합니다**. 이 예제에서는 음수가 포함된 `values`를 사용하여 음수 막대가 자동으로 아래를 향하도록 하고, `y_range`를 2-튜플로만 주어 간격이 자동으로 채워지도록 합니다.

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("08-BarChart", font_size=34, color=YELLOW).to_edge(UP)   #페이지 제목
        win.play(Write(title), run_time=1.0)   #제목을 씁니다

        chart = BarChart(values=[-4, 6, -2, 3],   #매개변수 "values": 음수 가능; 음수 막대는 자동으로 아래를 향합니다
                         bar_names=["one", "two", "three", "four"],   #매개변수 "bar_names": x축 레이블
                         y_range=[-7, 9, 2],   #매개변수 "y_range": 2-튜플이면 간격이 자동으로 채워집니다
                         y_length=5.5, x_length=10,   #두 축의 화면 길이
                         x_axis_config={"font_size": 24})   #Axes로 전달됨: x축 눈금 글꼴 크기
        labels = chart.get_bar_labels(color=WHITE, font_size=24)   #"get_bar_labels": 막대 위 값 레이블 (반환만 함; 직접 추가해야 함)
        win.play(FadeIn(chart), run_time=1.5)   #전체 좌표계와 막대가 페이드 인됩니다
        win.play(FadeIn(labels), run_time=0.9)   #값 레이블이 페이드 인됩니다
        win.play(Wait(1.6))   #1.6초 대기
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일:

- `BarChart`는 `Axes`를 상속합니다. 생성 시 `values`를 `Rectangle` 행(`chart.bars`)으로 변환하며, 음수 막대는 아래쪽으로 그려집니다. y축 눈금 숫자와 x축 `bar_names` 레이블이 함께 생성됩니다(`label_constructor` 기본값은 `Tex`).
- 그런 다음 `get_bar_labels()`는 각 막대 위(음수 막대는 아래)에 값 레이블의 `VGroup`을 생성합니다. **반환만 할 뿐 화면에 자동으로 표시하지 않으며**, 예제에서는 명시적으로 `FadeIn(labels)`을 사용합니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-basic.mp4" controls width="560"></video>

> 참고:
>
> - `bar_names`가 `values`보다 **길면 인덱스 범위를 벗어납니다**(짧아도 괜찮습니다).
> - `get_bar_labels`의 반환값은 `chart.bar_labels`에 다시 기록되지 않습니다(해당 속성은 생성 시 `None`입니다). 화면에 표시하기 전에 직접 변수에 저장하세요.

## 예제 2: `change_bar_values`가 막대 높이를 제자리에서 변경합니다

`change_bar_values(values)`는 차트를 다시 빌드하지 않고 **막대 높이를 제자리에서 변경합니다**. `.animate`로 재생하면 부드러운 성장/축소가 됩니다. 예제는 `[3, 4, 2]`에서 `[7, 5, 3]`로, 그다음 `[1, 2, 9]`로 진행합니다.

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeValuesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("08-change_bar_values", font_size=34, color=YELLOW).to_edge(UP)   #페이지 제목
        win.play(Write(title), run_time=1.0)   #제목을 씁니다

        chart = BarChart(values=[3, 4, 2],   #시작 막대 높이
                         bar_names=["A", "B", "C"],
                         y_range=[0, 10, 2],
                         y_length=5, x_length=9,
                         x_axis_config={"font_size": 24})
        lab = Text("chart.animate.change_bar_values(...)", font_size=24,
                   color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   #제목 아래에 캡션 배치
        win.play(FadeIn(chart), FadeIn(lab), run_time=1.5)   #좌표계와 캡션이 함께 나타납니다
        win.play(chart.animate.change_bar_values([7, 5, 3]),   #"change_bar_values": 막대 높이를 제자리에서 변경
                 run_time=1.7)   #.animate를 통한 부드러운 전환
        win.play(chart.animate.change_bar_values([1, 2, 9]),
                 run_time=1.7)   #다시 변경
        win.play(Wait(1.6))   #1.6초 대기
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: `change_bar_values` 자체는 동기식 메서드이므로 직접 호출하면 다음 프레임에서만 스냅됩니다. 예제에서는 `chart.animate.change_bar_values(...)`로 애니메이션으로 감싸서 막대 높이와 색상이 1초 동안 연속적으로 보간되도록 합니다.

이것이 '값 성장' 애니메이션의 핵심 기법입니다. `always_redraw` / `ValueTracker`와 결합하면 프레임별로 따라갈 수 있습니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-changevalues.mp4" controls width="560"></video>

> 참고:
>
> - 새 `values`의 길이는 이전과 **일치할 필요가 없습니다**(추가 항목은 무시되고, 이전 높이가 0이었던 막대는 다시 빌드됩니다).
> - `update_colors=True`(기본값)는 `bar_colors` 그라디언트를 다시 적용합니다.

관련: [2차원 좌표계](02-2차원-좌표계-Axes.md) · [좌표 변환](03-좌표-변환-c2p-p2c-add_coordinates.md) · [영역과 리만 직사각형](06-넓이와-리만-직사각형.md)