# 수직선 NumberLine

`NumberLine`은 눈금이 있는 직선이며, `Axes` / `NumberPlane` / `BarChart`의 모든 축 구현의 기반입니다. 타임라인으로 단독 사용하거나 점이 수직선을 따라 움직이는 애니메이션에도 쓸 수 있습니다. 이 페이지는 생성자 매개변수를 다루며, 메서드(`n2p`, `add_numbers`, `add_labels` 등)는 [수직선 메서드](01b-수직선-메서드-변환-라벨-틱.md) 페이지에 있습니다.

## 매개변수

### class NumberLine

```python
def __init__(self, x_range: Sequence[float] | None = None, length: float | None = None,
             unit_size: float = 1, include_ticks: bool = True, tick_size: float = 0.1,
             numbers_with_elongated_ticks: Iterable[float] | None = None,
             longer_tick_multiple: int = 2, exclude_origin_tick: bool = False,
             rotation: float = 0, stroke_width: float = 2.0, include_tip: bool = False,
             tip_width: float = 0.35, tip_height: float = 0.35,
             tip_shape: type[ArrowTip] | None = None, include_numbers: bool = False,
             font_size: float = 36, label_direction: Point3DLike = DOWN,
             label_constructor: type = MathTex, scaling: _ScaleBase = LinearBase(),
             line_to_number_buff: float = 0.25, decimal_number_config: dict | None = None,
             numbers_to_exclude: Iterable[float] | None = None,
             numbers_to_include: Iterable[float] | None = None, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]`; 두 요소 튜플이면 `step=1`이 자동으로 채워집니다. `step`은 눈금/숫자 라벨의 밀도를 결정합니다. |
| `length` | `float \| None` | `None` | 수직선의 총 길이(Manim 단위). 주어지면 `unit_size`를 덮어쓰고 역산합니다. |
| `unit_size` | `float` | `1` | 인접한 정수 눈금 사이 간격. `length`가 주어지지 않았을 때 적용됩니다. |
| `include_ticks` | `bool` | `True` | 눈금 표시를 그릴지 여부 |
| `tick_size` | `float` | `0.1` | 눈금 표시 길이 |
| `numbers_with_elongated_ticks` | `Iterable[float] \| None` | `None` | 눈금을 길게 그릴 값들, 예: `[-2, 4]` |
| `longer_tick_multiple` | `int` | `2` | 긴 눈금이 일반 눈금보다 몇 배 더 긴지 |
| `exclude_origin_tick` | `bool` | `False` | 0 위치의 눈금을 제거할지 여부(`Axes` 선형 축은 기본적으로 `True`로 설정) |
| `rotation` | `float` | `0` | 전체 수직선의 회전 각도(라디안) |
| `stroke_width` | `float` | `2.0` | 획 두께 |
| `include_tip` | `bool` | `False` | 끝에 화살표를 추가할지 여부 |
| `tip_width` | `float` | `0.35` | 화살표 너비 |
| `tip_height` | `float` | `0.35` | 화살표 높이 |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | 화살촉 클래스(예: `StealthTip`). `None`이면 기본 화살촉 사용 |
| `include_numbers` | `bool` | `False` | `label_direction` 방향으로 숫자 라벨을 표시할지 여부 |
| `font_size` | `float` | `36` | 숫자/라벨의 글꼴 크기 |
| `label_direction` | `Point3DLike` | `DOWN` | 수직선에 대한 라벨의 방향 |
| `label_constructor` | `type` | `MathTex` | 라벨 텍스트 클래스 (`MathTex`/`Tex`/`Text` 등) |
| `scaling` | `_ScaleBase` | `LinearBase()` | 눈금 스케일링 모드. 로그 수직선에는 `LogBase()`를 전달하세요(참고: [눈금과 스케일링](10-틱과-스케일링.md)) |
| `line_to_number_buff` | `float` | `0.25` | 라벨과 수직선 사이 거리 |
| `decimal_number_config` | `dict \| None` | 자동 | `DecimalNumber`로 전달됩니다. 기본적으로 소수 자릿수는 `step`에서 추론됩니다. |
| `numbers_to_exclude` | `Iterable[float] \| None` | `None` | 이 값들은 라벨을 붙이지 않습니다. |
| `numbers_to_include` | `Iterable[float] \| None` | `None` | 이 값들에만 라벨을 붙입니다. (전달하면 숫자 추가가 트리거되어 `include_numbers=True`가 필요 없습니다.) |
| `**kwargs` | — | — | `Line`으로 전달됩니다 (`color`, `stroke_opacity` 등) |

