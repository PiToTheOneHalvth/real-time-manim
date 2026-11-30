# 색상 (2): 보간 및 모듈 수준 도구

[색상](01-Colors.md)에서 이어집니다: `ManimColor`를 위한 두 색상 보간, 채널별 메서드 빠른 표, 보간 / 평균 / 무작위 색상 선택과 색상↔부동소수 변환 함수 묶음까지 모두 `from manim import ...`로 사용할 수 있습니다. 이 페이지의 두 예제는 모두 RTM에서 렌더링되었습니다(무작위 색상 예제는 고정 시드를 사용하므로 두 엔진이 같은 색을 그립니다).

## 매개변수

### `ManimColor.interpolate`

```python
ManimColor.interpolate(other: Self, alpha: float) -> Self
```

RGBA 공간에서 선형 보간: `alpha=0`은 자기 자신, `alpha=1`은 `other`이며, 그라디언트, 값 기반 색상 지정, 애니메이션 색상 전환이 모두 이를 사용합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `other` | `ManimColor` | 필수 | 대상 색상; 파싱 가능한 모든 색상 사용 가능 |
| `alpha` | `float` | 필수 | 보간 위치 0-1; 0 = 자신, 1 = 대상, 그 사이는 선형 |

> **반환값**: 새로운 `ManimColor` (원본은 변경되지 않음).

#### 예제: 9단계 `RED → BLUE` 보간 띠

`alpha`를 0부터 1까지 9단계로 균등 분할하여 블록을 하나씩 켭니다. 가운데 블록은 모듈 수준의 `interpolate_color(...)` 형태로 바꿔서 — 색상이 `interpolate`와 비트 단위로 동일함을 보여줍니다.

```python
from real_time_manim import Scene, Square, Text, VGroup, ManimColor, interpolate_color, \
    RED, BLUE, YELLOW, WHITE, GREY_B, UP, DOWN, RIGHT, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorInterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("01b-interpolate", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        cols = [RED.interpolate(BLUE, i / 8) for i in range(9)]   # alpha를 0부터 1까지 9단계로 균등 분할
        sq = VGroup(*[Square(side_length=0.85, stroke_width=1).set_fill(c, 1) for c in cols])   # 9개 색상 블록
        sq.arrange(RIGHT, buff=0.12).move_to(UP * 0.55)   # 왼쪽에서 오른쪽으로 보간 띠 배치
        sq[4].set_fill(interpolate_color(RED, BLUE, 0.5), 1)   # 가운데 블록을 함수 형태로 교체; 색상은 interpolate와 비트 단위로 동일
        lab = Text("RED.interpolate(BLUE, i / 8)", font_size=18, color=GREY_B)
        lab.next_to(sq, UP, buff=0.3)   # 띠 위에 호출 라벨
        l0 = Text("alpha=0  RED", font_size=16, color=GREY_B).next_to(sq[0], DOWN, buff=0.22)   # 왼쪽 끝 = 자기 자신
        l1 = Text("alpha=1  BLUE", font_size=16, color=GREY_B).next_to(sq[-1], DOWN, buff=0.22)   # 오른쪽 끝 = 대상 색상
        lm = Text("interpolate_color(RED, BLUE, 0.5)", font_size=16, color=WHITE)
        lm.next_to(sq[4], DOWN, buff=0.55)   # 가운데 블록 = 함수 형태와 동일한 결과
        self.add(lab, l0, l1, lm)   # 라벨을 먼저 씬에 추가 (블록은 나중에 하나씩 페이드 인)
        for m in sq:   # alpha 증가 순서로 블록을 하나씩 페이드 인하여 색상 변화 시각화
            win.play(FadeIn(m), run_time=0.12)
        win.play(FadeIn(lab), FadeIn(l0), FadeIn(l1), FadeIn(lm), run_time=0.5)   # 세 라벨 페이드 인
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 9개 블록이 `alpha = 0, 1/8, …, 1`에 따라 빨간색에서 파란색으로 하나씩 켜집니다. 가운데 블록은 의도적으로 `interpolate_color(RED, BLUE, 0.5)`로 다시 작성했으며, 색상 차이가 보이지 않아 두 형태가 동일한 결과를 준다는 것을 증명합니다. 왼쪽 끝은 `alpha=0`(원본), 오른쪽 끝은 `alpha=1`(대상)로 라벨이 붙어 보간이 한 칸씩 진행되는 모습을 보여줍니다.

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-interpolate.mp4" controls width="560"></video>

> 참고: `interpolate`는 **RGBA** 공간에서 보간합니다 — 두 끝의 불투명도가 다르면 중간 `alpha`도 선형적으로 변합니다. 색상만 바꾸고 불투명도는 바꾸지 않으려면 `opacity(...)`와 함께 사용하세요.

### 자주 쓰는 `ManimColor` 메서드 (빠른 표)

연산자 `+ - * / // % **`, `~color`, `int()`, `color[i]`, `==`(인덱싱 및 비교)를 지원합니다. 아래 두 예제에서 다루는 항목은 "다룸"으로 표시됩니다.

