# 역방향 제거: Uncreate / Unwrite / Add

이 섹션에서는 "역방향 제거"로 분류된 클래스들을 다룹니다:

- `Uncreate`: 역방향으로 재생되는 `Create`.
- `Unwrite`: 손으로 텍스트를 지우는 것을 시뮬레이션합니다.
- `Add`: "씬에 넣기"의 애니메이션 버전 — 아무것도 지우지 않지만, 위의 두 가지처럼 애니메이션을 통해 객체가 씬에 들어오고 나가는 것을 제어하며, 타임라인에서 순서를 지정할 수 있습니다.

## 매개변수

### `Uncreate`

```python
Uncreate(mobject, run_time=1.0, lag_ratio=1.0, remover=True,
         rate_func=None, reverse_rate_function=True, **kwargs)
```

`Uncreate(Create)`를 상속합니다. 이는 역방향으로 재생되는 `Create`입니다: 이미 그려진 객체를 **경로를 따라 역방향으로 지우며**, 기본적으로 완료되면 객체를 씬에서 제거합니다. `FadeOut`과의 차이점: 이는 획 경로를 드러내는 "역방향 다시 그리기"인 반면, `FadeOut`은 전체의 불투명도를 페이드 아웃합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(필수) | 지울 벡터 객체 |
| `reverse_rate_function` | `bool` | `True` | 역방향으로 재생합니다. 2026-10-16부터 CE의 `smooth(1-t)` 곡선을 기본값으로 합니다(이 매개변수는 명시적으로 전달할 수 있습니다); 더 이상 선형 역방향이 아닙니다. |
| `remover` | `bool` | `True` | 완료되면 씬에서 제거합니다; `False`로 변경하는 것은 **권장하지 않습니다** (지운 후 씬에 남아 있는 것은 일반적으로 원하는 바가 아닙니다). |
| `introducer` | `bool` | `False` | RTM 버전에서 **허용됩니다** (`Animation`의 기본 `False`를 거칩니다; 명시적으로 `True`를 전달하면 적용됩니다) |
| `run_time` / `lag_ratio` | `float` | `1.0` / `1.0` | `Create`와 동일한 기본값 |
| 나머지 | — | — | `Create`/`Animation` 공통 매개변수 (`rate_func=smooth` 등) |

> **반환값**: `Uncreate` 인스턴스.

#### 예제: 먼저 그린 다음, 경로를 따라 역방향으로 지웁니다.

