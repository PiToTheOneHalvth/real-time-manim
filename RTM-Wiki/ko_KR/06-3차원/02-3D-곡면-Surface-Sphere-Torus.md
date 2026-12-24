# 3D 곡면: Surface, Sphere, Torus

`Surface`는 매개변수 곡면의 일반적인 진입점입니다. `Sphere` / `Torus` (및 [Cone / Cylinder](01b-기본-3D-객체-2-선분-화살표-회전체.md))는 모두 그 하위 클래스입니다. 이 페이지의 모든 `Surface` 하위 클래스를 다시 색칠하려면 **생성 후 `.set_color(...)`를 호출**해야 합니다 — 생성자의 `color=` 매개변수는 상위 단계에서 삼켜져 효과가 없습니다(각 섹션의 참고를 보세요).

## Surface

```python
Surface(func: Callable[[float, float], np.ndarray], u_range: tuple[float, float] = (0, 1), v_range: tuple[float, float] = (0, 1), resolution: int | Sequence[int] = 32, surface_piece_config: dict = {}, fill_color: ParsableManimColor = BLUE_D, fill_opacity: float = 1.0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = [BLUE_D, BLUE_E], stroke_color: ParsableManimColor = LIGHT_GREY, stroke_width: float = 0.5, should_make_jagged: bool = False, pre_function_handle_to_anchor_scale_factor: float = 0.00001, **kwargs)
```

`func(u, v) -> (x, y, z)`로 곡면을 정의합니다. `resolution`개의 체커보드 셀로 잘립니다. 축과 함께 사용할 때는 보통 `lambda u, v: axes.c2p(...)`라고 작성합니다.

색칠에 자주 사용되는 메서드 두 가지가 있습니다: `set_fill_by_checkerboard(*colors, opacity=None)`은 `(u_index + v_index) % n`로 색상을 순환시키고, `set_fill_by_value`는 좌표 값에 따라 그라데이션을 적용합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `func` | `Callable[[float,float], np.ndarray]` | 필수 | 3D 좌표를 반환하는 매개변수 방정식 |
| `u_range` | `tuple[float,float]` | `(0, 1)` | u 구간 |
| `v_range` | `tuple[float,float]` | `(0, 1)` | v 구간 |
| `resolution` | `int \| Sequence[int]` | `32` | 정수는 u와 v를 모두 설정합니다. `(u_res, v_res)`를 전달하면 각각 설정합니다. **크게 설정하는 것은 권장하지 않습니다** — 면 개수가 `u_res × v_res`로 증가하고 렌더링 시간도 늘어납니다 |
| `surface_piece_config` | `dict` | `{}` | 각 면에 대한 추가 설정 |
| `fill_color` | `ParsableManimColor` | `BLUE_D` | 면 채우기 색상 (`checkerboard_colors`에 의해 덮어쓰입니다. 사용하려면 먼저 체커보드를 끄세요) |
| `fill_opacity` | `float` | `1.0` | 불투명도 |
| `checkerboard_colors` | `Iterable[...] \| False` | `[BLUE_D, BLUE_E]` | 교대로 나타나는 체커보드 색상; 체커보드를 비활성화하려면 `False`를 전달하세요 |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | 각 면의 획 색상 |
| `stroke_width` | `float` | `0.5` | 획 두께 |
| `should_make_jagged` | `bool` | `False` | 베지어 앵커를 매끄러운 곡선에서 폴리라인(들쭉날쭉한 모양)으로 전환합니다 |
| `pre_function_handle_to_anchor_scale_factor` | `float` | `0.00001` | 샘플-앵커 배율 인자 (그대로 두세요) |
| `**kwargs` | `Any` | — | `VGroup`으로 전달됩니다. `color=`는 여기서 삼켜집니다(참고 참조) |

#### 예제: `Surface` 변형

