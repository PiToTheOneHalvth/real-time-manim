# 2차원 좌표계 Axes

`Axes`는 두 개의 `NumberLine`로 조립된 직각 좌표계입니다. `x_range`/`y_range`가 데이터 범위를, `x_length`/`y_length`가 화면상 길이를 설정합니다. `c2p`/`p2c`는 변환을 처리하고, `plot`은 곡선을 그리고, `get_area`는 면적을 계산합니다 (변환은 [좌표 변환](03-좌표-변환-c2p-p2c-add_coordinates.md), 곡선은 [05 함수 그래프](05-함수-곡선-그리기-plot과-매개변수-곡선.md) 참조).

## 매개변수

### class Axes

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             axis_config: dict | None = None, x_axis_config: dict | None = None,
             y_axis_config: dict | None = None, tips: bool = True, **kwargs: Any) -> None:
```

`x_range`/`y_range`는 **데이터 범위와 눈금 간격**을 결정하고, `x_length`/`y_length`는 **화면상 물리적 길이**를 결정합니다. 이 둘이 함께 스케일(= `x_length / (x_max - x_min)`)을 고정합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]`; 두 요소 튜플은 자동으로 `step=1`이 채워집니다. `step`은 눈금/라벨 밀도에만 영향을 주고 스케일에는 영향을 주지 않습니다 |
| `y_range` | `Sequence[float] \| None` | `None` → `[-4, 4, 1]` | 위와 동일 |
| `x_length` | `float \| None` | `None` → 프레임 너비에서 추론됨 (약 12) | x축의 화면상 길이 (Manim 단위) |
| `y_length` | `float \| None` | `None` → 프레임 높이에서 추론됨 (약 6) | y축의 화면상 길이 |
| `axis_config` | `dict \| None` | `{"include_tip": tips, "numbers_to_exclude": [0]}` | **양쪽** `NumberLine`에 전달되는 공통 매개변수 (`font_size`, `include_numbers`, `scaling`…) |
| `x_axis_config` | `dict \| None` | `{}` | x축에만 적용되며, `axis_config`와 병합됩니다 (후자가 우선순위가 낮음) |
| `y_axis_config` | `dict \| None` | `{"rotation": 90*DEGREES, "label_direction": LEFT}` | y축에만 적용됩니다 (기본적으로 90° 회전) |
| `tips` | `bool` | `True` | 양쪽 축에 화살표를 붙일지 여부 |
| `**kwargs` | — | — | `VGroup`/`CoordinateSystem`에 전달됩니다 (`color`, `stroke_width`…) |

> **반환값**: `Axes` 인스턴스. 핵심 의미: 0이 `[min, max]` 안에 없을 때 좌표계는 0(또는 가장 가까운 끝점)이 화면 중앙에 오도록 자동으로 이동하며, `c2p`는 계속 정확합니다. 공통 속성: `x_axis`, `y_axis`, `axes`, `x_range`, `y_range`, `dimension=2`.

#### 예제: `x_range`/`length`/`tips`/`axis_config`를 이용한 기본 구성

