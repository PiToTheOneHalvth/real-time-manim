# 복사, 파생 및 상태

이 섹션에서는 객체 복사, 한 객체를 다른 객체로 변환, 상태 저장 및 복원, 그리고 `Transform` 뒤에 있는 보간 및 정렬 인터페이스를 다룹니다.

이 메서드들 중 `copy`(새 객체를 반환)와 `generate_target`(`self.target`을 반환)을 제외하면 모두 self를 반환하며 연결하여 사용할 수 있습니다.

## 매개변수

### copy

```python
def copy() -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| (매개변수 없음) | — | — | 깊은 복사 (모든 서브객체와 스타일 포함) |

> **반환값**: 새롭고 독립적인 객체. 새 복사본은 **씬에 자동으로 나타나지 않습니다** — 직접 `self.add(...)` 하거나 애니메이션에 넘겨야 합니다. 이후 원본에 대한 변경은 복사본에 영향을 주지 않습니다.

#### 예제: 깊은 복사는 두 객체를 독립적으로 만듭니다

파란색 사각형을 빨간색 쌍둥이로 복사하고 원본은 녹색으로 변합니다 — 쌍둥이는 빨간색으로 유지되어 두 객체가 완전히 독립적임을 증명합니다.

```python
from real_time_manim import Scene, Square, \
    BLUE, RED, GREEN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CopyDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6).shift(LEFT * 3.5)   #원본
        self.add(sq)   #씬에 추가
        twin = sq.copy()   #깊은 복사: 자동으로 씬에 들어가지 않는 독립 복사본
        twin.set_color(RED).shift(RIGHT * 2.0)   #복사본 색상 변경 및 이동: 원본과 독립적
        self.add(twin)   #복사본을 씬에 추가
        win.play(FadeIn(twin), run_time=0.5)   #복사본 페이드 인
        win.play(sq.animate.set_color(GREEN), run_time=0.5)   #원본 색상 변경: 복사본은 전혀 움직이지 않음
        win.play(Wait(0.4))   #0.4초 대기
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: 왼쪽의 파란색 사각형은 먼저 `copy()`로 쌍둥이를 만들고, 씬에 들어가기 전에 즉시 빨간색으로 다시 칠하고 오른쪽으로 이동합니다 (`copy` 자체는 씬에 들어가지 않습니다).

그런 다음 **원본**이 녹색으로 변하는 애니메이션을 재생합니다 — 오른쪽의 복사본은 전혀 움직이지 않고 빨간색으로 유지됩니다. 이것이 "깊은 복사"의 의미입니다: 정점, 색상, 서브객체가 모두 독립적이므로 하나를 변경해도 다른 하나에 영향을 주지 않습니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-copy.mp4" controls width="560"></video>

> 참고: `copy`는 **깊은** 복사이므로 복사본도 업데이터를 복제합니다. 사용하기 전에 `clear_updaters`를 기억하세요.
>
> "동기화되어 변경되는 두 개의 동일한 복사본"을 원한다면 참조 / `VGroup`을 사용하세요. 독립적인 변경이 필요할 때만 `copy`를 사용하세요.

### become