나선형 경사로 매개변수 곡면, 기본적으로 파란색 체커보드; 중간에 `set_fill_by_checkerboard`로 녹색/노란색 구성으로 제자리에서 다시 색칠한 후 90° 궤도 회전합니다.

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩합니다
        self.play = win.play   # move_camera가 내부적으로 self.play를 호출하므로 먼저 창에 연결합니다
        title = Text("02-surface", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정합니다
        surf = Surface(lambda u, v: [v * np.cos(u), v * np.sin(u), u * 0.5],   # 나선형 경사로의 매개변수 방정식
                       u_range=(0, TAU), v_range=(0.3, 1.8),   # u는 한 바퀴 회전, v는 내부/외부 반지름 범위
                       resolution=(16, 8))   # 낮은 해상도: 렌더링 시간을 줄이면서 면이 읽기 쉽게 유지됩니다
        self.add(surf)   # 곡면을 씬에 추가합니다
        self.set_camera_orientation(phi=60 * DEGREES, theta=-60 * DEGREES)   # 비스듬한 시점을 설정합니다
        win.play(Wait(1.5))   # 기본 파란색 체커보드를 보기 위해 1.5초 대기
        surf.set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)   # 메서드: 체커보드를 제자리에서 다시 색칠
        win.play(Wait(1.2))   # 새 색상을 보기 위해 1.2초 대기
        self.move_camera(theta=-150 * DEGREES, run_time=2.0)   # 90° 궤도 회전 애니메이션
        win.play(Wait(1.6))   # 1.6초 대기 후 종료
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `lambda u, v`로 나선형 경사로를 정의합니다 — `u`는 방위각을 설정하며 한 바퀴 돌면서 높이는 `u * 0.5`로 상승하고, `v`는 "살" 길이를 내부 반지름 0.3에서 외부 반지름 1.8까지 설정합니다. `resolution=(16, 8)`로 저해상도 셀로 잘라서 셀이 명확하게 읽히고 렌더링이 빠르게 유지됩니다.

기본 파란색 체커보드를 보여주기 위해 1.5초 대기한 후, `set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)`로 녹색/노란색 교대 구성으로 제자리에서 다시 색칠하여 1.2초 유지하고, 마지막으로 90° 궤도 회전하여 경사로의 3D 모양을 보여줍니다.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-surface.mp4" controls width="560"></video>

> 참고:
>
> - `resolution`은 렌더링 시간의 첫 번째 조절 레버입니다: 면 개수 = `u_res × v_res`, 각 셀은 독립적인 다각형입니다. `(16, 8)` (128개 셀)의 설명용 곡면은 구조를 읽기에 충분합니다. 기본값 `32` (1024개 셀)는 눈에 띄게 느립니다.
> - `Surface(..., color=...)`에 의존하여 다시 색칠하지 **마세요**: `Mobject.__init__`이 `color=`를 먼저 적용하고 체커보드 면이 나중에 생성되므로 색상이 덮어써집니다(업스트림 동작, 두 엔진 모두 동일). `set_fill_by_checkerboard(...)` 또는 `.set_fill(...)`로 다시 색칠하세요.

### set_fill_by_value 매개변수

좌표 값에 따라 곡면을 색칠합니다(그라데이션). 예제에서는 시연되지 않았습니다(데이터 좌표로 역변환하려면 `ThreeDAxes`가 필요합니다 — 고급 사용법):

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `axes` | `ThreeDAxes` | 필수 | 점 좌표를 데이터 좌표로 다시 매핑하는 데 사용됩니다 |
| `colorscale` | `Iterable[color] \| Iterable[(color, pivot value)] \| None` | `None` | 색 구성표; 튜플 형식을 사용하면 피벗을 사용자 정의할 수 있습니다 |
| `axis` | `int` | `2` | 곡면을 색칠할 축의 값: 0=x, 1=y, 2=z |
| `colors` | (`**kwargs` 별칭) | - | `colorscale`과 동일합니다. 둘 중 하나만 전달할 수 있습니다 |

## Sphere

```python
Sphere(center: Point3DLike = ORIGIN, radius: float = 1, resolution: int | Sequence[int] | None = None, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, PI), **kwargs)
```

표준 구. `u_range` (방위각) / `v_range` (극각)를 변경하여 구면 캡, 반구 등을 잘라낼 수 있습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `center` | `Point3DLike` | `ORIGIN` | 중심 |
| `radius` | `float` | `1` | 반지름 |
| `resolution` | `int \| Sequence[int] \| None` | `None` → cairo `(24, 12)` | 샘플 해상도; `Surface`와 동일하게 **크게 설정하는 것은 권장하지 않습니다** |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | 방위각 범위 |
| `v_range` | `tuple[float,float]` | `(0, PI)` | 극각 범위 (0 = 북극 방향); `v_range=(0, PI/2)`는 위쪽 반구를 잘라냅니다 |
| `**kwargs` | `Any` | — | `Surface`로 전달됩니다. `color=`는 효과가 없으며 `.set_color(...)`로 다시 색칠하세요 (`Dot3D`가 내부적으로 정확히 이렇게 합니다) |

