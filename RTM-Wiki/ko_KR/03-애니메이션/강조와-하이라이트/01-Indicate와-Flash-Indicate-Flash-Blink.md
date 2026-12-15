# Indicate와 Flash (Indicate, Flash, Blink)

시청자의 시선을 잠깐 객체로 끌어들이는 세 가지 애니메이션: 크기와 색조 강조(`Indicate`), 방사형 섬광(`Flash`), 켜짐/꺼짐 깜빡임(`Blink`).

## 매개변수

### `Indicate` 

```python
Indicate(mobject, scale_factor=1.2, color=PURE_YELLOW, rate_func=there_and_back, **kwargs)
```

**객체를 잠깐 확대하고 하이라이트 색으로 물들인 뒤 원래대로 되돌립니다** (`rate_func=there_and_back`가 "갔다가 돌아오는" 동작을 보장합니다); "여기에 주목하세요" 애니메이션 중 가장 흔히 쓰이는 것입니다. **상속**: `Indicate(Animation)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 강조할 객체 |
| `scale_factor` | `float` | `1.2` | 강조 중의 배율 |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | 강조 중의 색 (끝나면 원래 색으로 복원됩니다). RTM 자체 버전은 manim의 **`YELLOW`** (`#F7D96F`, 순수 노랑보다 크리미한 색)을 기본값으로 씁니다 — 두 버전은 기본 색이 다르므로, 일치시키려면 값을 명시적으로 전달하세요 |
| `rate_func` | `RateFunction` | `there_and_back` | 갔다가 돌아오는 진행 곡선 |
| `run_time` | `float` | `1.0` (고정) | 생성자의 `kwargs.pop('run_time')` **은 그대로 버려집니다**: `Indicate(sq, run_time=3)`은 효과가 없으며 항상 `1.0`입니다. 지속 시간을 바꾸려면 **플레이 레벨에서만** 전달할 수 있습니다 (`win.play(Indicate(...), run_time=1.4)` setattrs가 이를 덮어씁니다) |
| `**kwargs` | … | — | `Animation` 공통 매개변수 (`reverse_rate_function`, `name`, …). RTM 자체의 `Indicate` **는 `Transform` 하위 클래스가 아니므로**, `path_arc` 같은 것을 전달해도 효과가 없습니다 (`**kwargs`에 삼켜집니다) |

> **반환값**: `Indicate` 인스턴스.

한 줄 요약:

```python
win.play(Indicate(Tex("Indicate").scale(3)))
```

### `Flash`

```python
Flash(point, line_length=0.2, num_lines=12, flash_radius=0.1, line_stroke_width=3,
      color=PURE_YELLOW, time_width=1, run_time=1.0, **kwargs)
```

