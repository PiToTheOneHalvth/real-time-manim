# 측정: 크기와 위치 읽기

경계 상자 크기와 다양한 중요 지점의 좌표를 읽습니다 — 배치, 정렬 및 업데이터 작성의 기초입니다. 이들은 모두 읽기 전용 쿼리이며(세 개의 속성 예: `width` 제외) 객체 상태를 변경하지 않습니다.

## 매개변수

### width / height / depth (속성, 읽기/쓰기)

```python
mob.width / mob.height / mob.depth -> float
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| (읽기) | `float` | — | 경계 상자의 너비 / 높이 / 깊이를 반환합니다; 평평한 객체의 경우 `depth`는 `0`입니다 |
| (할당) | `float` | — | 할당은 `scale_to_fit_width(...)` 등과 동일합니다 — 목표 크기로의 **균일** 스케일입니다; 명령문은 아무것도 반환하지 않습니다 |

> **반환값**: 읽기는 `float`을 제공합니다. "왜곡 없이 너비가 x가 되려면" `stretch_to_fit_width`를 사용하세요 (참조: [04b-Scaling-Rotation-and-Stretching-Advanced](04b-Scaling-Rotation-and-Stretching-Advanced.md)).

#### 예제: 읽기와 할당

4×2 직사각형: 먼저 세 크기를 출력한 다음, `width`에 2.0을 할당하고(높이는 균일하게 1.0으로 스케일됨), 그런 다음 `height`에 3.0을 할당합니다(너비는 균일하게 6.0으로 스케일됨).

```python
from real_time_manim import Scene, Rectangle, \
    BLUE
from real_time_manim.vulkan_bind import MLWindow, Wait

class SizeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        rect = Rectangle(width=4.0, height=2.0, color=BLUE, fill_opacity=0.4)   # 4×2 직사각형
        self.add(rect)   # 씬에 추가합니다
        print("initial: width =", rect.width, "height =", rect.height, "depth =", rect.depth)   # 4.0 2.0 0.0
        win.play(rect.animate.set(width=2.0), run_time=0.6)   # "width" 할당 = 균일 스케일
        print("after width=2.0: width =", rect.width, "height =", rect.height)   # 2.0 1.0: 높이도 균일하게 스케일됩니다
        win.play(rect.animate.set(height=3.0), run_time=0.6)   # "height" 할당: 균일하게 확대
        print("after height=3.0: width =", rect.width, "height =", rect.height)   # 6.0 3.0
        win.play(Wait(0.4))   # 0.4초 일시정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 4×2 직사각형이 화면에 나타나고, 먼저 `width=4.0 height=2.0 depth=0.0`을 출력합니다; `set(width=2.0)`을 재생하면 너비가 2가 됩니다 — 높이가 **균일하게** 1.0으로 스케일되어 종횡비가 변하지 않는다는 점에 유의하세요; 그런 다음 `set(height=3.0)`을 재생하면 너비가 함께 6.0으로 커집니다. 두 콘솔 출력은 "할당은 균일 스케일이다"라는 증거입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-size.mp4" controls width="560"></video>

> 참고: 속성 할당은 **균일** 스케일입니다 (내부적으로 `scale_to_fit_*`를 거칩니다); 높이를 바꾸지 않고 너비만 늘리려면 `stretch_to_fit_width` 또는 `stretch`를 사용하세요. 읽기는 항상 경계 상자 크기를 제공합니다 — `Text`는 줄 간격 공간도 포함하여 측정하므로 꼭 맞는 레이아웃을 할 때 주의하세요.

### get_center / get_top / get_bottom / get_left / get_right

```python
def get_center() -> Point3D
def get_top() -> Point3D   # get_bottom / get_left / get_right 동일한 형태
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| (모두 인자를 받지 않음) | — | — | — |

> **반환값**: `np.ndarray`, 형태 `(3,)`. 각각 경계 상자 중심과 네 변 중점의 좌표입니다; 꼭 맞게 붙이려면 `next_to(..., UP, buff=0)`와 함께 사용하세요.

#### 예제: 중심과 네 변 중점 표시

2.4×2.4 정사각형; 다섯 개의 빨간 점이 `get_center` / `get_top` / `get_bottom` / `get_left` / `get_right`를 표시하고, 좌표도 출력합니다.

```python
from real_time_manim import Scene, VGroup, Square, Dot, \
    BLUE, RED, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        sq = Square(color=BLUE, side_length=2.4, fill_opacity=0.4)   # 2.4×2.4 정사각형
        self.add(sq)   # 씬에 추가합니다
        marks = VGroup()   # 중요 지점 마커
        for name, p in (
            ("center", sq.get_center()),
            ("top", sq.get_top()),
            ("bottom", sq.get_bottom()),
            ("left", sq.get_left()),
            ("right", sq.get_right()),
        ):   # 중심과 네 변 중점
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # 중요 지점에 빨간 점을 놓습니다
            print(name, "=", p.round(2))   # 검증을 위해 좌표를 출력합니다
        self.add(marks)   # 마커를 씬에 추가합니다
        win.play(FadeIn(marks), run_time=0.5)   # 다섯 개의 빨간 점을 페이드 인합니다
        win.play(Wait(0.5))   # 0.5초 일시정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 2.4×2.4 정사각형의 다섯 중요 지점(중간, 위쪽 변 중점, 아래쪽 변 중점, 왼쪽 변 중점, 오른쪽 변 중점) 각각에 빨간 점이 놓입니다 — 각 메서드가 반환하는 위치가 한눈에 보입니다; 콘솔은 좌표도 출력합니다 (예: `top = [0. 1.2 0.]`), 프레임을 확인합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-edges.mp4" controls width="560"></video>

