> [English](08-Caching-and-Limits) · [简体中文](ZH-08-Caching-and-Limits) · [繁體中文](TW-08-Caching-and-Limits) · [日本語](JA-08-Caching-and-Limits) · **한국어** · [हिन्दी](HI-08-Caching-and-Limits) · [Español](ES-08-Caching-and-Limits) · [Português](PT-08-Caching-and-Limits) · [Français](FR-08-Caching-and-Limits) · [Deutsch](DE-08-Caching-and-Limits) · [Русский](RU-08-Caching-and-Limits)

# 08 캐시·성능·한계

## 캐시 계층

RTM의 성능은 "같은 일을 매 프레임 다시 하지 않는 것"에서 나옵니다. 캐시는 몇 개 계층으로 나뉩니다:

| 캐시 | 위치 | 무효화 조건 |
| --- | --- | --- |
| 텍스트/수식 컴파일 | manim `media/Tex`, `media/texts` | 내용 변경 / `clear_tex_cache()` |
| ImageMobject 텍스처 | `mob._rtm_tex_cache` | `_rtm_tex_rev` / `_rtm_alpha_rev` |
| 일괄 발송 재생 | `_rtm_quad_run` / `_rtm_poly_run` | 지오메트리, 뷰포트, 색상 변경 |
| 메시 투영 | `MeshBatch._projected`, `_idx_key`, `_lit_key` | `mark_geometry_dirty()` / 뷰포트 변경 |
| 정적 레이어 | `MLWindow._static_layer` | 카메라/배경/업데이터 변경 |
| 3D 면 셰이딩 | `mob._rtm_shade_cache` | 지오메트리/색/광원 변경 |

### 텍스트와 수식

- `[typst]` extra를 설치하면 `MathTex`는 프로세스 내 Typst 백엔드를 써서 LaTeX가 필요 없음;
- 컴파일된 산출물은 manim의 media 캐시에 올라감;
- 병렬 워커는 각자 전용 media 디렉터리를 쓰므로 SVG와 임시 파일이 서로 엉키지 않음;
- `restore_tex_cache` / `save_tex_cache`는 컴파일 캐시를 기계 간에 날라줌.

### 이미지

`send_image`는 정말로 바뀐 텍스처에만 일합니다:

- 전면 투명 이미지는 픽셀 작업 전에 alpha로 스킵;
- 정적 이미지는 opaque RGBA 버퍼, digest, ctypes 복사를 캐시;
- 균일 alpha의 `set_opacity`는 quad opacity만 바꾸고 픽셀 alpha는 다시 쓰지 않음;
- 픽셀 단위 마스크는 여전히 재전송(카메라 프레임은 revision 카운터에 기대므로).

### 메시

- `append_indexed`는 고유 정점 투영을 한 번만;
- 뷰포트와 지오메트리가 그대로면 투영, gather, 인덱스 버퍼가 재사용됨;
- `mark_geometry_dirty()`가 수동 무효화 훅.

### 정적 레이어

업데이터 없는 루트들은 한 장의 텍스처로 베이크될 수 있고, 그 후엔 매 프레임 image quad 하나만 그립니다. 대가는 "픽셀 동결"이라, 다른 객체에 쓰는 업데이터를 포함해 업데이터가 하나라도 있으면 베이크가 꺼집니다.

## 성능 모델

프레임 하나는 대략 다음 비용의 합입니다:

```text
CPU: 그리기 단위 순회 → 투영 → 네이티브 명령/정점 채움
GPU: 전송 → 메시 → painter → 이미지 → 포스트
IO:  읽어오기 → ffmpeg(녹화 중)
```

1080p에서의 체감 규칙:

- 빈 `FrameServer.render_frame`은 밀리초 단위;
- 텍스트/곡선 위주 씬은 CPU 발송기와 정점 수가 지배;
- 큰 메시의 주된 비용은 draw call이 아니라 Python 투영 + 정점 전송;
- bloom/톤매핑은 화면 전체 복사 1회 + 반해상도 패스, 1080p에서 GPU 약 0.4 ms;
- `jobs=N`은 선형이 아닙니다. 읽어오기, 인코딩, 메모리 대역폭, 프로세스 시작이 이득을 깎아먹습니다.

## 진단

`RTM_DIAGNOSTICS=1`은 play마다 한 줄 출력:

```text
[rtm] play 3: 60f 0.42s | static=on mesh=0v tex_uploads=0 post=off
```

뜻:

- `static=on/off`: 정적 레이어가 참여했는지;
- `mesh=...v`: 이 play의 메시 정점 피크 수. 262k/524k에 가까우면 주의;
- `tex_uploads`: 실제 텍스처 전송 횟수;
- `post=on/off`: 포스트 처리 활성 여부.

`RTM_AUTO_DEPTH_DEBUG=1`은 자동 깊이 경로의 루트 수와 정점 수를 출력합니다.

## 하드 제약

- **출력 형식**: 기본값은 1920×1080@60; 320–7680 px의 짝수 변(면적 ≤ 33.2 Mpx)과 1–240의 정수 fps를 허용하며, 테스트 매트릭스 밖이면 경고 한 번, 터무니없는 값이면 `OutputFormatError`를 발생시킵니다.
- **프로세스당 창 하나**: 네이티브 Vulkan 상태는 프로세스 전역. 병렬 녹화는 멀티 프로세스입니다.
- **메시 픽셀 단위 투명 정렬 없음**: 공면 반투명 지오메트리는 제출 순서로 블렌딩됩니다.
- **상태가 있는 애니메이션**: `Rotate`, `SpeedModifier`, 업데이터가 붙은 애니메이션, 외부 상태 의존 `interpolate_mobject`는 임의 시크에서 순수 함수 시맨틱을 보장하지 못합니다.
- **macOS**: MoltenVK 필요(`brew install molten-vk`). bloom, lit mesh, painter 깊이는 2.0.14에서 macOS에서 검증됨. dylib에 없는 선택적 배치 가속은 Python 경로로 자동 폴백.
- **ffmpeg**: 녹화에 `PATH` 필수.

## 흔한 병목

| 증상 | 흔한 원인 | 해결 |
| --- | --- | --- |
| 텍스트 많으면 느림 | 매 프레임 글자 재컴파일/재발송 | 캐시를 쓰고, 매 프레임 `Text` 재구성을 줄이세요 |
| 곡면이 느림 | painter가 면마다 제출 | `MeshBatch.from_surface` / `RTM_AUTO_DEPTH` |
| 녹화 프레임 수 어긋남 | `duration*fps` 추산 | `Timeline.frame_times` 사용 |
| 병렬 조각 경계가 튀어 보임 | H.264 I프레임 양자화 | 중간 산출물을 무손실로, 같은 키프레임에서 비교 |
| 화면 절반 누락 | 정점 수 `MAX_VERTICES` 초과 | 씬 분할 / bezier 세분화 감소 |
| mac에서 시작 안 됨 | MoltenVK 없음 | `brew install molten-vk` |

## 핵심 파일

- `real_time_manim/render/image.py`: 이미지 텍스처 캐시
- `real_time_manim/window/core.py`: 정적 레이어, 메시 제출
- `real_time_manim/window/play.py`: 정적 레이어 준비, 진단 줄
- `real_time_manim/render/util.py`: 3D 셰이딩 캐시
- `real_time_manim/util.py`: 텍스트 캐시 헬퍼

> 씬 유형별 실측 배속은 [09 씬 유형별 성능](KO-09-Performance)에.
