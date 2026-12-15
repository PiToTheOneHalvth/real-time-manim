# 커서와 함께 타이핑: TypeWithCursor / UntypeWithCursor

각 문자가 입력될 때 커서 mobject이 끝을 따라가는 타자기 효과와 그 역방향 재생 버전입니다.

## 매개변수

### `TypeWithCursor`

```python
TypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
               time_per_char=0.1, run_time=None, **kwargs)
```

문자를 한 글자씩 입력하면서 **커서가 끝을 따라갑니다**. 문자가 입력될 때마다 오른쪽으로 이동하며(`buff`가 간격을 제어합니다), 입력이 끝나면 커서를 남길지 숨길지 선택할 수 있어요. 완전한 입력 효과를 위해 `Blink`와 함께 사용하는 경우가 많아요 ([01-Indicate와-Flash-Indicate-Flash-Blink](../강조와-하이라이트/01-Indicate와-Flash-Indicate-Flash-Blink.md) 참조).

**상속** `TypeWithCursor(ShowIncreasingSubsets) ← Animation`. `run_time=None`이면 `time_per_char × 문자 수`로 자동 계산돼요 (예제 주석의 0.14×9=1.26초가 정확히 이 값이에요).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `text` | `Text` | — | 입력되는 텍스트 |
| `cursor` | `Mobject` | — (필수, 기본값 없음) | 커서 (예: 얇은 직사각형 / 밑줄); 애니메이션 중에 일시적으로 위치가 변경돼요 |
| `buff` | `float` | `0.1` | 커서와 마지막 문자 사이의 간격 |
| `keep_cursor_y` | `bool` | `True` | `True`면 커서의 y 좌표를 전체 텍스트의 중심에 고정하고, 그렇지 않으면 현재 문자의 중심을 따라가요 |
| `leave_cursor_on` | `bool` | `True` | 애니메이션 종료 후 커서를 유지할지 여부 (`False`면 숨겨요) |
| `time_per_char` | `float` | `0.1` | 문자당 간격 (`run_time=None`일 때 자동 재생 시간도 결정해요) |
| `run_time` | `float \| None` | `None` (→ `time_per_char × number of characters`) | 명시적으로 전달하면 자동 값을 덮어써요 |
| `rate_func` | `Callable` | `smooth` (`Animation` 기본값) | RTM 자체 버전은 CE의 `AddTextLetterByLetter`의 `linear` 기본값을 **가지고 있지 않아요** |
| `reverse_rate_function` | `bool` | `False` | 반전 (`**kwargs`를 통해 `Animation`에 전달되며, **명시적 매개변수가 아니에요**) |
| `introducer` | `bool` | `False` (`Animation` 기본값) | RTM 자체 버전은 **고정하지 않아요** (`Animation`의 기본값 `False`를 따르며, 예제처럼 명시적으로 `True`를 전달할 수 있어요) |
| `**kwargs` | — | — | `Animation` 공통 매개변수 (`suspend_mobject_updating`, …). RTM 버전에는 CE의 `AddTextLetterByLetter`에 있는 `int_func` / `suspend_mobject_updating=False` 기본값이 없어요 |

> **반환값**: `TypeWithCursor` 인스턴스.

한 줄 예제:

```python
text = Text("Inserting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
win.play(TypeWithCursor(text, cursor))
win.play(Blink(cursor, blinks=2))
```

### `UntypeWithCursor` 

```python
UntypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
                 time_per_char=0.1, run_time=None, **kwargs)
```

