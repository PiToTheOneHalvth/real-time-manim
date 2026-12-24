# 색상 (1): ManimColor 객체와 색상 변환

`ManimColor`는 Manim의 통합 색상 객체입니다. 거의 모든 `color=` / `fill_color=` 매개변수가 이 객체를 직접 받습니다. 색상 표기 방식이 상당히 관대해서, 색상 이름 문자열, 16진수, 정수, 튜플 모두 동작합니다.

`utils/color/core.py`에 정의되어 있으며 `from manim import ...`로 모두 사용할 수 있습니다. 직접 색상을 작성할 때는 미리 정의된 상수(`RED`, `BLUE_C`, …)를 우선 사용하고, 계산이나 그라데이션, 프로그래밍적 생성이 필요할 때만 직접 작업하세요.

이 페이지의 세 예제는 모두 RTM으로 렌더링되었습니다(렌더링 시간에는 전용 색상 모듈이 없으며, 색상은 일반 렌더링 과정을 통해 벡터 지오메트리와 함께 전달됩니다).

## 매개변수

### `ManimColor(value, alpha)`

```python
ManimColor(value: ParsableManimColor | None, alpha: float = 1.0)
```

내부적으로는 4개의 0-1 실수 `[r, g, b, a]`입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `value` | `ParsableManimColor \| None` | 필수 (`None` = 순수 검정) | 아래 표에 정리된 값을 전달할 수 있습니다: `ManimColor` 자체, 미리 정의된 색상 이름 문자열, 16진수 문자열, 정수, 정수/실수 튜플 등 |
| `alpha` | `float` | `1.0` | 불투명도 0-1; `value`가 이미 8자리 16진수나 4-튜플을 포함하면 alpha가 포함됩니다 — **`alpha`를 다시 전달하면 그것이 우선합니다** |

> **반환값**: `ManimColor` 인스턴스.

**지원되는 `value` 형태 (`ParsableManimColor`)**:

| 형태 | 예시 | 설명 |
| --- | --- | --- |
| `ManimColor` | `ManimColor(RED)` | 내부 값을 직접 재사용합니다 |
| 미리 정의된 색상 이름 문자열 | `"RED"`, `"blue_e"` | 대소문자 구분 없음; 알 수 없는 이름은 `ValueError`를 발생시킵니다 |
| 16진수 문자열 | `"#FF8800"`, `"0xFF8800"`, `"#F80"`, `"#FF880080"` | 3/4자리 형태는 자동 확장됩니다. 8자리 중 마지막 두 자리는 alpha입니다 |
| 정수 | `0xFF8800`, `16744448` | `0xRRGGBB`로 해석됩니다 |
| 정수 튜플/배열 | `(255, 0, 0)`, `np.array([255,0,0])` | 0-255 범위로 해석됩니다 |
| 실수 튜플/배열 | `(1.0, 0.0, 0.0)`, `(1.0, 0.0, 0.0, 0.5)` | 0-1 범위로 해석됩니다. 4-튜플은 alpha를 포함합니다 |
| `get_hex()`를 가진 객체 | — | 호출 후 16진수로 파싱합니다 |

**생성을 위한 정적/클래스 메서드**:

| 시그니처 | 의미 |
| --- | --- |
| `ManimColor.parse(color, alpha=1.0) -> ManimColor \| list[ManimColor]` | 색상 하나 → `ManimColor` 하나; 시퀀스 → `list` (**튜플은 시퀀스로 취급되어** 요소별로 파싱됩니다) |
| `ManimColor.from_rgb(rgb, alpha=1.0)` | 3요소 RGB로부터 생성 (정수/실수 자동 감지) |
| `ManimColor.from_rgba(rgba)` | 4요소 RGBA로부터 생성 |
| `ManimColor.from_hex(hex_str, alpha=1.0)` | `"#XXXXXX"`로부터 생성 |
| `ManimColor.from_hsv(hsv, alpha=1.0)` | `[h, s, v]` (각 0-1)로부터 생성; RTM 테스트 결과: **튜플을 전달하세요** — `list`는 정수 RGB 배열로 잘못 파싱되어 잘못된 색상이 나옵니다 |
| `ManimColor.from_hsl(hsl, alpha=1.0)` | `[h, l, s]` (각 0-1)로부터 생성 |

