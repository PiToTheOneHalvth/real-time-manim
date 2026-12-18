# Circumscribe와 Focus (Circumscribe, FocusOn, Wiggle)

세 가지 주목 애니메이션: 객체 주위에 임시로 그려지는 프레임, 초점으로 줄어드는 글로우, 그리고 객체의 빠른 "흔들기".

## 매개변수

### `Circumscribe`

```python
Circumscribe(mobject, shape=Rectangle, fade_in=False, fade_out=False, time_width=0.3,
             buff=SMALL_BUFF, color=PURE_YELLOW, run_time=1, stroke_width=DEFAULT_STROKE_WIDTH, **kwargs)
```

**객체 주위에 임시 프레임을 그린 후 지웁니다**; **`shape`은 인스턴스가 아니라 클래스를 받는다는 점에 유의하세요**.

두 버전은 `shape`을 다르게 검증합니다:

- **CE 버전**은 `Rectangle` / `Circle`만 허용하고 그 외에는 `ValueError("shape should be either Rectangle or Circle.")`를 발생시킵니다.
- **RTM 자체 버전은 예외를 발생시키지 않습니다**: `shape is Rectangle`이면 `SurroundingRectangle`을 거치고, **그 외 모든 것은 `Circle`로 취급됩니다** (`Dot` 등을 전달하면 조용히 원을 그립니다).

**상속**: `Circumscribe(Succession)` ← `AnimationGroup` ← `Animation` (RTM 자체 상속 체인은 CE와 동형입니다).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 원으로 둘러싸일 객체 |
| `shape` | `type[Rectangle] \| type[Circle]` | `Rectangle` | 프레임 모양 **클래스** (`Rectangle` 또는 `Circle`) |
| `fade_in` | `bool` | `False` | 프레임이 페이드 인됩니다 (그리고 그리기 방향이 반전됩니다) |
| `fade_out` | `bool` | `False` | 프레임이 페이드 아웃됩니다 |
| `time_width` | `float` | `0.3` (센티널 기본값) | 이제 연결됨 (2026-10-16, 테스트 `tests/test_gap_indication_fade.py`): **명시적으로** 전달되면 (명시적 `0.3` 포함) 페이드가 아닌 분기가 `ShowPassingFlash` 빔 의미론으로 전환됩니다 (각 프레임마다 `time_width` 너비의 짧은 구간만 켜집니다); **전달되지 않으면 이전 `Create` 점진적 그리기를 유지합니다** (기존 렌더링은 프레임 단위로 동일합니다; 기본값은 센티널 객체로 식별되며 `signature`는 여전히 `0.3`을 출력합니다); `fade_in`/`fade_out=True` 분기는 이 매개변수를 **무시합니다** (이 페이지의 두 예제 모두 페이드 분기를 사용합니다) |
| `buff` | `float` | `SMALL_BUFF` | 프레임과 객체 사이의 간격 |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | 프레임 색상. RTM 자체 버전은 기본값으로 `None`을 기록하고 내부적으로 manim의 **`YELLOW`** (크림색 쪽)으로 폴백합니다 |
| `run_time` | `float` | `1` | 전체 지속 시간 (페이드 모드에서는 두 절반으로 균등하게 나뉩니다) |
| `stroke_width` | `float` | `DEFAULT_STROKE_WIDTH (=4)` | 프레임 선 너비 |
| `**kwargs` | … | — | 내부 `Succession`과 그 하위 애니메이션으로 전달됩니다 |

> **반환**: `Circumscribe` 인스턴스.

한 줄 예제:

```python
lbl = Tex("Circumscribe").scale(2)
win.play(Circumscribe(lbl, Circle, fade_out=True))
```

### `FocusOn`

```python
FocusOn(focus_point, opacity=0.2, color=GREY, run_time=2, **kwargs)
```