```python
def become(mobject: Mobject, match_height: bool = False, match_width: bool = False,
           match_depth: bool = False, match_center: bool = False,
           stretch: bool = False) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 대상 모양 |
| `match_height` / `match_width` / `match_depth` | `bool` | `False` | **자신의** 높이/너비/깊이를 유지 (대상을 비례적으로 스케일링) |
| `match_center` | `bool` | `False` | 자신의 중심 위치를 유지 (그렇지 않으면 대상의 위치도 가져옴) |
| `stretch` | `bool` | `False` | 세 `match_*`를 무시하고 **대상을 각 차원을 따라 자신의 높이/너비/깊이로 늘임** (왜곡) |

> **반환값**: self. `become`은 모양을 **즉시** 변경합니다 — 직접 호출하면 전환이 없습니다. `.animate`와 함께 사용해야 애니메이션이 됩니다.

#### 예제: `become`의 위치와 `stretch`

원이 먼저 오른쪽의 직사각형으로 직접 `become`합니다 (모양과 위치 모두 이동). 그런 다음 왼쪽의 작은 원으로 `match_center=True, stretch=True`와 함께 `become`합니다 — 작은 원이 3.0×1.4 타원으로 늘어나지만 위치는 그대로 유지됩니다.

```python
from real_time_manim import Scene, Circle, Rectangle, \
    ORANGE, PURPLE, TEAL, RIGHT, LEFT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BecomeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        circ = Circle(radius=0.9, color=ORANGE, fill_opacity=0.7)   #원
        self.add(circ)   #씬에 추가
        rect = Rectangle(width=3.0, height=1.4, color=PURPLE, fill_opacity=0.7).shift(RIGHT * 3.2)   #대상 직사각형은 오른쪽에 있음
        win.play(circ.animate.become(rect), run_time=0.6)   #모양과 위치 모두 대상의 것으로 변환
        print("after become: width =", round(circ.width, 2), "position =", circ.get_center().round(2))   #3.0, 오른쪽으로 이동함
        dot = Circle(radius=0.3, color=TEAL).shift(LEFT * 3.2)   #대상 작은 원은 왼쪽에 있음
        win.play(circ.animate.become(dot, match_center=True, stretch=True),
                 run_time=0.5)   #stretch는 대상을 자신의 3.0×1.4로 당김 (작은 원 → 타원), match_center는 위치 고정
        print("after stretch+center:", round(circ.width, 2), round(circ.height, 2), circ.get_center().round(2))   #3.0 1.4, 위치 변경 없음
        win.play(Wait(0.4))   #0.4초 대기
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: 주황색 원의 첫 번째 `become(rect)` — 정점과 색상이 모두 오른쪽의 보라색 직사각형으로 교체되고, 심지어 **위치**까지 이동합니다 (콘솔 `width=3.0`, 중심이 오른쪽으로 이동).

두 번째 호출은 `match_center=True, stretch=True`를 결합합니다: `stretch`는 대상 작은 원을 **자신의 현재 3.0×1.4를 따라** 타원으로 늘이고, `match_center`는 위치를 제자리에 고정합니다 — 그래서 왼쪽의 작은 원 대상이 오른쪽 위에 있는 청록색 타원이 됩니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-become.mp4" controls width="560"></video>

> 참고: `stretch=True`이면 **세 차원 모두** 자신과 일치하도록 당겨지고, 세 `match_*`는 더 이상 적용되지 않습니다 (소스에서 `stretch` 분기가 이를 완전히 덮어씁니다). `stretch`가 없으면 `match_*`는 대상을 **비례적으로** 스케일링합니다.
>
> `become`을 직접 호출하면 즉시 점프합니다. 전환을 원하면 `animate.become(...)` 또는 `Transform`을 사용하세요.

### save_state / restore

