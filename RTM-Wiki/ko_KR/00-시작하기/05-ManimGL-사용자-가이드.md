# ManimGL 사용자 가이드

이전에 **ManimGL**(3b1b의 대화형 `manimgl` 버전)로 애니메이션을 작성해 본 적이 있다면, 이 페이지는 해당 함수들을 real-time-manim 대응 항목에 매핑합니다. RTM은 manimGL과 같은 **실시간 렌더링 엔진**이지만(manimGL은 OpenGL을 사용하고 RTM은 Vulkan을 사용하며 약 1.9–2.8배 더 빠름), 상호작용 모델은 완전히 다릅니다. RTM에는 **`manimgl` 명령줄, 애니메이션 중간의 `embed`, 실시간 코드 리로드가 없습니다** — 상호작용은 "프레임 미리보기 창"으로 대체됩니다.

## 함수 매핑 표

| ManimGL | RTM | 비고 |
| --- | --- | --- |
| `manimgl scene.py` (창을 띄우고 애니메이션을 재생합니다) | 스크립트의 `construct`를 직접 실행하거나 `FramePreview(S).run()`을 사용합니다. | RTM에서는 `construct` 내부의 `MLWindow`가 창을 생성합니다. |
| `manimgl scene.py -w` (비디오를 씁니다) | `fast_record_scene(S, out_path="out.mp4")` | 오프라인 고속 렌더링, 프레임 정확 |
| `manimgl scene.py -w -o` (쓰기 후 자동 열기) | mp4를 직접 엽니다. | 자동 열기 없음 |
| `-l / -m / -h` 품질 플래그 | 없음 | RTM에는 등급이 없습니다: 기본 1920×1080@60이며, `MLWindow(w, h, fps=)` 또는 `fast_record_scene(..., width=, height=, fps=)`로 다른 크기/프레임 레이트를 선택하세요 |
| `self.embed()` (애니메이션 중간에 Python REPL로 진입) | 없음 | "프레임에서 멈추려면" `FramePreview` 스크러빙을 사용하세요. |
| `self.wait()` 팝업 입력 상자 | `FramePreview`의 `p` (재생) / `s` (PNG 저장) / `q` (종료) | 씬 내 입력 상자 없음 |
| `self.wait(stop_condition=...)` | `win.play(Wait(..., stop_condition=...))` | 유지됨; 하지만 정방향 재생 중에만 적용됩니다 (스크러빙 시에는 안전하지 않음) |
| 라이브 코드 리로드 (라이브 편집) | 없음 | 편집한 다음 스크립트를 다시 실행하세요. |
| `%%manim -w` IPython 매직 | 없음 | 매직 없이 스크립트를 직접 실행하세요. |
| `config.renderer = "opengl"` | 없음 | RTM은 항상 Vulkan입니다; 선택지 없음 |
| `-s, --skip_animations` (끝으로 점프) | `FrameServer.save_frame(fs.duration, path)` | 마지막 프레임을 포함한 모든 프레임을 O(1)에 |
| `gui` 패널 (pyqt 위젯) | 없음 | 유일한 컨트롤 바는 프레임 미리보기(텍스트 상자 / 슬라이더)입니다. |
| `self.add_sound(...)` | 동일한 이름 | 작동함; `gain`은 **dB** 단위입니다. |
| `from manimlib import *` | `from real_time_manim import *` | RTM의 네임스페이스는 manimGL의 `manimlib`가 아닌 **ManimCE 0.21.0**입니다 — 클래스와 애니메이션 이름은 대부분 동일하며, 세부 사항이 다를 경우 CE를 따릅니다. |

## 최소 씬 형태

manimGL에서는 `construct`가 `self.play(...)`를 직접 호출합니다; RTM에서는 창 객체가 하나 더 있습니다:

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다 (기본 1920×1080@60; w, h, fps=로 다른 값 선택)
        win.scene = self   # 씬을 창에 바인딩합니다 (필수)
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # 1.0초 동안 원을 페이드 인합니다
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # 원을 오른쪽으로 이동합니다
        win.play(Wait(0.5))   # 0.5초 대기합니다
        win.close()   # 창을 닫습니다 (필수, 그렇지 않으면 비디오가 디스크에 저장되지 않습니다)

fast_record_scene(MyScene, "my_scene.mp4")# 프로젝트 디렉토리에 my_scene.mp4로 내보냅니다
```

manimGL에서와 마찬가지로 애니메이션은 `alpha`(시간)의 순수 함수이므로 모든 프레임을 즉시 계산할 수 있습니다 — 진입점이 "코드 리로드 + `embed`"에서 [프레임 미리보기](03-녹화-방법.md) 스크러버로 바뀌었을 뿐입니다.

## 오류 매핑

| 수행한 작업 | 나타나는 현상 | 해결 방법 |
| --- | --- | --- |
| `import real_time_manim` 전에 `import manimlib` 또는 `import manim` | `RuntimeWarning` (클래스 정체성이 외부 사본에서 옴) | 항상 `real_time_manim`을 먼저 임포트하세요. |
| `self.embed()` / `interactive_embed`를 사용함 | 속성이 존재하지 않음 | `FramePreview`를 사용하여 프레임을 찾으세요. |
| `win.scene = self`를 잊음 | `RuntimeError: win.play() called before the scene was bound...` | `construct` 내부에서 바인딩하세요. |
| `win.close()`를 잊음 | 빈/불완전한 출력 파일 | 끝에서 `win.close()`를 호출하세요. |
| `play`에 베어 Mobject를 전달함 | `TypeError: Unexpected argument ... passed to MLWindow.play()` | `FadeIn`/`Create`로 감싸거나 먼저 `self.add(...)`를 사용하세요. |
| manimGL의 `manimlib` 전용 클래스를 사용함 | 임포트 불가능하거나 다르게 동작함 | ManimCE 0.21.0의 클래스 이름을 작성하세요 (RTM의 네임스페이스가 그것임). |

---

관련 항목: [빠른 시작](02-빠른-시작.md) · [녹화 방법](03-녹화-방법.md) · [ManimCE 사용자 가이드](04-ManimCE-사용자-가이드.md)