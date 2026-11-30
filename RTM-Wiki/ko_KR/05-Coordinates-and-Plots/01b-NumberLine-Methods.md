# 수직선 메서드 (변환, 라벨, 틱)

`NumberLine`의 생성자 매개변수를 제외한 자주 사용되는 모든 메서드가 여기에 있습니다:

- 값 ⇄ 장면 좌표점 변환: `n2p` / `p2n`
- 사후에 숫자와 임의의 라벨 달기: `add_numbers` / `add_labels`
- 틱 추가 및 일괄 색상 변경: `add_ticks` / `get_tick_marks`
- 특정 값을 중심으로 회전: `rotate_about_number`

## 메서드

### n2p / p2n (값 ⇄ 장면 좌표)

```python
def number_to_point(number: float | np.ndarray) -> np.ndarray:   # 별칭 n2p
def point_to_number(point: Point3DLike) -> float:                # 별칭 p2n
```

수직선 위에서의 양방향 "값 ↔ 장면 좌표" 변환으로, 어떤 요소(`Dot`, `Text`, `next_to`)를 배치할 때 유일하게 올바른 방법입니다. 스케일이 적용된 수직선(`LogBase`)은 먼저 `scaling.inverse_function`을 통과합니다. `number_line @ value` 형태도 지원됩니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `number` | `float \| np.ndarray` | 필수 | 수직선 위의 값; 배열을 전달하면 여러 값을 한 번에 변환할 수 있습니다 |
| `point` | `Point3DLike` | 필수 | 장면 좌표점 `[x, y, z]`; 점들의 배열을 전달할 수도 있습니다 |

> **반환값**: `n2p` → `np.ndarray` 장면 좌표점; `p2n` → `float` (배열 입력은 `np.ndarray`를 반환).

#### 예제: `n2p`/`p2n`/`@`를 이용한 양방향 변환

빨간 점은 먼저 `n2p(1.5)`를 통해 해당 값의 장면 좌표에 놓이고, 축을 따라 이동한 뒤 `p2n`이 장면 좌표를 다시 숫자 텍스트로 읽어옵니다. 노란 점은 `number_line @ value` 형태의 `@` 사용을 보여줍니다.

```python
from real_time_manim import Scene, NumberLine, Dot, Text, \
    YELLOW, RED, GREEN, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class N2PP2NDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01b-n2p-p2n", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # 0.5 단계 수직선
        line.add_numbers(x_values=[-2, 0, 2])   # -2/0/2만 라벨링
        lab = Text("n2p/p2n  value <-> point", font_size=28,
                   color=GREY_B).next_to(line, DOWN, buff=0.6)   # 메서드 설명 라벨
        win.play(Create(line), run_time=0.8)   # 수직선 그리기
        win.play(FadeIn(lab), run_time=0.3)   # 라벨 페이드 인

        red = Dot(line.n2p(1.5), color=RED)   # "n2p": 값 1.5 -> 장면 좌표
        readout = Text("p2n=0.00", font_size=28, color=GREEN).next_to(lab, DOWN, buff=0.35)
        win.play(FadeIn(red), FadeIn(readout), run_time=0.4)   # 빨간 점과 표시 라벨 페이드 인
        win.play(red.animate.move_to(line.n2p(-1.5)), run_time=1.0)   # 빨간 점을 값 -1.5로 이동
        point = red.get_center()   # 빨간 점의 현재 장면 좌표 가져오기
        readout.become(Text("p2n=%.2f" % line.p2n(point),   # "p2n": 장면 좌표 -> 값, 텍스트로 다시 읽기
                            font_size=28, color=GREEN).next_to(lab, DOWN, buff=0.35))
        win.play(Wait(0.6))   # 0.6초 대기하여 읽은 결과 확인

        yel = Dot(line @ 3, color=YELLOW)   # "@" 형식: n2p(3)과 동일
        tag = Text("line @ 3", font_size=28, color=YELLOW).next_to(yel, UP, buff=0.3)
        win.play(FadeIn(yel), FadeIn(tag), run_time=0.4)   # 노란 점과 라벨 페이드 인
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 빨간 점은 `n2p(1.5)`에서 태어납니다(값 1.5에 해당하는 장면 좌표). -1.5로 이동한 후 `p2n(red.get_center())`가 장면 좌표를 다시 값으로 되돌리고, 화면 하단에 `-1.50`이 직접 표시됩니다. 두 메서드는 서로 역함수 관계입니다. 노란 점은 `line @ 3`을 사용해 값 3에 위치하며, `n2p(3)`과 정확히 같은 효과를 냅니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-n2p_p2n.mp4" controls width="560"></video>

> 참고: `number_line @ value`는 스칼라 값만 허용합니다. 반대로 `point @ number_line`은 순수한 `list`/`tuple`만 받을 수 있습니다. `np.ndarray`는 numpy에 의해 행렬 곱셈으로 해석되어 오류가 발생하므로, 안전하게는 `p2c`/`p2n`을 사용하세요.

### add_numbers / add_labels

```python
def add_numbers(self, x_values: Iterable[float] | None = None, excluding: Iterable[float] | None = None,
                font_size: float | None = None, label_constructor: type | None = None,
                **kwargs) -> Self
