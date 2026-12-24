# 매칭 변환: TransformMatchingShapes / Tex

이 변환 계열은 소스와 타겟을 모두 "부분"으로 나눈 뒤 키를 기준으로 짝을 지어줍니다. 각 부분은 먼저 **키**를 부여받고, 같은 키를 가진 부분끼리는 서로 `Transform`되며, 다른 키를 가진 부분은 페이드아웃/페이드인합니다(또는 매개변수에 따라 강제로 변환됩니다).

공식을 유도하거나 글자를 재배열하는 장면처럼 "변하는 항만 움직이는" 경우가 이 변환의 주된 용도입니다.

## 매개변수

### `TransformMatchingShapes`

```python
TransformMatchingShapes(mobject, target_mobject, transform_mismatches=False,
                        fade_transform_mismatches=False, key_map=None, **kwargs)
```

**모양**을 기준으로 일치시킵니다. 양쪽에서 점을 포함하는 모든 하위 객체를 가져와 정규화하고(원점으로 이동, 높이를 1로 설정, 좌표를 소수점 3자리까지 유지) 해시합니다. 해시가 같은 것은 "같은 모양"으로 간주되어 서로 변환되고, 일치하지 않는 소스 부분은 페이드아웃되고 타겟 부분은 페이드인됩니다.

대표적인 사용 예는 `Text("abcdef")` → `Text("uvwxyz")`처럼 글자를 재배열하는 것입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 소스 (완료되면 제거되고 `target_mobject`가 이어받음) |
| `target_mobject` | `Mobject` | — | 타겟 (완료되면 씬에 추가됨) |
| `transform_mismatches` | `bool` | `False` | `True`: 일치하지 않는 부분도 `Transform`으로 강제 변형됩니다. |
| `fade_transform_mismatches` | `bool` | `False` | `True`: 일치하지 않는 부분이 `FadeTransformPieces`로 전환됩니다. |
| `key_map` | `dict \| None` | `None` | "다르지만 여전히 짝지어야 하는 키"를 수동으로 지정: `{소스 키: 타겟 키}` |
| `**kwargs` | … | — | 각 내부 하위 변환에 전달됨 (일반적으로 `path_arc=PI/2`), `Animation` 공통 매개변수 포함 |

> **반환값**: `TransformMatchingShapes` 인스턴스.

#### 예제: 기본 같은 모양 일치 (호를 따라 path_arc)

