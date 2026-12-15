# Fade 패밀리: FadeIn / FadeOut

가장 흔히 쓰이는 등장 및 소멸 애니메이션입니다. `FadeIn`은 "완전 투명 + (선택적) 오프셋/스케일" 상태에서 정상 상태로 페이드 인하고, `FadeOut`은 그 반대로 페이드 아웃한 뒤 씬에서 스스로 제거됩니다. `shift` / `target_position` / `scale`이 결합되어 이동, 스케일링, 투명도의 복합 효과를 만듭니다.

## 매개변수

### `FadeIn`

```python
FadeIn(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> 소스에서 `FadeIn.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)` (RTM 자체 구현, `real_time_manim/animations/fade_in.py`). 위 줄은 **실제로 사용 가능한 병합된 시그니처**이며 두 버전 모두 동일합니다.

`FadeIn(Animation)`을 상속합니다. 세 가지 선택적 매개변수는 각각 다음을 담당합니다.

- `shift`는 방향을 결정합니다.
- `target_position`은 시작 위치를 결정합니다.
- `scale`은 시작 크기를 결정합니다.

RTM 측에서 `introducer`는 **고정되지 않았습니다** (기본값 `False`; 명시적으로 `True`를 전달해도 적용되며 무해합니다).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(필수) | 하나 이상 (2개 이상이면 `Group`으로 감쌉니다). 최소 하나는 전달해야 합니다. CE 버전은 `ValueError("At least one mobject must be passed.")`를 발생시키지만, RTM 자체 버전은 빈 `mobjects`에서 오류가 나지 않고 단순히 애니메이션할 객체가 없습니다. |
| `shift` | `np.ndarray \| None` | `None` | 페이드 인 시 변위 벡터 (`-shift` 방향에서 진입). `UP`/`DOWN`/`LEFT`/`RIGHT`/임의의 벡터를 **허용**합니다. `None`이고 `target_position`이 주어지지 않으면 `ORIGIN`입니다 (순수 투명도 변화). |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | 페이드 인 시작 위치. 좌표 또는 mobject를 **허용**합니다 (mobject의 **중심**을 취하고 자동으로 `shift = target_position - mobject.get_center()`를 계산). |
| `scale` | `float` | `1` | 시작 스케일 팩터: `scale`배에서 원래 크기로 스케일링하며 페이드 인합니다. 임의의 양수를 **허용**합니다. 2026-10-16부터 **리프 VMobject** (`Circle`/`Square`/`Dot`)에도 적용됩니다 (이전에는 하위 객체가 있는 컨테이너에만 작동하고 리프는 조용히 무시되었습니다). |
| `introducer` | `bool` | `False` | RTM 측에서 **고정되지 않았으며** 전달 가능 (기본값 `False`). |
| 나머지 | — | — | `Animation` 공통 매개변수 (`run_time=1.0`, `rate_func=smooth`, `lag_ratio=0`, `name`, `suspend_mobject_updating`, `reverse_rate_function`, `use_override`). RTM 자체 `FadeIn`은 **`Transform` 하위 클래스가 아니며** `path_arc` / `path_func` 매개변수가 없습니다 (전달해도 `**kwargs`에 흡수되어 효과 없음). |

> **반환값**: `FadeIn` 인스턴스.

#### 예제: shift / scale / target_position의 세 가지 등장 스타일

사각형 `FadeIn(sq, shift=DOWN, scale=0.5, ...)`은 아래에서 절반 크기로 자라며 제자리로 돌아오고, 원 `FadeIn(ci, target_position=ORIGIN, ...)`은 화면 중앙에서 흘러 들어옵니다.

같은 행에서 `Animation` 공통 매개변수인 `run_time` / `lag_ratio` / `name` 등을 하나씩 명시하고, 두 `FadeIn`을 하나의 `win.play`에 넣어 함께 끝나도록 합니다.

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    smooth, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("01-FadeIn", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   #write the title
        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=24, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')",
                  font_size=24, color=GREY_B)
        l3 = Text("FadeIn(c, target_position=ORIGIN)", font_size=24, color=GREY_B)
        lab1 = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #two-line "FadeIn" signature label

        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # 데모 객체 "sq"
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # 데모 객체 "ci"
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드 인
        win.play(
            FadeIn(sq,                               # "*mobjects" 중 하나
                   shift=DOWN,                       # 매개변수 "shift": 아래에서 진입
                   scale=0.5,                        # 매개변수 "scale": 절반 크기에서 전체 크기로 복원
                   run_time=1.8,                     # 매개변수 "run_time"
                   lag_ratio=0.0,                    # 매개변수 "lag_ratio"
                   name="FadeIn(Square)",            # 매개변수 "name"
                   suspend_mobject_updating=True,    # 매개변수 "suspend_mobject_updating"
                   reverse_rate_function=False,      # 매개변수 "reverse_rate_function"
                   use_override=True),               # 매개변수 "use_override"
            FadeIn(ci,                               # "*mobjects" 중 둘째 (다른 인스턴스)
                   target_position=ORIGIN,           # 매개변수 "target_position": 중앙에서 흘러 들어옴
                   run_time=1.8),                    # 매개변수 "run_time"
            run_time=1.8, rate_func=smooth,          # play 수준 "rate_func"
        )
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 라벨이 먼저 전체 호출을 배치한 다음, 두 객체가 각각 페이드 인합니다.

- 사각형은 아래에서 절반 크기로 "자라며" 제자리로 돌아옵니다 — `shift`가 방향을, `scale`이 시작 크기를 지정합니다.
- 원은 화면 중앙 `ORIGIN`에서 흘러 들어옵니다 — `target_position`이 시작 지점을 지정합니다.

괄호 안의 `run_time` / `lag_ratio` / `name` / `suspend_mobject_updating` / `reverse_rate_function` / `use_override`는 모두 `Animation` 공통 매개변수입니다. 자세한 줄별 설명은 [수명주기와 공통 매개변수](../공통/01-애니메이션-수명-주기와-공통-생성자-매개변수.md)를 참조하세요. 페이드 인이 끝나면 객체는 씬에 그대로 남아 있습니다.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadein.mp4" controls width="560"></video>

### `FadeOut`

```python
FadeOut(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> `FadeIn`과 동일합니다. RTM 자체 `FadeOut.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)`이며, 세 선택적 매개변수는 부모 클래스 `_Fade`가 가져옵니다. 위 줄은 **실제로 사용 가능한 병합된 시그니처**이며 두 버전 모두 동일합니다.

`FadeOut(Animation)`을 상속합니다. 객체가 **페이드 아웃**하여 사라지고, 완료되면 씬에서 자동으로 제거됩니다.

`remover=True`는 RTM 자체 버전에서 **고정된 값**입니다. 먼저 `super.__init__`을 호출한 다음 `self.remover = True`를 덮어쓰므로 `remover=False`를 전달해도 무시됩니다.

`shift=UP*2` 같은 것으로 "떠나가는" 효과를, `target_position=other`로 다른 객체를 향해 페이드 아웃하는 효과를 만들 수 있습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(필수) | 하나 이상 (2개 이상이면 `Group`으로 감쌉니다). 최소 하나는 전달해야 합니다. CE 버전은 `ValueError`를 발생시키지만, RTM 자체 버전은 오류가 나지 않고 애니메이션할 객체가 없습니다. |
| `shift` | `np.ndarray \| None` | `None` | 페이드 아웃 시 변위 벡터 (해당 방향으로 흘러 나감). `FadeIn`과 동일한 것을 **허용**합니다. `None`이고 `target_position`이 주어지지 않으면 `ORIGIN`입니다 (제자리에서 페이드 아웃). |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | 페이드 아웃 종료 위치. 좌표 또는 mobject를 **허용**합니다 (중심을 취하고 자동으로 `shift`를 계산). |
| `scale` | `float` | `1` | 종료 스케일 팩터: 페이드 아웃 동안 `scale`배로 축소됩니다. 임의의 양수를 **허용**합니다. 2026-10-16부터 **리프 VMobject**에도 적용됩니다 (`FadeIn`과 동일). |
| 나머지 | — | — | `FadeIn`과 동일: `Animation` 공통 매개변수 (`introducer` 기본값 `False`, 전달 가능, `remover`는 **`True`로 고정**). RTM 자체 버전에는 추가 내부 메서드 `_park_opacity(mob, value)`가 있습니다 (페인트 걷기가 방문하는 노드에 애니메이션 불투명도를 보관하며, 분리된 래퍼가 있는 하위 클래스만 재정의하면 됨), 비공개 매개변수입니다. |

> **반환값**: `FadeOut` 인스턴스.

#### 예제: shift 이동 / scale 축소 / target_position 페이드 아웃

이전 세그먼트에서 남긴 사각형과 원을 먼저 씬에 정적으로 배치한 다음, 두 개의 `FadeOut`으로 시연합니다.

- `FadeOut(sq, shift=UP, ...)`은 사각형을 위로 떠오르게 합니다.
- `FadeOut(ci, scale=0.3, target_position=ORIGIN, ...)`은 원이 중앙을 향해 페이드되면서 30%로 축소됩니다.

교체 라벨도 `FadeOut`으로 새 것으로 바꿉니다.

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    linear, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeOutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("01-FadeOut", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=30, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')   FadeIn(c, target_position=ORIGIN)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 이전 세그먼트가 남긴 시그니처 라벨
        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # 페이드 아웃할 객체 "sq"
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # 페이드 아웃할 객체 "ci"
        self.add(lab1, sq, ci)   # 데모 객체를 먼저 씬에 정적으로 배치합니다 (이 예제의 주인공은 "FadeOut")
        l3 = Text("FadeOut(sq, shift=UP, run_time=1.7)   FadeOut(ci, scale=0.3, ...)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 교체 라벨 (lab1과 같은 슬롯)
        win.play(FadeOut(lab1), FadeIn(l3, shift=DOWN), run_time=0.9)   # 이전 라벨은 페이드 아웃되고 새 라벨이 제자리에서 교체
        win.play(
            FadeOut(sq,                              # "*mobjects" 중 하나
                    shift=UP,                        # 매개변수 "shift": 위로 흘러 나감
                    run_time=1.7,                    # 매개변수 "run_time"
                    lag_ratio=0.0),                  # 매개변수 "lag_ratio"
            FadeOut(ci,                              # "*mobjects" 중 둘째
                    scale=0.3,                       # 매개변수 "scale": 페이드 아웃 중 0.3배로 축소
                    target_position=ORIGIN,          # 매개변수 "target_position": 중앙을 향해 페이드
                    run_time=1.7,                    # 매개변수 "run_time"
                    name="FadeOut(Circle)"),         # 매개변수 "name"
            run_time=1.7, rate_func=linear,          # play 수준 "rate_func"
        )
        win.play(FadeOut(l3), run_time=0.9)   # 라벨도 페이드 아웃
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 이전 세그먼트의 "결과"를 `self.add`로 씬에 직접 배치하고 (이 세그먼트의 주인공은 페이드 아웃이므로 등장 연기를 다시 할 필요가 없음), 시작 부분의 `FadeOut(lab1)` 하나가 이전 라벨을 새 라벨로 교체합니다.

그런 다음 사각형 `shift=UP`은 위로 흘러 나가고 원 `scale=0.3`은 30%로 축소되며 `target_position=ORIGIN`은 중앙을 향해 페이드합니다.

`FadeOut`이 끝나면 객체가 씬에서 자동으로 제거되므로(`remover=True`), 끝에서 라벨이 페이드 아웃된 후 화면이 깔끔하게 닫힙니다.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadeout.mp4" controls width="560"></video>

### 수동 스타일 "페이지 교체": `AnimationGroup` 일대일

매뉴얼의 고전적인 페이지 교체 관용구: 하나의 `AnimationGroup(FadeOut(old, shift=UP), FadeIn(new1, new2, shift=UP), lag_ratio=0.0)`가 이전 객체를 위로 내보내면서 동시에 새 객체들이 아래에서 교체되어 들어옵니다 (`AnimationGroup` 자체 매개변수와 추가 사용법은 [AnimationGroup과 지연 비율](../구성/01-AnimationGroup-및-지연-비율-LaggedStart-LaggedStartMap.md) 참조).

`real_time_manim` 최상위에서 가져온 `AnimationGroup`은 RTM에서 정상적으로 작동하며, 이 예제에서 사용합니다. RTM **자체 버전**은 이전에 이 조합이 "평소처럼 페이드 아웃되지만 페이드 인이 누락"되는 문제가 있었습니다. 2026-10-16에 수정되어 이제 두 버전 모두 작동합니다 (아래 참고 참조).

#### 예제: 하나는 나가고, 하나는 들어옴

빨간 사각형을 먼저 `Create`로 그린 후, 하나의 `AnimationGroup(FadeOut(x, shift=UP), FadeIn(ya, yb, shift=UP), lag_ratio=0.0)`가 이를 "노란 원 + 초록 삼각형"으로 교체합니다.

```python
from real_time_manim import Scene, Square, Circle, Triangle, Text, \
    RED, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, \
    AnimationGroup, Create, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class SwapGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("01-AnimationGroup swap", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        l4 = Text("AnimationGroup(FadeOut(x, shift=UP), FadeIn(y1, y2, shift=UP))",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 조합 시그니처 라벨
        x = (Square(side_length=1.2, color=RED).set_fill(RED, 0.6)
             .next_to(l4, DOWN, buff=0.7).shift(LEFT * 2.0))   # 교체될 빨간 사각형 "x"
        ya = Circle(radius=0.5, color=YELLOW).move_to(x)   # 교체될 객체 하나: "x"의 원래 위치에 겹침
        yb = (Triangle(color=GREEN).scale(0.9)
              .next_to(l4, DOWN, buff=0.7).shift(RIGHT * 2.0))   # 교체될 객체 둘
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드 인
        win.play(Create(x), run_time=1.3)   # 먼저 교체될 사각형을 그립니다
        win.play(
            AnimationGroup(
                FadeOut(x, shift=UP),                # 교체 아웃: 위로 흘러 나감
                FadeIn(ya, yb, shift=UP),            # 교체 인: 새 객체들이 아래에서 페이드 인
                lag_ratio=0.0,                       # 매개변수 "lag_ratio": 함께 올라가고 내려감
            ),
            run_time=2.0,
        )
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `AnimationGroup`이 "교체 아웃"과 "교체 인"을 동일한 `win.play`에 넣고, `lag_ratio=0.0`이 두 절반을 함께 오르내리게 합니다 — 영상에서 빨간 사각형이 위로 흘러가면서, 노란 원과 초록 삼각형이 "x"의 원래 위치에서 아래로부터 페이드 인하는 모습이 마치 오래된 카드가 새 카드로 교체되는 것처럼 보입니다.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-swap.mp4" controls width="560"></video>

> 참고:
>
> - `FadeIn`/`FadeOut`의 `introducer`/`remover`는 **CE 버전**에서 고정된 생성자 값이므로 명시적으로 전달하지 마십시오 (`TypeError` 발생). RTM 자체 버전은 `FadeIn(introducer=...)`을 허용합니다.
> - `FadeTransform` / `FadeTransformPieces`는 "변환" 장에 속하며 이 페이지에는 없습니다.

시연 불가 항목:

- `introducer`: RTM 자체 `FadeIn`은 **고정하지 않으며** 전달 가능 (기본값 `False`). CE 버전만 `True`로 고정하며 전달하면 `TypeError`입니다. 두 버전 간 화면 차이는 없습니다. `FadeOut`의 `remover`는 양쪽 모두 `True`로 고정되어 차이가 없습니다.
- `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` / `replace_mobject_with_target_in_scene`: RTM 자체 `FadeIn`/`FadeOut`은 `Transform` 하위 클래스가 아니며 이러한 매개변수가 없습니다 (전달하면 흡수되어 순수 페이드 인/아웃에서 보이지 않음).
- 빈 `*mobjects`: CE 버전은 `ValueError`를 발생시키고, RTM 자체 버전은 오류가 없으며, 양쪽 모두 화면에 보이는 것이 없습니다.

---

관련: [수명주기와 공통 매개변수](../공통/01-애니메이션-수명-주기와-공통-생성자-매개변수.md) · [Create와 그리기 패밀리](../생성-및-제거/01-Create와-드로잉-계열-Create-Write-DrawBorderThenFill-ShowPartial.md) · [역방향 제거](../생성-및-제거/02-역방향-제거-Uncreate-Unwrite-Add.md)