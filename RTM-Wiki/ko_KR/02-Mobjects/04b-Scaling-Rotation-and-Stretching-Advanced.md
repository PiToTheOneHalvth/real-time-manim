# 스케일링, 회전 및 늘이기 (고급)

목표 크기에 맞추기와 점별 사용자 정의 변환 — "폭 = 7"과 같은 지표로 mobject의 크기를 조정하거나, 모든 꼭짓점에 자신만의 매핑을 적용합니다. 아래의 모든 메서드는 `self`를 반환합니다.

## 매개변수

### rescale_to_fit

```python
def rescale_to_fit(length: float, dim: int, stretch: bool = False, **kwargs: Any) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `length` | `float` | — | 목표 길이 |
| `dim` | `int` | — | **오직** `0`=폭, `1`=높이, `2`=깊이 |
| `stretch` | `bool` | `False` | `False`는 해당 길이로 비례하여 크기를 조정합니다; `True`는 이 차원만 해당 길이로 늘입니다(왜곡됨) |
| `**kwargs` | `Any` | — | 기본 `scale` / `stretch`로 전달됩니다(`about_point=` 등) |

> **반환값**: self. 이는 "**한 차원의 길이**"에 대한 일반적인 진입점입니다 — 여섯 개의 `scale_to_fit_*` / `stretch_to_fit_*` 메서드는 모두 이에 대한 편의 문법입니다.

#### 예제: `rescale_to_fit` 비례 vs 늘이기

1×1 정사각형이 먼저 폭을 4로 설정하고(`stretch=False`, 비례, 따라서 높이도 4가 됨), 그런 다음 높이를 1로 강제합니다(`stretch=True`, 폭은 4 유지).

```python
from real_time_manim import Scene, Square, \
    BLUE
from real_time_manim.vulkan_bind import MLWindow, Wait

class RescaleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창을 생성합니다
        win.scene = self   #manim 창 "self"를 RTM 창 "win"에 바인딩합니다
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.5)   #1×1 정사각형
        self.add(sq)   #씬에 추가합니다
        win.play(sq.animate.rescale_to_fit(4.0, 0), run_time=0.6)   #폭을 4.0으로 설정: stretch=False, 비례
        print("after proportional: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 4.0
        win.play(sq.animate.rescale_to_fit(1.0, 1, stretch=True), run_time=0.6)   #높이를 1.0으로 강제: 이 차원만 압축
        print("after stretch: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 1.0
        win.play(Wait(0.4))   #0.4초 대기
        win.close()   #RTM 창을 닫습니다
```

이 코드가 하는 일: 1×1 정사각형이 먼저 `rescale_to_fit(4.0, 0)`을 호출합니다 — `dim=0`은 목표 폭 4를 의미하고, `stretch=False`이므로 비례하여 크기를 조정하여 정사각형을 4×4 큰 정사각형으로 바꿉니다(콘솔 `4.0 4.0`); 그런 다음 `rescale_to_fit(1.0, 1, stretch=True)` — `dim=1`은 높이 1을 대상으로 하고, `stretch=True`는 해당 차원만 압축하여 평평한 4×1 막대가 됩니다(콘솔 `4.0 1.0`).

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-rescale.mp4" controls width="560"></video>

> 참고: `stretch=False`(기본값)인 경우 해당 차원을 따라 비례적으로 크기가 조정되고 다른 두 차원도 따라갑니다; `dim=2`(깊이)는 평면 객체에는 효과가 없고 3D에서만 사용됩니다. 일상적으로 "폭을 5로 만들기" 위해서는 `stretch_to_fit_width(5)` 또는 `scale_to_fit_width(5)`를 직접 작성하는 것이 더 편리합니다 — 다음 섹션을 참조하세요.

### scale_to_fit_* / stretch_to_fit_* (6개)

```python
def scale_to_fit_width(width: float, **kwargs: Any) -> Self    # stretch_to_fit_width(width, ...)
def scale_to_fit_height(height: float, ...) -> Self            # stretch_to_fit_height(height, ...)
def scale_to_fit_depth(depth: float, ...) -> Self              # stretch_to_fit_depth(depth, ...)
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `width` / `height` / `depth` | `float` | — | 목표 크기 |
| `**kwargs` | `Any` | — | 전달됩니다(`about_point=` 등) |

> **반환값**: self. **`scale_*`는 종횡비를 유지합니다** (`rescale_to_fit(..., stretch=False)`와 동일), 반면 **`stretch_*`는 왜곡합니다** (해당 차원만 조정, `stretch=True`와 동일). `*_depth`는 2D 객체에 대해 안전한 no-op입니다.

#### 예제: `scale_to_fit` vs `stretch_to_fit`

두 개의 1×1 직사각형: 왼쪽은 `scale_to_fit_*`(비례; 두 번째 호출이 첫 번째를 1×1로 되돌림), 오른쪽은 `stretch_to_fit_*`(왜곡; 3×1로 끝남)을 사용합니다.

```python
from real_time_manim import Scene, Rectangle, \
    BLUE, RED, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class FitDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창을 생성합니다
        win.scene = self   #manim 창 "self"를 RTM 창 "win"에 바인딩합니다
        a = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   #왼쪽: 종횡비를 유지하는 쌍
        a.shift(LEFT * 4.0 + UP * 1.4)
        b = Rectangle(width=1.0, height=1.0, color=RED, fill_opacity=0.4)   #오른쪽: 왜곡하는 쌍
        b.shift(RIGHT * 4.0 + UP * 1.4)
        self.add(a, b)   #씬에 추가합니다
        win.play(a.animate.scale_to_fit_width(3.0), run_time=0.6)   #비례: 폭 3은 높이도 3으로 만듦
        a.scale_to_fit_height(1.0)   #비례: 높이를 1로 설정, 폭도 1로 돌아옴
        print("after scale_to_fit:", round(a.width, 2), round(a.height, 2))   #1.0 1.0
        win.play(b.animate.stretch_to_fit_width(3.0), run_time=0.6)   #폭만 늘임, 높이는 불변
        b.stretch_to_fit_height(1.0)   #높이만 압축
        print("after stretch_to_fit:", round(b.width, 2), round(b.height, 2))   #3.0 1.0
        win.play(Wait(0.4))   #0.4초 대기
        win.close()   #RTM 창을 닫습니다
```

이 코드가 하는 일: 나란히 있는 두 개의 1×1 직사각형이 비교를 위해 동일한 두 번의 "크기에 맞추기" 호출을 거칩니다. 왼쪽의 파란색은 `scale_to_fit_*`를 사용합니다: 폭을 3으로 설정하면 **종횡비가 유지**되어 3×3이 되고, 그런 다음 높이를 1로 설정하면 전체가 다시 1×1로 축소됩니다; 오른쪽의 빨간색은 `stretch_to_fit_*`를 사용합니다: 폭을 3으로 설정하면 폭만 늘어나고(평평한 3×1 막대), 높이를 1로 설정하면 이미 그대로이므로 변화가 없습니다. 콘솔은 `1.0 1.0`과 `3.0 1.0`을 출력합니다 — 하나는 비율을 유지하고, 다른 하나는 단일 차원을 유지합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-fit.mp4" controls width="560"></video>

> 참고: 두 계열의 **이름은 한 글자만 다릅니다**, 오타가 객체를 왜곡시킵니다: 모양을 유지하려면 `scale_to_fit_*`를, 한 차원을 정밀하게 제어하려면 `stretch_to_fit_*`를 사용하세요. `*_depth`는 2D 객체에 안전합니다 (`length_over_dim(2)`는 0이므로 0으로 나누기 없음 — 테스트된 no-op).

### pose_at_angle

```python
def pose_at_angle(**kwargs: Any) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | `rotate`로 전달됩니다(`about_point=` 등) |

> **반환값**: self. `rotate(TAU / 14, RIGHT + UP, **kwargs)`와 동일합니다 — 대각선 축을 중심으로 360°/14 ≈ 25.7° 회전, 3D 객체에 대한 "자연스러운 표시 각도"입니다.

#### 예제: `pose_at_angle`로 포즈 취하기

삼각형이 대각선 축을 중심으로 25.7° 회전합니다(경사 투영 후 경계 상자가 축소됨); 오른쪽의 회색 삼각형은 참조용으로 그대로 유지됩니다.

```python
from real_time_manim import Scene, Triangle, \
    YELLOW, GREY, RIGHT, UP
from real_time_manim.vulkan_bind import MLWindow, Wait

class PoseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창을 생성합니다
        win.scene = self   #manim 창 "self"를 RTM 창 "win"에 바인딩합니다
        tri = Triangle(color=YELLOW, fill_opacity=0.4).scale(1.2)   #포즈를 취할 삼각형
        flat = Triangle(color=GREY, fill_opacity=0.3).shift(RIGHT * 3.2)   #포즈를 취하지 않은 참조
        self.add(tri, flat)   #씬에 추가합니다
        print("before pose: width =", round(tri.width, 2))   #포즈 전 폭
        win.play(tri.animate.pose_at_angle(), run_time=0.7)   #rotate(TAU/14, RIGHT + UP)와 동일
        print("after pose: width =", round(tri.width, 2), "height =", round(tri.height, 2))   #경사 투영 후 더 작아짐
        win.play(Wait(0.4))   #0.4초 대기
        win.close()   #RTM 창을 닫습니다
```

이 코드가 하는 일: 노란 삼각형이 `pose_at_angle()`을 재생합니다 — `RIGHT + UP` 대각선 축을 중심으로 25.7° 회전하여 객체를 기울여 2D 캔버스에 경사진 압축으로 나타냅니다; 콘솔은 폭이 2.08에서 1.98로 줄어드는 것을 출력합니다. 오른쪽의 회색 삼각형은 비교를 위해 그대로 유지되며, 화면에서 두 윤곽선의 차이가 정확히 이 각도입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-pose.mp4" controls width="560"></video>

> 참고: 이름이 다소 오해의 소지가 있습니다 — "3D 시점에서 좋아 보이는" 것일 뿐입니다. 2D 캔버스에서는 객체를 비스듬히 압축할 뿐입니다; 실제 목적은 큐브와 구 같은 3D 객체에 기본 각도를 부여하는 것입니다. 축은 `RIGHT + UP`(오른쪽 위 대각선)이고 각도는 `TAU / 14`로 고정됩니다; 각도를 변경하려면 `rotate`를 직접 사용하세요.

### apply_function / apply_matrix / apply_complex_function (및 두 위치 변형)

```python
def apply_function(function: MappingFunction, *, about_point: Point3DLike | None = None,
                   about_edge: Vector3DLike | None = None) -> Self
def apply_matrix(matrix: MatrixMN, *, about_point=None, about_edge=None) -> Self
def apply_complex_function(function: Callable[[complex], complex], *,
                           about_point=None, about_edge=None) -> Self
def apply_function_to_position(function: MappingFunction) -> Self
def apply_function_to_submobject_positions(function: MappingFunction) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `function` | 호출 가능 | — | 점 대 점 매핑 `f(point) -> point` (`apply_matrix`는 행렬을 취함; `apply_complex_function`은 `(x, y)`를 복소수로 취급) |
| `about_point` | 점 또는 `None` (키워드) | `None` | 변환의 기준점; 생략하면 **원점**으로 기본 설정됩니다. 일반 ManimCE 0.21의 `VMobject.apply_function` / `apply_complex_function`은 **이를 조용히 무시합니다** (업스트림 버그); RTM 프로세스 내에서는 **준수됩니다** (내장 사본이 이를 전달하고 `homotopy.py`의 런타임 패치가 추가되므로 — 참고 참조). 예제는 모두 원점을 기준으로 변형하여 패치되지 않은 CE와 프레임별로 비교할 수 있게 합니다 |
| `about_edge` | 벡터 또는 `None` (키워드) | `None` | 변환의 기준 모서리 |

> **반환값**: self. 처음 세 개는 **모든 꼭짓점**에 작용합니다(진정한 변형); 마지막 두 개는 **중심**만 이동시킵니다 (`apply_function_to_position`은 mobject 자체의 중심을 이동, `apply_function_to_submobject_positions`은 각 submobject의 중심을 이동) 모양은 변경되지 않습니다.

#### 예제: 다섯 가지 점별 / 위치 변환

세 개의 원이 차례로 점별 전단(`apply_function`), 행렬 전단(`apply_matrix`), 복소 매핑(`apply_complex_function`)을 시연합니다 — **모두 원점을 기준으로 변형**하고 그런 다음 이동합니다; 아래 두 개의 점은 중심만 이동하는 두 위치 변형을 시연합니다.

```python
import numpy as np

from real_time_manim import Scene, Circle, Dot, VGroup, \
    BLUE, RED, GREEN, YELLOW, TEAL, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창을 생성합니다
        win.scene = self   #manim 창 "self"를 RTM 창 "win"에 바인딩합니다
        c1 = Circle(radius=0.8, color=BLUE, fill_opacity=0.4)   #첫 번째 원: 먼저 원점에서 변형
        self.add(c1)   #씬에 추가합니다
        win.play(c1.animate.apply_function(
            lambda p: np.array([p[0], p[1] + 0.55 * p[0], p[2]])), run_time=0.6)   #점별 매핑: y가 x에 따라 증가 = 전단
        win.play(c1.animate.move_to(LEFT * 4.2 + UP * 1.4), run_time=0.4)   #변형 후 왼쪽 위로 이동
        c2 = Circle(radius=0.8, color=RED, fill_opacity=0.4)   #두 번째 원: 역시 먼저 원점에서
        self.add(c2)   #씬에 추가합니다
        win.play(c2.animate.apply_matrix(
            np.array([[1.0, 0.45, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])), run_time=0.6)   #선형 변환: 전단
        win.play(c2.animate.move_to(UP * 1.4), run_time=0.4)   #변형 후 위쪽 중앙으로 이동
        c3 = Circle(radius=0.8, color=GREEN, fill_opacity=0.4)   #세 번째 원: 역시 먼저 원점에서
        self.add(c3)   #씬에 추가합니다
        win.play(c3.animate.apply_complex_function(
            lambda z: np.exp(z) * 0.5), run_time=0.6)   #복소 매핑: 원이 콩 모양이 됨
        win.play(c3.animate.move_to(RIGHT * 4.2 + UP * 1.4), run_time=0.4)   #변형 후 오른쪽 위로 이동
        d1 = Dot(color=YELLOW, radius=0.13).shift(LEFT * 3.0 + DOWN * 1.6)   #중심만 이동하는 점
        self.add(d1)   #씬에 추가합니다
        win.play(d1.animate.apply_function_to_position(lambda p: p + RIGHT * 1.6), run_time=0.5)   #자신의 중심만 이동
        pair = VGroup(Dot(color=TEAL, radius=0.13), Dot(color=TEAL, radius=0.13))   #두 개의 submobject
        pair.arrange(RIGHT, buff=0.4).shift(RIGHT * 1.2 + DOWN * 1.6)
        self.add(pair)   #씬에 추가합니다
        win.play(pair.animate.apply_function_to_submobject_positions(lambda p: p + UP * 0.8), run_time=0.5)   #각 submobject의 중심을 각각의 양만큼 이동
        win.play(Wait(0.4))   #0.4초 대기
        win.close()   #RTM 창을 닫습니다
```

이 코드가 하는 일: 세 원 모두 **먼저 원점에서 변형한 후 이동합니다** — 파란 원의 `apply_function`은 각 점의 y를 x만큼 증가시킵니다(원이 전단으로 기울어짐), 빨간 원의 `apply_matrix`는 3×3 행렬로 전단합니다(동일한 기울임, 더 수학적으로 표현), 초록 원의 `apply_complex_function`은 `(x, y)`를 복소수로 취급하고 매핑 `0.5·e^{z}`를 적용합니다(원이 콩 모양이 됨); 각각은 하나의 `move_to`로 왼쪽 위 / 위쪽 중앙 / 오른쪽 위에 배치됩니다. 아래 줄에서 노란 점의 `apply_function_to_position`은 자신의 중심만 이동시킵니다(점은 변형할 모양이 없음), 청록색 쌍은 `apply_function_to_submobject_positions`을 사용하여 각 submobject의 중심을 0.8만큼 위로 이동시키면서 간격을 유지합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-apply.mp4" controls width="560"></video>

> 참고: **일반 ManimCE 0.21의 업스트림 버그; RTM 측에서 수정됨**.
>
> `VMobject.apply_function`의 구현은 `about_point` / `about_edge`를 누락합니다 (내부적으로 `super.apply_function(function)`만 호출), 따라서 **일반 CE에서는** `Circle` / `Square` / `Text` 같은 벡터 객체에 대한 `apply_function`과 `apply_complex_function`은 `about_point`를 전달해도 **효과가 없습니다** — 항상 원점을 사용합니다 (테스트에서는 객체가 완전히 날아가 버립니다); `apply_matrix`와 `apply_points_function_about_point`는 영향을 받지 않으며 기준점을 정상적으로 준수합니다.
>
> **RTM 프로세스에서는 그렇지 않습니다**: 내장 사본 `real_time_manim/manim/mobject/types/vectorized_mobject.py`는 이미 기준점을 `super`로 전달하고, `animations/homotopy.py`의 멱등 런타임 패치는 **외부 manim이 먼저 임포트된 경우**도 수정하므로, RTM 하에서 `apply_function(about_point=)`이 준수됩니다. 예제들은 패치되지 않은 CE와 프레임별로 비교하기 위해 "**객체를 원점으로 이동한 후 변형**" 우회법을 유지합니다.
>
> 두 "위치" 함수는 중심을 **즉시** 변경합니다; `.animate`와 결합해야 전환 효과를 얻습니다. 모양을 변경하지 않습니다 — 모양을 변경하려면 처음 세 개를 사용하세요.

### apply_points_function_about_point

```python
def apply_points_function_about_point(func: MultiMappingFunction,
                                      about_point: Point3DLike | None = None,
                                      about_edge: Vector3DLike | None = None) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `func` | 호출 가능 | — | **점 배열**을 일괄 처리하는 함수: `f(points) -> points`, 여기서 `points`는 모양 `(N, 3)` |
| `about_point` | 점 또는 `None` | `None` | 변환의 기준점 |
| `about_edge` | 벡터 또는 `None` | `None` | 변환의 기준 모서리 |

> **반환값**: self. 내부적으로 세 단계를 거칩니다 — "기준점으로 이동 → `func` 적용 → 다시 이동" — 그리고 `scale` / `rotate` / `stretch`와 같은 거의 모든 기하 변환의 **공유 기반**입니다. 일상적으로는 `scale` / `rotate`로 충분합니다; 점 블록 전체를 한 번에 변경해야 할 때만 직접 사용하세요.

#### 예제: 점 배열 일괄 처리

가로 선이 먼저 자신의 중심을 기준으로 점 배열에 1.6을 곱하고(전체 확대), 그런 다음 전체를 1.4만큼 아래로 이동합니다.

```python
import numpy as np

from real_time_manim import Scene, Line, \
    BLUE, UP, ORIGIN
from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsFuncDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창을 생성합니다
        win.scene = self   #manim 창 "self"를 RTM 창 "win"에 바인딩합니다
        ln = Line(LEFT * 1.5, RIGHT * 1.5, color=BLUE)   #가로 선분
        ln.shift(UP * 1.5)
        self.add(ln)   #씬에 추가합니다
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts * 1.6, about_point=ln.get_center()), run_time=0.6)   #점 일괄 처리: 중심 기준 1.6배 확대
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts + np.array([0.0, -1.4, 0.0]), about_point=ORIGIN), run_time=0.6)   #일괄 이동: 전체를 아래로 이동
        win.play(Wait(0.4))   #0.4초 대기
        win.close()   #RTM 창을 닫습니다
