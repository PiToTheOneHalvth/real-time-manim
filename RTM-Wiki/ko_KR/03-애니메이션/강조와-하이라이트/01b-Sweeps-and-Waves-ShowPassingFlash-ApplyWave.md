# Sweeps and Waves (ShowPassingFlash, ApplyWave)

세 가지 "런닝 라이트 / 교란" 애니메이션: 획을 따라 훑는 빔과, 객체를 가로지르는 파동.

## 매개변수

### `ShowPassingFlash`

```python
ShowPassingFlash(mobject, time_width=0.1, run_time=1.0, remover=True, **kwargs)
```

각 프레임은 획을 따라 훑는 작은 "슬라이딩 빔"만 보여줍니다(점진적으로 그리는 대신). 끝나면 `remover`에 따라 객체가 처리됩니다. 외곽선이나 곡선에 "에너지가 흐르는" 효과를 주기에 좋습니다. **상속:** `ShowPassingFlash(Animation)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | — (필수) | 훑을 벡터 객체 |
| `time_width` | `float` | `0.1` | 전체 획에 대한 빔 길이의 비율 (`1` = 획 하나 전체, `2` = 두 배 길이) |
| `run_time` | `float` | `1.0` | 지속 시간 |
| `remover` | `bool` | `True` | 끝날 때 객체를 씬에서 제거할지 여부. 2026-10-16부터 **명시적으로 `False`를 전달할 수 있습니다** (이전에는 항상 `True`였음): `False`면 객체가 씬에 남고 전체 획이 복원됩니다 |
| `**kwargs` | … | — | `Animation` 공통 매개변수 (`rate_func`, `lag_ratio`, …) |

> **반환값**: `ShowPassingFlash` 인스턴스.

한 줄 예시:

```python
win.play(ShowPassingFlash(RegularPolygon(5, color=DARK_GRAY).scale(2), time_width=0.5))
```

### `ShowPassingFlashWithThinningStrokeWidth`

```python
ShowPassingFlashWithThinningStrokeWidth(vmobject, n_segments=10, time_width=0.1, remover=True, **kwargs)
```

`n_segments`개의 `ShowPassingFlash`를 획 두께와 빔 폭이 점점 줄어들도록 쌓아서 재생하여, "혜성 꼬리가 점점 가늘어지는" 스윕을 만듭니다 (이 클래스에는 **docstring이 없습니다**; 소스에서 조합했습니다). **상속:** `ShowPassingFlashWithThinningStrokeWidth(AnimationGroup)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — (필수) | 훑을 벡터 객체 |
| `n_segments` | `int` | `10` | 세그먼트 수 |
| `time_width` | `float` | `0.1` | 시작 빔 폭 |
| `remover` | `bool` | `True` | 끝날 때 제거할지 여부 |
| `**kwargs` | … | — | 각 세그먼트의 `ShowPassingFlash`로 전달됩니다 (해당 `time_width`는 먼저 꺼내짐) |

> **반환값**: `ShowPassingFlashWithThinningStrokeWidth` 인스턴스.

한 줄 예시:

```python
win.play(ShowPassingFlashWithThinningStrokeWidth(Circle(stroke_width=8), run_time=2))
```

### `ApplyWave`

```python
ApplyWave(mobject, direction=UP, amplitude=0.2, wave_func=smooth, time_width=1,
          ripples=1, run_time=2, **kwargs)
```

