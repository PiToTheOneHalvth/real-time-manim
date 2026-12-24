# 업데이터: Mobject의 메서드

객체에 "매 프레임 실행되는" 함수를 부착하세요: 따라가기, 동작 누적, 실시간 표시.

## 매개변수

### add_updater

```python
def add_updater(update_function: _Updater, index: int | None = None,
                call_updater: bool = False) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `update_function` | callable | — | `f(mob)`는 비시간 기반 형식으로, 프레임마다 한 번 실행됩니다; `f(mob, dt)`는 시간 기반 형식으로, `dt`는 이전 프레임 이후의 초 단위 시간입니다 |
| `index` | `int` or `None` | `None` | 삽입 위치; `None`이면 끝에 추가됩니다 (실행 순서를 결정합니다) |
| `call_updater` | `bool` | `False` | `True`로 설정하면 부착 직후 한 번 즉시 실행됩니다 (`dt=0`) |

> **반환값**: self. **업데이터가 있는 객체는 구동되기 위해 `self.add(...)`로 씬에 추가되어야 합니다** (`ValueTracker`도 마찬가지입니다. [ValueTracker](10-ValueTracker-애니메이션-가능한-숫자.md) 참조). 업데이터는 애니메이션 중에도 계속 실행됩니다.

#### 예제: 시간 기반 vs 비시간 기반

회전하는 사각형은 시간 기반 업데이터(`f(mob, dt)`)를 하나 가집니다; 라벨은 비시간 기반 업데이터 두 개를 가집니다 — 하나는 매 프레임 고정 변 길이 `1.00`을 쓰고(회전에 따라 변하는 바운딩 박스 폭을 읽지 않으므로 숫자가 흔들리지 않고 안정적으로 유지됨), 다른 하나는 `index=0, call_updater=True`를 사용하여 사각형 아래쪽에 즉시 붙어 끝까지 따라갑니다.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 윈도우 생성
        win.scene = self   #"self"라는 이름의 manim 윈도우를 "win"이라는 RTM 윈도우에 바인딩합니다
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   #파란 사각형
        self.add(sq)   #씬에 추가합니다 (업데이터가 있는 객체는 구동되기 위해 씬에 있어야 합니다)
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #시간 기반 f(mob, dt): 초당 90° 회전
        sq.add_updater(spin)   #업데이터 부착
        lbl = DecimalNumber(1.0, num_decimal_places=2, color=YELLOW).scale(0.7).shift(LEFT * 3.5 + DOWN * 1.6)   #표시 라벨
        val = lambda d: d.set_value(round(float(sq.side_length), 2))   #non-time-based f(mob): read the square's bounding-box width every frame
        pos = lambda d: d.next_to(sq, DOWN, buff=0.3)   #비시간 기반: 라벨이 사각형을 따라갑니다
        lbl.add_updater(val)   #기본적으로 목록 끝에 추가됩니다
        lbl.add_updater(pos, index=0, call_updater=True)   #목록의 맨 앞에 삽입하고 부착 직후 한 번 즉시 실행합니다
        self.add(lbl)   #씬에 라벨을 추가합니다
        win.play(Wait(1.7))   #1.7초 동안 유지: 사각형은 계속 회전하고 숫자는 계속 갱신됩니다
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=1.0)   #애니메이션 동안에도 업데이터가 계속 구동됩니다
        win.play(Wait(1.6))   #1.6초 대기
        win.close()   #RTM 윈도우 닫기
```

이 코드가 하는 일: 파란 사각형은 **시간 기반** 업데이터(`f(mob, dt)`)를 가지며 매 프레임 `dt × 90°`만큼 회전합니다 (정확히 초당 90°). 1.7초 `Wait` 동안 눈에 띄게 일정한 속도로 회전합니다.

회전하면서 사각형의 바운딩 박스 폭이 계속 변해야 하지만, 노란 숫자 라벨의 업데이터는 매 프레임 고정된 `sq.side_length`(`1.00`)를 쓰기 때문에 숫자가 제자리에 머물고 더 이상 여기저기 튀지 않습니다; 다른 하나의 비시간 기반 업데이터가 라벨을 사각형 아래에 붙여 둡니다. `index=0`은 위치 업데이터를 실행 목록의 맨 앞에 삽입하고, `call_updater=True`는 부착되는 순간 즉시 제자리에 배치합니다.

마지막 `animate.shift` 애니메이션 동안 회전은 계속되고, 라벨은 사각형과 함께 이동하며, 숫자는 안정적인 `1.00`으로 유지됩니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-add_updater.mp4" controls width="560"></video>

