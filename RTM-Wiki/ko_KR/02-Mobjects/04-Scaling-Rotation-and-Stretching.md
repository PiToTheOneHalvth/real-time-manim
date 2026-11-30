# 확대/축소, 회전, 늘이기

객체를 균일하게 확대/축소하고, 회전시키고, 뒤집고, 한 차원을 따라 늘입니다. 아래의 모든 메서드는 `self`를 반환하며 체이닝할 수 있습니다.

## 매개변수

### scale

```python
def scale(scale_factor: float, *, about_point: Point3DLike | None = None,
          about_edge: Vector3DLike | None = None) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `scale_factor` | `float` | — | 확대/축소 배율. **허용** `0<\|a\|<1` (축소), `>1` (확대), 그리고 **음수 값은 뒤집습니다** |
| `about_point` | point or `None` (keyword) | `None` | 어느 점을 기준으로 확대/축소할지; `None`이면 자신의 중심 사용 |
| `about_edge` | vector or `None` (keyword) | `None` | 어느 모서리를 기준으로 확대/축소할지 (예: `DOWN`은 아래쪽 모서리를 고정) |

> **반환값**: `self`. `about_point` / `about_edge`는 **반드시 키워드로 전달**해야 합니다; 둘 다 주어지면 `about_point`가 우선합니다.

#### 예제: `scale`의 세 가지 기준점

파란 정사각형은 먼저 자신의 중심을 기준으로 1.6배 확대되고, 빨간 점을 기준으로 축소되며(점은 그대로 유지), 마지막으로 아래쪽 모서리를 기준으로 확대됩니다(아래쪽 모서리는 고정).

```python
from real_time_manim import Scene, Square, Dot, \
    BLUE, RED, UP, DOWN, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScaleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        sq = Square(color=BLUE, side_length=1.6, fill_opacity=0.5)   # 파란 정사각형
        anchor = Dot(color=RED, radius=0.08).move_to(RIGHT * 2.5)   # 확대/축소 기준점을 표시하는 마커
        self.add(sq, anchor)   # 씬에 추가합니다
        win.play(sq.animate.scale(1.6), run_time=0.6)   # 기본적으로 자신의 중심을 기준으로 확대됩니다
        win.play(sq.animate.scale(0.6, about_point=RIGHT * 2.5), run_time=0.6)   # 빨간 점을 기준으로 확대/축소: 점의 위치는 변하지 않습니다
        win.play(sq.animate.scale(1.8, about_edge=DOWN), run_time=0.6)   # 아래쪽 모서리를 기준으로 확대/축소: 아래쪽 모서리가 고정됩니다
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 파란 정사각형이 세 단계로 확대/축소되고, 빨간 점은 "기준점"을 표시하는 시각적 마커입니다.

- 첫 번째 단계는 인자를 추가하지 않고 **자신의 중심**을 기준으로 1.6배 확대합니다.
- 두 번째, `about_point=RIGHT * 2.5`는 빨간 점을 기준으로 0.6배 축소합니다 — 점은 움직이지 않고 정사각형이 점 쪽으로 줄어듭니다.
- 세 번째, `about_edge=DOWN`은 아래쪽 모서리를 기준으로 1.8배 확대하여 아래쪽 모서리가 고정된 채 정사각형이 위로 자랍니다.

세 기준점의 차이가 화면에서 분명합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-scale.mp4" controls width="560"></video>

> 참고: 음수 `scale_factor`는 "확대/축소 + 뒤집기"를 수행하여 사실상 음의 방향으로 확대/축소합니다; 일반적으로 뒤집기를 원하면 `flip`이 더 직접적입니다. `scale`은 순수 기하 변환이므로 획 두께가 **두꺼워지지 않습니다** (선 두께도 조절하려면 `scale_stroke` 같은 것을 사용하거나 나중에 `stroke_width`를 조정하세요).

### rotate / rotate_about_origin