def add_labels(self, dict_values: dict[float, str | float | VMobject], direction: Point3DLike | None = None,
               buff: float | None = None, font_size: float | None = None,
               label_constructor: type | None = None) -> Self
```

`add_numbers`는 주어진 값들에 `DecimalNumber` 라벨을 매달아 줍니다. `x_values=None`이면 `get_tick_range()`의 모든 틱 값을 사용하며, 생성 후 `self.numbers`를 통해 접근할 수 있습니다. `add_labels`는 `{값: 라벨}` 딕셔너리를 사용하여 임의의 라벨을 주어진 위치에 배치합니다(`Axes.add_coordinates(dict)`가 내부적으로 호출). 라벨 그룹은 `self.labels`에 저장됩니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float] \| None` | `None` | 라벨을 붙일 값들; 기본적으로 모든 틱 |
| `excluding` | `Iterable[float] \| None` | `numbers_to_exclude` | 제외할 값들 |
| `dict_values` | `dict[float, str \| float \| VMobject]` | 필수 | 예: `{1: "Monday"}`; `str`은 `label_constructor`에 전달됨 |
| `direction` | `Point3DLike \| None` | `label_direction` | 수직선에 대한 라벨의 배치 방향 |
| `buff` | `float \| None` | `line_to_number_buff` | 수직선까지의 거리 |
| `font_size` | `float \| None` | `font_size` | 글꼴 크기 (라벨 객체가 `font_size` 속성을 가져야 하며, 없으면 `AttributeError` 발생) |
| `label_constructor` | `type \| None` | 수직선의 `label_constructor` | `str` 라벨을 렌더링할 클래스 |
| `**kwargs` | — | — | `add_numbers`는 `get_number_mobject`로 전달 (예: `num_decimal_places`) |

> **반환값**: `Self` (체이닝 가능).

#### 예제: 명시적 값으로 `add_numbers` + 임의의 `add_labels`

동일한 0.5 단계 수직선에서 `add_numbers([-2,0,2], num_decimal_places=1)`는 세 값에만 소수점 한 자리로 숫자를 매달고, `add_labels({0:"start", 3:"end"}, direction=UP)`는 축 위에 두 개의 텍스트 라벨을 배치합니다.

```python
from real_time_manim import Scene, NumberLine, Text, \
    YELLOW, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddNumbersLabelsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01b-add_numbers-labels", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # 0.5 단계 수직선
        line.add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)   # "add_numbers": 주어진 값에만 라벨, 소수점 한 자리 유지
        line.add_labels({0: "start", 3: "end"}, direction=UP, font_size=28)   # "add_labels": 값을 임의의 텍스트 라벨로 대체
        lab = Text("add_numbers([-2,0,2]) + add_labels({0:start,3:end})",
                   font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # 메서드 설명 라벨
        win.play(Create(line), run_time=0.8)   # 수직선 그리기
        win.play(FadeIn(lab), run_time=0.4)   # 라벨 페이드 인
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 수직선에는 0.5마다 틱이 있지만, `add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)`는 -2.0, 0.0, 2.0에만 숫자를 매답니다. 숫자 위치가 틱과 일대일로 대응할 필요는 없습니다. `num_decimal_places`는 `**kwargs`를 통해 숫자 생성기에 전달됩니다.

`add_labels({0: "start", 3: "end"}, direction=UP)`는 축 **위에** 두 개의 사용자 정의 텍스트를 배치합니다. 딕셔너리의 키가 위치를 결정하고, 값이 정확히 표시되는 내용이 됩니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-addnumbers.mp4" controls width="560"></video>

> 참고:
>
> - `add_labels`는 기본적으로 `str` 값을 `MathTex`로 렌더링합니다(수학 이탤릭체). 직립체를 원하면 값으로 `Text` 객체를 전달하거나 `label_constructor=Text`로 변경하세요.
> - `font_size`는 라벨 객체가 동일한 이름의 속성을 가져야 합니다. `Text`/`MathTex`/`DecimalNumber`는 모두 가지고 있지만, 순수한 `VMobject`는 없어 `AttributeError`가 발생합니다.

### 틱과 회전: get_tick_range / add_ticks / get_tick_marks / rotate_about_number / get_unit_size

```python
def get_tick_range(self) -> np.ndarray                  # x_range로부터 틱 값 배열 계산
def add_ticks(self) -> None                             # x_range의 틱 그리기
def get_tick(self, x: float, size: float | None = None) -> Line
def get_tick_marks(self) -> VGroup                      # 전체 틱 그룹
def rotate_about_number(self, number: float, angle: float, axis: Vector3D = OUT, **kwargs) -> Self
def get_unit_size(self) -> float                        # 1 값 단위가 몇 Manim 단위인지
def get_unit_vector(self) -> Vector3D                   # 단위당 방향 벡터
```

`get_tick_range()`는 `exclude_origin_tick`과 `scaling`을 고려하며, `include_numbers`/`add_ticks`의 내부 계산을 담당합니다. `get_tick(x)`는 단일 틱을 만들고, `get_tick_marks()`는 전체 틱 그룹을 가져와 한 번에 색을 바꾸거나 애니메이션할 수 있게 합니다. `rotate_about_number`는 특정 값에 해당하는 점을 중심으로 전체 축을 회전시킵니다(`ThreeDAxes`에서 z축 배치에도 사용).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x` / `number` | `float` | 필수 | 틱이 위치할 값 / 회전 중심이 되는 값 |
| `size` | `float \| None` | `tick_size` | 단일 틱의 크기 배율 (`get_tick`에서만) |
| `angle` | `float` | 필수 | 회전 각도 (라디안) |
| `axis` | `Vector3D` | `OUT` | 회전 축 |