```python
def save_state() -> Self
def restore() -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| (둘 다 매개변수를 받지 않음) | — | — | 전자는 위치/크기/색상/구조를 `self.saved_state`에 저장하고, 후자는 `become(saved_state)`로 복원합니다 |

> **반환값**: self. 이전에 저장하지 않고 `restore`를 호출하면 오류가 발생합니다. `save_state`를 반복 호출하여 스냅샷을 덮어쓸 수 있습니다.

#### 예제: 저장 및 복원

왼쪽 위의 사각형이 먼저 `save_state`를 호출한 후, 확대되고 녹색으로 변하고 오른쪽으로 이동하며, `animate.restore()`가 저장된 상태로 완전히 되돌립니다.

```python
from real_time_manim import Scene, Square, \
    BLUE, GREEN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class SaveRestoreDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.7).shift(LEFT * 3.0)   #파란색 사각형
        self.add(sq)   #씬에 추가
        sq.save_state()   #위치/크기/색상/구조를 saved_state에 저장
        win.play(sq.animate.scale(1.8).set_color(GREEN).shift(RIGHT * 3.0), run_time=0.7)   #확대, 녹색으로 변경, 오른쪽으로 이동
        win.play(sq.animate.restore(), run_time=0.6)   #저장 시점의 상태로 복원
        win.play(Wait(0.4))   #0.4초 대기
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: 왼쪽의 파란색 사각형이 먼저 `save_state()`로 전체 세트 — "위치, 크기, 색상, 정점 구조"를 저장합니다. 그런 다음 한 번에 1.8배 확대되고, 녹색으로 변하고, 오른쪽으로 3만큼 이동합니다 (같은 `animate` 체인에 세 가지 변경이 쌓임). 마지막으로 `sq.animate.restore()`가 복원 애니메이션을 재생합니다 — 크기, 색상, 위치 모두 저장했던 순간으로 돌아갑니다. 이것은 "나가서 놀다가 한 번의 클릭으로 집에 돌아오는" 표준 패턴입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-save_restore.mp4" controls width="560"></video>

> 참고: `save_state`는 **참조 스타일 스냅샷**입니다 (`become` 의미론), 그래서 구조적 변경도 복원됩니다. 스냅샷 없이 `restore()`를 호출하면 즉시 오류가 발생하므로 조건 분기 안에서 도박하지 마세요. 여러 번의 `save_state` 호출은 이전 스냅샷을 덮어씁니다. 여러 슬롯이 필요하면 직접 여러 복사본을 보관하세요.

### generate_target

```python
def generate_target(use_deepcopy: bool = False) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `use_deepcopy` | `bool` | `False` | `True`이면 `deepcopy` 사용; 기본값은 `copy()` 사용 |

> **반환값**: `self.target` 스냅샷 자체 (self가 아닙니다!). `MoveToTarget` 애니메이션과 결합하여 "객체를 그것으로 변환"합니다 — 대상 상태는 위치, 크기, 색상, 서브객체 등 무엇이든 변경할 수 있습니다.

#### 예제: `generate_target` + `MoveToTarget`

노란색 사각형이 대상 스냅샷을 생성합니다. 스냅샷은 오른쪽으로 이동하고, 확대되고, 색상이 변경되며, `MoveToTarget`이 객체가 그것으로 변하는 애니메이션을 재생합니다.

```python
from real_time_manim import Scene, Square, \
    YELLOW, TEAL, LEFT, RIGHT, MoveToTarget
from real_time_manim.vulkan_bind import MLWindow, Wait

class TargetDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        sq = Square(color=YELLOW, side_length=1.2).shift(LEFT * 3.5)   #노란색 사각형
        self.add(sq)   #씬에 추가
        sq.generate_target(use_deepcopy=False)   #self.target 스냅샷 생성 (객체 자체는 사라지지 않음)
        sq.target.shift(RIGHT * 3.0).scale(1.6).set_color(TEAL)   #스냅샷에서 대상 모양 배치
        win.play(MoveToTarget(sq), run_time=0.7)   #객체를 대상 모양으로 애니메이션
        win.play(Wait(0.4))   #0.4초 대기
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: `generate_target()` 후 노란색 사각형은 추가 `self.target` 스냅샷을 보유합니다 (객체 자체는 여전히 화면에 있음). **스냅샷**에서 직접 원하는 변경을 가합니다 — 오른쪽으로 3 이동, 1.6배 확대, 청록색으로 다시 칠하기. 마지막으로 `MoveToTarget(sq)`가 객체가 "대상 상태로 전환"하는 애니메이션을 재생합니다. `Transform(object, copy)`보다 직관적입니다: 대상 상태는 자유롭게 편집할 수 있는 스냅샷일 뿐입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-target.mp4" controls width="560"></video>

> 참고: `generate_target`은 self가 아니라 `self.target`을 반환합니다 (직접 할당하면 객체가 교체됨), 그래서 체인 쓰기에 주의하세요. `use_deepcopy=True`는 더 깊게 들어갑니다 (불변 속성 포함). 기본 `copy()`가 보통 충분합니다.

