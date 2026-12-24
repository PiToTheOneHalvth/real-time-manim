# 3D 유틸리티 함수 (three_d_utils)

`mobject/three_d/three_d_utils.py`는 `VMobject`의 시작/끝 모서리 좌표, 그레이디언트 시작/끝 지점, 그리고 임의의 앵커에서의 단위 법선을 추출하는 모듈 수준 유틸리티 함수 모음이에요. 모두 `from manim import ...`로 바로 임포트할 수 있어요.

이 함수들은 **단일 3D 면**(하나의 `VMobject`)에 대해서만 의미가 있어요. `Cube`나 `Sphere` 같은 `VGroup` 껍데기를 넘기면 결과가 퇴화하는데(모서리는 `ORIGIN`, 법선은 `UP`으로 대체돼요), 그러니 `cube[i]`처럼 하위 면을 먼저 꺼낸 뒤 질의해야 해요.

## 시작/끝 모서리와 그레이디언트 시작/끝 지점

```python
get_3d_vmob_start_corner(vmob: VMobject) -> Point3D
get_3d_vmob_end_corner(vmob: VMobject) -> Point3D
get_3d_vmob_gradient_start_and_end_points(vmob: VMobject) -> tuple[Point3D, Point3D]
get_3d_vmob_end_corner_index(vmob: VMobject) -> int
```

네 가지 모서리/끝점 질의 함수예요. 시작 모서리(`points` 인덱스는 항상 0)와 끝 모서리(인덱스 `((len(points)-1)//6)*3`)의 좌표, 그 인덱스 자체, 그리고 그레이디언트 시작/끝 지점(`set_stroke`/`set_fill` 그레이디언트용으로, 시작/끝 모서리와 같아요)을 제공해요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | 필수 | 질의할 3D 벡터 면 (단일 면이며 `VGroup` 껍데기가 아니에요) |

> **반환**: 좌표를 반환하는 함수들은 `Point3D`(`np.ndarray`)를 반환하고, `get_3d_vmob_end_corner_index`는 `int` 인덱스를 반환해요. `vmob`이 비어 있으면 모서리 함수들은 `ORIGIN`을 반환해요. `get_3d_vmob_start_corner_index(vmob) -> Literal[0]`도 있는데 항상 0을 반환해요 — 페이지 끝의 "시연하지 않는 항목"을 참고하세요.

#### 예제: 시작/끝 모서리와 법선 마커

