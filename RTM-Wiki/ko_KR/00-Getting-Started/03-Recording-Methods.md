# 녹화 방법

real-time-manim은 **명령줄이 없습니다** — Python 함수 호출로 렌더링합니다. 세 가지 방법은 "무엇을 보게 될까요?"라는 질문에 대한 세 가지 다른 답에 해당합니다:

| 방법 | 보이는 것 | 출력 | 프레임 정확? | 용도 |
| --- | --- | --- | --- | --- |
| `fast_record_scene` | 아무것도 나타나지 않음; 콘솔에 진행 상황이 출력됨 | mp4 | 예 | 배치 렌더링, 일상 기본값 |
| `record_scene` | 창이 나타나 애니메이션을 실제로 재생함 | mp4 | 아니요 (실시간 시계) | 사람들이 보는 동안 렌더링 |
| `FramePreview` | 정적 창 + 컨트롤 바; 프레임 단위로 스크럽 | 없음 (PNG 저장 가능) | 예 | 애니메이션 미세 조정, 프레임 찾기 |

자세한 내용은 아래에 있습니다.

## 1. `fast_record_scene` — 오프라인 고속 녹화 (창 없음)

창이 **절대 나타나지 않습니다**; RTM이 백그라운드에서 Vulkan 프레임버퍼를 프레임 단위로 읽어 ffmpeg로 바로 공급합니다. 이는 가장 빠른 경로이며 프레임 정확합니다. 배치 렌더링과 스크립트 출력에 사용하세요.

```python
from real_time_manim import *

class Demo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # 씬을 창에 바인딩합니다
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # 1초 동안 원을 페이드 인합니다
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # 원을 오른쪽으로 이동합니다
        win.play(Wait(0.5))   # 0.5초 대기합니다
        win.close()   # 창을 닫습니다

fast_record_scene(Demo, "demo.mp4")# 프로젝트 디렉터리의 demo.mp4로 내보냅니다
```

**보이는 것**: 화면에는 아무것도 없고 콘솔에 순서대로 출력됩니다:

```
[rtm] forcing 1920x1080: RTM supports high quality only (asked for 960x540)
[FastRecord] Pipe: 1920x1080 @ 60 fps (bgra) -> .../demo.mp4
[record] window #1 -> .../demo.mp4
[FastRecord] Saved: .../demo.mp4 (150 frames, ... KB)
```

첫 번째 줄은 일반적인 "크기가 1920×1080으로 강제 보정됨" 알림입니다. `150 frames` = 2.5초 애니메이션 × 60fps — **모든 프레임이 디스크에 정확히 기록되며**, `win.play` 호출의 지속 시간과 일치합니다.

일반적인 매개변수: `out_path` (생략 시 기본값은 `~/Downloads/output.mp4`), `hidden=False` (**렌더링 중 창을 띄우면서도 여전히 프레임 정확함** — 보면서 동시에 정확한 비디오가 필요할 때 사용), `fps` (60만 가능). 모든 매개변수: [RTM 녹화 및 창 옵션](../01-Scenes-and-Cameras/Configuration/05-RTM-Record-and-Window-Options.md).

## 2. `record_scene` — 라이브, 가시적 녹화 (창이 보임)

창이 **실제로 나타나고** 애니메이션이 실시간으로 재생되는 동안, 백그라운드 스레드가 실시간 시계 기준으로 프레임을 캡처하여 mp4를 합성합니다. 렌더링과 동시에 사람들에게 보여주고 싶을 때 사용하세요.

```python
from real_time_manim import *
from real_time_manim.record import record_scene

class Demo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # 씬을 창에 바인딩합니다
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # 1초 동안 원을 페이드 인합니다
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # 원을 오른쪽으로 이동합니다
        win.play(Wait(0.5))   # 0.5초 대기합니다
        win.close()   # 창을 닫습니다

record_scene(Demo, "demo_live.mp4")# 창을 띄우고 라이브로 재생하여 demo_live.mp4에 녹화합니다
```

