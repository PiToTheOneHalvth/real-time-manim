# 특수 등장: Broadcast

매뉴얼의 "7.4 특수 등장" 섹션은 여기서 단 하나의 클래스 `Broadcast`만 다룹니다: 이 클래스는 초점에서 사본들을 고리별로 퍼뜨려 레이더/소나 파급 효과를 만듭니다.

검증된 렌더러블 — `Broadcast`는 RTM 자체 애니메이션 내보내기 목록에 없습니다; 샘플들은 RTM 타임라인을 통해 렌더링된 manim 자체의 `Broadcast`를 사용하며, RTM의 `_spec.Broadcast` 패치가 이를 작동하게 합니다. 두 매개변수 세트는 각각 자체 클립을 가지고 있습니다.

## 매개변수

### Broadcast

```python
Broadcast(mobject, focal_point=ORIGIN, n_mobs=5, initial_opacity=1, final_opacity=0,
          initial_width=0.0, remover=True, lag_ratio=0.2, run_time=3, **kwargs)
```

`Broadcast(LaggedStart) ← AnimationGroup`을 상속하며, `animation/specialized.py`에서 가져옵니다. `focal_point`에서 **`n_mobs`개의 모양 사본을 고리별로 퍼뜨립니다**: 각 사본은 `initial_width`에서 원래 크기로 `Restore`되면서 불투명도가 `initial_opacity`에서 `final_opacity`로 변합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 방송되는 모양입니다 (내부적으로 `n_mobs`번 복사되며 원본은 영향받지 않습니다). **허용** `Circle`, `Dot`와 같은 모든 벡터 객체 |
| `focal_point` | `Sequence[float]` | `ORIGIN` | 방출 중심입니다. **허용** 좌표점 — 키워드와 위치 인자 값 모두 엄격하게 적용됩니다 (2026-10-16 수정: 명시적인 `focal_point=ORIGIN`은 매뉴얼의 의미를 제공하며, 위치 형식 `Broadcast(mob, ORIGIN, 3)`은 더 이상 `TypeError`를 발생시키지 않습니다). 전달되지 않으면 RTM 패치는 여전히 mobject의 중심을 사용합니다 (기존 차이점; 기존 렌더링이 변경되지 않도록 기본값은 그대로 둡니다; 두 샘플 모두 명시적으로 전달합니다) |
| `n_mobs` | `int` | `5` | 사본 수 |
| `initial_opacity` | `float` | `1` | 시작 불투명도 (0–1) |
| `final_opacity` | `float` | `0` | 종료 불투명도 (0–1) |
| `initial_width` | `float` | `0.0` | 시작 너비 (`0`은 점에서 시작하고, `0.2`는 작은 원에서 시작합니다) |
| `remover` | `bool` | `True` | 완료 시 사본 제거 |
| `lag_ratio` | `float` | `0.2` | 고리 간 지연 비율 (값이 클수록 더 "하나씩 차례로" 나타납니다) |
| `run_time` | `float` | `3` | 총 지속 시간 |
| `**kwargs` | `Any` | — | `LaggedStart`/`AnimationGroup`으로 전달됩니다 (예: `rate_func`) |

> **반환값**: `Animation` (재생하려면 `play`에 전달). `LaggedStart`에 의존합니다 — RTM도 마찬가지로 manim 자체 클래스를 사용하여 렌더링합니다 (측정은 [합성](../구성/01-AnimationGroup-및-지연-비율-LaggedStart-LaggedStartMap.md)에서 참조).

#### 예제: 초점에서 투명도로 퍼지는 6고리 레이더 파동

