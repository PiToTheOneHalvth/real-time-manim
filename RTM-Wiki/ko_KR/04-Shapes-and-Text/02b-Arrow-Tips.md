# 선과 화살표 (2): 팁 기본 클래스와 일곱 가지 화살촉 모양

[선과 화살표 (1)](02-Lines-and-Arrows.md)에서 이어집니다: `TipableVMobject`는 "화살표 팁을 가질 수 있는" 모든 객체의 기본 클래스입니다 (`Line` / `Arrow` / `Arc` / `Circle` 모두 이를 상속해요). 이 페이지에서는 먼저 세 개의 생성자 매개변수와 두 개의 메서드 `add_tip` / `get_tip`을 다루고, 그다음 일곱 가지 교체 가능한 팁 모양(`mobject/geometry/tips.py`)을 제공합니다.

팁은 사용자 정의 곡선이며 일반적인 베지어 폴백을 거칩니다 — 팁 기본 클래스와 일곱 가지 화살촉 모양은 렌더링 검증되었고(2026-10-11), 이 페이지의 두 예제 모두 렌더링 및 검증되었습니다.

## 매개변수

### TipableVMobject: tip_length / add_tip / get_tip

```python
def __init__(self, tip_length: float = 0.35,
             normal_vector: Vector3DLike = [0, 0, 1],
             tip_style: dict | None = None, **kwargs: Any) -> None:  # TipableVMobject

def add_tip(self, tip: ArrowTip | None = None,
            tip_shape: type[ArrowTip] | None = None,
            tip_length: float | None = None,
            tip_width: float | None = None,
            at_start: bool = False) -> Self:  # TipableVMobject.add_tip

def get_tip(self) -> VMobject:  # TipableVMobject.get_tip
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `tip_length` | `float` | `0.35` | 팁 길이 (생성 시 주어지며; `add_tip(tip_length=)`이 이를 재정의할 수 있어요) |
| `normal_vector` | `array-like` | `OUT` (`[0,0,1]`) | 팁이 놓인 평면의 법선 벡터; **변경하지 마세요** |
| `tip_style` | `dict \| None` | `None` | 팁 스타일 재정의를 위한 딕셔너리, 보통 `None`으로 둬요 |
| `tip` | `ArrowTip \| None` | `None` | (`add_tip`) **미리 만들어진 팁 인스턴스**를 직접 전달해요 — 이 중 하나와 `tip_shape` 중 하나를 선택하세요 |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | (`add_tip`) **클래스 자체**를 전달해요 (괄호 없이), 예: `ArrowSquareTip` |
| `tip_length` | `float \| None` | `None` | (`add_tip`) 생성 시 주어진 팁 길이를 재정의해요 |
| `tip_width` | `float \| None` | `None` | (`add_tip`) 팁 폭을 재정의해요 |
| `at_start` | `bool` | `False` | `True` = 팁을 **시작** 끝에 설치해요 (기본적으로는 먼 쪽 끝에 가요) |

> **반환값**: `add_tip(...)`은 객체 자신을 반환해요 (연쇄 가능, `.animate`과 함께 동작해요); `get_tip()`은 팁 객체를 반환해요 — **인자를 받지 않는다**는 점에 주의하세요 (`get_tip(0)`이 아니에요), 팁이 두 개면 먼 쪽 끝의 것을 반환해요; 한 번에 모두 가져오려면 `get_tips()`를 사용하세요 (설치된 순서대로 반환돼요). `TipableVMobject`는 보통 직접 인스턴스화하지 않아요; 대신 `Line` / `Arc` 같은 준비된 객체에서 이 메서드들을 호출해요.

#### 예제: 선과 호에 팁 설치, 가져오기, 교체하기

다섯 줄:

- 첫 번째는 팁이 없는 **맨** 선이에요;
- 두 번째는 생성 시 `tip_length=0.6`을 주고, `add_tip()`으로 팁을 설치한 후 `get_tip()`으로 다시 가져와 노란색으로 칠해요 (가져왔다는 증거);
- 세 번째는 `at_start=True`로 왼쪽 끝에 팁을 설치해요;
- 네 번째는 `tip=`으로 미리 만든 사각형 팁을 전달해요;
- 오른쪽의 호도 꼬리에 팁이 설치돼요.

```python
from real_time_manim import Scene, Line, Arc, Text, \
    BLUE, RED, GREEN, TEAL, YELLOW, GREY_B, UP, DOWN, PI, \
    ArrowSquareTip, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipsBaseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩해요
        title = Text("02b-add_tip / get_tip / tip_length", font_size=30, color=YELLOW)
        title.to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 써요

        # —— 선에는 기본적으로 팁이 없고, add_tip()이 즉석에서 설치해요 ——
        ln1 = Line([-5.5, 2.0, 0], [0.5, 2.0, 0], color=BLUE, stroke_width=7)   # Line에는 기본적으로 팁이 없어요
        c1 = Text("Line (no tip yet)", font_size=22, color=GREY_B).next_to(ln1, DOWN, buff=0.15)
        win.play(Create(ln1), FadeIn(c1), run_time=0.6)   # 맨 선 + 캡션을 그려요

        # —— tip_length는 생성 시 주어지고; get_tip()이 팁 객체를 다시 가져와요 ——
        ln2 = Line([-5.5, 0.75, 0], [0.5, 0.75, 0], color=RED, stroke_width=7, tip_length=0.6)   # 생성 시 tip_length를 줘요
        c2 = Text("tip_length=0.6 + add_tip() + get_tip()", font_size=20, color=GREY_B)
        c2.next_to(ln2, DOWN, buff=0.15)   # 캡션은 아래에 있어요
        win.play(Create(ln2), run_time=0.5)   # 먼저 맨 선을 그려요
        win.play(ln2.animate.add_tip(), run_time=0.5)   # tip_length=0.6으로 팁을 설치해요
        tip = ln2.get_tip()   # 방금 설치한 팁을 다시 가져와요 (get_tip은 인자를 받지 않아요)
        win.play(tip.animate.set_color(YELLOW), FadeIn(c2), run_time=0.4)   # 팁을 노란색으로 칠해서 가져왔음을 증명해요

        # —— at_start: 시작 끝에 팁을 설치해요 ——
        ln3 = Line([-5.5, -0.5, 0], [0.5, -0.5, 0], color=GREEN, stroke_width=7)   # 시작점은 왼쪽에 있어요
        c3 = Text("add_tip(at_start=True)", font_size=22, color=GREY_B).next_to(ln3, DOWN, buff=0.15)
        win.play(Create(ln3), run_time=0.4)   # 먼저 맨 선을 그려요
        win.play(ln3.animate.add_tip(at_start=True), FadeIn(c3), run_time=0.5)   # 왼쪽 끝에 팁을 설치해요

        # —— tip=: 미리 만들어진 팁 인스턴스를 직접 전달해요 ——
        ln4 = Line([-5.5, -1.75, 0], [0.5, -1.75, 0], color=TEAL, stroke_width=7)   # 사각형 팁을 설치하려고 해요
        c4 = Text("add_tip(tip=ArrowSquareTip(...))", font_size=18, color=GREY_B)
        c4.next_to(ln4, DOWN, buff=0.15)   # 캡션은 아래에 있어요
        win.play(Create(ln4), run_time=0.4)   # 먼저 맨 선을 그려요
        win.play(ln4.animate.add_tip(tip=ArrowSquareTip(length=0.42)), FadeIn(c4), run_time=0.5)   # 미리 만들어진 사각형 팁 인스턴스를 설치해요

        # —— 어떤 호도 팁을 가질 수 있어요 (호의 꼬리에 화살촉) ——
        arc = Arc(radius=1.1, start_angle=-PI / 4, angle=PI / 2, color=YELLOW, stroke_width=7)
        arc.shift([4.6, 1.0, 0])   # 오른쪽 위의 호
        c5 = Text("arc.add_tip(tip_length=0.3)", font_size=22, color=GREY_B).move_to([4.6, -0.6, 0])
        win.play(Create(arc), run_time=0.5)   # 먼저 호를 그려요
        win.play(arc.animate.add_tip(tip_length=0.3), FadeIn(c5), run_time=0.5)   # 호의 꼬리에 팁 + 캡션을 설치해요
        win.play(Wait(0.6))   # 0.6초 멈춰요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 처음 네 줄은 `add_tip`을 사용하는 네 가지 방법을 순서대로 보여줘요.