"초점" 효과로 **큰 글로우가 목표 지점으로 줄어들며** 작은 밝은 점을 남깁니다 (내부적으로 먼저 반지름 = 화면 반지름인 큰 `Dot`을 만든 다음 목표에 부착된 작은 점으로 변환합니다); 완료되면 자동으로 제거됩니다 (`remover=True`). **상속**: `FocusOn(Transform)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `focus_point` | `Point3DLike \| Mobject` | — (필수) | 초점 지점; mobject가 주어지면 그 중심이 사용됩니다 |
| `opacity` | `float` | `0.2` | 초점 후 글로우의 불투명도 |
| `color` | `ParsableManimColor` | `GREY` | 글로우 색상 |
| `run_time` | `float` | `2` | 지속 시간 |
| `**kwargs` | … | — | `Transform`/`Animation` 공통 매개변수 |

> **반환**: `FocusOn` 인스턴스.

한 줄 예제:

```python
win.play(FocusOn(Dot(color=PURE_YELLOW).shift(DOWN)))
```

### `Wiggle`

```python
Wiggle(mobject, scale_value=1.1, rotation_angle=0.01 * TAU, n_wiggles=6,
       scale_about_point=None, rotate_about_point=None, run_time=2, **kwargs)
```

객체가 **약간 확대되고 좌우로 `n_wiggles`번 흔들린 후** (`wiggle` rate function 사용) 정상으로 돌아옵니다. 마치 "흔들기"를 하는 것처럼요; `ApplyWave`와의 차이는 `Wiggle`은 객체 전체를 흔들지만 `ApplyWave`는 내부를 통해 파동을 전파한다는 점입니다. **상속**: `Wiggle(Animation)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 흔들릴 객체 |
| `scale_value` | `float` | `1.1` | 임시 확대 배율 |
| `rotation_angle` | `float` | `0.01*TAU (=3.6°)` | 한 번 흔들림의 각도 |
| `n_wiggles` | `int` | `6` | 흔들림 횟수 |
| `scale_about_point` | `Point3DLike \| None` | `None` | 확대 중심; `None`이면 객체의 중심 사용 |
| `rotate_about_point` | `Point3DLike \| None` | `None` | 회전 중심; `None`이면 객체의 중심 사용 |
| `run_time` | `float` | `2` | 지속 시간 |
| `**kwargs` | … | — | `Animation` 공통 매개변수 |

> **반환**: `Wiggle` 인스턴스.

한 줄 예제:

```python
win.play(Wiggle(Tex("Wiggle").scale(3)))
```

#### 예제: Circumscribe 프레임 두 가지 / FocusOn / Wiggle을 항목별로 시연

페이지 클립은 Circumscribe (사각형) → Circumscribe (원) → FocusOn → Wiggle 순서로 각각 한 세그먼트씩 시연하며 모든 매개변수가 화면에 표시됩니다.