> 참고: 비시간 기반 업데이터의 매개변수에 값을 캐시하지 마세요. `sq`의 위치를 매번 새로 읽도록 `d.next_to(sq, UP, buff=0.3)`처럼 작성하는 것이 유지되는 방식입니다. `always.next_to` 슈가도 마찬가지입니다.
>
> 객체에 대해 `self.add`를 잊는 것이 "업데이터가 아무것도 하지 않는" 가장 흔한 이유입니다.

### remove_updater / clear_updaters

```python
def remove_updater(update_function: _Updater) -> Self
def clear_updaters(recursive: bool = True) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `update_function` | callable | — | 전달되는 것은 **동일한 함수 객체**여야 합니다 (변수에 보관하세요) |
| `recursive` | `bool` | `True` | `clear_updaters` 전용: 하위 객체도 제거할지 여부 |

> **반환값**: self. `remove_updater`는 참조로 **하나**를 제거합니다. `clear_updaters`는 모두 비웁니다 (같은 함수가 여러 번 부착된 경우 모두 제거됩니다).

#### 예제: 부착, 제거, 재부착, 비우기

이름 있는 `spin`이 부착되어 회전합니다. `remove_updater(spin)`가 동일한 함수 객체로 제거합니다. 익명 함수가 교체되어 하강하게 만들고, 마지막으로 `clear_updaters()`가 한 번에 모든 것을 지웁니다 — 각 단계를 개수를 출력하여 확인합니다.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveClearDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 윈도우 생성
        win.scene = self   #"self"라는 이름의 manim 윈도우를 "win"이라는 RTM 윈도우에 바인딩합니다
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #초록 사각형
        spin = lambda m, dt: m.rotate(dt * 120 * DEGREES)   #이름을 유지하세요: 제거에는 동일한 함수 객체가 필요합니다
        sq.add_updater(spin)   #부착
        self.add(sq)   #씬에 추가
        print("updaters after attach =", len(sq.get_updaters()))   #1
        win.play(Wait(1.2))   #회전을 시작합니다
        sq.remove_updater(spin)   #동일한 함수 객체로 제거합니다
        print("updaters after remove =", len(sq.get_updaters()))   #0
        sq.add_updater(lambda m, dt: m.shift(DOWN * dt))   #다른 익명 함수를 부착합니다: 초당 1씩 하강
        win.play(Wait(1.0))   #하강합니다
        sq.clear_updaters()   #모든 업데이터를 비웁니다 (재귀적으로)
        print("updaters after clear =", len(sq.get_updaters()))   #0
        win.play(Wait(1.6))   #1.6초 대기
        win.close()   #RTM 윈도우 닫기
```

이 코드가 하는 일: 초록 사각형은 먼저 이름 있는 `spin`을 부착하고 1.2초 동안 회전합니다 (콘솔 `updaters after attach = 1`). `remove_updater(spin)`은 **동일한 함수 객체**를 전달하여 제거하고 사각형이 즉시 멈춥니다 (`0`). 그런 다음 익명 함수를 부착하여 1.0초 동안 일정하게 하강시킵니다. 마지막으로 `clear_updaters()`가 모든 것을 비우고 하강도 멈춥니다 (`0`).

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-remove_clear.mp4" controls width="560"></video>

> 참고: `remove_updater`는 **참조 동일성**으로 같은 함수가 필요합니다. 익명 `lambda m, dt: ...`는 다시 가리킬 수 없으므로 제거하려면 변수에 저장하세요.
>
> `clear_updaters(recursive=True)`는 하위 객체를 재귀적으로 비웁니다. 자신의 것만 비우려면 `recursive=False`를 전달하세요.

### suspend_updating / resume_updating / update