청록색 고리가 6번 복사됩니다; 사본들은 작은 원에서부터 지연 방식으로 확대되며 페이드 아웃되어, 고리마다 파동이 바깥으로 퍼져 나가는 것을 보여줍니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # manim 창 "self"를 RTM 창 "win"에 바인딩
        title = Text("03-Broadcast", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l1 = Text("Broadcast(ring, focal_point=ORIGIN, n_mobs=6,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.3, run_time=3.7)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        focal = Dot(point=DOWN * 1.4, radius=0.07, color=TEAL_A)   # 방출 중심
        ring = Circle(radius=2.0, color=TEAL_A).move_to(focal)   # 방송되는 고리
        win.play(FadeIn(sig, shift=DOWN), FadeIn(focal), run_time=0.9)   # 라벨과 초점 페이드 인
        win.play(Broadcast(ring, focal_point=focal.get_center(), n_mobs=6,   # 매개변수 "focal_point / n_mobs"
                           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,   # 매개변수 "opacity / initial_width"
                           lag_ratio=0.3, run_time=3.7))   # 매개변수 "lag_ratio / run_time"
        win.play(Wait(1.6))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 프레임 하단의 청록색 초점 위에 큰 고리를 놓고, `Broadcast`가 그것을 6번 복사합니다; 각 사본은 `initial_width=0.2`인 작은 원에서 원래 크기로 확대되고, `lag_ratio=0.3`만큼 지연되며, 불투명도가 1에서 0으로 페이드됩니다 — 고리마다 레이더 파동이 바깥으로 퍼집니다.

`remover=True`는 완료 시 사본을 제거하여 초점만 남깁니다.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast.mp4" controls width="560"></video>

> 참고: `focal_point`가 전달되지 않으면 기본값은 여전히 mobject의 중심입니다 (기존 RTM 차이점, 기존 렌더링이 변경되지 않도록 그대로 둡니다); **명시적인** 값만 매뉴얼의 의미와 일치합니다 — 그리고 이제 키워드와 위치 인자 값 모두 엄격하게 적용됩니다 (두 샘플 모두 키워드로 명시적으로 전달합니다).

#### 예제: 다른 초점, 더 적은 고리, 반투명 마무리를 가진 비교 세트

두 번째 매개변수 세트: 고리 4개, 더 넓은 시작, 40% 불투명도로 마무리, 더 넓은 지연, 그리고 `rate_func=smooth`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastTunedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # manim 창 "self"를 RTM 창 "win"에 바인딩
        title = Text("03-BroadcastTuned", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l1 = Text("Broadcast(ring, focal_point=SPOT, n_mobs=4,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.5, run_time=3.4, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        spot = Dot(point=LEFT * 2.6 + DOWN * 1.4, radius=0.09, color=GREY_B)   # 새로운 방출 중심
        ring = Circle(radius=1.5, color=TEAL_A).move_to(spot)   # 더 작은 고리
        win.play(FadeIn(sig, shift=DOWN), FadeIn(spot), run_time=0.9)   # 라벨과 초점 페이드 인
        win.play(Broadcast(ring, focal_point=spot.get_center(), n_mobs=4,   # 매개변수 "n_mobs=4" (더 적은 고리)
                           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,   # 매개변수 "opacity / initial_width" (반투명 마무리)
                           lag_ratio=0.5, run_time=3.4, rate_func=smooth))   # 매개변수 "lag_ratio / rate_func"
        win.play(Wait(1.6))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 초점이 프레임 왼쪽의 회색 점으로 이동하고, 고리 반지름이 1.5가 되며, 전체 매개변수 세트가 바뀝니다:

- 고리가 4개뿐입니다;
- 시작이 이미 고리 절반 너비입니다 (`initial_width=0.5`);
- 끝에서 40% 불투명도로 멈춥니다;
- 지연이 `lag_ratio=0.5`로 넓혀집니다;
- `rate_func=smooth`.

파문은 더 적고, 더 느리며, 더 '희미합니다'. 나란히 보면, 두 샘플은 위 표의 각 매개변수가 각각 어떤 역할을 하는지 보여줍니다.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast_tuned.mp4" controls width="560"></video>

시연되지 않음: `Broadcast`의 `remover` — 비디오 없음: 끝에서 제거되는 것은 내부 사본들이며, `final_opacity=0`이 되면 화면에서 구별할 수 없습니다. 매뉴얼의 섹션에는 다른 항목이 없습니다.

> **2026-10-16 업데이트**: `focal_point`의 기본값은 여전히 mobject의 중심입니다 (기존 RTM 차이점; 기존 렌더링이 동일하게 유지되도록 기본값은 변경되지 않음), 하지만 명시적인 값은 이제 엄격하게 적용됩니다 — 키워드 `focal_point=ORIGIN`은 매뉴얼의 의미를 제공하고, 위치 형식 `Broadcast(mob, ORIGIN, 3)`은 더 이상 `TypeError`를 즉시 발생시키지 않습니다 (이전에는 충돌했습니다).

---

관련 항목: [AnimationGroup 및 지연 비율](../구성/01-AnimationGroup-및-지연-비율-LaggedStart-LaggedStartMap.md) · [회전 애니메이션](01-회전-애니메이션-Rotate와-Rotating.md)