> **반환값**: 시그니처 참조; `rotate_about_number`는 `Self` (체이닝 가능)를 반환.

#### 예제: 틱 추가 및 색상 변경 `add_ticks`/`get_tick_marks`, 0을 중심으로 회전

먼저 틱이 없는 수직선을 만들고, `add_ticks()`로 틱을 나중에 채웁니다. `get_tick_marks()`로 모든 틱을 가져와 노란색으로 칠한 후, `get_unit_size()` 값을 표시하고 전체 축을 값 0을 중심으로 0.5 라디안 회전시킵니다.

```python
from real_time_manim import Scene, NumberLine, Text, VGroup, \
    YELLOW, GREEN, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class TicksRotateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01b-ticks-rotate", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        line = NumberLine(x_range=[-2, 2, 1], length=6, include_ticks=False)   # 처음에 틱을 그리지 않음
        line.add_ticks()   # "add_ticks": x_range에서 나중에 틱 채우기
        line.get_tick_marks().set_color(YELLOW)   # "get_tick_marks": 모든 틱을 가져와 한 번에 색 변경
        lab1 = Text("add_ticks() + get_tick_marks().set_color(YELLOW)",
                    font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # 메서드 설명 라벨
        lab2 = Text("unit_size=%.2f" % line.get_unit_size(),   # "get_unit_size": 1 값 단위의 화면상 길이
                    font_size=26, color=GREEN).next_to(lab1, DOWN, buff=0.3)
        win.play(Create(line), run_time=0.8)   # 수직선 그리기 (추가된 노란 틱 포함)
        win.play(FadeIn(VGroup(lab1, lab2)), run_time=0.4)   # 두 줄의 라벨 페이드 인
        win.play(Wait(0.4))   # 틱 색상을 보기 위해 잠시 대기
        win.play(line.animate(run_time=1.0).rotate(0.5, about_point=line.n2p(0)))   # 값 0에 해당하는 점을 중심으로 전체 축 회전
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `include_ticks=False`는 맨 축만 만들고, `add_ticks()`가 `x_range`로부터 틱을 나중에 다시 추가합니다. `get_tick_marks()`는 그것들을 한 번에 가져와 노란색으로 칠합니다(`get_tick(2.0)`으로 단일 틱을 만들거나 편집할 수도 있습니다). 화면 하단에는 `get_unit_size()`가 표시되는데, 여기서 `length=6`이고 범위가 4이므로 값 단위당 정확히 1.5 Manim 단위입니다. 마지막으로 `rotate(0.5, about_point=line.n2p(0))`는 값 0의 장면 좌표점을 중심으로 전체 축을 회전시키며, `rotate_about_number(0, 0.5)`와 같은 효과입니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-ticks.mp4" controls width="560"></video>

### 숫자 mobject: get_number_mobject / get_number_mobjects / get_labels (표만)

```python
def get_number_mobject(self, x: float, direction: Vector3D | None = None, buff: float | None = None,
                       font_size: float | None = None, label_constructor: type | None = None,
                       **number_config) -> VMobject
def get_number_mobjects(self, *numbers: float, **kwargs) -> VGroup
def get_labels(self) -> VGroup
```

위치가 배치된 숫자 mobject를 **수직선에 추가하지 않고** 생성합니다. 단일 숫자를 독립적으로 애니메이션할 때 유용합니다. `get_labels()`는 인자 없이 `get_number_mobjects()`와 동일합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x` | `float` | 필수 | 라벨을 생성할 값 |
| `direction` | `Vector3D \| None` | `label_direction` | 배치 방향 |
| `buff` | `float \| None` | `line_to_number_buff` | 축까지의 거리 |
| `font_size` | `float \| None` | `font_size` | 글꼴 크기 |
| `label_constructor` | `type \| None` | 수직선의 설정 | 텍스트 생성자 클래스 |
| `**number_config` | — | — | `decimal_number_config`에 병합, 예: `num_decimal_places=2` |

---

관련: [NumberLine 수직선](01-NumberLine.md) · [좌표 변환](03-Coordinate-Conversion.md) · [틱과 스케일링](10-Ticks-and-Scaling.md)