> 참고: 이들은 **경계 상자**의 변 중점이지 도형 윤곽선의 점이 아닙니다 — 원의 경우 `get_top()`은 맨 위 접선점으로 괜찮지만, 기울어진 선의 경우 `get_left()`는 선의 왼쪽 끝점이 아니라 상자의 왼쪽 중점입니다 (끝점을 원하면 `get_start` / `get_end` 사용, 참조: [11b-Misc-APIs](11b-Misc-APIs.md)).

### get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point

```python
def get_x(direction: Vector3DLike = ORIGIN) -> float   # get_y / get_z 동일한 형태
def get_coord(dim: int, direction: Vector3DLike = ORIGIN) -> float
def get_corner(direction: Vector3DLike) -> Point3D
def get_edge_center(direction: Vector3DLike) -> Point3D
def get_critical_point(direction: Vector3DLike) -> Point3D
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `direction` | 벡터 | `ORIGIN` (`get_corner` 등에서는 필수) | 구성 요소의 **부호**가 중요 지점을 선택합니다 (0 성분은 중간값을 취함), 예: `UR`=오른쪽 위 모서리, `DOWN`=아래쪽 변 중점 |
| `dim` | `int` | — | **오직** `0`=x, `1`=y, `2`=z (`get_coord`만 해당) |

> **반환값**: `get_x` / `get_y` / `get_z` / `get_coord`는 `float`을 반환합니다; 마지막 세 개는 `np.ndarray`를 반환합니다. `get_corner` / `get_edge_center`는 `get_critical_point`의 의미적 별칭입니다 (동일한 구현); `get_coord`는 `get_x` / `get_y` / `get_z`의 일반 버전입니다. `get_x()`와 같은 단일 구성 요소 읽기는 업데이터를 작성할 때 가장 일반적입니다.

#### 예제: 단일 좌표와 모서리 점 읽기

오른쪽으로 1.5 이동한 정사각형: `get_x` / `get_x(LEFT)` / `get_y` / `get_z` / `get_coord`를 출력한 다음, `get_corner(UR)` / `get_edge_center(DOWN)` / `get_critical_point(LEFT)`에 빨간 점을 놓습니다.

```python
from real_time_manim import Scene, VGroup, Square, Dot, \
    GREEN, RED, UR, DOWN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsGetDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        sq = Square(color=GREEN, side_length=2.0).shift(RIGHT * 1.5)   # 오른쪽으로 1.5 이동한 정사각형
        self.add(sq)   # 씬에 추가합니다
        print("get_x =", sq.get_x(), "| get_x(LEFT) =", sq.get_x(direction=LEFT))   # 1.5 0.5
        print("get_y =", sq.get_y(), "| get_z =", sq.get_z())   # 0.0 0.0
        print("get_coord(0, UR) =", sq.get_coord(0, UR))   # UR 모서리의 x
        marks = VGroup()   # 중요 지점 마커
        for name, p in (
            ("corner(UR)", sq.get_corner(UR)),
            ("edge_center(DOWN)", sq.get_edge_center(DOWN)),
            ("critical_point(LEFT)", sq.get_critical_point(LEFT)),
        ):   # 모서리 / 변 중점 / 일반 중요 지점
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # 중요 지점에 빨간 점을 놓습니다
            print(name, "=", p.round(2))   # 검증을 위해 좌표를 출력합니다
        self.add(marks)   # 마커를 씬에 추가합니다
        win.play(FadeIn(marks), run_time=0.5)   # 빨간 점들을 페이드 인합니다
        win.play(Wait(0.4))   # 0.4초 일시정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 변 길이가 2인 정사각형이 오른쪽으로 1.5 이동하여 중심이 x=1.5, 왼쪽 변이 x=0.5가 됩니다 — `get_x()`는 인자 없이 중심을 읽고, `get_x(direction=LEFT)`는 왼쪽 변을 읽습니다, 정확히 `set_x(..., direction=...)`의 읽기 버전입니다. 그런 다음 세 개의 빨간 점이 오른쪽 위 모서리, 아래쪽 변 중점, 왼쪽 변 중점에 착지하며, `get_corner` / `get_edge_center` / `get_critical_point`가 각각 제 역할을 합니다; `get_coord(0, UR)`는 `get_x(UR)`와 동일하며 출력으로 확인됩니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-coords.mp4" controls width="560"></video>