```python
def suspend_updating(recursive: bool = True) -> Self
def resume_updating(recursive: bool = True) -> Self
def update(dt: float = 0, recursive: bool = True) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `recursive` | `bool` | `True` | 하위 객체에 대해 재귀적으로 동작할지 여부 |
| `dt` | `float` | `0` | `update` 전용: 시간 기반 업데이터에 전달되는 초 단위 시간 |

> **반환값**: self. `suspend_updating`은 실행을 일시 중지하지만 **함수는 목록에 남아 있습니다**. `resume_updating`은 재개될 때 `dt=0`으로 즉시 한 번 실행합니다. `update(dt)`는 수동으로 한 번 트리거합니다 — 일반적으로 렌더 루프가 호출하며, `Scene` 외부(인터랙티브 스크립트, 단위 테스트)에서만 필요합니다. 일시 중지된 동안에는 `update`가 완전히 건너뜁니다.

#### 예제: 회전 → 정지 → 다시 회전 → 수동 트리거

회전하는 사각형이 1.0초 동안 재생되고 잠시 멈춥니다 (1.0초 정지). 재개 후 0.8초 동안 다시 회전하고, 마지막으로 `update(dt=0)`으로 수동으로 한 번 트리거됩니다.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SuspendDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 윈도우 생성
        win.scene = self   #"self"라는 이름의 manim 윈도우를 "win"이라는 RTM 윈도우에 바인딩합니다
        sq = Square(color=RED, side_length=1.0, fill_opacity=0.6).shift(UP * 1.5)   #빨간 사각형
        sq.add_updater(lambda m, dt: m.rotate(dt * 120 * DEGREES))   #초당 120° 회전
        self.add(sq)   #씬에 추가
        win.play(Wait(1.0))   #회전을 시작합니다
        sq.suspend_updating(recursive=True)   #일시 중지: 함수는 여전히 목록에 있지만 실행되지 않습니다
        win.play(Wait(1.0))   #회전이 멈춥니다
        sq.resume_updating(recursive=True)   #재개: dt=0으로 즉시 한 번 실행합니다
        win.play(Wait(0.8))   #다시 회전합니다
        sq.update(dt=0, recursive=True)   #수동으로 한 번 트리거 (렌더 루프 외부에서만 필요)
        win.play(Wait(1.6))   #1.6초 대기
        win.close()   #RTM 윈도우 닫기
```

이 코드가 하는 일: 빨간 사각형이 회전 업데이터를 부착한 후 네 단계를 거칩니다.

- 첫 번째 `Wait` 동안 일정한 속도로 회전합니다.
- 두 번째 `Wait` 동안, `suspend_updating(recursive=True)` 이후 완전히 멈춥니다 (업데이터는 여전히 목록에 부착되어 있지만 실행되지 않습니다).
- `resume_updating`이 재개하고 세 번째 단계에서 다시 회전합니다.
- 마지막으로 `sq.update(dt=0, recursive=True)`가 수동으로 한 번 트리거합니다 (`dt=0`이므로 시각적 효과는 없습니다 — 이 API는 렌더 루프 외부에서 사용하기 위한 것이며, 비디오에서 보여주는 것은 그것이 정상적인 리듬을 깨뜨리지 않는다는 것입니다).

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-suspend.mp4" controls width="560"></video>

> 참고:
>
> - 일반적인 사용법은 애니메이션 동안 업데이터가 보간을 방해하지 않도록 `suspend_updating`을 사용하고, 끝나면 `resume_updating`하는 것입니다.
> - 재개 시 비시간 기반 업데이터를 `dt=0`으로 한 번 실행하므로 따라가는 라벨이 즉시 제자리로 돌아옵니다.
> - `update`는 거의 필요하지 않습니다 — RTM이 매 프레임 자동으로 구동합니다.

### always (속성)

```python
def always.method(*args, **kwargs) -> _UpdaterBuilder
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*args`, `**kwargs` | `Any` | — | 대상 메서드에 그대로 전달되는 매개변수 |

> **반환값**: `_UpdaterBuilder` (부착되는 즉시 유효합니다). `t.always.next_to(sq, UP)`는 `t.add_updater(lambda m: m.next_to(sq, UP), call_updater=True)`와 동일합니다. 체인의 각 메서드는 **자체 독립적인** 업데이터입니다. `mob.always.get_value(...)`와 같은 읽기 전용 메서드는 작성하지 마세요 — 매개변수는 부착 시 한 번만 평가되므로 매 프레임 다시 계산해야 하는 값에는 `add_updater`를 사용하세요.

#### 예제: 따라가는 라벨

한 줄의 `tag.always.next_to(sq, UP, buff=0.3)`가 따라가기를 설정합니다 — 사각형이 움직이는 동안 라벨이 내내 그 위에 붙어 있습니다.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 윈도우 생성
        win.scene = self   #"self"라는 이름의 manim 윈도우를 "win"이라는 RTM 윈도우에 바인딩합니다
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.0)   #파란 사각형
        self.add(sq)   #씬에 추가
        tag = Text("tag", font_size=28, color=YELLOW)   #따라가는 라벨
        tag.always.next_to(sq, UP, buff=0.3)   #슈가: add_updater(..., call_updater=True)와 동일
        self.add(tag)   #씬에 추가
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   #라벨이 내내 따라갑니다
        win.play(Wait(1.6))   #1.6초 대기
        win.close()   #RTM 윈도우 닫기
