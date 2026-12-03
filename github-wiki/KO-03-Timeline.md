> [English](03-Timeline) · [简体中文](ZH-03-Timeline) · [繁體中文](TW-03-Timeline) · [日本語](JA-03-Timeline) · **한국어** · [हिन्दी](HI-03-Timeline) · [Español](ES-03-Timeline) · [Português](PT-03-Timeline) · [Français](FR-03-Timeline) · [Deutsch](DE-03-Timeline) · [Русский](RU-03-Timeline)

# 03 타임라인과 프레임 주소 지정

## 왜 타임라인인가

전통적 Manim은 `Scene.play`를 실제 시간(wall clock)에 맞춰 프레임 단위로 진행하고, `Mobject`는 그 자리에서 변합니다. N번째 프레임으로 뛰려면 0부터 다시 재생해야 하고, 그래서 녹화·미리보기·병렬 처리가 느려집니다.

RTM의 `Timeline`은 한 씬을 하나의 전역 시간축 위 애니메이션 항목들로 표현합니다:

```python
tl = Timeline(window, scene)
tl.add(FadeIn(sq), start=0.0)
tl.add(Transform(sq, circle), start=1.0)
tl.finalize()
tl.render_at(1.5)      # 1.5s 프레임 직접 얻기
```

전제는 `interpolate(alpha)`가 **alpha의 순수 함수**라는 것. `begin()`에서 시작/끝 사본을 잡아 두면, 이후 어떤 alpha에서도 상태를 다시 계산할 수 있습니다.

## 데이터 구조

```text
Timeline
  _entries: [{anim, start, run_time, stateful}, ...]
  duration: 마지막 항목의 start + run_time
  _prepared: finalize() 이후 True
  _baseline: 씬의 작성 상태 스냅샷(staggered schedule에만 필요)
  _start_snapshots: 각 애니메이션 begin 시점의 상태
  _frozen_windows: CE의 freeze_current_frame가 만든 [start, end)
```

## finalize()

`finalize()`는 한 번 실행되고, 순서가 중요합니다:

1. **baseline 필요 여부 판단**: 항목들이 모두 0 시작이 아니면(`FrameServer` / `jobs=N`의 전역 타임라인), 먼저 `scene.mobjects`의 전체 상태를 스냅샷합니다.
2. **시작 시간 오름차순**으로 `begin()`. 각 항목 전에 이미 시작된 항목을 자기 start까지 진행시킵니다. 그래야 연쇄 애니메이션(A가 끝나면 B)의 B가 A의 종점을 보지, 씬의 초기 상태를 보지 않습니다.
3. 각 애니메이션의 시작 스냅샷을 기록해, 시크로 "아직 시작 전" 상태를 되돌릴 수 있게 합니다.
4. `Wait`의 frozen/stepped 시맨틱을 해석하고 `_frozen_windows`를 구성합니다.

baseline은 #122의 수정 결과입니다: `begin()`은 `interpolate(0)`을 호출해 자기 것이 아닌 mobject에 쓸 수 있습니다. baseline이 없으면 이 쓰기가 그보다 앞 모든 프레임을 오염시킵니다.

## evaluate(t)

`evaluate(t)`는 씬 상태만 바꾸고 그리지 않습니다:

- **최초 / 순방향**: 씬이 이미 이전 프레임의 상태를 들고 있습니다. 이미 시작된 항목들을 시작 순서대로 진행시키기만 하면 됩니다.
- **역방향 시크 / 첫 staggered**: baseline을 복원한 뒤, "아직 시작 전" 항목들을 시작 스냅샷으로 되립니다(시작 시간 내림차순, 가장 이른 것이 마지막에 쓰이도록).
- **frozen window**: 업데이터를 구동하지 않습니다. 화면은 유지되지만 `_last_t`는 계속 전진하고, 윈도우 직후 첫 프레임에는 이전 프레임의 dt가 들어갑니다.
- **업데이터**: `drive_animation_updaters`는 먼저 애니메이션 자신의 사본을 진행시키고, 그다음 mobject를 보간합니다. CE의 `Scene.update_to_time`에 맞춘 동작.
- **finish 훅**: `finish_hooks=True`면 항목은 끝난 뒤 `finish()`를 한 번 실행하고 종점을 유지합니다. `Blink`처럼 되보간 하면 안 되는 것들이 대상.

## render_at(t)

```text
render_at(t, readback=False)
  ├─ evaluate(t)          # 씬 상태 변경
  ├─ sync(scene)          # 그 상태를 네이티브 명령으로 큐
  ├─ tick()               # 커맨드 버퍼 기록, 제출, present
  └─ request_readback()   # 선택: present 전 이 프레임을 staging으로 복사
```

순서는 뒤집을 수 없습니다: `sync`가 `t`의 상태를 먼저 큐해야 `tick`이 그 프레임을 그립니다. 초기 구현은 순서가 뒤집혀서 `render_at(t)` 후 읽어오면 이전 프레임이 나왔습니다.

## frame_times(fps)

`Timeline.frame_times`는 **play별 국소 프레임 격자**로 시각 리스트를 만듭니다:

- 같은 `start`의 항목들은 한 그룹;
- 각 그룹은 CE의 프레임 수 규칙(`ce_frame_count`);
- frozen wait은 `int()`로 프레임을 셉니다. `round(duration*fps)`가 단일 프레임 재생과 어긋나는 일이 없습니다.

그래서 프레임 번호가 `FramePreview`, `FrameServer`, `record_mp4`, 병렬 워커 모두에서 같은 의미를 가집니다.

## FrameServer

```python
fs = FrameServer(MyScene)      # construct 한 번 + build_timeline
fs.render_frame(1.5)           # O(1)
fs.grab(1.5)                   # 렌더 + 읽어오기
fs.save_frame(1.5, "f.png")
fs.close()
```

`FrameServer`는 기본으로 창을 숨깁니다. `show_frame(t)`로 표시. `save_frame_async`는 PNG 인코딩/쓰기를 스레드 풀로 옮겨, 메인 스레드에는 GPU 읽어오기만 남깁니다.

## 상태가 있는 애니메이션

다음은 alpha의 순수 함수가 아닙니다:

- 누적형 애니메이션(`Rotate`, `Rotating`, `SpeedModifier`, `ChangeSpeed` 등);
- 자기 업데이터를 가진 애니메이션;
- 외부 상태에 의존하는 사용자 `interpolate_mobject`(모듈 레벨 카운터, `Story.state(t)` 등).

`Timeline.add`는 이것들을 `stateful`로 표시하고, `strict=True`는 곧바로 거부합니다. `FrameServer`는 그래도 동작하지만, 임의 시크의 의미는 애니메이션 책임입니다. 사용자 애니메이션은 상태를 mobject 사본에 두거나 `interpolate(alpha)`를 부작용 없이 유지하세요.

## 핵심 파일

- `real_time_manim/timeline.py`: `Timeline`, `finalize`, `evaluate`, `render_at`, `frame_times`
- `real_time_manim/frames.py`: `FrameServer`, `grab`, `save_frame`
- `real_time_manim/window/play.py`: 라이브 `play` 루프
