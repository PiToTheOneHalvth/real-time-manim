# 벡터 및 기하 유틸리티 (1): space_ops

`utils/space_ops.py`는 벡터 회전, 각도, 정규화, 중심점, 복소수 교환 등을 위한 기하 유틸리티를 제공하며 모두 `from manim import ...`으로 사용할 수 있습니다. RTM은 manim 구현을 그대로 재사용하며 numpy 계산이 비트 단위로 동일합니다.

이 페이지의 세 가지 예제는 축을 중심으로 한 벡터 회전, 각도와 중심점, 그리고 정다각형 꼭짓점을 이용한 신발끈 공식을 보여줍니다. 모두 RTM에서 렌더링되었습니다. 나머지 함수들은 페이지 후반부의 빠른 표에 있습니다.

## 이름 함정 (먼저 읽으세요)

소스에는 다른 Manim 포크/튜토리얼에서 흔히 볼 수 있는 다음 이름들이 **없습니다** — 직접 호출하지 마세요:

| 튜토리얼에 나올 수 있음 | 이 버전(0.21.0)의 올바른 형태 |
| --- | --- |
| `rotation_between_vectors(v1, v2)` | 직접 조합하세요: `rotation_matrix(angle_between_vectors(v1, v2), np.cross(v1, v2))` |
| `angle_between(v1, v2)` | **`angle_between_vectors(v1, v2)`** |
| `get_unit_vector(v)` | `normalize(v)` (`space_ops.normalize`); `Line.get_unit_vector()`는 2D `Line` 메서드입니다 |
| `complex_to_vec3(z)` | **`complex_to_R3(z)`** |

## `rotate_vector` — 축을 중심으로 벡터 회전

```python
rotate_vector(vector: Vector3DLike, angle: float, axis: Vector3DLike = OUT) -> Vector3D
```

`angle` 라디안만큼 `axis` 축을 중심으로 벡터를 회전시켜 새 벡터를 반환합니다(원본은 변경되지 않음). "각도로 새 위치 계산"에 가장 흔히 사용되는 도구입니다. 예: `rotate_vector(RIGHT, TAU/8)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | 필수 | 회전할 벡터 (2D는 자동으로 z=0 패딩; 3차원 초과 시 `ValueError` 발생) |
| `angle` | `float` | 필수 | 회전 각도 (라디안, 반시계 방향 양수) |
| `axis` | `Vector3DLike` | `OUT` | 회전 축 |

> **반환값**: `Vector3D` (`np.ndarray`).

#### 예제: 같은 벡터를 45°와 90° 회전

`RIGHT`에서 시작하는 회색 화살표가 그려집니다. `rotate_vector(RIGHT, PI / 4)`는 노란색 45° 화살표를, `rotate_vector(RIGHT, PI / 2)`는 녹색 90° 화살표를 제공합니다(정확히 `UP`에 도달). 두 개의 호가 회전 각도를 표시합니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        title = Text("04-rotate_vector", font_size=34, color=YELLOW).to_edge(UP)   #page title
        win.play(Write(title), run_time=1.0)   #write out the title

        o = Dot(ORIGIN, radius=0.06, color=WHITE)   #coordinate origin
        v0 = Vector(2.4 * RIGHT, color=GREY_B)   #base vector: RIGHT itself
        l0 = Text("RIGHT", font_size=18, color=GREY_B).next_to(v0.get_end(), DOWN, buff=0.2)
        win.play(FadeIn(o), Create(v0), FadeIn(l0), run_time=1.3)   #draw the base arrow first

        v45 = Vector(2.4 * rotate_vector(RIGHT, PI / 4), color=YELLOW)   #rotate 45° CCW about the default axis OUT
        a45 = Arc(radius=1.2, start_angle=0, angle=PI / 4, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=5)   #arc from 0 → 45°
        l45 = Text("rotate(PI/4)", font_size=17, color=YELLOW).next_to(v45.get_end(), UR, buff=0.25)   #45° label (placed outside the arc)
        win.play(Create(a45), Create(v45), FadeIn(l45), run_time=1.3)   #the result of rotating 45°

        v90 = Vector(2.4 * rotate_vector(RIGHT, PI / 2), color=GREEN)   #rotate 90°: RIGHT becomes exactly UP
        a90 = Arc(radius=1.7, start_angle=0, angle=PI / 2, arc_center=ORIGIN,
                  color=GREEN, stroke_width=4)   #arc from 0 → 90° (a bigger sweep)
        l90 = Text("rotate(PI/2)", font_size=17, color=GREEN).next_to(v90.get_end(), UP, buff=0.2)   #90° label
        win.play(Create(a90), Create(v90), FadeIn(l90), run_time=1.3)   #the result of rotating 90°
        note = Text("rotate_vector(v, angle, axis=OUT) returns a new vector",
                    font_size=18, color=YELLOW).to_edge(DOWN)   #bottom note: the original vector is unchanged
        win.play(FadeIn(note), run_time=0.8)   #note fades in
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #close the RTM window
```