> **반환**: `NumberLine` 인스턴스 (`VMobject`). 생성 후 자주 쓰는 속성: `numbers` (숫자 그룹), `labels`, `ticks`, `x_range`/`x_min`/`x_max`/`x_step`, `unit_size`, `scaling`.

> `x_range`에 양수와 음수가 모두 포함되면 눈금은 0부터 세며, `min`/`max`에 눈금이 **반드시** 있는 것은 아닙니다(`step`에 따라 다름).

#### 예제: `x_range`/`length`/`include_tip`/`include_numbers`를 이용한 기본 구성

가장 자주 쓰는 네 매개변수를 한 번에: 데이터 범위 `[-4,4]`, 총 길이 `8`, 화살표와 숫자 포함; 빨간 점이 `n2p`로 축을 따라 움직입니다.

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberLineBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "win"이라는 RTM 창에 "self"라는 manim 씬을 바인딩
        title = Text("01-NumberLine", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 출력

        line = NumberLine(x_range=[-4, 4, 1], length=8,   # 매개변수 "x_range": 데이터 범위와 간격; "length": 총 길이 8
                         include_numbers=True, include_tip=True)   # 매개변수 "include_numbers"/"include_tip": 숫자 라벨 + 끝 화살표
        dot = Dot(line.n2p(2), color=RED)   # "n2p"를 사용해 값 2를 씬 좌표로 변환 (01b 참조)
        lab = Text("x_range=[-4,4,1]  length=8  tip+numbers",
                   font_size=26, color=GREY_B).next_to(line, DOWN, buff=0.6)   # 매개변수 설명 라벨
        win.play(Create(line), run_time=1.5)   # 수직선 전체를 그림 (눈금, 숫자, 화살표)
        win.play(FadeIn(dot), FadeIn(lab), run_time=0.9)   # 빨간 점과 라벨이 페이드 인
        win.play(dot.animate.move_to(line.n2p(-3)), run_time=1.7)   # 빨간 점을 축을 따라 값 -3으로 이동
        win.play(dot.animate.move_to(line.n2p(3.5)), run_time=1.7)   # 그 다음 값 3.5로 이동 (눈금 사이에서 멈출 수 있음)
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 먼저 -4에서 4까지, 8 Manim 단위 길이의 수직선을 그립니다. `x_range`는 데이터 범위와 눈금 간격을, `length`는 화면상 길이를 설정하며, 둘이 함께 스케일을 고정합니다. `include_numbers=True`는 축 아래에 숫자를 자동으로 배치하고, `include_tip=True`는 오른쪽 끝에 화살표를 추가합니다.

그런 다음 빨간 점이 `n2p(2)`를 통해 값 2에 착지하고, 차례로 -3과 3.5로 이동합니다 — `n2p`는 "값 → 씬 좌표" 변환기입니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-basic.mp4" controls width="560"></video>

> 참고:
>
> - `length`를 지정하면 `unit_size`에 대해 걱정할 필요가 없습니다. 자동으로 역산되어 덮어씁니다.
> - 화살표는 `x_max` 너머에 그려지므로 빨간 점이나 라벨을 정확히 `x_max`에 두지 마세요. 화살표와 겹칩니다.
> - 수직선의 숫자는 기본적으로 `MathTex`를 사용합니다: **`real-time-manim[typst]` extra가 설치되어 있고 `RTM_TYPST=0`이 설정되지 않았다면 Typst 백엔드로 컴파일되며, 그렇지 않으면 실제 LaTeX입니다.** 플레인 텍스트 모양을 원하면 `label_constructor=Text`를 전달하세요.

### UnitInterval

```python
def __init__(self, unit_size: float = 10, numbers_with_elongated_ticks: list[float] | None = None,
             decimal_number_config: dict | None = None, **kwargs: Any) -> None:
```

`[0, 1]` 구간에 특화된 수직선입니다. `NumberLine` 서브클래스이며 모든 메서드를 가집니다. 기본 간격은 0.1이고 소수 한 자리이며, 0과 1의 눈금이 길게 표시됩니다 — 확률 구간과 베이지안 다이어그램의 구성 요소입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `unit_size` | `float` | `10` | 단위 길이 (일반 수직선보다 길어 프레임을 채움) |
| `numbers_with_elongated_ticks` | `list[float] \| None` | `[0, 1]` | 길게 표시할 눈금 위치 |
| `decimal_number_config` | `dict \| None` | `{"num_decimal_places": 1}` | 숫자 형식 |
| `**kwargs` | — | — | `NumberLine`으로 전달됩니다 (`x_range` 등도 전달되어 재정의될 수 있습니다) |

> **반환**: `UnitInterval` 인스턴스.

#### 예제: `UnitInterval`의 기본 모습

기본값만으로 바로 동작합니다: 0~1이 10 단위를 채우고, 눈금 간격 0.1, 소수 한 자리 라벨, 양 끝 눈금이 길게 표시됩니다.

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UnitIntervalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "win"이라는 RTM 창에 "self"라는 manim 씬을 바인딩
        title = Text("01-UnitInterval", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 출력

        line = UnitInterval(unit_size=10)   # 매개변수 "unit_size": 0~1이 10 Manim 단위를 채움
        line.add_numbers()   # 0.1 간격이 자동으로 소수 한 자리 라벨을 만들고, 0/1 눈금이 길게 표시됩니다
        lab = Text("UnitInterval(unit_size=10)", font_size=28,
                   color=GREY_B).next_to(line, DOWN, buff=0.6)   # 매개변수 설명 라벨
        win.play(Create(line), run_time=1.5)   # [0,1]용 수직선을 그림
        win.play(FadeIn(lab), run_time=0.9)   # 라벨이 페이드 인
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `UnitInterval(unit_size=10)`은 [0,1] 전용 수직선을 그리고, `add_numbers()`는 0.1 눈금마다 소수 한 자리 숫자를 배치하며, 0과 1의 눈금은 기본적으로 두 배 길이로 표시합니다. 손으로 `NumberLine(x_range=[0,1,0.1], ...)`을 쓰는 것에 비해, "긴 양 끝 눈금 + 소수 라벨" 쌍이 기본으로 설정되어 있습니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-unitinterval.mp4" controls width="560"></video>

> 참고:
>
> - `UnitInterval`의 `x_range`는 `**kwargs`를 통해 여전히 재정의할 수 있지만, 재정의하면 더 이상 "단위 구간"이 아니므로 `NumberLine`을 직접 쓰는 편이 낫습니다.
> - 축의 숫자는 `MathTex`를 사용합니다 (**`real-time-manim[typst]` extra가 설치되어 있고 `RTM_TYPST=0`이 설정되지 않았다면 Typst 백엔드로 컴파일되며, 그렇지 않으면 실제 LaTeX입니다**). CE의 LaTeX 글자 모양과 약간의 차이는 정상입니다.

---

관련: [수직선 메서드](01b-수직선-메서드-변환-라벨-틱.md) · [2차원 좌표계](02-2차원-좌표계-Axes.md) · [눈금과 스케일링](10-틱과-스케일링.md)