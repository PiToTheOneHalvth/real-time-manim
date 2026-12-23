# Real-Time-Manim (RTM)

<p align="center">
  <img src="../banner.jpg" alt="Real-Time-Manim V2 banner" width="880"/>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <b>한국어</b> · <a href="README.hi.md">हिन्दी</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ru.md">Русский</a></p>

**Vulkan으로 가속되는 [ManimCE](https://www.manim.community/) 실시간 렌더링 백엔드**입니다.
RTM은 ManimCE 자체의 `Mobject` / `Animation` 모델을 네이티브 Vulkan 파이프라인으로 구동하므로,
같은 장면을 **실시간으로 확인**하고, 원하는 프레임으로 즉시 이동하고, 기본 렌더러보다 몇 배
빠르게 MP4로 녹화할 수 있습니다.

**PyPI:** [pypi.org/project/real-time-manim](https://pypi.org/project/real-time-manim/)

> **여기서 시작하세요:** 개요, 데모, 인터랙티브 wiki 그래프는
> [프로젝트 웹사이트](https://team-axioviva.github.io/real-time-manim_website/)에서,
> 소스 수준 설명은
> [GitHub Wiki](https://github.com/Team-Axioviva/real-time-manim/wiki)에서 볼 수 있습니다.
> 전체 한국어 매뉴얼은 [`RTM-Wiki/ko_KR/`](../RTM-Wiki/ko_KR/README.md)에 있습니다.
>
> **AI 에이전트:** 먼저 [`RTM-Wiki/agent/README.md`](../RTM-Wiki/agent/README.md)를 읽으세요.
> 전체 API를 grep하기 쉬운 하나의 레퍼런스로 정리했으며,
> [`gotchas.md`](../RTM-Wiki/agent/gotchas.md), [`patterns.md`](../RTM-Wiki/agent/patterns.md),
> [`llms.txt`](../llms.txt)도 함께 제공합니다.
> 영상을 만드나요? [`runbook.md`](../RTM-Wiki/agent/runbook.md)가 검증된 파이프라인입니다.
> 새 머신에서는 [`setup.md`](../RTM-Wiki/agent/setup.md) 순서대로 확인하세요
> (디스플레이, GPU, ffmpeg, 폰트). 1초 렌더로 네 가지를 모두 확인합니다.
> 클론 대신 설치된 패키지를 쓰나요? `python -m real_time_manim`이 그 색인을 출력하고,
> `--full`은 전체 wiki를 한 파일로, `--path`는 파일이 있는 디렉터리를 출력합니다. Python에서는
> `real_time_manim.agent_docs()`와 `real_time_manim.llms()`로 같은 파일에 접근합니다.

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
[![PyPI](https://img.shields.io/pypi/v/real-time-manim.svg)](https://pypi.org/project/real-time-manim/)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%2B%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)
![Python](https://img.shields.io/badge/Python-3.11%2B-brightgreen.svg)
[![PyPI downloads since v2](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FTeam-Axioviva%2Freal-time-manim%2Fmain%2Fassets%2Fv2-downloads.json)](https://pypi.org/project/real-time-manim/)
![GitHub stars](https://img.shields.io/github/stars/Team-Axioviva/real-time-manim.svg)
![Last commit](https://img.shields.io/github/last-commit/Team-Axioviva/real-time-manim.svg)
![Backend: Vulkan](https://img.shields.io/badge/Backend-Vulkan-red.svg)
![ManimCE](https://img.shields.io/badge/ManimCE-0.21.0-yellow.svg)
![AI agents](https://img.shields.io/badge/AI%20agents-llms.txt-blueviolet.svg)
![Website](https://img.shields.io/badge/Website-live-brightgreen.svg)
![Wiki](https://img.shields.io/badge/Wiki-GitHub-blue.svg)

---

## 설치

```bash
pip install real-time-manim
pip install "real-time-manim[typst]"   # 선택: 프로세스 내 Typst 수식 백엔드
```

wheel에는 플랫폼용 네이티브 바이너리(Windows는 `vulkan_core.dll`, Apple Silicon은
`vulkan_core.dylib`)가 포함되어 있어 네이티브 빌드가 필요 없습니다.
Vulkan을 지원하는 GPU/드라이버가 필요하고, 녹화에는 `ffmpeg`가 `PATH`에 있어야 합니다.
**macOS**는 런타임에 MoltenVK도 필요합니다(`brew install molten-vk`). Intel Mac에서는
`bash native/build_mac.sh`로 dylib을 직접 빌드할 수 있습니다.

**Linux**는 XCB를 통해 X11과 통신하므로 XWayland 데스크톱에서도 동작합니다. Linux용 wheel은 아직
PyPI에 없지만 sdist에 미리 빌드된 x86-64 `vulkan_core.so`가 들어 있어 런타임 라이브러리를 설치한
뒤 `pip install`로 바로 사용할 수 있습니다 각 GitHub Release에는 Linux x86-64 wheel도 첨부됩니다.

```bash
sudo apt install libvulkan1 libxcb1 ffmpeg   # 런타임 (Debian/Ubuntu)
pip install real-time-manim
python -c "import real_time_manim"            # 스모크 테스트

# 선택: 다른 아키텍처 또는 소스 체크아웃에서 재빌드
sudo apt install build-essential libvulkan-dev libxcb1-dev
bash native/build_linux.sh --install          # -> real_time_manim/vulkan_core.so
```

**데스크톱이 없는** 머신(서버, 컨테이너, 순수 SSH 세션)은 표시할 화면이 없어
`RuntimeError: no X11 display ...`를 던집니다. 헤드리스로 프레임을 내보내려면 Xvfb에서 실행하세요
(`Xvfb :99 & DISPLAY=:99 python scene.py`).

---

## 빠른 시작

```python
from real_time_manim import Scene, Square, Create, Wait, BLUE, MLWindow
from real_time_manim.record import fast_record_scene

class Hello(Scene):
    def construct(self):
        win = MLWindow(960, 540)      # 기본은 1920x1080@60; w, h, fps= 로 다른 형식 선택
        win.scene = self              # 필수
        win.play(Create(Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)), run_time=1.0)
        win.play(Wait(0.5))
        win.close()                   # 필수: 남은 데이터를 내보내고 인코더를 마무리

fast_record_scene(Hello)              # -> ~/Downloads/output.mp4
```

`MLWindow`는 컨텍스트 관리자로도 쓸 수 있습니다. `with MLWindow(...) as win:`은 블록을
벗어날 때 자동으로 닫습니다.

> **ManimCE를 따로 설치할 필요가 없고, `import manim`도 하지 마세요.** RTM은 ManimCE
> **0.21.0**을 내장하고 전체 네임스페이스를 다시 내보냅니다. `manim`이 아니라
> `real_time_manim`을 먼저 임포트하세요. 순서가 뒤집히면 클래스 동일성이 갈라집니다.

---

## 레퍼런스 필름

기준 영상은 38.8초, 1920×1080 @ 60 fps의 단편입니다: 복소평면 히어로 이미지 → 윤곽을
회전시켜 만든 쿼터니언 3D 슬라이스 → 4D 초평면 절단 → 엔드 카드. 구조, 팔레트, 리듬 규칙은
에이전트 문서 [`RTM-Wiki/agent/filmcraft.md`](../RTM-Wiki/agent/filmcraft.md)와
[`RTM-Wiki/agent/runbook.md`](../RTM-Wiki/agent/runbook.md)에 있습니다. RTM은 데모 호스트가
아닌 라이브러리이며, 패키지의 `real_time_manim/`에는 데모 영상이 들어 있지 않습니다.

---

## 하이라이트

- **실시간 창** — 기본 1920×1080 @ 60 fps(설정 가능). 코드와 화면 사이에 내보내기 단계가 없습니다.
- **빠른 녹화** — ManimCE Cairo보다 약 **1.9–2.8배** 빠릅니다. play마다 정적인 루트를 하나의
  텍스처로 베이크하고, `Wait`는 장면을 다시 그리지 않고 인코딩합니다.
  두 엔진을 각자의 최적 설정(CE `max_inflight_encoders`, RTM `jobs`)으로 맞추면 같은 작업 부하가 16코어 노트북에서 **1.7–7.3배**에 이릅니다 — 성능 페이지의 *Best of each* 표를 보세요.
- **프레임 병렬화** — `jobs="auto"`가 긴 장면을 여러 워커로 나눕니다. `prepare()` /
  `shared_prepare()`로 비싼 준비 작업을 워커마다 반복하지 않습니다.
- **프레임 단위 탐색** — 준비된 장면의 임의 프레임을 O(1)로 가져옵니다.
  `FrameServer` / `FramePreview`.
- **깊이 테스트 3D** — `MeshMobject` / `MeshBatch` / `MeshGroup`이 GPU 깊이 버퍼를 사용해
  교차하거나 자기 자신을 가리는 표면을 픽셀 단위로 해결합니다. CPU 베이크 Manim 셰이딩 또는
  네이티브 조명 머티리얼을 선택할 수 있습니다.
- **후처리** — 선택적인 네이티브 bloom과 ACES/Reinhard 톤매핑.
- **완전한 ManimCE** — 기존 장면이 그대로 동작하며, `from manim import ...` 코드도 포함합니다.
- **LaTeX 없는 수식** — `MathTex`는 프로세스 내 **Typst** 백엔드로 라우팅됩니다
  (`RTM_TYPST=0`으로 비활성화).

**2.0.14 신규:** Linux 지원 — 네이티브 X11/XCB 백엔드, `native/build_linux.sh`,
`vulkan_core.so` 로더, 디스플레이가 없을 때 명확한 `RuntimeError`. 출력 크기와 프레임 속도를
설정할 수 있으며(기본 1920×1080 @ 60 fps, 테스트 매트릭스 밖의 값은 경고와 함께 허용), 텍스트/
이미지 렌더링과 밀집 `Surface` 회전에 GPU 고속 경로를 추가했고, `FramePreview`는 직각 모노크롬
바로 바뀌었습니다(slider/input 모드, 사각 컨트롤, 투명 배경의 흰색 RTM 마크, 항상 표시되는
`SAVE → <out_dir>` 라벨). Windows와 macOS 동작은 그대로입니다.

---

## 3D와 후처리

`MeshMobject`는 실제 Manim mobject이므로 `shift`, `rotate`, `.animate`가 메시를 움직입니다:

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, MeshMobject, BLUE, UP, DEGREES, MLWindow,
)

class Terrain(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)

        surf = Surface(
            lambda u, v: np.array([u, v, 0.35 * np.sin(2 * u) * np.cos(2 * v)]),
            u_range=(-2, 2), v_range=(-2, 2), resolution=(48, 48), fill_color=BLUE,
        ).set_stroke(width=0)

        mesh = MeshMobject.from_surface(surf, shade=True)   # Manim 스타일 조명
        self.add(mesh)
        win.play(mesh.animate.shift(0.4 * UP), run_time=1.0)
        win.close()
```

- 정적 메시: `surf.set_shade_in_3d(False)` 후
  `win.set_mesh(MeshBatch.from_surface(surf))`. 월드 공간 스냅샷이므로 Surface를
  `add`하지 마세요.
- 네이티브 머티리얼: `MeshMobject.from_surface(surf, lit=True)`와
  `win.set_mesh_light(ambient=0.25, diffuse=0.9, specular=0.4, shininess=48)`.
  `shade=True`와 `lit=True`는 함께 쓸 수 없습니다.
- Bloom/tonemap: `win.set_post(bloom=0.8, threshold=0.75, tonemap="aces")`.
  `set_post(False)`로 끄고, `RTM_POST=1`로 전역 활성화합니다.
- `from_surface()`는 불투명 사각형만 베이크합니다. mesh에는 픽셀 단위 투명 정렬이 없습니다.
  `MeshBatch.MAX_QUADS = 131072`, 프레임당 하나의 네이티브 메시입니다.

---

## 세 가지 출력 방법

| 출력 | API | 설명 |
| --- | --- | --- |
| **실시간 창** | `MLWindow` | 실시간으로 렌더링해 보기. 파일 없음 |
| **MP4** | `fast_record_scene` / `record_scene` | 숨김 오프라인(가장 빠름) 또는 표시 실시간. `jobs=N`으로 프레임 분할 |
| **PNG 프레임** | `FrameServer` / `FramePreview` | 임의 `t`의 프레임을 O(1)로 내보내거나 타임라인 스크럽 |

```python
from real_time_manim import MLWindow, Square, Create, FrameServer, FramePreview
from real_time_manim.record import fast_record_scene, record_scene

# 1. 실시간 창
win = MLWindow(1920, 1080)
win.scene = MyScene()
win.play(Create(Square()), run_time=1.0)
win.close()

# 2. MP4: 숨김 오프라인(가장 빠름), 병렬, 또는 표시 실시간
fast_record_scene(MyScene)
fast_record_scene(MyScene, "out.mp4", jobs=4)
record_scene(MyScene, "live.mp4")

# 3. PNG 프레임: 한 장, 시간 목록, 또는 인터랙티브 스크럽
fs = FrameServer(MyScene)
fs.save_frame(2.5, "frame.png")
fs.export_frames("frames/", [0.0, 1.5, 3.0])
fs.close()
FramePreview(MyScene).run()
```

레코더는 `Scene` 서브클래스 / 인스턴스 / 인자 없는 callable을 받고
`{out_path, windows, files, with_audio}`를 반환합니다. `jobs="auto"`는 임포트 가능하고
단일 창이며 480프레임 이상(60 fps에서 8초)인 장면만 분할합니다. 비싼 순수 데이터 준비는 `prepare()`로 옮겨
모든 워커가 공유하게 하세요.

### 인코더 옵션

두 레코더 모두 같은 코덱 설정을 받습니다. 기본값은 공개된 모든 클립을 녹화한 명령
(x264 `-crf 18 -preset fast`)과 같으므로, 인자 없이 호출하면 이전과 바이트 단위로 동일합니다.

| 인자 | 환경 변수 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | 모든 ffmpeg H.264 인코더: `h264_vaapi`, `h264_nvenc`, `h264_qsv`, `h264_videotoolbox` |
| `crf` | `RTM_VIDEO_CRF` | `18` | 품질 0–51(x264 CRF / NVENC CQ / VAAPI QP); 하드웨어에서는 비트레이트를 대체 |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | x264 / NVENC 속도 프리셋 |
| `bitrate` | `RTM_VIDEO_BITRATE` | 하드웨어에서 `12M` | 품질 숫자 대신 비트레이트 제어 |
| `threads` | — | 인코더 기본값 | 인코더 스레드 풀 제한 |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | 첫 번째 `/dev/dri/renderD*` | `*_vaapi`용 렌더 노드 |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   # Linux 하드웨어 인코딩
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")
```

매 프레임이 바뀌는 1080p60에서 Intel Arc iGPU의 `h264_vaapi`는 프레임당 **5.3 ms**로 인코딩하고,
비슷한 품질의 x264는 **14.2 ms**이며 CPU 사용량은 6분의 1입니다. 단일 장면은 보통 렌더에
병목이 걸리므로 하드웨어 경로는 주로 CPU 여유(그리고 `jobs=N`용 코어)를 확보합니다. 기본값은
여전히 x264입니다. VAAPI에는 Intel iHD 드라이버(`intel-media-driver`)가 필요하며, 쓸 수 없는
인코더는 조용히 폴백하지 않고 ffmpeg의 오류를 그대로 보여줍니다.

**macOS**에서는 fast record가 ffmpeg 파이프 대신 VideoToolbox를 기본으로 사용합니다. 프레임은
미디어 엔진이 인코딩하고(1080p 읽어오기와 파이프 없음), 숨김 녹화는 창 present도 건너뜁니다
(`RTM_NO_PRESENT`). M4 측정: 텍스트 10 / 정적 8 ms/프레임, CE도 10 / 8이며 출력은 결정적입니다.
`RTM_MAC_VT=0`은 x264 파이프를 강제하고(위 옵션이 여기서 적용), `RTM_VT_BITRATE`(정수 bit/s,
기본 `12000000`, 즉 12 Mbit/s)는 미디어 엔진 목표 비트레이트를 정합니다. `Vulkan_VTStart`가 없는
빌드는 자동으로 파이프로 폴백합니다.

### GPU 선택

RTM은 **디스크리트 GPU**를 우선하고 실제로 사용한 카드를 출력합니다
(`[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]`). 따라서 하이브리드
머신이 실수로 내장 GPU로 녹화하지 않습니다. `MLWindow`, `fast_record_scene`, `record_scene`,
`FrameServer`의 `device=` 또는 `RTM_VULKAN_DEVICE`로 다른 GPU를 고르세요: 인덱스(`0`), 유형
(`"discrete"` / `"integrated"`), 이름 일부(`"5080"`). 아무것도 맞지 않는 지정은 조용히 다른 카드를
쓰지 않고 장치 목록을 보여준 뒤 실패합니다.

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   # 이름으로
MLWindow(1920, 1080, device=0)                          # 인덱스로
record_scene(MyScene, "live.mp4", device="discrete")    # 유형으로
```

---

## 제약

- 출력은 **기본 1920×1080 @ 60 fps**이며 설정 가능합니다: `MLWindow(w, h, fps=...)`, `fast_record_scene(..., width=, height=, fps=)`,
  `RTM_RESOLUTION=WxH`, `RTM_FPS=N`. 짝수 변 320–7680 px(면적 ≤ 33.2 Mpx)와 정수 1–240 fps를 허용합니다.
  테스트 매트릭스 밖의 합법 조합은 한 줄 경고, 터무니없는 값은 `OutputFormatError`. 16:9가 아니면 `config.frame_width`가 픽셀 비율(`8 * w / h`)을 따릅니다.
- **프로세스당 하나의 창**만 허용됩니다. `win.scene = self`와 `win.close()`가 필수입니다
  (`atexit`는 어디까지나 보조 수단일 뿐이며 인코더 오류를 보고할 수 없습니다).
- `manim` CLI는 없습니다. RTM은 라이브러리입니다: `MLWindow`, 레코더, `FrameServer`,
  `FramePreview`, `Timeline`.

---

## 문의

버그 보고 및 기능 요청: [issue 열기](https://github.com/Team-Axioviva/real-time-manim/issues).
이메일: **axioviva@gmail.com**.

---

## 라이선스

[MIT](../LICENSE). ManimCE, Vulkan, Typst는 각 프로젝트에 귀속됩니다.

---

## Downloads

![PyPI downloads for real-time-manim](../assets/pypi-downloads.svg)

Refreshed weekly, Mondays 00:00 GMT (UTC), from [pypistats.org](https://pypistats.org/packages/real-time-manim).
The chart counts file downloads, not unique users.
