# 선과 화살표 (1): 선분, 점선, 화살표

"선"과 "화살표"는 두 종류의 기본 구성 요소입니다: `Line` 계열(직선, 곡선, 점선, 접선, 직각 꺾임)과 `Arrow` 계열(단일/이중 화살표 머리, 벡터). 이 클래스들은 모두 `mobject/geometry/line.py`에 정의되어 있으며 채우기와 획 스타일을 받습니다([VMobject 스타일](07-VMobject-Styles.md) 참조); 화살표는 화살촉 모양도 바꿀 수 있습니다([화살촉](02b-Arrow-Tips.md) 참조).

렌더링 경로에 관하여:

- `Line` / `DashedLine` / `Arrow`는 네이티브 경로를 사용합니다(코어 클래스는 렌더링 검증됨, 2026-10-11);
- `TangentLine` (`line.py:413`, `Line` 하위 클래스)은 네이티브 `_send_line` (`paint.py:996`)을 사용합니다;
- `Vector` / `DoubleArrow` (`line.py:714/819`, `Arrow` 하위 클래스)는 네이티브 `_send_arrow` (`paint.py:967`; `DoubleArrow`는 전용 `tests/test_double_arrow.py`도 있음)를 사용합니다;
- 오직 `Elbow` (`line.py:465`, 직접적인 `VMobject` 자손)만 일반 폴백으로 처리됩니다.

네 가지 모두 두 개의 예제로 렌더링 및 검증되었습니다.

## 매개변수

### Line, DashedLine, TangentLine (`02-Lines-and-Arrows-lines.mp4`에 있음), Elbow (`02-Lines-and-Arrows-lines.mp4`에 있음, 일반 폴백)

```python
def __init__(self, start: Point3DLike | Mobject = [-1, 0, 0],
             end: Point3DLike | Mobject = [1, 0, 0], buff: float = 0,
             path_arc: float = 0, **kwargs: Any) -> None:  # Line

def __init__(self, *args: Any, dash_length: float = 0.05,
             dashed_ratio: float = 0.5, **kwargs: Any) -> None:  # DashedLine

def __init__(self, vmob: VMobject, alpha: float, length: float = 1,
             d_alpha: float = 1e-06, **kwargs: Any) -> None:  # TangentLine

def __init__(self, width: float = 0.2, angle: float = 0,
             **kwargs: Any) -> None:  # Elbow
```

선분과 점선 (`DashedLine`의 위치 인자는 `Line`과 동일):

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `start` / `end` | `Point3DLike \| Mobject` | `[-1,0,0]` / `[1,0,0]` | 시작 / 끝; **좌표를 허용**하며, `Mobject`도 가능합니다(선이 객체에 자동으로 부착됨) |
| `buff` | `float` | `0` | 양쪽 끝 안쪽 여백 |
| `path_arc` | `float` | `0` | 선분을 호로 구부리는 각도(라디안); `0`은 직선이고, 부호가 구부러지는 방향을 제어합니다 |
| `dash_length` | `float` | `0.05` | (`DashedLine`) 각 실선 대시의 길이 |
| `dashed_ratio` | `float` | `0.5` | (`DashedLine`) "대시 + 간격" 주기에서 **실선이 차지하는 비율**: `0.5`는 대시와 간격을 같게 만들고, 1에 가까울수록 더 연속적으로 보입니다 |

> **Line / DashedLine 반환값**: 선 객체 (`Line`은 `VMobject`를 상속함). 0.21부터 `DashedLine`은 위의 두 대시 매개변수만 가집니다 — `num_dashes=`는 없습니다 (오래된 참조를 복사하지 마세요, `**kwargs`에 삼켜지거나 오류가 발생합니다).

접선과 직각:

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | 필수 | (`TangentLine`) 접선을 구할 곡선 (모든 `VMobject` 사용 가능) |
| `alpha` | `float` | 필수 | (`TangentLine`) 곡선을 따라가는 위치 비율; `0`은 시작, `1`은 끝, 중간점은 `0.5` |
| `length` | `float` | `1` | (`TangentLine`) 접선 선분의 전체 길이 |
| `d_alpha` | `float` | `1e-06` | (`TangentLine`) 수치 미분 스텝; **변경하지 마세요** |
| `width` | `float` | `0.2` | (`Elbow`) 두 짧은 선분의 길이 |
| `angle` | `float` | `0` | (`Elbow`) 전체 회전(라디안); `PI/2`는 90° 회전시켜 방향을 바꿉니다 |

> **TangentLine / Elbow 반환값**: 직선 선분 객체.

#### 예제: 직선, 곡선, 점선, 접선과 직각

