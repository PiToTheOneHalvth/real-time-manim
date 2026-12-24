# Succession: 순차 재생

핸드북의 "8. 애니메이션 구성"의 두 번째 절반: 한 애니메이션이 끝나야 다음 애니메이션이 재생되는 직렬 구성으로, 한 번에 하나의 하위 애니메이션만 실행됩니다. RTM 자체 구현을 사용하며 렌더링이 검증되었습니다. `Wait`을 하위 애니메이션으로 직접 사용하여 빈 구간을 남길 수 있습니다.

## Parameters

### Succession

```python
Succession(*animations, lag_ratio=1, **kwargs)
```

`Succession(AnimationGroup)`을 상속하며, 소스는 `animation/composition.py`입니다. **하나가 끝나야 다음이 재생됩니다** (`lag_ratio` 기본값이 `1`로 고정, 즉 100% 연속), 서사적 순서를 배열하는 데 사용됩니다: 대기 → 추가 → 대기 → 변환… 여러 동작 조각을 하나의 `play`로 모읍니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | 하위 애니메이션 (리스트/제너레이터는 자동으로 펼쳐지고, 각각 `prepare_animation`을 거칩니다). **전달 가능한 것**: 모든 애니메이션, `.animate` 빌더, `Wait` |
| `lag_ratio` | `float` | `1` | 고정 기본값인 100% 연속; 1 미만으로 설정하면 인접 애니메이션이 겹치게 됩니다. RTM 자체 `Succession`이 이제 RTM의 `AnimationGroup`을 상속하므로 이 매개변수가 적용됩니다 |
| `**kwargs` | `Any` | — | `AnimationGroup`과 동일: `group`, `run_time=None`, `rate_func=linear` 및 공통 `Animation` 매개변수; `run_time`이 이제 승인됩니다: `None`이 아니면 전체 직렬 축을 비례적으로 늘립니다 (`None` = 하위 애니메이션들의 `run_time` 합) |

> **반환값**: `Animation` (`play`에 전달).

> `Wait` (이미 지원됨)은 `Succession` 타임라인에 하위 애니메이션으로 바로 넣어 두 동작 사이에 빈 구간을 남길 수 있습니다; `Animation` 기본 클래스도 채움재로 직접 인스턴스화할 수 있습니다 ([대기, 속도 및 속도](../대기와-속도/01-대기-속도-및-배속-Wait-ChangeSpeed-Animation.md) 참조).
>
> `AnimationGroup`과 `LaggedStart`/`LaggedStartMap`에 대한 측정된 결론은 [01-AnimationGroup-및-지연-비율-LaggedStart-LaggedStartMap](01-AnimationGroup-및-지연-비율-LaggedStart-LaggedStartMap.md)를 참조하세요.

#### 예제: 이동 → 이동 → 빈 구간 → 색상 변경, 하나의 play로 예약된 네 개의 세그먼트

세 개의 정사각형이 정렬되고, 단일 `play`가 네 세그먼트 모두를 "이동 → 이동 → `Wait` 빈 구간 → 색상 변경"으로 직렬 타임라인에 예약합니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("02-Succession", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l1 = Text("Succession(sq1.animate.move_to(sq2),", font_size=30, color=GREY_B)
        l2 = Text("           sq2.animate.move_to(sq3), Wait(1.2),", font_size=30, color=GREY_B)
        l3 = Text("           sq3.animate(run_time=1.5).set_color(RED))", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        sq1 = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.6 + DOWN * 2.1)   # 파란 정사각형
        sq2 = Square(side_length=1.1, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.1)   # 초록 정사각형
        sq3 = Square(side_length=1.1, color=GREY_B).shift(RIGHT * 3.6 + DOWN * 2.1)   # 회색 정사각형
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(sq1, sq2, sq3)), run_time=0.9)   # 라벨과 정사각형 페이드 인
        win.play(Succession(                                      # 매개변수 "*animations" (4개의 하위 애니메이션)
            sq1.animate(run_time=1.7).move_to(sq2.get_center()),
            sq2.animate(run_time=1.7).move_to(sq3.get_center()),
            Wait(1.2),                                            # 매개변수 "*animations" (빈 세그먼트로 직접 사용된 Wait)
            sq3.animate(run_time=1.5).set_color(RED),
        ))
        win.play(Wait(1.6))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 파란 정사각형이 초록 정사각형 위치로 이동하고(1초), 그 후 초록 정사각형이 회색 정사각형 위치로 이동하고(1초), 그 다음 `Wait(0.6)`이 0.6초 동안 빈 구간을 남기고, 마지막으로 회색 정사각형이 0.8초에 걸쳐 빨간색으로 변합니다.