### interpolate

```python
def interpolate(self, starting_mobject: Mobject, target_mobject: Mobject,
                alpha: float, *args, **kwargs) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `starting_mobject` / `target_mobject` | `Mobject` | — | 시작 상태 / 끝 상태 |
| `alpha` | `float` | — | 0 = 시작, 1 = 끝 |
| `*args` / `**kwargs` | `Any` | — | 내부 manim 원본으로 전달됨; `path_func` (`straight_path()`, `arc_path` 계열)는 여전히 작동 |

> **반환값**: self. `Transform` 아래 계층: 객체를 두 상태의 `alpha` 지점의 보간 상태로 **즉시** 변환합니다. RTM은 원본 메서드를 `compat.py`에서 `original_interpolate`로 이름을 바꾸고 래핑합니다: 점 개수가 불일치하면 이제 **자동**으로 `align_points`를 수행합니다 (원본의 `path_func` 호 동작은 변경되지 않음).

#### 예제: 수동으로 보간 상태 취하기

녹색 사각형이 시작과 끝 상태의 복사본을 각각 유지합니다. `interpolate(s1, s2, 0.5)`는 중간 상태를 즉시 취하고, 그런 다음 `become(s2)`가 끝과 비교합니다.

```python
from real_time_manim import Scene, Square, \
    GREEN, RIGHT, PI, straight_path
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        sq = Square(color=GREEN, side_length=1.2)   #녹색 사각형
        self.add(sq)   #씬에 추가
        win.play(Wait(0.4))   #시작 상태 보기
        s1 = sq.copy()   #시작 상태
        s2 = sq.copy().shift(RIGHT * 2.5).scale(1.5).rotate(PI / 4)   #끝 상태
        sq.interpolate(s1, s2, 0.5, path_func=straight_path())   #alpha=0.5에서 보간 상태를 직접 취함 (즉시)
        win.play(Wait(0.5))   #중간 상태 보기
        win.play(sq.animate.become(s2), run_time=0.4)   #비교를 위해 끝 상태로 애니메이션
        win.play(Wait(0.3))   #0.3초 대기
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: 캔버스 중앙의 녹색 사각형은 처음 0.4초 동안 멈춥니다 (시작). 그런 다음 두 `copy`가 시작과 끝 상태를 정의합니다 (오른쪽으로 2.5 이동, 1.5배 확대, 45° 회전). `interpolate(s1, s2, 0.5, straight_path())`는 **즉시** 정확히 중간 지점에 배치합니다 — 위치/크기/각도 모두 중간점에 있습니다. 마지막으로 `animate.become(s2)`가 끝으로 애니메이션하여 "중간 상태"와 "끝 상태"의 위치 차이를 쉽게 비교하게 합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-interpolate.mp4" controls width="560"></video>

> 참고:
>
> - `interpolate`는 **즉시** 함수입니다 (한 프레임에 도달). 연속 전환을 원하면 `Transform` / `MoveToTarget`에 넘기세요. 이것들은 프레임마다 한 번씩 호출합니다.
> - 세 객체 간 점 개수 불일치는 오류를 발생시킵니다 — 모양 간 보간 전에 `align_points`를 호출하세요 (아래 참조).
> - `alpha`는 0–1을 넘을 수 있습니다 (외삽), 하지만 일반적으로 권장하지 않습니다.

### match_dim_size / match_width / match_height / match_depth