왼쪽 열에는 위에서 아래로 네 개의 선이 있습니다: 기본 직선, `path_arc=0.6`으로 같은 끝점에서 구부러진 호, 그리고 `dash_length=0.15`인 청록색 점선이 있습니다; 오른쪽 위에는 중간점에 빨간 접선을 가진 호가 있고, 오른쪽 아래에는 `angle=0`과 `angle=PI/2`로 그려진 두 개의 `Elbow`가 있습니다.

```python
from real_time_manim import Scene, Line, DashedLine, TangentLine, Elbow, Arc, Text, \
    BLUE, YELLOW, ORANGE, TEAL, GREEN, RED, GREY_B, UP, DOWN, PI, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("02-Line / DashedLine / TangentLine / Elbow", font_size=28, color=YELLOW)
        title.to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        # —— Line: 시작과 끝 + path_arc가 "직선"을 구부립니다 ——
        ln = Line([-5.6, 2.2, 0], [0.4, 2.2, 0], stroke_width=6, color=YELLOW)   # 기본 path_arc=0: 직선
        c1 = Text("Line(start, end)", font_size=22, color=GREY_B).next_to(ln, DOWN, buff=0.15)
        win.play(Create(ln), FadeIn(c1), run_time=0.6)   # 직선 + 캡션을 그립니다

        ln2 = Line([-5.6, 0.9, 0], [0.4, 0.9, 0], path_arc=0.6, stroke_width=6, color=ORANGE)   # 같은 끝점, path_arc≠0이 호로 구부립니다
        c2 = Text("Line(path_arc=0.6)", font_size=22, color=GREY_B).next_to(ln2, DOWN, buff=0.15)
        win.play(Create(ln2), FadeIn(c2), run_time=0.6)   # 호 + 캡션을 그립니다

        # —— DashedLine: dash_length / dashed_ratio ——
        dl = DashedLine([-5.6, -0.7, 0], [0.4, -0.7, 0], dash_length=0.15,
                       dashed_ratio=0.55, color=TEAL, stroke_width=5)   # 대시 0.15, 실선 비율 0.55
        c3 = Text("DashedLine(dash_length=0.15)", font_size=22, color=GREY_B).next_to(dl, DOWN, buff=0.15)
        win.play(Create(dl), FadeIn(c3), run_time=0.6)   # 점선 + 캡션을 그립니다

        # —— TangentLine: alpha에서 곡선의 접선 ——
        arc = Arc(radius=1.0, start_angle=-PI / 3, angle=2 * PI / 3, color=BLUE, stroke_width=6)
        arc.shift([4.6, 1.9, 0])   # 오른쪽 위에 호를 배치합니다
        tl = TangentLine(arc, 0.5, length=2.4, color=RED, stroke_width=6)   # 호의 중간점(alpha=0.5)에서의 접선
        c4 = Text("TangentLine(arc, 0.5)", font_size=22, color=GREY_B).move_to([4.6, 0.3, 0])   # 접선 아래
        win.play(Create(arc), run_time=0.5)   # 호를 먼저 그립니다
        win.play(Create(tl), FadeIn(c4), run_time=0.6)   # 그 다음 접선 + 캡션

        # —— Elbow: 직각 코너 (angle이 방향을 돌립니다) ——
        e1 = Elbow(width=0.5, angle=0, color=GREEN, stroke_width=6).shift([3.8, -1.9, 0])   # 원래 방향
        e2 = Elbow(width=0.5, angle=PI / 2, color=GREEN, stroke_width=6).shift([5.4, -1.9, 0])   # 90° 회전
        c5 = Text("Elbow(angle=0 / PI/2)", font_size=22, color=GREY_B).move_to([4.6, -2.9, 0])
        win.play(FadeIn(e1), FadeIn(e2), run_time=0.5)   # 두 코너가 함께 나타납니다
        win.play(FadeIn(c5), run_time=0.3)   # 캡션을 페이드 인합니다
        win.play(Wait(0.6))   # 0.6초 일시 정지
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 프레임은 세 블록으로 나뉩니다.

- 왼쪽 열의 세 선은 하나의 끝점 쌍을 공유합니다: 첫 번째는 기본값(노란색 직선)을 사용하고, 두 번째는 `path_arc=0.6`만 추가하여 주황색 호로 구부러지며, 세 번째인 `DashedLine`은 `dash_length=0.15`인 청록색 점선을 그립니다.
- 오른쪽 위에는 파란색 호가 먼저 그려지고, 호의 중간점(`alpha=0.5`)에서 길이 2.4의 빨간 접선이 생성됩니다.
- 오른쪽 아래에는 두 개의 직각 꺾임 — 하나는 원래 방향, 하나는 90° 회전 — 이 `angle`의 효과를 직접 대조합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-lines.mp4" controls width="560"></video>

> 참고:
>
> - `start` / `end`에 `Mobject`가 주어지면 선이 객체에 부착됩니다("연결선"에 매우 흔함).
> - `path_arc`의 구부러지는 방향은 부호로 결정됩니다 — 양수와 음수는 반대쪽으로 구부러집니다.
> - `TangentLine`의 `alpha`는 **곡선 매개변수 비율**이지 x 좌표가 아닙니다 — 곡선이 멀리 돌아다닐 때 "중간점"이 기하학적 중간점이 아닐 수 있습니다.
> - `Elbow`는 기본적으로 길이가 0.2뿐입니다; 좌표축이 아니라 작은 코너 표시입니다.

### Arrow, Vector (`02-Lines-and-Arrows-arrows.mp4`에 있음), DoubleArrow (`02-Lines-and-Arrows-arrows.mp4`에 있음, 전용 `tests/test_double_arrow.py`)

```python
def __init__(self, *args: Any, stroke_width: float = 6, buff: float = 0.25,
             max_tip_length_to_length_ratio: float = 0.25,
             max_stroke_width_to_length_ratio: float = 5,
             **kwargs: Any) -> None:  # Arrow