```python
def rotate(angle: float, axis: Vector3DLike = OUT, *,
           about_point: Point3DLike | None = None,
           about_edge: Vector3DLike | None = None,
           **kwargs: Any) -> Self
def rotate_about_origin(angle: float, axis: Vector3DLike = OUT) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `angle` | `float` | — | 라디안. **허용** `PI / 2`, `90 * DEGREES` (둘은 동일) |
| `axis` | vector | `OUT` | 회전축 방향; 평면 내 2D 회전은 기본 `OUT`을 사용하며 **3D 회전**에만 축을 변경합니다 |
| `about_point` | point or `None` (keyword) | `None` | 어느 점을 기준으로 회전할지; `None`이면 자신의 중심 사용 |
| `about_edge` | vector or `None` (keyword) | `None` | 어느 모서리를 기준으로 회전할지 |
| `**kwargs` | `Any` | — | 기본 `Mobject.rotate`는 이 키워드를 무시합니다; 하지만 `Square`/`Circle` 같은 실제 클래스는 `VMobject.rotate`를 거치는데, 이는 **`**kwargs` 매개변수가 없으므로** 추가 키워드 인자가 있으면 즉시 `TypeError`가 발생합니다 |

> **반환값**: `self`. `rotate_about_origin(angle, axis)`는 `rotate(angle, axis, about_point=ORIGIN)`과 동일합니다 — 자신의 중심이 아닌 **씬 원점**을 기준으로 회전합니다.

#### 예제: `rotate`와 `Rotate` 애니메이션의 차이

직사각형은 먼저 `animate.rotate`로 90° 회전하고(이것은 연속 회전이 아니라 보간입니다), 주어진 점을 기준으로 60° 회전한 다음, `Rotate` 애니메이션으로 180° 연속 회전하고, 마지막으로 `rotate_about_origin`으로 원점을 기준으로 90° 회전합니다.

```python
from real_time_manim import Scene, Rectangle, \
    GREEN, UP, LEFT, DEGREES, FadeIn, Rotate
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        rect = Rectangle(width=2.4, height=1.0, color=GREEN, fill_opacity=0.5)   # 직사각형: 회전할 때 보기 쉽습니다
        self.add(rect)   # 씬에 추가합니다
        win.play(rect.animate.rotate(90 * DEGREES), run_time=0.6)   # 자신의 중심을 기준으로 90° 회전 (라디안 = 90*DEGREES)
        win.play(rect.animate.rotate(60 * DEGREES, about_point=LEFT * 2), run_time=0.6)   # 주어진 점을 기준으로 회전
        win.play(Rotate(rect, angle=180 * DEGREES), run_time=0.8)   # "animate.rotate"는 보간만 합니다; 연속 회전은 Rotate 애니메이션을 사용하세요
        win.play(rect.animate.rotate_about_origin(90 * DEGREES), run_time=0.6)   # 씬 원점 (0, 0, 0)을 기준으로 회전
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 녹색 직사각형이 네 단계를 거칩니다.

- `animate.rotate(90°)`는 자신의 중심을 기준으로 회전합니다 (화면에 보이는 것은 "가로지르는 페이드" 보간으로, 중간 프레임이 눌려 보이지 실제 회전 동작이 아닙니다!).
- `about_point=LEFT * 2`는 왼쪽 점을 기준으로 60° 회전하여 부채꼴을 그립니다.
- `Rotate(rect, angle=180°)`는 **애니메이션 클래스**이며 화면에서 반원을 연속적으로 회전합니다.
- 마지막으로 `rotate_about_origin(90°)`는 프레임 중앙의 원점을 기준으로 90° 회전시킵니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-rotate.mp4" controls width="560"></video>

> 참고: `.animate.rotate(...)`는 **회전된 상태로 보간**할 뿐이며(점 대 점 선형 전환, 중간 프레임 붕괴), 각도만큼 연속적으로 회전하지 않습니다; 실제 회전은 `Rotate` / `Rotating` 애니메이션 클래스를 사용하세요. `axis`는 3D 매개변수이며 2D에서 변경해도 보통 시각적 효과가 없습니다(예외: `RIGHT` 축 기준 180°는 위아래 뒤집기와 동일, `flip` 참조).

### flip

```python
def flip(axis: Vector3DLike = UP, *, about_point: Point3DLike | None = None,
         about_edge: Vector3DLike | None = None) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `axis` | vector | `UP` | 뒤집기 축(그 축을 기준으로 180° 회전). `UP`(수직 축) = **좌우** 뒤집기, `RIGHT`(수평 축) = **상하** 뒤집기 — 직관에 반함 |
| `about_point` | point or `None` (keyword) | `None` | 뒤집기 기준점; `None`이면 자신의 중심 사용 |
| `about_edge` | vector or `None` (keyword) | `None` | 뒤집기 기준 모서리 |

> **반환값**: `self`. 구현은 단순히 `rotate(PI, axis, ...)`입니다 — `axis`를 기준으로 180° 회전하므로 `axis`는 **회전축**이지 "뒤집을 모서리"가 아닙니다.

#### 예제: `flip`의 두 축 방향

오른쪽은 높고 왼쪽은 낮은 선: `axis=UP`은 좌우 뒤집기(높은 쪽이 왼쪽, 낮은 쪽이 오른쪽)로 바꾸고, `axis=RIGHT, about_point=RIGHT * 2`는 오른쪽 기준점을 중심으로 위아래 뒤집기하여 다시 높은 쪽이 오른쪽, 낮은 쪽이 왼쪽이 됩니다.

```python
from real_time_manim import Scene, Line, \
    YELLOW, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlipDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        s = Line(LEFT * 2, RIGHT * 2 + UP * 1.2, color=YELLOW)   # 오른쪽은 높고 왼쪽은 낮은 선: 뒤집기가 보기 쉽습니다
        self.add(s)   # 씬에 추가합니다
        win.play(s.animate.flip(axis=UP), run_time=0.6)   # 수직 축 기준 180° 회전 = 좌우 뒤집기
        win.play(s.animate.flip(axis=RIGHT, about_point=RIGHT * 2), run_time=0.6)   # 수평 축 기준 180° 회전 = 위아래 뒤집기, 기준점은 오른쪽
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 오른쪽은 높고 왼쪽은 낮은 노란 선이 "화살표" 역할을 합니다 — `flip(axis=UP)`은 수직 축 기준 180° 뒤집어서 선이 높은 쪽 왼쪽/낮은 쪽 오른쪽이 됩니다 (**좌우** 교체); 그런 다음 `flip(axis=RIGHT, about_point=RIGHT * 2)`는 수평 축 기준 180° 뒤집기로 기준점이 오른쪽이므로 선이 다시 높은 쪽 오른쪽/낮은 쪽 왼쪽으로 돌아가지만, 기준점이 오른쪽이라 전체 선이 오른쪽으로 치우칩니다. 두 단계가 "축이 회전축임"을 명확히 보여줍니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-flip.mp4" controls width="560"></video>

