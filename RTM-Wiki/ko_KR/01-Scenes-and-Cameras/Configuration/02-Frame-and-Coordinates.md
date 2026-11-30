# 프레임과 좌표계

그림의 **논리 좌표계**예요: 기본적으로 높이 8.0, 너비 14.222...(= 8×16/9)이고 중심이 원점에 있어요 — `to_edge(UP)`나 `[7.11, 0, 0]` 같은 좌표는 모두 이 상자 안에서 계산돼요.

이 키 묶음은 RTM에서 **레이아웃 기준값** 역할을 해요: 읽는 것은 괜찮지만(레이아웃 함수는 평소처럼 동작하고 두 엔진의 그림도 일치해요), **쓰는 것은 제어되지 않아요** — RTM의 이미징이 ManimCE와 같다는 보장이 없어요(앞서 언급한 "곡선이 직선과 함께 스케일되지 않는" 버그는 2026-10-16에 수정되었지만, 두 엔진이 이 값들을 읽는 시점은 여전히 달라요. 아래 예제를 참고하세요).

카메라를 움직이고 싶다면 `MovingCameraScene`의 `self.camera.frame`을 사용하세요([특수 씬 / 01-MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md) 참고).

## 매개변수

### `frame_width` / `frame_height` / `frame_x_radius` / `frame_y_radius` (논리 프레임 크기)

```python
config.frame_width: float = 14.222222   # 논리 그림 너비; frame_x_radius = 그 절반
config.frame_height: float = 8.0        # 논리 그림 높이; frame_y_radius = 그 절반
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | 논리 그림 높이(manim 단위)예요. 읽기 가능: `to_edge` / `next_to`의 여백이 이 값으로 계산돼요. **쓰기는 권장하지 않음**: CE는 카메라가 생성될 때 읽고, RTM은 이미징 변환 중에만 읽기 때문에 두 엔진의 그림이 일치한다는 보장이 없어요(아래 예제 참고; 곡선/직선 스케일 불일치 버그는 2026-10-16에 수정됨) |
| `frame_width` | `float` | `14.222...` (= 8×16/9) | 논리 그림 너비예요. 읽기 가능하며, **쓰기는 권장하지 않음**, 위와 같아요 |
| `frame_y_radius` | `float` | `4.0` | `frame_height/2`예요. 이 값을 쓰면 `frame_height`도 함께 바뀌며, 위와 같은 함정이 있어요 |
| `frame_x_radius` | `float` | `7.111...` | `frame_width/2`예요. 이 값을 쓰면 `frame_width`도 함께 바뀌며, 위와 같은 함정이 있어요 |

#### 예제: 기본 프레임

그림의 네 모서리에 빨간 점을 두고 가운데에 정사각형과 원을 놓아요: 빨간 점은 프레임의 네 모서리에 정확히 붙고, 정사각형은 정사각형답게, 원은 원답게 보여요 — 보이는 영역은 14.222×8.0의 16:9 상자이고, 좌표 변환은 균일하며 왜곡이 없어요.

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        edge_x = 14.222222 / 2   # 그림 오른쪽 가장자리의 x: = "frame_width" / 2 = "frame_x_radius"
        edge_y = 8.0 / 2   # 그림 위쪽 가장자리의 y: = "frame_height" / 2 = "frame_y_radius"
        label = Text("frame_width=14.222  frame_height=8.0", font_size=34,
                     color=WHITE).to_edge(UP, buff=0.3)   # 화면에 프레임 크기를 표시해요
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (edge_x - 0.25), sy * (edge_y - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # 각 모서리에 빨간 점: 프레임의 네 모서리
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # 정사각형: 프레임이 왜곡되지 않았다는 증거
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # 원: 위와 같아요
        self.add(label)   # 레이블을 씬에 넣어요
        win.play(FadeIn(corners), run_time=0.6)   # 네 모서리의 빨간 점을 페이드 인해요
        win.play(Create(sq), Create(circ), run_time=0.8)   # 정사각형과 원을 그려요
        win.play(Wait(0.5))   # 0.5초 기다려요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 먼저 `frame_width/2 ≈ 7.111`과 `frame_height/2 = 4.0`으로 보이는 영역의 네 모서리를 계산해 각 모서리에 빨간 점을 놓고, 그다음 가운데에 정사각형과 원을 그려요.

만약 프레임의 종횡비가 잘못되었다면 원은 타원으로, 정사각형은 직사각형으로 늘어났을 거예요. 영상에서는 둘 다 표준 도형으로 보이고 빨간 점이 네 모서리에 정확히 붙어 있으므로, 보이는 영역이 14.222×8.0의 16:9 상자임을 알 수 있어요. 상단의 텍스트는 현재 프레임 크기를 출력해요.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_layout.mp4" controls width="560"></video>

> 참고: `edge_x = 14.222222 / 2`처럼 상수를 코드에 직접 적는 것이 가장 견고해요(manim의 `config` 기본값과 일치해요). `config.frame_x_radius`를 직접 읽어도 되는데, 기본값에서는 같은 결과가 나와요.
>
> 빨간 점은 0.25만큼 안쪽으로 당겨져 있어서 화면 밖으로 나가지 않고 경계만 드러내요 — 너무 가까이 두면 화면 가장자리가 점의 절반을 잘라내요.

#### 예제: 프레임 다시 쓰기(두 엔진의 동작이 달라요)

같은 코드가 `__init__`에서 `config.frame_x_radius` / `frame_y_radius`를 절반으로 줄이고(프레임 7.11×4.0) 같은 객체를 배치해요.

- **ManimCE에서는 시야가 실제로 절반이 돼요** (카메라가 생성될 때 config를 읽고, 그림이 화면 전체를 채우도록 확대돼요).
- **RTM에서는 직선과 곡선이 같은 비율로 스케일돼요** (곡선 변환 버그는 2026-10-16에 수정되었고, RTM은 이미징 변환 중에 같은 `config` 키를 읽어요).

결국 양쪽 결과는 일치해요. 이 예제 영상은 2026-10-17에 다시 렌더링했어요(`mean|diff|` 0.417, `frames>4.0: 0`).

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameOverrideDemo(Scene):
    def __init__(self, **kwargs):
        self._saved = (config.frame_x_radius, config.frame_y_radius)   # 먼저 두 기본 반지름을 기억해 둬요
        config.frame_x_radius = 3.555   # "frame_x_radius"를 다시 씀: 그림 너비가 7.11이 돼요
        config.frame_y_radius = 2.0     # "frame_y_radius"를 다시 씀: 그림 높이가 4.0이 돼요
        super().__init__(**kwargs)   # 여기서 카메라가 생성되고, CE는 변경된 프레임을 읽어요

    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        label = Text("frame_x_radius=3.555  frame_y_radius=2.0", font_size=34,
                     color=WHITE).to_edge(UP, buff=0.3)   # 화면에 다시 쓴 반지름을 표시해요
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (3.555 - 0.25), sy * (2.0 - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # 다시 쓴 프레임에 맞춰 배치한 모서리 빨간 점
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # 정사각형: 이전 예제와 같아요
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # 원: 이전 예제와 같아요
        self.add(label)   # 레이블을 씬에 넣어요
        win.play(FadeIn(corners), run_time=0.6)   # 네 모서리의 빨간 점을 페이드 인해요
        win.play(Create(sq), Create(circ), run_time=0.8)   # 정사각형과 원을 그려요
        win.play(Wait(0.5))   # 0.5초 기다려요
        win.close()   # RTM 창을 닫아요
        config.frame_x_radius, config.frame_y_radius = self._saved   # 이후 예제에 영향이 없도록 기본값을 복원해요
```

