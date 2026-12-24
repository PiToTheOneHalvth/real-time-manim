# 다면체: Polyhedron 계열과 볼록 껍질

모든 다면체는 `Polyhedron`(`VGroup`)의 하위 클래스입니다. 내부적으로 `.faces`는 면 다각형이고, 추가로 정점이 `Dot3D`인 `.graph`가 있으며, 둘은 updater로 연결됩니다. `polyhedron.graph[v]`를 끌면 입체 전체가 그에 맞춰 변형됩니다.

이 페이지에서는 사용자 정의 다면체 `Polyhedron`, 네 가지 정다면체 `Tetrahedron` / `Octahedron` / `Icosahedron` / `Dodecahedron`, 자동 볼록 껍질 `ConvexHull3D`를 다룹니다.

## Polyhedron

```python
Polyhedron(vertex_coords: Point3DLike_Array, faces_list: list[list[int]], faces_config: dict[str, str | int | float | bool] = {}, graph_config: dict[str, Any] = {})
```

‘정점 좌표 표 + 면 인덱스 표’(OFF 파일의 발상)로 정의되는 볼록 다면체입니다. 각 면의 정점은 목록 순서대로 첫 번째에서 마지막까지 자동으로 닫힙니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vertex_coords` | `Point3DLike_Array` | required | 정점 좌표 목록이며, 인덱스가 정점 번호입니다 |
| `faces_list` | `list[list[int]]` | required | 각 면을 구성하는 정점 인덱스입니다 |
| `faces_config` | `dict` | `{}` | 면 `Polygon`의 구성 매개변수이며, 기본적으로 `{"fill_opacity": 0.5, "shade_in_3d": True}`가 주입됩니다 |
| `graph_config` | `dict` | `{}` | 정점 `Graph`의 구성 매개변수이며, 기본적으로 `{"vertex_type": Dot3D, "edge_config": {"stroke_opacity": 0}}`가 주입됩니다 |

> **반환**: 없음(인스턴스를 생성합니다). `.faces`(면들의 `VGroup`)와 `.graph`(`Graph`)에 직접 접근할 수 있으며, `.layout`과 `.edges`도 사용할 수 있습니다.

#### 예제: `Polyhedron` 변형

직접 작성한 5개 정점의 사각뿔(측면 4개 + 밑면 1개)입니다. 3번째 측면은 노란색, 꼭대기 정점은 빨간색으로 지정한 다음 `graph[4].animate`로 꼭대기를 끌면, updater가 입체 전체의 변형을 전달합니다.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolyhedronDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim scene을 "win"이라는 RTM 창에 바인딩합니다
        self.play = win.play   # 안전 연결: animate는 win.play가 직접 재생합니다 (move_camera 같은 scene 메서드만 실제로 self.play를 호출합니다)
        title = Text("03-polyhedron", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정합니다
        pyramid = Polyhedron(
            vertex_coords=[[1, 1, 0], [1, -1, 0], [-1, -1, 0], [-1, 1, 0], [0, 0, 2]],   # 밑면 정점 4개 + 꼭대기 정점 1개
            faces_list=[[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 1, 2, 3]],   # 측면 4개 + 밑면 1개
            faces_config={"fill_opacity": 0.6, "fill_color": BLUE},   # 면 config: 반투명 파란색
        )
        pyramid.shift(LEFT * 2)   # 변형할 공간을 남기기 위해 전체를 왼쪽으로 이동합니다
        pyramid.faces[2].set_color(YELLOW)   # 3번째 면(측면)의 색을 바꿉니다
        pyramid.graph[4].set_color(RED)   # 꼭대기 정점에 색을 지정합니다
        print("faces:", len(pyramid.faces), "vertices:", len(pyramid.graph))   # 콘솔에서 구조를 확인합니다
        tag = Text("faces[2] / graph[4]", font_size=24, color=GREY_B).next_to(pyramid, DOWN, buff=1.0)
        self.add(pyramid)
        self.add_fixed_in_frame_mobjects(tag)
        tag.move_to([0, -3.1, 0])
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 비스듬한 시점을 설정합니다
        win.play(Wait(1.5))   # 색이 지정된 면과 정점을 보기 위해 1.5초 일시정지합니다
        win.play(pyramid.graph[4].animate.shift(DOWN + RIGHT * 0.5), run_time=1.7)   # 꼭대기를 끕니다: updater가 입체 전체를 변형합니다
        win.play(Wait(1.6))   # 1.6초 일시정지하고 마칩니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 정점 표와 면 표로 반투명 파란색 사각뿔을 만든 뒤 변형할 공간을 남기기 위해 왼쪽으로 이동합니다. `faces[2]`는 노란색, `graph[4]`(꼭대기 정점)는 빨간색으로 지정하고 면/정점 개수를 출력해 구조를 확인합니다. 비스듬한 시점에서 1.5초 일시정지한 후 `graph[4].animate.shift(...)`가 꼭대기를 오른쪽 아래로 1.7초 동안 끕니다. 면들이 updater를 통해 정점을 따라가므로 사각뿔 전체가 실시간으로 기울어진 원뿔 모양으로 무너집니다.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-polyhedron.mp4" controls width="560"></video>

> 참고:
>
> - **2026-10-17 테스트 완료**: `graph[4].animate.shift(...)`와 같은 `.animate` 애니메이션은 `_AnimationBuilder`로 생성되며 `win.play(builder)`로 직접 재생됩니다. 이는 `self.play`를 다시 호출하지 **않습니다**. 첫 줄의 `self.play = win.play`는 안전 연결입니다(실제로 `self.play`를 호출하는 것은 이 예제에서 사용하지 않는 `move_camera` 같은 scene 메서드입니다).
> - `faces_list`의 인덱스는 `vertex_coords`의 순서를 가리킵니다. 잘못 지정하면 자기 교차하는 깨진 면이 생깁니다.
> - `fill_color`는 `faces_config`(`Polygon` 매개변수)를 통해 지정하며, Surface의 `set_color` 함정을 사용하지 않습니다.

## Tetrahedron / Octahedron / Icosahedron / Dodecahedron

```python
Tetrahedron(edge_length: float = 1, **kwargs)
Octahedron(edge_length: float = 1, **kwargs)
Icosahedron(edge_length: float = 1, **kwargs)
Dodecahedron(edge_length: float = 1, **kwargs)
```

네 가지 정다면체(면 4 / 8 / 20 / 12개)로, 모두 `Polyhedron` 프리셋입니다. 마찬가지로 `.graph` / `.faces` 접근과 정점 변형을 지원합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `edge_length` | `float` | `1` | 모서리 길이입니다 |
| `**kwargs` | `Any` | — | `Polyhedron`로 전달됩니다(`faces_config`, `graph_config`, …) |

#### 예제: 네 가지 정다면체

정사면체 / 팔면체 / 정이십면체 / 정십이면체를 한 줄로 배치하고, 팔면체의 정점 하나는 빨간색, 면 하나는 노란색으로 지정한 뒤 90° 회전시켜 네 가지 모양을 보여줍니다.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlatonicDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim scene을 "win"이라는 RTM 창에 바인딩합니다
        self.play = win.play   # move_camera가 내부적으로 self.play를 호출하므로 먼저 창에 연결합니다
        title = Text("03-platonic", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정합니다
        solids = VGroup(
            Tetrahedron(edge_length=1),      # 면 4개인 정사면체
            Octahedron(edge_length=1),       # 면 8개인 팔면체
            Icosahedron(edge_length=0.9),    # 면 20개인 정이십면체
            Dodecahedron(edge_length=0.7),   # 면 12개인 정십이면체
        ).arrange(RIGHT, buff=1.2)   # 한 줄로 왼쪽에서 오른쪽으로 배치합니다
        solids.to_edge(DOWN, buff=1.4)   # 제목 공간을 남기기 위해 조금 아래로 내립니다
        octa = solids[1]   # 속성 접근을 시연하기 위해 팔면체를 가져옵니다
        octa.graph[0].set_color(RED)   # 정점 하나에 색을 지정합니다(graph는 정점 Graph입니다)
        octa.faces[2].set_color(YELLOW)   # 면 하나에 색을 지정합니다(faces는 면 VGroup입니다)
        tag = Text("tetra / octa / icosa / dodeca", font_size=24, color=GREY_B).next_to(solids, DOWN, buff=1.0)
        self.add(solids)   #add the four solids to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # 비스듬한 시점을 설정합니다
        win.play(Wait(1.5))   # 네 가지 입체를 보기 위해 1.5초 일시정지합니다
        self.move_camera(theta=-120 * DEGREES, run_time=2.3)   # 90° 회전을 애니메이션합니다
        win.play(Wait(1.6))   # 1.6초 일시정지하고 마칩니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 네 가지 정다면체를 모서리 길이를 점점 줄이면서 프레임 아래쪽에 한 줄로 배치하고 하단 레이블을 추가합니다. 그다음 두 번째 입체(팔면체)를 가져와 구조 접근을 시연합니다. `graph[0]`은 빨간색, `faces[2]`는 노란색으로 지정합니다. 비스듬한 시점에서 1.5초 일시정지한 뒤 90° 회전하며, 정이십면체의 거의 구에 가까운 형태와 회전할 때 정십이면체의 큰 오각형 면의 명암 변화를 보여줍니다.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-platonic.mp4" controls width="560"></video>

> 참고: `edge_length`가 같을 때 네 입체는 시각적 크기 차이가 큽니다(정점 수가 다름). 그래서 예제에서는 균형을 맞추기 위해 값을 줄입니다. `graph`는 `Graph`, `faces`는 `VGroup`이며 정수 인덱스로 접근합니다. 정점은 기본적으로 `Dot3D`이고 모서리는 기본적으로 획이 없으므로(`stroke_opacity: 0`) 색 지정은 점과 면에만 나타납니다.

## ConvexHull3D

```python
ConvexHull3D(*points: Point3D, tolerance: float = 1e-5, **kwargs)
```

3D 점 집합이 주어지면 볼록 껍질을 `Polyhedron`으로 자동 계산합니다(정점 + 면 + 모서리를 모두 산출). ‘흩어진 점들이 둘러싸는 모양’을 시각화할 때 사용합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*points` | `Point3D` | required | 볼록 껍질에 참여하는 점들입니다(목록이 아닌 위치 인수) |
| `tolerance` | `float` | `1e-5` | quickhull 수치 허용 오차입니다 |
| `**kwargs` | `Any` | — | `Polyhedron`로 전달됩니다(`faces_config`, `graph_config`, …) |