| 시그니처 | 빈도 | 의미 |
| --- | --- | --- |
| `to_rgb() -> FloatRGB` | 🟡 | 0-1 사이 부동소수 3개 |
| `to_int_rgb() -> IntRGB` | ⚪ | 0-255 사이 정수 3개 |
| `to_rgba() -> FloatRGBA` | 🟡 | 0-1 사이 부동소수 4개 (알파 포함) |
| `to_int_rgba() -> IntRGBA` | ⚪ | 0-255 사이 정수 4개 |
| `to_rgba_with_alpha(alpha) -> FloatRGBA` | ⚪ | 다른 알파를 가진 RGBA 배열 |
| `to_int_rgba_with_alpha(alpha) -> IntRGBA` | ⚪ | 동일, 정수 형태 |
| `to_integer() -> int` | ⚪ | `0xRRGGBB` 정수 (알파 제외) |
| `to_hsv() -> FloatHSV` | 🟡 | `[h, s, v]`, 각 0-1 |
| `to_hsl() -> FloatHSL` | ⚪ | `[h, l, s]`, 각 0-1 |
| `invert(with_alpha=False) -> Self` | 🟡 | 채널별 선형 반전 (새 객체 반환) — **예제 2에서 보임** |
| `opacity(opacity) -> Self` | 🟡 | 알파만 교체하고 색상은 유지 — **예제 2에서 보임** |
| `contrasting(threshold=0.5, light=None, dark=None) -> Self` | 🟡 | 휘도에 따라 쌍 중 더 읽기 쉬운 색 반환 (기본값은 흰색/검은색) — 어두운 배경에는 흰색 텍스트, 밝은 배경에는 검은색 텍스트 — **예제 2에서 보임** |
| `into(class_type) -> Self` | ⚪ | 다른 색상 공간 클래스(예: `HSV`)로 변환, 내부 값은 불변 |
| `gradient(colors, length)` | ⚪ | **`NotImplementedError` 발생** — 대신 모듈 수준 `color_gradient` 사용 |
| `ManimColorDType` | ⚪ | 내부 부동소수 dtype, numpy 수준 작업 전용 |

### `interpolate_color` / `average_color` / `random_color` / `random_bright_color`

```python
interpolate_color(color1: ManimColorT, color2: ManimColorT, alpha: float) -> ManimColorT
average_color(*colors: ParsableManimColor) -> ManimColor
random_color() -> ManimColor
random_bright_color() -> ManimColor
```

색상 선택 함수들은 각자 역할이 있습니다:

- `interpolate_color(c1, c2, alpha)`는 `c1.interpolate(c2, alpha)`의 함수 형태로, `lambda`에 편리합니다.
- `average_color(*colors)`는 채널별 평균으로 중간 색상을 만듭니다(**알파 무시**; 결과 불투명도 1.0).
- `random_color()`는 전체 Manim 팔레트에서 무작위로 하나의 색상을 선택합니다.
- `random_bright_color()`는 무작위 색상을 `WHITE`와 절반 혼합한 것입니다(**비용이 큼** — 루프 안에서 대량으로 호출하지 마세요).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `color1` / `color2` | `ManimColor` | 필수 | 보간의 두 끝; 파싱 가능한 모든 색상 사용 가능 |
| `alpha` | `float` | 필수 | `0` = color1, `1` = color2 |
| `*colors` | `ParsableManimColor` | 필수 | 평균 낼 색상들 (≥1) |