> 참고: `direction`은 크기가 아니라 부호만 봅니다; `UR`과 `UP + RIGHT`는 동일합니다; `get_critical_point`는 기반이 되는 일반 버전이고, `get_corner` / `get_edge_center`는 성능 차이 없는 기억하기 쉬운 별칭입니다. `get_z`는 평평한 객체에 대해 항상 0이며 3D 씬에서만 유용합니다.

### length_over_dim / get_all_points

```python
def length_over_dim(dim: int) -> float
def get_all_points() -> Point3D_Array
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `dim` | `int` | — | **오직** `0` 너비, `1` 높이, `2` 깊이 |

> **반환값**: `length_over_dim`은 해당 차원의 길이를 반환합니다 (`width` / `height`의 내부 구현), 빈 객체의 경우 `0`; `get_all_points`는 형태 `(N, 3)`의 배열을 반환합니다 — 자신과 **모든 자손**의 정점을 깊이 우선으로 연결하며, 중복이 있을 수 있습니다.

#### 예제: 차원 길이와 점 구름

반지름 1.2의 원: 세 차원 길이(2.4 / 2.4 / 0.0)를 출력한 다음, `get_all_points()`의 32개 정점 각각에 작은 빨간 점을 놓습니다 — 베지에 제어점의 분포가 명확히 보입니다.

```python
from real_time_manim import Scene, VGroup, Circle, Dot, \
    YELLOW, RED, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeasurePointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        circ = Circle(radius=1.2, color=YELLOW)   # 반지름 1.2의 원
        self.add(circ)   # 씬에 추가합니다
        print("length_over_dim(0/1/2) =", [float(circ.length_over_dim(i)) for i in range(3)])   # 2.4 2.4 0.0
        pts = circ.get_all_points()   # 자신과 모든 자손의 정점
        print("get_all_points =", pts.shape)   # (32, 3)
        cloud = VGroup(*[Dot(color=RED, radius=0.03).move_to(p) for p in pts])   # 각 정점에 작은 빨간 점
        self.add(cloud)   # 점 구름을 씬에 추가합니다
        win.play(FadeIn(cloud), run_time=0.6)   # 점 구름을 페이드 인합니다: 베지에 제어점
        win.play(Wait(0.4))   # 0.4초 일시정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 반지름 1.2의 원에 대해 세 차원에 대한 `length_over_dim`은 너비 2.4, 높이 2.4, 깊이 0.0입니다 (평평한 객체); `get_all_points()`는 원의 모든 32개 베지에 제어점(형태 `(32, 3)`)을 꺼내고, 각각에 작은 빨간 점을 놓습니다 — 화면에서 앵커는 원 위에 착지하고 핸들은 원 바깥에 약간 위치하는 것을 볼 수 있는데, 이것이 "정점"의 진짜 의미입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-points.mp4" controls width="560"></video>

> 참고: `get_all_points`는 **전체 가계도**(자식 포함)의 정점을 연결하므로 객체가 깊게 중첩되면 N이 커집니다; 크기만 측정하려면 배열에서 경계 상자를 계산하는 대신 `width` / `length_over_dim`을 사용하세요. 제어점 ≠ 획 위의 점; 곡선 위의 위치를 얻으려면 `point_from_proportion`을 사용하세요 (참조: [11b-Misc-APIs](11b-Misc-APIs.md)).

### 질량 중심, 경계점 계열, 저수준 통계