반투명 큐브의 한 면을 가져와 시작 모서리(빨간 구)와 끝 모서리(노란 구)를 표시하고, 그레이디언트 끝점과 시작/끝 법선을 콘솔에 출력해요.

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CornersDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩해요
        self.play = win.play   # move_camera는 내부적으로 self.play를 호출하므로, 먼저 창에 연결해야 해요
        title = Text("04-corners", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정해요
        cube = Cube(side_length=2, fill_opacity=0.35, stroke_width=3)   # 반투명 큐브
        face = cube[0]   # 한 면을 꺼내요 (단일 VMobject이며, 이 함수들은 이에 대해서만 의미가 있어요)
        p0 = get_3d_vmob_start_corner(face)   # 시작 모서리 좌표 (인덱스는 항상 0)
        p1 = get_3d_vmob_end_corner(face)   # 끝 모서리 좌표
        g0, g1 = get_3d_vmob_gradient_start_and_end_points(face)   # 그레이디언트 시작/끝 지점 = 시작/끝 모서리
        n0 = get_3d_vmob_start_corner_unit_normal(face)   # 시작 모서리의 단위 법선
        n1 = get_3d_vmob_end_corner_unit_normal(face)   # 끝 모서리의 단위 법선
        print("start:", p0, " end idx:", get_3d_vmob_end_corner_index(face), "->", p1)   # 질의 결과를 콘솔에 출력해요
        print("gradient:", g0, g1)   # 그레이디언트 시작/끝 지점은 곧 시작/끝 모서리예요
        print("normals:", n0, n1)   # 시작/끝 모서리의 단위 법선
        d0 = Dot3D(p0, radius=0.09, color=RED)   # 빨간 구가 시작 모서리를 표시해요
        d1 = Dot3D(p1, radius=0.09, color=YELLOW)   # 노란 구가 끝 모서리를 표시해요
        a0 = Arrow3D(p0, p0 + 0.8 * n0, color=GREEN, thickness=0.05)   # 시작 모서리의 법선 화살표
        a1 = Arrow3D(p1, p1 + 0.8 * n1, color=GREEN, thickness=0.05)   # 끝 모서리의 법선 화살표
        tag = Text("corners(red/yellow) normals(green)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(cube, d0, d1, a0, a1)   #add the cube, corner markers and normal arrows
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 비스듬한 시점을 설정해요
        win.play(Wait(1.5))   # 마커를 볼 수 있도록 1.5초 멈춰요
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # 90° 궤도 회전을 애니메이션해요
        win.play(Wait(1.6))   # 1.6초 멈추고 마무리해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 반투명 큐브를 만들고 `cube[0]`으로 첫 번째 면(단일 `VMobject`)을 꺼내, 시작 모서리 `p0`, 끝 모서리 `p1`, 그레이디언트 시작/끝 지점, 시작/끝 단위 법선을 조회해 콘솔에 출력해요.

화면에서는 빨간 구가 시작 모서리를, 노란 구가 끝 모서리를 표시하고, 각 모서리에서 법선 방향으로 초록 화살표가 그려져요. 90° 궤도 회전을 하면 두 법선 화살표가 항상 면에 수직으로 바깥을 향하는 것을 볼 수 있는데, 이것이 "면 로컬 법선"의 직관적인 의미예요.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-corners.mp4" controls width="560"></video>

> 참고:
>
> - 콘솔 출력의 `end idx: 6` — 끝 모서리 인덱스는 `points` 배열을 기준으로 계산된 값(`((len-1)//6)*3`)이지 면/정점 번호가 아니므로, `faces[6]`처럼 사용하면 안 돼요.
> - 그레이디언트 시작/끝 지점이 반환하는 두 좌표는 정확히 시작/끝 모서리예요(`g0 == p0`). "시작→끝 방향을 따라 그레이디언트 셰이딩" 같은 인터페이스를 위해 준비된 편의용 진입점이에요.

## 단위 법선 질의

```python
get_3d_vmob_unit_normal(vmob: VMobject, point_index: int) -> Vector3D
get_3d_vmob_start_corner_unit_normal(vmob: VMobject) -> Vector3D
get_3d_vmob_end_corner_unit_normal(vmob: VMobject) -> Vector3D
```

앵커 인덱스로 임의의 위치에서 단위 법선을 조회해요. 시작/끝 래퍼 두 개는 각각 항상 0 / 끝 모서리 인덱스를 넘기는 것과 같아요. 법선은 해당 지점에서 면의 3D 셰이딩 법선에서 나오며, `vmob`이 비어 있으면 `UP`으로 대체돼요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | 필수 | 질의할 단일 3D 면 |
| `point_index` | `int` | 필수 (`get_3d_vmob_unit_normal`만 해당) | `points` 배열에서 앵커의 인덱스 |

> **반환**: `Vector3D` (단위 방향 벡터, `np.ndarray`).

#### 예제: 앵커 인덱스에 대한 `get_3d_vmob_unit_normal`

큐브 측면의 시작 / 중간 / 끝 앵커를 가져와 각 지점에서 면에 수직인 초록 법선 화살표를 그려요.

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FaceNormalsDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩해요
        self.play = win.play   # move_camera는 내부적으로 self.play를 호출하므로, 먼저 창에 연결해야 해요
        title = Text("04-face_normals", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정해요
        face = Cube(side_length=2)[1]   # 여러 앵커를 샘플링하기 위해 다른 면(측면)을 사용해요
        end_idx = get_3d_vmob_end_corner_index(face)   # points에서 끝 모서리의 인덱스
        idxs = [0, end_idx // 2, end_idx]   # 세 앵커: 시작 / 중간 / 끝
        arrows = VGroup()
        for i in idxs:   # 각 앵커에 법선 화살표를 그려요
            p = face.points[i]   # 앵커 좌표
            n = get_3d_vmob_unit_normal(face, i)   # 앵커 인덱스로 단위 법선을 조회해요
            arrows.add(Arrow3D(p, p + 0.7 * n, color=GREEN, thickness=0.05))
        tag = Text("normals at idx 0 / %d / %d" % (end_idx // 2, end_idx),   # 세 인덱스를 라벨에 넣어요
                   font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(face, arrows)   #add this face and three arrows (do not need the whole cube)
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 비스듬한 시점을 설정해요
        win.play(Wait(1.5))   # 세 법선 화살표를 볼 수 있도록 1.5초 멈춰요
        self.move_camera(theta=-120 * DEGREES, run_time=2.0)   # 90° 궤도 회전을 애니메이션해요
        win.play(Wait(1.6))   # 1.6초 멈추고 마무리해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 큐브 전체 없이 측면 하나만 가져와, `get_3d_vmob_end_corner_index`로 끝 모서리 인덱스를 계산한 뒤 시작 / 중간 / 끝 앵커를 잡고 각 지점의 단위 법선을 조회해 초록 화살표를 그리며, 세 인덱스를 라벨에 출력해요. 세 화살표는 모두 같은 평면에 수직이고 같은 방향을 향하는데, 옆으로 90° 궤도 회전을 하면 정말로 "면에 붙어" 함께 회전한다는 것을 확인할 수 있어요.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-face_normals.mp4" controls width="560"></video>

> 참고:
>
> - `face.points[i]`의 인덱스와 `get_3d_vmob_unit_normal`의 `point_index`는 같은 `points` 배열 인덱스예요. 범위를 벗어나거나 어중간한 인덱스(베지에 제어점)를 주면 기하학적으로 의미 없는 법선이 나올 수 있어요.
> - 평면인 한 면에서는 시작/중간/끝 법선이 거의 동일해요(평면의 법선은 일정해요). 법선이 변하는 모습을 보려면 곡면인 면이 필요해요.

시연하지 않는 항목:

- `get_3d_vmob_start_corner_index(vmob) -> Literal[0]` — 항상 `0`을 반환하고, 바꿀 매개변수도, 달라지는 프레임도 없어요. 콘솔에서도 그냥 0 하나라서 영상으로 만들 가치가 없어요.
- 이 함수 그룹은 순수 계산이에요(`VMobject`를 입력받아 `ndarray`를 반환해요). 프레임 속 빨간/노란 구와 초록 화살표는 반환값을 그린 결과일 뿐이고, 함수 자체는 렌더링에 전혀 관여하지 않아요.
- `Cube`나 `Sphere` 전체 같은 `VGroup` 껍데기에 직접 호출하면 결과가 퇴화해요. `VGroup`은 자체 `points`가 없어서 모서리는 `ORIGIN`, 법선은 `UP`으로 대체돼요 — 예제들처럼 `cube[i]`로 단일 면을 먼저 꺼내야 해요.

---

관련: [다면체](03-다면체-Polyhedron-계열과-볼록-껍질.md) · [곡면](02-3D-곡면-Surface-Sphere-Torus.md)