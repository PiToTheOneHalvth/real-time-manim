# Scene.play / wait / pause / wait_until 매개변수

모든 애니메이션을 구동하는 진입점입니다. RTM의 씬은 manim의 렌더러를 사용하지 않습니다. 재생은 일관되게 `win.play(...)`로 작성하며, 대기를 위해서는 `win.play(Wait(...))` 형식이 권장됩니다.

## 매개변수

### `Scene.play` (RTM 형식: `win.play(...)`)

```python
Scene.play(*anims, subcaption=None, subcaption_duration=None, subcaption_offset=0, **kwargs)
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*anims` | `Animation` / `.animate` 빌더 | — | **여러 애니메이션 객체**가 될 수 있으며(병렬로 재생되며, 총 지속 시간 = 가장 큰 `run_time`), 또는 `.animate` 빌더일 수 있습니다. **베어 메서드는 허용되지 않습니다**(`win.play(sq.shift, RIGHT)`는 `TypeError`를 발생시킵니다). 또한 베어 mobject도 허용되지 않습니다 |
| `subcaption` | `str \| None` | `None` | 플레이 수준 자막: RTM의 `win.play`는 자막 텍스트를 메모리에 수집하고, `subcaption_duration`과 짝을 이룹니다. 녹화가 끝나면 `export_srt()`가 mp4 옆에 `.srt`를 자동으로 작성합니다(시연은 [자막과 소리](../../01-Scenes-and-Cameras/Scenes/04-Subcaptions-and-Sound.md) 참조). `Scene.add_subcaption`을 직접 호출하면 동일한 저장소에 기록되며 `.srt`에도 들어갑니다(2026-10-19 검토, `tests/test_wiki_marked_gaps.py`) |
| `subcaption_duration` | `float \| None` | `None` | 각 자막이 유지되는 시간(초)입니다 (`subcaption`과 함께 사용; 이 페이지에는 비디오 없음) |
| `subcaption_offset` | `float` | `0` | 애니메이션 시작 기준 자막 오프셋(초)입니다 (위와 동일) |
| `**kwargs` | `Any` | — | 효과가 있는 키워드: `run_time=`은 이 play의 **모든** 애니메이션 지속 시간을 재정의하고, `rate_func=`은 속도 곡선을 재정의합니다(각 애니메이션 인스턴스에 setattr). 그리고 `path_arc=` / `path_arc_axis=` / `path_arc_centers=` / `path_func=` (2026-10-17부터; manim의 `apply_*`가 `play(...)`를 통해 호 각도를 전파합니다). 그 외 키워드(예: play 수준 `lag_ratio=`)는 **지원되지 않습니다**: 이제 무시되는 대신 명시적 경고(인식되지 않는 항목 + "RTM does not support this parameter")를 출력합니다. 스태거링은 애니메이션 생성자나 `AnimationGroup`에 작성하세요 |

> **반환값**: 없음. 핵심: 하나의 `play`의 총 지속 시간 = `max(anim.run_time)`; 리스트/제너레이터를 한 번에 재생할 수 있습니다: `win.play(*[FadeIn(m) for m in mobs])`.

### `Wait` / `Scene.wait`

