# 글자 단위 쓰기와 지우기: AddTextLetterByLetter 및 관련 기능들

한 번에 한 글자씩 `Text`를 표시하거나 숨기는 세 가지 애니메이션 클래스입니다. `AddTextLetterByLetter`와 `RemoveTextLetterByLetter`는 렌더링 검증을 거쳤으며(두 엔진에서 프레임 단위로 정렬됨), `AddTextWordByWord`는 상위 구현이 깨져 있어 권장하지 않습니다(아래 참조).

커서가 있는 타자기 효과는 [01b-커서와-함께-타이핑-TypeWithCursor-UntypeWithCursor](01b-커서와-함께-타이핑-TypeWithCursor-UntypeWithCursor.md)를 참조하세요. `Write`/`Unwrite`는 "한 획으로 쓰기/지우기"에 해당하며 생성 및 제거 챕터에 속합니다. [Create와 드로잉 계열](../생성-및-제거/01-Create와-드로잉-계열-Create-Write-DrawBorderThenFill-ShowPartial.md)와 [역방향 제거](../생성-및-제거/02-역방향-제거-Uncreate-Unwrite-Add.md)을 참조하세요. 이 페이지에서는 다루지 않습니다.

## 매개변수

### `AddTextLetterByLetter` 

```python
AddTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                      rate_func=linear, time_per_char=0.1, run_time=None,
                      reverse_rate_function=False, introducer=True, **kwargs)
```

`Text`를 **한 번에 한 글자씩 튀어나오게** 합니다(부드럽게 페이드 인되는 대신 문자 단위로 표시). `time_per_char`이 타이핑 속도를 제어합니다. `run_time`이 전달되지 않으면 `max(1/frame rate, time_per_char) * 글자 수`로 자동 계산됩니다. **`MathTex`가 아닌 `Text`만 지원**하며, 빈 텍스트는 `ValueError`를 발생시킵니다. **상속**: `AddTextLetterByLetter(ShowIncreasingSubsets)` ← `Animation`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `text` | `Text` | — | 글자 단위로 표시할 텍스트(비어 있지 않아야 함) |
| `suspend_mobject_updating` | `bool` | `False` | 업데이터를 일시 중지할지 여부 |
| `int_func` | `Callable` | `np.ceil` | 진행 반올림 함수(`ceil` = 도달하자마자 표시) |
| `rate_func` | `Callable` | `linear` | 균일한 타이핑 속도 |
| `time_per_char` | `float` | `0.1` | 문자당 최소 표시 간격(초) |
| `run_time` | `float \| None` | `None` | 전달되지 않으면 자동으로 `max(1/frame_rate, time_per_char) * len(text)` |
| `reverse_rate_function` | `bool` | `False` | `True`이면 역순으로 수집 |
| `introducer` | `bool` | `True` | 재생 전에 씬에 추가할지 여부 |
| `**kwargs` | — | — | `ShowIncreasingSubsets`/`Animation` 공통 매개변수 |

> **반환값**: `AddTextLetterByLetter` 인스턴스.

한 줄 예시:

```python
t = Text("Typing...", font_size=48)
win.play(AddTextLetterByLetter(t, time_per_char=0.15))
```

### `RemoveTextLetterByLetter` 

```python
RemoveTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                         rate_func=linear, time_per_char=0.1, run_time=None,
                         reverse_rate_function=True, introducer=False, remover=True, **kwargs)
```

부모의 역방향 재생입니다 — **한 번에 한 글자씩 사라지며** 완료되면 씬에서 제거됩니다. 부모와의 유일한 차이는 기본값이며, 시그니처에 이미 나와 있습니다. **상속**: `RemoveTextLetterByLetter(AddTextLetterByLetter)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `text` | `Text` | — | 글자 단위로 제거되는 텍스트 |
| `suspend_mobject_updating` | `bool` | `False` | 업데이터를 일시 중지할지 여부 |
| `int_func` | `Callable` | `np.ceil` | 진행 반올림 함수 |
| `rate_func` | `Callable` | `linear` | 균일 |
| `time_per_char` | `float` | `0.1` | 문자당 간격(초) |
| `run_time` | `float \| None` | `None` | 부모와 동일하게 자동 계산 |
| `reverse_rate_function` | `bool` | `True` | 역방향으로 재생(부모의 `False`와 다름) |
| `introducer` | `bool` | `False` | 재생 전에 씬에 추가되지 않음(부모의 `True`와 다름) |
| `remover` | `bool` | `True` | 완료 시 씬에서 제거 |
| `**kwargs` | — | — | `ShowIncreasingSubsets`/`Animation` 공통 매개변수 |

> **반환값**: `RemoveTextLetterByLetter` 인스턴스.

한 줄 예시:

```python
t = Text("Vanishing")
self.add(t)
win.play(RemoveTextLetterByLetter(t))
```

### `AddTextWordByWord` (상위 구현이 깨져 있음, 권장하지 않음)

```python
AddTextWordByWord(text_mobject, run_time=None, time_per_char=0.06, **kwargs)
```

"한 번에 한 단어씩" 나타나도록 의도되었지만, 상위 소스에는 `# TODO, this is broken...`이라고 주석이 달려 있고 독스트링에도 *currently broken*이라고 명시되어 있습니다. 일반 `Text`를 단어 분할하면 아무것도 생성되지 않아 정적 프레임만 렌더링됩니다 — 동일한 결과; 이는 상위 버그이며 RTM의 공백이 아닙니다. **새 스크립트에서는 권장하지 않음**; 단어별 효과를 원하면 `Text`의 줄 단위 슬라이싱과 `LaggedStart(FadeIn)`를 사용하세요. **상속**: `AddTextWordByWord(Succession)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `text_mobject` | `Text` | — | 단어별로 표시되는 텍스트 |
| `run_time` | `float \| None` | `None` | 총 지속 시간(전달되지 않으면 내부 시퀀스로부터 계산) |
| `time_per_char` | `float` | `0.06` | 단어당 간격 |
| `**kwargs` | — | — | `Succession`/`AnimationGroup` 공통 매개변수 |

