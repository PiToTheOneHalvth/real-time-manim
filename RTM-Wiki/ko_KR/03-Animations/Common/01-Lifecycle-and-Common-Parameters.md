# 애니메이션 수명 주기와 공통 생성자 매개변수

모든 애니메이션 클래스(`Create`/`FadeIn`/…)는 `Animation`의 4단계 수명 주기를 상속하며 공통 생성자 매개변수 세트를 공유합니다. RTM의 `win.play(...)`는 이러한 키워드 인수를 받습니다. 이 두 가지를 이해하면 많은 "왜"가 저절로 풀립니다.

## 매개변수

### `Animation` (애니메이션 기본 클래스: 수명 주기 + 공통 생성자 매개변수)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,
          reverse_rate_function=False, name=None, remover=False,
          suspend_mobject_updating=True, introducer=False, use_override=True)
```

모든 애니메이션 객체는 하나의 `win.play(...)` 안에서 네 단계를 거칩니다. **이들을 오버라이드할 필요는 없지만**, 이해하면 많은 "왜"가 설명됩니다:

| 단계 | 시점 | 하는 일 |
| --- | --- | --- |
| `begin()` | 재생 전 1회 초기화 | `starting_mobject = mobject.copy()`를 저장하고, 대상을 만들고, 필요 시 업데이터를 일시 중단합니다(`suspend_mobject_updating=True`일 때) |
| `interpolate(alpha)` | 프레임마다 한 번씩 호출, `alpha` 0 → 1 | 실제 보간; `rate_func`와 `lag_ratio`가 여기서 모두 적용됩니다(`get_sub_alpha()`가 각 서브모브젝트의 진행률을 계산) |
| `finish()` | 재생이 끝날 때 | `interpolate(1)`을 강제하고 업데이터를 복원 |
| `_setup_scene()` / `clean_up_from_scene(scene)` | 시작 전 / 종료 후 | 시작 전 씬에 **introducer**의 모브젝트를 추가합니다; 종료 후 씬에서 **remover**의 모브젝트를 제거합니다 |

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject \| None` | `None` | 애니메이션될 객체; **전달 가능한 값**: 모든 `Mobject`. `None`이면 빈 `Mobject`가 사용됩니다(`Wait`/`Add`가 아닌 경우 보통 하나를 전달합니다) |
| `run_time` | `float` | `1.0` | 전체 애니메이션 지속 시간(초). **전달 가능한 값**: 양수. **RTM 자체 클래스는 생성 시 검증하지 않습니다**(값이 그대로 저장되며 음수/0도 오류가 나지 않음); **ManimCE 버전**은 생성 시 `ValueError("The run_time of Animation cannot be negative...")`를 발생시킵니다(`0`은 오류가 아님). RTM의 대체 검증은 `win.play`에 있습니다: **전체 play의 총 `run_time <= 0`**인 경우 `ValueError`를 발생시킵니다(`window/play.py:_validate_play_run_time`, CE의 `Scene.validate_run_time`과 일치). 그리고 한 프레임보다 작은 양수 값은 경고와 함께 한 프레임으로 올립니다 |
| `lag_ratio` | `float` | `0.0` | 서브모브젝트 지연 비율: 서브모브젝트 `i`의 진행률 = `alpha*full_length - i*lag_ratio`에 적용된 `rate_func`, 여기서 `full_length = (n-1)*lag_ratio + 1`; 전체 지속 시간은 바뀌지 않고 `n`개의 서브모브젝트 사이에서만 재분배됩니다 |
| `rate_func` | `Callable` | `smooth` | 레이트 함수, "진행률 ↔ 시간" 매핑을 결정합니다. **전달 가능한 값**: `linear`, `smooth`, `there_and_back`, `rush_into`, `rush_from`, `double_smooth`, `exponential_decay`, … (참고: [레이트 함수](../../08-Utilities/02-Rate-Functions.md)) |
| `reverse_rate_function` | `bool` | `False` | `True`는 레이트 함수를 반대로 뒤집습니다("되감기" 느낌). `remover`/`introducer`로는 **권장하지 않음**: 이 두 플래그는 바뀌지 않습니다 |
| `name` | `str \| None` | `None` | 렌더링 로그에 표시되는 이름, 기본값은 `<class name>(<Mobject name>)`입니다. **변경을 권장하지 않음**: 로그에만 영향을 주며 이미지는 변하지 않습니다 |
| `remover` | `bool` | `False` | `True`이면 재생이 끝날 때 씬에서 모브젝트를 제거합니다 |
| `introducer` | `bool` | `False` | `True`이면 재생 전에 씬에 모브젝트를 추가합니다 |
| `suspend_mobject_updating` | `bool` | `True` | 애니메이션 동안 모브젝트 자체 업데이터를 일시 중단합니다(업데이터가 보간을 덮어쓰지 않도록). **변경을 권장하지 않음**: 업데이터가 없는 모브젝트에서는 두 값 모두 동일한 이미지를 만듭니다 |
| `use_override` | `bool` | `True` | 모브젝트의 타입이 `override_animation`으로 이 애니메이션 클래스를 오버라이드한 경우 오버라이드된 버전을 사용할지 여부. 오버라이드 메커니즘은 연결되어 있습니다(`Animation.__new__`가 오버라이드 레지스트리를 참조하고, `animation_override_for`는 네임스페이스 간 동일 이름 폴백을 지원하며, `False`는 원래 애니메이션 클래스를 유지합니다). **변경을 권장하지 않음**: 일상적으로 필요하지 않습니다 |

