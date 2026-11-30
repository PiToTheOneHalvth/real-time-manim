# 비율 함수

비율 함수는 애니메이션 진행률 `t ∈ [0, 1]`을 실제 진행률 `f(t)`로 매핑합니다. `play(..., rate_func=...)`를 통해 전달하면, 동일한 이동이라도 곡선이 달라지면 완전히 다른 느낌을 줍니다.

일반적인 함수들은 최상위 레벨에서 내보내집니다(`rate_func=smooth`). 표준 이징 `ease_*`는 **내보내지지 않으므로** `rate_func=rate_functions.ease_out_bounce`처럼 작성해야 합니다. `smoothstep` / `smootherstep` 및 `ease_*` 계열과 같은 근접한 변형들은 일반 폴백을 거치며, RTM에서 점별 평가로 렌더링됩니다(`use_vectorized=False`; 스칼라 구현도 동일하게 안전합니다).

세 개의 예제는 각각 "네 가지 일반적인 곡선", "네 가지 장식된 곡선", "하나의 움직임 × 네 가지 비율"을 그립니다. 모두 RTM에서 렌더링되었습니다.

> **2026-10-17 업데이트 (통합 계산)**: manim 0.21에서 `manim.utils.rate_functions` 모듈은 **50개의 이름을 정의**합니다 = **47개의 비율 함수** (`__all__`에 명시적으로 17개 + 모듈 속성으로 취급되는 전체 `ease_*` 계열 30개) + 2개의 데코레이터 (`unit_interval` / `zero`) + 1개의 `Protocol` (`RateFunction`) — 이 페이지의 네 섹션 12 + 5 + 30 + 3 = 50 항목과 일치합니다. `real_time_manim`은 최상위 레벨에서 **17개**를 내보냅니다 (12개의 일반 함수 + 5개의 특수/팩토리). 30개의 `ease_*`와 데코레이터/`Protocol`은 최상위 레벨에 없으며 `rate_functions.` 접두사가 필요합니다.

## `rate_func` (`play`의 애니메이션 매개변수)

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | `smooth` | 최상위 일반 함수 (`linear`, `smooth`, `rush_into`, …), 팩토리 제품 (`squish_rate_func(smooth, 0.2, 0.8)`), 또는 `rate_functions.ease_*` 표준 이징이 될 수 있습니다. 입력 `t ∈ [0, 1]`, 출력은 실제 진행률 (**0-1을 초과할 수 있음** — 이동에는 괜찮지만, `set_opacity` 같은 속성에는 오버슈팅 함수를 사용하지 마세요) |

#### 예제: 하나의 움직임 × 네 가지 비율

네 개의 레인은 완전히 동일한 이동 트랙을 그립니다. 각 트랙 왼쪽의 작은 상자에는 해당 레인의 비율 곡선 썸네일이 있고, 네 개의 같은 색 점이 함께 시작합니다 — `rate_func`만 다를 뿐, 위치가 즉시 갈라집니다. `there_and_back` 점은 끝에서 다시 시작점으로 돌아갑니다.