범위 `[-4,4]×[-3,3]`, 화면 `8×5`, 축 끝 화살표 없음, 축 위 폰트 크기 더 작게, 그리고 눈금 숫자, 축 이름, 포물선.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesCtorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("02-Axes", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 써냅니다

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],   # 매개변수 "x_range"/"y_range": 데이터 범위와 눈금 간격
                  x_length=8, y_length=5,                   # 매개변수 "x_length"/"y_length": 화면상 물리적 길이
                  tips=False, axis_config={"font_size": 24})   # 매개변수 "tips": 축 끝 화살표; "axis_config": 양쪽 축의 공통 매개변수
        ax.add_coordinates()   # 양쪽 축에 눈금 숫자를 붙입니다
        labels = ax.get_axis_labels("x", "y")   # 두 축 이름 x/y (직접 씬에 추가해야 합니다)
        curve = ax.plot(lambda x: 0.5 * x**2, color=BLUE)   # 포물선을 그립니다 (매개변수는 05 페이지 참조)
        lab = Text("x_range=[-4,4,1]  y_range=[-3,3,1]  tips=False",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 매개변수 설명 라벨
        win.play(Create(ax), run_time=1.7)   # 좌표계를 그립니다 (눈금 숫자 포함)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # 축 이름과 설명 라벨이 페이드 인됩니다
        win.play(Create(curve), run_time=1.7)   # 포물선을 그립니다
        win.play(Wait(1.6))   # 1.6초 대기합니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 먼저 "데이터 범위 [-4,4]×[-3,3], 화면 8×5"로부터 좌표계를 구성하여 스케일을 고정합니다 (x는 데이터 단위당 1 Manim 단위, y는 약 0.83). `tips=False`는 축 끝 화살표를 제거하고, `axis_config={"font_size": 24}`는 양쪽 축의 숫자를 한 번에 작게 만듭니다.

`add_coordinates()`는 눈금 숫자를 붙이고 (기본적으로 0은 제외됨), `get_axis_labels("x", "y")`는 두 축 이름을 생성하며 (반환값을 직접 씬에 추가해야 함), 마지막으로 `plot`이 포물선을 그려 "좌표계 위에 함수를 직접 그리기"를 시연합니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-ctor.mp4" controls width="560"></video>

> 참고:
>
> - `get_axis_labels(...)`의 반환값은 **자동으로 씬에 들어오지 않습니다**. `self.add`/`FadeIn`을 잊으면 그냥 비어 있게 됩니다.
> - 눈금 숫자에서 0이 제외되는 것은 `axis_config` 기본값 `numbers_to_exclude=[0]` 때문입니다. 0을 표시하려면 `axis_config={"numbers_to_exclude": []}`를 명시적으로 전달하세요.

### add_coordinates

```python
def add_coordinates(self, *axes_numbers: Iterable[float] | None | dict, **kwargs) -> Self
```

축에 눈금 숫자나 사용자 지정 라벨을 추가하며, 축 순서대로 인자를 하나씩 받습니다:

- 인자 없음: 모든 축이 기본 숫자를 사용합니다
- `None`: 해당 축은 기본값을 유지합니다
- `list`: 이 값들만 표시합니다
- `dict`: 값을 임의의 라벨에 매핑합니다

라벨은 `ax.coordinate_labels` ( `VGroup`)로 가져옵니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*axes_numbers` | `Iterable[float] \| None \| dict` | 모두 `None` | 축 순서대로 (x, y, [z]) 하나씩 전달됩니다. `None`=기본 숫자, `list`=주어진 값들, `dict`=값→라벨 |
| `**kwargs` | — | — | `NumberLine.add_numbers`/`add_labels`에 전달됩니다 (예: `font_size`) |

> **반환값**: `Self` (체이닝 가능).

#### 예제: `add_coordinates`의 list / dict 형태

x축은 dict를 사용해 값 1/2를 "Mon"/"Tue"에 매핑하고, y축은 list를 사용해 -2/0/2 세 숫자만 표시하며, 인자가 주어지지 않은 축은 기본 숫자를 유지합니다.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesAddCoordDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("02-add_coordinates", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 써냅니다

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1], x_length=9, y_length=5)   # 기본값 tips=True (축 끝에 화살표)
        ax.add_coordinates({1: "Mon", 2: "Tue"}, [-2, 0, 2])   # "add_coordinates": x축 dict 값->라벨, y축 list는 주어진 값만 표시
        labels = ax.get_axis_labels("x", "y")   # 축 이름
        lab = Text("add_coordinates({1:Mon,2:Tue}, [-2,0,2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 매개변수 설명 라벨
        win.play(Create(ax), run_time=1.6)   # 좌표계를 그립니다 (화살표와 사용자 지정 라벨 포함)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # 축 이름과 설명 라벨이 페이드 인됩니다
        win.play(Wait(1.6))   # 1.6초 대기합니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `add_coordinates`는 축 순서대로 인자를 하나씩 받습니다 — x축은 dict를 받아 값 1/2가 "Mon"/"Tue"로 표시되고 (나머지 눈금은 더 이상 라벨이 붙지 않음), y축은 list `[-2, 0, 2]`를 받아 그 세 눈금 아래에만 숫자를 붙입니다. 모든 것을 기본값으로 하려면 인자를 전혀 전달하지 말고, 한 축을 그대로 두려면 `None`을 전달하세요.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-addcoordinates.mp4" controls width="560"></video>

> 참고:
>
> - dict의 `str` 값은 `MathTex`로 렌더링됩니다 (수학 기울임꼴). 정자체를 원하면 `Tex`/`Text` 객체를 전달하세요.
> - `add_coordinates`는 해당 축에 이미 있는 숫자를 **덮어씁니다**. 다시 호출하기 전에 먼저 `ax.coordinate_labels`를 제거하세요. 그렇지 않으면 이전 라벨과 새 라벨이 겹쳐 쌓입니다.

### 축 getter: get_axis / get_axes / get_x_axis / get_y_axis / get_origin / get_*_unit_size (표만)

```python
def get_axis(self, index: int) -> NumberLine
def get_axes(self) -> VGroup
def get_x_axis(self) -> NumberLine
def get_y_axis(self) -> NumberLine
def get_origin(self) -> Point3D
def get_x_unit_size(self) -> float
def get_y_unit_size(self) -> float
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `index` | `int` | 필수 | `0`=x, `1`=y. `get_origin()`은 `(0,0)`의 씬 점을 반환하고, `get_*_unit_size()`는 데이터 1 단위의 화면상 길이(스케일)를 반환합니다 |

### 축 라벨: get_axis_labels / get_x_axis_label / get_y_axis_label (표만)

```python
def get_axis_labels(self, x_label: float | str | Mobject = "x", y_label: float | str | Mobject = "y") -> VGroup
def get_x_axis_label(self, label, edge=UR, direction=UR, buff=0.1, **kwargs) -> Mobject
def get_y_axis_label(self, label, edge=UR, direction=UP * 0.5 + RIGHT, buff=0.1, **kwargs) -> Mobject
```

한 번의 호출로 x/y 라벨을 생성하거나 (`ax.axis_labels`에 저장됨), 개별 메서드를 사용해 위치를 정밀하게 제어할 수 있습니다. **반환된 라벨은 직접 `self.add(...)`해야 합니다** (위 예제의 `FadeIn(labels)` 참조).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x_label` / `y_label` / `label` | `float \| str \| Mobject` | `"x"` / `"y"` | `str`/`float`은 `MathTex`로 렌더링됩니다. `Tex`/`Text`를 직접 전달할 수도 있습니다 |
| `edge` | `Vector3D` | `UR` | 라벨이 붙는 축의 모서리 |
| `direction` | `Vector3D` | 시그니처 참조 | `edge`를 기준으로 한 추가 배치 방향 |
| `buff` | `float` | `0.1` | 축까지의 거리 |
| `**kwargs` | — | — | 전달됩니다 (`ThreeDAxes` 버전은 `rotation`, `rotation_axis`도 지원) |

---

관련: [좌표 변환](03-좌표-변환-c2p-p2c-add_coordinates.md) · [안내선과 선 그래프](02b-안내선과-선-그래프.md) · [함수 곡선 그리기](05-함수-곡선-그리기-plot과-매개변수-곡선.md) · [수직선 NumberLine](01-수직선-NumberLine.md)