```python
def match_dim_size(mobject: Mobject, dim: int, **kwargs: Any) -> Self
def match_width(mobject: Mobject, **kwargs: Any) -> Self
def match_height(mobject: Mobject, **kwargs: Any) -> Self
def match_depth(mobject: Mobject, **kwargs: Any) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 참조 객체 |
| `dim` | `int` | — | `match_dim_size` 전용: `0` 너비, `1` 높이, `2` 깊이 |
| `**kwargs` | `Any` | — | `rescale_to_fit`으로 전달됨, 예: `stretch=True` |

> **반환값**: self. 기본적으로 참조와 같은 크기로 **비례적으로** 스케일링합니다 (`match_width`는 너비와 높이를 함께 변경). `stretch=True`는 해당 차원만 조정합니다.

#### 예제: 비례 vs 늘인 매칭

회색 직사각형이 자 역할을 합니다: 파란색 사각형의 `match_width`는 같은 너비로 비례적으로 스케일링합니다 (높이도 2.6으로 따라감). 빨간색 사각형의 `match_dim_size(ref, 1, stretch=True)`는 높이만 짜내어 일치시킵니다.

```python
from real_time_manim import Scene, Rectangle, Square, \
    BLUE, RED, GREY, UP, LEFT
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchSizeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        ref = Rectangle(width=2.6, height=1.0, color=GREY, fill_opacity=0.5).shift(UP * 1.6)   #참조 직사각형
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.0)   #비례 비교 대상
        m2 = Square(color=RED, side_length=1.8).shift(LEFT * 1.0)   #늘인 비교 대상
        self.add(ref, m1, m2)   #씬에 추가
        win.play(m1.animate.match_width(ref), run_time=0.5)   #참조의 너비로 비례 스케일링
        print("after match_width:", round(m1.width, 2), round(m1.height, 2))   #2.6 2.6
        win.play(m2.animate.match_dim_size(ref, 1, stretch=True), run_time=0.5)   #match_dim_size: dim=1, 이 차원만 짜내기
        print("after match_dim_size:", round(m2.width, 2), round(m2.height, 2))   #1.8 1.0
        m2.match_depth(ref)   #match_depth: 평면 객체에 대한 안전한 no-op (모든 차원 길이가 0)
        print("after match_depth:", round(m2.width, 2), round(m2.height, 2))   #변경 없음
        win.play(Wait(0.4))   #0.4초 대기
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: 회색 직사각형(2.6×1.0)이 자 역할을 합니다.

- 파란색 사각형의 `match_width(ref)`는 너비 2.6으로 **비례적으로** 스케일링하므로 높이도 2.6이 됩니다 (콘솔 `2.6 2.6`).
- 빨간색 사각형의 `match_dim_size(ref, 1, stretch=True)` — `dim=1`은 높이를 의미하고 `stretch=True`는 해당 차원만 짜내어 1.8 정사각형을 평평한 1.8×1.0 막대로 만듭니다.
- 마지막으로 `match_depth`는 평면 객체에 대한 안전한 no-op입니다 (너비는 변경되지 않음).

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_size.mp4" controls width="560"></video>

> 참고: 이 계열은 `rescale_to_fit`의 "다른 사람을 자로 사용" 버전입니다 — `match_width`는 `rescale_to_fit(reference.width, 0)`과 동일합니다. `match_width` / `match_height`는 기본적으로 비례적입니다. 단일 차원을 강제하려면 `stretch=True`를 명시적으로 전달해야 합니다.

### match_coord / match_x / match_y / match_z / match_points / align_points