```

이 코드가 하는 일: 가로 선이 먼저 `apply_points_function_about_point(lambda pts: pts * 1.6, about_point=center)`을 호출합니다 — **전체 점 배열**(모양 `(N, 3)`)에 1.6을 곱합니다; 기준점이 선 자체의 중심이므로 효과는 그 중심을 기준으로 한 비례 확대입니다. 두 번째 호출은 `lambda pts: pts + [0, -1.4, 0]`을 전달하여 전체 점 블록을 1.4만큼 아래로 이동시킵니다(이동은 기준점에 민감하지 않음). `func`는 전체 배열을 한 번에 받아 모든 점을 한 번에 계산합니다 — `f(point)`에 대한 점별 루프보다 빠릅니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-points_func.mp4" controls width="560"></video>

> 참고: `func`는 `(N, 3)` 배열을 받고 **동일한 모양을 반환해야 합니다**; 점 수를 변경하면 렌더링이 왜곡됩니다. `apply_function`과의 차이는 "전체 점 블록을 한 번에" vs "점별 콜백"입니다 — 전자는 전체 객체 확대/이동에 더 부드럽고, 후자는 각 점의 위치로부터 계산할 때 사용합니다. "사용자 정의 변환"의 경우 먼저 기성 메서드인 `scale` / `stretch`를 선호하세요.

### repeat / reverse_points

```python
def repeat(count: int) -> Self
def reverse_points() -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `count` | `int` | — | 꼭짓점 시퀀스가 몇 번 반복되는지 (`repeat`에만 해당) |