```python
from real_time_manim import Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, \
    FunctionGraph, BLUE, GREEN, RED, YELLOW, GREY_B, UP, DOWN, LEFT, \
    FadeIn, Write, Create
from real_time_manim import linear, rush_into, smooth, \
    there_and_back
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateMotionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # manim 창 "self"를 RTM 창 "win"에 바인딩
        title = Text("02-rate_func on a shift", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        names = ["linear", "smooth", "rush_into", "there_and_back"]   # 레인당 하나의 비율
        funcs = [linear, smooth, rush_into, there_and_back]
        cols = [GREY_B, BLUE, GREEN, RED]
        xs0, xs1 = -2.4, 6.0   # 이동 트랙의 시작과 끝 (네 개 모두 동일)
        mx0, mx1 = -5.0, -3.0   # 왼쪽 작은 곡선 상자의 수평 범위
        lanes, dots = [], []
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            y = 1.9 - i * 1.2   # 각 레인의 y 좌표
            box = Rectangle(width=mx1 - mx0, height=1.0, stroke_width=1)
            box.set_stroke(GREY_B, 1, opacity=0.5).set_fill(opacity=0)   # 플롯 영역으로 사용할 빈 작은 상자
            box.move_to([(mx0 + mx1) / 2, y, 0])
            lab = Text(nm, font_size=15, color=c).next_to(box, LEFT, buff=0.25)   # 곡선 상자 왼쪽의 레인 이름

            def g(u, f=f):   # 이 레인의 비율 함수를 상자 안에 그립니다 (x 0→1, y 0→1)
                t = (u - mx0) / (mx1 - mx0)
                v = f(t)
                v = 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)   # 범위 밖 값을 상자 가장자리로 클램프
                return y + (v - 0.5) * 0.8   # f=0 → 상자 하단, f=1 → 상자 상단

            curve = FunctionGraph(g, x_range=[mx0, mx1, (mx1 - mx0) / 40],
                                  color=c, stroke_width=3)   # 이 레인의 비율 곡선 썸네일
            trk = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            trk.set_stroke(opacity=0.4)   # 이동 트랙 (반투명 회색 선)
            dot = Dot([xs0, y, 0], radius=0.13, color=c)   # 곡선과 같은 색의 시작 점
            lanes += [box, lab, curve, trk]
            dots.append((dot, y, f))
        note = Text("same shift, only rate_func differs", font_size=19, color=YELLOW).to_edge(DOWN)   # 하단 메모
        win.play(FadeIn(VGroup(*lanes)), FadeIn(note), run_time=0.5)   # 네 레인과 메모가 자리 잡음
        self.add(*[d for d, _, _ in dots])   # 네 점을 씬에 추가 (모두 트랙 왼쪽 끝에서 시작)
        win.play(*[d.animate(run_time=1.6, rate_func=f).move_to([xs1, y, 0])
                   for d, y, f in dots])   # "rate_func" 매개변수: 하나의 움직임 × 네 가지 비율이 함께 시작
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 네 레인은 트랙, 시작점, 지속 시간이 동일합니다. 유일한 변수는 `animate`에 전달되는 `rate_func`입니다.

- `linear`는 일정한 속도로 이동합니다.
- `smooth`는 양 끝에서 느리고 중간에서 빠릅니다.
- `rush_into`는 극도로 느리게 시작하여 끝에서 전력 질주합니다.
- `there_and_back`은 끝까지 갔다가 시작점으로 돌아옵니다.

각 작은 상자 안의 같은 색 곡선은 해당 레인의 `f(t)` 모양입니다. 점의 실시간 위치는 프레임마다 곡선 높이와 일치합니다.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-motion.mp4" controls width="560"></video>

> 참고:
>
> - `rate_func`는 이징 타임스탬프가 아니라 **진행률→진행률** 함수를 받습니다.
> - `there_and_back` / `wiggle` 같은 함수는 애니메이션 끝에서 0으로 돌아오므로 이동에서는 "시작점으로 복귀"로 나타납니다. `set_fill(opacity=...)`처럼 엄격한 0-1 속성을 구동하는 데 사용하면 오작동합니다.

## 일반 비율 함수 (최상위 레벨에서 직접 사용 가능) (12)

| 함수 | RTM | 빈도 | 곡선 모양 |
| --- | --- | --- | --- |
| `linear` | — | 🔴 | 항등선 `y = t`, 일정한 속도 |
| `smooth` | — | 🔴 | S자형 시그모이드 (`inflection=10`), 부드러운 시작과 끝 — **대부분 애니메이션의 Manim 기본값** |
| `smoothstep` | — | 🟡 | `3t²−2t³`, 끝점에서 1차 도함수 0, 고전적인 SmoothStep |
| `smootherstep` | — | 🟡 | `6t⁵−15t⁴+10t³`, 끝점에서 1차 및 2차 도함수 0, smoothstep보다 부드러움 |
| `smoothererstep` | — | ⚪ | 3차 부드러움 버전 (3차 도함수까지 0), 가장 부드러운 S자 형태 |
| `there_and_back` | — | 🔴 | 왕복: 0→1→0, 중간 지점에서 가장 빠름, "바운스 후 리셋"에 좋음 |
| `there_and_back_with_pause` | — | 🟡 | 위와 같지만 `pause_ratio=1/3` 시간 동안 먼 끝에서 유지한 후 복귀 |
| `exponential_decay` | — | 🔴 | `1−e^(−t/0.1)`: 거의 끝에서 즉시 급등한 후 긴 꼬리가 수렴; "날아와서 안정"에 좋음 |
| `rush_into` | — | 🟡 | 가속 곡선: 매우 느린 시작, 끝으로 강하게 돌진 (급정지) |
| `rush_from` | — | 🟡 | 감속 곡선: 강한 시작, 부드러운 정착 |
| `slow_into` | — | ⚪ | 사분원 `sqrt(1−(1−t)²)`: 최고 속도로 시작하여 0으로 감쇠 (이즈인 없음) |
| `double_smooth` | — | ⚪ | 각 절반에 `smooth` 적용; 중간 지점 근처에서 잠깐 "일시 정지" |

#### 예제: 네 가지 일반 비율 함수 곡선

x축에 진행률 `t`, y축에 실제 진행률 `f(t)`를 놓은 좌표계에서 `linear`, `smooth`, `rush_into`, `rush_from` 네 곡선을 하나씩 그립니다. 오른쪽에는 같은 색 범례가 있습니다. `f(t)`가 대각선보다 위에 있으면 애니메이션이 앞서 가고, 아래에 있으면 뒤처집니다.

```python
from real_time_manim import Scene, Text, VGroup, Arrow, FunctionGraph, BLUE, \
    GREEN, RED, YELLOW, GREY_B, UP, DOWN, LEFT, FadeIn, Write, Create