- 맨 선에는 팁이 없어요.
- 생성 시 길이 `0.6`으로 고정된 팁 (`get_tip()`이 이를 가져와 노란색으로 칠해서, "가져왔음"이 눈에 보여요).
- `at_start=True`는 팁을 반대쪽 끝에 설치해요.
- `tip=ArrowSquareTip(...)`은 미리 만들어진 인스턴스를 설치해요.

오른쪽은 "팁이 선에만 속하지 않는다"는 것을 보여줘요: `Arc`가 꼬리에 팁을 달고, 캡션에 `tip_length=0.3`이 표시돼요.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tips_base.mp4" controls width="560"></video>

> 참고:
>
> - `get_tip()`은 **인자를 받지 않아요** (`get_tip(0)`이라고 쓰는 오래된 참조는 틀렸어요); 모든 팁을 가져오려면 `get_tips()`를 사용하세요.
> - `tip=`은 **인스턴스**를 받고 `tip_shape=`은 **클래스**를 받아요 — `tip_shape=ArrowSquareTip`처럼 괄호 없이 쓰고, `tip=ArrowSquareTip(length=0.42)`처럼 괄호와 함께 써요.
> - 생성 시의 `tip_length`와 `add_tip(tip_length=)`이 둘 다 나타나면, 후자가 우선해요.
> - `Line`은 기본적으로 팁이 없이 맨몸이에요; `Arrow`가 팁을 기본으로 가지고 있는 객체예요 — `Line`에 저절로 팁이 나타나길 기다리지 마세요.

