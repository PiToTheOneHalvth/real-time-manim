# 틱과 스케일링

RTM은 일반 벡터 폴백 렌더러를 사용합니다(2026-10-11 실제 렌더링으로 확인됨; 폴백이 올바르게 그려집니다). `scaling=` 매개변수는 `_ScaleBase` 서브클래스를 받으며, 수직선 틱의 비선형 매핑을 결정합니다.

## LogBase

`LogBase(base=10, custom_labels=True)`

로그 스케일 객체입니다. `NumberLine(scaling=...)` 또는 `Axes(y_axis_config={"scaling": LogBase(...)})`에 전달하면 선형 간격을 10의 거듭제곱 틱 `base**k`로 바꾸고 `10^2` 형태의 LaTeX 라벨을 생성합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `base` | `float` | `10` | 로그 밑 |
| `custom_labels` | `bool` | `True` | `10^k` 형태의 사용자 정의 라벨을 사용할지 여부 (`False`이면 일반 숫자를 표시) |

세 가지 핵심 메서드 (시스템에 의해 자동으로 호출되며, 수동으로 호출할 수도 있습니다):

| 메서드 | 시그니처 | 설명 |
| --- | --- | --- |
| `function` | `(value) -> float` | `base ** value`: '지수'를 실제 값으로 변환 |
| `inverse_function` | `(value) -> float` | 실제 값 → 지수; **`value <= 0`이면 `ValueError` 발생** |
| `get_custom_labels` | `(val_range, unit_decimal_places=0, **base_config) -> list[Integer]` | `10^k` 라벨 생성 |

## LinearBase

`LinearBase(scale_factor=1.0)`

기본 선형 스케일(`function = scale_factor * value`)입니다. 모든 축의 기본 `scaling`입니다. 모든 틱에 배수를 곱하고 싶을 때만 명시적으로 전달하면 됩니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `scale_factor` | `float` | `1.0` | 기울기; `LogBase`와 동일한 메서드(`function`/`inverse_function`), `custom_labels=False` |

## _ScaleBase (사용자 정의 스케일 확장 지점)

```python
class _ScaleBase:
    def __init__(self, custom_labels: bool = False)
    def function(self, value) -> float            # 반드시 오버라이드해야 함
    def inverse_function(self, value) -> float    # 반드시 오버라이드해야 함
    def get_custom_labels(self, val_range, **kw_args) -> Iterable[VMobject]   # 선택적으로 오버라이드할 수 있음
```

앞에 밑줄이 있지만, 이는 **공개 확장 지점**입니다. 모든 `scaling=` 매개변수가 이 클래스의 서브클래스를 받습니다(핸드북에는 `SqrtBase`가 포함되어 있지 않습니다. 제곱근/제곱 스케일을 사용하려면 직접 서브클래스를 만드십시오).

- `function`: 값 → 축 상의 "논리적 위치" (`NumberLine` 내부에서 전체 `x_range`를 이 함수에 통과시킵니다).
- `inverse_function`: `function`의 역함수; `n2p`/`p2c`가 실제 값을 복구하는 데 사용합니다.
- `get_custom_labels(val_range)`: `val_range`와 일대일 대응하는 라벨을 반환합니다. `custom_labels=True`일 때만 사용됩니다.

## 예제 1: `Axes`의 y축을 `LogBase`로 전환

이것은 페이지의 `Example`을 실제로 렌더링한 버전입니다. `Axes`는 **y축만** 로그 스케일로 바꾸고 `y=x²`를 `plot`합니다. 같은 곡선이 선형 y축에서는 빠르게 치솟지만, 로그 y축에서는 완만하게 상승하는 곡선으로 눌립니다.