> **반환값**: self. `repeat(n)`은 꼭짓점 시퀀스를 n번 그대로 복사합니다 — **외관은 변하지 않지만** 점 수가 두 배가 되어 일부 전환 애니메이션이 더 부드러워질 수 있습니다; `reverse_points()`는 경로의 시작과 끝을 바꿉니다 (보통 외관도 변하지 않지만 `get_start` / `point_from_proportion` 등이 모두 뒤집힙니다). 둘 다 전체 계통 트리에 작용합니다.

#### 예제: `reverse_points`는 방향을 뒤집고, `repeat`은 점 수를 두 배로

열린 호: 빨간 점이 경로의 25% 지점을 표시하고, `reverse_points()` 후 방향이 뒤집히면서 호의 반대쪽 끝으로 이동합니다; 그런 다음 `repeat(2)`는 점 수를 32에서 64로 늘립니다.

```python
from real_time_manim import Scene, Arc, Dot, \
    YELLOW, RED, TAU
from real_time_manim.vulkan_bind import MLWindow, Wait

class RepeatRevDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창을 생성합니다
        win.scene = self   #manim 창 "self"를 RTM 창 "win"에 바인딩합니다
        arc = Arc(radius=1.5, start_angle=0, angle=TAU * 0.7, color=YELLOW)   #열린 호: 시작과 끝이 뚜렷하게 구분됨
        mark = Dot(color=RED, radius=0.09).move_to(arc.point_from_proportion(0.25))   #경로의 25% 지점에 마커
        self.add(arc, mark)   #씬에 추가합니다
        arc.reverse_points()   #경로 방향을 반대로: 시작과 끝이 바뀜 (호의 외관은 불변)
        win.play(mark.animate.move_to(arc.point_from_proportion(0.25)), run_time=0.5)   #25% 지점이 방향과 함께 반대쪽 끝으로 이동
        print("points before repeat =", len(arc.points))   #반전 후 점 수
        arc.repeat(2)   #꼭짓점 시퀀스를 두 번 반복: 외관은 불변
        print("points after repeat =", len(arc.points))   #두 배가 됨
        win.play(Wait(0.5))   #0.5초 대기
        win.close()   #RTM 창을 닫습니다
```