**짧게 번쩍이는 선들의 고리를 한 점에서 바깥으로 방사**합니다 (각 선은 하나의 `ShowPassingFlash`이며, `AnimationGroup`으로 결합됩니다). `point`는 좌표점이거나 mobject일 수 있습니다 (자동으로 중심을 취합니다). **상속**: `Flash(AnimationGroup)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `point` | `Point3DLike \| Mobject` | — (필수) | 섬광의 중심 |
| `line_length` | `float` | `0.2` | 각 선의 길이 |
| `num_lines` | `int` | `12` | 선의 개수 |
| `flash_radius` | `float` | `0.1` | 중심에서 선 시작점까지의 거리 |
| `line_stroke_width` | `int` | `3` | 선 굵기 |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | 선 색 |
| `time_width` | `float` | `1` | `ShowPassingFlash`에 전달되는 빔 폭 |
| `run_time` | `float` | `1.0` | 지속 시간 |
| `**kwargs` | … | — | `animation_config`로 저장되어 각 선의 `ShowPassingFlash`로 전달됩니다 (예: `rate_func=rush_from`) |

> **반환값**: `Flash` 인스턴스.

한 줄 요약:

```python
win.play(Flash(Dot(color=PURE_YELLOW).shift(DOWN), num_lines=30, color=RED))
```

### `Blink`

```python
Blink(mobject, time_on=0.5, time_off=0.5, blinks=1, hide_at_end=False, **kwargs)
```

객체를 **깜빡이게** 합니다: `time_on`초 동안 보였다가 / `time_off`초 동안 숨겨지는 것을 `blinks`번 반복합니다. 깜빡이는 커서를 위해 `TypeWithCursor`와 자주 결합됩니다 (참고: [01b-커서와-함께-타이핑-TypeWithCursor-UntypeWithCursor](../텍스트와-숫자/01b-커서와-함께-타이핑-TypeWithCursor-UntypeWithCursor.md)). **상속**: `Blink(Succession)` ← `AnimationGroup` ← `Animation`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 깜빡일 객체 |
| `time_on` | `float` | `0.5` | 매번 보이는 지속 시간 |
| `time_off` | `float` | `0.5` | 매번 숨겨지는 지속 시간 |
| `blinks` | `int` | `1` | 깜빡임 횟수 |
| `hide_at_end` | `bool` | `False` | `True`이면 끝에 숨겨진 상태로 유지됩니다 |
| `run_time` | `float` | `time_on`/`time_off`/`blinks`로 계산됨 | `kwargs.pop('run_time')` **은 그대로 버려집니다**: 실제 지속 시간은 항상 `blinks × (time_on + time_off)`입니다 (`hide_at_end=False`이면 `time_on`이 하나 더 추가됩니다). 생성자에 `run_time=`을 전달해도 효과가 없습니다 |
| `**kwargs` | … | — | 내부 `Succession`으로 전달됩니다 (`run_time` 제외, 위 행 참고) |

> **반환값**: `Blink` 인스턴스.

한 줄 요약:

```python
win.play(Blink(Text("Blinking").scale(1.5), blinks=3))
```

#### 예제: Indicate / Flash / Blink 항목별 시연

페이지 클립은 Indicate → Flash → Blink 순서로, 각각 한 세그먼트씩, 모든 매개변수가 화면에 표시된 채 시연합니다.

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    Dot,
    Flash,
    Scene,
    Square,
    Text,
    VGroup,
    rush_from,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    Indicate,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  파일 끝의 __main__에서 사용됨


class Page_01_Indicate_and_Flash(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w=1280 / h=720 / hidden=True
        win.scene = self                          # 매개변수 win.scene

        title = Text("Indicate / Flash / Blink",
                     font_size=38, color=GREEN).to_edge(UP)   # 제목은 ASCII만 사용: 두 엔진 모두에서 폰트 폴백이 안정적으로 유지됩니다
        win.play(Write(title), run_time=1.5)

        # —— 1단계: Indicate(mobject, scale_factor, color, rate_func, **kwargs) ——
        s1a = Text("Indicate(sq, scale_factor=1.6,", font_size=32, color=GREY_B)
        s1b = Text("          color=RED, rate_func=there_and_back)", font_size=32, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.5).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            Indicate(
                sq,                                      # 매개변수 mobject ✓
                scale_factor=1.6,                        # 매개변수 scale_factor=1.6 ✓ (기본값 1.2)
                color=RED,                               # 매개변수 color=RED ✓ (기본값 PURE_YELLOW)
                rate_func=there_and_back,                # 매개변수 rate_func ✓ (명시적: 갔다가 돌아옴)
            ),
            run_time=2.3,                                # 매개변수 **kwargs(run_time): 플레이 레벨에서 덮어씀 ✓
        )
        win.play(FadeOut(sig1), FadeOut(sq), run_time=1.0)

        # —— 2단계: Flash(point, line_length, num_lines, flash_radius,
        #                   line_stroke_width, color, time_width, run_time, **kwargs) ——
        s2a = Text("Flash(dot, line_length=0.3, num_lines=30,", font_size=30, color=GREY_B)
        s2b = Text("        flash_radius=0.18, line_stroke_width=5,", font_size=30, color=GREY_B)
        s2c = Text("        color=RED, time_width=1.5, rate_func=rush_from)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=DARK_GRAY).next_to(sig2, DOWN, buff=1.0)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            Flash(
                dot,                                     # 매개변수 point (mobject 전달 → 중심 자동 사용) ✓
                line_length=0.3,                         # 매개변수 line_length=0.3 ✓ (기본값 0.2)
                num_lines=30,                            # 매개변수 num_lines=30 ✓ (기본값 12)
                flash_radius=0.18,                       # 매개변수 flash_radius=0.18 ✓ (기본값 0.1)
                line_stroke_width=5,                     # 매개변수 line_stroke_width=5 ✓ (기본값 3)
                color=RED,                               # 매개변수 color=RED ✓ (기본값 PURE_YELLOW)
                time_width=1.5,                          # 매개변수 time_width=1.5 ✓ (기본값 1)
                run_time=2.0,                            # 매개변수 run_time=1.2 ✓ (기본값 1.0)
                rate_func=rush_from,                     # 매개변수 **kwargs → 각 선의 ShowPassingFlash로 전달 ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig2), FadeOut(dot), run_time=1.0)

        # —— 3단계: Blink(mobject, time_on, time_off, blinks, hide_at_end, **kwargs) ——
        s3a = Text("Blink(txt, time_on=0.35, time_off=0.25,", font_size=32, color=GREY_B)
        s3b = Text("        blinks=3, hide_at_end=True)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        txt = Text("Blinking", font_size=48, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(txt)                                  # Blink는 객체를 도입하지 않습니다: 먼저 씬에 추가하지 않으면 깜빡일 수 없습니다
        win.play(
            Blink(
                txt,                                     # 매개변수 mobject ✓
                time_on=0.35,                            # 매개변수 time_on=0.35 ✓ (기본값 0.5)
                time_off=0.25,                           # 매개변수 time_off=0.25 ✓ (기본값 0.5)
                blinks=3,                                # 매개변수 blinks=3 ✓ (기본값 1)
                hide_at_end=True,                        # 매개변수 hide_at_end=True ✓ (기본값 False: 끝나면 숨겨진 상태 유지)
            ),
        )
        win.play(FadeOut(sig3), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Indicate_and_Flash,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Indicate-and-Flash.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

이 코드가 하는 일: RTM 창을 열고, 씬을 바인딩하고, 먼저 제목을 써 내려간 뒤, 세 개의 세그먼트를 시연합니다.

- 세그먼트 1: 매개변수 캡션과 파란 사각형이 페이드인된 후, `Indicate`가 사각형을 1.6배로 확대하고 빨간색으로 물들인 다음 원래대로 되돌립니다.
- 세그먼트 2: 어두운 회색 점에서, 그 중심으로부터 `Flash`가 30개의 짧은 선을 방사합니다 (`rate_func=rush_from`이 광선을 바깥으로 쏘아내게 합니다).
- 세그먼트 3: 녹색 텍스트 "Blinking"이 먼저 `self.add`로 씬에 추가된 후, `time_on=0.35` / `time_off=0.25`로 3번 깜빡입니다. `hide_at_end=True`가 끝난 뒤 숨겨진 상태로 유지합니다.

각 세그먼트는 끝나면 캡션과 객체를 페이드아웃합니다. 마지막에 제목이 제거되고 창이 닫힙니다.

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01-Indicate-and-Flash.mp4" controls width="560"></video>

> 참고:
>
> - `Blink` **는 객체를 씬에 도입하지 않습니다** — `self.add(txt)`를 먼저 잊으면 깜빡이는 것이 없는 검은 화면만 보게 됩니다 (예제는 바로 그 줄 덕분에 살아 있습니다).
> - `Indicate`의 `rate_func`에는 `there_and_back` 같은 **왕복** 곡선을 남겨두세요: "돌아오는" 절반이 바로 그 곡선의 역할입니다. 단방향 곡선으로 바꾸면 객체가 확대·색조된 상태에서 멈춰 버립니다.
> - `Flash`의 `**kwargs`는 각 선의 `ShowPassingFlash`로 그대로 전달됩니다. 광선의 리듬을 바꾸려면 `rate_func`을 `Flash(...)` 안에 넣으세요.
> - `Blink`는 기본적으로 `hide_at_end=False`이므로 깜빡인 후에도 객체가 그대로 있습니다. "끝나면 사라지게" 하려면 `True`를 전달하세요.

관련: [Circumscribe와 Focus (Circumscribe, FocusOn, Wiggle)](02-Circumscribe와-Focus-Circumscribe-FocusOn-Wiggle.md), [Sweeps and Waves](01b-Sweeps-and-Waves-ShowPassingFlash-ApplyWave.md), [Grow: Grow 계열 (한 점 / 중심 / 모서리에서)](../성장/01-Grow-Grow-계열-한-점-중심-모서리에서.md)
