# 업데이터 애니메이션 클래스 (`Scene.play`로 직접 재생)

`Scene.play`에 전달할 수 있는 세 가지 업데이터 애니메이션: 시작과 끝이 있는 콜백 스타일 애니메이션입니다.

## 매개변수

### UpdateFromFunc

```python
def UpdateFromFunc(mobject: Mobject, update_function: Callable[[Mobject], Any],
                   suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 구동되는 객체 (애니메이션 동안 씬에 나타납니다) |
| `update_function` | `Callable[[Mobject], Any]` | — | 매 프레임마다 `mobject`를 전달받는 함수 `f(mob)` |
| `suspend_mobject_updating` | `bool` | `False` | 애니메이션 중에 객체의 **기존** 업데이터를 일시 중지할지 여부 |
| `**kwargs` | `Any` | — | `Animation`으로 전달됩니다 (`run_time=`, `rate_func=`, …) |

> **반환값**: `Animation`. `play`의 **전체 지속 시간** 동안 `update_function(mobject)`을 반복적으로 호출합니다. `add_updater`와의 차이점: 이것은 **유한 애니메이션**입니다 (`run_time`이 끝나면 중지됨). 반면 업데이터는 영구적으로 유지됩니다.

#### 예제: 점을 따라가는 표시기

노란색 점이 화면을 가로지릅니다. 두 번째 play에서 점이 뒤로 이동하고 `UpdateFromFunc(lab, follow)`가 라벨을 **점 바로 위에** 유지하면서 실시간으로 x 좌표를 표시합니다. 애니메이션이 끝나자마자 콜백이 중지됩니다.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateFromFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        dot = Dot(color=YELLOW, radius=0.12).shift(LEFT * 4.0)   # 노란색 점
        lab = DecimalNumber(0, num_decimal_places=2, color=WHITE).scale(0.7)   # 표시 라벨
        lab.to_edge(UP, buff=0.5)   # 먼저 맨 위에 배치
        self.add(dot, lab)   # 씬에 추가

        def follow(m):   # 애니메이션 중 매 프레임 호출: 라벨을 점 위에 고정하고 점의 x 좌표 표시
            m.move_to(dot.get_center() + UP * 1.2)
            m.set_value(round(float(dot.get_x()), 2))
        cap = Text("no UpdateFromFunc yet: dot moves, readout stays", font_size=24,
                   color=GREY_B).to_edge(DOWN)   #pass 1: deliberately not hooked up; the readout is dead
        self.add(cap)
        win.play(dot.animate.shift(RIGHT * 8.0), run_time=2.0)   #dot crosses the screen (label not hooked up yet)
        cap.become(Text("with UpdateFromFunc: readout refreshes every frame", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        win.play(UpdateFromFunc(lab, follow), dot.animate.shift(LEFT * 8.0), run_time=2.0)   #driven every frame for the whole animation
        win.play(Wait(1.6))   #wait 2.5s

        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 노란색 점은 먼저 자체적으로 화면을 가로지릅니다 (라벨은 여전히 맨 위에 고정되어 움직이지 않습니다).

두 번째 `play`는 두 개의 애니메이션을 동시에 실행합니다 — 점이 뒤로 이동하는 동안 `UpdateFromFunc(lab, follow)`가 **전체 1.2초 동안** 매 프레임마다 `follow`를 호출하여 라벨을 점 위로 이동시키고 x 좌표를 출력합니다 (숫자가 실시간으로 스크롤됩니다).

`run_time`이 다 되자마자 콜백이 자동으로 중지되고 라벨은 마지막 프레임이 남긴 위치에 머무릅니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_func.mp4" controls width="560"></video>

> 참고: `add_updater`와 둘 중 하나를 선택하세요 — "영원히 따라가기"에는 업데이터를, "하나의 애니메이션 동안만 따라가기"에는 `UpdateFromFunc`을 사용하세요.
>
> 구동되는 객체는 자동으로 씬에 추가됩니다 (먼저 `add`할 필요 없음); `suspend_mobject_updating=True`는 콜백 중에 자체 업데이터를 억제하여 충돌하지 않게 합니다.

### UpdateFromAlphaFunc

```python
def UpdateFromAlphaFunc(mobject: Mobject, update_function: Callable[[Mobject, Any], Any],
                        suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 구동되는 객체 |
| `update_function` | `Callable[[Mobject, Any], Any]` | — | 시그니처는 `func(mobject, alpha)`이며, 여기서 `alpha`는 `rate_func` 이후의 0→1 진행도입니다 |
| `suspend_mobject_updating` | `bool` | `False` | 애니메이션 중에 객체의 기존 업데이터를 일시 중지할지 여부 |
| `**kwargs` | `Any` | — | `Animation`으로 전달됩니다 |

> **반환값**: `Animation`. 진행도에 따라 **정확히 보간하는** 사용자 정의 애니메이션을 위한 `UpdateFromFunc`의 하위 클래스입니다 — 콜백이 추가 `alpha`를 받으므로 색상 그라디언트나 위치 매핑과 같은 **결정적** 변환을 수행할 수 있습니다.

#### 예제: 진행도에 따른 보간

파란색 사각형이 1초 동안 중앙에서 오른쪽으로 이동하면서 색상이 `alpha`에 따라 파란색에서 빨간색으로 보간됩니다 — 진행도 자체는 `alpha` 인자에서 나오며 매 프레임마다 확정된 값입니다.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateAlphaDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.7)   # 파란색 사각형
        self.add(sq)   # 씬에 추가
        start = sq.get_center().copy()   # 시작점 기억

        def morph(m, alpha):   # 진행도에 따라 보간: 색상 파란색→빨간색, 오른쪽으로 이동
            m.set_color(interpolate_color(BLUE, RED, alpha))
            m.move_to(start + alpha * RIGHT * 3.0)

        win.play(UpdateFromAlphaFunc(sq, morph, suspend_mobject_updating=False), run_time=1.7)   # alpha는 rate_func 이후 0→1로 진행
        win.play(Wait(1.6))   # 1.6초 일시 정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 사각형의 `morph(m, alpha)`가 받는 `alpha`는 **`rate_func` 이후의 진행도**입니다 (기본적으로 ease-in-out, 0→1) — 색상은 `interpolate_color(BLUE, RED, alpha)`를 통해 선형적으로 보간되고 위치는 `start + alpha * RIGHT * 3.0`을 통해 선형적으로 매핑됩니다.