```python
# RTM의 대기 애니메이션(real_time_manim.vulkan_bind에서 가져옴); manim의 Wait와 동일한 매개변수
Wait(run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs)

def wait(self, duration=DEFAULT_WAIT_TIME, stop_condition=None, frozen_frame=None) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | 대기 시간(초)입니다. **전달 가능한 값**: 양수; 권장 형식은 `win.play(Wait(1.2))`이며 `Scene.wait(1.2)`는 동일합니다(내부적으로 `Wait`을 재생) |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | 매 프레임마다 평가: 각 프레임이 그려진 후 한 번 호출됩니다. true가 되면 대기가 일찍 종료됩니다. `frozen_frame=True`와 상호 배타적입니다. 둘 다 지정하면 `ValueError`가 발생합니다. [Play and wait (Scene 장)](../../01-Scenes-and-Cameras/Scenes/03-Play-and-Wait.md) 참조 |
| `frozen_frame` | `bool \| None` | `None` | `True` = 대기 동안 업데이터가 전혀 구동되지 않고 이미지가 고정됩니다; `False` = 평소처럼 프레임 단위로 진행됩니다; `None` (기본값)은 자동으로 결정합니다 — 업데이터가 없으면 고정되고, 있으면 진행됩니다 |

> **반환값**: 없음.

### `Scene.pause` / `Scene.wait_until`

```python
def pause(self, duration=DEFAULT_WAIT_TIME) -> None:
def wait_until(stop_condition, max_time=60) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `duration` (pause) | `float` | `1.0` | `pause` = `wait(..., frozen_frame=True)`: 강제 정지 프레임 일시정지이며, 이 동안 업데이터가 구동되지 않고 이미지가 고정됩니다 |
| `stop_condition` (wait_until) | `Callable[[], bool]` | — | 매 프레임마다 평가됩니다. 조건이 true가 되면 대기가 즉시 종료됩니다(`max_time`에 도달하지 않음). 순방향 재생 중에만 적용되며, 임의 접근 프레임 추출은 여전히 전체 지속 시간을 렌더링합니다 |
| `max_time` | `float` | `60` | 대기의 상한입니다. `stop_condition`이 일찍 true가 되면 이 지속 시간에 도달하지 않습니다 |

> **반환값**: 없음.

#### 예제: win.play의 병렬/재정의 매개변수 및 Wait