이 코드가 하는 일: 회색 `RIGHT` 화살표는 회전되지 않은 벡터, 노란색은 45° 결과, 녹색은 90° 결과입니다(`RIGHT`를 90° 회전하면 정확히 `UP`이 되어 위를 향함). 두 호는 반지름이 달라 겹치지 않아, `angle`이 화면 법선 `OUT` 축을 기준으로 반시계 방향으로 측정됨을 명확히 보여줍니다. 회전 후 원래의 `RIGHT`는 그대로이며 — 함수는 **새** 벡터를 반환합니다.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-rotate.mp4" controls width="560"></video>

> 참고:
>
> - `angle`은 **라디안**이며 도(degree)가 아닙니다 (`45°`는 `PI / 4` 또는 `45 * DEGREES`).
> - "임의의 축"을 중심으로 회전하려면 세 번째 인자 `axis`를 전달하세요. 3D에서는 대부분 `X_AXIS` / `Y_AXIS`를 사용합니다.
> - 행렬 형태를 원하면 `rotation_matrix(angle, axis)`를 사용하세요.

## 각도, 극각, 중심: `angle_between_vectors` / `angle_of_vector` / `center_of_mass` / `midpoint`

| 시그니처 | 의미 |
| --- | --- |
| `angle_between_vectors(v1: np.ndarray, v2: np.ndarray) -> float` | 두 벡터 사이의 각도, **항상 `[0, π]` 범위** (arctan2 반각 공식, 수치적으로 안정) |
| `angle_of_vector(vector) -> float` | xy 평면에 투영된 벡터의 극각 (`atan2`, `(-π, π]`); `(2, n)` 점 집합도 받아 점별 각도 배열 반환 |
| `center_of_mass(points: PointNDLike_Array) -> PointND` | 점들의 산술 평균 (동일 가중치 중심점) |
| `midpoint(point1, point2)` | 두 점의 중점 (`center_of_mass([p1, p2])`의 문법적 설탕) |

#### 예제: 두 벡터 사이의 각도와 불규칙 사각형의 중심점