#### 예제: 다섯 가지 `value` 형태와 `to_hex`

한 줄에 다섯 개의 블록이 있으며, 각각 다른 `value` 형태로 생성되었습니다. 각 블록 위에는 소스 형태가, 아래에는 `to_hex()` 출력이 표시됩니다. 마지막 블록은 `alpha` 매개변수의 반투명 효과도 보여줍니다.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorParseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("01-ManimColor", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        vals = [ManimColor("#FF8800"), ManimColor((255, 0, 0)), ManimColor(0x00FF00),   # 16진수 문자열 / 0-255 정수 튜플 / 정수
                ManimColor("RED"), ManimColor("BLUE", alpha=0.4)]   # 미리 정의된 색상 이름 / 색상 이름 + "alpha" 매개변수
        labs = ["'#FF8800'", "(255, 0, 0)", "0x00FF00", "'RED'", "alpha=0.4"]   # 소스에서 각 색상이 쓰인 방식
        sw = VGroup(*[Square(side_length=1.0, stroke_width=2).set_fill(c, 1) for c in vals])   # 다섯 개 색상 블록, 0.9 불투명도로 채움
        sw.arrange(RIGHT, buff=0.5).move_to(UP * 0.55)   # 왼쪽에서 오른쪽으로 한 줄 배치
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.18)
                       for s, m in zip(labs, sw)])   # 각 블록 위: value가 쓰인 방식
        hx = VGroup(*[Text(c.to_hex(), font_size=16, color=WHITE).next_to(m, DOWN, buff=0.18)
                      for c, m in zip(vals, sw)])   # 각 블록 아래: to_hex() 결과
        hint = Text("to_hex() -> '#RRGGBB'", font_size=22, color=YELLOW).to_edge(DOWN)   # 아래 행이 to_hex에서 나온다는 안내
        self.add(sw, src, hx, hint)   # 블록, 두 라벨 행, 안내를 씬에 추가
        win.play(FadeIn(sw), run_time=1.2)   # 블록 전체 행 페이드 인
        win.play(FadeIn(src), FadeIn(hx), run_time=1.2)   # 소스 형태와 16진수 결과 행 페이드 인
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 다섯 개의 블록이 16진수 문자열, `0-255` 정수 튜플, 정수, 색상 이름 문자열, 색상 이름 + `alpha=0.4`로 생성되어 한 줄로 배치됩니다.

위 행은 각 블록이 소스에서 어떻게 쓰였는지, 아래 행은 `to_hex()`가 출력한 `#RRGGBB`입니다 — 같은 색상의 두 표현이 나란히 정렬됩니다.

마지막 블록은 `alpha=0.4` 때문에 검은 배경에서 눈에 띄게 어둡습니다 — 불투명도가 적용되었음을 보여줍니다.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-parse.mp4" controls width="560"></video>

> 참고:
>
> - `alpha` 매개변수는 `value` 내부의 alpha와 충돌합니다: `ManimColor("#FF880080")`에서 `80`이 이미 alpha이므로 `alpha=0.9`를 쓰면 그것이 덮어씁니다.
> - 색상 이름은 대소문자를 구분하지 않습니다 (`"RED"`, `"blue_e"` 모두 동작). 잘못된 이름은 곧바로 `ValueError`를 발생시킵니다.

### `ManimColor.to_hex(with_alpha)`

```python
ManimColor.to_hex(with_alpha: bool = False) -> str
```

대문자 `"#RRGGBB"`를 출력합니다. 출력/설정 파일 작성/로깅 시 가장 흔히 쓰는 변환입니다. **반환값**은 `str`입니다. 시각적 효과는 이전 예제에 포함되어 있습니다 — 각 블록 아래 행이 그 출력입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `with_alpha` | `bool` | `False` | `False`면 6자리 `#RRGGBB`를, `True`면 8자리 `#RRGGBBAA`를 출력합니다 |