이 코드가 하는 일: 252° 노란 호에서 빨간 점이 "시작에서 25% 지점" (호의 오른쪽 위)을 표시합니다. `reverse_points()`는 경로의 시작과 끝을 바꿉니다 — 호의 모양은 전혀 변하지 않지만 "25%"는 이제 **새로운 시작** (이전 끝)에서부터 계산되므로 빨간 점이 호의 왼쪽 아래로 점프합니다: 방향 변경의 시각적 증거입니다. 그런 다음 `repeat(2)`는 꼭짓점 시퀀스를 그대로 다시 붙여넣고, 호는 동일하게 보이며, 콘솔은 점 수가 32에서 64로 증가하는 것을 출력합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-repeat_rev.mp4" controls width="560"></video>

> 참고: `repeat` / `reverse_points`는 **점 시퀀스**를 변경하며 외관은 변하지 않으므로 그림이 바뀔 것이라고 기대하지 마세요 (예제는 점 수와 점의 위치를 출력하여 확인합니다). 반전 후 `get_start()` / `get_end()`가 바뀌고, 경로 방향에 의존하는 `point_from_proportion` / `proportion_from_point` 모두 새 방향을 따라 계산합니다; `repeat` 후에는 `point_from_proportion`에 전달하는 비율의 의미도 바뀝니다 (경로가 이제 두 배가 됨), 따라서 이전 비율을 앵커로 계속 사용하지 않도록 주의하세요.

---

관련: [Scaling, Rotation and Stretching](04-Scaling-Rotation-and-Stretching.md) | [Measurement](03-Measurement.md)