```python
from real_time_manim import (
    Axes, Create, DOWN, FadeIn, GREY_B, LEFT, LinearBase, LogBase,
    NumberLine, Scene, Text, UP, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LogBaseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("10-LogBase", font_size=34, color=YELLOW).to_edge(UP)   #페이지 제목
        win.play(Write(title), run_time=0.5)   #제목 쓰기

        ax = Axes(x_range=[0, 10, 1], y_range=[-2, 6, 1], tips=False,   #두 축의 데이터 범위
                  axis_config={"include_numbers": True},   #두 축 모두 틱 숫자를 표시
                  y_axis_config={"scaling": LogBase(custom_labels=True)})   #매개변수 "scaling": y축을 로그 스케일로 변경
        graph = ax.plot(lambda x: x**2,   #y=x^2 플롯: 로그 y축에서는 상승 곡선으로 "눌림"
                        x_range=[0.001, 10],   #x_min은 0보다 커야 함 (LogBase의 inverse_function은 ≤0에 대해 ValueError 발생)
                        use_smoothing=False)
        lab = Text("y_axis_config={'scaling': LogBase()}",
                   font_size=24, color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   #제목 아래에 캡션 배치
        win.play(Create(ax), FadeIn(lab), run_time=0.8)   #축과 캡션이 함께 나타남
        win.play(Create(graph), run_time=0.8)   #곡선 그리기
        win.play(Wait(0.8))   #0.8초 대기
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일:

- `scaling=`은 축 객체의 매개변수입니다 (`axis_config` / `x_axis_config` / `y_axis_config`를 통해 전달). `LogBase(custom_labels=True)`는 선형 간격을 10의 거듭제곱 틱 `base**k`로 바꾸고 `10^2` 형태의 라벨을 생성합니다.
- `plot`의 각 x는 먼저 `function`을 거쳐 축 상의 위치를 얻습니다.
- `LogBase.inverse_function(value<=0)`은 `ValueError: log(0) is undefined`를 발생시키므로, **`plot` / `x_range`의 하한은 0보다 커야 합니다**.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-logbase.mp4" controls width="560"></video>

> **`NumberLine`에 직접 `LogBase`를 사용하지 마십시오**:
>
> - `NumberLine(x_range=[0, 6, 1], scaling=LogBase(base=10), include_numbers=True)`은 충돌합니다 (`x_range`에 0이 포함되어 로그 0을 취하는 것과 같음).
> - `x_range=[1, 6, 1]`로 해도 manim이 틱을 선 밖에 배치합니다 (`length=9`에서 측정 시 틱이 x≈-6.3…-4.9에 위치하고 `include_numbers`가 0개의 라벨을 생성).
> - 로그 스케일을 시연하려면 `Axes(y_axis_config={"scaling": LogBase(...)})`를 사용하십시오; 그것이 작동하는 경로입니다.

## 예제 2: 모든 틱에 배수를 곱하는 `LinearBase`

`LinearBase(scale_factor)`는 단순히 `function(v) = scale_factor * v`입니다. 인자가 없으면 `1.0`이며, 모든 축의 기본 스케일입니다. 이 예제는 두 개의 `NumberLine`을 쌓고 두 번째에 `1.5`를 전달하여 틱 간격이 전체적으로 변합니다.

```python
from real_time_manim import (
    Axes, Create, DOWN, FadeIn, GREY_B, LEFT, LinearBase, LogBase,
    NumberLine, Scene, Text, UP, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinearBaseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("10-LinearBase", font_size=34, color=YELLOW).to_edge(UP)   #페이지 제목
        win.play(Write(title), run_time=0.5)   #제목 쓰기

        base = NumberLine(x_range=[0, 6, 1], length=9,   #기본 스케일: LinearBase(scale_factor=1.0)
                          include_numbers=True).shift(UP * 0.9 + LEFT * 0.6)
        wide = NumberLine(x_range=[0, 6, 1], length=9,   #매개변수 "scale_factor": 모든 틱에 1.5 곱하기
                          scaling=LinearBase(scale_factor=1.5),
                          include_numbers=True).shift(DOWN * 0.9)
        la = Text("LinearBase(scale_factor=1.0)  # default", font_size=22,
                  color=GREY_B).next_to(base, UP, buff=0.25)
        lb = Text("LinearBase(scale_factor=1.5)", font_size=22,
                  color=GREY_B).next_to(wide, DOWN, buff=0.25)
        win.play(Create(base), Create(wide), FadeIn(la), FadeIn(lb), run_time=0.8)   #두 수직선이 함께 나타남
        win.play(Wait(0.8))   #0.8초 대기
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: `NumberLine`의 틱 위치는 `scaling.function(value)`를 축에 매핑한 것이므로, `scale_factor=1.5`는 각 틱을 1.5배 바깥으로 밀어냅니다(0점은 그대로 유지). 라벨 값은 동일하게 유지되면서 시각적으로 "틱이 늘어납니다".

`inverse_function`은 그 역함수입니다. `n2p` / `p2c`가 실제 값을 복구하는 데 사용합니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-linearbase.mp4" controls width="560"></video>

> 두 수직선은 **동일한 `x_range`를 사용하고 `scaling`만 변경합니다**: `scale_factor ≠ 1`일 때 틱이 더 이상 선 전체를 채우지 않습니다(manim이 자동으로 재정규화하지 않음). 이는 업스트림 동작이며 두 엔진에서 동일합니다.
>
> 스케일을 사용자 정의하려면(예: 제곱근/제곱 축), `_ScaleBase`를 서브클래싱하고 `function` / `inverse_function`을 오버라이드하십시오(선택적으로 `get_custom_labels`).

관련: [수직선 NumberLine](01-NumberLine.md) · [2차원 좌표계](02-Axes.md) · [그리드와 복소평면](04-Grids-and-Complex-Plane.md)