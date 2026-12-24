# AnimationGroup 및 지연 비율: LaggedStart / LaggedStartMap

핸드북 "8. 애니메이션 구성하기"의 전반부: 여러 애니메이션을 하나로 재생하는 기본 구성 도구와, 이의 두 가지 연속적 스태거 변형입니다.

`AnimationGroup`은 RTM 자체 구현을 사용합니다. `LaggedStart` / `LaggedStartMap`은 RTM 자체 내보내기 목록에 없습니다. 이들은 RTM 타임라인을 통해 렌더링되는 manim의 네이티브 클래스를 사용하며, 스트리밍 스태거와 배치 애니메이션 효과 모두 동일하게 측정되었습니다.

## 매개변수

### AnimationGroup

```python
AnimationGroup(*animations, group=None, run_time=None, rate_func=linear, lag_ratio=0, **kwargs)
```

`AnimationGroup(Animation)`을 상속하며, 소스는 `animation/composition.py`입니다. 여러 애니메이션을 **하나의 애니메이션처럼** 재생합니다. `run_time=None`이면 총 지속 시간은 `lag_ratio`에 의해 배치된 타임라인의 최대 종료 시간으로 자동 계산되며, `run_time`이 주어지면 전체가 해당 지속 시간으로 늘어나거나 압축됩니다. `lag_ratio`는 **이전 애니메이션의 어느 지점에서 다음 애니메이션이 시작되는지** 결정합니다 (`start[i+1] = start[i] + run_time[i] * lag_ratio`).

자식은 어떤 애니메이션이나 `.animate` 빌더가 될 수 있으며, `AnimationGroup`은 **중첩**될 수 있습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | 자식 애니메이션 (리스트/제너레이터는 자동으로 펼쳐지며, 각각 `prepare_animation`을 거칩니다). **전달 가능한 것**: 모든 애니메이션 및 `.animate` 빌더 |
| `group` | `Group \| None` | `None` | 전체 그룹의 컨테이너를 수동으로 지정합니다. 기본적으로 모든 비-인트로듀서 자식 애니메이션의 mobject가 하나의 `Group`으로 수집됩니다. CE 의미론으로 허용됩니다 (컨테이너 mobject는 그룹으로 수집되고 `get_all_mobjects()`로 반환됨) |
| `run_time` | `float \| None` | `None` | 총 지속 시간; `None`이면 자식 타임라인에서 자동으로 계산됩니다. 생성자 전달이 이제 지원됩니다: `None`이 아니면 자식 타임라인이 CE 의미론으로 전체적으로 늘어나거나 압축됩니다. 속성 할당 `ag.run_time = 1.8`도 여전히 작동합니다 (예제에서 사용). |
| `rate_func` | `Callable` | `linear` | **그룹 수준** 레이트 함수 (전체 타임라인에 적용되며, 자식 애니메이션은 여전히 자체 `rate_func`를 가집니다). **전달 가능한 것**: `linear`, `smooth`, … |
| `lag_ratio` | `float` | `0` | `0` 모두 동시에 시작; `0.5` 이전이 절반 완료되면 다음 시작; `1` 완전히 순차적으로 |
| `**kwargs` | `Any` | — | 공통 `Animation` 매개변수 (`name`, `remover`, `introducer`, `suspend_mobject_updating`, …); `synchronize_with_wall_clock`은 지원되지 않으며 **명시적으로 거부됩니다**: `True`는 `ValueError`를 발생시킵니다. |

> **반환**: `Animation` (`play`에 전달).

구성 팁 (같은 핸드북 섹션):
- `play` 수준에서 `run_time=1.5`를 전달하면 여러 애니메이션이 균일하게 평탄화됩니다.
- `lag_ratio=0.3`은 "순차적으로 시작" 효과를 줍니다.
- 중첩 시 바깥 수준은 큰 리듬을, 안쪽 수준은 작은 움직임을 형성합니다.
- 바깥 `lag_ratio=1`은 "이전 그룹이 완전히 끝난 후 다음 그룹이 재생됨"을 의미합니다.

#### 예제: 세 개의 .animate 빌더가 순차적으로 시작하고 전체 축이 1.8초로 늘어남