def __init__(self, direction: array-like = RIGHT, buff: float = 0,
             **kwargs: Any) -> None:  # Vector

def __init__(self, *args: Any, **kwargs: Any) -> None:  # DoubleArrow
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*args` | — | `[-1,0,0]`, `[1,0,0]` | (`Arrow` / `DoubleArrow`) 처음 두 위치 인자는 `start`와 `end`입니다, 즉 `Arrow(LEFT*2, RIGHT*2)`; `Mobject`도 가능합니다 |
| `stroke_width` | `float` | `6` | 선 너비 (몸통 포함) |
| `buff` | `float` | `0.25` | 양쪽 끝 안쪽 여백 — `Arrow`의 기본값은 **0.25**입니다 (`Line`은 0), 따라서 화살촉이 끝점 안쪽에 완전히 멈춥니다 |
| `max_tip_length_to_length_ratio` | `float` | `0.25` | 화살촉 길이 / 화살표 길이의 상한; 화살표가 짧을수록 화살촉이 자동으로 더 줄어듭니다, **수동으로 조정하지 마세요** |
| `max_stroke_width_to_length_ratio` | `float` | `5` | 획 너비 / 화살표 길이의 상한, 짧은 화살표가 "뚱뚱한 덩어리"가 되지 않도록 합니다; **수동으로 조정하지 마세요** |
| `direction` | `array-like` | `RIGHT` | (`Vector`) 원점에서 가리키는 방향 / 끝 좌표 |
| `buff` | `float` | `0` | (`Vector`) 시작 안쪽 여백; 기본적으로 원점에서 바로 시작합니다 |

> **반환값**: 화살촉이 달린 선. 일반적인 메서드: `Arrow.scale(factor, scale_tips=True)` (화살촉도 함께 확대/축소할지 여부), `Arrow.get_normal_vector()`; `Vector.coordinate_label(integer_labels=True, n_dim=2, color=None)`은 끝 좌표의 라벨(`Matrix`)을 반환합니다. `DoubleArrow`는 `Arrow`와 정확히 동일한 매개변수를 받으며, 양쪽 끝에 화살촉이 있다는 점만 다릅니다.

#### 예제: 일반 화살표, 짧고 굵은 화살표, 이중 화살표, 벡터 좌표 라벨

네 그룹의 화살표:

- 일반 길이의 파란색 `Arrow`;
- 짧고 굵은 빨간색 화살표 — `max_*_ratio` 상한이 화살촉을 줄이고 획 너비를 자동으로 제한하여 머리와 몸통이 균형을 유지합니다;
- 치수선을 보여주는 보라색 `DoubleArrow`;
- 아래에 두 개의 `Vector`, 오른쪽 것은 `coordinate_label()`로 끝점 옆에 `(2, 1)`을 표시합니다.

```python
from real_time_manim import Scene, Arrow, Vector, DoubleArrow, Text, \
    BLUE, RED, GREEN, TEAL, PURPLE, YELLOW, WHITE, GREY_B, UP, DOWN, UR, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("02-Arrow / Vector / DoubleArrow", font_size=30, color=YELLOW)
        title.to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        # —— Arrow: 비율이 자동으로 제어되어 짧은 선도 결코 머리가 무거워 보이지 않습니다 ——
        a1 = Arrow([-5.6, 2.0, 0], [0.6, 2.0, 0], color=BLUE, buff=0)   # 일반 길이
        c1 = Text("Arrow(start, end, buff=0)", font_size=22, color=GREY_B).next_to(a1, DOWN, buff=0.15)
        win.play(Create(a1), FadeIn(c1), run_time=0.7)   # 일반 화살표 + 캡션을 그립니다

        a2 = Arrow([-5.6, 0.6, 0], [-2.4, 0.6, 0], color=RED, buff=0, stroke_width=14)   # 짧고 굵음: 화살촉 비율이 자동으로 제한됩니다
        c2 = Text("short arrow + stroke_width=14", font_size=22, color=GREY_B).next_to(a2, DOWN, buff=0.15)
        win.play(Create(a2), FadeIn(c2), run_time=0.7)   # 짧고 굵은 화살표 + 캡션을 그립니다

        # —— DoubleArrow: 양쪽 끝에 화살촉 ——
        da = DoubleArrow([3.4, 2.0, 0], [6.6, 2.0, 0], color=PURPLE, buff=0)   # 이중 화살촉 (치수선, 좌표 라벨을 위한 공간을 만들기 위해 오른쪽으로 이동)
        c3 = Text("DoubleArrow", font_size=22, color=GREY_B).next_to(da, DOWN, buff=0.15)
        win.play(Create(da), FadeIn(c3), run_time=0.7)   # 이중 화살표 + 캡션을 그립니다

        # —— Vector: 원점에서 시작 + coordinate_label이 좌표를 표시합니다 ——
        v = Vector([2.4, 1.4, 0], color=GREEN).shift([-4.8, -1.7, 0])   # 방향 벡터 ("원점"에서 방향으로)
        c4 = Text("Vector([2.4, 1.4])", font_size=22, color=GREY_B).move_to([-4.4, -3.0, 0])
        win.play(Create(v), FadeIn(c4), run_time=0.7)   # 벡터 + 캡션을 그립니다

        v2 = Vector([2, 1, 0], color=TEAL)   # 원점에 배치: coordinate_label이 끝점의 월드 좌표를 반올림합니다
        lab = v2.coordinate_label(color=WHITE).next_to(v2.get_end(), UR, buff=0.2)   # 끝점 옆에 (2, 1) 라벨
        c5 = Text("coordinate_label()", font_size=22, color=GREY_B).move_to([1.4, -0.9, 0])
        win.play(Create(v2), run_time=0.5)   # 벡터를 그립니다
        win.play(FadeIn(lab), FadeIn(c5), run_time=0.5)   # 좌표 라벨 + 캡션
        win.play(Wait(0.6))   # 0.6초 일시 정지
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 네 그룹의 화살표가 차례로 나타납니다.

