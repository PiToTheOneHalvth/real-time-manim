# RTM의 녹화 및 창 옵션

RTM에는 `manim` 명령줄이 없고 manim의 `config`도 읽지 않아요: **녹화**는 `real_time_manim.record`의 두 함수(`fast_record_scene`는 최대 속도로 오프라인 / `record_scene`은 실시간으로 창을 보면서)로 하고, **창과 프레임과 프레임 레이트**는 `MLWindow(w, h, fps=...)`가 결정해요: 기본 1920×1080@60이며, 임의의 짝수 변 320–7680 px(면적 ≤ 33.2 Mpx)와 임의의 정수 1–240 fps를 모두 받아요. 이 페이지에서는 RTM 자체의 핵심 매개변수를 다루고, 각 항목마다 클립을 하나씩 붙였어요.

## 매개변수

### `fast_record_scene(...)` (오프라인 고속 녹화)

```python
def fast_record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                      hidden=True, count_only=False, segment=None, overwrite=True,
                      cleanup=True, verbose=True, jobs=None, encoder=None,
                      crf=None, preset=None, bitrate=None, threads=None,
                      vaapi_device=None, device=None) -> dict:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `scene` | `Scene` 클래스 / 인스턴스 / 인수 없는 호출 가능 객체 | —(필수) | 실행할 씬. **넣을 수 있는 것**: 씬 클래스(가장 일반적), 씬 인스턴스, 인수를 받지 않는 아무 함수(예제 참고) |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | 출력 `.mp4`의 **파일 경로**(디렉터리 템플릿이 아님); 하위 디렉터리는 자동으로 만들어지고, 한 씬이 여러 창을 열면 뒤의 창에는 `_partN`이 붙어요 |
| `fps` | `int \| None` | `None` → 60 | 출력 프레임 레이트, 임의의 정수 1–240. 인코더의 `-framerate`와 play의 프레임 그리드를 동시에 결정해요; 범위 밖의 값은 안내 문구 한 줄을 출력하고, 정수가 아니거나 <1 / >240이면 `OutputFormatError`를 발생시켜요(예제 참고) |
| `hidden` | `bool` | `True` | **넣을 수 있는 값** `True`(창이 전혀 뜨지 않고 최대 속도로 오프라인) / `False`(렌더링하는 동안 창을 띄움) |
| `count_only` | `bool` | `False` | 프로브 모드: 프레임 수만 세고, 캡처도 GPU 렌더링도 파일 쓰기도 하지 않아요 |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)`이면 단일 MP4 대신 프레임 범위별 **BMP 디렉터리**를 내보내요(`out_path`가 디렉터리가 됨) |
| `overwrite` | `bool` | `True` | `False`이면 대상 파일이 이미 존재할 때 `FileExistsError`를 발생시켜요 |
| `cleanup` | `bool` | `True` | 녹화 후 이번 실행의 임시 출력물을 제거해요. 공유 `media/Tex` / `media/texts` 캐시는 남아요. `False`이면 이번 실행의 임시 출력물도 유지해요 |
| `verbose` | `bool` | `True` | 창마다 진행 줄을 출력할지 여부 |
| `jobs` | `int \| "auto" \| None` | `None` (`RTM_JOBS`로 기본값 변경) | 병렬 녹화 워커 프로세스 수, 아래 "병렬 녹화" 참고 |
| `encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device` | — | 「인코더 매개변수」 참고 | 인코더와 품질/비트레이트; 기본값은 x264 `-crf 18 -preset fast` |

**반환**: `dict` — `{"out_path": ..., "windows": [...], "files": [...], "with_audio": [...]}`; `files`는 디스크에 실제로 존재하는 출력물이에요(`count_only`일 때는 비어 있음).

**병렬 녹화**(`jobs=N`)는 씬을 여러 프로세스에서 실행해요. 각 워커는 여전히 mobject를 다시 만들어야 하지만(manim 씬은 피클할 수 없음), 비용이 큰 순수 데이터는 한 번만 준비할 수 있어요: `@classmethod prepare()`에 넣고 `prepared()`로 읽으면 돼요. 부모가 한 번 계산하고 각 워커가 피클을 로드해요.

매번 `jobs=`를 넘기지 않으려면 환경 변수를 설정하세요: `export RTM_JOBS=auto`(또는 `RTM_JOBS=4`). 이후 그 셸의 모든 `fast_record_scene`이 이를 따릅니다. 명시적 인자가 우선하며, 변수가 설정돼 있어도 `jobs=1`로 단일 패스를 강제할 수 있습니다. 해석할 수 없는 값은 무시되고 렌더링은 실패하지 않습니다.

단일 패스는 Python 코어 1개와 인코더(16코어 머신에서 약 3코어)만 사용하므로, **멀티코어를 쓰는 유일한 스위치는 병렬화**입니다. 1080프레임 씬 실측: 단일 패스 14.0 s / 3.4코어, `RTM_JOBS=auto` 8.9 s / 8.5코어.

**하지만 짧은 영상에는 `jobs`를 켜지 마세요(실측)**: 워커마다 다시 import하고 씬을 재구성해야 하며(약 2–4 s), `jobs="auto"`는 마지막에 「분할하지 않음」으로 판정되더라도 이미 탐색 비용(`FrameServer` 한 번 생성, 몇 프레임 시험 실행으로 시간 측정)을 치렀어요. 그래서 4 s / 240프레임 영상은 오히려 더 느려져요:

| 설정 | vector | heavy | static |
| --- | --- | --- | --- |
| `jobs=None`(기본) | 13 ms/프레임 | 18 ms/프레임 | 9 ms/프레임 |
| `jobs="auto"` | 14 | 20 | 12 |
| `jobs=4` | 16 | 19 | 15 |