> **반환값**: `ManimColor`.

#### 예제: 색상 선택 함수와 인스턴스 메서드 세 가지 함께

세 줄로, 각 줄이 하나의 그룹을 시연합니다:

- 첫 번째 줄은 세 가지 색상 선택 함수(평균 / 무작위 / 밝은 무작위, 무작위 부분은 `random.seed(7)`로 고정);
- 두 번째 줄은 `invert()` / `opacity(0.35)`;
- 세 번째 줄은 `contrasting()`이 어두운 패널과 밝은 패널에서 자동으로 고른 텍스트 색상입니다.

```python
import random

from real_time_manim import Scene, Square, Rectangle, Text, VGroup, ManimColor, \
    average_color, random_color, random_bright_color, RED, BLUE, YELLOW, \
    WHITE, GREY_B, UP, DOWN, LEFT, RIGHT, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorHelpersDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("01b-ColorHelpers", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        random.seed(7)   # 무작위 시드 고정 (어느 엔진에서든) 실행마다 같은 색상
        # —— 첫 번째 줄: 세 가지 색상 선택 함수 ——
        gen = [average_color(RED, BLUE), random_color(), random_bright_color()]   # 평균 / 무작위 / 밝은 무작위
        glab = ["average_color(RED, BLUE)", "random_color()", "random_bright_color()"]
        gsw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in gen])
        gsw.arrange(RIGHT, buff=1.2).move_to(UP * 1.7)   # 라벨을 위한 간격으로 세 블록 일렬 배치
        gt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(glab, gsw)])   # 각 블록 아래 함수 이름
        gh = VGroup(*[Text(c.to_hex(), font_size=15, color=WHITE).next_to(m, UP, buff=0.18)
                      for c, m in zip(gen, gsw)])   # 각 블록 위 16진수 결과
        # —— 두 번째 줄: 세 가지 인스턴스 메서드 ——
        src = ManimColor("RED")
        meth = [src, src.invert(), src.opacity(0.35)]   # 원본 / 채널별 반전 / 알파만 교체
        mlab = ["'RED'", "invert()", "opacity(0.35)"]
        msw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in meth])
        msw.arrange(RIGHT, buff=1.2).move_to(DOWN * 0.35)   # 세 블록 일렬 배치
        mt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(mlab, msw)])   # 각 블록 아래 메서드 이름
        # —— 세 번째 줄: contrasting이 읽기 좋은 텍스트 색상 선택 ——
        dark = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#333333", 1)
        dark.set_stroke(GREY_B, 1).move_to(LEFT * 2.1 + DOWN * 2.5)   # 어두운 배경 패널
        dtx = Text("dark bg -> white text", font_size=20,
                   color=ManimColor("#333333").contrasting()).move_to(dark)   # 어두운 패널에 흰색 텍스트 선택
        lite = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#DDDDDD", 1)
        lite.set_stroke(GREY_B, 1).move_to(RIGHT * 2.1 + DOWN * 2.5)   # 밝은 배경 패널
        ltx = Text("light bg -> black text", font_size=20,
                   color=ManimColor("#DDDDDD").contrasting()).move_to(lite)   # 밝은 패널에 검은색 텍스트 선택
        self.add(gt, gh, mt)   # 라벨 먼저 추가
        win.play(FadeIn(gsw), FadeIn(gt), FadeIn(gh), run_time=0.6)   # 첫 줄 블록과 라벨
        win.play(FadeIn(msw), FadeIn(mt), run_time=0.6)   # 두 번째 줄 블록과 라벨
        win.play(FadeIn(VGroup(dark, dtx, lite, ltx)), run_time=0.6)   # 세 번째 줄 대비 패널
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 세 줄로 각 그룹을 시연합니다.

- 첫 번째 줄의 세 블록은 "빨강-파랑 평균"(분홍빛 보라색), `random_color()`가 뽑은 색, `random_bright_color()`가 흰색과 절반 섞어 만든 옅은 색입니다. 각 블록 위에는 `to_hex()` 값이 표시됩니다.
- 두 번째 줄은 순수한 빨강에서 시작합니다: `invert()`는 청록색 보색을, `opacity(0.35)`는 반투명 빨강(검은 배경에서는 어두운 빨강)을 만듭니다.
- 세 번째 줄의 두 패널은 어둡고 밝으며, `contrasting()`이 각각 흰색과 검은색 텍스트를 선택합니다 — "어두운 배경에는 흰색 텍스트, 밝은 배경에는 검은색 텍스트"라는 한 줄 해결책입니다.

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-helpers.mp4" controls width="560"></video>

> 참고:
>
> - `random_color()` / `random_bright_color()`는 파이썬의 전역 난수 상태를 사용하므로 **실행할 때마다 색이 달라집니다** — 예제 시작의 `random.seed(7)`는 두 엔진과 모든 렌더에서 같은 색을 그리기 위한 것입니다. 실제 프로젝트에서는 시드를 직접 제어해야 합니다.
> - `random_bright_color()`는 공식적으로 "비용이 큼"으로 표시되어 있습니다 — 큰 루프 안에 넣지 마세요.

### 기타 색상 모듈 도구

| 시그니처 | 의미 |
| --- | --- |
| `color_to_rgb(color) -> FloatRGB` | 파싱 가능한 모든 색상 → 0-1 부동소수 3개 |
| `color_to_rgba(color, alpha=1.0) -> FloatRGBA` | → 0-1 부동소수 4개 |
| `color_to_int_rgb(color) -> IntRGB` | → 0-255 정수 3개 |
| `color_to_int_rgba(color, alpha=1.0) -> IntRGBA` | → 0-255 정수 4개 |
| `rgb_to_color(rgb) -> ManimColor` | 3-배열 → 색상 |
| `rgba_to_color(rgba) -> ManimColor` | 4-배열 → 색상 |
| `rgb_to_hex(rgb) -> str` | 3-배열 → `"#RRGGBB"` |
| `hex_to_rgb(hex_code) -> FloatRGB` | `"#RRGGBB"` → 부동소수 3개 |
| `invert_color(color) -> ManimColor` | `color.invert()`의 함수 형태 |
| `get_shaded_rgb(rgb, point, unit_normal_vect, light_source) -> FloatRGB` | 표면 방향과 광원에 따른 음영 (커스텀 3D 음영) |
| `HSV` | `HSV([h, s, v], alpha=1.0)` 읽기/쓰기 속성 `hue/saturation/value` (별칭 `h/s/v`); `RGBA`는 `ManimColor` 별칭 |
| `RandomColorGenerator(seed=None, sample_colors=None)` + `.next() -> ManimColor` | 시드 가능한 색상 생성기; `sample_colors`는 후보 팔레트 제한 |

시연하지 않음: `to_rgb` / `to_int_rgb` / `to_rgba` / `to_int_rgba` / `to_rgba_with_alpha` / `to_integer` / `to_hsv` / `to_hsl` / `into` — 모두 값을 읽거나 표현을 바꾸는 것으로 숫자를 반환하며 시각적 결과가 없습니다.

`ManimColor.gradient` — 항상 `NotImplementedError` 발생; 대신 `color_gradient` 사용하세요.

`color_to_*` / `rgb_to_*` / `hex_to_rgb` / `invert_color` / `get_shaded_rgb` / `HSV` / `RGBA` / `RandomColorGenerator` — 이미 예제에서 보인 해당 메서드들과 비트 단위로 동일합니다(`RandomColorGenerator(seed=...)`는 제어 가능한 `random_color()`일 뿐), 따라서 별도 클립에 새로운 정보가 없습니다.

---

관련: [색상](01-Colors.md) | [속도 함수](02-Rate-Functions.md)