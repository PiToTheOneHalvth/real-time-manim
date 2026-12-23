> [English](06-Recording) · [简体中文](ZH-06-Recording) · [繁體中文](TW-06-Recording) · [日本語](JA-06-Recording) · **한국어** · [हिन्दी](HI-06-Recording) · [Español](ES-06-Recording) · [Português](PT-06-Recording) · [Français](FR-06-Recording) · [Deutsch](DE-06-Recording) · [Русский](RU-06-Recording)

# 06 녹화와 병렬

## 세 가지 녹화 경로

| 진입점 | 창 | 프레임 공급 | 용도 |
| --- | --- | --- | --- |
| `fast_record_scene` | 숨김 | 프레임별 GPU 읽어오기 → ffmpeg 파이프 | 최속, 일괄 렌더 |
| `record_scene` | 표시 | 렌더 스레드가 present 프레임을 샘플링 | 지켜보기 / 인터랙티브 |
| `FrameServer` + `save_frame` | 숨김 | `render_at(t)` 즉석 + PNG | 스틸, 썸네일, 스토리보드 |

셋 모두 `sync → paint → tick`을 공유하므로 출력이 동일합니다.

## fast_record_scene 흐름

```text
fast_record_scene(SceneCls, out.mp4)
  ├─ scene_lifecycle(scene)        # setup/construct/tear_down
  │    └─ construct()가 MLWindow를 생성
  ├─ _AutoRecord가 close()를 감쌈
  ├─ enable_fast_record(out, fps, hidden)
  ├─ _run_timeline(...)            # 프레임마다 evaluate + sync + tick
  │    └─ 프레임마다 읽어오기 → ffmpeg stdin
  └─ close() → _finish_fast_record() → ffmpeg 마무리
```

`fast_record_scene`의 프레임 수는 `Timeline.frame_times(fps)`에서 읽고, `round(duration*fps)`는 쓰지 않습니다. play 경계가 단일 프레임 재생과 정확히 맞습니다.

`count_only=True`는 파일을 쓰지 않고 씬을 구성하고 재기만 합니다. `segment=(start, end)`는 MP4 대신 BMP 디렉터리를 내보냅니다.

## ffmpeg 파이프

- 녹화는 ffmpeg 하위 프로세스를 열어 staging 버퍼의 픽셀을 stdin에 바로 씁니다;
- fast record는 Windows/Linux에서 공유 zero-copy readback 링으로 BGRA 픽셀을 읽고, macOS는 기본적으로 VideoToolbox(`RTM_MAC_VT=0`이면 x264 pipe)를 사용합니다. 숨김 녹화는 기본적으로 present를 생략(`RTM_NO_PRESENT=0`으로 해제). 기존 BGR24/BMP 경로는 폴백일 뿐;
- 인코더 인자는 `window/recording.py::fast_pipe_ffmpeg_args`;
- 하드웨어 인코더는 명시적으로 선택: `encoder=` / `RTM_VIDEO_ENCODER`(`h264_nvenc`, `h264_qsv`, `h264_vaapi`, `h264_videotoolbox`); `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`로 조정;
- `ffmpeg`는 `PATH`에 있어야 하고, 없으면 명시적 오류가 납니다.

`_finish_fast_record`는 stdin을 닫고 인코더가 끝날 때까지 기다립니다. `close()` 순서 덕분에 Vulkan을 내리기 전에 인코딩이 확실히 끝납니다.

## FrameServer

```python
fs = FrameServer(MyScene)       # construct 한 번 + build_timeline
fs.render_frame(t)              # O(1)
fs.grab(t)                      # 렌더 + 읽어오기
fs.save_frame(t, "f.png")
fs.save_frame_async(t, "f.png") # PNG 인코딩/쓰기는 스레드 풀
fs.flush()
fs.close()
```

- 창은 기본 숨김;
- `render_at`은 프레임 하나를 그리고 앞 프레임에 의존하지 않습니다;
- `save_frame_async`는 유한 큐 + 스레드 풀로, 메인 스레드에는 GPU 읽어오기만 남깁니다.

## jobs=N 병렬

### 계획

```text
_parallel_plan(scene, jobs)
  ├─ _scene_token()              # import 가능한 Scene 클래스만 대상
  ├─ FrameServer(scene) 탐색      # construct 한 번으로 n_frames 확보
  ├─ 창이 하나만 열렸는지 확인
  └─ {jobs, scene_ref, n_frames} 반환
```

`jobs`는 숨김 창에서 `count_only`도 `segment`도 아닐 때만 적용됩니다. 인스턴스, lambda, 함수 안 정의 클래스는 단일 프로세스로 후퇴합니다.

### 분할

`_record_worker.frame_block(n_frames, jobs, index)`는 프레임 범위를 연속 블록으로 자릅니다. 앞의 `n_frames % jobs`개 워커가 한 프레임을 더 받아, 이어 붙이면 정확히 완전한 시퀀스가 됩니다.

각 워커:

1. 자기 프로세스에서 씬을 import하고;
2. 자기 숨김 `MLWindow`를 만들고;
3. `FrameServer(scene)`로 `construct()`를 다시 돌리고;
4. 자기 구간만 렌더하고;
5. `seg_XXX.mp4`에 쓰고;
6. 부모 프로세스가 ffmpeg concat으로 무손실 결합합니다.

### prepare 공유

워커는 그래도 mobject를 다시 구성해야 합니다(pickle 불가). 그러나 비싼 순수 데이터는 한 번만 계산할 수 있습니다:

```python
class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}   # picklable

    def construct(self):
        data = prepared()                   # 부모에서 한 번 계산, 워커는 로드만
        grid = shared_prepare("grid-v2", build_grid)
```

- 부모는 `prepare()`를 한 번 실행해 pickle로 기록;
- 워커는 `prepared()`로 로드;
- `shared_prepare(key, builder, version=...)`는 프로세스 간 락이 있는 범용 디스크 캐시;
- `RTM_PREPARE_DIR`로 영구 캐시 위치를 지정할 수 있습니다.

## 오디오와 자막

워커는 `add_sound` 큐와 `play(subcaption=...)` 항목을 `.sounds.json` / `.subcaptions.json`에 쓰고, 부모가 결합 후 오디오를 mux하고 SRT를 만듭니다.

## 녹화 제약

- 프로세스당 `MLWindow` 하나. 병렬은 창 여러 개가 아니라 프로세스 여러 개입니다.
- `jobs=N` 워커는 각 애니메이션의 `finish()` / `clean_up_from_scene()`을 실행하지 않습니다. 이 부작용에 의존하는 씬은 `jobs=None`을 쓰세요.
- fast record는 요청한 `width=`/`height=`/`fps=`를 따르며 기본값은 1920×1080 @ 60fps입니다.
- `cleanup=True`는 이번 실행의 임시 산출물만 지우고, `media/Tex` / `media/texts` 캐시는 건드리지 않습니다.

## 핵심 파일

- `real_time_manim/record.py`: `fast_record_scene`, `record_scene`, `_parallel_plan`, `_fast_record_parallel`
- `real_time_manim/_record_worker.py`: 워커별 프레임 블록과 인코딩
- `real_time_manim/prepare.py`: `prepared`, `shared_prepare`
- `real_time_manim/window/recording.py`: ffmpeg 파이프, `_AutoRecord`