> **반환값**: `AddTextWordByWord` 인스턴스(생성 권장하지 않음).

#### 예제: AddTextLetterByLetter / RemoveTextLetterByLetter 항목별 시연

페이지 클립은 AddTextLetterByLetter → RemoveTextLetterByLetter 순서로 각각 한 세그먼트씩 시연하며, 모든 매개변수가 화면에 표시됩니다.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    AddTextLetterByLetter,
    RemoveTextLetterByLetter,
    Scene,
    Text,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  __main__에서 파일 끝에 사용됨


class Page_01_Writing_and_Unwriting(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w=1280 / h=720 / hidden=True
        win.scene = self                          # 매개변수 win.scene

        title = Text("AddTextLetterByLetter / RemoveTextLetterByLetter",
                     font_size=34, color=GREEN).to_edge(UP)   # 제목은 ASCII만 사용: 두 엔진에서 폰트 대체가 안정적으로 유지됨
        win.play(Write(title), run_time=1.5)

        # —— 1단계: AddTextLetterByLetter(...) ——
        s1a = Text("AddTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s1b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.25,",
                   font_size=28, color=GREY_B)
        s1c = Text("    run_time=3.7, reverse_rate_function=False, introducer=True)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        a01 = Text("Typing...", font_size=50, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            AddTextLetterByLetter(
                a01,                                   # 매개변수 text ✓ (Text만 지원됨)
                suspend_mobject_updating=False,        # 매개변수 suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # 매개변수 int_func=np.ceil ✓ (도달하자마자 표시)
                rate_func=linear,                      # 매개변수 rate_func=linear ✓ (균일한 타이핑 속도)
                time_per_char=0.25,                    # 매개변수 time_per_char=0.25 ✓ (기본값 0.1)
                run_time=3.7,                          # 매개변수 run_time=2.4 ✓ (전달되지 않으면 글자 수로부터 계산)
                reverse_rate_function=False,           # 매개변수 reverse_rate_function=False ✓
                introducer=True,                       # 매개변수 introducer=True ✓ (재생 전에 씬에 추가됨)
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig1), FadeOut(a01), run_time=1.0)

        # —— 2단계: RemoveTextLetterByLetter(...) ——
        s2a = Text("RemoveTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s2b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.2,",
                   font_size=28, color=GREY_B)
        s2c = Text("    run_time=3.2, reverse_rate_function=True, introducer=False,",
                   font_size=28, color=GREY_B)
        s2d = Text("    remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        b01 = Text("Vanishing", font_size=50, color=RED).next_to(sig2, DOWN, buff=0.7)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(b01)                                  # 매개변수 introducer=False → 먼저 수동으로 씬에 추가됨
        win.play(
            RemoveTextLetterByLetter(
                b01,                                   # 매개변수 text ✓
                suspend_mobject_updating=False,        # 매개변수 suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # 매개변수 int_func=np.ceil ✓
                rate_func=linear,                      # 매개변수 rate_func=linear ✓
                time_per_char=0.2,                     # 매개변수 time_per_char=0.2 ✓
                run_time=3.2,                          # 매개변수 run_time=2.0 ✓
                reverse_rate_function=True,            # 매개변수 reverse_rate_function=True ✓ (부모의 False와 다름)
                introducer=False,                      # 매개변수 introducer=False ✓ (부모의 True와 다름)
                remover=True,                          # 매개변수 remover=True ✓ (완료 시 씬에서 제거됨)
            ),
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Writing_and_Unwriting,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Writing-and-Unwriting.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

이 코드가 하는 일: 먼저 제목을 쓰고, 두 개의 타이핑 세그먼트를 시연합니다.

- 세그먼트 1: 파란색 "Typing..."은 `time_per_char=0.25`로 한 번에 한 글자씩 튀어나옵니다(`run_time=2.4`가 자동 지속 시간을 재정의함).
- 세그먼트 2: 빨간색 "Vanishing"은 먼저 `self.add`로 씬에 추가되고(`introducer=False`는 자동으로 도입하지 않음), `reverse_rate_function=True`로 끝에서부터 한 글자씩 사라집니다. `remover=True`는 완료되면 전체 텍스트를 씬에서 제거합니다.

콘솔에서 실행한 후에는 셀 수 있습니다: 각 세그먼트의 글자 수 × `time_per_char`이 해당 리듬을 결정합니다.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01-Writing-and-Unwriting.mp4" controls width="560"></video>

> 참고:
>
> - `RemoveTextLetterByLetter`는 기본적으로 `introducer=False`입니다: **먼저 `self.add(...)`가 없으면 객체가 씬에 전혀 없으므로** 애니메이션이 아무것도 하지 않습니다; 부모 `AddTextLetterByLetter`는 반대입니다(`introducer=True`가 자동으로 도입함).
> - 두 클래스 모두 **`Text`만 지원**하며, `MathTex`를 전달하면 잘못됩니다.
> - `run_time`의 경우 "균일한 타이핑"을 원하면 `time_per_char * 글자 수`만큼 충분히 주어야 합니다. 너무 적게 주면 글자들이 뭉쳐서 튀어나옵니다.