```

이 코드가 하는 일: 한 줄의 `tag.always.next_to(sq, UP, buff=0.3)`가 "라벨이 항상 사각형 바로 위 0.3 위치에 있도록" 하는 업데이터를 부착합니다 (부착 시 한 번 실행되므로 처음부터 올바른 위치에 있습니다). 1.5초 동안 사각형이 오른쪽으로 이동하는 동안 노란 `tag`는 내내 붙어 있습니다. 이는 `add_updater(lambda m: m.next_to(...), call_updater=True)`의 슈가입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-always.mp4" controls width="560"></video>

> 참고: `.always.method(...)`의 매개변수는 **부착 시 한 번만 평가됩니다** — `t.always.next_to(sq, UP)`처럼 작성하는 것은 괜찮습니다 (`sq`는 참조이므로 매 실행마다 위치를 새로 읽습니다). 하지만 매개변수 표현식을 매 프레임 다시 계산할 것이라고 기대하지 마세요. 프레임마다 동적인 매개변수에는 정직하게 `add_updater(lambda m: m.next_to(target(), UP))`를 사용하세요.
>
> 모듈 수준의 `always` 함수와는 다른 것입니다 ([업데이터 유틸리티](08b-업데이터-유틸리티-모듈-레벨.md) 참조).

### get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters

```python
def get_updaters() -> list[_Updater]
def get_time_based_updaters() -> list[_TimeBasedUpdater]
def has_time_based_updater() -> bool
def match_updaters(mobject: Mobject) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | `match_updaters` 전용: 해당 객체의 업데이터 목록을 복사합니다 (해당 객체 자신의 것만) |

> **반환값**: 처음 세 개는 리스트 / `bool`을 반환합니다 (디버깅에 아주 유용합니다). `match_updaters`는 self를 반환합니다.

#### 예제: 조회와 복사

사각형이 회전을 부착한 후 세 가지 조회 결과가 출력됩니다; 빨간 점의 `match_updaters(square)`가 그것들을 복사한 후에도 함께 회전합니다.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class QueryMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 윈도우 생성
        win.scene = self   #"self"라는 이름의 manim 윈도우를 "win"이라는 RTM 윈도우에 바인딩합니다
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #초록 사각형
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #이름을 유지하세요
        sq.add_updater(spin)   #부착
        self.add(sq)   #씬에 추가
        print("get_updaters =", len(sq.get_updaters()))   #1
        print("get_time_based_updaters =", len(sq.get_time_based_updaters()))   #1
        print("has_time_based_updater =", sq.has_time_based_updater())   #True
        d2 = Dot(color=RED, radius=0.1).shift(RIGHT * 3.0)   #빨간 점
        d2.match_updaters(sq)   #sq의 업데이터 목록을 복사합니다 (sq 자신의 것만)
        self.add(d2)   #씬에 추가
        print("d2 updaters =", len(d2.get_updaters()))   #1
        win.play(Wait(1.6))   #둘 다 회전합니다
        win.close()   #RTM 윈도우 닫기
```

이 코드가 하는 일: 초록 사각형이 시간 기반 `spin`을 부착한 후 세 가지 조회가 모두 통과합니다 — `get_updaters`의 길이는 1, `get_time_based_updaters`의 길이는 1, `has_time_based_updater`는 `True`입니다.

오른쪽의 빨간 점에 대한 단일 `match_updaters(sq)`가 사각형의 업데이터 목록을 복사하여 (`d2 updaters = 1`) 그것도 일정하게 회전합니다 — 두 객체는 동일한 함수 객체를 공유하며 둘 다 올바르게 회전합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-query_match.mp4" controls width="560"></video>

> 참고: `match_updaters`는 상대방의 **자신의** 목록만 복사합니다 (하위 객체로 재귀하지 않습니다). 복사되는 것은 함수 참조입니다 — 같은 함수가 두 객체에서 실행될 때 각자 자신의 `mob`을 받으며 혼선이 없습니다.
>
> "업데이터가 실제로 부착되었는지" 디버깅하려면 이 세 형제의 출력만으로 충분합니다.

---

관련: [업데이터 유틸리티](08b-업데이터-유틸리티-모듈-레벨.md) | [ValueTracker](10-ValueTracker-애니메이션-가능한-숫자.md)