### `ManimColor.darker` / `ManimColor.lighter`

```python
ManimColor.darker(blend: float = 0.2) -> Self
ManimColor.lighter(blend: float = 0.2) -> Self
```

`darker`는 더 깊은 색을 위해 `BLACK` 쪽으로 보간하고, `lighter`는 더 밝은 색을 위해 `WHITE` 쪽으로 보간합니다(완전히 대칭적인 사용법). **새 객체를 반환하며 원본은 변경하지 않고**, 불투명도는 유지됩니다. 하나의 색조 안에서 음영을 만들 때 가장 쉬운 방법입니다(헤더/셀/그림자).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `blend` | `float` | `0.2` | `darker`: 0 = 변화 없음, 1 = 순수 검정; `lighter`: 0 = 변화 없음, 1 = 순수 흰색. 0-1 사이의 어떤 실수도 동작합니다 |

> **반환값**: 새로운 `ManimColor` (원본은 변경되지 않음).

#### 예제: 하나의 색조 안에서의 음영

`RED`에서 시작하여 밝은 쪽으로 두 단계, 어두운 쪽으로 두 단계, 원본을 가운데에 두면 — 흰색으로 / 검정으로 향하는 그라데이션이 한눈에 보입니다.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorDepthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("01-darker-lighter", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        base = ManimColor("RED")   # 기본 색상: 미리 정의된 이름 "RED"
        cols = [base.lighter(0.6), base.lighter(0.3), base,   # 흰색 쪽으로 두 단계 + 원본
                base.darker(0.3), base.darker(0.6)]   # 검정 쪽으로 두 단계
        labs = ["lighter(0.6)", "lighter(0.3)", "'RED'", "darker(0.3)", "darker(0.6)"]   # 각 블록의 출처
        sw = VGroup(*[Square(side_length=1.1, stroke_width=2).set_fill(c, 1) for c in cols])   # 다섯 개 색상 블록
        sw.arrange(RIGHT, buff=0.45).move_to(UP * 0.55)   # 왼쪽에서 오른쪽으로 한 줄 배치
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.2)
                       for s, m in zip(labs, sw)])   # 각 블록 위에 blend 호출 라벨 표시
        note = Text("new object, original unchanged", font_size=20, color=YELLOW).to_edge(DOWN)   # "새 객체 반환" 강조
        self.add(sw, src, note)   # 블록, 라벨, 안내를 씬에 추가
        win.play(FadeIn(sw), run_time=1.2)   # 블록 전체 행 페이드 인
        win.play(FadeIn(src), FadeIn(note), run_time=1.2)   # 라벨과 안내 페이드 인
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `ManimColor("RED")`를 기준으로 왼쪽 두 블록은 `lighter(0.6)` / `lighter(0.3)` (더 왼쪽일수록 연분홍에 가까움), 가운데는 원본 자신, 오른쪽 두 블록은 `darker(0.3)` / `darker(0.6)` (더 오른쪽일수록 진한 빨강에 가까움)입니다. 가운데 블록은 순수한 빨강으로 유지되어, 이 메서드들이 **새 객체를 반환**하며 `base` 자체는 절대 수정하지 않음을 보여줍니다.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-depth.mp4" controls width="560"></video>

> 참고:
>
> - `blend`가 1 초과 또는 0 미만이어도 오류가 발생하지 않지만, 0/1 끝점 효과로 잘립니다.
> - `darker` / `lighter`는 색상만 변경하고 불투명도는 건드리지 않습니다: alpha가 있는 색상도 불투명도는 그대로 두고 음영만 바뀝니다.

### `color_gradient(reference_colors, length_of_output)`

```python
color_gradient(reference_colors: Iterable[ParsableManimColor], length_of_output: int) -> list[ManimColor]
```

참조 색상 목록을 `length_of_output`개의 색상으로 균일하게 확장합니다(인접한 기준점 사이 선형 보간). 히트 바, 색상 스케일, `VGroup`을 하나씩 색칠할 때 사용하세요. **반환값**은 `list[ManimColor]`입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `reference_colors` | `Iterable[ParsableManimColor]` | 필수 | 참조 색상 (≥1개; 하나만 주면 출력을 채우기 위해 복제됩니다); 파싱 가능한 색상이면 모두 동작합니다 |
| `length_of_output` | `int` | 필수 | 출력 색상 수 (`0`이면 빈 리스트 반환); 음이 아닌 정수라면 모두 동작합니다 |