from real_time_manim import linear, rush_from, rush_into, smooth
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveCommonDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # manim 창 "self"를 RTM 창 "win"에 바인딩
        title = Text("02-common rate_funcs", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        x0, x1, y0, y1 = -6.0, 2.6, -2.4, 1.8   # 플롯 영역: t 왼쪽→오른쪽, f(t) 아래→위
        lo, hi = -0.05, 1.05   # 세로 표시 범위 (양 끝에 5% 여백)

        def plot(f, color):   # 비율 함수를 곡선으로 그립니다: 화면 x를 t로 매핑한 후 f(t)를 플롯 영역에 매핑
            def g(u):
                t = (u - x0) / (x1 - x0)   # 화면 x → 진행률 t
                y = f(t)   # 비율 함수가 제공하는 실제 진행률
                if y < lo:
                    y = lo   # 범위 밖 값을 클램프 (예제 2의 wiggle은 0-1을 오버슈팅)
                elif y > hi:
                    y = hi
                return y0 + (y - lo) / (hi - lo) * (y1 - y0)   # 씬 y 좌표로 매핑
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   # x축: 진행률 t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   # y축: 실제 진행률 f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   # x축 이름
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   # y축 이름
        l0 = Text("0", font_size=18, color=GREY_B).next_to([x0, y0, 0], DOWN, buff=0.15)   # 원점 눈금
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   # t=1 눈금
        l1f = Text("1", font_size=18, color=GREY_B).next_to([x0, y1, 0], LEFT, buff=0.15)   # f(t)=1 눈금
        win.play(FadeIn(VGroup(xax, yax, lt, lf, l0, l1t, l1f)), run_time=0.4)   # 축 먼저 배치

        names = ["linear", "smooth", "rush_into", "rush_from"]   # 네 가지 일반 비율 함수
        funcs = [linear, smooth, rush_into, rush_from]
        cols = [GREY_B, BLUE, GREEN, RED]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   # i번째 곡선
            lab = Text(nm, font_size=17, color=c).move_to([3.2, 1.2 - i * 0.8, 0])   # 오른쪽의 같은 색 범례
            win.play(Create(g), run_time=0.6)   # 각 곡선을 차례로 그리기
            win.play(FadeIn(lab), run_time=0.2)   # 그런 다음 이름 추가
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 먼저 "t 가로, f(t) 세로" 좌표계를 설정한 다음 네 가지 일반 비율 함수를 하나씩 그립니다.

- 회색 `linear`는 대각선 (일정 속도)입니다.
- 파란색 `smooth`는 S자 형태로, 양 끝에서 부드럽고 중간에서 가파릅니다.
- 초록색 `rush_into`는 전체적으로 대각선 아래에 있습니다 (느린 시작, 나중에 따라잡음).
- 빨간색 `rush_from`은 그 반대입니다 (빠른 시작, 느린 끝).

네 곡선은 하나의 `plot` 래퍼를 공유합니다: 화면 x 좌표를 `t`로 다시 매핑하고, `f(t)`를 플롯 영역에 선형 매핑합니다.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_common.mp4" controls width="560"></video>

> 참고:
>
> - `linear` / `smooth` 같은 12개의 일반 함수는 `manim` 최상위 레벨에서 직접 내보내집니다. `from manim import linear` 또는 `from manim.utils.rate_functions import linear` 모두 작동합니다.
> - `smoothstep` 계열은 별도로 나열되지 않은 경우 점별 평가(`use_vectorized=False`)를 사용하는 일반 폴백을 거칩니다. 곡선 모양은 동일하지만 벡터화 빠른 경로를 타지 않습니다.

## 특수 목적 및 팩토리 함수 (5)

| 함수 | RTM | 빈도 | 곡선 모양 및 용도 |
| --- | --- | --- | --- |
| `running_start(t, pull_factor=-0.5)` | — | 🟡 | 먼저 약간 **뒤로** 당긴 후 끝으로 돌진 — 스프링 같은 "예상" 느낌 |
| `wiggle(t, wiggles=2)` | — | 🟡 | `there_and_back × sin(wiggles·π·t)`, 0과 1 사이를 `wiggles`번 진동 |
| `lingering` | — | ⚪ | `[0, 0.8]`에서 선형, 마지막 20% 동안 정지 유지 (여운 있는 마무리) |
| `not_quite_there(func=smooth, proportion=0.7)` | — | 🟡 | **팩토리**: `func` 결과의 `proportion`만큼만 도달, 항상 "거의 다 왔지만 아직" |
| `squish_rate_func(func, a=0.4, b=0.6)` | — | 🔴 | **팩토리**: `func`를 시간 간격 `[a, b]`로 압축, 이전에는 0, 이후에는 1 유지 |

#### 예제: 팩토리 / 왕복 / 표준 이징 곡선

동일한 좌표계에서 네 가지 "장식된" 비율 함수:

- `squish_rate_func(smooth, 0.2, 0.8)`은 S 곡선을 0.2-0.8로 압축합니다.
- `wiggle(t, 3)`은 세 번 진동합니다.
- `lingering`은 끝에서 여운을 남깁니다.
- `rate_functions.ease_out_bounce`는 착지 시 튀는 공입니다.

이 그룹은 0-1을 오버슈팅하므로 y축 범위를 −1.1-1.4로 넓힙니다.

```python
from real_time_manim import Scene, Text, VGroup, Arrow, FunctionGraph, RED, \
    YELLOW, TEAL, PURPLE, GREY_B, UP, DOWN, LEFT, FadeIn, Write, Create
from real_time_manim import rate_functions
from real_time_manim import lingering, smooth, squish_rate_func, \
    wiggle
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveFactoryDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # manim 창 "self"를 RTM 창 "win"에 바인딩
        title = Text("02-squish / wiggle / ease", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        x0, x1, y0, y1 = -6.0, 2.6, -2.4, 1.8   # 플롯 영역
        lo, hi = -1.1, 1.4   # 이 그룹은 0-1을 오버슈팅 (wiggle은 진동, ease는 뒤로 당김), 범위 확대

        def ypos(v):   # f 값을 씬 y 좌표로 변환 (눈금 레이블용)
            return y0 + (v - lo) / (hi - lo) * (y1 - y0)

        def plot(f, color):   # 마찬가지로 비율 함수를 곡선으로 그립니다
            def g(u):
                t = (u - x0) / (x1 - x0)   # 화면 x → 진행률 t
                y = f(t)   # 비율 함수가 제공하는 실제 진행률
                if y < lo:
                    y = lo   # 표시 범위로 클램프
                elif y > hi:
                    y = hi
                return ypos(y)
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   # x축: 진행률 t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   # y축: 실제 진행률 f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   # x축 이름
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   # y축 이름
        ticks = VGroup(*[Text(v, font_size=17, color=GREY_B).next_to([x0, ypos(float(v)), 0], LEFT, buff=0.15)
                         for v in ("1", "0", "-1")])   # 세 개의 y축 눈금: 1 상단, 0 중간, -1 하단
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   # t=1 눈금
        win.play(FadeIn(VGroup(xax, yax, lt, lf, ticks, l1t)), run_time=0.4)   # 축 먼저 배치

        names = ["squish(smooth, .2, .8)", "wiggle(t, 3)", "lingering", "ease_out_bounce"]   # 네 가지 "장식된" 비율 함수
        funcs = [squish_rate_func(smooth, 0.2, 0.8), lambda t: wiggle(t, 3),
                 lingering, rate_functions.ease_out_bounce]
        cols = [PURPLE, RED, YELLOW, TEAL]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   # i번째 곡선
            lab = Text(nm, font_size=16, color=c).move_to([3.4, 1.2 - i * 0.8, 0])   # 오른쪽의 같은 색 범례
            win.play(Create(g), run_time=0.6)   # 각 곡선을 차례로 그리기
            win.play(FadeIn(lab), run_time=0.2)   # 그런 다음 이름 추가
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 네 곡선 각각은 하나의 "장식"입니다.

- 보라색은 팩토리 `squish_rate_func(smooth, 0.2, 0.8)`의 결과물입니다 — 전체 범위를 차지하던 S 곡선이 0.2-0.8로 압축됩니다 (양 끝에서 수평).
- 빨간색 `wiggle(t, 3)`은 0과 1 사이를 세 번 앞뒤로 흔듭니다.
- 노란색 `lingering`은 80%를 완료한 후 멈춰 있습니다.
- 청록색 `ease_out_bounce`는 표준 이징 중 착지 바운스입니다: 1을 지나 오버슈팅했다가 다시 튀어오릅니다.

이 네 가지는 함께 비율 함수가 미리 정의된 이름일 필요가 없음을 보여줍니다: 팩토리로 즉석에서 만들 수 있으며, 0-1을 오버슈팅할 수도 있습니다.

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_factory.mp4" controls width="560"></video>

> 참고:
>
> - `squish_rate_func`는 **팩토리**입니다 — 반드시 호출해야 합니다 (`squish_rate_func(smooth, 0.2, 0.8)`이 새 함수를 반환). `rate_func=squish_rate_func`라고 쓰면 팩토리 자체를 전달하여 런타임에만 오류가 발생합니다.
> - `ease_out_bounce`는 최상위 레벨에서 내보내지지 않습니다. 전체 `rate_functions.ease_out_bounce`로 작성하세요.

## 표준 이징 `rate_functions.ease_*` (30개, easings.net에서)

> 10개 계열 × 3종류 (`_in` 이즈인 / `_out` 이즈아웃 / `_in_out` 양쪽), **모두 `rate_functions.` 접두사 필수**; 예제 2에 이미 `ease_out_bounce` (착지 바운스)가 있으며, 그 계열의 나머지도 동일한 방식으로 그려집니다.

| 계열 | 이즈인 `ease_in_*` | 이즈아웃 `ease_out_*` | 이즈인아웃 `ease_in_out_*` | 계열 특성 |
| --- | --- | --- | --- | --- |
| `_sine` | 느린 시작 사인 가속 | 느린 마무리 사인 감속 | 양 끝 느림, 중간 빠름 | 가장 부드러움, 오버슈팅 없음 |
| `_quad` | 2차 가속 시작 | 끝으로 2차 감속 | 2차, 양 끝 느림 | 기본적인 가속 느낌 |
| `_cubic` | 3차 시작 (처음에는 거의 안 움직임) | 3차 마무리 | 3차, 양 끝 느림 | 차수가 높을수록 중간이 더 날카로움 |
| `_quart` | 4차 시작 | 4차 마무리 | 4차, 양 끝 느림 | 위와 같지만 더 극단적 |
| `_quint` | 5차 시작 | 5차 마무리 | 5차, 양 끝 느림 | 10개 계열 중 시작이 가장 둔한 다항식 |
| `_expo` | 지수: 처음 90% 동안 거의 안 움직임 | 지수: 즉시 도달 후 미세 조정 | 양 끝에서 거의 정지 | 가장 강한 대비 |
| `_circ` | 원호 이즈인 | 원호 이즈아웃 | 원형, 양 끝 느림 | 경계에서 독특한 직각 느낌 |
| `_back` | 뒤로 당긴 후 오버슈팅, 복귀 | 목표를 지나친 후 한 번 반동 | 각 끝에서 한 번 뒤로 당김 | **당김/오버슈팅 있음** |
| `_elastic` | 시작에서 스프링 늘어남 진동 (음수 가능) | 끝에서 스프링 반동 진동 | 양 끝에서 진동 | 가장 뚜렷한 진동, [0,1] 초과 가능 |
| `_bounce` | 역방향 바운스 (재생된 착지처럼) | 착지 시 여러 번 튀는 공 | 양 끝에서 바운스 | 계단식 바운스 |

> 참고: `_back`, `_elastic`, `_bounce`의 중간 값은 `[0, 1]`을 초과합니다. 이동 애니메이션에는 괜찮지만 `set_opacity` 같은 엄격한 0-1 속성을 구동하는 데 사용하지 마세요.

## 데코레이터와 프로토콜 (드물게 사용, 3개)

> 이 3개의 이름은 `manim` 최상위 레벨에서 내보내지지 않으며 `rate_functions.` 접두사가 필요합니다. RTM에 내장되어 있지 않습니다 (일반 폴백).

| 이름 | 종류 | 의미 |
| --- | --- | --- |
| `unit_interval(func)` | 데코레이터 | `t<0 → 0`, `t>1 → 1`을 보장하고, 원래 함수는 구간 내에서만 호출합니다. 모든 "정상 진행" 비율 함수에 적용됩니다 |
| `zero(func)` | 데코레이터 | `t`가 `[0,1]` 밖이면 0을 반환하도록 보장합니다. `there_and_back`, `wiggle`이 "끝에서 리셋"에 사용합니다 |
| `RateFunction` | Protocol 클래스 | 타입 어노테이션용: `def __call__(self, t: float, *args, **kwargs) -> float` |

시연되지 않음: `unit_interval` / `zero` / `RateFunction` — 데코레이터는 다른 함수를 감싸고 Protocol은 타입 전용이므로 별도의 클립은 원래 함수와 프레임이 동일합니다 (예제 1의 곡선은 이미 `unit_interval` 적용 후의 최종 형태입니다).

`smoothstep` / `smootherstep` / `smoothererstep` / `double_smooth` / `slow_into` / `exponential_decay` / `there_and_back_with_pause` 및 기타 S자 변형, 그리고 나머지 29개의 `ease_*` — 예제 1/2와 정확히 동일하게 그려집니다 (동일한 `plot` 사용). 모양 차이는 위 표에 있습니다.

`running_start` / `not_quite_there` 및 기타 나열되지 않은 것들은 일반 폴백을 거칩니다. 모양은 표를 참조하세요.

---

관련: [Colors](01-Colors.md) | [Directions and Constants](03-Directions-and-Constants.md)