이 코드가 하는 일: 이전 예제와 완전히 같은 객체를 배치하되, 씬을 구성하기 전에 `__init__`에서 두 프레임 반지름을 3.555 / 2.0(즉 프레임 7.11×4.0)으로 바꾸고, 끝에서 복원해요.

변화는 전부 이미징에서 일어나요: ManimCE는 새 프레임을 읽어 시야가 절반이 되고 같은 객체가 화면 전체를 채워요. RTM도 이미징 변환 중에 같은 `config.frame_height`를 읽어 직선과 곡선이 같은 비율로 스케일되며, 최종 그림은 ManimCE와 일치해요(곡선/직선 변환 불일치 버그는 2026-10-16에 수정되었고, 클립은 2026-10-17에 다시 렌더링했어요).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_override.mp4" controls width="560"></video>

> 참고:
>
> - **`config`의 프레임 키를 바꿔서 프레임을 조정하지 마세요** — CE와 RTM이 각자 다르게 이해해요(CE는 카메라가 생성될 때, RTM은 이미징 변환 중에 읽어요). 그림이 일치한다는 보장이 없어요.
> - 원하는 시야를 얻으려면 `MovingCameraScene`의 `self.camera.frame.animate.set(width=...)`을 사용하세요([특수 씬 / 01-MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md) 참고). 그 경로는 두 엔진에서 일관돼요.
> - `config`는 전역이에요: 예제가 끝난 뒤 반드시 복원하세요. 그렇지 않으면 이후 모든 씬의 레이아웃도 함께 줄어들어요.

### `top` / `bottom` / `left_side` / `right_side` (가장자리 중점), `aspect_ratio` / `frame_size`(읽기 전용)

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `top` / `bottom` | `Vector3D` | `[0, ±4, 0]` | 읽기 전용: 위/아래 가장자리 중점의 좌표예요. 레이블을 놓을 때는 그냥 `move_to(config.top)`을 쓰면 돼요 |
| `left_side` / `right_side` | `Vector3D` | `[±7.111..., 0, 0]` | 읽기 전용: 왼쪽/오른쪽 가장자리 중점의 좌표이며, 위와 같아요 |
| `aspect_ratio` | `float` | `1.777...` | 읽기 전용: 픽셀 종횡비 = 16/9예요. 쓸 수 없어요: RTM의 출력은 1920×1080으로 고정되어 프레임은 항상 16:9예요 |
| `frame_size` | `tuple[int, int]` | `(1920, 1080)` | 읽기 전용: `(pixel_width, pixel_height)`이며, 위와 같아요 |