객체를 가로질러 **파동을 보내며**, 포인트 집합을 주기적으로 한 방향으로 변위시킨 후 복원합니다(모양은 완전히 회복됩니다). `ripples`는 마루의 수를, `time_width`는 객체 폭에 대한 파동 길이를 제어합니다. **상속:** `ApplyWave(Animation)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 교란되는 객체 |
| `direction` | `Vector3DLike` | `UP` | 파동이 포인트를 밀어내는 방향 (정규화됨) |
| `amplitude` | `float` | `0.2` | 최대 변위 |
| `wave_func` | `RateFunction` | `smooth` | 단일 마루의 모양 함수 |
| `time_width` | `float` | `1` | 객체 폭에 대한 파동 길이 분율 |
| `ripples` | `int` | `1` | 파동의 수 |
| `run_time` | `float` | `2` | 지속 시간 |
| `**kwargs` | … | — | `Animation` 공통 매개변수. RTM 자체 `ApplyWave`에는 **`apply_function_kwargs`가 없습니다** (`Homotopy` 하위 클래스가 아니므로 해당 kwarg는 `**kwargs`에 흡수되어 효과가 없습니다) |

> **반환값**: `ApplyWave` 인스턴스.

한 줄 예시:

```python
win.play(ApplyWave(Tex("WaveWaveWave").scale(2), ripples=3, amplitude=0.3))
```

#### 예제: ShowPassingFlash / 가늘어지는 혜성 꼬리 / ApplyWave 항목별 시연

페이지 클립은 ShowPassingFlash → ShowPassingFlashWithThinningStrokeWidth → ApplyWave 순서로, 각각 한 세그먼트씩, 모든 매개변수가 화면에 라벨로 표시됩니다.

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    RegularPolygon,
    Scene,
    ShowPassingFlashWithThinningStrokeWidth,
    Text,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    ApplyWave,
    FadeIn,
    FadeOut,
    ShowPassingFlash,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  used by __main__ at the end of the file


class Page_01b_Sweeps_and_Waves(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parameters w=1280 / h=720 / hidden=True
        win.scene = self                          # parameter win.scene

        title = Text("ShowPassingFlash / ApplyWave",
                     font_size=36, color=GREEN).to_edge(UP)   #title uses ASCII only: font fallback stays reliable in both engines
        win.play(Write(title), run_time=1.5)

        # —— step 1: ShowPassingFlash(mobject, time_width, **kwargs) ——
        sig1 = Text("ShowPassingFlash(poly, time_width=0.5, run_time=2.5)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        poly = RegularPolygon(5, color=DARK_GRAY).scale(1.6).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlash(
                poly,                                    # parameter mobject ✓
                time_width=0.5,                          # parameter time_width=0.5 ✓ (default 0.1: the beam covers 50% of the whole stroke)
                run_time=2.5,                            # parameter **kwargs(run_time) ✓
            ),
            run_time=2.5,
        )
        # RTM's version defaults remover to True, removing the mobject from the scene when it finishes, so the pentagon is not FadeOut-ed again
        #(since 2026-10-16 remover can be passed False explicitly, leaving the object in the scene).
        win.play(FadeOut(sig1), run_time=1.0)

        # —— step 2: ShowPassingFlashWithThinningStrokeWidth(
        #                vmobject, n_segments, time_width, remover, **kwargs) ——
        s2a = Text("ShowPassingFlashWithThinningStrokeWidth(", font_size=28, color=GREY_B)
        s2b = Text("    ring, n_segments=12, time_width=0.15,", font_size=28, color=GREY_B)
        s2c = Text("    remover=True, run_time=2.9)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        ring = Circle(radius=1.2, stroke_width=10, color=BLUE).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlashWithThinningStrokeWidth(
                ring,                                    # parameter vmobject ✓
                n_segments=12,                           # parameter n_segments=12 ✓ (default 10)
                time_width=0.15,                         # parameter time_width=0.15 ✓ (default 0.1)
                remover=True,                            # parameter remover=True ✓ (the default, passed explicitly)
                run_time=2.9,                            # parameter **kwargs(run_time) ✓
            ),
            run_time=2.9,
        )
        win.play(FadeOut(sig2), FadeOut(ring), run_time=1.0)

        # —— step 3: ApplyWave(mobject, direction, amplitude, wave_func,
        #                      time_width, ripples, run_time) ——
        s3a = Text("ApplyWave(txt, direction=UP, amplitude=0.35,", font_size=30, color=GREY_B)
        s3b = Text("           wave_func=smooth, time_width=1,", font_size=30, color=GREY_B)
        s3c = Text("           ripples=3, run_time=3.2)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        wtxt = Text("WaveWaveWave", font_size=46, color=YELLOW).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        win.play(
            ApplyWave(
                wtxt,                                    # parameter mobject ✓
                direction=UP,                            # parameter direction=UP ✓ (explicit: the direction the wave pushes)
                amplitude=0.35,                          # parameter amplitude=0.35 ✓ (default 0.2)
                wave_func=smooth,                        # parameter wave_func=smooth ✓ (the shape of a single crest)
                time_width=1,                            # parameter time_width=1 ✓ (the wave-length fraction)
                ripples=3,                               # parameter ripples=3 ✓ (default 1)
                run_time=3.2,                              # parameter run_time=2 ✓
            ),
        )
        win.play(FadeOut(sig3), FadeOut(wtxt), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Sweeps_and_Waves,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Sweeps-and-Waves.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

이 코드가 하는 일: 먼저 제목을 쓰고, 세 세그먼트를 시연합니다.

- 세그먼트 1: 진회색 오각형; `ShowPassingFlash`가 전체 획의 50%를 덮는 빔을 가장자리를 따라 한 번 훑습니다 (1.6초).
- 세그먼트 2: 파란색 링; `ShowPassingFlashWithThinningStrokeWidth`가 획 두께가 줄어드는 12개의 스윕을 쌓아 "가늘어지는 혜성 꼬리"를 만듭니다.
- 세그먼트 3: 노란색 텍스트 "WaveWaveWave"; `ApplyWave`가 아래에서 위로 3개의 마루를 보내고, 끝나면 모양이 완전히 복원됩니다.

각 세그먼트가 끝나면 무대를 비우고; 창은 마지막에 닫힙니다.

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01b-Sweeps-and-Waves.mp4" controls width="560"></video>

> 참고:
>
> - `ShowPassingFlash`의 `remover`는 기본적으로 `True`입니다 (하위 호환성을 위해): 끝나면 객체가 **씬에서 제거됩니다** (예제에서는 기본값을 사용하므로 오각형은 다시 `FadeOut`되지 않습니다); 명시적으로 `remover=False`를 주면 객체가 씬에 남고 전체 획이 복원됩니다 (`_restore_full_stroke`).
> - `ApplyWave`의 `time_width`/`ripples`는 모두 객체의 **폭**에 상대적입니다; 더 넓은 객체에 같은 매개변수를 사용하면 파동이 더 평평해집니다.

시연되지 않음: `ShowPassingFlash`가 끝난 후 "전체 획 복원" (`remover=False`) 동작 — 연결되어 있습니다 (`remover` 매개변수는 2026-10-16에 완성됨, 테스트 `tests/test_gap_indication_fade.py`): `remover=True` (기본값)면 `clean_up_from_scene`이 오각형을 씬에서 제거합니다; 예제는 스윕 자체만 시연하므로 이 페이지에는 아직 `remover=False` 비디오가 없습니다.
관련: [Indicate와 Flash (Indicate, Flash, Blink)](01-Indicate와-Flash-Indicate-Flash-Blink.md), [Circumscribe와 Focus (Circumscribe, FocusOn, Wiggle)](02-Circumscribe와-Focus-Circumscribe-FocusOn-Wiggle.md), [Transform Core](../변환/01-Transform-Core-Turn-A-into-B.md)