커서와 함께 **역방향 타이핑**을 해요 (문자가 끝에서부터 하나씩 사라지고 커서가 따라가요). 완료되면 씬에서 제거돼요 — "이 입력이 삭제되는" 장면을 위한 거예요. **상속** `UntypeWithCursor(Animation)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `text` | `Text` | — | 문자별로 삭제되는 텍스트 |
| `cursor` | `VMobject` | — (**필수, 기본값 없음**) | RTM 자체 버전에서 `cursor`는 **두 번째 위치 필수 매개변수**이며, `None` 기본값이 없어요 |
| `buff` | `float` | `0.1` | 커서와 마지막 문자 사이의 간격 |
| `keep_cursor_y` | `bool` | `True` | 커서의 y 좌표를 고정해요 |
| `leave_cursor_on` | `bool` | `True` | 완료 시 커서를 유지할지 여부 |
| `time_per_char` | `float` | `0.1` | 문자당 간격 |
| `run_time` | `float \| None` | `None` (→ `time_per_char × number of characters`) | 명시적으로 전달하면 자동 값을 덮어써요 |
| `reverse_rate_function` / `remover` | — | — | RTM 자체 버전에는 **이 두 매개변수가 모두 없어요** (`introducer`도 없어요). 역방향은 클래스에 하드코딩되어 있으며 (`index = n - floor(alpha*n)`), 따라서 `remover`/`introducer`는 `**kwargs`를 통해 `Animation`에만 전달할 수 있어요. `clean_up_from_scene`은 기본 클래스의 `pass`이므로 완료 시 실제로 씬에서 아무것도 제거하지 않아요. ManimCE 버전에만 이 두 명시적 매개변수가 있어요 |
| `**kwargs` | — | — | `Animation` 공통 매개변수 (`rate_func` 등) |

> **반환값**: `UntypeWithCursor` 인스턴스.

한 줄 예제:

```python
text = Text("Deleting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
self.add(text)
win.play(UntypeWithCursor(text, cursor))
```

#### 예제: TypeWithCursor / UntypeWithCursor 항목별 시연

이 페이지 클립은 TypeWithCursor(완료 후 커서가 두 번 깜빡이는 것 포함) → UntypeWithCursor 순서로 각각 한 세그먼트씩 보여주며, 모든 매개변수가 화면에 표시돼요.

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    UP,
    Rectangle,
    Scene,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    TypeWithCursor,
    UntypeWithCursor,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  used by __main__ at the end of the file


class Page_01b_Typing_with_a_Cursor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w=1280 / h=720 / hidden=True
        win.scene = self                          # 매개변수 win.scene

        title = Text("TypeWithCursor / UntypeWithCursor",
                     font_size=34, color=GREEN).to_edge(UP)   # 제목은 ASCII만 사용: 두 엔진 모두에서 폰트 폴백이 안정적으로 유지돼요
        win.play(Write(title), run_time=1.5)

        # —— 1단계: TypeWithCursor(text, cursor, buff, keep_cursor_y,
        #                           leave_cursor_on, time_per_char, ...) ——
        s1a = Text("TypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s1b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s1c = Text("    time_per_char=0.14, reverse_rate_function=False,",
                   font_size=28, color=GREY_B)
        s1d = Text("    introducer=True)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c, s1d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt01 = Text("Inserting", color=PURPLE, font_size=52).next_to(sig1, DOWN, buff=0.6)
        cur01 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,   # 커서 색상: 커서 생성 시 설정돼요
                          height=1.0, width=0.14).move_to(txt01[0])
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            TypeWithCursor(
                txt01,                                # 매개변수 text ✓
                cur01,                                # 매개변수 cursor ✓ (얇은 직사각형 커서, RED)
                buff=0.12,                            # 매개변수 buff=0.12 ✓ (기본값 0.1: 커서와 마지막 문자 사이의 간격)
                keep_cursor_y=True,                   # 매개변수 keep_cursor_y=True ✓ (전체 텍스트 중심에 y 고정)
                leave_cursor_on=True,                 # 매개변수 leave_cursor_on=True ✓ (완료 시 커서 유지)
                time_per_char=0.14,                   # 매개변수 time_per_char=0.14 ✓ (기본값 0.1)
                reverse_rate_function=False,          # 매개변수 reverse_rate_function=False ✓
                introducer=True,                      # 매개변수 introducer=True ✓ (재생 전에 씬에 추가됨)
            ),
            Wait(2.5),                                # 자동 run_time(=0.14*9=1.26초)보다 약간 길어서 마지막 프레임이 alpha 1에 도달하도록 해요
        )
        win.play(                                     # 페이지 예제: 타이핑 후 커서를 두 번 깜빡여요
            Blink(
                cur01,                                # 매개변수 mobject ✓
                time_on=0.3,                          # 매개변수 time_on=0.3 ✓
                time_off=0.3,                         # 매개변수 time_off=0.3 ✓
                blinks=2,                             # 매개변수 blinks=2 ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig1), FadeOut(txt01), FadeOut(cur01), run_time=1.0)

        # —— 2단계: UntypeWithCursor(text, cursor, ..., reverse_rate_function=True,
        #                             introducer=False, remover=True) ——
        s2a = Text("UntypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s2b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s2c = Text("    time_per_char=0.14, reverse_rate_function=True,",
                   font_size=28, color=GREY_B)
        s2d = Text("    introducer=False, remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt02 = Text("Deleting", color=PURPLE, font_size=52).next_to(sig2, DOWN, buff=0.6)
        cur02 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,
                          height=1.0, width=0.14).move_to(txt02[0])
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(txt02, cur02)                        # 매개변수 introducer=False → 먼저 수동으로 씬에 추가돼요
        win.play(
            UntypeWithCursor(
                txt02,                                # 매개변수 text ✓
                cur02,                                # 매개변수 cursor ✓
                buff=0.12,                            # 매개변수 buff ✓ (TypeWithCursor에서 상속됨)
                keep_cursor_y=True,                   # 매개변수 keep_cursor_y ✓
                leave_cursor_on=True,                 # 매개변수 leave_cursor_on ✓
                time_per_char=0.14,                   # 매개변수 time_per_char=0.14 ✓
                reverse_rate_function=True,           # 매개변수 reverse_rate_function=True ✓ (부모의 False와 다름)
                introducer=False,                     # 매개변수 introducer=False ✓ (부모의 True와 다름)
                remover=True,                         # 매개변수 remover=True ✓ (완료 시 씬에서 제거됨)
            ),
            Wait(2.5),                                # 위와 동일: 마지막 프레임이 alpha 1에 도달하도록 재생 시간을 늘려요
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Typing_with_a_Cursor,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Typing-with-a-Cursor.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

이 코드가 하는 일: 두 개의 세그먼트로, 하나는 정방향 타이핑이고 다른 하나는 역방향 삭제예요.

- 첫 번째 세그먼트는 타자기예요: 얇은 빨간 직사각형 커서가 "Inserting"의 시작 부분에 붙어 있어요. `TypeWithCursor`가 `time_per_char=0.14`로 문자를 한 글자씩 입력하면서 커서가 그 뒤를 따라 오른쪽으로 이동해요 (`buff=0.12`가 간격을 남겨요). 타이핑이 끝나면 커서가 유지되고 (`leave_cursor_on=True`) `Blink`가 두 번 깜빡여요. `Wait(1.6)`이 이 비트를 자동 재생 시간(0.14×9=1.26초)보다 길게 늘려서 마지막 프레임이 진행률 1에 도달하게 해요.
- 두 번째 세그먼트는 역방향으로 재생돼요: "Deleting"과 커서가 먼저 `self.add`로 씬에 추가되고 (`introducer=False`), `UntypeWithCursor`가 끝에서부터 문자를 하나씩 삭제하면서 커서도 함께 뒤로 당겨져요. 완료되면 전체 텍스트가 씬에서 제거돼요.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01b-Typing-with-a-Cursor.mp4" controls width="560"></video>

> 참고:
>
> - 커서는 평범한 mobject일 뿐이라서 **색상/두께는 생성할 때 설정돼요** (예제에서는 얇은 빨간 직사각형을 사용해요). 애니메이션 시그니처에는 색상 매개변수가 없어요.
> - RTM 자체 버전에서 `UntypeWithCursor`의 `introducer`는 **명시적 매개변수가 아니에요** (`**kwargs`를 통해 `Animation`에 전달되고 기본값은 `False`예요). 먼저 `self.add(text, cursor)`를 하지 않으면 객체가 씬에 없어서 애니메이션이 아무것도 없는 상태로 돌아가요.
> - 타이핑 리듬을 결정적으로 만들고 싶다면, `Blink`처럼 자체 총 재생 시간을 가지는 애니메이션을 재생 수준의 `run_time`으로 압축하지 마세요. 두 방식은 "단축 의미"를 다르게 처리해서 깜빡임 위상이 어긋나요 (예제의 `Blink(..., run_time=1.2)`가 정확히 이 경우예요, 비교 노트를 참조하세요).

시연되지 않은 항목:

- 커서의 "색상"은 애니메이션 시그니처에 없어요 — `cursor`는 그냥 mobject이고, 색상은 직사각형을 생성할 때 설정돼요 (예제에서는 RED, 페이지 예제에서는 GREY_A를 사용해요).
- `UntypeWithCursor(reverse_rate_function=...)` / `(remover=...)` — RTM 자체 버전에는 **이 두 매개변수가 모두 없어요** (역방향은 클래스에 하드코딩되어 있고, `remover`를 전달해도 씬에서 제거하지 않아요).
- `**kwargs`의 나머지 공통 매개변수들은 시각적 효과가 없어요.

관련: [글자 단위 쓰기와 지우기: AddTextLetterByLetter 및 관련 기능들](01-글자-단위-쓰기와-지우기-AddTextLetterByLetter-및-관련-기능들.md) · [숫자 애니메이션: ChangingDecimal / ChangeDecimalToValue](02-숫자-애니메이션-ChangingDecimal-ChangeDecimalToValue.md)
