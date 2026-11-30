# LLM과 에이전트 사용하기

real-time-manim은 젊은 프로젝트입니다. 범용 LLM(ChatGPT, Claude 등)의 학습 데이터에는 이에 대한 내용이 거의 없지만, RTM 자체는 **ManimCE의 데이터 모델 + Vulkan 창**이므로 ManimCE를 작성할 수 있는 모델은 이미 작업의 90%를 알고 있습니다. 빠진 부분은 RTM 셸뿐입니다. 이 페이지에서는 그 셸을 모델에 제공하는 방법을 알려드립니다. 올바른 컨텍스트가 주어지면 모델이 작성하는 RTM 코드는 보통 첫 시도에 실행됩니다.

## 1. 모델이 아는 것과 모르는 것

| 이미 알고 있는 것 | 모르는 것 (RTM 특화) |
| --- | --- |
| 모든 ManimCE 클래스, 애니메이션, 색상 (RTM은 ManimCE 0.21.0을 번들로 제공 — 네임스페이스가 동일) | 창 계층: `MLWindow`, `win.play`, `win.scene`, `win.close` |
| Python 작성, 트레이스백 읽기 | RTM에는 **manim CLI가 없음** — `fast_record_scene`을 통해 렌더링 |
| 일반적인 Manim 튜토리얼의 모든 내용 | RTM 규칙: 1920×1080@60 고정, Vulkan, typst 라우팅 |

결론: **ManimCE를 다시 배우게 하지 말고 RTM 계층만 채우세요.** 여기 있습니다.

## 2. 이 컨텍스트 블록을 붙여넣으세요

어떤 모델이든(웹 채팅, Claude Code, Codex — 모두 작동합니다) 첫 번째 요청 전에 이 블록을 붙여넣으세요. 영어가 권장됩니다 — 에이전트용 참조 문서가 영어로 되어 있습니다:

```text
당신은 real-time-manim (RTM) 코드를 작성하고 있습니다. RTM은 ManimCE를 위한 Vulkan 실시간 렌더링 백엔드입니다: ManimCE 0.21.0을 번들로 제공하고 전체 네임스페이스를 다시 내보내므로 모든 ManimCE 클래스/애니메이션이 작동하지만 구동 계층이 다릅니다.

확실한 사실(이에 모순되지 마세요):
- 임포트 이름: real_time_manim (밑줄). 임포트에서 real-time-manim(pip 패키지 이름, 하이픈)을 절대 쓰지 마세요. 항상 real_time_manim을 먼저 임포트하세요.
- manim CLI가 없습니다. Python에서 렌더링하세요:
    fast_record_scene(SceneClass, "out.mp4")   # 오프라인, 창 없음, 프레임 정확
    record_scene(SceneClass, "out.mp4")        # 보이는 창, 실제 시간
- 모든 씬은 construct() 안에서 MLWindow를 생성해야 합니다:
    win = MLWindow(960, 540)   # 크기는 1920x1080으로 강제 보정됩니다
    win.scene = self           # 필수 바인딩
    win.play(...)              # 재생은 self.play가 아니라 창을 통해 이루어집니다
    win.close()                # 필수, 그렇지 않으면 아무것도 플러시되지 않습니다
- 출력은 1920x1080 @ 60fps로 고정됩니다: -ql/-qm 품질 플래그 없음, --fps 없음, 투명 출력 없음, manim.cfg는 대부분 읽히지 않습니다.
- MathTex는 typst 추가 패키지가 설치되어 있으면 Typst를 통해 컴파일됩니다(LaTeX 불필요); Tex는 항상 LaTeX가 필요합니다.
- 참조(코딩 전에 이 순서로 읽으세요): 먼저 RTM-Wiki/agent/README.md, 그 다음 도메인 파일(runtime, scene-camera, mobject, animation-transform, animation-motion, geometry, text, coords-charts, three-d, graph-vector, utils), 그 다음 오류에 대해서는 gotchas.md, 레시피에 대해서는 patterns.md.
```

### 설명

- 첫 줄은 RTM–ManimCE 관계를 설정합니다. 모델은 RTM을 알 수 없는 라이브러리가 아니라 "이미 알고 있는 스택 + 창 계층"으로 취급하게 됩니다;
- "확실한 사실"은 모두 하드 제약 조건입니다([녹화 방법](03-Recording-Methods.md) 및 각 장의 매개변수 표 참조) — 이를 통해 모델이 존재하지 않는 `manim -qh`를 만들어내지 않습니다;
- 마지막 문단은 읽기 목록입니다. 시행착오보다 코딩 전에 참조 자료를 읽는 것이 낫습니다.

## 3. 에이전트 위키를 가리키세요

저장소에는 에이전트용 축약된 참조 자료 전체가 포함되어 있습니다: `RTM-Wiki/agent/`, 00~08장 전체와 오류 카탈로그 및 레시피를 다루는 14개 파일:

