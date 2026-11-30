# 기본 3D 객체 (2): 선분, 화살표, 회전체

앞 페이지에 이어서, 이 페이지에서는 두께가 있는 3D 선분 `Line3D`, 3D 화살표 `Arrow3D`, 그리고 쓸어 만든 곡면으로 구성된 두 회전체 `Cone` / `Cylinder`를 다뤄요.

## Line3D

```python
Line3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, color: ParsableManimColor | None = None, resolution: int | tuple[int, int] = 24, **kwargs)
```

두께를 가진 원기둥으로, 3D 공간에서 "선"처럼 사용해요. `Arrow3D`는 이 클래스의 서브클래스예요. 클래스 메서드 `Line3D.parallel_to(line, point=ORIGIN, length=5)` / `Line3D.perpendicular_to(line, point=ORIGIN, length=5)`는 평행/수직 선분을 만들어요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `start` | `Point3DLike` 또는 `Mobject` | `LEFT` | 시작점. `[x, y, z]` 또는 다른 mobject를 **받을 수 있어요**(자동으로 그 중심을 사용해요) |
| `end` | `Point3DLike` 또는 `Mobject` | `RIGHT` | 끝점 |
| `thickness` | `float` | `0.02` | 원기둥 반지름(선 두께). 양수를 **받을 수 있으며**, 예제에서는 더 잘 보이도록 `0.06`을 사용해요 |
| `color` | `ParsableManimColor \| None` | `None` | 색상. `None`이면 기본 흰색을 유지해요 |
| `resolution` | `int \| tuple[int,int]` | `24` | int = 샘플 점 개수. `(u, v)`를 넘기면 체커보드 개수도 함께 제어해요 |
| `**kwargs` | `Any` | — | `Cylinder`로 전달돼요(`stroke_width`, `fill_opacity`, …) |

#### 예제: `Line3D` 변형

`Create`로 조각조각 그리는 더 두꺼운 노란색 주 선분과, `parallel_to` / `perpendicular_to` 클래스 메서드로 만든 두 기준 선분을 함께 두고, 90° 회전시켜 공간적 관계를 보여줘요.