하나의 `play`가 여러 애니메이션을 재생합니다. play 수준의 `run_time=1.6` / `rate_func=linear`가 각 애니메이션에 차례로 setattr됩니다. 그런 다음 `win.play(*[FadeIn(m) for m in dots])`로 리스트가 언패킹됩니다. 마지막으로 `win.play(Wait(1.2))`가 1.2초 동안 정지 상태를 유지합니다.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    PURPLE,
    RED,
    RIGHT,
    UP,
    YELLOW,
    Circle,
    Dot,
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
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_02_play_and_wait_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w / h / hidden
        win.scene = self                          # 매개변수 win.scene

        title = Text("02-Scene.play / wait parameters (win.play equivalent)", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # —— 단계 1: 여러 애니메이션과 play 수준 run_time / rate_func를 사용한 하나의 play ——
        l1 = Text("win.play(Create(sq), FadeIn(ci, scale=0.5),", font_size=30, color=GREY_B)
        l2 = Text("         run_time=1.6, rate_func=linear)   # setattr on each", font_size=30, color=GREY_B)
        sig1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 2.4 + DOWN * 2.0)
        ci = Circle(radius=0.68, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 2.4 + DOWN * 2.0)
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.4)
        win.play(
            Create(sq),                          # 매개변수 *anims: Create
            FadeIn(ci, scale=0.5),               # 매개변수 *anims: FadeIn(scale)
            run_time=1.6,                        # 매개변수 **kwargs: run_time (두 애니메이션 모두 1.6초로 늘어남)
            rate_func=linear,                    # 매개변수 **kwargs: rate_func
        )
        win.play(FadeOut(VGroup(sig1, sq, ci)), run_time=0.4)

        # —— 단계 2: 리스트 언패킹: win.play(*[FadeIn(m) for m in dots]) ——
        l3 = Text("win.play(*[FadeIn(m, shift=DOWN) for m in dots])",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        cols = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE]
        dots = VGroup(*[Dot(radius=0.16, color=c).shift(LEFT * 5 + RIGHT * 2 * i + DOWN * 1.9)
                        for i, c in enumerate(cols)])
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(*[FadeIn(m, shift=DOWN) for m in dots])          # 매개변수 *anims (리스트/제너레이터 언패킹)
        win.play(Wait(0.4))
        win.play(FadeOut(VGroup(l3, dots)), run_time=0.4)

        # —— 단계 3: Wait(duration): ≈ Scene.wait(duration) ——
        l4 = Text("win.play(Wait(1.2))   #  ≡  self.wait(1.2)", font_size=30, color=GREY_B)
        l4.to_edge(UP).shift(DOWN * 1.05)
        tr = Triangle(color=ORANGE).scale(0.8).set_fill(ORANGE, 0.5).shift(DOWN * 1.9)
        txt = Text("still for 1.2 seconds", font_size=30, color=GREY_B).next_to(tr, DOWN, buff=0.45)
        win.play(FadeIn(l4, shift=DOWN), FadeIn(tr), FadeIn(txt), run_time=0.4)
        win.play(Wait(1.2))                                        # 매개변수 duration=1.2
        win.play(Wait(0.4))

        win.play(FadeOut(VGroup(title, l4, tr, txt)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_play_and_wait_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-play-and-wait-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

이 코드가 하는 일: 세 단계 —

- ① 하나의 `win.play`가 `Create(sq)`와 `FadeIn(ci, scale=0.5)`를 동시에 수행하고, play 수준의 `run_time=1.6, rate_func=linear`가 두 애니메이션을 1.6초 동안 일정한 속도로 늘립니다(각각에 setattr한 효과).
- ② 리스트 언패킹으로 여섯 개의 색깔 점이 동시에 페이드 인됩니다(`*anims`는 제너레이터/리스트를 받음).
- ③ 삼각형과 "still for 1.2 seconds" 라벨이 배치되고, `win.play(Wait(1.2))`가 이미지가 전혀 움직이지 않고 1.2초를 대기합니다.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/02-play-and-wait-Parameters.mp4" controls width="560"></video>

> 참고: `win.play(...)`의 키워드 중 `run_time` / `rate_func`는 효과가 있고, `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func`도 효과가 있습니다(2026-10-17부터; manim의 `apply_*`가 이를 통해 호 각도를 전달합니다). 그 외 키워드는 명시적으로 "RTM does not support this parameter" 경고를 출력합니다(더 이상 조용히 무시되지 않음). 경고가 보이면 play 수준에서 실수로 작성했는지 확인하세요.
>
> manim의 `Wait`이 아닌 `real_time_manim.vulkan_bind`의 `Wait`을 사용하세요.

> **2026-10-16 업데이트**:
>
> - play 수준 `subcaption` 매개변수 3개가 연결되었습니다(메모리 수집 + `export_srt()`, 녹화가 끝나면 mp4 옆에 `.srt`를 작성; `Scene.add_subcaption`을 직접 호출하면 동일한 저장소에 기록, 2026-10-19 검토).
> - 인식되지 않는 play 수준 키워드는 이제 무시되는 대신 명시적 경고를 출력합니다.
> - `Scene.pause` (= `wait(..., frozen_frame=True)`, 진정한 정지 프레임)와 `Scene.wait_until` (조건이 매 프레임 평가되고 true가 되면 잘림)이 모두 구현되었습니다.

시연되지 않음:

- `subcaption` / `subcaption_duration` / `subcaption_offset` — 세 play 수준 매개변수는 지원되지만(메모리 수집 + `export_srt`, 녹화가 끝나면 mp4 옆에 `.srt`를 작성) 여기서는 시연하지 않습니다. [자막과 소리](../../01-Scenes-and-Cameras/Scenes/04-Subcaptions-and-Sound.md) 참조; `Scene.add_subcaption`을 직접 호출하면 동일한 저장소에 기록됩니다(2026-10-19 검토).
- `Scene.pause` / `Scene.wait_until` 및 `Wait`의 `stop_condition` / `frozen_frame` — 지원되지만 여기서는 시연하지 않습니다. [Play and wait (Scene 장)](../../01-Scenes-and-Cameras/Scenes/03-Play-and-Wait.md) 참조.
- play 수준 `lag_ratio` — 비디오 없음: RTM의 `win.play`는 `run_time` / `rate_func` 키워드(그리고 2026-10-17부터 `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func`)를 재정의합니다. 잘못 전달하면 "RTM does not support this parameter" 경고를 출력하며(더 이상 조용하지 않음), 스태거링은 애니메이션 생성자나 `AnimationGroup`에 작성해야 합니다.

---

관련: [수명주기와 공통 매개변수](01-Lifecycle-and-Common-Parameters.md) · [.animate 문법](03-animate-Syntax.md) · [Play and wait (Scene 장)](../../01-Scenes-and-Cameras/Scenes/03-Play-and-Wait.md)