| 파일 | 다루는 내용 |
| --- | --- |
| `README.md` | 개요: 사실, 하드 제약 조건, 진입점, 실행 모드, 읽는 순서 (**먼저 읽으세요**) |
| `runtime.md` | 설치, 실행, MLWindow, 녹화, 임의 프레임, Timeline |
| `scene-camera.md` | 씬 생명주기, play/wait, 화면에 추가, 특수 씬, 카메라, 설정 |
| `mobject.md` / `animation-transform.md` / `animation-motion.md` / `geometry.md` / `text.md` / `coords-charts.md` / `three-d.md` / `graph-vector.md` / `utils.md` | 도메인 참조 (이 매뉴얼의 01~08장에 대응) |
| `gotchas.md` | 오류 카탈로그: 오류 → 원인 → 수정 (디버깅 전에 읽으세요) |
| `patterns.md` | 복사하여 붙여넣을 수 있는 레시피: 씬 뼈대, 업데이터, 카메라, 3D, 차트 등 |

두 가지 제공 방법:

1. **에이전트가 저장소 내부에서 실행되는 경우** (Claude Code / Codex / Hermes): 아무것도 할 필요 없음 — 저장소 루트의 `AGENTS.md`가 자동으로 `RTM-Wiki/agent/README.md`로 라우팅합니다;
2. **웹 채팅**: 저장소를 읽을 수 없으므로 2절의 블록으로 충분합니다. 더 필요하면 그 뒤에 `agent/README.md` 전체를 붙여넣으세요.

## 4. 최소 씬 뼈대

에이전트가 처음부터 작성하는 대신 이 뼈대에서 시작하도록 하세요:

```python
from real_time_manim import *

class MyScene(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성 (크기는 1920x1080으로 강제 보정됨)
        win.scene = self   # 씬을 창에 바인딩 (필수)
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # 1초 동안 사각형 그리기
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # 창 닫기 (필수, 그렇지 않으면 아무것도 플러시되지 않음)

fast_record_scene(MyScene, "out.mp4")# 프로젝트 디렉토리의 out.mp4로 내보내기
```

### 설명

- 뼈대는 네 가지입니다: **창 생성, 씬 바인딩, 재생, 닫기** — `win.scene = self`가 없으면 `play`가 즉시 오류를 냅니다; `win.close()`가 없으면 파일이 비어 있을 수 있습니다;
- `fast_record_scene`은 오프라인으로 렌더링합니다: 창 없음, 프레임 정확, 실행당 몇 초 (참조: [녹화 방법](03-Recording-Methods.md)).

## 5. 에이전트가 흔히 하는 실수

| 작성한 코드 | 보게 될 것 | 이렇게 답하세요 |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `command not found` | RTM에는 CLI가 없습니다; fast_record_scene(Hello, "out.mp4")를 사용하세요. |
| `from manim import *` / `import manimlib` | `RuntimeWarning` (외부 복사본의 클래스 정체성) | 항상 real_time_manim을 먼저 임포트하세요. |
| `import real-time-manim` | `SyntaxError` | 임포트 이름은 real_time_manim입니다 (밑줄). |
| `win.scene = self`를 잊음 | `RuntimeError: win.play() called before the scene was bound...` | construct 안에서 바인딩하세요. |
| `win.close()`를 잊음 | 빈/불완전한 출력 파일 | 끝에 win.close()를 호출하세요. |
| `win.play`에 베어 Mobject 전달 | `TypeError: Unexpected argument ... passed to MLWindow.play()` | FadeIn/Create/Write로 감싸세요. |
| `-ql` / `--fps 30` / `-t` 플래그 | 그런 플래그는 없습니다. | 출력은 1920×1080@60으로 고정되며, 품질은 하나뿐입니다. |
| 존재하지 않는 RTM API를 만들어냄 | `AttributeError` | 먼저 해당 RTM-Wiki/agent/ 파일을 읽게 하거나 소스를 grep하게 하세요. |

## 6. 워크플로: 모델이 코드를 직접 실행하게 하세요

`fast_record_scene`은 창을 띄우지 않고 몇 초 만에 렌더링하므로 "작성 → 실행 → 오류 읽기 → 수정" 루프가 매우 빠릅니다:

1. 2절의 블록과 요청을 붙여넣으세요 (저장소를 읽을 수 있는 에이전트는 먼저 `AGENTS.md`를 읽어야 합니다);
2. `python xxx.py`를 직접 실행하게 하세요 (Claude Code / Codex는 명령을 실행할 수 있습니다);
3. 실패하면 트레이스백을 그대로 다시 붙여넣으세요 — 모델이 읽을 수 있고, `gotchas.md`의 항목과 일치할 것입니다;
4. 웹 채팅은 코드를 실행할 수 없으므로 직접 실행하고 트레이스백을 다시 붙여넣으세요 — 효과는 동일합니다.

---

관련: [설치](01-Installation.md) · [빠른 시작](02-Quickstart.md) · [녹화 방법](03-Recording-Methods.md) · [ManimCE 사용자 가이드](04-ManimCE-Users-Guide.md)
