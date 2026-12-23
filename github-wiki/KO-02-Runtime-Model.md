> [English](02-Runtime-Model) · [简体中文](ZH-02-Runtime-Model) · [繁體中文](TW-02-Runtime-Model) · [日本語](JA-02-Runtime-Model) · **한국어** · [हिन्दी](HI-02-Runtime-Model) · [Español](ES-02-Runtime-Model) · [Português](PT-02-Runtime-Model) · [Français](FR-02-Runtime-Model) · [Deutsch](DE-02-Runtime-Model) · [Русский](RU-02-Runtime-Model)

# 02 실행 모델

## Scene 생명 주기

RTM은 ManimCE의 `Scene.render()`를 구동하지 않습니다. 레코더가 생명 주기를 명시적으로 돌립니다:

```text
scene.setup()
scene.construct()
scene.tear_down()
```

구현은 `record.scene_lifecycle()`입니다. 당신이 쓰는 것은 `construct()`뿐이고, 그 안에서:

1. `MLWindow`를 만들고;
2. `win.scene = self`로 씬을 바인딩하고;
3. `self.add(...)`로 정적 콘텐츠를 올리고;
4. `win.play(...)`로 애니메이션하거나 기다리고;
5. `win.close()`로 마무리합니다(녹화 중이면 이것이 인코딩도 끝냅니다).

`MLWindow`는 프로세스 안에 살아 있는 창을 정확히 하나만 허용하는 등록부를 가집니다. 두 번째를 만들면 즉시 예외입니다. 네이티브 Vulkan 상태가 프로세스 전역이기 때문입니다.

## 창 초기화

`MLWindow.__init__`은 대체로 다음을 합니다:

- `ctypes.CDLL`로 `vulkan_core.dll` / `vulkan_core.dylib` / `vulkan_core.so`을 찾아 로드하고;
- 내보낸 함수(`Vulkan_Init`, `AddRect`, `AddImageQuad`, `AddMesh...`)를 바인딩하고;
- `Vulkan_InitEx(w, h, hidden)`을 호출해 instance / surface / device / 스왑체인을 만들고;
- 실패하면 예외를 던지기 전에 `Vulkan_Shutdown()`을 불러, 반쯤 초기화된 상태를 남기지 않습니다.

`with MLWindow(...) as win:`은 블록을 벗날 때 `close()`를 부릅니다. `atexit` 안전망도 있지만, 수동 fast record를 끝까지 마무리하고 인코더 오류를 밖으로 드러내는 것은 명시적 `close()`입니다.

## play()의 두 가지 모드

`MLWindow`에는 클래스 레벨 `_schedule_mode`이 있습니다:

### 라이브 모드(기본)

`win.play(*animations, run_time=...)`:

1. 애니메이션 길이와 `Wait`의 동결 여부를 해석;
2. 이 애니메이션 무리의 `Timeline`을 구성;
3. 프레임마다 반복: `timeline.evaluate(t)` → `sync(scene)` → `tick()`;
4. 끝에 각 애니메이션의 `finish()` / `clean_up_from_scene()`을 실행;
5. `_cursor`를 진행.

### 스케줄 모드(`FrameServer` / 워커)

`FrameServer`는 `_schedule_mode = True`를 잠깐 켠 뒤 `construct()`를 실행합니다:

- `win.play(...)`는 **그리지 않습니다**. 애니메이션을 `win._sched`에 추가만 하고;
- `_cursor`가 누적되어 전역 타임라인을 이루고;
- `construct()`가 돌아온 뒤 `window.build_timeline()`이 `finalize()`를 한 번 부르고;
- 그다음부터 `render_frame(t)`는 `evaluate` + 그리기만 합니다.

"한 번 구성, 임의 프레임"이 여기서 나옵니다.

```text
라이브:    play → Timeline → 매프레임 evaluate + sync + tick
스케줄:    play → _sched(기록만) → build_timeline() → FrameServer.render_frame(t)
```

## 매프레임의 sync / tick

`MLWindow.sync(scene)`는 Python 쪽 매프레임 진입점입니다. 하는 일:

- 카메라 공개(`camera_state`: 프레임 중심, 높이, 회전, 초점 거리, 광원);
- 배경색 공개;
- 정적 레이어 재사용 가능 여부 판단;
- 씬 루트를 모으고 그리기 순서 계산;
- 명시적 메시 / 씬 안의 `MeshMobject` 제출;
- painter 도형을 네이티브 명령 리스트에 인계.

`tick()`은 네이티브 `Vulkan_Tick`을 울립니다: 커맨드 버퍼 기록, 제출, present(또는 읽어오기).

## 카메라와 2D/3D

- 2D 씬에는 회전 행렬이 없습니다. 투영은 아핀이고, 그리기 순서는 문서 순서 + `z_index`로 후퇴합니다.
- 3D 씬(`ThreeDCamera` / `set_camera_orientation`)은 회전 행렬을 공개합니다. 발송기가 카메라 공간으로 투영하고, 그리기 순서가 카메라 깊이로 정렬됩니다.
- `fixed_in_frame_mobjects`는 회전을 무시하고 화면 좌표에 남습니다(자막, 제목).

## close()의 순서

`close()`는 녹화 스레드 / fast record를 먼저 멈춘 뒤 `Vulkan_Shutdown()`을 부릅니다. 순서는 필수입니다: 녹화 스레드가 아직 스왑체인을 읽는데 Vulkan을 내리면 충돌합니다.

`record._AutoRecord`가 진짜 `close()` 앞에 `_finish_fast_record()` / `stop_record()`를 끼워 넣으므로, 녹화 대상 씬 안에서 평범하게 `win.close()`를 쓰면 인코딩까지 끝납니다.

## 핵심 파일

- `real_time_manim/window/core.py`: 창 구성, DLL 바인딩, `sync`
- `real_time_manim/window/play.py`: play 루프, 타임라인 렌더
- `real_time_manim/window/recording.py`: `close`, 녹화 생명 주기
- `real_time_manim/record.py`: `scene_lifecycle`
- `real_time_manim/frames.py`: 스케줄 모드와 `FrameServer`