#### 예제: `ConvexHull3D`로 볼록 껍질 계산

흩어진 점 6개(작은 빨간 구로 표시)를 반투명 초록색 볼록 껍질로 자동으로 감싸고, 90° 회전시켜 외피를 보여줍니다.

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HullDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim scene을 "win"이라는 RTM 창에 바인딩합니다
        self.play = win.play   # move_camera가 내부적으로 self.play를 호출하므로 먼저 창에 연결합니다
        title = Text("03-hull", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정합니다
        pts = [[1.9, 0.4, -1.5], [-0.9, 1.2, 0.6], [0.4, 0.4, -1.8],   # 3D 점 6개
               [-1.5, -0.8, -0.5], [0.8, -1.4, 0.9], [-0.2, 0.1, 2.0]]
        hull = ConvexHull3D(*pts, faces_config={"fill_opacity": 0.4, "fill_color": GREEN})   # 볼록 껍질을 다면체로 자동 계산합니다
        dots = VGroup(*[Dot3D(p, radius=0.08, color=RED) for p in pts])   # 원래 점들을 작은 빨간 구로 표시합니다
        tag = Text("ConvexHull3D(*points)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(hull, dots)   #add the hull and its points to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 비스듬한 시점을 설정합니다
        win.play(Wait(1.5))   # 볼록 껍질의 외피를 보기 위해 1.5초 일시정지합니다
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # 90° 회전을 애니메이션합니다
        win.play(Wait(1.6))   # 1.6초 일시정지하고 마칩니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 공간에 점 6개를 흩뿌리고 작은 빨간 구로 표시합니다. `ConvexHull3D(*pts)`는 이들을 모두 감싸는 볼록 껍질을 한 번에 계산합니다(반투명 초록색이며 내부의 빨간 점들이 보입니다). 하단 레이블도 추가합니다. 비스듬한 시점에서 1.5초 일시정지한 뒤 90° 회전하면, 옆에서 볼 때 볼록 껍질이 가장 바깥쪽 점들을 ‘감싸며’ 불룩하게 나온 모습을 볼 수 있고, 내부의 점들은 반투명 면 뒤에 가려집니다.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-hull.mp4" controls width="560"></video>

> 참고:
>
> - `ConvexHull3D`는 위치 인수를 받습니다(`ConvexHull3D(*pts)`). 단일 목록을 전달하지 마세요.
> - 점이 4개 미만이거나 모든 점이 같은 평면 위에 있으면 입체 볼록 껍질을 계산할 수 없어 퇴화합니다. 점 집합의 수치 상태가 불안정하지 않다면 `tolerance`는 기본값으로 두세요.

---

관련: [곡면](02-3D-곡면-Surface-Sphere-Torus.md) · [3D 유틸리티](04-3D-유틸리티-함수-three_d_utils.md)