오른쪽에 빨간색과 파란색 벡터 두 개가 그려지고, `angle_between_vectors`가 그 사이의 각도를 측정하여 호로 표시합니다(값이 옆에 표시됨). 왼쪽 아래에는 네 점이 순서대로 연결되어 불규칙 사각형을 이루고, `center_of_mass`가 금색 중심점을, 아래쪽 변의 `midpoint`가 녹색 중점을 표시합니다.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AngleCentroidDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        title = Text("04-angle_centroid", font_size=34, color=YELLOW).to_edge(UP)   #page title
        win.play(Write(title), run_time=1.0)   #write out the title

        a = Vector([2.6, 0.9, 0], color=RED)   #vector 1
        b = Vector([1.1, 2.4, 0], color=BLUE)   #vector 2
        la = Text("v1", font_size=18, color=RED).next_to(a.get_end(), RIGHT, buff=0.15)
        lb = Text("v2", font_size=18, color=BLUE).next_to(b.get_end(), UP, buff=0.15)
        ang = angle_between_vectors(a.get_end(), b.get_end())   #angle between the two vectors, always in [0, PI]
        aa, ab = angle_of_vector(a.get_end()), angle_of_vector(b.get_end())   #their polar angles, used to place the arc
        arc = Arc(radius=1.15, start_angle=aa, angle=ab - aa, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=6)   #arc between the two arrows
        lt = Text("%.3f rad" % ang, font_size=17, color=YELLOW).move_to([2.35, 1.55, 0])   #angle value
        win.play(Create(a), FadeIn(la), run_time=1.0)   #draw v1 first
        win.play(Create(b), FadeIn(lb), run_time=1.0)   #then draw v2
        win.play(Create(arc), FadeIn(lt), run_time=1.0)   #measure the angle

        pts = [np.array([-3.1, -1.0, 0]), np.array([-1.2, -2.0, 0]),   #four lower-left points (an irregular quadrilateral)
               np.array([-0.7, 0.5, 0]), np.array([-2.9, 1.3, 0])]
        quad = Polygon(*pts, color=GREY_B, stroke_width=3)   #join the points in order into a quadrilateral
        pdots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   #four vertices
        com = center_of_mass(pts)   #centroid = arithmetic mean of the points
        star = Dot(com, radius=0.12, color=GOLD)   #centroid dot
        lc = Text("center_of_mass", font_size=16, color=GOLD).next_to(quad, LEFT, buff=0.3)
        mid = midpoint(pts[0], pts[1])   #midpoint of the bottom edge
        mdot = Dot(mid, radius=0.09, color=GREEN)
        lm = Text("midpoint", font_size=15, color=GREEN).next_to(mdot, DOWN, buff=0.5)
        win.play(Create(quad), FadeIn(pdots), run_time=1.3)   #the irregular quadrilateral
        win.play(FadeIn(star), FadeIn(lc), run_time=0.9)   #centroid marker
        win.play(FadeIn(mdot), FadeIn(lm), run_time=0.9)   #midpoint marker
        note = Text("angle_between_vectors -> [0, PI]", font_size=18, color=YELLOW).to_edge(DOWN)
        win.play(FadeIn(note), run_time=0.8)   #bottom note fades in
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #close the RTM window
```

이 코드가 하는 일: 오른쪽의 두 벡터가 그려진 후, `angle_between_vectors`가 라디안 값(화면에 `0.808 rad`, 레이블은 벡터 사이의 틈으로 옮겨져 더 이상 호나 `v1` 벡터, 레이블을 덮지 않음)을 제공하고, 호의 시작과 끝 각도는 `angle_of_vector`를 사용해 각 벡터의 극각을 측정하여 배치합니다 — 각도는 최대 `[0, π]`이므로 순서는 중요하지 않습니다. 왼쪽 아래의 네 빨간 점들은 불규칙 사각형으로 연결되고, 금색 `center_of_mass`는 "무게 중심"(네 점의 산술 평균, 레이블은 사각형 왼쪽 틈)에 위치하며, 녹색 `midpoint`는 아래쪽 변의 정확히 중앙(레이블은 도형 바깥, 아래로 이동)에 위치합니다 — 중심점은 불규칙한 도형에도 적용됩니다.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-angle_centroid.mp4" controls width="560"></video>

> 참고:
>
> - 이 함수들은 모두 **numpy 배열**을 받습니다 — `Vector` 같은 mobject의 경우 먼저 `.get_end()`를 호출하여 좌표를 얻으세요.
> - `angle_of_vector`는 xy 평면만 고려합니다 (z 성분은 무시됨). 3D 각도는 항상 `angle_between_vectors`를 사용하세요.

## 다각형: `regular_vertices` / `shoelace` / `shoelace_direction`

| 시그니처 | 의미 |
| --- | --- |
| `regular_vertices(n: int, *, radius: float = 1, start_angle: float \| None = None) -> tuple` | 반지름 `radius`의 원 위에 균등하게 간격을 둔 `n`개의 꼭짓점 생성, `(꼭짓점 배열, 시작 각도)` 반환; `start_angle=None`일 때, 짝수 `n`은 0에서, 홀수 `n`은 90°에서 시작 |
| `shoelace(x_y) -> float` | **부호 있는** 면적에 대한 신발끈 공식; `np.array`를 입력해야 하며, 구현은 `np.trapezoid(y, x)` — **닫는 모서리를 자동으로 추가하지 않으므로**, 닫힌 다각형의 경우 첫 점을 직접 끝에 추가하세요 |
| `shoelace_direction(x_y) -> str` | 감긴 방향이 `"CW"`인지 `"CCW"`인지 (업스트림 관례: 양수 면적 → `"CW"`) |

#### 예제: 정오각형의 면적과 시계 방향 정사각형

왼쪽에서는 `regular_vertices(5, radius=1.4, start_angle=PI / 2)`로 오각형 꼭짓점을 얻어 연결합니다. 수동으로 루프를 닫은 후, `shoelace`가 부호 있는 면적(화면에 `-4.660` 표시)을 제공하고 `shoelace_direction`은 `CCW`를 제공합니다. 오른쪽에서는 정사각형을 시계 방향으로 "왼쪽 아래 → 왼쪽 위 → 오른쪽 위 → 오른쪽 아래" 순서로 배치하여 같은 방식으로 `4.0`과 `CW`를 얻습니다 — 꼭짓점 순서를 뒤집으면 면적의 부호도 함께 뒤집힙니다.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        title = Text("04-shoelace_regular_vertices", font_size=34, color=YELLOW).to_edge(UP)   #page title
        win.play(Write(title), run_time=1.0)   #write out the title

        verts, sa = regular_vertices(5, radius=1.4, start_angle=PI / 2)   #vertices of a radius-1.4 regular pentagon + start angle
        poly = Polygon(*verts, color=PURPLE, fill_opacity=0.3, stroke_width=5).shift([-2.3, -0.4, 0])   #left half: regular pentagon
        vdots = VGroup(*[Dot(v + np.array([-2.3, -0.4, 0]), radius=0.08, color=GOLD)
                         for v in verts])   #dots on the five vertices
        lv = Text("regular_vertices(n=5, radius=1.4)", font_size=15, color=GREY_B)
        lv.move_to([-2.3, 2.4, 0])   #left figure title
        area = shoelace(np.array(list(verts) + [verts[0]]))   #shoelace formula: signed area (feed np.array, append the first point to close)
        dire = shoelace_direction(np.array(verts))   #winding direction: "CW" or "CCW"
        la = Text("shoelace = %.3f" % area, font_size=16, color=PURPLE).move_to([-2.3, -2.35, 0])   #area value
        ld = Text("shoelace_direction = " + dire, font_size=16, color=YELLOW).move_to([-2.3, -2.8, 0])   #direction
        win.play(FadeIn(lv), Create(poly), FadeIn(vdots), run_time=1.6)   #the whole pentagon appears
        win.play(FadeIn(la), FadeIn(ld), run_time=1.0)   #the area and direction lines

        sq = [np.array([1.0, -1.0, 0]), np.array([1.0, 1.0, 0]),   #right half: a clockwise-ordered square
              np.array([3.0, 1.0, 0]), np.array([3.0, -1.0, 0])]   #(lower-left → upper-left → upper-right → lower-right)
        sqp = Polygon(*sq, color=TEAL, fill_opacity=0.3, stroke_width=5)
        sqdots = VGroup(*[Dot(p, radius=0.08, color=GREEN) for p in sq])
        ls = Text("clockwise order (4 pts)", font_size=15, color=GREY_B).move_to([2.0, 2.4, 0])   #right figure title
        sarea = shoelace(np.array(sq + [sq[0]]))   #clockwise order + closed first point → signed area is positive
        sdir = shoelace_direction(np.array(sq))
        lsa = Text("shoelace = %.1f" % sarea, font_size=16, color=TEAL).move_to([2.0, -2.35, 0])
        lsd = Text("shoelace_direction = " + sdir, font_size=16, color=YELLOW).move_to([2.0, -2.8, 0])
        win.play(Create(sqp), FadeIn(sqdots), FadeIn(ls), run_time=1.3)   #the clockwise square
        win.play(FadeIn(lsa), FadeIn(lsd), run_time=1.0)   #its area and direction
        note = Text("shoelace(np.array) + close the loop", font_size=18, color=YELLOW).to_edge(DOWN, buff=0.35)   #bottom note: must be closed, must be np.array
        win.play(FadeIn(note), run_time=0.8)   #bottom note: must be closed, must be np.array
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #close the RTM window
```