먼저 `Create`가 파란 사각형을 그린 후, 다섯 개의 `Uncreate` 매개변수를 하나씩 명명하여 역방향으로 재생해 지우고, 완료되면 씬에서 제거합니다.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UncreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("02-Uncreate", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        l1 = Text("Uncreate(mobject, reverse_rate_function=True, remover=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         lag_ratio=1.0, run_time=2.0, rate_func=smooth)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 두 줄짜리 "Uncreate" 시그니처 라벨
        sq = Square(side_length=1.6, color=BLUE).next_to(lab1, DOWN, buff=0.6)   # 먼저 그리고 나중에 지울 파란 사각형
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드 인됩니다
        win.play(Create(sq, run_time=1.7), run_time=1.7)   # 먼저 사각형을 그립니다
        win.play(
            Uncreate(sq,                            # 매개변수 "mobject"
                     reverse_rate_function=True,    # 매개변수 "reverse_rate_function": 역방향으로 재생합니다
                     remover=True,                  # 매개변수 "remover": 지워지면 씬에서 제거됩니다
                     lag_ratio=1.0,                 # 매개변수 "lag_ratio"
                     run_time=2.0,                  # 매개변수 "run_time"
                     rate_func=smooth),             # 매개변수 "rate_func"
            run_time=2.0,
        )
        win.play(Wait(1.6))   # 1.6초 멈춥니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 먼저 `Create(sq, run_time=1.0)`이 파란 사각형을 완전히 그린 다음, `Uncreate(sq, reverse_rate_function=True, remover=True, lag_ratio=1.0, run_time=1.2, rate_func=smooth)`이 같은 경로를 따라 역방향으로 지웁니다 — 화면에서 "획 단위로 사라지며", 지워지면 사각형 전체가 씬에서 나갑니다. 역방향 재생은 `reverse_rate_function=True`에서 비롯됩니다(기본값이며, 여기서는 명확성을 위해 하나씩 명명했습니다).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-uncreate.mp4" controls width="560"></video>

### `Unwrite`

```python
Unwrite(mobject, rate_func=linear, reverse=True, run_time=1.0, **kwargs)
```

`Unwrite(Write) ← DrawBorderThenFill(Animation)`을 상속합니다. 손으로 텍스트/도형을 지우는 것을 시뮬레이션합니다: 그림이 **완전한 상태 → 사라진 상태**로 전환됩니다 (`_apply_two_phase`가 `rate_func(1 - sub_alpha)`를 수동으로 계산합니다).

`reverse`는 **어느 끝에서부터 지울지**만 결정합니다 — `True`(기본값)는 마지막 하위 객체를 먼저 지우고, `False`는 첫 번째 하위 객체부터 시작합니다. `run_time`은 **명시적으로 `1.0`을 기본값으로 합니다** (RTM 버전은 `Write`의 "길이에 따라 선택"을 사용하지 않습니다), 그리고 `lag_ratio`는 전달되지 않으면 `min(4/length, 0.2)`로 자동 선택됩니다.

상속된 `DrawBorderThenFill.interpolate`는 **`reverse_rate_function`을 읽습니다** (먼저 `alpha`를 뒤집은 다음 위의 역방향 계산에 넘깁니다), 따라서 `True`를 전달하면 그림이 한 번 더 뒤집힙니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(필수) | 지울 객체 |
| `rate_func` | `Callable` | `linear` | **변경을 권장하지 않습니다**: 일정 속도 지우기가 "손으로 지우기"의 직관에 가장 잘 맞습니다. |
| `reverse` | `bool` | `True` | `True`: 마지막 하위 객체부터 지웁니다; `False`: 첫 번째부터 지웁니다. RTM 버전에서 `reverse`는 **더 이상 `remover`를 끌어오지 않습니다** (`remover`는 다음 줄에 있음) |
| `run_time` | `float` | `1.0` | **모든 양수를 허용합니다**. RTM 버전은 **기본값을 `1.0`으로 하드코딩**하며 길이에서 선택하지 않습니다. |
| `lag_ratio` | `float \| None` | `None` (→ 자동) | **`0`~`1`을 허용합니다**; 전달되지 않으면 `min(4/max(1,length), 0.2)`입니다. |
| `remover` | `bool` | `False` | RTM 버전에서는 기본적으로 **항상 `False`**이며 **더 이상 `reverse`와 연결되지 않습니다**. RTM 쪽에서는 획/하위 객체 진행도가 0으로 설정되어 보이지 않게 되지만, `Unwrite`에는 자체 `clean_up_from_scene`이 없어서(기본 클래스는 `pass`), **완료되어도 씬에서 분리되지 않습니다** — 명시적으로 `remover=True`를 전달해도 분리할 수 없고, 속성 값만 변경됩니다. |
| `reverse_rate_function` | `bool` | `False` | **작동하는 것으로 측정되었습니다** (상속된 `DrawBorderThenFill.interpolate`가 먼저 이를 통해 `alpha`를 뒤집은 다음 역방향 계산에 넘깁니다): 기본 `False` = 완전한 상태에서 사라진 상태로 지웁니다; `True`를 전달하면 한 번 더 뒤집혀 그림이 "무에서 완전한 상태로" 돌아갑니다. RTM 버전은 기본값이 `False`, ManimCE 버전은 `True`입니다 (두 기본값이 반대). 이 페이지의 완성된 `unwrite`는 **최상위 레벨에서 임포트된 CE 버전을 사용합니다** (위의 "import" 참고 참조), 따라서 CE와 프레임별로 정렬되며 RTM 버전의 중간 프레임도 프레임별로 일치한다는 것을 의미하지는 않습니다. |
| 나머지 | — | — | `Write`/`DrawBorderThenFill`/`Animation` 공통 매개변수 |

> **반환값**: `Unwrite` 인스턴스.

#### 예제: 일정 속도 선형 손 지우기, reverse=False로 시작부터 지우기

먼저 "Goodbye Manim"을 쓴 다음, 기본값이 아닌 `reverse=False`를 사용하여 첫 글자부터 손으로 지웁니다. `run_time`/`lag_ratio`는 자동 값을 명시적으로 재정의합니다.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UnwriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("02-Unwrite", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        l3 = Text("Unwrite(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.3, lag_ratio=0.2)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 두 줄짜리 "Unwrite" 시그니처 라벨
        txt = Text("Goodbye Manim", font_size=44, color=GREEN).next_to(lab2, DOWN, buff=0.6)   # 먼저 쓰고 나중에 지울 텍스트
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드 인됩니다
        win.play(Write(txt, rate_func=linear, run_time=1.7), run_time=1.7)   # 먼저 텍스트를 씁니다
        win.play(
            Unwrite(txt,                            # 매개변수 "vmobject"
                    rate_func=linear,               # 매개변수 "rate_func": 일정 속도 손 지우기
                    reverse=False,                  # 매개변수 "reverse": 기본값 아님, 처음부터 지웁니다
                    run_time=2.3,                   # 매개변수 "run_time"
                    lag_ratio=0.2),                 # 매개변수 "lag_ratio"
            run_time=2.3,
        )
        win.play(Wait(1.6))   # 1.6초 멈춥니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 먼저 `Write(txt, rate_func=linear, run_time=1.0)`이 "Goodbye Manim"을 쓴 다음, `Unwrite(txt, rate_func=linear, reverse=False, run_time=1.4, lag_ratio=0.2)`이 손으로 지웁니다; `reverse=False`는 기본값이 아닌 방향입니다 — **첫 번째** 하위 객체부터 지웁니다(기본 `True`는 마지막부터 지웁니다). RTM 버전은 완료 후 씬에서 자동으로 제거하지 **않습니다** (`remover`는 항상 `False`이며, 진행도를 0으로만 설정합니다), 따라서 지워진 후에도 텍스트가 화면에 남아 있습니다.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-unwrite.mp4" controls width="560"></video>

> 참고: `Unwrite`의 역방향은 클래스 내부에서 `rate_func(1-alpha)`로 수동 계산됩니다. `reverse_rate_function`은 `Unwrite` 자체의 매개변수는 아니지만, 상속 체인에서 읽습니다: 기본 `False`는 완전한 상태에서 사라진 상태로 지우고, `True`를 전달하면 한 번 더 뒤집힙니다(매개변수 표 참조). RTM 버전에서 `run_time`은 **하드코딩된 `1.0`을 기본값으로 하며** 길이에서 선택되지 않습니다; `lag_ratio`는 전달되지 않으면 여전히 자동입니다.
>
> 이 페이지의 데모에서 `Uncreate` / `Unwrite` / `Create` / `Write`는 `real_time_manim`의 **최상위 레벨**에서 임포트되었습니다; **RTM 버전은 `from real_time_manim.vulkan_bind import`를 사용해야 하며**, 두 버전에는 여러 반대 기본값이 있습니다. 예제는 명시적으로 `run_time=1.4, lag_ratio=0.2`와 `reverse=False`를 전달하므로 그림 방향은 동일합니다.

### `Add`

```python
Add(*mobjects, run_time=0.0, **kwargs)
```

`Add(Animation)`을 상속합니다. 하나 이상의 mobject를 **즉시 씬에 넣는** 애니메이션 버전으로, `Scene.add`와 동일하지만 애니메이션이기 때문에 `Succession`/`AnimationGroup`으로 결합하여 타임라인에서 순서를 지정할 수 있습니다. 여러 mobject는 하나의 `Group`으로 결합됩니다; 기본 `run_time=0.0`은 "삽입이 곧 완료"를 의미하며, `run_time>0`은 "넣은 후 이만큼 유지"로 바뀝니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(필수) | 하나 이상; 1개 초과는 내부적으로 `Group`으로 래핑됩니다. |
| `run_time` | `float` | `0.0` | 추가된 후 유지할 시간 (삽입 자체는 즉시입니다). **`0` 또는 모든 양수를 허용합니다**. |
| `introducer` | `bool` | `False` | RTM 자체의 `Add`는 이 매개변수를 **고정하지 않습니다** (`Animation`의 기본 `False`를 거칩니다; 명시적으로 `True`를 전달하면 적용됩니다) |
| 나머지 | — | — | `Animation` 공통 매개변수 |

> **반환값**: `Add` 인스턴스.

#### 예제: Succession 타임라인에서 순서 지정된 Add, 즉시 추가 vs 0.5초 유지

노란 상자 안의 세 점이 두 묶음으로 씬에 들어옵니다: 초록 점 `run_time=0.0`은 즉시 추가되고, 0.4초 후 빨간 점과 파란 점이 `Group`으로 래핑되어 함께 추가되고 0.5초 유지됩니다 — 모두 하나의 `Succession` 타임라인에 순서대로 배치됩니다.

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("02-Add", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        l5 = Text("Add(*mobjects, run_time=0.0 instant / 0.5 hold) in Succession",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        rect = (Rectangle(width=3.4, height=1.4, color=YELLOW)
                .next_to(l5, DOWN, buff=0.6))   # 점들을 담는 노란 상자
        dot_a = Circle(radius=0.16, color=GREEN).move_to(rect.get_left() + RIGHT * 0.7)   # 추가할 첫 번째 점
        dot_b = Circle(radius=0.16, color=RED).move_to(rect.get_center() + RIGHT * 0.7)   # 추가할 두 번째 점
        dot_c = Circle(radius=0.16, color=BLUE).move_to(rect.get_right() + LEFT * 0.7)   # "dot_b"와 같은 그룹에 추가됨
        win.play(FadeIn(l5, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드 인됩니다
        win.play(Create(rect, run_time=1.5), run_time=1.5)   # 노란 상자를 그립니다
        win.play(
            Succession(
                Add(dot_a, run_time=0.0),           # 매개변수 "run_time=0.0": 즉시 추가됩니다
                Wait(0.9),                          # 0.9초 간격
                Add(dot_b, dot_c, run_time=1.0),    # 1개 초과는 Group으로 래핑됩니다; run_time=0.5는 1.0초 유지합니다
            ),
        )
        win.play(Wait(1.6))   # 1.6초 멈춥니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 노란 상자가 그려진 후, 하나의 `Succession`이 세 단계를 순서대로 배치합니다 — `Add(dot_a, run_time=0.0)`은 초록 점을 즉시 씬에 가져오고(삽입이 곧 완료), `Wait(0.4)`는 0.4초 기다리며, `Add(dot_b, dot_c, run_time=0.5)`는 빨간 점과 파란 점을 `Group`으로 래핑하여 함께 추가하고 0.5초 유지합니다. 세 점은 각각 자신의 슬롯에 도달할 때만 나타나며, `run_time=0`(즉시)과 `run_time>0`(추가 후 유지)을 깔끔하게 대비시킵니다.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-add.mp4" controls width="560"></video>

> 참고: 두 개 이상의 mobject는 `Add`에 의해 `Group`으로 래핑되어 하나의 애니메이션으로 재생됩니다(예제에서는 `dot_b`와 `dot_c`).
>
> 이 페이지의 데모는 `real_time_manim.vulkan_bind`에서 `Add` / `Succession`을 임포트하는 스타일을 유지합니다. 이전의 상호 운용 문제 — "manim `Succession`이 RTM `Wait`을 포함할 때 `TypeError`가 발생하고, manim `Add`가 씬에 등록되지 않음" — **이 수정되었습니다** (`window/patches.py`: 구성/씬 모듈에서 `prepare_animation` 재바인딩 + `_RtmAnimationAdapter` 의미 브리징 + manim `Add` 인식, 테스트 `tests/test_gap_interop.py`), 이제 `manim`에서 둘 다 임포트해도 작동합니다. `win.play(Add(x))`를 직접 재생하는 것은 `self.add(x)`와 동일하지만, `run_time`을 사용할 수 있습니다.

---

관련: [Create 및 드로잉 계열](01-Create와-드로잉-계열-Create-Write-DrawBorderThenFill-ShowPartial.md) · [하위 집합 공개](03-서브몹젝트를-하나씩-드러내기-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md) · [페이드 계열](../페이드/01-Fade-패밀리-FadeIn-FadeOut.md)