```python
from real_time_manim import (
    GREEN,
    GREY_B,
    PURE_YELLOW,
    PURPLE,
    SMALL_BUFF,
    TEAL,
    TAU,
    DOWN,
    UP,
    Circle,
    Dot,
    FocusOn,
    Rectangle,
    Scene,
    Text,
    VGroup,
    Wiggle,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Circumscribe,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  파일 끝의 __main__에서 사용됨


class Page_02_Circumscribe_and_Focus(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w=1280 / h=720 / hidden=True
        win.scene = self                          # 매개변수 win.scene

        title = Text("Circumscribe / FocusOn / Wiggle",
                     font_size=36, color=GREEN).to_edge(UP)   # 제목은 ASCII만 사용: 두 엔진 모두에서 폰트 폴백이 안정적으로 유지됩니다
        win.play(Write(title), run_time=1.5)

        lbl = Text("Circumscribe", font_size=46, color=GREEN).shift(DOWN * 1.6)

        # —— 1단계: Circumscribe(shape=Rectangle, fade_out=True) ——
        s1a = Text("Circumscribe(lbl, shape=Rectangle, fade_in=False,", font_size=28, color=GREY_B)
        s1b = Text("    fade_out=True, time_width=0.3, buff=SMALL_BUFF,", font_size=28, color=GREY_B)
        s1c = Text("    color=PURE_YELLOW, run_time=2.5, stroke_width=6)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig1), run_time=1.0)
        cs1 = Circumscribe(
            lbl,                                     # 매개변수 mobject ✓
            shape=Rectangle,                         # 매개변수 shape=Rectangle (인스턴스가 아닌 클래스) ✓
            fade_in=False,                           # 매개변수 fade_in=False ✓
            fade_out=True,                           # 매개변수 fade_out=True ✓ (기본값 False: 프레임이 페이드 아웃됩니다)
            time_width=0.3,                          # 매개변수 time_width=0.3 (여기서 fade_out=True: 페이드 분기는 이 매개변수를 무시합니다)
            buff=SMALL_BUFF,                         # 매개변수 buff=SMALL_BUFF ✓
            color=PURE_YELLOW,                       # 매개변수 color=PURE_YELLOW ✓
            run_time=2.5,                            # 매개변수 run_time=1.6 ✓ (페이드 모드는 두 절반으로 균등하게 나눕니다)
            stroke_width=6,                          # 매개변수 stroke_width=6 ✓ (기본값 4)
        )
        # 레이블 lbl을 수동으로 씬에 추가합니다 (Circumscribe의 .mobject는 None이며 텍스트를 포함하지 않습니다);
        # 2026-10-16 이후 프레임 _frame도 "그룹화된 하위 애니메이션 프레젠테이션"에 의해 플레이 레이어가 자동으로 씬에 가져옵니다,
        # 그래서 여기 self.add는 멱등 폴백이 됩니다; clean_up_from_scene은 완료 시 여전히 _frame을 제거합니다.
        self.add(lbl, cs1._frame)
        win.play(cs1)
        if cs1._frame in self.mobjects:
            self.remove(cs1._frame)
        win.play(FadeOut(sig1), run_time=0.9)

        # —— 2단계: Circumscribe(shape=Circle, fade_in=True) ——
        s2a = Text("Circumscribe(lbl, shape=Circle, fade_in=True,", font_size=30, color=GREY_B)
        s2b = Text("    buff=0.18, color=TEAL, stroke_width=6, run_time=2.5)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig2), run_time=0.9)
        cs2 = Circumscribe(
            lbl,                                     # 매개변수 mobject ✓
            shape=Circle,                            # 매개변수 shape=Circle ✓ (기본값 Rectangle)
            fade_in=True,                            # 매개변수 fade_in=True ✓ (기본값 False: 프레임이 페이드 인됩니다)
            buff=0.18,                               # 매개변수 buff=0.18 ✓ (기본값 SMALL_BUFF)
            color=TEAL,                              # 매개변수 color=TEAL ✓ (기본값 PURE_YELLOW)
            stroke_width=6,                          # 매개변수 stroke_width=6 ✓
            run_time=2.5,                            # 매개변수 run_time=1.6 ✓
        )
        self.add(cs2._frame)
        win.play(cs2)
        if cs2._frame in self.mobjects:
            self.remove(cs2._frame)
        win.play(FadeOut(sig2), FadeOut(lbl), run_time=0.9)

        # —— 3단계: FocusOn(focus_point, opacity, color, run_time) ——
        s3a = Text("FocusOn(dot, opacity=0.4,", font_size=32, color=GREY_B)
        s3b = Text("         color=PURPLE, run_time=2.3)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot = Dot(radius=0.1, color=PURPLE).next_to(sig3, DOWN, buff=1.2)
        win.play(FadeIn(sig3), run_time=0.9)
        self.add(dot)
        win.play(
            FocusOn(
                dot,                                   # 매개변수 focus_point (mobject 전달 → 중심 사용) ✓
                opacity=0.4,                           # 매개변수 opacity=0.4 ✓ (기본값 0.2)
                color=PURPLE,                          # 매개변수 color=PURPLE ✓ (기본값 GREY)
                run_time=2.3,                          # 매개변수 run_time=1.4 ✓ (기본값 2)
            ),
        )
        win.play(FadeOut(sig3), FadeOut(dot), run_time=0.9)

        # —— 4단계: Wiggle(mobject, scale_value, rotation_angle, n_wiggles,
        #                   scale_about_point, rotate_about_point, run_time) ——
        s4a = Text("Wiggle(wig, scale_value=1.35, rotation_angle=0.03*TAU,", font_size=28, color=GREY_B)
        s4b = Text("        n_wiggles=4, scale_about_point=None,", font_size=28, color=GREY_B)
        s4c = Text("        rotate_about_point=None, run_time=2.5)", font_size=28, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        wig = Text("Wiggle", font_size=52, color=GREEN).next_to(sig4, DOWN, buff=0.9)
        win.play(FadeIn(sig4), run_time=0.9)
        self.add(wig)
        win.play(
            Wiggle(
                wig,                                   # 매개변수 mobject ✓
                scale_value=1.35,                      # 매개변수 scale_value=1.35 ✓ (기본값 1.1)
                rotation_angle=0.03 * TAU,             # 매개변수 rotation_angle=0.03*TAU ✓ (기본값 0.01*TAU)
                n_wiggles=4,                           # 매개변수 n_wiggles=4 ✓ (기본값 6)
                scale_about_point=None,                # 매개변수 scale_about_point=None ✓ (객체 중심 사용)
                rotate_about_point=None,               # 매개변수 rotate_about_point=None ✓ (객체 중심 사용)
                run_time=2.5,                          # 매개변수 run_time=1.6 ✓ (기본값 2)
            ),
        )
        win.play(FadeOut(sig4), FadeOut(wig), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Circumscribe_and_Focus,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Circumscribe-and-Focus.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

이 코드가 하는 일: 제목을 쓰고, 초록색 "Circumscribe" 텍스트를 배치한 다음 네 개의 세그먼트를 시연합니다.

- 세그먼트 1: 노란색 사각형 프레임이 그려진 후 페이드 아웃됩니다 (`fade_out=True`), 텍스트를 둘러싸면서요.
- 세그먼트 2: 청록색 원형 프레임이 페이드 인된 후 지워집니다 (`fade_in=True` + `shape=Circle`).
- 세그먼트 3: 큰 보라색 글로우가 작은 점 위로 줄어듭니다 (`FocusOn`, `opacity=0.4`).
- 세그먼트 4: "Wiggle" 텍스트가 전체적으로 1.35배 확대되고 정상으로 돌아오기 전에 4번 흔들립니다.

`self.add(lbl, cs1._frame)`은 **레이블**을 씬에 가져오는 부분입니다 (`Circumscribe`의 `.mobject`는 `None`이며 텍스트를 포함하지 않습니다). 내부 프레임은 플레이 레이어가 자동으로 표시합니다 (코드 주석에 이유가 설명되어 있습니다).

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/02-Circumscribe-and-Focus.mp4" controls width="560"></video>

> 참고:
>
> - `shape`은 **클래스** (`Rectangle` / `Circle`)를 받으며 인스턴스가 아닙니다; **다른 클래스**를 전달하면 **CE 버전은 `ValueError`를 발생**시키지만 **RTM 자체 버전은 예외를 발생시키지 않습니다** (`Rectangle`이 아닌 모든 것은 `Circle`로 원을 그립니다. 매개변수 표 참조).
> - `Circumscribe`의 `.mobject`는 `None`이며 **둘러싸일 텍스트를 포함하지 않으므로**, 예제에서는 `self.add(lbl, ...)`로 레이블을 수동으로 씬에 추가합니다; 2026-10-16 "그룹화된 하위 애니메이션 프레젠테이션" (여기서 `_ensure_animated_present`가 `animations`의 mobject 한 계층을 순회합니다) 이후 내부 프레임 `_frame`도 자동으로 씬에 가져와지므로 `self.add(cs1._frame)`은 **멱등 폴백**이 되었습니다 — 추가하든 안 하든 모양은 같으며, `clean_up_from_scene`은 완료 시 `_frame`을 정리합니다.
> - `FocusOn`은 완료 시 자신을 제거합니다 (`remover=True`), 따라서 `FadeOut`할 필요가 없습니다.

관련: [Indicate와 Flash (Indicate, Flash, Blink)](01-Indicate와-Flash-Indicate-Flash-Blink.md), [Sweeps and Waves](01b-Sweeps-and-Waves-ShowPassingFlash-ApplyWave.md), [Grow: Grow 계열 (한 점 / 중심 / 모서리에서)](../성장/01-Grow-Grow-계열-한-점-중심-모서리에서.md)