#### 예제: `Sphere` 변형

완전한 구 vs `v_range=(0, PI/2)`로 잘라낸 위쪽 반구(구면 캡), 90° 궤도 회전하여 잘린 경계를 보여줍니다.

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SphereDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩합니다
        self.play = win.play   # move_camera가 내부적으로 self.play를 호출하므로 먼저 창에 연결합니다
        title = Text("02-sphere", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정합니다
        full = Sphere(radius=1, resolution=(24, 12))   # 완전한 구: u는 한 바퀴, v는 북극에서 남극까지
        full.shift(LEFT * 2.5)   # 왼쪽에 배치합니다
        half = Sphere(radius=1, resolution=(24, 12), v_range=(0, PI / 2))   # v_range가 위쪽 반구를 잘라냅니다
        half.set_color(RED)   # 다시 색칠: Surface 하위 클래스의 "color=" 매개변수는 효과가 없습니다. 생성 후 set_color를 호출하세요
        half.shift(RIGHT * 2.5)   # 오른쪽에 배치합니다
        tag1 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI/2)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two spheres to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 비스듬한 시점을 설정합니다
        win.play(Wait(1.5))   # 구면 캡 모양을 보기 위해 1.5초 대기
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # 90° 궤도 회전 애니메이션
        win.play(Wait(1.6))   # 1.6초 대기 후 종료
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 왼쪽에는 완전한 구(`v_range` 기본값 `(0, PI)`, 북극에서 남극까지 한 번에 훑음); 오른쪽은 `v_range`를 `(0, PI/2)`로 좁혀서 극각이 적도까지만 도달하여 빨간색 위쪽 반구(구면 캡)를 생성하고, 열린 바닥이 내부를 희미하게 보여줍니다. 90° 궤도 회전하면 잘린 경계(적도 원)가 명확하게 보입니다.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-sphere.mp4" controls width="560"></video>

> 참고: `v_range`의 0은 **북극** 방향입니다. `(0, PI/2)`는 위쪽 반구이고 `(PI/2, PI)`는 아래쪽 반구입니다. `Sphere(..., color=RED)`는 효과가 없습니다(업스트림에서 `color=`가 삼켜지며 두 엔진 모두 동일) — 생성 후 `.set_color(RED)`를 호출하세요. `Dot3D`가 내부적으로 정확히 이렇게 합니다.

## Torus

```python
Torus(major_radius: float = 3, minor_radius: float = 1, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, TAU), resolution: int | tuple[int, int] | None = None, **kwargs)
```

구명부표 모양의 링/토러스. `major_radius`는 링 반지름, `minor_radius`는 튜브 반지름입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `major_radius` | `float` | `3` | 주 반지름 (링 반지름) |
| `minor_radius` | `float` | `1` | 부 반지름 (튜브 반지름) |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | 링 주위 각도 범위 (세그먼트를 잘라 "굽은 튜브"를 얻습니다) |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | 튜브 주위 각도 범위 (반으로 잘라 반쪽 튜브를 얻습니다) |
| `resolution` | `int \| tuple[int,int] \| None` | `None` → cairo `(24, 24)` | 샘플 해상도; `Surface`와 동일하게 **크게 설정하는 것은 권장하지 않습니다** |
| `**kwargs` | `Any` | — | `Surface`로 전달됩니다. `color=`는 효과가 없으며 `.set_color(...)`로 다시 색칠하세요 |

#### 예제: `Torus` 변형

