# 설치

이 페이지에서는 real-time-manim의 모든 의존성을 설치하는 방법을 안내해요. real-time-manim은 **Windows 10/11**과 **macOS**를 지원하며(Linux 빌드는 없어요) Python 3.11 이상이 필요해요.

여기 있는 모든 것을 설치한 후에는 [빠른 시작](02-Quickstart.md)을 읽고 첫 번째 애니메이션을 렌더링해 보세요.

## 설치 목록

| 의존성 | 용도 | 필수 여부 |
| --- | --- | --- |
| Python 3.11+ | real-time-manim을 실행하는 인터프리터 | 필수 |
| real-time-manim | RTM 자체(자체 ManimCE 0.21.0 포함 — **manim을 별도로 설치하지 마세요**) | 필수 |
| Vulkan (macOS에서는 MoltenVK) | RTM의 렌더링 엔진 | 필수 |
| ffmpeg | 녹화할 때 프레임을 mp4로 합성해요 | 비디오 녹화 시 필수 |
| typst | `MathTex` 수식의 컴파일 백엔드(이것을 사용하면 수식에 LaTeX가 필요 없어요) | 선택 |
| LaTeX (TeX Live / MacTeX / MiKTeX) | `Tex` 텍스트 수식에는 항상 필요하며, typst 없이 `MathTex`를 사용할 때도 필요해요 | 선택 |

## 1. Python 설치

[python.org](https://www.python.org/downloads/)에서 **Python 3.11 이상**을 다운로드하여 설치하고, 설치 중에 "Add Python to PATH"를 체크하세요(Windows).

터미널에서 확인하세요:

```bash
python3 --version
```

버전(3.11 이상)이 출력되면 계속 진행하세요.

## 2. 가상 환경 생성(권장)

각 real-time-manim 프로젝트에 자체 가상 환경을 만들어 패키지가 다른 프로젝트와 충돌하지 않도록 하는 것을 권장해요:

```bash
python3 -m venv .venv   # 프로젝트 디렉터리에 가상 환경을 생성하세요
```

사용할 때마다 활성화하세요(VS Code 터미널에서 자동으로 활성화하도록 제안해요):

```bash
# Windows
.venv\Scripts\activate
```

```bash
# macOS
source .venv/bin/activate
```

## 3. real-time-manim 설치

```bash
pip install real-time-manim            # 패키지만 설치
pip install "real-time-manim[typst]"   # 패키지 + typst (권장: LaTeX 없이 MathTex 수식 사용)
```

`[typst]` 추가 옵션은 `typst>=0.14`도 함께 설치하며, 이후에는 `MathTex`가 바로 작동해요. `Tex`(전체 줄 텍스트 수식)를 사용하는 경우에만 LaTeX가 필요해요.

### Windows에서 Vulkan

Windows 휠에는 `vulkan_core.dll`이 포함되어 있어요 — **별도의 Vulkan SDK가 필요하지 않아요**. Vulkan 드라이버는 GPU 드라이버에서 제공되므로 NVIDIA / AMD / Intel 그래픽 드라이버를 최신 버전으로 업데이트하기만 하면 돼요. RTM의 네이티브 부분을 직접 컴파일하려는 경우에만 Vulkan SDK가 필요해요(`native/build.ps1`).

### macOS에서 Vulkan (MoltenVK)

macOS에는 네이티브 Vulkan이 없어요. RTM은 **MoltenVK**(Vulkan → Metal 변환 계층)를 통해 실행돼요:

```bash
brew install molten-vk   # Homebrew로 MoltenVK 설치
```

PyPI에는 미리 빌드된 macOS arm64 휠이 게시되어 있으며, `pip install`이 이를 직접 사용해요. pip가 sdist로 대체되는 경우(Intel Mac 또는 일치하지 않는 플랫폼 태그), sdist에는 네이티브 소스와 미리 빌드된 `vulkan_core.dylib`이 포함되어 있으며 휠을 로컬에서 빌드해요. Apple Silicon에서 빌드가 실패하면 다음 환경 변수로 다시 시도하세요:

```bash
MACOSX_DEPLOYMENT_TARGET=12 python3 -m pip install real-time-manim
```

소스에서 네이티브 라이브러리를 빌드하는 명령은 `bash native/build_mac.sh`이에요(저장소 개발에만 필요).

## 4. ffmpeg 설치(비디오 녹화에 필요)

녹화할 때 RTM은 프레임을 mp4로 합성하기 위해 ffmpeg에 의존하므로 ffmpeg가 `PATH`에 있어야 해요:

```bash
# macOS
brew install ffmpeg
```

```bash
# Windows: winget 또는 공식 사이트에서 다운로드하여 PATH에 추가하세요
winget install ffmpeg
```

확인하세요:

```bash
ffmpeg -version
```

## 5. (선택) LaTeX 설치

typst가 설치되어 있으면 `MathTex`(인라인 수식)에는 LaTeX가 필요하지 않아요. 하지만 `Tex`(전체 줄 수식 텍스트)에는 **항상** LaTeX가 필요해요:

| 플랫폼 | 설치 방법 | 크기 |
| --- | --- | --- |
| macOS | `brew install --cask mactex-no-gui`(또는 가벼운 BasicTeX) | 대용량(수 GB) |
| Windows | [TeX Live](https://tug.org/texlive/) 또는 MiKTeX 설치 | 대용량 |

`Tex`를 작성하지 않고 `MathTex` + typst만 사용한다면 이 섹션을 건너뛰세요.

## 6. 설치 확인

아래 코드를 `main.py`로 저장하고 실행하세요. mp4가 생성되면 전체 과정이 작동하는 거예요:

```python
from real_time_manim import *

class Hello(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # 씬을 창에 바인딩
        text = Text("Hello, real-time-manim!")
        win.play(FadeIn(text), run_time=1.0)   # 1초 동안 텍스트를 페이드 인
        win.close()   # 창 닫기

fast_record_scene(Hello, "hello.mp4")# 프로젝트 디렉터리에 hello.mp4로 내보내기
```

```bash
python main.py
```

작동하면 프로젝트 디렉터리에 `hello.mp4`가 나타나고 콘솔에 `[FastRecord] Saved: ...`가 출력돼요.

## 흔한 오류

| 오류 | 원인 | 해결 방법 |
| --- | --- | --- |
| `FileNotFoundError: vulkan_core.dll not found...` | 네이티브 라이브러리 누락 | Windows: 휠 다시 설치; macOS: `bash native/build_mac.sh` 실행 후 다시 설치 |
| `RuntimeError: Vulkan_Init failed` | Vulkan 장치/드라이버 초기화 실패 | GPU 드라이버 업데이트(macOS: `brew install molten-vk` 성공 확인) |
| `[Record] ffmpeg not found` | ffmpeg가 PATH에 없음 | 4절에서 설명한 대로 ffmpeg 설치 |
| `latex error converting to dvi` | LaTeX 없이 `Tex`/`MathTex` 사용 | LaTeX 설치 또는 `MathTex`용 typst 설치(3절) |

> 참고: real-time-manim은 ManimCE 0.21.0을 **포함**하고 있어요. `pip install manim`을 별도로 실행하지 말고, `import real_time_manim`보다 먼저 `import manim`을 실행하지 마세요(그러면 RTM이 외부 manim 복사본을 사용하게 돼요). 항상 `real_time_manim`에서 import하세요.

---

관련: [빠른 시작](02-Quickstart.md) · [녹화 방법](03-Recording-Methods.md)