```python
from real_time_manim import ThreeDScene, Line3D, Text, \
    GREY_B, YELLOW, UP, DOWN, DEGREES, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class Line3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩
        self.play = win.play   # move_camera는 내부적으로 self.play를 호출하므로 먼저 창에 연결해 두기 (이 예제의 Create는 win.play를 거치므로 연결이 필요 없어요)
        title = Text("01b-line3d", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정
        line = Line3D(start=[-2, -1, 0], end=[2, 1, 1.5], thickness=0.06, color=YELLOW)   # 더 두꺼운 노란색 주 선분
        para = Line3D.parallel_to(line, point=[-1, -2.5, 0], length=4)   # 주어진 점을 지나고 주 선분에 평행한 선분
        perp = Line3D.perpendicular_to(line, point=[2, -2, 0.75], length=3)   # 주어진 점을 지나고 주 선분에 수직인 선분
        self.add(para, perp)   # 먼저 두 기준 선분을 씬에 추가
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 비스듬한 시점 설정
        win.play(Create(line), run_time=0.8)   # 주 선분을 조각조각 그리기
        win.play(Wait(0.5))   # 0.5초 멈춰서 평행/수직 관계 확인
        self.move_camera(theta=-135 * DEGREES, run_time=1.2)   # 90° 회전 애니메이션
        win.play(Wait(0.4))   # 0.4초 멈추고 마무리
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 먼저 두 기준 선분을 배치해요.

- 하나는 `Line3D.parallel_to(주 선분, point=..., length=4)`로 만들어서, 주어진 점을 지나고 주 선분에 평행해요.
- 다른 하나는 `perpendicular_to`로 만들어서 주 선분에 수직이에요.

그다음 `Create`가 노란색 주 선분을 시작점에서 끝점까지 조각조각 그리고, 0.5초 멈춘 뒤 90° 회전해서 세 선분의 평행/수직 관계가 3D 공간에서도 유지되는 것을 옆에서 확인해요.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-line3d.mp4" controls width="560"></video>

> 참고:
>
> - `Create`는 RTM에서 동작해요(`Line3D`가 조각조각 그리기를 지원해요).
> - **2026-10-17 테스트**: 이 예제에서 `self.play = win.play` 연결이 정말로 필요한 것은 `move_camera`뿐이에요(내부적으로 `self.play`를 호출하므로 연결이 없으면 회전이 움직이지 않아요). `Create`는 `win.play(Create(...))`로 직접 재생되어 `Scene.play`를 거치지 않으므로, 연결이 없어도 그려져요.
> - 기본 `thickness=0.02`는 매우 얇아서, 클립에서는 0.06으로 키워 잘 보이게 했어요.

## Arrow3D

```python
Arrow3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, height: float = 0.3, base_radius: float = 0.08, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] = 24, **kwargs)
```

원기둥 자루 + 원뿔 촉으로 구성된 3D 화살표예요(`Line3D`의 서브클래스). 축 벡터, 힘/속도 방향 등에 사용하며, `get_end()`는 촉 좌표를 반환해요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `start` | `Point3DLike` | `LEFT` | 시작점 |
| `end` | `Point3DLike` | `RIGHT` | 끝점(화살표 촉 위치) |
| `thickness` | `float` | `0.02` | 자루 반지름 |
| `height` | `float` | `0.3` | 원뿔 높이. 양수를 **받을 수 있어요** |
| `base_radius` | `float` | `0.08` | 원뿔 밑면 반지름 |
| `color` | `ParsableManimColor` | `WHITE` | 화살표 전체 색상 |
| `resolution` | `int \| tuple[int,int]` | `24` | 자루 샘플 개수 |
| `**kwargs` | `Any` | — | `Line3D`/`Cone`으로 전달돼요 |

#### 예제: `Arrow3D` 변형

기본 흰색 화살표와 빨간색 "큰 원뿔" 화살표(`height=0.6`, `base_radius=0.18`)를 대비시키고, `get_end()`로 읽은 촉 좌표로 만든 따라다니는 라벨을 붙여요.

```python
from real_time_manim import ThreeDScene, Arrow3D, Text, \
    GREY_B, RED, YELLOW, UP, UR, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class Arrow3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩
        self.play = win.play   # move_camera는 내부적으로 self.play를 호출하므로 먼저 창에 연결해 두기
        title = Text("01b-arrow3d", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정
        a = Arrow3D(start=[-2, -1, 0], end=[1.5, 0.5, 1.5])   # 기본 흰색 3D 화살표
        b = Arrow3D(start=[0, -2.5, 0], end=[-1.5, -2.5, 2], color=RED,   # 빨간 화살표: 더 큰 원뿔
                    thickness=0.08, height=0.6, base_radius=0.18)
        tip = Text("tip=(%.1f, %.1f, %.1f)" % tuple(a.get_end()),   # 화살표 촉 좌표를 라벨로 포맷
                   font_size=24, color=GREY_B).next_to(a.get_end(), UR, buff=0.2)   # 화살표 촉 옆에 배치
        self.add_fixed_orientation_mobjects(tip)   # 방향만 고정: 텍스트는 카메라를 향하지만 3D 공간에 남아 있어요
        self.add(a, b, tip)   # 두 화살표와 라벨을 씬에 추가
        print("arrow tip:", a.get_end())   # 콘솔에도 한 번 출력
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # 비스듬한 시점 설정
        win.play(Wait(0.8))   # 0.8초 멈춰서 두 화살표 확인
        self.move_camera(theta=-150 * DEGREES, run_time=1.2)   # 90° 회전 애니메이션
        win.play(Wait(0.4))   # 0.4초 멈추고 마무리
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 두 개의 3D 화살표를 배치해요.

- 흰색은 모든 기본값을 사용해요.
- 빨간색은 자루를 두껍게 하고(`thickness=0.08`) 원뿔을 키워서(`height=0.6`, `base_radius=0.18`), 원뿔을 따로 조절할 수 있다는 것을 한눈에 보여줘요.

그다음 `a.get_end()`가 흰색 화살표의 촉 좌표를 읽어 텍스트 라벨로 포맷하고, 촉 옆에 고정해요(`add_fixed_orientation_mobjects`는 방향만 고정하므로 텍스트가 항상 카메라를 향해요). 90° 회전하는 동안 라벨이 촉을 따라 프레임을 가로질러 움직여요.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-arrow3d.mp4" controls width="560"></video>

> 참고: `end`는 **화살표 촉**의 위치이지 자루의 끝이 아니에요. 그래서 원뿔이 `end`보다 조금 더 튀어나와요(원뿔 높이 `height`만큼). "A에서 B로" 향하게 하려면 B의 좌표를 `end`로 그대로 넘기면 돼요.

## Cone

```python
Cone(base_radius: float = 1, height: float = 1, direction: Vector3DLike = Z_AXIS, show_base: bool = False, v_range: tuple[float, float] = (0, TAU), u_min: float = 0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = False, **kwargs)
```

밑면 반지름과 높이로 정의되는 원뿔이에요(`Surface`의 서브클래스). 꼭짓점이 `direction` 방향을 향하며, `set_direction()`으로 방향을 바꾸고 `get_start()/get_end()`는 밑면 중심 / 꼭짓점을 반환해요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `base_radius` | `float` | `1` | 밑면 반지름. 양수를 **받을 수 있어요** |
| `height` | `float` | `1` | 밑면에서 꼭짓점까지의 높이 |
| `direction` | `Vector3DLike` | `Z_AXIS` | 꼭짓점 방향(원뿔이 이 방향으로 회전해요) |
| `show_base` | `bool` | `False` | 밑면 원판을 그릴지 여부. `True` / `False`를 **받을 수 있어요** |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | 방위각 범위. 부채꼴 모양 원뿔로 잘라낼 수 있어요(예: `(0, PI)`는 반 바퀴) |
| `u_min` | `float` | `0` | 꼭짓점에서의 반지름(>0이면 "잘린" 원뿔대가 돼요) |
| `checkerboard_colors` | `Iterable[...] \| False` | `False` | 체커보드 색상. `False`면 단색이에요 |
| `**kwargs` | `Any` | — | `Surface`로 전달돼요(`fill_color`, `resolution`, …) |

#### 예제: `Cone` 변형

왼쪽은 밑면 원판이 있는 표준 원뿔(`show_base=True`), 오른쪽은 `u_min=0.5`(윗부분 잘림) + `v_range=(0, PI)`(반 바퀴만)로 잘라낸 부채꼴 원뿔이에요.

```python
from real_time_manim import ThreeDScene, Cone, Text, \
    GREEN, GREY_B, YELLOW, PI, UP, DOWN, LEFT, RIGHT, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class ConeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩
        self.play = win.play   # move_camera는 내부적으로 self.play를 호출하므로 먼저 창에 연결해 두기
        title = Text("01b-cone", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정
        a = Cone(base_radius=1, height=2, show_base=True)   # 밑면 원판이 있는 표준 원뿔
        a.shift(LEFT * 2.5)   # 왼쪽에 배치
        b = Cone(base_radius=1, height=2, u_min=0.5, v_range=(0, PI))   # 윗부분 잘림 + 반 바퀴만
        b.set_color(GREEN)   # 색 변경: Surface 서브클래스는 "color=" 매개변수가 효과가 없으므로 생성 후 set_color를 호출해요
        b.shift(RIGHT * 2.5)   # 오른쪽에 배치
        tag1 = Text("show_base=True", font_size=24, color=GREY_B).next_to(a, DOWN)   # 왼쪽 아래 라벨
        tag2 = Text("u_min=0.5 v_range=(0,PI)", font_size=24, color=GREY_B).next_to(b, DOWN)   # 오른쪽 아래 라벨
        self.add(a, b, tag1, tag2)   # 두 원뿔과 라벨을 씬에 추가
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # 비스듬한 시점 설정
        win.play(Wait(0.8))   # 0.8초 멈춰서 모양 차이 확인
        self.move_camera(theta=-120 * DEGREES, run_time=1.2)   # 90° 회전 애니메이션
        win.play(Wait(0.4))   # 0.4초 멈추고 마무리
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 왼쪽에는 `show_base=True`로 밑면이 원판으로 막힌 표준 원뿔을 배치하고, 오른쪽은 세 가지를 한꺼번에 바꿔요.

- `u_min=0.5`가 꼭짓점을 평평하게 잘라 원뿔대로 만들어요.
- `v_range=(0, PI)`는 방위각을 반 바퀴만 생성해서 "반쪽만 잘라 열린 원뿔"이 돼요.
- 그리고 `.set_color(GREEN)`으로 초록색으로 바꿔요(`color=` 매개변수는 효과가 없어요. 아래 참고를 보세요).

90° 옆으로 회전하면 잘린 단면과 평평해진 윗면이 드러나요.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cone.mp4" controls width="560"></video>

> 참고:
>
> - `u_min > 0`은 원뿔의 꼭짓점을 잘라 원뿔대로 만들고, 위쪽에 반지름 `u_min`의 원형 구멍을 남겨요.
> - `v_range`를 자르고 나면 원뿔이 "열려" 있어서 안쪽이 그대로 보여요.
> - `direction`은 기본값이 `Z_AXIS`(꼭짓점 위쪽)이고, `RIGHT`를 넘기면 옆으로 눕혀요.
> - 색을 바꿀 때는 `Cone(..., color=GREEN)`이라고 **쓰지 마세요**. `Surface` 서브클래스는 면이 생성되기 전 생성 단계에서 `color=`를 흡수해 버려서 색이 적용되지 않아요(업스트림 동작이며 두 엔진 모두 동일해요). 올바른 방법은 생성 후 `.set_color(...)`를 호출하거나(예제처럼), `checkerboard_colors=False, fill_color=...`를 넘기는 거예요.

## Cylinder

```python
Cylinder(radius: float = 1, height: float = 2, direction: Vector3DLike = Z_AXIS, v_range: tuple[float, float] = (0, TAU), show_ends: bool = True, resolution: int | tuple[int, int] = (24, 24), **kwargs)
```

`direction`을 중심축으로 하는 원기둥이에요(`Surface`의 서브클래스). 기본적으로 위아래 뚜껑이 있고, `Line3D`의 기반 클래스예요. `set_direction()`과 `add_bases()`를 자주 사용해요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `radius` | `float` | `1` | 반지름 |
| `height` | `float` | `2` | 중심축 방향의 높이 |
| `direction` | `Vector3DLike` | `Z_AXIS` | 중심축 방향. `Z_AXIS`, `RIGHT` 같은 방향 벡터를 **받을 수 있어요** |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | 방위각 범위. 반쪽 원기둥도 가능해요(예: `(0, PI)`) |
| `show_ends` | `bool` | `True` | 위/아래 뚜껑을 그릴지 여부. `True` / `False`를 **받을 수 있어요** |
| `resolution` | `int \| tuple[int,int]` | `(24, 24)` | 샘플 해상도 |
| `**kwargs` | `Any` | — | `Surface`로 전달돼요 |

#### 예제: `Cylinder` 변형

왼쪽은 기본 원기둥(위아래 뚜껑 있음), 오른쪽은 `show_ends=False` + `v_range=(0, PI)`로 반 바퀴 벽 + `direction=RIGHT`로 수평으로 눕힌 형태예요.

```python
from real_time_manim import ThreeDScene, Cylinder, Text, \
    GREY_B, RED, YELLOW, PI, UP, DOWN, LEFT, RIGHT, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class CylinderDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩
        self.play = win.play   # move_camera는 내부적으로 self.play를 호출하므로 먼저 창에 연결해 두기
        title = Text("01b-cylinder", font_size=34, color=YELLOW).to_edge(UP)   # 예제 제목
        self.add_fixed_in_frame_mobjects(title)   # 제목을 화면에 고정
        a = Cylinder(radius=0.8, height=2.5)   # 위아래 뚜껑이 있는 기본 원기둥
        a.shift(LEFT * 2.5)   # 왼쪽에 배치
        b = Cylinder(radius=0.8, height=2.5, show_ends=False, v_range=(0, PI),   # 뚜껑 없음 + 반 바퀴 벽
                     direction=RIGHT)   # 중심축을 수평으로
        b.set_color(RED)   # 색 변경: Surface 서브클래스는 "color=" 매개변수가 효과가 없으므로 생성 후 set_color를 호출해요
        b.shift(RIGHT * 2.5 + UP * 0.4)   # 오른쪽에 조금 높게 배치
        tag1 = Text("show_ends=True", font_size=24, color=GREY_B).next_to(a, DOWN)   # 왼쪽 아래 라벨
        tag2 = Text("half + no ends + direction", font_size=24, color=GREY_B).next_to(b, DOWN)   # 오른쪽 아래 라벨
        self.add(a, b, tag1, tag2)   # 두 원기둥과 라벨을 씬에 추가
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 비스듬한 시점 설정
        win.play(Wait(0.8))   # 0.8초 멈춰서 모양 차이 확인
        self.move_camera(theta=-135 * DEGREES, run_time=1.2)   # 90° 회전 애니메이션
        win.play(Wait(0.4))   # 0.4초 멈추고 마무리
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 왼쪽은 기본값의 원기둥이에요(`show_ends=True`, 위아래가 막힌 속이 찬 관). 오른쪽은 세 가지를 바꿔요.

- `show_ends=False`가 뚜껑을 없애요.
- `v_range=(0, PI)`는 반 바퀴 벽만 남겨서 홈통 모양의 반쪽 원기둥이 돼요.
- `direction=RIGHT`가 중심축을 수직에서 수평으로 눕혀요.

마지막으로 `.set_color(RED)`가 빨간색으로 바꿔요. 90° 회전하면 열린 쪽에서 벽의 안쪽이 보여요.

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cylinder.mp4" controls width="560"></video>

> 참고:
>
> - `direction`은 **중심축 방향**을 바꿔요. `RIGHT`를 넘기면 `height`가 x축 방향으로 측정되므로, 계속 수직 높이로 생각하면 안 돼요.
> - `Cylinder`는 `Line3D`의 기반 클래스이므로, `Line3D`의 모든 매개변수(`thickness`는 사실 `radius`예요)가 여기에서 상속돼요.
> - 색 변경은 `Cone`과 같아요. `color=` 매개변수는 효과가 없고(체커보드 면에 덮어써져요, 업스트림 동작), 생성 후 `.set_color(...)`를 호출해야 해요.

---

관련: [기본 3D 객체 (1)](01-Basic-3D-Objects.md) · [곡면](02-Surfaces.md)