네 세그먼트가 하나의 `play`로 모입니다; 한 번에 하나의 작은 세그먼트만 움직이므로 순서가 절대적으로 신뢰할 수 있습니다 (`AnimationGroup`의 병렬/지그재그 동작과 대조). 그룹 수준 `run_time`이 전달되지 않으면 총 지속 시간은 하위 애니메이션들의 `run_time` 합입니다.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-succession.mp4" controls width="560"></video>

> 참고: `Succession`에 그룹 수준 `run_time`이 주어지지 않으면 총 지속 시간 = 하위 애니메이션들의 `run_time` **합**입니다; `run_time`을 전달하면 전체 직렬 축을 비례적으로 늘립니다. `Wait`을 하위 애니메이션으로 간단히 전달할 수 있습니다. 하위 애니메이션들이 **겹치길** 원하면 `lag_ratio`를 1 미만으로 설정하거나, `AnimationGroup(lag_ratio=0.5)` / `LaggedStart`로 전환하세요.

#### 예제: 전체 직렬 타임라인에 적용된 rate_func=smooth

두 개의 원이 차례로 위로 이동합니다; 그룹 수준 `rate_func=smooth`가 전체 직렬 타임라인에 적용됩니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionRateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("02-SuccessionRateFunc", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l1 = Text("Succession(a.animate.shift(UP), b.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("           rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        a = Circle(radius=0.55, color=RED).set_fill(RED, 0.5).shift(LEFT * 2.2 + DOWN * 2.3)   # 빨간 원
        b = Circle(radius=0.55, color=BLUE).set_fill(BLUE, 0.5).shift(RIGHT * 2.2 + DOWN * 2.3)   # 파란 원
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(a, b)), run_time=0.9)   # 라벨과 원 페이드 인
        win.play(Succession(                                      # 매개변수 "rate_func" (전체 직렬 타임라인에 적용)
            a.animate(run_time=1.7).shift(UP * 1.6),
            b.animate(run_time=1.7).shift(UP * 1.6),
            rate_func=smooth,
        ))
        win.play(Wait(1.6))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 두 원이 차례로 위로 이동하고, `smooth`가 전체 직렬 타임라인에 걸쳐 **그룹 수준** `rate_func`로 작용합니다 — 전체의 시작과 끝이 이즈 인/아웃되고 중간 접합부도 매끄럽습니다. 각 하위 애니메이션이 개별적으로 이즈를 적용하는 대신 말이죠.

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-ratefunc.mp4" controls width="560"></video>

> 참고: 그룹 수준 `rate_func`는 **전체 직렬 타임라인**에 작용합니다 (시작/끝에서 이즈, 이음새에서 매끄러움); 한 하위 애니메이션의 리듬을 조정하려면 해당 하위 애니메이션의 자체 생성자에 `rate_func`를 작성하세요.

### 지연 비율과의 차이

| | `Succession` | `AnimationGroup(lag_ratio=...)` | `LaggedStart` |
| --- | --- | --- | --- |
| 기본 리듬 | `lag_ratio=1`, 완전 직렬 | `lag_ratio=0`, 완전 병렬 | `lag_ratio=0.05`, 약간 지그재그 |
| 어느 순간에나 | 하나의 하위 애니메이션만 | 모두 / 비율에 따라 겹침 | 대부분 겹침 |
| 일반적인 용도 | 서사적 순서, 단계별 설명 | 나란히 동작, 전체 구성 | 하나씩 나타나는 스트리밍 등장 |

시연되지 않음: `lag_ratio` — 지원되지만 여기서는 시연되지 않음; `run_time` — 지원되지만 (None이 아니면 전체 직렬 축을 비례적으로 늘림) 여기서는 시연되지 않음 (예제에서 전달하지 않으므로 기본값은 하위 애니메이션들의 `run_time` 합입니다).

---

관련: [AnimationGroup 및 지연 비율](01-AnimationGroup-및-지연-비율-LaggedStart-LaggedStartMap.md) · [대기, 비율 및 속도](../대기와-속도/01-대기-속도-및-배속-Wait-ChangeSpeed-Animation.md) · [업데이터 애니메이션](../Updater-애니메이션/01-업데이터-애니메이션과-업데이터-도구-UpdateFromFunc-및-관련-클래스들.md)