#### 예제: 같은 참조 색상, 두 가지 `length_of_output`

세 참조 색상 `RED → YELLOW → BLUE`를 6개와 14개 색상의 두 램프로 확장합니다. 개수만 다릅니다.

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorGradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("01-color_gradient", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        ramp6 = color_gradient([RED, YELLOW, BLUE], 6)   # 세 참조 색상을 6개로 확장
        sq6 = VGroup(*[Square(side_length=0.7, stroke_width=1).set_fill(c, 1) for c in ramp6])   # 6개의 큰 색상 블록
        sq6.arrange(RIGHT, buff=0.08).move_to(UP * 1.0)   # 두꺼운 램프로 배치
        lab6 = Text("color_gradient([RED, YELLOW, BLUE], 6)", font_size=17, color=GREY_B)
        lab6.next_to(sq6, UP, buff=0.25)   # 두꺼운 램프 위에 호출 라벨 표시

        ramp14 = color_gradient([RED, YELLOW, BLUE], 14)   # 같은 참조 색상을 14개로 확장
        sq14 = VGroup(*[Square(side_length=0.45, stroke_width=1).set_fill(c, 1) for c in ramp14])   # 14개의 작은 색상 블록
        sq14.arrange(RIGHT, buff=0.05).move_to(DOWN * 0.7)   # 얇은 램프로 배치
        lab14 = Text("color_gradient([RED, YELLOW, BLUE], 14)", font_size=17, color=GREY_B)
        lab14.next_to(sq14, UP, buff=0.22)   # 얇은 램프 위에 호출 라벨 표시
        note = Text("same reference colors, different length_of_output", font_size=19,
                    color=YELLOW).to_edge(DOWN)   # 두 행은 개수만 다름
        win.play(FadeIn(sq6), FadeIn(lab6), run_time=1.2)   #coarse bar first
        win.play(FadeIn(sq14), FadeIn(lab14), FadeIn(note), run_time=1.2)   #fine bar and note next
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 같은 참조 색상 `[RED, YELLOW, BLUE]`가 `color_gradient`를 두 번 거칩니다 — 위쪽은 6칸 행, 아래쪽은 14칸 행이며, 둘 다 빨강에서 노랑을 거쳐 파랑으로 이어집니다. 참조 색상은 바뀌지 않고 `length_of_output`만 달라지므로, 유일하게 변하는 것은 샘플링 밀도입니다: 칸이 많을수록 색 단계가 더 세밀해지므로, 히트 바라면 원하는 부드러움만큼 큰 숫자를 고르세요.

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-gradient.mp4" controls width="560"></video>

> 참고: `color_gradient`는 **모듈 수준 함수**입니다 (`from manim import color_gradient`). 같은 이름의 메서드인 `ManimColor.gradient(...)`는 곧바로 `NotImplementedError`를 발생시킵니다 — 혼동하지 마세요.

시연되지 않음: `ManimColor.parse` / `from_rgb` / `from_rgba` / `from_hex` / `from_hsv` / `from_hsl` — 여섯 가지 모두 생성 단축키이며, 그 색상은 `ManimColor(...)`를 직접 호출한 것과 비트 단위로 동일합니다(예제 1이 이미 최종 결과를 다루므로), 따라서 별도의 클립은 추가 정보가 없습니다.

`to_hex(with_alpha=True)`는 alpha 두 자리만 더 출력할 뿐이며 독립적인 시각적 요소가 없습니다. `alpha`와 8자리 16진수 중 어느 것이 우선하는지는 숫자로만 확인 가능하며, 예제 1의 반투명 블록이 이미 시각적 결론을 제공합니다.

---

관련: [색상 고급](01b-색상-2-보간-및-모듈-수준-도구.md) | [속도 함수](02-비율-함수.md)