이 코드가 하는 일: 왼쪽에서 `regular_vertices`가 오각형의 다섯 꼭짓점을 생성합니다. 이를 연결한 후 첫 점을 다시 추가하면 `shoelace`가 전체 면적(`-4.660`, 정확히 `½·n·r²·sin(2π/n)`의 음수)을 계산합니다. 오른쪽의 정사각형은 의도적으로 꼭짓점을 시계 방향으로 배치하여 면적이 양의 `4.0`이 되고 `shoelace_direction`이 `CW`로 표시됩니다. 두 예제를 종합하면: 면적의 **절댓값**은 다각형의 크기이고, **부호**는 감긴 방향에 의해 결정됩니다. 두 열의 면적/방향 줄은 아래쪽의 공통 기준선에 맞춰 정렬되고 하단 메모도 안전한 여백 안에 들어가 있어, 두 `shoelace_direction` 줄과 메모가 더 이상 겹치지 않습니다.

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-polygon.mp4" controls width="560"></video>

> 참고: 예제에서 두 가지 함정을 모두 밟았습니다.
>
> - `shoelace`에 일반 Python `list`를 전달하면 `TypeError`가 발생하며(`np.array`여야 함), **자동으로 닫지 않습니다** (첫 점을 수동으로 끝에 추가해야 하며, 그렇지 않으면 마지막 모서리의 기여가 누락됩니다).
> - `shoelace_direction`은 부호만 보므로 닫는 점을 전달해도 상관없습니다.