20 s 영상에서야 결과가 뒤집혀요: heavy는 단일 패스 20.9 s → `jobs=4` 17.2 s(1.21×). 경험칙: **< 8 s는 `jobs=None`; 8 s 이상은 `auto`; 긴 영상이거나 같은 씬을 반복해서 다시 렌더링할 때는 고정 `jobs=4`.**

**인코딩 매개변수는 속도에 거의 영향을 주지 않아요**: `crf` 18(기본)과 23의 소요 시간 차이는 노이즈 수준이고(4 s 단편: text 3.24 vs 3.07 s, heavy 4.25 vs 4.41 s), `preset` 기본값은 `fast`예요. ManimCE와 속도를 비교할 때는 `RTM_CRF=23`으로 CE가 고정한 23에 맞추세요, RTM의 18을 CE의 23과 비교하지 마세요.

**ManimCE와 속도 비교**: `scripts/bench/compare.py`를 쓰세요(각 case를 RTM→CE로 번갈아 실행하고 3회 중앙값을 사용). 두 배치로 나눠 돌리지 마세요 — 같은 노트북에서도 앞뒤로 ±15% 흔들려요. CE의 `max_inflight_encoders`(환경 변수 `CE_INFLIGHT`)는 여기서 지렛대가 아니에요: 1→4 실측에서 변화가 없었어요(vector 29→30, heavy 105→107, 이미지 133→145 ms/프레임). CE가 인코딩이 아니라 CPU 래스터화에서 막히기 때문이에요. 1080p60, 4 s 단편, RTM `crf=23` 실측: vector 13 vs 29(2.2×), heavy 18 vs 105(5.8×), text 13 vs 25(1.9×), static 9 vs 19(2.1×), 이미지 10 vs 133(13×), 이미지+마스크 9 vs 236(26×).

> `jobs=N`이 렌더링하는 **프레임**은 단일 패스(`jobs=None`)와 일치합니다(240·1080프레임, updater가 있는 씬까지 검증). 하지만 두 `.mp4` 파일은 바이트 단위로 같지 않습니다. 각 워커가 자기 세그먼트를 따로 인코딩하고 `-c copy`로 이어 붙이므로 세그먼트마다 IDR에서 시작하고 x264 재구성이 조금씩 달라집니다. 렌더러가 같은지 판단하려면 무손실 인코딩(`crf=0`, 재구성이 곧 입력)으로 비교하세요(명령은 `tests/README.md`). 각 애니메이션의 `finish()` 부수 효과에 의존하는 씬은 계속 `jobs=None`을 권장합니다.

```python
from real_time_manim import Scene, prepared, shared_prepare

class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}      # numpy/dict/list만

    def construct(self):
        data = prepared()                      # 녹화 외부에서는 None
        world = shared_prepare("world-v3", build_world)   # 이것도 한 번만
```

`prepared()`는 씬을 직접 실행할 때(레코더 없음) `None`을 반환하므로, 씬을 단독으로도 실행해야 한다면 폴백을 남겨 두세요. `shared_prepare(key, builder, version=...)`는 클래스메서드로 구조를 바꾸기 불편한 경우를 위한 작은 프로세스 간 캐시예요. 빌더의 입력이 바뀌면 `version`을 올리세요.

#### 예제: `scene` (클래스 / 인스턴스 / 인수 없는 호출 가능 객체)

같은 씬을 세 가지 전달 방식으로 세 번 녹화해요: 클래스를 전달하면(RTM이 직접 인스턴스를 만들고 `setup()`+`construct()`를 실행), 인스턴스를 전달하고, 인수를 받지 않는 함수를 전달해요.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class SceneFormDemo(Scene):
    TAG = "scene = class"   # 전달 방식: 클래스 / 인스턴스 / 인수 없는 호출 가능 객체

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        label = Text(self.TAG, font_size=40, color=YELLOW).to_edge(UP)   # 현재 전달 방식을 화면에 표시
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # 파란 사각형
        self.add(label)   # 레이블을 씬에 넣기
        win.play(Create(sq), run_time=0.8)   # 사각형 그리기
        win.play(sq.animate.scale(1.2), run_time=0.6)   # 사각형 확대
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기


class SceneFormInstance(SceneFormDemo):
    TAG = "scene = instance"   # 같은 씬을 인스턴스 형태로 변경


class SceneFormCallable(SceneFormDemo):
    TAG = "scene = callable"   # 같은 씬을 인수 없는 호출 가능 객체 형태로 변경


def run_callable():
    SceneFormCallable().construct()   # 인수 없는 호출 가능 객체 형태: 인수를 받지 않는 함수가 씬을 끝까지 실행