> 참고: `axis=UP`은 **좌우** 뒤집기이고 `axis=RIGHT`는 **상하** 뒤집기입니다 — "`axis`가 가리키는 모서리가 뒤집힌다"고 읽지 마세요; 그것은 회전축입니다(수직 축 기준 반원 회전은 자연히 좌우를 바꿉니다). 텍스트를 반사(수직으로 뒤집기)하려면 `flip(axis=RIGHT)`을 사용하세요.

### stretch / stretch_about_point

```python
def stretch(factor: float, dim: int, *, about_point: Point3DLike | None = None,
            about_edge: Vector3DLike | None = None) -> Self
def stretch_about_point(factor: float, dim: int, point: Point3DLike) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `factor` | `float` | — | 해당 방향으로의 늘이기 배율 (가로세로비를 유지하지 않음) |
| `dim` | `int` | — | **오직** `0`=x, `1`=y, `2`=z |
| `about_point` | point or `None` (keyword) | `None` | 기준점; `None`이면 자신의 중심 사용 |
| `about_edge` | vector or `None` (keyword) | `None` | 기준 모서리 |
| `point` | point | — | `stretch_about_point` 전용: 고정될 점 (위치 인자 형태) |

> **반환값**: `self`. `stretch_about_point(factor, dim, point)`는 `stretch(factor, dim, about_point=point)`의 위치 인자 형태입니다. 이는 `stretch_to_fit_width` 같은 메서드의 기반입니다.

#### 예제: `stretch`를 이용한 단일 차원 늘이기

보라색 정사각형은 먼저 수평으로 2.2배 늘어나고, 원점을 기준으로 수직으로 절반으로 줄어들며, 마지막으로 `stretch_about_point`로 왼쪽 끝을 고정한 채 오른쪽으로 늘어납니다.

```python
from real_time_manim import Scene, Square, \
    PURPLE, UP, DOWN, ORIGIN
from real_time_manim.vulkan_bind import MLWindow, Wait

class StretchDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        sq = Square(color=PURPLE, side_length=1.4, fill_opacity=0.5)   # 보라색 정사각형
        self.add(sq)   # 씬에 추가합니다
        win.play(sq.animate.stretch(2.2, 0), run_time=0.6)   # 수평으로만 늘이기: dim=0
        win.play(sq.animate.stretch(0.5, 1, about_point=ORIGIN), run_time=0.6)   # dim=1 축소, 원점 기준
        win.play(sq.animate.stretch_about_point(1.8, 0, sq.get_left()), run_time=0.6)   # 오른쪽으로 늘이기, 왼쪽 끝 고정
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 보라색 정사각형이 한 번에 한 차원씩 늘어납니다 — `stretch(2.2, 0)`는 x만 2.2배 확대되어 납작한 막대가 됩니다; `stretch(0.5, 1, about_point=ORIGIN)`는 **원점**을 기준으로 y를 절반으로 축소하여 정사각형의 아래쪽 모서리가 올라옵니다; `stretch_about_point(1.8, 0, sq.get_left())`는 왼쪽 모서리를 고정점으로 사용하여 오른쪽으로 늘여 정사각형의 왼쪽 끝이 제자리에 고정됩니다. 전체적으로 한 차원만 움직이고 다른 차원은 완벽히 고정되어 있습니다 — 이것이 `scale`과의 본질적인 차이입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-stretch.mp4" controls width="560"></video>

> 참고: `stretch`는 **가로세로비를 유지하지 않으며**, `scale`은 유지합니다; "너비가 5가 되도록" 같은 목표 크기 조정에는 `stretch_to_fit_width` / `scale_to_fit_width`을 사용하세요 (참조: [04b-Scaling-Rotation-and-Stretching-Advanced](04b-Scaling-Rotation-and-Stretching-Advanced.md)). `dim`은 절대 축(`0`/`1`/`2`)이므로 회전된 객체를 늘이면 여전히 월드 좌표 축을 따라 잡아당겨 왜곡됩니다.

---

관련: [확대/축소, 회전, 늘이기 (고급)](04b-Scaling-Rotation-and-Stretching-Advanced.md) · [위치 지정](02-Positioning.md)