빨간 사각형, 파란 원, 초록 삼각형 각각 `.animate.shift`가 `AnimationGroup`으로 묶입니다. `lag_ratio=0.5`는 세 동작이 순차적으로 시작하게 하며, 속성 할당 `ag.run_time = 1.8`은 전체 타임라인을 1.8초로 늘립니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class AnimationGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("01-AnimationGroup", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l1 = Text("AnimationGroup(sq.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("              ci.animate.shift(DOWN), tr.animate.shift(UP),", font_size=28, color=GREY_B)
        l3 = Text("              lag_ratio=0.5, rate_func=linear);  ag.run_time = 1.8", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        sq = Square(side_length=1.2, color=RED).set_fill(RED, 0.5).shift(LEFT * 3.4 + DOWN * 1.6)   # 빨간 사각형
        ci = Circle(radius=0.65, color=BLUE).set_fill(BLUE, 0.5).shift(DOWN * 1.6)   # 파란 원
        tr = Triangle(color=GREEN).scale(0.8).set_fill(GREEN, 0.5).shift(RIGHT * 3.4 + DOWN * 1.6)   # 초록 삼각형
        win.play(FadeIn(sig), FadeIn(VGroup(sq, ci, tr)), run_time=0.9)   # 라벨과 도형 페이드 인
        ag = AnimationGroup(                                      # param "*animations" (3개의 .animate 빌더)
            sq.animate.shift(UP * 1.4),
            ci.animate.shift(DOWN * 1.4),
            tr.animate.shift(UP * 1.4),
            lag_ratio=0.5,                                        # param "lag_ratio" (빨강 → 파랑 → 초록 순차 시작)
            rate_func=linear,                                     # param "rate_func" (그룹 수준)
        )
        ag.run_time = 1.8                                         # param "run_time" (속성 할당으로 전체 축이 2.9초로 늘어남)
        win.play(ag)   # 세 동작이 순차적으로 시작
        win.play(Wait(1.6))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 빨간 사각형이 먼저 움직이고, 파란 원은 빨간 사각형이 절반 완료된 후에만 시작하며, 초록 삼각형은 한 번 더 기다립니다 — `lag_ratio=0.5`는 "이전이 50% 완료되면 다음이 시작"입니다. 세 동작이 하나의 `play`로 수집된 후 속성 할당 `ag.run_time = 1.8`이 전체 타임라인을 1.8초로 늘립니다.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-animationgroup.mp4" controls width="560"></video>

> 참고: `lag_ratio`는 "**이전 애니메이션의 어느 지점에서** 다음이 시작되는지"로, 초 단위 간격이 아닙니다.
>
> - `0.5` = 절반 완료
> - `1` = 완전히 순차적으로
> - `0` = 모두 동시에
>
> 생성자에 `run_time`을 전달하는 것과 속성 할당 `ag.run_time = 1.8` 모두 작동합니다.

### LaggedStart

```python
LaggedStart(*animations, lag_ratio=0.05, **kwargs)
```

`LaggedStart(AnimationGroup)`을 상속하며, 소스는 `animation/composition.py`입니다. `AnimationGroup`의 편의 버전입니다: `lag_ratio` 기본값은 **0.05**로, "이전이 5% 재생된 후 다음이 시작"되어 **스트리밍 스태거**를 만듭니다. 의미는 `AnimationGroup`과 완전히 동일하며, 기본값이 동시 시작이 아니라 순차적입니다. 예제는 RTM 타임라인을 통해 렌더링된 manim 자체 `LaggedStart`를 사용하며, 스태거가 정상적으로 작동합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | 자식 애니메이션, `AnimationGroup`과 동일. **전달 가능한 것**: 예: `*[FadeIn(d, shift=DOWN) for d in dots]` |
| `lag_ratio` | `float` | `0.05` | 지연 비율 (`AnimationGroup`의 `0`과 다름). **전달 가능한 것**: 0~1 |
| `**kwargs` | `Any` | — | `AnimationGroup`과 동일: `group`, `run_time=None`, `rate_func=linear` 및 공통 `Animation` 매개변수 |

> **반환**: `Animation` (`play`에 전달).

#### 예제: 5개의 색 점이 스트리밍 스태거로 페이드 인

서로 다른 색의 `FadeIn` 다섯 개가 `LaggedStart`에 전달되고, 지연 비율이 0.3으로 높아집니다. 점들이 스트림처럼 차례로 페이드 인됩니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("01-LaggedStart", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l1 = Text("LaggedStart(*[FadeIn(d, shift=DOWN) for d in dots],", font_size=30, color=GREY_B)
        l2 = Text("            lag_ratio=0.3, run_time=2.5)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        cols = [RED, YELLOW, GREEN, BLUE, PURPLE]   # 5개 레인의 색상
        dots = VGroup(*[Dot(radius=0.18, color=c).shift(LEFT * 4.4 + RIGHT * 2.2 * i + DOWN * 1.8)   # 5개의 색 점
                        for i, c in enumerate(cols)])
        win.play(FadeIn(sig, shift=DOWN), run_time=0.9)   # 라벨 페이드 인
        win.play(LaggedStart(                                    # param "*animations" (서로 다른 색의 5개 FadeIn)
            *[FadeIn(d, shift=DOWN) for d in dots],
            lag_ratio=0.3,                                       # param "lag_ratio" (스트리밍 스태거)
            run_time=2.5,                                        # param "run_time"
        ))
        win.play(Wait(1.6))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `AnimationGroup`과의 유일한 차이는 기본값입니다 — `LaggedStart`는 기본적으로 `lag_ratio`를 0.05로 설정하며, 여기서는 0.3으로 높였습니다. 다섯 개의 점이 스트림처럼 차례로 페이드 인되고, `run_time=1.6`이 그룹의 총 지속 시간을 제어합니다.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstart.mp4" controls width="560"></video>

> 참고: `LaggedStart` / `LaggedStartMap`은 RTM 자체 39개 클래스 내보내기 목록에 없습니다. 예제(코드 블록 참조)에서는 그냥 `from real_time_manim import LaggedStart`를 사용할 수 있으며, 이는 **내장 ManimCE 버전**입니다(최상위 = `from manim import *`이므로 `from manim import LaggedStart`는 동일한 클래스입니다). 타임라인은 평소처럼 이를 구동하며, CE와 프레임 단위로 동일합니다.

### LaggedStartMap

```python
LaggedStartMap(animation_class, mobject, arg_creator=None, run_time=2, lag_ratio=0.05, **kwargs)
```

`LaggedStartMap(LaggedStart)`을 상속하며, 소스는 `animation/composition.py`입니다. `mobject`의 **각 하위 객체**에 대해 하나의 `animation_class`를 만들어 순차적으로 재생합니다 — "클래스별로 애니메이션을 전체 패밀리에 적용"하는 가장 짧은 방법입니다. `arg_creator(submob)`는 하위 객체를 해당 애니메이션의 인자 목록으로 변환하며, 주어지지 않으면 기본적으로 하위 객체 자체가 전달됩니다. 예제 역시 manim 자체 클래스를 사용하며 실제로 렌더링되었습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | 일괄 인스턴스화할 애니메이션 클래스. **전달 가능한 것**: `FadeIn`, `ApplyMethod`, … |
| `mobject` | `Mobject` | — | 순회할 컨테이너, **하위 객체** 단위로 |
| `arg_creator` | `Callable \| None` | `None` | `submob -> (애니메이션 인자 튜플)`; `None`이면 `submob`가 유일한 인자로 전달됩니다. **전달 가능한 것**: 예: `lambda m: (m.set_color, YELLOW)` |
| `run_time` | `float` | `2` | 그룹 총 지속 시간 |
| `lag_ratio` | `float` | `0.05` | 지연 비율 (`**kwargs`에 다시 전달되면 제거되며, 이 매개변수가 우선합니다) |
| `**kwargs` | `Any` | — | **각각의** `animation_class` 인스턴스에 전달되는 매개변수 (예: `rate_func=there_and_back`) |

> **반환**: `Animation` (`play`에 전달).

#### 예제: arg_creator가 각 글자를 순차적으로 노란색으로 칠한 후 다시 되돌림

`arg_creator`는 "manim"의 각 글자를 `ApplyMethod(set_color)`로 변환합니다. 각 글자가 노란색으로 칠해진 후 `there_and_back`을 통해 원래 색으로 돌아갑니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("01-LaggedStartMap", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l1 = Text("LaggedStartMap(ApplyMethod, words,", font_size=30, color=GREY_B)
        l2 = Text("   lambda m: (m.set_color, YELLOW),", font_size=30, color=GREY_B)
        l3 = Text("   lag_ratio=0.15, run_time=3.2, rate_func=there_and_back)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        words = Text("manim", font_size=64, color=GREY_B).shift(DOWN * 1.9)   # 글자별로 칠해질 단어
        win.play(FadeIn(sig, shift=DOWN), FadeIn(words), run_time=0.9)   # 라벨과 단어 페이드 인
        win.play(LaggedStartMap(                                 # param "animation_class / mobject / arg_creator"
            ApplyMethod, words,
            lambda m: (m.set_color, YELLOW),                     # param "arg_creator" (submob -> 인자 튜플)
            lag_ratio=0.15,                                      # param "lag_ratio"
            run_time=3.2,                                        # param "run_time"
            rate_func=there_and_back,                            # param "**kwargs" (각 자식 애니메이션에 전달됨)
        ))
        win.play(Wait(1.6))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 5개의 `ApplyMethod`를 직접 작성할 필요 없이 `LaggedStartMap`이 "manim"의 각 글자를 순회하고 `arg_creator`가 하위 객체를 애니메이션 인자로 변환합니다(여기서는 노란색으로 칠함). `there_and_back`이 `**kwargs`를 통해 각 자식 애니메이션에 전달되므로, 글자가 칠해진 후 원래 색으로 돌아갑니다.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstartmap.mp4" controls width="560"></video>

> 참고: `LaggedStartMap`의 `**kwargs`는 그룹 수준 매개변수가 아니라 **각 자식 애니메이션**에 전달됩니다 (여기서 `rate_func=there_and_back`처럼). `arg_creator`가 주어지지 않으면 하위 객체 자체가 유일한 인자로 사용됩니다.

---

관련: [Succession](02-Succession-순차-재생.md) · [특수 등장: Broadcast](../이동과-회전/03-특수-등장-Broadcast.md) · [Scene.play / wait / pause / wait_until 매개변수](../공통/02-Scene.play-wait-pause-wait_until-매개변수.md)