- 첫 번째 줄은 파란색 일반 화살표입니다 (`buff=0`이 화살촉을 끝점과 일직선으로 만듭니다).
- 두 번째 줄의 빨간색 화살표는 길이가 3.2뿐인데도 `stroke_width=14`가 주어졌습니다 — `max_*_ratio` 상한이 화살촉을 줄이고 획 너비를 자동으로 제한하여 여전히 균형 잡혀 보입니다.
- 오른쪽 위의 보라색 `DoubleArrow`는 양쪽 끝에 화살촉이 있으며 "두 점 사이의 거리"를 표시하는 표준 방법입니다.
- 아래의 두 `Vector` 중 두 번째는 `coordinate_label()`로 화살촉 옆에 `(2, 1)` 좌표 라벨을 배치합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-arrows.mp4" controls width="560"></video>

> 참고:
>
> - `Arrow`의 `buff` 기본값은 **0.25**입니다 (`Line`은 0); 화살촉을 끝점에 정확히 닿게 하려면 명시적으로 `buff=0`을 쓰세요.
> - 두 `max_*_ratio` 매개변수는 "실수 방지"용입니다 — 짧고 굵은 화살표가 변형되지 않는 유일한 이유이므로 **줄이지 마세요**.
> - `Vector`는 `buff=0`으로 원점에서 태어납니다; 이동하려면 `.shift(...)`를 사용하세요; `coordinate_label()`은 일반 `Matrix`를 반환하므로 `.next_to(...)`로 직접 배치합니다 (예제가 그렇게 합니다).
> - **함정**: `coordinate_label()`은 **끝점의 현재 월드 좌표**를 표시하고 `integer_labels=True`이므로 반올림합니다 — 예제는 의도적으로 벡터를 원점에 두어 끝점이 정확히 `(2,1)`이 되게 합니다; 라벨링 전에 `.shift(...)`를 하면 이동된 좌표가 표시됩니다 (테스트 중 이 페이지에서 `shift([2.8,-2.6])` 후 `(5, -2)`가 표시된 적이 있습니다).

---

관련: [화살촉](02b-Arrow-Tips.md) · [각도와 콜아웃 상자](04-Angles-and-Callout-Boxes.md) · [VMobject 스타일](07-VMobject-Styles.md)