```python
def match_coord(mobject: Mobject, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def match_x(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_y(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_z(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_points(mobject: Mobject, copy_submobjects: bool = True) -> Self
def align_points(mobject: Mobject) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 참조 객체 |
| `dim` | `int` | — | `match_coord` 전용: `0`/`1`/`2` |
| `direction` | 벡터 | `ORIGIN` | 정렬에 사용할 자신의 키 포인트 (`DOWN` = 하단 가장자리 정렬) |
| `copy_submobjects` | `bool` | `True` | 서명 호환성을 위해 유지되는 매개변수 |

> **반환값**: self. `match_coord`는 한 차원을 따라 자신의 키 포인트 좌표를 참조의 것으로 설정합니다 (`match_x` 등은 이에 대한 약어). `match_points`는 **정점을 완전히 복사**합니다 (모양과 크기 모두 참조의 것을 취함). `align_points`는 보이는 모양을 변경하지 않고 **정점 수만** 정렬합니다 (`Transform` 보간의 전제 조건).

#### 예제: 좌표 매칭, 정점 복사 및 점 개수 정렬

회색 원이 참조 역할을 합니다: 파란색 사각형의 `match_x` (x 정렬), 빨간색 사각형의 `match_coord(ref, 1, direction=DOWN)` (하단 가장자리 정렬); 작은 원의 `match_points(ref)`는 참조와 같은 원으로 만들고, 그런 다음 `align_points`가 양쪽 점 개수를 출력합니다.

```python
from real_time_manim import Scene, Circle, Square, \
    BLUE, RED, TEAL, GREY, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchPosDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        ref = Circle(radius=0.8, color=GREY, fill_opacity=0.5).shift(UP * 1.5 + RIGHT * 2.0)   #참조 원
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + DOWN * 1.5)   #x 정렬 비교 대상
        m2 = Square(color=RED, side_length=1.0).shift(LEFT * 1.5 + DOWN * 1.5)   #y 가장자리 정렬 비교 대상
        self.add(ref, m1, m2)   #씬에 추가
        win.play(m1.animate.match_x(ref), run_time=0.5)   #match_x: x를 참조의 중심에 정렬
        win.play(m2.animate.match_coord(ref, 1, direction=DOWN), run_time=0.5)   #match_coord: dim=1, 하단 가장자리로 정렬
        print("ref centre =", ref.get_center().round(2), "| m1 centre =", m1.get_center().round(2))   #x가 동일함
        mp = Circle(color=TEAL, radius=0.4).shift(LEFT * 3.5 + UP * 1.5)   #재구성될 원
        self.add(mp)   #씬에 추가
        win.play(mp.animate.match_points(ref), run_time=0.5)   #match_points: 참조의 정점을 완전히 복사 (모양과 크기 모두 변경)
        print("after match_points width =", round(mp.width, 2))   #1.6, 참조와 일치
        mp.align_points(ref)   #align_points: 정점 수 정렬 (보간의 전제 조건)
        print("points after align_points =", mp.get_num_points(), ref.get_num_points())   #둘 다 동일
        win.play(Wait(0.4))   #0.4초 대기
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: 오른쪽 위의 회색 원이 참조 역할을 합니다.

- 파란색 사각형의 `match_x(ref)`는 x만 이동하여 원의 중심과 일치시킵니다 (y는 이동하지 않음).
- 빨간색 사각형의 `match_coord(ref, 1, direction=DOWN)`은 `DOWN` 키 포인트를 사용하여 y를 정렬합니다 — **하단 가장자리**가 원의 아래 테두리와 정렬됩니다 (콘솔은 확인을 위해 두 중심의 x/y를 출력합니다).
- 왼쪽 위의 작은 원은 참조 반지름의 절반만 가지며, `match_points(ref)`는 참조의 **정점 배열**을 통째로 복사하여 작은 원이 즉시 참조와 같은 원이 됩니다 (너비 1.6).
- `align_points(ref)`는 양쪽 정점 수를 정렬하여 각각 32개 점을 출력합니다 — `Transform`이 모양 간 보간 전에 수행하는 것과 정확히 같습니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_pos.mp4" controls width="560"></video>

> 참고:
>
> - `match_coord`는 **한 차원의 좌표**를 정렬하며 전체 위치가 아닙니다.
> - `match_points`는 **모든 정점**을 복사합니다 (색상 구조 외 모든 것), 그래서 원은 다른 원을 정확히 취합니다.
> - `align_points`는 일치하는 점 개수만 보장합니다. 중간에 채우기 불일치가 깜빡일 수 있으므로 일반적으로 애니메이션을 위한 전 단계로만 사용됩니다.

---

관련: [animate 구문](07-animate-Syntax.md) | [업데이터](08-Updaters.md)