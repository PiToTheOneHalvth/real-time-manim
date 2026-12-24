# 기본 3D 객체 (1): 면 기반 클래스와 Cube

3D 객체는 `ThreeDScene`에 넣고 카메라 시점을 설정(`set_camera_orientation(phi=..., theta=...)`)해야만 입체적인 형태가 보여요.

이 페이지에서는 3D 벡터 면 기반 클래스 `ThreeDVMobject`와 자주 쓰이는 세 가지 기본 도형 `Cube` / `Prism` / `Dot3D`를 다뤄요.

## ThreeDVMobject

```python
ThreeDVMobject(shade_in_3d: bool = True, **kwargs: Any)
```

`VMobject`의 3D 버전이자 모든 3D 벡터 면의 기반 클래스예요. 3D 조명으로 셰이딩되기 때문에 "앞면은 밝고 옆면은 어두운" 3D 느낌이 여기서 나와요. 실제로 쓸 때는 보통 그냥 하위 클래스(`Cube`의 면, 3D로 만든 `Polygon` 등)를 바로 사용하고 이 클래스를 직접 생성하는 일은 드물어요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `shade_in_3d` | `bool` | `True` | 3D 조명 셰이딩에 참여할지 여부; `False`이면 일반 평면 객체처럼 셰이딩돼요(여섯 면이 모두 같은 밝기가 되어 3D 느낌이 사라져요) |
| `**kwargs` | `Any` | — | `VMobject.__init__`으로 전달돼요(`stroke_width`, `fill_color` 등) |

> **반환**: 없음(인스턴스를 생성해요). 기반 클래스 자체에는 예제 영상이 없어요. 조명 효과는 아래 `Cube` 예제에서 바로 확인할 수 있어요(두 큐브의 면이 서로 다른 밝기로 빛나요).

## Cube

```python
Cube(side_length: float = 2, fill_opacity: float = 0.75, fill_color: ParsableManimColor = BLUE, stroke_width: float = 0, **kwargs)
```

6개의 `Square` 면으로 이루어진 큐브예요(`VGroup`의 하위 클래스). 기본값은 반투명한 파란색에 획이 없어요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `side_length` | `float` | `2` | 모서리 길이; 양수라면 **어떤 값이든 받아요** |
| `fill_opacity` | `float` | `0.75` | 채우기 불투명도(0–1); 낮추면 뒷면이 비쳐 보여요 |
| `fill_color` | `ParsableManimColor` | `BLUE` | 채우기 색; 색 상수나 16진수 모두 **받아요** |
| `stroke_width` | `float` | `0` | 면 획 두께; 음수가 아닌 수라면 **어떤 값이든 받아요**, 기본값은 획 없음 |
| `**kwargs` | `Any` | — | `VGroup`/`Mobject`로 전달돼요 |

#### 예제: `Cube` 변형