```python
def get_center_of_mass() -> Point3D   # 정점 평균
def get_midpoint() -> Point3D          # 경로 50% 지점
def get_boundary_point(direction: Vector3DLike) -> Point3D
def get_zenith() / get_nadir() -> Point3D   # 3D에서 OUT / IN 면 중심
def get_z_index_reference_point() -> Point3D
def get_points_defining_boundary() -> Point3D_Array
def get_merged_array(array_attr: str) -> np.ndarray
def get_extremum_along_dim(points=None, dim=0, key=0) -> float
def reduce_across_dimension(reduce_func, dim) -> float | None
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `direction` | 벡터 | — | `get_boundary_point`만 해당: 방향을 따라 가장 먼 정점 |
| `array_attr` | `str` | — | 속성 이름 문자열, 예: `"points"`, 가계도 전체에서 해당 배열을 연결 |
| `points` | 점 배열 또는 `None` | `None` | 사용할 점 집합; `None`은 자신의 점을 사용 |
| `dim` | `int` | `0` | 차원 |
| `key` | `int` | `0` | `1` 최대, `-1` 최소, `0` 중앙값 |
| `reduce_func` | 호출 가능 | — | 축소 함수, 예: `max` |

> **반환값**: 처음 몇 개는 `np.ndarray`를 반환합니다 (`get_midpoint`는 `point_from_proportion(0.5)`와 동일); `get_points_defining_boundary`는 기본 클래스에서 `get_all_points`와 동일하지만, `VMobject` 계열은 윤곽선 샘플 점만 취합니다 (원은 총 32개 대신 16개로 측정); `get_extremum_along_dim` / `reduce_across_dimension`은 `float`을 반환합니다 (빈 객체의 경우 `None`). **대부분의 사용자는 이들을 직접 호출할 필요가 없습니다** (`get_top` / `length_over_dim`이 이미 래핑합니다).

#### 예제: 질량 중심, 경계점 및 통계

반지름 1.4의 원: 다섯 개의 빨간 점이 정점 평균, 경로 중점, UR 방향으로 가장 먼 점, 천정, 정렬 기준점을 표시합니다; 그런 다음 `get_extremum_along_dim` / `reduce_across_dimension` / `get_merged_array` / `get_points_defining_boundary`의 값을 콘솔에 출력합니다.

```python
from real_time_manim import Scene, VGroup, Circle, Dot, \
    BLUE, RED, UR, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class StatsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        c = Circle(radius=1.4, color=BLUE)   # 반지름 1.4의 원
        self.add(c)   # 씬에 추가합니다
        marks = VGroup()   # 중요 지점 마커
        for name, p in (
            ("center_of_mass", c.get_center_of_mass()),
            ("midpoint", c.get_midpoint()),
            ("boundary_point(UR)", c.get_boundary_point(UR)),
            ("zenith", c.get_zenith()),
            ("z_index_ref", c.get_z_index_reference_point()),
        ):   # 질량 중심과 경계점 계열 (평평한 객체의 천정은 중심에 위치)
            marks.add(Dot(color=RED, radius=0.07).move_to(p))   # 중요 지점에 빨간 점을 놓습니다
            print(name, "=", p.round(2))   # 검증을 위해 좌표를 출력합니다
        self.add(marks)   # 마커를 씬에 추가합니다
        print("get_extremum_along_dim(key=1/-1) =", c.get_extremum_along_dim(dim=0, key=1), c.get_extremum_along_dim(dim=0, key=-1))   # 가장 오른쪽 / 가장 왼쪽 x
        print("reduce_across_dimension(max, 0) =", c.reduce_across_dimension(max, 0))   # x에 대해 max 축소
        print("get_merged_array('points') =", c.get_merged_array("points").shape)   # 가계도 정점 연결
        print("get_points_defining_boundary =", c.get_points_defining_boundary().shape)   # 윤곽선 샘플 점
        win.play(FadeIn(marks), run_time=0.5)   # 빨간 점들을 페이드 인합니다
        win.play(Wait(0.4))   # 0.4초 일시정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 반지름 1.4의 원 위에 다섯 개의 빨간 점이 놓입니다 — `get_center_of_mass` (정점 평균, 원의 중심에 위치), `get_midpoint` (경로 50% 지점, **원주**에 위치, 전자와 다름!), `get_boundary_point(UR)` (UR 방향으로 가장 먼 정점), `get_zenith` (평평한 객체는 z 두께가 없어 중심에 위치) 및 `get_z_index_reference_point` (정렬 기준점, 역시 중심). 콘솔은 네 가지 저수준 통계를 출력합니다: 가장 오른쪽/왼쪽 x, x에 대한 max 축소, `points` 배열의 가계도 연결 형태 (32, 3), 윤곽선 샘플 점 형태 (16, 3).

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-stats.mp4" controls width="560"></video>

> 참고:
>
> - `get_center_of_mass`는 **정점 평균**이고 `get_midpoint`는 **경로 중점**입니다; 원의 경우 하나는 중심에, 다른 하나는 원주에 있으므로 혼동하지 마세요.
> - `get_zenith` / `get_nadir`는 3D 객체에만 의미가 있습니다.
> - `get_extremum_along_dim` / `reduce_across_dimension`은 `get_top`과 같은 메서드의 기반입니다; 빈 객체에 대해 0 대신 `None`을 반환하므로 산술 연산 전에 빈 객체를 확인하세요.

---

관련: [위치 지정](02-Positioning.md) · [Updaters](08-Updaters.md)