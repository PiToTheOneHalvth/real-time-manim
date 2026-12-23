> [English](01-Overview) · [简体中文](ZH-01-Overview) · [繁體中文](TW-01-Overview) · [日本語](JA-01-Overview) · **한국어** · [हिन्दी](HI-01-Overview) · [Español](ES-01-Overview) · [Português](PT-01-Overview) · [Français](FR-01-Overview) · [Deutsch](DE-01-Overview) · [Русский](RU-01-Overview)

# 01 개요와 구조

## RTM이란 무엇인가

RTM은 ManimCE의 "연출" 역할과 Vulkan의 "래스터라이즈" 역할을 가릅니다.

- **ManimCE**가 데이터 모델을 담당: `Mobject`, `Animation`, `Scene`, `Camera`, 레이아웃, 색상, 텍스트, 그래프.
- **RTM**이 타임라인, 그리기 순서, 네이티브 정점/텍스처 전송, Vulkan 렌더링, 읽어오기, 녹화를 담당.

그래서 `from real_time_manim import *`이 주는 것은 여전히 ManimCE의 클래스입니다. RTM은 import 시점에 이름공간에 패치를 걸어 네이티브 렌더러를 `MLWindow`에 연결합니다.

```text
사용자 스크립트
  └─ Scene / Mobject / Animation   (ManimCE 데이터 모델)
       └─ MLWindow                  (RTM 창 + 네이티브 바인딩)
            ├─ sync / paint          (Python 쪽: 순서, 투영, 명령)
            └─ vulkan_core.dll/.dylib/.so (네이티브 쪽: Vulkan)
```

## 컴포넌트

| 계층 | 위치 | 책임 |
| --- | --- | --- |
| 씬과 타임라인 | `real_time_manim/timeline.py`, `frames.py` | 애니메이션 스케줄링, 프레임 주소 지정, `FrameServer` |
| 창과 그리기 | `real_time_manim/window/` | `MLWindow`, `sync`, 그리기 큐, 녹화 |
| 발송기 | `real_time_manim/render/` | 도형/텍스트/이미지/메시를 네이티브 명령으로 변환 |
| 네이티브 계층 | `native/` | Vulkan 초기화, 파이프라인, 정점 구성, 읽어오기, 포스트 처리 |
| 플랫폼 계층 | `native/platform.c`, `native/platform_linux.c`, `native/platform_mac.m` | Win32 / Linux (X11/XCB) / Cocoa + MoltenVK |

## 다섯 가지 실행 모드

| 모드 | 진입점 | 특징 |
| --- | --- | --- |
| 실시간 창 | `MLWindow.play(...)` | 실시간에 맞춰 진행, 그려지는 동안 보임 |
| 프레임 즉석 렌더 | `FrameServer.render_frame(t)` | `construct()`는 한 번, 이후 O(1) |
| 오프라인 녹화 | `fast_record_scene` | 숨김 창, 프레임별 읽어오기 → ffmpeg |
| 실시간 녹화 | `record_scene` | 표시 창, 렌더 스레드가 프레임 샘플링 |
| 병렬 녹화 | `jobs=N` | 멀티 프로세스 분할 후 무손실 결합 |

`FramePreview`는 같은 프레임 그리드 위에 슬라이더/터미널 대화형 스크럽 UI를 제공합니다.

## 설계 상의 선택

1. **프레임 주소 지정을 최우선으로**: 씬은 타임라인이 되어 임의의 `t`를 0부터 다시 재생하지 않고 바로 평가합니다.
2. **그리기 경로는 하나**: 라이브·스틸·녹화·병렬 워커가 모두 `sync → paint → native`를 통과하므로, 미리보기와 최종 영상이 어긋날 수 없습니다.
3. **프로세스당 창 하나**: 네이티브 Vulkan 상태는 프로세스 전역(`g_inst` / `g_dev` / `g_swapchain`)이며, 다중 창은 아직 지원하지 않습니다.
4. **명시적 출력**: 크기와 프레임 레이트는 API가 정합니다(`MLWindow(w, h, fps=)` 또는 레코더의 `width=`/`height=`/`fps=`). 기본값은 1920×1080@60이며, 테스트 매트릭스 밖의 합법적인 조합에는 warning 한 줄이 출력됩니다.
5. **ManimCE 호환**: `finish()`, `clean_up_from_scene()`, 업데이터, `z_index`는 가능한 한 CE의 시맨틱을 따릅니다.

## 코드 맵

```text
real_time_manim/
  __init__.py          # 이름공간 재구성, RTM 진입점 지연 내보내기
  record.py            # fast_record_scene / record_scene / 병렬 스케줄링
  frames.py            # FrameServer: 한 번 구성, 임의 프레임 렌더
  timeline.py          # Timeline: begin/evaluate/render_at/frame_times
  preview.py           # 인터랙티브 미리보기(슬라이더 / 터미널)
  window/
    core.py            # DLL 바인딩, 카메라 공개, sync
    paint.py           # mobject별 → 네이티브 Add* 발송기
    paint_order.py     # CE 그리기 순서와 _PaintQueue
    play.py            # play 루프, 타임라인 렌더, 정적 레이어
    fast_surface.py    # 밀집 Surface GPU 배치 + 빠른 강체 Rotate
    recording.py       # 스크린샷, ffmpeg 파이프, 녹화 생명 주기
  render/              # 도형/텍스트/이미지 발송, 셰이딩, 캐시
native/
  vulkan_init.c        # instance/device/스왑체인/렌더 패스/파이프라인
  vulkan_draw.c        # 명령 재생, 정점 전송, 커맨드 버퍼 기록
  vulkan_texture.c     # 이미지 텍스처 파이프라인과 인터리브 드로잉
  vulkan_post.c        # bloom / 톤매핑 포스트 처리
  platform.c/.m/.linux.c        # 플랫폼 진입점, 도형 풀, 읽어오기
  readback_common.c    # Windows/Linux 공유 readback 링
  draw_state.c         # 공유 프리미티브 큐 + 빠른 run 전송
```

> 다음 장은 `Scene` 생명 주기와 `MLWindow`부터 시작합니다.