> **반환값**: `Animation` 인스턴스; 바로 `win.play(...)`에 전달하세요.

### `Animation.set_default`

```python
@classmethod
def set_default(cls, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | 일괄적으로 오버라이드할 기본값들(예: `run_time=2, rate_func=linear`); **전달 가능한 값**: 위 표의 모든 생성자 매개변수. 전역적으로 적용되며 라이브러리 코드에서는 **변경을 권장하지 않음**; 인자 없이 `set_default()`를 호출하면 원래 기본값이 복원됩니다 |

> **반환값**: 없음(해당 애니메이션 클래스의 생성자 기본값을 제자리에서 수정합니다).

### `set_rate_func` (체인 메서드)

```python
def set_rate_func(self, rate_func: Callable[[float], float]) -> "Animation":
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | — | 새 레이트 함수(예: `linear`). `self`를 반환하므로 체이닝이 계속됩니다 |

> **반환값**: `self` (`rate_func`을 제자리에서 변경하고 자신을 반환합니다). `set_run_time` / `get_run_time` / `get_rate_func` / `set_name` / `is_introducer` / `is_remover` / `copy`와 같은 체인 메서드는 RTM 자체 `Animation`에 모두 구현되어 있습니다(테스트 `tests/test_gap_wait_timeline.py`).

#### 예제: 애니메이션 공통 생성자 매개변수를 하나씩