## 기타 `space_ops` 함수 (빠른 표)

회전 행렬, Z축 정렬, 복소수 교환 및 저빈도 도구를 포함합니다 (매개변수와 기본값은 시그니처와 설명에 포함됨):

| 시그니처 | 의미 |
| --- | --- |
| `rotation_matrix(angle: float, axis: Vector3DLike, homogeneous: bool = False) -> np.ndarray` | 임의 축에 대한 3×3 회전 행렬 (scipy `Rotation.from_rotvec` 사용); `homogeneous=True`는 4×4 동차 형태 반환, `axis`는 먼저 정규화됨 |
| `z_to_vector(vector: np.ndarray) -> np.ndarray` | `M @ [0,0,1] = normalize(vector)`를 만족하는 SO(3) 행렬 `M` 반환; "Z-기본" 면/원/원뿔을 어디든 배치, `Cube.generate_points` 내부에서 6개 면 배치에 사용 |
| `normalize(vect, fall_back: np.ndarray \| None = None) -> np.ndarray` | 단위 벡터로 정규화; 영벡터의 경우 `fall_back` 반환 (기본값은 모두 0) |
| `compass_directions(n: int = 4, start_vect: np.ndarray = RIGHT) -> np.ndarray` | `start_vect`를 `TAU/n`만큼 회전시켜 `n`개의 균등 간격 방향 생성 (기본 4 = 위, 오른쪽, 아래, 왼쪽) |
| `complex_to_R3(complex_num: complex) -> np.ndarray` | 복소수 → 3D 점: `complex_to_R3(1+1j)` → `[1, 1, 0]` |
| `R3_to_complex(point: Sequence[float]) -> np.ndarray` | 3D 점 → 복소수 (처음 두 성분만 사용) |
| `complex_func_to_R3_func(complex_func) -> Callable` | 복소 함수를 3D 함수로 감싸 `ParametricFunction`/`Surface`에 직접 공급 가능 (`e^z`, `z²` 플로팅에 유용) |
| `norm_squared(v) -> float` | 벡터 길이의 제곱 (제곱근 없음) |
| `cross(v1, v2) -> Vector3D` | 3D 외적 (직접 구현된 `np.cross`) |
| `rotation_about_z(angle) -> np.ndarray` | Z축에 대한 3×3 회전 행렬 |
| `rotation_matrix_transpose(angle, axis) -> np.ndarray` | 회전 행렬의 전치 (역회전) |
| `rotation_matrix_from_quaternion(quat) -> np.ndarray` | 쿼터니언 → 회전 행렬 |
| `rotation_matrix_transpose_from_quaternion(quat) -> list[np.ndarray]` | 쿼터니언 → 전치 회전 행렬 |
| `normalize_along_axis(array, axis) -> np.ndarray` | 주어진 축을 따라 제자리 정규화 |
| `quaternion_mult(*quats)` | 쿼터니언의 해밀턴 곱; 인자 없으면 항등 `[1,0,0,0]` 반환 |
| `quaternion_from_angle_axis(angle, axis, axis_normalized=False)` | 각도 + 축 → 쿼터니언 |
| `angle_axis_from_quaternion(quaternion)` | 쿼터니언 → `(각도, 축)` |
| `quaternion_conjugate(quaternion)` | 쿼터니언 켤레 (허수부 부정) |
| `get_unit_normal(v1, v2, tol=1e-6) -> Vector3D` | 두 벡터가 이루는 평면의 단위 법선; 축퇴 시 `DOWN` |
| `line_intersection(line1, line2) -> np.ndarray` | 두 **xy 평면** 직선의 교점 (각각 두 점으로 정의); 평행하거나 z 성분이 있으면 오류 발생 |
| `find_intersection(p0s, v0s, p1s, v1s, threshold=1e-5) -> list[Point3D]` | 두 공간 직선(또는 반직선)의 최근접점; 배치 배열 지원 |
| `perpendicular_bisector(line, norm_vector=OUT) -> Sequence[np.ndarray]` | 두 점으로 된 직선의 수직 이등분선의 두 끝점 (법선 지정 가능) |
| `cartesian_to_spherical(vec) -> np.ndarray` | `[x,y,z]` → `[r, theta, phi]` (`theta` 방위각, `phi` 극각) |
| `spherical_to_cartesian(spherical) -> np.ndarray` | `[r, theta, phi]` → `[x,y,z]` |
| `get_winding_number(points) -> float` | 원점에 대한 다각형의 감김수 (1 = 원점 포함) |
| `cross2d(a, b)` | 2D 외적/행렬식; `(n,2)` 배치 지원 |
| `thick_diagonal(dim, thickness=2) -> MatrixMN` | 대각선 근처에 1이 있는 띠 모양 0/1 행렬 생성 |
| `earclip_triangulation(verts, ring_ends) -> list` | 구멍이 있는 다각형을 위한 귀 자르기 삼각분할 인덱스 (내부 알고리즘, 채우기/메시용) |

시연되지 않음: `rotation_matrix` / `rotation_about_z` / `z_to_vector` / 쿼터니언 계열 / `normalize` / `norm_squared` / `cross` / `cross2d` 및 기타 순수 numpy 행렬 함수들 — 출력이 숫자나 배열이며, 회전 예제와 삼각표와 비트 단위로 일치하며 독립적인 시각적 표현이 없습니다.

`line_intersection` / `find_intersection` / `perpendicular_bisector` — "두 직선, 한 교점"과 시각적으로 동일하며 값은 좌표에서 직접 읽습니다.

`complex_to_R3` / `R3_to_complex` / `complex_func_to_R3_func` / `cartesian_to_spherical` / `spherical_to_cartesian` — 좌표계 상호 변환; "점이 그대로 유지된다"는 것과 시각적으로 동등합니다.

`quaternion_*` / `earclip_triangulation` / `thick_diagonal` — 내부 알고리즘 또는 저빈도 도구로 독립적인 시각적 의미가 없습니다.

---

관련: [경로 및 시퀀스 유틸리티](04b-변환-경로-및-시퀀스-유틸리티-paths-simple_functions-iterables.md) | [방향 및 상수](03-방향과-수학-상수.md)