1초 애니메이션 동안 두 가지가 정확히 보조를 맞춥니다: 절반 지점에서 색상이 정확히 보라색으로 가는 중간입니다. 이것이 "하나의 콜백으로 여러 속성을 구동"하는 가장 짧은 경로입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_alpha.mp4" controls width="560"></video>

> 참고:
>
> - `alpha`는 이미 `rate_func`를 거쳤습니다 — 등속을 원하면 `rate_func=linear`를 전달하세요.
> - 콜백이 하는 일은 **alpha의 순수 함수여야 합니다** (같은 alpha는 같은 상태를 제공), 그렇지 않으면 재생이 반복 프레임 사이에서 점프합니다.
> - 증분 변환 (예: 프레임당 5° 회전)은 `UpdateFromFunc` + `dt` 또는 업데이터를 사용해야 합니다.

### MaintainPositionRelativeTo

```python
def MaintainPositionRelativeTo(mobject: Mobject, tracked_mobject: Mobject,
                               **kwargs: Any) -> Animation
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 상대 위치가 유지되는 객체 |
| `tracked_mobject` | `Mobject` | — | 추적되는 기준 객체 |
| `**kwargs` | `Any` | — | `Animation`으로 전달됩니다 |

> **반환값**: `Animation`. 애니메이션 동안 `mobject`의 위치를 `tracked_mobject`에 대해 상대적으로 유지합니다 (초기 오프셋이 기록되고 매 프레임마다 따라갑니다).

#### 예제: 위성과 그 기준

작은 보라색 원이 먼저 녹색 사각형 위에 놓여 있습니다. `MaintainPositionRelativeTo(sat, ref)`를 사각형의 오른쪽 이동과 함께 재생하면 오프셋이 유지되어 원이 위성처럼 따라 이동합니다.

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class MaintainDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        ref = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   # 기준 사각형
        sat = Circle(color=PURPLE, radius=0.35)   # 위성
        sat.next_to(ref, UP, buff=0.25)   # 먼저 기준 위에 스냅: 이것이 유지할 상대 위치
        self.add(ref, sat)   # 씬에 추가
        win.play(MaintainPositionRelativeTo(sat, ref), ref.animate.shift(RIGHT * 7.0), run_time=2.0)   # 상대 위치 유지: 함께 이동
        win.play(Wait(1.6))   # 1.6초 일시 정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 보라색 원은 먼저 `next_to`를 사용하여 녹색 사각형 바로 위에 놓입니다 — 그 초기 오프셋이 기억되는 "상대 위치"입니다.

같은 `play`에서 사각형이 오른쪽으로 7 단위 이동하고 `MaintainPositionRelativeTo(sat, ref)`가 매 프레임마다 보라색 원을 그 오프셋과 동기화하여 사각형과 함께 날아가는 위성처럼 보이게 합니다. `run_time`이 끝나면 바인딩이 해제되고 원은 제자리에 머무릅니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-maintain.mp4" controls width="560"></video>

> 참고: 상대 위치는 **애니메이션이 시작될 때** 기록됩니다 — 재생 전에 위치를 설정하세요.
>
> 애니메이션이 끝나면 바인딩이 자동으로 해제됩니다 (영구적인 따라가기가 아님). 영구적인 따라가기를 원하면 `add_updater(lambda m: m.move_to(ref.get_center() + offset))` 또는 `always`를 사용하세요.

---

관련: [업데이터](08-업데이터-Mobject의-메서드.md) | [업데이터 유틸리티](08b-업데이터-유틸리티-모듈-레벨.md) | [ValueTracker](10-ValueTracker-애니메이션-가능한-숫자.md)