### 일곱 가지 팁 모양: tip_shape의 유효한 값

```python
StealthTip(fill_opacity=1, stroke_width=3, length=0.175, start_angle=PI, **kwargs)
ArrowTriangleTip(fill_opacity=0, stroke_width=3, length=0.35, width=0.35, start_angle=PI, **kwargs)
ArrowTriangleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowCircleTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowCircleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowSquareTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowSquareFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `fill_opacity` | `float` | 속이 빈 경우 `0` / 채워진 경우 `1` | 채워졌는지 여부; 참고로 `StealthTip`은 기본적으로 **채워져** 있어요 (`1`) |
| `stroke_width` | `float` | 속이 빈 경우 `3` / 채워진 경우 `0` | 획 두께, 채움과 상보적이에요 |
| `length` | `float` | `0.35` (`StealthTip`은 `0.175`) | 팁 길이; 채워진 버전에서는 `**kwargs`를 통해 전달돼요 (검증됨: `ArrowTriangleFilledTip(length=0.5)`이 효과가 있어요) |
| `width` | `float` | `0.35` | 팁 폭; `ArrowTriangleTip`만 명시적으로 나열하고, 다른 모양은 "길이와 폭이 같음"이거나 `**kwargs`를 통해 받아요 |
| `start_angle` | `float` | `PI` | 팁 방향 (라디안); **변경하지 마세요** |

> **반환값**: 팁 클래스 자체 (`ArrowTip`의 서브클래스; `ArrowTip`은 `VMobject`를 상속해요). 일곱 가지는 쌍으로 제공돼요 — 속이 빈 버전은 `fill_opacity=0 + stroke_width=3`이고 채워진 버전은 `fill_opacity=1 + stroke_width=0`이에요; 유일한 예외는 `StealthTip`인데, 짝이 되는 속이 빈 버전이 없고, 채워진 상태로 제공되며 더 짧고 작아요.

#### 예제: 일곱 가지 팁을 줄별로 비교

동일한 매개변수(`buff=0`, `stroke_width=6`)를 가진 일곱 개의 파란 화살표로, 각각 `tip_shape=`만 바꾸고, 클래스 이름이 오른쪽에 나열돼요. `tip_shape`은 **클래스**를 받는다는 점에 주의하세요 (괄호 없이); `StealthTip`은 짧은 채워진 팁이고, 세 개의 `Arrow*Tip` 그룹은 각각 속이 빈 버전과 채워진 버전을 짝지어요.

```python
from real_time_manim import Scene, Arrow, Text, \
    StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip, \
    ArrowCircleTip, ArrowCircleFilledTip, ArrowSquareTip, ArrowSquareFilledTip, \
    YELLOW, GREY_B, UP, RIGHT, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipShapesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩해요
        title = Text("02b-7 tip shapes (tip_shape=...)", font_size=30, color=YELLOW)
        title.to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 써요

        names = ["StealthTip", "ArrowTriangleTip", "ArrowTriangleFilledTip",
                 "ArrowCircleTip", "ArrowCircleFilledTip",
                 "ArrowSquareTip", "ArrowSquareFilledTip"]   # 일곱 가지 팁 클래스 이름
        shapes = [StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
                  ArrowCircleTip, ArrowCircleFilledTip,
                  ArrowSquareTip, ArrowSquareFilledTip]   # 일곱 가지 클래스 자체 (인스턴스가 아닌 클래스를 전달해요)
        ys = [2.6, 1.7, 0.8, -0.1, -1.0, -1.9, -2.8]   # 일곱 줄의 y 좌표
        for name, shape, y in zip(names, shapes, ys):   # 줄별로 그려요: 화살표 + 오른쪽에 클래스 이름
            a = Arrow([-5.2, y, 0], [2.2, y, 0], buff=0, stroke_width=6,
                      tip_shape=shape)   # tip_shape은 괄호 없이 "클래스"를 받아요
            lab = Text(name, font_size=22, color=GREY_B).next_to(a, RIGHT, buff=0.3)
            win.play(Create(a), FadeIn(lab), run_time=0.45)   # 화살표 + 클래스 이름 캡션을 그려요
        win.play(Wait(0.6))   # 0.6초 멈춰요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: `zip`은 세 개의 리스트 — 클래스 이름, 클래스, y 좌표 — 를 나란히 놓고 일곱 줄을 순회해요; 각 줄은 `tip_shape=`만 변수인 동일한 매개변수의 파란 화살표이고, 클래스 이름이 오른쪽에 고정돼요. 한눈에 비교할 수 있어요: `StealthTip`은 채워져 있고 팁이 가장 짧아요; 삼각형 / 원 / 사각형 그룹은 각각 속이 빈 버전(가는 획)을 위에, 채워진 버전(단단한)을 아래에 배치해요.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tip_shapes.mp4" controls width="560"></video>

> 참고: `tip_shape=`은 **인스턴스가 아닌 클래스**를 받아요 — `tip_shape=ArrowSquareTip()`처럼 괄호를 쓰면 `tip=ArrowSquareTip(...)`으로 바꿔야 해요. `Arrow`의 기본 팁을 다른 모양으로 바꾸려면 그냥 `Arrow(..., tip_shape=...)`을 쓰면 돼요 (이 예제가 정확히 그렇게 해요); 스타일을 대량으로 바꿀 때는 `tip_shape`을 변수에 저장해서 전달하는 것이 가장 번거롭지 않아요.

---

관련: [선과 화살표](02-Lines-and-Arrows.md) · [각도와 콜아웃 상자](04-Angles-and-Callout-Boxes.md) · [VMobject 스타일](07-VMobject-Styles.md)