기본 반투명 파란 큐브와, 획이 두꺼운 작고 불투명한 초록 큐브를 대비시켜 보여줘요. `move_camera`가 90° 회전해서 반대쪽 면을 보여줘요.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CubeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩
        self.play = win.play   # move_camera는 내부적으로 self.play를 호출하므로, 먼저 창에 연결해야 해요
        title = Text("01-cube", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정해서 항상 시점을 향하게 함
        a = Cube(side_length=2, fill_opacity=0.75, fill_color=BLUE)   # 기본값: 모서리 길이 2, 반투명 파란색, 획 없음
        b = Cube(side_length=1.2, fill_color=GREEN, fill_opacity=1.0, stroke_width=6)   # 불투명 초록색, 두꺼운 획
        b.next_to(a, RIGHT, buff=1.2)   # 기본 큐브 오른쪽에 배치
        tag1 = Text("default", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("solid + stroke", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cubes to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 비스듬한 시점 설정
        win.play(Wait(1.5))   # 1.5초 멈춰서 3D 효과를 확인
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # 90° 회전 애니메이션으로 반대쪽 면을 확인
        win.play(Wait(1.6))   # 1.6초 멈추고 종료
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 먼저 RTM 창을 열고, 씬을 창에 바인딩하고, 예제 제목을 화면에 고정해요.

그다음 큐브 두 개를 배치해요. 왼쪽은 기본값(모서리 길이 2, 반투명 파란색, 획 없음), 오른쪽은 조정한 값(모서리 길이 1.2, 불투명 초록색, 획 6)이고, 각각 바닥에 라벨이 붙어 있어요.

`set_camera_orientation`은 한 프레임 만에 비스듬한 시점으로 전환하고 1.5초 멈춰요. 그다음 `move_camera`가 90° 회전을 애니메이션으로 보여주는데, 큐브가 돌아가면서 옆면의 밝기가 변하는 것을 볼 수 있어요 — 이것이 바로 3D 조명 셰이딩이 동작하는 모습이에요.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-cube.mp4" controls width="560"></video>

> 참고:
>
> - `move_camera`는 내부적으로 `self.play`를 호출해요. RTM에서는 먼저 `self.play = win.play`를 써 두어야 하며, 그렇지 않으면 카메라가 움직이지 않아요.
> - `Cube`의 기본값은 `fill_opacity=0.75`(반투명)라서 뒷면이 희미하게 비쳐 보여요. 불투명한 큐브를 원하면 `1.0`을 넘겨주세요.
> - 라벨은 평범한 3D 텍스트(바닥에 누워 있는)이며 시점에 따라 기울어져요 — 이는 라벨이 3D 공간에 있다는 확실한 증거예요.

## Prism

```python
Prism(dimensions: Vector3DLike = [3, 2, 1], **kwargs)
```

`Cube`의 일반화로, 세 변의 길이 `[x, y, z]`에 맞게 늘린 직육면체예요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `dimensions` | `Vector3DLike` | `[3, 2, 1]` | 세 변의 길이 `[x, y, z]`; 양수 세 개라면 **어떤 값이든 받아요** |
| `**kwargs` | `Any` | — | `Cube`와 같아요(`fill_color`, `fill_opacity`, `stroke_width` 등) |

#### 예제: `Prism` 변형

기본 납작한 `[3, 2, 1]` 직육면체와, 길쭉하고 얇은 빨간 `[1, 1, 3]` 프리즘을 대비시켜 보여주며, 90° 회전해서 세 변의 비율을 보여줘요.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PrismDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩
        self.play = win.play   # move_camera는 내부적으로 self.play를 호출하므로, 먼저 창에 연결해야 해요
        title = Text("01-prism", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정
        a = Prism(dimensions=[3, 2, 1])   # 기본 변 길이 [x, y, z] = [3, 2, 1]
        b = Prism(dimensions=[1, 1, 3], fill_color=RED, fill_opacity=0.6)   # 길쭉하고 얇은 빨간 프리즘
        b.next_to(a, RIGHT, buff=1.2)   # 기본 프리즘 오른쪽에 배치
        tag1 = Text("[3, 2, 1]", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("[1, 1, 3]", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two prisms to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # 비스듬한 시점 설정
        win.play(Wait(1.5))   # 1.5초 멈춰서 변 길이 차이를 확인
        self.move_camera(theta=-150 * DEGREES, run_time=2.3)   # 90° 회전 애니메이션
        win.play(Wait(1.6))   # 1.6초 멈추고 종료
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 프리즘 두 개를 배치해요. 왼쪽은 기본 `[3, 2, 1]`(넓고 납작함), 오른쪽은 `[1, 1, 3]`에 반투명 빨간색을 입힌 것(가늘고 높음)이고, 각각 변 길이를 적은 바닥 라벨이 붙어 있어요. 비스듬한 시점에서 1.5초 멈춘 뒤 90° 회전하는데, 옆면에 도달하면 `[1, 1, 3]` "높은 기둥"이 똑바로 서 있는 것이 뚜렷하게 보여요.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-prism.mp4" controls width="560"></video>

> 참고: `Prism`은 `Cube`를 세 변 방향으로 크기 조정한 것에 불과해요. `dimensions`는 `[x, y, z]` 순서(z가 수직)이므로 순서를 바꾸지 마세요. `[1, 1, 1]`을 넘기면 모서리 길이 1인 `Cube`가 돼요.

## Dot3D

```python
Dot3D(point: Point3D = ORIGIN, radius: float = DEFAULT_DOT_RADIUS, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] | None = (8, 8), **kwargs)
```

`Sphere`의 특수화로, 3D 공간의 한 점을 표시하는 데 쓰는 저해상도 작은 구예요(2D `Dot`의 3D 버전).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `point` | `Point3D` | `ORIGIN` | 구의 중심; `[x, y, z]`나 `UR` 같은 방향 벡터를 **받아요** |
| `radius` | `float` | `DEFAULT_DOT_RADIUS` (0.08) | 반지름; 양수라면 **어떤 값이든 받아요**, 예제에서는 더 잘 보이도록 `0.4` / `0.5`를 사용해요 |
| `color` | `ParsableManimColor` | `WHITE` | 색 |
| `resolution` | `int \| tuple[int,int] \| None` | `(8, 8)` | u/v 샘플 개수; 클수록 매끄럽고 느려요; 예제에서는 각진 모습을 대비시키기 위해 `(4, 2)`를 사용해요 |
| `**kwargs` | `Any` | — | `Sphere`로 전달돼요 |

#### 예제: `Dot3D` 변형

확대한 구 세 개: 큰 빨간 구가 한 점을 표시하고, 초록 구 두 개가 아주 낮은 해상도 `(4, 2)`와 기본 `(8, 8)`의 매끄러움을 비교해요.

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Dot3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩
        self.play = win.play   # move_camera는 내부적으로 self.play를 호출하므로, 먼저 창에 연결해야 해요
        title = Text("01-dot3d", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정
        big = Dot3D(2 * UR, radius=0.5, color=RED)   # 3D 점을 표시하는 큰 빨간 구
        rough = Dot3D(LEFT * 2.5 + DOWN, radius=0.4, color=GREEN, resolution=(4, 2))   # 아주 낮은 해상도: 날카로운 각진 면
        smooth = Dot3D(RIGHT * 2.5 + DOWN, radius=0.4, color=GREEN)   # 기본값 (8, 8): 조금 더 매끄러움
        tag1 = Text("res=(4,2)", font_size=26, color=GREY_B).next_to(rough, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("default (8,8)", font_size=26, color=GREY_B).next_to(smooth, DOWN, buff=1.0)   #bottom-right label
        self.add(big, rough, smooth)   #add the three dots to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # 비스듬한 시점 설정
        win.play(Wait(1.5))   #hold 2.4s to compare resolutions
        win.play(rough.animate.scale(2.2).shift(UP * 0.35),   #zoom (4,2): the facets show clearly
                 smooth.animate.scale(2.2).shift(UP * 0.35),   #same zoom for (8,8): smooth edges
                 run_time=2.0)
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 3D 공간에 확대한 구 세 개를 배치해요.

- 오른쪽 위에 큰 빨간 구(`radius=0.5`)로 좌표로 점을 표시하는 방법을 보여줘요.
- 왼쪽 아래의 초록 구는 `resolution=(4, 2)`를 사용해서 면이 아주 적고 각이 날카로워요.
- 오른쪽 아래의 초록 구는 기본값 `(8, 8)`로 눈에 띄게 더 매끄러워요.

90° 회전하면 저해상도 구의 "다각형 모서리"가 고해상도 구의 매끄러운 표면 옆에서 드러나요.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-dot3d.mp4" controls width="560"></video>

> 참고:
>
> - `Dot3D`의 기본 `radius=0.08`은 아주 작아요. 클립에서는 그냥 보이도록 0.4–0.5로 확대했어요. 실제 점을 표시할 때는 씬의 크기에 맞춰 반지름을 고르세요.
> - `resolution`이 낮을수록 렌더링 시간이 줄어요. 표시용으로는 그대로도 충분해요.

---

관련: [기본 3D 객체 (2)](01b-기본-3D-객체-2-선분-화살표-회전체.md) · [곡면](02-3D-곡면-Surface-Sphere-Torus.md)