#### 예제: 가장자리 중점

`top` / `bottom` / `left_side` / `right_side`의 위치에 빨간 점 네 개를 놓고 각각의 이름을 표시한 뒤, 흰색 커서가 그 주위를 한 바퀴 도는 예제예요 — 이 네 좌표는 레이아웃을 할 때 가장 유용한 기준점이에요.

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgePointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        edge_x = 14.222222 / 2   # 그림 오른쪽 가장자리의 x: "right_side"의 x 좌표
        edge_y = 8.0 / 2   # 그림 위쪽 가장자리의 y: "top"의 y 좌표
        pts = VGroup(
            Dot(color=RED, radius=0.12).move_to([0, edge_y - 0.3, 0]),   # top: 위쪽 가장자리의 중점
            Dot(color=RED, radius=0.12).move_to([edge_x - 0.3, 0, 0]),   # right_side: 오른쪽 가장자리의 중점
            Dot(color=RED, radius=0.12).move_to([0, -edge_y + 0.3, 0]),   # bottom: 아래쪽 가장자리의 중점
            Dot(color=RED, radius=0.12).move_to([-edge_x + 0.3, 0, 0]),   # left_side: 왼쪽 가장자리의 중점
        )
        names = VGroup(
            Text("top", font_size=28, color=YELLOW).next_to(pts[0], DOWN, buff=0.15),
            Text("right_side", font_size=28, color=YELLOW).next_to(pts[1], LEFT, buff=0.25),
            Text("bottom", font_size=28, color=YELLOW).next_to(pts[2], UP, buff=0.15),
            Text("left_side", font_size=28, color=YELLOW).next_to(pts[3], RIGHT, buff=0.25),
        )
        walker = Dot(color=WHITE, radius=0.18).move_to(pts[3])   # 커서: "left_side"에서 시작해요
        self.add(pts, names, walker)   # 네 가장자리 점, 네 이름 줄, 커서를 씬에 넣어요
        win.play(FadeIn(pts), FadeIn(names), run_time=0.6)   # 네 가장자리 점과 이름을 페이드 인해요
        win.play(walker.animate.move_to(pts[0]), run_time=0.5)   # 커서가 "top"으로 이동해요
        win.play(walker.animate.move_to(pts[1]), run_time=0.5)   # 커서가 "right_side"로 이동해요
        win.play(walker.animate.move_to(pts[2]), run_time=0.5)   # 커서가 "bottom"으로 이동해요
        win.play(Wait(0.5))   # 0.5초 기다려요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 위, 오른쪽, 아래, 왼쪽 가장자리의 중점(좌표는 `±frame_x_radius`, `±frame_y_radius`)에 각각 빨간 점을 놓고 옆에 이름을 표시한 뒤, 흰색 커서가 `left_side`에서 출발해 `top`, `right_side`, `bottom` 순서로 이동하게 해요.

영상에서 이 네 기준점이 그림 네 가장자리의 정확한 중앙에 닿는 것을 분명히 볼 수 있어요 — 레이아웃을 작성할 때 이들을 사용해 가장자리에 붙이거나 그냥 `move_to(config.top)`을 쓰면 돼요.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-edge_points.mp4" controls width="560"></video>

> 참고:
>
> - `top` / `bottom` / `left_side` / `right_side`는 계산되는 읽기 전용 속성이에요. 이들에 값을 할당하려 하지 마세요. 가장자리에 무언가를 두려면 `move_to(config.top)`이나 `to_edge(UP, buff=...)` 어느 쪽이든 괜찮아요.
> - `aspect_ratio` / `frame_size`도 마찬가지로 읽기 전용이에요 — "프레임 바꾸기"는 할 수 없어요. RTM의 픽셀 출력은 항상 1920×1080이에요(강제 보정의 시연은 [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md)의 `MLWindow` 예제를 참고하세요).

세 예제 중 `frame_layout`과 `edge_points`는 픽셀 단위로 동일하며(114 프레임 / 1.90초, 156 프레임 / 2.60초), `frame_override`는 프레임 수가 같고(114 프레임) 양쪽 결과가 일치해요(곡선/직선 변환 불일치 버그는 2026-10-16에 수정되었고, 클립은 2026-10-17에 다시 렌더링했어요). 비교는 `../../../en_US/01-Scenes-and-Cameras/Configuration/assets/README.md`를 참고하세요.

---

관련: [01-Quality-and-Output](01-Quality-and-Output.md) | [03-Paths-and-Windows](03-Paths-and-Windows.md) | [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md)