생성자 매개변수를 하나씩 명시적으로 전달합니다: `run_time` / `lag_ratio` / `rate_func` / `reverse_rate_function` / `introducer` / `remover`, 그리고 `set_default` 일괄 기본값과 `set_rate_func` 체인 메서드까지.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Rotate,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_Lifecycle_and_Common_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w / h / hidden
        win.scene = self                          # 매개변수 win.scene

        title = Text("01-Animation lifecycle and common parameters", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # —— 화면의 시그니처: 모든 애니메이션이 공유하는 생성자 매개변수 ——
        s1 = Text("Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,", font_size=28, color=GREY_B)
        s2 = Text("           reverse_rate_function=False, name=None, remover=False,", font_size=28, color=GREY_B)
        s3 = Text("           introducer=False, use_override=True)", font_size=28, color=GREY_B)
        sig = VGroup(s1, s2, s3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.0)
        win.play(FadeIn(sig, shift=DOWN), run_time=0.5)

        # —— 1단계: run_time + rate_func ——
        l1 = Text("Create(sq, run_time=1.4, rate_func=linear)", font_size=30, color=GREY_B)
        l1.next_to(sig, DOWN, buff=0.35)
        sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.4 + DOWN * 2.4)
        ci = Circle(radius=0.62, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.4)
        tri = Triangle(color=ORANGE).scale(0.75).set_fill(ORANGE, 0.5).shift(RIGHT * 3.4 + DOWN * 2.4)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.4)
        win.play(Create(sq, run_time=1.4, rate_func=linear))    # 매개변수 run_time / rate_func

        # —— 2단계: lag_ratio: 글리프별로 나뉘어 쓰기 ——
        win.play(FadeOut(l1), run_time=0.3)
        l2 = Text("Write(txt, lag_ratio=0.5, run_time=1.6)", font_size=30, color=GREY_B)
        l2.next_to(sig, DOWN, buff=0.35)
        txt = Text("lag_ratio", font_size=40, color=YELLOW).shift(DOWN * 2.4)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.4)
        win.play(Write(txt, lag_ratio=0.5, run_time=1.6))       # 매개변수 lag_ratio (글리프가 하나씩 쓰임)
        win.play(FadeOut(VGroup(l2, txt)), run_time=0.3)

        # —— 3단계: introducer / remover: 씬 진입/퇴장을 위한 두 수명 주기 훅 ——
        l3 = Text("FadeIn(sq2, introducer=True) / FadeOut(sq2, remover=True)",
                  font_size=30, color=GREY_B).next_to(sig, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.5).shift(DOWN * 2.4)
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(FadeIn(sq2, introducer=True, shift=UP, run_time=0.9))   # 매개변수 introducer
        win.play(Wait(0.3))
        win.play(FadeOut(sq2, remover=True, run_time=0.9))               # 매개변수 remover

        # —— 4단계: reverse_rate_function: 되감기 ——
        win.play(FadeOut(l3), run_time=0.3)
        l4 = Text("Rotate(tri, PI/2, reverse_rate_function=True)", font_size=30, color=GREY_B)
        l4.next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.4)
        win.play(Rotate(tri, PI / 2, reverse_rate_function=True,
                        run_time=1.2, rate_func=linear))        # 매개변수 reverse_rate_function (PI/2에서 0으로 되감음)
        win.play(FadeOut(l4), run_time=0.3)

        # —— 5단계: set_default 일괄 기본값 + set_rate_func 체인 메서드 ——
        l5 = Text("Rotate.set_default(run_time=1.2, rate_func=linear)", font_size=30, color=GREY_B)
        l6 = Text("  ->  win.play(Rotate(ci, PI/2))   # 1.2s linear from the defaults", font_size=28, color=GREY_B)
        l7 = Text("rot.set_rate_func(linear)  # chained method on RTM's Animation", font_size=28, color=GREY_B)
        sig5 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.4)
        Rotate.set_default(run_time=1.2, rate_func=linear)      # Animation.set_default(**kwargs)
        win.play(Rotate(ci, PI / 2))                            # 매개변수 run_time=1.2 / rate_func=linear (기본값에서)
        Rotate.set_default()                                    # 인자 없이 호출하면 기본값 복원
        rot = Rotate(ci, -PI / 2, run_time=0.8)
        rot.set_rate_func(linear)                               # set_rate_func 메서드
        win.play(rot)

        win.play(FadeOut(VGroup(title, sig, sq, ci, tri, sig5)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Lifecycle_and_Common_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Lifecycle-and-Common-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

이 코드가 하는 일: 제목과 전체 `Animation(...)` 시그니처를 쓰는 것으로 시작한 후 다섯 단계로 시연합니다 —

- ① `Create(sq, run_time=1.4, rate_func=linear)` — 기본값이 아닌 지속 시간과 일정한 속도;
- ② `Write(txt, lag_ratio=0.5, run_time=1.6)` — 글리프별로 엇갈리게, 글자 하나씩 쓰여짐;
- ③ `FadeIn(sq2, introducer=True)` / `FadeOut(sq2, remover=True)` — 씬 진입 및 퇴장을 위한 두 훅을 살펴봄;
- ④ `Rotate(tri, PI/2, reverse_rate_function=True)` — 끝점에서 되돌아 회전;
- ⑤ `Rotate.set_default(run_time=1.2, rate_func=linear)`이 이후의 `Rotate(ci, PI/2)`가 인자 없이 1.2초 동안 선형으로 실행되도록 만듦; 마지막에 `set_default()`가 기본값을 복원하고 `set_rate_func(linear)`가 비교를 위해 수동으로 레이트 함수를 변경.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/01-Lifecycle-and-Common-Parameters.mp4" controls width="560"></video>

> 참고:
>
> - `FadeOut`는 내부적으로 `remover=True`를 고정합니다(전달하든 안 하든 차이가 없습니다).
> - `FadeIn`의 `introducer`는 RTM에서 **고정되지 않습니다**: 기본값은 `False`이며 명시적인 `introducer=True`가 허용됩니다. "모든 애니메이션에서 introducer/remover"를 시연하려면 `Create`나 커스텀 애니메이션에 전달하는 것이 더 확실합니다.
> - `set_default`는 클래스 수준의 전역 스위치이므로 사용 후 복원하는 것을 잊지 마세요.

시연되지 않은 항목:

- `name` — repr/렌더링 로그에만 영향을 주며 이미지는 변하지 않습니다;
- `suspend_mobject_updating` — 영상 없음: 업데이터가 없는 모브젝트에서는 True/False가 동일한 이미지를 만듭니다;
- `use_override` — 오버라이드 메커니즘이 연결되어 있지만(`override_animation` 레지스트리 + 네임스페이스 간 동일 이름 폴백을 지원하는 `animation_override_for`, `use_override=False`는 원래 클래스 유지), 시연되지 않았습니다: 커스텀 Mobject 하위 클래스가 필요하며 눈에 보이는 매개변수 차이가 없습니다;
- `set_run_time` / `set_name` / `get_run_time` / `get_rate_func` / `is_introducer` / `is_remover` / `copy` — 구현됨(테스트 `tests/test_gap_wait_timeline.py`), 시연되지 않음: 순수 속성 접근이라 이미지 차이가 없습니다.

---

관련: [play와 wait 매개변수](02-play-and-wait-Parameters.md) · [.animate 구문](03-animate-Syntax.md) · [Fade 계열](../Fades/01-The-Fade-Family.md)