**보이는 것**: 실제 창이 나타나 애니메이션을 끝까지 재생합니다 (시작 시 `[Record] Recording to ... at 60 fps`, 완료 시 `[Record] Captured N frames in X.Xs ... encoding ...`). 녹화된 mp4의 길이는 실제 재생과 일치합니다.

> 참고: 이 경로의 프레임 수는 **오프라인 렌더링과 일치한다고 보장되지 않습니다** — 실시간 시계 기준으로 실행되며(창 시작/종료 시간 포함), 캡처 속도는 기계에 의해 제한됩니다(측정된 캡처는 초당 약 6.5프레임이며, 결과는 실제 지속 시간에 따라 60fps로 재조정됩니다: 같은 애니메이션이 오프라인에서는 114프레임/1.90초이지만 라이브에서는 130프레임/2.17초). 프레임 정확하고 재현 가능한 출력이 필요하면 `fast_record_scene`을 사용하세요.

## 3. `FramePreview` — 프레임 미리보기 (스크럽, 비디오 없음)

기본적으로 아무것도 재생하지 않는 **정적 창 + 컨트롤 바**가 나타납니다. 컨트롤 바에 프레임 번호나 시간을 입력하면 해당 프레임이 **즉시** 창에 나타납니다 — 0번 프레임부터 다시 재생할 필요도, 전체 비디오를 미리 렌더링할 필요도 없습니다.

1절의 파일에서 마지막 줄 `fast_record_scene(Demo, "demo.mp4")`를 아래 스니펫으로 바꾸고(`Demo` 씬은 그대로 두세요), 파일 맨 위에 import를 추가하세요:

```python
from real_time_manim import FramePreview   # 파일 맨 위에 추가하세요

FramePreview(Demo).run()   # 프레임 미리보기 창을 엽니다 (기본: 텍스트 상자 모드)
```

**보이는 것**: 바로 아래에 컨트롤 바가 붙어 있는 비디오 창(텍스트 상자와 Jump / Save PNG / Quit 세 개의 버튼)이 나타나고, 제목 표시줄에 `frame 0/150   t=0.000s`이 실시간으로 표시됩니다. 텍스트 상자에 다음을 입력할 수 있습니다:

| 입력 | 의미 |
| --- | --- |
| `120` / `120f` | 프레임 120으로 이동 |
| `1.5` / `1.5s` | 1.5초로 이동 |
| `+10` / `-1` | 현재 프레임에서 N프레임 앞으로/뒤로 이동 |
| `s` | 현재 프레임을 PNG로 저장 (기본 `frames/` 디렉터리) |
| `p` | 현재 프레임부터 재생 (아무 입력이나 하면 중단) |
| `q` | 종료 |

슬라이더 모드에서는 슬라이더를 드래그하여 프레임을 직접 샘플링합니다: `FramePreview(Demo, controls="slider").run()`.

스크립트에서 특정 프레임을 직접 가져와 저장하려면(컨트롤 바 없이), 1절의 `Demo` 씬 뒤에 있는 `FrameServer`를 연결하세요(다시, 파일 맨 위에 import를 추가하세요):

```python
from real_time_manim import FrameServer   # 파일 맨 위에 추가하세요

fs = FrameServer(Demo)            # construct()를 한 번 실행하고 아무것도 그리지 않습니다
fs.save_frame(1.5, "frame_1.5.png")# 1.5초 시점의 프레임을 PNG로 저장합니다 (~10ms, 어떤 프레임이든 동일하게 빠름)
fs.close()
```

---

**요약**: 일상적인 출력에는 `fast_record_scene`; 렌더링이 진행되는 모습을 사람들에게 보여주려면 `record_scene` (또는 `fast_record_scene(hidden=False)` — 창이 나타나지만 결과는 여전히 프레임 정확); 애니메이션을 조정하고 프레임을 찾으려면 `FramePreview` / `FrameServer`.

관련: [설치](01-Installation.md) · [RTM 녹화 및 창 옵션](../01-Scenes-and-Cameras/Configuration/05-RTM-Record-and-Window-Options.md)