`abcdef`가 `uvwxyz`로 재배열됩니다. 기본 매개변수에서는 같은 모양의 글자가 호를 따라 교체되고, 다른 모양의 부분은 페이드아웃되고 새 글자가 페이드인됩니다.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-ShapesDefault", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l1 = Text("TransformMatchingShapes(src, tar, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l2 = Text("    fade_transform_mismatches=False, key_map=None, path_arc=PI/2)",
                  font_size=28, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 두 줄짜리 시그니처 라벨
        src = Text("abcdef", font_size=44).next_to(lab1, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar = Text("uvwxyz", font_size=44).move_to(src)   # target: the rearranged sentence
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드인
        self.add(src)   # 소스를 먼저 씬에 추가 (완료되면 제거되고 타겟이 이어받음)
        win.play(
            TransformMatchingShapes(                # 매개변수 "mobject" (소스, 완료되면 제거됨)
                src,
                tar,                                # 매개변수 "target_mobject" (완료되면 씬을 이어받음)
                transform_mismatches=False,         # 매개변수 "transform_mismatches": False, 다른 모양의 부분은 페이드아웃/인
                fade_transform_mismatches=False,    # 매개변수 "fade_transform_mismatches": False
                key_map=None,                       # 매개변수 "key_map": None, 수동 짝짓기 없음
                path_arc=PI / 2,                    # 매개변수 "path_arc" (**kwargs): 같은 모양의 부분이 호를 따라 이동
            ),
            run_time=4.0,
        )
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 소스 문장 `src`가 먼저 `self.add`로 씬에 추가됩니다. `TransformMatchingShapes`는 양쪽의 모든 글자를 정규화한 다음 모양 해시로 짝을 지어줍니다. 같은 모양의 글자 `h`/`e`/`o`...는 `path_arc=PI/2` 호를 따라 새 단어의 위치로 이동하고, 일치하지 않는 글자는 제자리에서 페이드아웃되며 타겟 글자가 페이드인됩니다. 완료되면 소스 문장이 제거되고 `tar`가 씬을 이어받습니다.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_default.mp4" controls width="560"></video>

#### 예제: transform_mismatches=True로 강제 변형

같은 문장을 한 가지 차이만 두고 다시 실행합니다. `transform_mismatches=True`이므로 일치하지 않는 부분이 더 이상 페이드아웃/인하지 않고 `Transform`으로 강제 변형됩니다.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesMismatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-ShapesMismatch", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l3 = Text("TransformMatchingShapes(src, tar, transform_mismatches=True, ...)",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        src2 = Text("abcdef", font_size=44).next_to(l3, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar2 = Text("uvwxyz", font_size=44).move_to(src2)   # target: the rearranged sentence
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드인
        self.add(src2)   # 소스를 먼저 씬에 추가 (완료되면 제거되고 타겟이 이어받음)
        win.play(
            TransformMatchingShapes(                # 매개변수 "mobject" (소스, 완료되면 제거됨)
                src2,
                tar2,                               # 매개변수 "target_mobject" (완료되면 씬을 이어받음)
                transform_mismatches=True,          # 매개변수 "transform_mismatches": True, 다른 모양의 부분도 강제 변형됨
                fade_transform_mismatches=False,    # 매개변수 "fade_transform_mismatches": False
                key_map=None,                       # 매개변수 "key_map": None, 수동 짝짓기 없음
                path_arc=PI / 2,                    # 매개변수 "path_arc" (**kwargs): 같은 모양의 부분이 호를 따라 이동
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 이전과 같은 소스와 타겟이며, `transform_mismatches=True`만 다릅니다. 해시가 일치하지 않는 부분도 각자 페이드아웃하는 대신 `Transform`(모양 간 강제 몰핑)으로 강제 변형됩니다. 두 결과를 나란히 두어 완료 방식의 차이를 구분하세요: "페이드아웃 후 페이드인" vs "강제 변형".

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_mismatch.mp4" controls width="560"></video>

#### 예제: key_map으로 수동 키 짝짓기

`cat` → `hat`: `key_map`이 모양이 다른 소스 `"c"`와 타겟 `"h"`를 수동으로 짝지어주므로 첫 글자만 교체 및 변환됩니다.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesKeyMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-ShapesKeyMap", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l4 = Text("key_map = {shape_key('c'): shape_key('h')}  # manual key pairing",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        l5 = Text("TransformMatchingShapes(cat, hat, key_map=key_map, ...)",
                  font_size=28, color=GREY_B).next_to(l4, DOWN, buff=0.06)   # 두 번째 시그니처 줄
        lab2 = VGroup(l4, l5)
        src3 = Text("cat", font_size=52, color=GREY_B).next_to(lab2, DOWN, buff=0.8).shift(LEFT * 2.0)   # 소스 단어 cat
        tar3 = Text("hat", font_size=52, color=GREY_B).move_to(src3)   # 타겟 단어 hat (첫 글자만 변경됨)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드인
        self.add(src3)   # 소스를 먼저 씬에 추가 (완료되면 제거되고 타겟이 이어받음)
        key_map = {
            TransformMatchingShapes.get_mobject_key(src3[0]):   # 소스 글자 "c"의 모양 키
            TransformMatchingShapes.get_mobject_key(tar3[0]),   # 타겟 글자 "h"의 모양 키
        }
        win.play(
            TransformMatchingShapes(                # 매개변수 "mobject" (소스, 완료되면 제거됨)
                src3,
                tar3,                               # 매개변수 "target_mobject" (완료되면 씬을 이어받음)
                transform_mismatches=False,         # 매개변수 "transform_mismatches": False
                fade_transform_mismatches=False,    # 매개변수 "fade_transform_mismatches": False
                key_map=key_map,                    # 매개변수 "key_map" ("c" -> "h" 강제 짝짓기)
                path_arc=PI / 2,                    # 매개변수 "path_arc" (**kwargs): 같은 모양의 부분이 호를 따라 이동
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `get_mobject_key(src3[0])` / `get_mobject_key(tar3[0])`이 그 자리에서 소스의 첫 글자 `c`와 타겟의 첫 글자 `h`의 모양 키를 계산합니다(모양이 다르므로 당연히 해시도 다릅니다). 두 키를 `key_map`에 넣으면 해당 글자 쌍이 강제로 짝지어져 첫 글자만 교체 및 변환되고 `a`/`t`는 그대로 유지됩니다.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_keymap.mp4" controls width="560"></video>

### `TransformMatchingTex`

```python
TransformMatchingTex(mobject, target_mobject, transform_mismatches=False,
                     fade_transform_mismatches=False, key_map=None, **kwargs)
```

**LaTeX 조각의 `tex_string`**을 기준으로 일치시킵니다. 어떤 하위 부분의 TeX 소스 문자열이 양쪽에서 같으면 서로 변환됩니다. "공식을 유도하는 동안 변하는 항만 움직이고 나머지는 그대로 유지"되는 데 아주 유용한 도구입니다. `Group`/`VGroup`의 경우 실제로 `tex_string`을 가진 부분까지 재귀적으로 내려갑니다. (RTM에서 MathTex 예제를 측정한 결과: MathTex는 Typst 변환 채널을 거치며 수식이 글자 단위로 올바르게 렌더링됩니다)

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 소스 |
| `target_mobject` | `Mobject` | — | 타겟 |
| `transform_mismatches` | `bool` | `False` | 일치하지 않는 부분을 `Transform`으로 강제 변환할지 여부 |
| `fade_transform_mismatches` | `bool` | `False` | 일치하지 않는 부분에 `FadeTransformPieces`를 사용할지 여부 |
| `key_map` | `dict \| None` | `None` | 수동 키 짝짓기 `{소스 키: 타겟 키}` |
| `**kwargs` | … | — | 내부 하위 변환 매개변수 및 `Animation` 공통 매개변수 |

> **반환값**: `TransformMatchingTex` 인스턴스.

#### 예제: fade_transform_mismatches와 기본 동작 대비

MathTex는 `tex_string`으로 일치시킵니다. 같은 수식을 두 번 실행합니다. `x²+y²=z²` → `x²=z²−y²`, 처음에는 `fade_transform_mismatches=True`로, 그다음 비교를 위해 기본 동작으로 돌아갑니다.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class MatchingTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-MatchingTex", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l6 = Text("TransformMatchingTex(eq1, eq2, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l7 = Text("    fade_transform_mismatches=True, key_map=None)",
                  font_size=28, color=GREY_B)
        lab3 = VGroup(l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 두 줄짜리 시그니처 라벨
        eq1 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").next_to(lab3, DOWN, buff=0.8)   # 소스 수식 x²+y²=z²
        eq2 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # 타겟 수식 x²=z²−y²
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드인
        self.add(eq1)   # 소스 수식을 먼저 씬에 추가 (완료되면 제거되고 타겟이 이어받음)
        win.play(
            TransformMatchingTex(                  # 매개변수 "mobject" (소스, 완료되면 제거됨)
                eq1,
                eq2,                                # 매개변수 "target_mobject" (완료되면 씬을 이어받음)
                transform_mismatches=False,         # 매개변수 "transform_mismatches": False
                fade_transform_mismatches=True,     # 매개변수 "fade_transform_mismatches": True, 다른 모양의 부분은 FadeTransformPieces 사용
                key_map=None,                       # 매개변수 "key_map": None, 수동 짝짓기 없음
            ),
            run_time=3.7,
        )
        # 같은 변환의 기본 동작과 비교: 다른 모양의 부분은 직접 페이드아웃/인
        eq3 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").move_to(eq1)   # 비교: 소스 수식을 다시 가져옴
        eq4 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # 비교: 같은 타겟 수식
        l8 = VGroup(
            Text("(default) transform_mismatches=False,", font_size=28, color=GREY_B),
            Text("          fade_transform_mismatches=False", font_size=28, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #comparison label: two lines so it is not clipped
        win.play(FadeOut(VGroup(lab3, eq2)), FadeIn(l8, shift=DOWN), run_time=1.0)   #swap labels; the result makes room
        self.add(eq3)   # 비교용 소스 수식을 씬에 추가
        win.play(
            TransformMatchingTex(                  # 매개변수 "mobject" (소스, 완료되면 제거됨)
                eq3,
                eq4,                                # 매개변수 "target_mobject" (완료되면 씬을 이어받음)
                transform_mismatches=False,         # 매개변수 "transform_mismatches": False
                fade_transform_mismatches=False,    # 매개변수 "fade_transform_mismatches": False, 다른 모양의 부분은 직접 페이드아웃/인
                key_map=None,                       # 매개변수 "key_map": None, 수동 짝짓기 없음
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `x²+y²=z²`가 `x²=z²−y²`로 변환됩니다. `x²`/`=`/`z²`의 TeX 소스 문자열이 양쪽에서 같으므로 그대로 유지되고, `+`/`y²`와 `−`/`y²`만 이동합니다.

첫 번째 실행에서는 `fade_transform_mismatches=True`이므로 다른 모양의 부분이 `FadeTransformPieces`로 전환됩니다. 라벨이 교체된 후 두 번째 실행에서는 기본 동작을 사용하여 다른 모양의 부분이 페이드아웃되고 새 부분이 직접 페이드인됩니다. 두 결과를 나란히 두어 매개변수의 차이를 확인하세요.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-tex.mp4" controls width="560"></video>

> 참고:
>
> - `TransformMatchingShapes` / `TransformMatchingTex`는 `real_time_manim.vulkan_bind`에서 가져옵니다(RTM 자체 구현, 상단의 수정 기록 참조).
> - `key_map`의 키는 `Class.get_mobject_key(part)`로 그 자리에서 계산해야 합니다. 예: `TransformMatchingShapes.get_mobject_key(src3[0])`; 소스 키를 타겟 키와 짝짓고 방향을 거꾸로 쓰지 않도록 주의하세요.
> - 소스 객체를 먼저 `self.add`로 씬에 추가해야 합니다. 완료되면 소스가 제거되고 타겟이 이어받습니다.

### `TransformMatchingAbstractBase` (추상 베이스 클래스)

```python
TransformMatchingAbstractBase(mobject, target_mobject, transform_mismatches=False,
                              fade_transform_mismatches=False, key_map=None, **kwargs)
```

위 두 클래스의 **추상 베이스 클래스**입니다. 두 개의 정적 훅을 정의합니다: `get_mobject_parts`(부분 나누기)와 `get_mobject_key`(키 계산). 직접 인스턴스화하면 훅 호출이 `raise NotImplementedError`를 발생시킵니다. "텍스트 내용 / 사용자 정의 속성으로 일치"를 커스터마이즈하려면 서브클래싱만 하면 됩니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 소스 |
| `target_mobject` | `Mobject` | — | 타겟 |
| `transform_mismatches` | `bool` | `False` | 일치하지 않는 부분을 `Transform`으로 강제 변환할지 여부 |
| `fade_transform_mismatches` | `bool` | `False` | 일치하지 않는 부분에 `FadeTransformPieces`를 사용할지 여부 |
| `key_map` | `dict \| None` | `None` | 수동 키 짝짓기 `{소스 키: 타겟 키}` |
| `**kwargs` | … | — | 내부 하위 변환 매개변수 및 `Animation` 공통 매개변수 |

> **반환값**: 베이스 클래스 인스턴스 (**직접 재생 불가**).
>
> **일치하지 않는 부분 처리 규칙** (세 클래스 공통):
>
> - `transform_mismatches=True` → `Transform` 사용;
> - `fade_transform_mismatches=True` → `FadeTransformPieces` 사용;
> - 둘 다 `False` (기본값) → 소스 부분은 타겟 방향으로 `FadeOut`, 타겟 부분은 소스 방향으로 `FadeIn`.
>
> 일치 방식을 커스터마이즈하려면 서브클래싱하고 두 훅을 구현하세요(매뉴얼의 `MatchByColor` 예제는 `submobjects` + `str(get_color())`를 키로 사용합니다).

### `TransformMatchingStrings` (매뉴얼에서 언급된 "문자열로 일치")

문자열 내용으로 일치시키는 기능은 이미 `TransformMatchingTex`(`tex_string` 기준)가 담당합니다. 직접 임포트하면 다음과 같은 오류가 발생하는 것으로 확인되었습니다:

```text
ImportError: cannot import name 'TransformMatchingStrings' from 'manim'
(C:\...\Lib\site-packages\manim\__init__.py). Did you mean: 'TransformMatchingShapes'?
```

시연 불가: `TransformMatchingAbstractBase`는 추상 베이스 클래스(`get_mobject_key`가 직접 `raise NotImplementedError`)이며 직접 재생할 수 없습니다. 색상별 일치 같은 커스텀 일치는 서브클래싱하고 두 훅을 구현해야 합니다. `TransformMatchingStrings`는 현재 두 엔진 모두에 존재하지 않습니다(위 하위 섹션과 원시 오류 참조).

---

관련: [생성 및 그리기 계열](../생성-및-제거/01-Create와-드로잉-계열-Create-Write-DrawBorderThenFill-ShowPartial.md) · [쓰기와 지우기](../텍스트와-숫자/01-글자-단위-쓰기와-지우기-AddTextLetterByLetter-및-관련-기능들.md)