완전한 링 vs `v_range=(0, PI)`로 잘라낸 반쪽 튜브(튜브 단면을 따라 반으로 잘림), 90° 궤도 회전하여 단면을 보여줍니다.

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TorusDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩합니다
        self.play = win.play   # move_camera가 내부적으로 self.play를 호출하므로 먼저 창에 연결합니다
        title = Text("02-torus", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정합니다
        full = Torus(major_radius=1.6, minor_radius=0.5)   # 기본 완전한 링: 링 반지름 1.6, 튜브 반지름 0.5
        full.shift(LEFT * 2.5)   # 왼쪽에 배치합니다
        half = Torus(major_radius=1.6, minor_radius=0.5, v_range=(0, PI))   # v_range가 튜브의 절반을 잘라냅니다
        half.set_color(GREEN)   # 다시 색칠: Surface 하위 클래스의 "color=" 매개변수는 효과가 없습니다. 생성 후 set_color를 호출하세요
        half.shift(RIGHT * 2.5)   # 오른쪽에 배치합니다
        tag1 = Text("full ring", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two tori to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # 비스듬한 시점을 설정합니다
        win.play(Wait(1.5))   # 반쪽 튜브 단면을 보기 위해 1.5초 대기
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # 90° 궤도 회전 애니메이션
        win.play(Wait(1.6))   # 1.6초 대기 후 종료
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 왼쪽에는 축소된 완전한 토러스(링 반지름 1.6, 튜브 반지름 0.5); 오른쪽은 `v_range=(0, PI)`를 사용하여 튜브 주위 각도를 반으로 줄여, 녹색 튜브를 세로 단면을 따라 열어 튜브 벽 단면이 보이도록 합니다. 90° 옆으로 궤도 회전하면 두 모양의 차이가 분명해집니다.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-torus.mp4" controls width="560"></video>

> 참고:
>
> - `Torus`에서 `u`는 링 주위를, `v`는 튜브 주위를 돕니다: `u_range`를 잘라내면 "굽은 튜브 조각"이 되고, `v_range`를 잘라내면 "튜브가 잘려 열린" 모양이 됩니다 — 바꾸지 마세요.
> - 기본 `major_radius=3`은 프레임보다 넓습니다. 실제 사용할 때는 장면에 맞게 줄이세요.
> - `Sphere`와 동일하게 다시 색칠은 `.set_color(...)`만 작동합니다.

## 깊이 메시: `MeshBatch` (고급)

`Surface` 면은 기본적으로 화가 순서로 칠해집니다. 이 순서는 곡면이 자신을 교차하거나 테두리가 면을 통과하는 것을 해결할 수 없습니다. `MeshBatch`는 대신 GPU 깊이 버퍼를 통해 쿼드를 보냅니다.

```python
import numpy as np

from real_time_manim import DEGREES, MeshBatch, ThreeDScene
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeshDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 엽니다
        win.scene = self
        self.set_camera_orientation(phi=58 * DEGREES, theta=0)

        quads = np.array([
            [[-1.5, -1.5, -0.6], [1.5, -1.5, -0.6],
             [1.5, 1.5, -0.6], [-1.5, 1.5, -0.6]],
            [[-0.8, -0.8, 0.6], [0.8, -0.8, 0.6],
             [0.8, 0.8, 0.6], [-0.8, 0.8, 0.6]],
        ], dtype=float)                              # (Q, 4, 3), 월드 좌표
        colors = np.array([
            [[0.2, 0.4, 1.0, 1.0]] * 4,
            [[1.0, 0.5, 0.1, 1.0]] * 4,
        ], dtype=np.float32)                         # (Q, 4, 4), RGBA

        mesh = MeshBatch()
        mesh.append(quads, colors)
        win.set_mesh(mesh)                           # 매 프레임 제출됩니다
        win.play(Wait(0.8))
        win.close()
```

주황색 쿼드는 `z = 0.6`에, 파란색 쿼드는 `z = -0.6`에 있습니다. 깊이 테스트로 인해 주황색이 파란색을 가립니다. `Surface`와 함께 사용하려면 각 면의 네 모서리를 `quads`에 넣으세요.

### `MeshBatch`

| 멤버 | 의미 |
| --- | --- |
| `MeshBatch()` | 빈 배치 |
| `append(quads, colors)` | 쿼드를 추가합니다; self를 반환합니다 |
| `quads` | `(Q, 4, 3)` float, 월드 좌표의 네 모서리 |
| `colors` | `(Q, 4, 4)` float, 모서리당 RGBA, 0–1 범위 |
| `build_vertices(viewport, width, height)` | 매 프레임 창에 의해 호출됩니다. NDC + 깊이로 투영합니다(수동으로 거의 호출하지 않음) |

쿼드를 손으로 쓰는 대신 평평한 `Surface`를 굽습니다:

```python
from real_time_manim import MeshBatch

surf = Surface(...)
surf.set_shade_in_3d(False)          # 메시는 평평한 색상을 운반합니다
surf.set_stroke(width=0)             # 메시는 면에 획을 긋지 않습니다
mesh = MeshBatch.from_surface(surf)
win.set_mesh(mesh)
```

| 멤버 | 의미 |
| --- | --- |
| `MeshBatch.from_surface(surface)` | 모든 면을 하나의 인덱스 배치로 굽습니다; 새 `MeshBatch`를 반환합니다 |
| `append_indexed(vertices, quads, colors=None)` | 고유 `(N, 3)` 정점 + `(Q, 4)` 인덱스; 공유 모서리는 한 번만 투영됩니다 |
| `mark_geometry_dirty()` | 비공개 정점 배열을 편집한 후 캐시된 투영을 삭제합니다 |
| `len(mesh)` / `mesh.quad_count` | 쿼드 개수 |

`from_surface`는 평평한 채우기와 3–4개의 모서리를 가진 불투명 면을 허용합니다. 음영 처리된 면(`shade_in_3d=True`), 반투명 채우기, 또는 보이는 획은 위반 면 인덱스와 함께 `ValueError`를 발생시킵니다. 의도적으로 획을 버리려면 `ignore_strokes=True`를 전달하세요(경고 하나). 굽기는 스냅샷입니다: 이후의 `Surface` 변환이나 색상 변경을 따르지 않습니다 — 다시 빌드하거나, 배열을 편집하고 `mark_geometry_dirty()`를 호출하세요.

메시는 해당 곡면의 화가를 대체하므로 `self.add(surf)`도 하지 마세요. 지오메트리를 이동하거나 애니메이션하려면 아래의 `MeshMobject`를 사용하세요: 씬 모브젝트이므로 `shift`/`rotate`/`.animate`가 메시를 편집합니다. 기본 음영 처리된 `Surface`는 `MeshMobject.from_surface(surf, shade=True)`를 사용합니다.

### 메시 애니메이션: `MeshMobject`

`MeshBatch`는 스냅샷입니다: 구운 `Surface`에 대한 `shift`/`rotate`/`scale`은 메시에 도달하지 않습니다. `MeshMobject`는 메시를 씬에 모브젝트로 배치하여 일반 manim 변환(및 `.animate`)이 메시를 편집하고 창이 매 프레임 제출하도록 합니다:

```python
from real_time_manim import MeshMobject

surf.set_shade_in_3d(False)
surf.set_stroke(width=0)
mesh = MeshMobject.from_surface(surf)
self.add(mesh)                       # win.set_mesh가 필요 없습니다
self.play(mesh.animate.shift(RIGHT * 2))
```

| 멤버 | 의미 |
| --- | --- |
| `MeshMobject.from_surface(surface)` | 평평한 `Surface`를 씬 모브젝트로 굽습니다 |
| `MeshMobject.from_surface(surface, shade=True)` | `shade_in_3d` 면 조명도 굽습니다 |
| `MeshMobject.from_surface(surface, lit=True)` | 기본 색상을 유지하고 `win.set_mesh_light`를 위한 법선을 운반합니다 |
| `MeshMobject(vertices, quads, colors=None)` | 명시적 고유 정점 + `(Q, 4)` 인덱스 + 모서리당 RGBA |
| `mesh.quad_count` | 쿼드 개수 |
| `mesh.to_mesh_batch()` | 변환 후 새로고침된 프레임의 `MeshBatch` |

- `MeshMobject`를 씬에 추가하세요; 구운 `Surface`도 추가하지 마세요.
- 씬의 모든 `MeshMobject` (또한 `Group` 안에 중첩된 경우)와 명시적 `win.set_mesh(...)` 배치는 프레임의 단일 네이티브 메시로 병합됩니다. 병합된 총계는 여전히 `MeshBatch.MAX_QUADS`에 의해 제한됩니다.
- 메시는 화가 프리미티브보다 먼저 기록되므로 2D 오버레이는 위에 유지됩니다; 다른 3D 모브젝트는 깊이에 관계없이 메시 뒤에 칠해집니다(제한 사항 참조).
- 두 `MeshMobject` 간의 `Transform`이 모서리당 색상을 변경하면 색상이 보간됩니다; 지오메트리만 변환하면 투영 캐시가 유지됩니다.
- `shade=True`는 기본 `shade_in_3d=True` 면을 받아들이고 manim의 2단계 면 조명을 굽습니다: 월드 조명은 3D 카메라가 있는 첫 프레임에서 읽히고, 두 음영 단계가 쿼드의 네 모서리에 분산되며, 그리드는 화가의 면당 그라데이션처럼 보간합니다. 그 프레임 전에 적용된 변환(`shift`/`rotate`/`scale`)은 포함됩니다 — 음영 탄젠트는 현재 모서리에서 다시 빌드되므로 변환된 곡면을 굽는 것과 일치합니다. 메시 정점이나 월드 조명이 변경되면 조명이 새로고침되므로 이후의 변환과 조명 이동도 따릅니다; 색상만 변환하면 보간된 색상이 유지되고, 카메라 이동만으로는 다시 음영 처리되지 않습니다(음영은 카메라와 독립적입니다). 3D 카메라가 없으면 면은 평평한 채우기 색상을 유지합니다.

창에 연결하기:

| 메서드 | 의미 |
| --- | --- |
| `win.set_mesh(mesh)` | 이 프레임의 메시(`MeshBatch`, `MeshGroup`, 또는 배치 목록)를 제출합니다; `None`은 `clear_mesh()`와 동일합니다 |
| `win.clear_mesh()` | 메시를 분리하고 화가로 돌아갑니다 |
| `MeshGroup(*batches)` | 여러 배치를 하나의 메시로, 목록 순서대로 그립니다 |

`MeshGroup`을 사용하면 독립적인 부분이 서로의 배열에 추가하지 않고 지오메트리를 소유할 수 있습니다:

```python
terrain, markers = MeshBatch(), MeshBatch()
win.set_mesh(MeshGroup(terrain, markers))       # 또는 win.set_mesh([terrain, markers])
```

목록 순서는 그리기 순서이며, 반투명 쿼드에 중요합니다. 불투명 쿼드는 깊이 버퍼에 의해 픽셀당 해결됩니다.

### 조명 메시 (`lit=True`)

위의 `shade=True` 경로는 manim의 조명을 CPU에서 정점 색상으로 굽습니다. 네이티브 경로는 기본 색상을 유지하고 면 법선을 GPU로 보내어 재질이 카메라를 따라가는 하이라이트를 추가할 수 있습니다:

```python
mesh = MeshBatch.from_surface(surf, lit=True)
win.set_mesh(mesh)
win.set_mesh_light(ambient=0.30, diffuse=0.80, specular=0.25, shininess=24)
```

| 매개변수 | 기본값 | 의미 |
| --- | --- | --- |
| `direction` | `None` | 조명을 향한 카메라 공간 방향; `None`은 카메라의 `light_source`를 따릅니다 |
| `ambient` | 0.35 | 모든 곳에 균일한 빛 |
| `diffuse` | 0.75 | 램버트 항 |
| `specular` | 0.0 | 블린-퐁 하이라이트 |
| `shininess` | 32 | 하이라이트 지수 |

손으로 만든 지오메트리의 경우, `MeshBatch(lit=True)`는 쿼드당 하나의 평평한 법선을 계산합니다. `append(quads, colors, normals=...)`와 `append_indexed(vertices, quads, colors, normals=...)`는 명시적 법선을 받습니다(부드러운 음영을 위한 고유 정점당 `(N, 3)`, 또는 평평한 면을 위한 모서리당 `(Q, 4, 3)`). 법선은 월드 공간이며 제출 시 카메라 공간으로 회전됩니다. 셰이더는 법선을 뷰어 쪽으로 뒤집으므로 열린 양면 곡면은 양쪽 모두 조명됩니다. `ambient=1, diffuse=0, specular=0`은 무조명 경로와 픽셀 단위로 동일합니다. `shade=True`와 `lit=True`는 하나의 메시에서 결합할 수 없습니다.

### 메시에 대한 깊이

메시는 깊이 버퍼를 씁니다. 화가 프리미티브(벡터, 텍스트, 이미지)는 **깊이를 쓰지 않고** 메시에 대해 깊이 테스트합니다. 기본적으로 텍스트와 2D 오버레이는 이전과 동일하게 앞에 유지됩니다. 3D 벡터나 이미지는 표시하면 참여합니다:

```python
label.set_shade_in_3d(True)     # 또는 label.shade_in_3d = True
img.set_shade_in_3d(True)
```

그 페인트 단위 깊이(manim이 3D 콘텐츠를 정렬하는 데 사용하는 동일한 카메라 공간 키)가 메시의 `[0, 1]` 범위로 매핑되어 메시 뒤에 있는 부분은 숨겨지고 실루엣 밖의 부분은 계속 그려집니다. 플래그가 없는 단위는 깊이 0으로 매핑되어 위에 유지됩니다.

### 제한 사항

- 쿼드만 지원; 삼각형은 직접 분할하거나 `MeshBatch.from_surface` / `MeshMobject.from_surface` / 자동 `Surface` 경로를 사용하세요.
- 프레임당: `MAX_MESH_VERTS = 524288` 정점 — 인덱스 제출 경로를 통해 최대 131072 쿼드 (`MeshBatch.MAX_QUADS`). 초과하면 네이티브 메시를 자르는 대신 `ValueError`가 발생합니다; 직접 성장시킨 배열만 잘리며 하나의 `RuntimeWarning`이 발생합니다.
- `AddMeshIndexed`가 없는 구형 네이티브 빌드는 확장된 6-정점 폴백을 사용합니다: 87381 쿼드.
- 여러 배치가 그 단일 프레임 예산을 공유합니다; `MeshGroup`은 용량이 아니라 소유권과 순서를 변경합니다.
- `append`는 추가합니다; `win.set_mesh`는 매 프레임 현재 배치를 제출하며 호출을 쌓지 않습니다.
- 메시가 먼저 그려지고 2D가 나중에 그려지므로 텍스트, 수식, 이미지는 항상 맨 위에 놓입니다. `MeshMobject`는 자체적으로 아무것도 칠하지 않습니다: 화가는 이를 건너뛰고 창이 해당 배치를 기여합니다.
- 겹치는 반투명 쿼드는 여전히 근사입니다; 픽셀당 정렬이 없습니다.
- 인덱스 배치는 각 고유 정점을 한 번 투영한 다음 네이티브 경로에 대해 쿼드당 네 모서리 정점(6개 인덱스)을 모읍니다. 투영과 인덱스 버퍼는 뷰나 지오메트리가 변경될 때까지 재사용됩니다(18k 쿼드: 재빌드당 ~4.5ms, 캐시 시 ~0.04ms). `append` 배치는 여전히 매 프레임 재투영됩니다. `AddMeshIndexed`가 없는 네이티브 빌드에서는 확장된 6-정점 폴백이 사용됩니다.
- 화가에 남아 있는 수천 개의 면을 가진 `Surface`는 `MeshBatch.from_surface`를 가리키는 하나의 `RuntimeWarning`을 발생시킵니다(`RTM_AUTO_DEPTH=1`은 자동 대안입니다).

### 자동 깊이 (실험적)

RTM 2.0.3부터 적격 `Surface`는 손으로 `MeshBatch`를 작성하지 않고도 깊이 버퍼를 사용할 수 있습니다:

```bash
export RTM_AUTO_DEPTH=1
```

```powershell
$env:RTM_AUTO_DEPTH = "1"
```

적격 조건: 3D 카메라, 최상위 `Surface`, 불투명 면, `shade_in_3d=False`, 획 색상이 채우기와 동일, 그리고 프레임에 다른 조명 3D 지오메트리가 없음.

폐색을 고치지만 면별 `set_fill` / `set_stroke`의 Python 비용은 제거하지 않습니다. 많은 면의 경우 색상을 하나의 배열 쓰기로 업데이트하거나 `MeshBatch`를 사용하세요.

---

관련: [기본 3D 객체 (1)](01-기본-3D-객체-1-면-기반-클래스와-Cube.md) · [다면체](03-다면체-Polyhedron-계열과-볼록-껍질.md)