if __name__ == "__main__" and ("scene_forms" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(SceneFormDemo, out_path="scene_class.mp4", verbose=True)   # 클래스: 가장 일반적인 형태
    fast_record_scene(SceneFormInstance(), out_path="scene_instance.mp4", verbose=True)   # 인스턴스: 직접 만들어서 전달
    fast_record_scene(run_callable, out_path="scene_callable.mp4", verbose=True)   # 인수 없는 호출 가능 객체: 전체 흐름을 직접 작성
```

이 코드가 하는 일: 세 하위 클래스는 레이블만 `scene = class` / `scene = instance` / `scene = callable`로 바꾸고 씬 내용은 완전히 같아요. 그다음 `fast_record_scene` 호출 세 번으로 **클래스, 인스턴스, 인수 없는 호출 가능 객체** 세 형태로 녹화하고, 만들어진 세 클립이 영상의 세 패널에 대응해요.

클래스를 전달하면 RTM이 인스턴스를 만들어 `setup()`+`construct()`를 실행하고, 인스턴스를 전달하면 준 인스턴스를 실행하며, 함수를 전달하면 그냥 호출해요. 무엇을 실행할지는 전적으로 그 함수에 달려 있어요(예제에서는 `SceneFormCallable().construct()`).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-scene_forms.mp4" controls width="560"></video>

> 참고: 인수 없는 호출 가능 객체를 전달하면 RTM이 `setup()`을 대신 호출하지 **않아요** — 씬이 `setup()`에 의존한다면(예를 들어 `MovingCameraScene`의 프레이밍 박스는 `setup()`에서 만들어짐) 클래스/인스턴스를 전달하거나 함수 안에서 직접 호출하세요. 평소에는 클래스만 전달하면 돼요.

#### 예제: `out_path` (출력 경로)

`out_path`는 간단히 말해 "파일이 떨어지는 위치"예요: 파일 경로를 직접 주면 되고, 없는 하위 디렉터리는 자동으로 만들어지며, `media_dir` 디렉터리 템플릿 세트를 거치지 않아요.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class OutPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        label = Text("out_path = clips/demo.mp4", font_size=38,
                     color=YELLOW).to_edge(UP)   # 출력 경로를 화면에 표시
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # 파란 사각형
        self.add(label)   # 레이블을 씬에 넣기
        win.play(Create(sq), run_time=0.8)   # 사각형 그리기
        win.play(sq.animate.scale(1.2), run_time=0.6)   # 사각형 확대
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기


if __name__ == "__main__" and ("out_path" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(OutPathDemo, out_path="clips/demo.mp4", verbose=True)   # out_path는 파일 경로를 직접 주고, 하위 디렉터리는 자동 생성
```

이 코드가 하는 일: 씬 내용은 이전 예제와 같고, 호출에 `out_path="clips/demo.mp4"`가 들어간 것만 달라요 — 출력은 `clips/` 하위 디렉터리의 `demo.mp4`로 바로 떨어지고, `clips/`가 없으면 자동으로 만들어져요.

페이지에 삽입된 영상은 이 파일 자체예요(최종적으로 명명 규칙에 따라 `../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4`로 게시됨).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4" controls width="560"></video>

> 참고:
>
> - `out_path`를 전달하지 않으면 기본으로 `~/Downloads/output.mp4`에 쓰기 때문에, 데스크톱 다운로드 디렉터리를 실수로 가득 채우기 쉬워요 — 매번 경로를 명시하는 편이 좋아요.
> - 창이 여러 개인 씬에서는 두 번째 창이 `xxx_part2.mp4`에 쓰니까, 직접 준 파일 이름과 충돌하지 않게 하세요.

#### 예제: `fps` (프레임 레이트 설정 가능)

같은 씬에서 `fps=30`과 `fps=60`을 각각 요청해 클립을 하나씩 녹화해요: **두 클립 모두 요청한 대로 출력돼요** — 30 fps는 57프레임, 60 fps는 114프레임이고 길이는 모두 1.90 s예요. 프레임 그리드(`ce_frame_count`)도 그 프레임 레이트로 배치되므로 `scene.time`의 진행과 애니메이션 리듬이 프레임 레이트를 따라가요; 60 fps 영상을 빠르게/느리게 재생하는 것이 아니에요.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class FpsDemo(Scene):
    FPS = 30   # 요청 프레임 레이트: 30이면 정말 30 fps로 출력 (60 fps의 절반 프레임 수)

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        label = Text("fps = %d" % self.FPS, font_size=40, color=YELLOW).to_edge(UP)   # 요청한 프레임 레이트를 화면에 표시
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # 파란 사각형
        self.add(label)   # 레이블을 씬에 넣기
        win.play(Create(sq), run_time=0.8)   # 사각형 그리기
        win.play(sq.animate.scale(1.2), run_time=0.6)   # 사각형 확대
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기


class FpsDemo60(FpsDemo):
    FPS = 60   # 같은 씬, 60 fps 요청


if __name__ == "__main__" and ("fps" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(FpsDemo, out_path="fps_30.mp4", fps=30, verbose=True)   # fps=30: 30 fps로 출력 (프레임 그리드도 30으로 바뀜)
    fast_record_scene(FpsDemo60, out_path="fps_60.mp4", fps=60, verbose=True)   # fps=60: 같은 씬, 114프레임
```

이 코드가 하는 일: 두 클립은 호출의 `fps=30` / `fps=60`만 다르고(씬은 숫자를 레이블에 표시할 뿐이에요), 차이는 전부 타임라인에 있어요: 30 fps 구간은 1.90 s에 57프레임, 60 fps 구간은 114프레임이며 화면에서 움직임의 속도는 같아요.

30 fps(1920×1080, 57프레임):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-30.mp4" controls width="560"></video>

60 fps(1920×1080, 114프레임):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-60.mp4" controls width="560"></video>

> 참고: 범위 밖의 정수(예: 75)는 그대로 렌더링하고 `[rtm] 75 fps is outside the tested rates ...` 한 줄만 출력해요; 정수가 아니거나 <1, >240이면 `OutputFormatError`를 발생시키며 조용히 60으로 바꾸지 않아요.

#### 예제: `count_only` / `segment` / `overwrite` / `cleanup` / `verbose` (클립 없음)

이 다섯 매개변수는 "녹화할지, 어디에 녹화할지, 덮어쓸지, 임시 디렉터리를 유지할지, 말을 할지"를 바꿔요. 화면 내용은 완전히 같아서(영상이 아예 안 나올 수도 있음) 코드와 측정된 출력만 제시하고 영상은 없어요. 아래 프로브는 데모 스크립트에 들어 있으니 `python 05-RTM-Record-and-Window-Options.py probes`로 재현할 수 있어요:

```python
if __name__ == "__main__" and "probes" in sys.argv[1:]:
    result = fast_record_scene(FpsDemo, out_path="probe_count.mp4", count_only=True, verbose=True)   # count_only: 프레임 수만 세고 캡처도 파일도 없음
    print("count_only return value: ", result)   # out_path는 평소처럼 반환되지만 파일은 디스크에 없음
    fast_record_scene(FpsDemo, out_path="probe_bmp", segment=(0, 30), verbose=True)   # segment: MP4가 아니라 프레임 범위별 BMP 디렉터리 내보내기
    fast_record_scene(FpsDemo, out_path="probe_clean.mp4", cleanup=False, verbose=True)   # cleanup=False: 이번 실행의 임시 출력물 유지
    try:
        fast_record_scene(FpsDemo, out_path="probe_clean.mp4", overwrite=False, verbose=True)   # overwrite=False: 대상이 이미 있으면 오류
    except FileExistsError as exc:
        print("overwrite=False error: ", exc)   # FileExistsError: 대상이 이미 존재
    fast_record_scene(FpsDemo, out_path="probe_quiet.mp4", verbose=False)   # verbose=False: 진행 줄을 출력하지 않음
```

측정된 출력(순서대로):

| 매개변수 | 측정된 동작 |
| --- | --- |
| `count_only=True` | `[FastRecord] Count: 114 frames`를 출력하고, 파일을 쓰지 않아요. 반환값의 `files`는 빈 리스트예요 |
| `segment=(0, 30)` | `[FastRecord] BMP mode (0, 30)`과 `[FastRecord] BMP: 30 frames in ...`을 출력해요. 디렉터리에는 `frame_000000.bmp` ~ `frame_000029.bmp`가 들어 있어요 |
| `cleanup=False` | 이번 실행의 임시 출력물이 제자리에 남아요(기본적으로 이것만 제거되고, 공유 캐시는 항상 남아요) |
| `overwrite=False` | 대상이 이미 존재하면 `FileExistsError: target already exists: ... (pass overwrite=True to replace it)`를 발생시켜요 |
| `verbose=False` | `[record] window #1 -> ...` / `[FastRecord] ...` 같은 진행 줄을 출력하지 않아요 |

> 참고:
>
> - `segment`는 **BMP 시퀀스**를 내보내요(비압축이라 디스크 공간을 많이 차지함). 프레임 단위 도구 체인에 연결할 때 쓰고, "이 애니메이션이 몇 프레임인지"만 알고 싶다면 가장 빠른 `count_only=True`를 쓰세요.
> - `overwrite=False`의 보호는 파일 존재 여부만 보고 내용은 비교하지 않아요 — 배치 스크립트에서 덮어쓰기를 막기에 잘 맞아요.

### `record_scene(...)` (보이는 창에서 실시간 녹화)

```python
def record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                 overwrite=True, cleanup=True, verbose=True, encoder=None,
                 crf=None, preset=None, bitrate=None, threads=None,
                 vaapi_device=None, device=None) -> dict:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `scene` | `Scene` 클래스 / 인스턴스 / 인수 없는 호출 가능 객체 | —(필수) | 실행할 씬. 세 형태는 `fast_record_scene`과 같아요 |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | 출력 `.mp4` 파일 경로, 위와 같음 |
| `fps` | `int \| None` | `None` → 창 자체의 프레임 레이트(기본 60) | 캡처 프레임 레이트, 임의의 정수 1–240; 테스트되지 않은 프레임 레이트는 경고 한 번만 출력해요 |
| `overwrite` | `bool` | `True` | `fast_record_scene`과 같음 |
| `cleanup` | `bool` | `True` | `fast_record_scene`과 같음 |
| `verbose` | `bool` | `True` | `fast_record_scene`과 같음 |
| `encoder` 등 | — | 「인코더 매개변수」 참고 | `fast_record_scene`과 같음 (실시간 파이프라인도 ffmpeg로 바로 보내요) |

`fast_record_scene`과의 차이는 딱 하나예요: **창이 보여야 해요**. 애니메이션이 실시간으로 재생되고, 보는 동안 백그라운드 스레드가 화면을 가져가요(내부적으로는 `win.start_record(...)` ... `win.stop_record()`). 누군가에게 보여 주면서 렌더링하는 상황에 맞고, 클립을 대량으로 만들 때는 `fast_record_scene`이 훨씬 빨라요.

#### 예제: `record_scene`

같은 애니메이션을 실시간 녹화로 돌려요: 보이는 창이 뜨고, 벽시계 시간에 맞춰 끝까지 재생되며, 백그라운드 스레드가 화면을 캡처해 mp4로 합성해요.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class RecordSceneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        label = Text("record_scene = live window", font_size=38,
                     color=YELLOW).to_edge(UP)   # 실시간 녹화: 창이 보임
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # 파란 사각형
        self.add(label)   # 레이블을 씬에 넣기
        win.play(Create(sq), run_time=0.8)   # 사각형 그리기
        win.play(sq.animate.scale(1.2), run_time=0.6)   # 사각형 확대
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기


if __name__ == "__main__" and ("record_scene" in sys.argv[1:] or not sys.argv[1:]):
    record_scene(RecordSceneDemo, out_path="record_scene.mp4", fps=60, verbose=True)   # 보이는 창에서 실시간 녹화: 창을 띄우고 실제 시간으로 실행
```

이 코드가 하는 일: 씬 내용은 이전과 같고(레이블만 `record_scene = live window`로 바뀜), 녹화는 `record_scene`으로 진행해요 — 창이 실제로 뜨고 애니메이션이 끝까지 재생되는 걸 볼 수 있으며, 콘솔에는 `[Record] Recording to ... at 60 fps`가 출력되고, 마지막에 `Captured N frames in X.Xs (... fps), encoding ...`을 보고해요.

출력 영상의 타이밍은 실제 재생과 일치해요.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-record_scene.mp4" controls width="560"></video>

> 참고: 실시간 녹화의 **프레임 수는 오프라인 렌더링과 정렬된다고 보장할 수 없어요** — 벽시계 시간(창 시작/마무리 시간 포함)을 따르고, 캡처 속도도 기기 성능에 제한돼요(이 기기에서 약 6.5프레임/초로 캡처 측정됨. 클립은 실제 길이에 맞춰 60fps로 재배열되므로 화면이 조금 끊겨 보일 수 있지만 리듬은 맞아요: 130프레임 / 2.17초, 오프라인의 114프레임 / 1.90초와 비교).
>
> 프레임 단위로 재현 가능한 출력을 원하면 `fast_record_scene`을 쓰세요.

### 인코더 매개변수 (`encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`)

두 녹화 함수 모두 같은 인코더 매개변수 묶음을 받고, 기본값이 이 문서의 모든 수치와 모든 클립의 출처예요: **x264 `-crf 18 -preset fast`**. 하나도 넘기지 않으면 ffmpeg 명령이 이전과 바이트 단위로 같아요.

| 매개변수 | 환경 변수 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | 아무 ffmpeg H.264 인코더: `h264_vaapi`(Linux 내장/외장 GPU), `h264_nvenc`(NVIDIA), `h264_qsv`(Intel QSV), `h264_videotoolbox`(macOS) |
| `crf` | `RTM_VIDEO_CRF` | `18` | 품질 0–51(작을수록 좋음): x264의 CRF, NVENC의 CQ, VAAPI의 QP, QSV의 global_quality. 하드웨어 인코더에는 비트레이트 대신 이 값을 줘요 |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | x264 / NVENC의 속도 등급(`ultrafast` … `veryslow`); 해당 옵션이 없는 인코더는 무시해요 |
| `bitrate` | `RTM_VIDEO_BITRATE` | 하드웨어 기본 `12M` | 품질 대신 비트레이트를 사용; `-bufsize`는 비트레이트의 2배 |
| `threads` | — | 인코더가 선택 | 인코딩 스레드 수 제한; `jobs=N` 병렬일 때 `(cpu - jobs) / jobs`로 자동 계산 |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | 첫 번째 `/dev/dri/renderD*` | `*_vaapi`의 렌더 노드; 머신에 없으면 `ValueError`를 던지고 `libx264`로 돌아가라고 안내해요 |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   # Linux 하드웨어 인코딩
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")   # NVIDIA 실시간
```

측정(Intel Arc 내장 GPU, 1080p60, 매 프레임 변하는 화면): `h264_vaapi`는 한 프레임을 **5.3 ms**에 인코딩하고, 같은 품질의 x264는 **14.2 ms**가 걸려 CPU 시간이 6배 적어요(`crf=20`에서 원본 대비 PSNR 47 dB). 하지만 RTM은 보통 단일 씬이 먼저 렌더링에 묶이므로, 하드웨어 인코딩은 주로 CPU를 아껴 `jobs=N`에 코어를 내줘요; 기본값은 여전히 x264이고 기존 클립과 벤치마크 데이터는 그대로예요.

> VAAPI는 시스템에 Intel iHD 드라이버(`intel-media-driver`)가 설치되어 있어야 하며, 없으면 ffmpeg가 `Failed to initialise VAAPI connection`을 보고해요. 인코더를 쓸 수 없을 때는 ffmpeg 자체의 오류(`Unknown encoder ...`)가 나며, **조용히 x264로 돌아가지 않아요**.

### macOS: VideoToolbox(기본)

macOS의 오프라인 녹화는 **더 이상 기본적으로 ffmpeg 파이프라인을 거치지 않아요**: 프레임이 GPU에서 곧바로 VideoToolbox(AVAssetWriter)로 넘어가며, 1080p 읽기나 파이프가 없어요; 숨김 녹화는 창 present도 건너뛰어요(`RTM_NO_PRESENT`, macOS 기본 켜짐). M4 측정(1080p60, 240프레임, 5회):

| 씬 | CE 0.21 | RTM 기본(VT) | 파이프 강제(`RTM_MAC_VT=0`) |
| --- | ---: | ---: | ---: |
| text | 10 ms/프레임 | **10** | 12 |
| static | 8 | **8** | 8 |

- **`RTM_MAC_VT=0`**은 x264 파이프라인으로 돌아가요; 위의 「인코더 매개변수」는 파이프에만 적용되고 VT에는 효과가 없어요.
- **`RTM_VT_BITRATE`**(기본 `12000000`)는 미디어 엔진의 목표 비트레이트를 정해요.
- 빌드에 `Vulkan_VTStart`가 없으면(구 dylib) 또는 머신에 하드웨어 인코더가 없으면 **자동으로 파이프로 대체**되며 오류가 나지 않아요.
- 회귀 검사: `python scripts/bench/mac_vt_verify.py`(frozen hold 240프레임, present/no-present의 framemd5 일치, pipe 바이트 단위 일치).

### 실행 스위치(진단 / 정적 프레임 레이어 / 컴파일 힌트)

이 스위치들은 함수 시그니처에 들어가지 않고 환경 변수로 직접 설정하며, 비어 있지 않은 값이면 적용돼요:

| 환경 변수 | 기본 | 역할 |
| --- | --- | --- |
| `RTM_DIAGNOSTICS` | 설정 안 함 | 비어 있지 않으면: `play`가 끝날 때마다 통계 한 줄 출력(아래 참고) |
| `RTM_NO_STATIC_LAYER` | 설정 안 함(정적 프레임 레이어 켜짐) | 비어 있지 않으면: 정적 프레임 레이어를 끄고 매 프레임 전체를 그려요 |
| `RTM_NO_PRESENT` | 숨김 녹화 + macOS일 때 자동 켜짐 | `1` / `0`으로 강제 켜기/끄기(X11, Windows는 기본적으로 강제하지 않아요) |
| `RTM_WAIT_POPUP` | `1` | `0`: 수식 컴파일 대기 안내 창을 꺼요 |
| `RTM_WAIT_POPUP_DELAY` | `0.35` | 안내 창이 뜨기 전까지 기다리는 시간(초) |
| `RTM_WAIT_ICON` | 내장 `wait.ico` | 안내 창 아이콘 지정 |
| `RTM_LANG` | 시스템 따름 | 안내 창 언어: `zh` / `en` / `ja` / `ko` |

#### `RTM_DIAGNOSTICS=1`: `play`마다 한 줄

```text
[rtm] play 1: 240f 1.79s | static=on mesh=0v tex_uploads=0 post=off
```

| 필드 | 의미 |
| --- | --- |
| `240f` / `1.79s` | 이 `play` 구간의 프레임 수와 실제 시간 |
| `static=on` / `off` | 정적 프레임 레이어가 이 구간에서 동작했는지 |
| `mesh=0v` | 이 구간에서 가장 큰 3D 메시 배치의 정점 수 |
| `tex_uploads` | 이 구간에 새로 업로드한 텍스처 장수 |
| `post=off` | 블룸 / 톤매핑(`set_post`)이 켜져 있는지 |

「어느 구간이 느린지」 찾을 때 가장 직접적이에요: 렌더링이 느리면 `static`, 텍스처가 자주 바뀌면 `tex_uploads`, 3D 씬이면 `mesh`를 봐요.

#### 정적 프레임 레이어(기본 켜짐, `RTM_NO_STATIC_LAYER`로 끔)

오프라인 숨김 녹화(`fast_record_scene`, 기본 `hidden=True`)에서 이 `play` 구간의 일부가 **변하지 않는다고 증명할 수 있으면**(updater 없음, 3D 메시 없음, 사용자 지정 카메라 / 카메라 이미지 없음), RTM은 그것을 한 장의 그림으로 베이킹하고 이후 프레임에서는 움직이는 mobject만 다시 그려요. `RTM_DIAGNOSTICS`의 `static=on`이 동작 중이라는 표시예요.

**베이킹되는 것은 항상 「첫 번째 움직이는 루트 앞」 구간이에요**: 정적 프레임 레이어는 배경으로 한 번 그려지므로, 움직이는 물체 뒤에 있는 정적 물체(예: 애니메이션 위에 덮인 제목 판)는 베이킹에 들어가지 않고 원래 순서대로 나중에 그려져요 — ManimCE의 `static_mobjects` 접미사 규칙과 같아요. `static=off`는 그런 정적 프리픽스가 없어서일 수도 있어요.

이 기기 static 벤치마크(사각형 1200개 + 라벨 8개 + 회전하는 사각형 하나, 240프레임): **15 ms/프레임**, `RTM_NO_STATIC_LAYER=1`로 끄면 **70 ms/프레임**.

> 켜고 끄는 것이 **바이트 단위로 같지는 않아요**: 무손실 인코딩(`encoder="ffv1"`)으로 프레임을 비교하면 이 기기 이 씬에서 약 **0.15%**의 픽셀이 달라요(가장 큰 차이는 20레벨 정도). 모두 「움직이는 물체의 안티에일리어싱 경계가 정적 물체의 AA 경계 위에 겹치는」 위치예요 — 정적 프레임 레이어는 정적 내용을 먼저 한 장으로 resolve한 뒤 합성하므로 두 레이어의 AA 순서를 재현할 수 없어요. ManimCE의 `static_image`도 같은 방식이라 RTM만의 편차는 아니에요. `mp4`의 md5는 인코더가 이 잔차를 이어받아 전체가 달라지므로 렌더링 차이의 척도로 쓰지 마세요. 기존 파일을 엄격히 재현해야 할 때는 `RTM_NO_STATIC_LAYER=1`로 다시 녹화하세요.

### `MLWindow(w, h, hidden, device)` (창과 프레임)

```python
def __init__(self, w=None, h=None, hidden=None, *, fps=None, device=None):
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `w` | `int \| None` | `None` → 1920 | 출력 너비(픽셀). 임의의 짝수 320–7680을 받아요; 홀수, <320, >7680, 면적 >33.2 Mpx이면 `OutputFormatError`를 발생시켜요 |
| `h` | `int \| None` | `None` → 1080 | 출력 높이, 위와 같아요; `w*h`가 `config.frame_width = frame_height * w / h`를 결정해요 |
| `fps` | `int \| None` | `None` → 60 | 출력 프레임 레이트, 정수 1–240(키워드 매개변수) |
| `hidden` | `bool \| None` | `None` → 클래스 속성 `_hidden_default`를 따름 | **넣을 수 있는 값** `True`(숨겨진 창으로 생성) / `False` / `None`(기본값을 따름). 보통 직접 전달하지 않아요: `fast_record_scene(hidden=...)`가 이미 설정해 줘요 |
| `device` | `int \| str \| None` | `None` → 자동 | 어느 그래픽 카드를 쓸지, 아래 「그래픽 카드 선택」 참고 |

#### 그래픽 카드 선택(`device` / `RTM_VULKAN_DEVICE`)

기본값은 **외장 GPU 우선**이에요: 하이브리드 그래픽 머신에서 더 이상 열거된 첫 번째 카드(보통 내장)를 조용히 잡지 않아요. 창을 초기화할 때 실제로 쓴 카드를 출력해요:

```text
[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]
```

| 표기 | 의미 |
| --- | --- |
| 전달 안 함 / `None` / `"auto"` | `discrete` 우선, 없으면 VRAM이 가장 큰 장치 |
| `0`, `1` … | `vkEnumeratePhysicalDevices`의 순번 |
| `"discrete"` / `"integrated"` / `"virtual"` / `"cpu"` | 그 유형에서 VRAM이 가장 큰 장치 |
| `"5080"`, `"nvidia"`, `"radeon"` | 장치 이름의 **대소문자 무시 부분 문자열** |

`MLWindow`, `fast_record_scene`, `record_scene`, `FrameServer` 모두 `device=`를 받으며, 환경 변수 `RTM_VULKAN_DEVICE`를 직접 설정해도 돼요. **매칭에 실패하면 모든 장치를 나열하고 오류를 내며**, 조용히 다른 카드로 바꾸지 않아요:

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   #이름으로
MLWindow(1920, 1080, device=0)                          #순번으로
record_scene(MyScene, "live.mp4", device="discrete")    #유형으로
```

**출력 사양**: 기본값은 `1920×1080@60`이에요(`SUPPORTED_WIDTH/HEIGHT/FPS`는 상한이 아니라 기본값일 뿐이에요). 요청한 크기/프레임 레이트는 그대로 반영되고, 검증은 `real_time_manim/output_format.py`에 모여 있어요: 짝수 변 320–7680 px, 면적 ≤ 33.2 Mpx, 정수 프레임 레이트 1–240; 범위 밖의 유효한 조합은 안내 문구 한 줄을 출력하고, 터무니없는 값은 규칙을 지목하며 `OutputFormatError`를 발생시켜요. 16:9가 아니면 `config.frame_width`가 픽셀 종횡비를 따라가므로(`8 * w / h`), `to_edge`/`to_corner`의 위치가 ManimCE와 일치해요.

창이 만들어진 뒤 `win.scene = self`로 manim 씬을 바인딩하고, `win.play(...)`로 재생을 구동하며, `win.close()`로 마무리해요(**녹화 헬퍼로 감싸진 경우** 인코딩도 함께 끝내요: `record._AutoRecord`가 실제 `MLWindow.close()` 전에 `_finish_fast_record()` / `stop_record()`를 실행해요. 이 페이지의 `enable_fast_record` 섹션 참고).

#### 예제: `w` / `h` / `hidden` (강하게 연관된 매개변수 묶음)

두 클립은 각각 다른 크기(960×540 / 1080×1080)를 요청하고, 출력도 그 두 크기예요 — 창은 더 이상 출력 크기를 결정하지 않고, 표시 여부는 데스크톱에 창이 뜨는지에만 영향을 줘요. 1:1 구간은 새로운 종횡비 규칙도 보여 줘요: `frame_width`가 8이 되고 중앙 정렬과 `to_edge(UP)` 위치가 ManimCE와 일치해요.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class MLWindowDemo(Scene):
    SIZE = "MLWindow(1920, 1080)  hidden=True"   # 창 매개변수: 크기 + 숨김 여부
    W, H = 960, 540   # 창 크기: 요청한 만큼 출력(짝수 변, 320–7680)

    def construct(self):
        win = MLWindow(self.W, self.H)   # RTM 창 생성: "w" / "h"가 바로 이 두 매개변수
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        label = Text(self.SIZE, font_size=38, color=YELLOW).to_edge(UP)   # 이 창 매개변수 묶음을 화면에 표시
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # 파란 사각형
        self.add(label)   # 레이블을 씬에 넣기
        win.play(Create(sq), run_time=0.8)   # 사각형 그리기
        win.play(sq.animate.scale(1.2), run_time=0.6)   # 사각형 확대
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기


class MLWindowBig(MLWindowDemo):
    SIZE = "MLWindow(1080, 1080)"   # 1:1로 교체: 픽셀 종횡비에 따라 화면 너비가 8이 됨(frame_width = 8 * w / h)
    W, H = 1080, 1080   # 정사각형 출력: to_edge(UP) / 중앙 정렬도 여전히 ManimCE와 일치


if __name__ == "__main__" and ("mlwindow" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(MLWindowDemo, out_path="mlwin_small.mp4", hidden=True, verbose=True)   # hidden=True: 창이 전혀 뜨지 않음(화면에 들어가지 않는 크기는 항상 이것)
    fast_record_scene(MLWindowBig, out_path="mlwin_big.mp4", hidden=True, verbose=True)   # 1:1 출력: 중앙 요소 위치는 frame_width가 결정
```

이 코드가 하는 일: `MLWindowDemo`는 `MLWindow(1920, 1080)`을, `MLWindowBig`은 `MLWindow(1080, 1080)`을 요청해요; 두 구간 모두 `hidden=True`(오프라인 최대 속도, 팝업 없음)이고 레이블이 요청한 크기를 화면에 적어요.

960×540(16:9):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-540.mp4" controls width="560"></video>

1080×1080(1:1, `frame_width` = 8):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-1080.mp4" controls width="560"></video>

> 참고:
>
> - 보이는 창(`hidden=False`)의 크기는 창 관리자가 결정해요: 화면에 들어가지 않는 크기는 창 관리자가 바꾸고, 녹화는 실제 drawable 크기를 요청한 크기로 다시 스케일해요; 정확한 큰 크기가 필요하면 `hidden=True`를 쓰세요.
> - `hidden=False`이면 창이 포커스를 빼앗고, 녹화 후 자동으로 닫혀요.

### `MLWindow.set_post(...)` (블룸 / 톤맵)

```python
def set_post(self, enabled=True, *, bloom=None, threshold=None, knee=None,
             exposure=None, radius=None, tonemap=None)
```

이 창의 네이티브 포스트 패스를 켜요. 모두 선택 사항이고,
빠뜨린 매개변수는 현재 값을 유지해요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `enabled` | `bool` | `True` | `False`이면 복사와 모든 포스트 패스를 건너뛰어요. 그러면 화면은 포스트 없음 경로와 정확히 같아요 |
| `bloom` | `float` | `0.6` | 흐린 하이라이트를 얼마나 더할지(`0`이면 글로우 비활성화) |
| `threshold` | `float` | `0.82` | 픽셀이 브라이트 패스로 들어가는 루마 기준값 |
| `knee` | `float` | `0.12` | `threshold` 주변의 소프트 니 폭 |
| `exposure` | `float` | `1.0` | 톤 커브 전에 곱하는 값 |
| `radius` | `float` | `1.6` | 반해상도 텍셀 단위의 블러 반경 |
| `tonemap` | `str` | `"none"` | `"none"`, `"aces"` 또는 `"reinhard"` |

```python
class BloomDemo(Scene):
    def construct(self):
        win = MLWindow()
        win.scene = self
        win.set_post(bloom=0.9, threshold=0.65, tonemap="aces")
        self.add(Circle(radius=1.2, color=WHITE, fill_opacity=1, stroke_width=0))
        win.play(Wait(1.0))
        win.close()
```

참고:

- 패스는 씬이 해석된 뒤, 읽기/표시 전에 실행되므로 `win.screenshot(...)`, `fast_record_scene`, `record_scene` 모두에 포함돼요.
- `set_post(bloom=0, tonemap="none")`은 포스트를 끈 것과 픽셀 단위로 같아요.
- `tonemap="aces"`는 실제 그레이드예요(흰색 255가 ~204가 되고 중간톤이 올라감). 이미 밝은 씬에 쓰면 `exposure`로 보정하세요. `"none"`은 기본 이미지를 그대로 두고 글로우만 더해요.
- 비용은 전체 해상도 복사 한 번과 1/4 해상도 패스들이에요. 1080p에서 측정했을 때 프레임 시간 노이즈 안에 머물러요.
- 코드 없이: `RTM_POST=1`(또는 `RTM_POST=aces`)이면 모든 창에서 켜져요. `RTM_POST_BLOOM`, `RTM_POST_THRESHOLD`, `RTM_POST_KNEE`, `RTM_POST_EXPOSURE`, `RTM_POST_RADIUS`, `RTM_POST_TONEMAP`이 값을 덮어써요.

### `MLWindow.enable_fast_record(...)` (저수준 녹화 진입점)

```python
def enable_fast_record(self, path, fps=None, segment=None, hidden=True,
                       count_only=False, encoder=None, crf=None, preset=None,
                       bitrate=None, threads=None, vaapi_device=None):
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `path` | `str` | —(필수) | MP4 출력 경로(파이프 모드) 또는 `segment` 모드의 BMP 프레임 디렉터리 |
| `fps` | `int \| None` | `None` → 60 | 프레임 레이트; 정수 1–240, 범위 밖이면 안내 문구 한 줄 출력 |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` → BMP 디렉터리 모드 |
| `hidden` | `bool` | `True` | 창 숨기기(win32에서는 `ShowWindow(SW_HIDE)`) |
| `count_only` | `bool` | `False` | 프레임 수만 세기: 캡처도 GPU 렌더링도 없음 |

`fast_record_scene` 내부에서는 `MLWindow`를 만든 뒤 정확히 이것을 호출해요. **인코딩 마무리는 `fast_record_scene` / `record_scene`이 설치한 `record._AutoRecord`가 감싼 `close`가 담당하는데, 먼저 `_finish_fast_record()`(또는 `stop_record()`)를 호출한 다음 실제 `MLWindow.close()`를 실행해요** (`record.py:181-186`, `window/recording.py:217-221`).

평소에는 `fast_record_scene`이면 충분하고, 창을 직접 제어해야 할 때만 이 계층을 쓰세요. 실시간 녹화의 저수준 대응물은 `win.start_record(path, fps=60)` ... `win.stop_record()`예요(`record_scene`이 쓰는 쌍이 바로 이것이에요).

이 섹션에는 클립이 없어요. 모든 매개변수가 `fast_record_scene`과 이름과 의미를 공유하고, 화면 효과는 위의 해당 예제에 있어요.

> 참고: 이 계층을 직접 쓰면 마무리 책임도 직접 져야 해요 — `MLWindow.close()` 자체는 **녹화 인코딩 마무리를 하지 않고**, **`enable_fast_record(...)` + `win.close()`를 손으로 호출해도 마무리되지 않아요**. 내부 `win._finish_fast_record()`를 호출해야 해요(내부 API라 일반 씬에서는 필요 없음). 잊으면(`fast_record_scene`을 거치는 경우라면 `win.close()`를 잊는 것) ffmpeg 파이프가 닫히지 않아 영상이 불완전하거나 존재하지 않아요.
>
> 또한 `segment` 모드에서 쓰는 BMP 파일 이름은 `frame_000000.bmp`부터 시작하니 필요에 따라 정렬하세요.

**요약**: 클립을 만드는 데는 세 가지가 필요해요 — 씬을 `fast_record_scene`(보이는 창을 원하면 `record_scene`)에 전달하고, 파일을 `out_path`에 지정하고, 형식(너비, 높이, 프레임 레이트)은 `MLWindow(w, h, fps=...)` 또는 녹화 함수의 `width=/height=/fps=`가 결정해요; 나머지 `config`/명령줄 습관은 모두 버려야 해요.

배경색은 유일하게 연결된 config 키예요. [01-품질-및-출력](01-품질-및-출력.md)을 참고하세요.

클립 상태: `scene_forms` 342프레임 / 5.70초, `out_path` 114프레임 / 1.90초, `fps-30` 57프레임 / 1.90초(30 fps), `fps-60` 114프레임 / 1.90초, `mlwindow-540`과 `mlwindow-1080`은 각각 114프레임 / 1.90초; `record_scene` 130프레임 / 2.17초. 두 fps 클립의 화면은 프레임 단위로 정렬되어 있고 프레임 수만 다릅니다 — 프레임 레이트가 실제로 반영된다는 증거예요.

---

관련: [01-품질-및-출력](01-품질-및-출력.md) | [03-경로-및-창](03-경로와-창.md) | [04-ManimCE-CLI-치트시트](04-ManimCE-CLI-치트-시트-RTM에서는-지원하지-않음.md)