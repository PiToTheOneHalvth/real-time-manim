# ManimCE 사용자 가이드

**ManimCE**(`manim` 명령줄)를 사용해 애니메이션을 작성해 본 적이 있다면, 이 페이지는 모든 함수를 real-time-manim의 대응 항목으로 매핑합니다. **RTM에는 `manim` 명령이 없고, 명령줄 플래그도 없으며, `manim.cfg`를 읽지 않습니다.**

## 가장 빠른 마이그레이션 (세 단계)

1. 임포트를 `from manim import ...`에서 `from real_time_manim import ...`로 변경하세요 (RTM은 완전한 ManimCE 0.21.0을 포함합니다 — 도형, 색상, 애니메이션이 **정확히 동일하게** 사용됩니다);
2. 모든 `construct`의 시작 부분에 두 줄을 추가하세요: `win = MLWindow(960, 540)`과 `win.scene = self`, 그리고 끝에 `win.close()`를 추가하세요;
3. 명령줄 렌더링을 `fast_record_scene(SceneName, out_path="xxx.mp4")`로 대체하세요.

## 함수 매핑 테이블

| ManimCE | RTM | 비고 |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `fast_record_scene(Hello, out_path="out.mp4")` | 명령줄 자체가 존재하지 않습니다; 함수를 통해 렌더링합니다 |
| `from manim import *` | `from real_time_manim import *` | 동일한 네임스페이스 (RTM이 ManimCE를 포함) |
| `self.play(...)` | `win.play(...)` | RTM에서는 재생이 창을 통해 이루어집니다; 창에 바인딩된 후에는 `self.play`도 작동하지만, 내부적으로 `self.play`를 호출하는 씬 메서드(예: `move_camera`)는 먼저 `self.play = win.play`를 설정해야 합니다 |
| `self.wait(1)` | `win.play(Wait(1))` | `Wait`는 `real_time_manim.vulkan_bind`에서 임포트됩니다 (최상위 `from real_time_manim import *`에도 포함) |
| `-ql / -qm / -qh / -qp / -qk` | 없음 | 유일한 품질은 1920×1080@60입니다; 다른 값은 강제로 수정되고 `[rtm] forcing ...`이 출력됩니다 |
| `--fps 30` | 없음 | 프레임 속도는 60만 지원됩니다 |
| `-o name` | `out_path="xxx.mp4"` | `.mp4`로 끝나는 파일 경로를 직접 전달하세요 |
| `--format png` / `-s` (마지막 프레임 저장) | `FrameServer.save_frame(t, path)` / `segment=(a, b)` | 어떤 프레임이든 O(1)에 PNG로 저장 가능; 세그먼트를 BMP 디렉터리로 내보내기 |
| `--save_sections` / `next_section` | 없음 (파일 생성 안 함) | 여러 씬으로 나누어 각각 녹화하거나 ffmpeg로 자르세요 |
| `--renderer cairo/opengl` | 없음 | RTM은 항상 Vulkan입니다; 선택 불가 |
| `-a, --write_all` | 각각 직접 호출하세요 | `fast_record_scene(A); fast_record_scene(B)` |
| `--dry_run` | `count_only=True` | 프레임 수만 계산; 캡처하지 않고 파일도 쓰지 않음 |
| `-t, --transparent` | 없음 | 출력은 투명하지 않습니다 (검은 배경) |
| `manim.cfg` | 대부분 읽지 않음 | 몇 가지 키만 유효합니다: `background_color`(배경 색상, 변경 가능 — [품질 및 출력](../01-Scenes-and-Cameras/Configuration/01-Quality-and-Output.md) 참조), `seed`, tex 경로 |
| `Scene.render()` / file_writer | 존재하지 않음 | RTM이 `setup() → construct() → tear_down()`을 자체적으로 실행합니다 |
| `MathTex(...)` | 동일한 이름 | typst가 설치되어 있으면 Typst로 컴파일합니다 — **LaTeX 불필요**; typst가 없으면 LaTeX로 폴백합니다 |
| `Tex(...)` | 동일한 이름 | 항상 LaTeX 필요 |
| `--enable_gui` / `-p --preview` | `FramePreview(S).run()` / `hidden=False` | 대화형 미리보기가 프레임 미리보기 창으로 대체됩니다 |
| `self.add_sound(...)` | 동일한 이름 | 작동; `gain`은 곱셈 계수가 아니라 **dB** 단위입니다 |
| `%%manim` Jupyter 매직 | 없음 | 스크립트를 직접 실행하세요, 매직 없음 |

모든 플래그에 대한 줄별 빠른 참조는 [ManimCE CLI 치트 시트](../01-Scenes-and-Cameras/Configuration/04-ManimCE-CLI-Cheat-Sheet.md)를 참조하세요.

## 최소 씬 형태

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성 (크기는 1920×1080으로 강제 수정됨)
        win.scene = self   # 씬을 창에 바인딩 (필수)
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # 1초 동안 사각형 그리기
        win.play(sq.animate.scale(1.5), run_time=1.0)   # 사각형 확대
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # 창 닫기 (필수, 그렇지 않으면 비디오가 디스크에 저장되지 않음)

fast_record_scene(MyScene, "my_scene.mp4")# 프로젝트 디렉터리의 my_scene.mp4로 내보내기
```

두 가지 엄격한 규칙을 참고하세요: `win.scene = self`가 없으면 `play`가 즉시 오류를 발생시킵니다; `win.close()`가 없으면 비디오 인코딩이 끝나지 않고 파일이 비어 있을 수 있습니다.

## 오류 매핑

| 한 일 | 나타나는 현상 | 해결책 |
| --- | --- | --- |
| `real_time_manim`보다 먼저 `import manim` 실행 | `RuntimeWarning` (클래스 정체성이 외부 manim에서 비롯됨) | 항상 `real_time_manim`을 먼저 임포트하세요 |
| `play`에 bare Mobject 전달 | `TypeError: MLWindow.play()에 예기치 않은 인자 ... 전달됨` | `FadeIn`/`Create`/`Write`로 감싸거나 먼저 `self.add(...)`를 사용하세요 |
| `win.scene = self` 누락 | `RuntimeError: 씬이 바인딩되기 전에 win.play()가 호출됨...` | `construct` 내부에서 바인딩하세요 |
| `win.close()` 누락 | 출력 파일이 비어 있거나 불완전함 | 끝에 `win.close()`를 호출하세요 |
| `play`에 알 수 없는 매개변수 지정 | 경고 출력: `지원되지 않는 키워드 ... 무시됨` | `run_time`/`rate_func`만 전달하세요; 나머지는 애니메이션 생성자에 주세요 |
| `next_section`으로 섹션 분할 사용 | 아무것도 출력되지 않음 | 씬으로 분할하거나 ffmpeg로 자르세요 |
| `Scene.render()` 호출 | 아무도 호출하지 않음; 출력 없음 | `fast_record_scene` / `record_scene` 사용 |
| `MathTex`가 `latex error converting to dvi` 보고 | LaTeX이 없고 typst 경로도 실패함 | `real-time-manim[typst]`을 설치하거나 수식 이스케이프를 확인하세요 (raw string으로 작성) |

---

관련 항목: [빠른 시작](02-Quickstart.md) · [ManimCE CLI 치트 시트](../01-Scenes-and-Cameras/Configuration/04-ManimCE-CLI-Cheat-Sheet.md) · [RTM 녹화 및 창 옵션](../01-Scenes-and-Cameras/Configuration/05-RTM-Record-and-Window-Options.md)