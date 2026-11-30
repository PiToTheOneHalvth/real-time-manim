# 섹션, 부제목, 사운드

세 가지로 구성된 렌더 출력 제어 세트 중에서 RTM은 **사운드**와 **부제목**을 지원해요: `Scene.add_sound`는 녹화 중에 캡처되어 MP4 오디오 트랙에 믹싱되고, `win.play(..., subcaption=...)`의 부제목은 녹화가 끝날 때 `.srt`로 기록돼요.

섹션(`next_section`)과 `Scene.add_subcaption`을 직접 호출하는 것은 여전히 manim의 파일 라이터에 의존해요. RTM은 그 경로를 타지 않기 때문에 호출해도 오류가 나지 않지만 **아무것도 만들어내지 않아요**. 페이지 끝에는 RTM에서 사용할 수 없는 OpenGL 대화형 디버그 API가 정리되어 있어요.

## 매개변수

### `Scene.add_sound`

```python
def add_sound(self, sound_file: str, time_offset: float = 0, gain: float | None = None, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `sound_file` | `str` | — | 오디오 파일 경로 (`.wav` / `.mp3`). 상대 경로는 **작업 디렉터리** 기준으로 해석되므로, 절대 경로를 권장해요 |
| `time_offset` | `float` | `0` | **현재 시점**으로부터 몇 초 뒤에 재생을 시작할지; 음수도 가능해요 |
| `gain` | `float \| None` | `None` | **dB** 단위의 볼륨 게인 (배수가 아니에요): `6.0`은 약 두 배 크게, `-6`은 절반 크게, `None`/`0`은 원래 볼륨이에요 |
| `**kwargs` | `Any` | — | 전달되는 값: 지원되는 것(예: `gain_to_background` → pydub의 `gain_during_overlay`)은 적용되고, 지원되지 않는 키워드는 조용히 버려지지 않고 **명시적인 경고를 출력**해요 |

현재 시점(선택적 오프셋 포함)에 오디오 세그먼트를 삽입해요. 녹화 중에 RTM은 `audio_track` 훅을 통해 모든 `add_sound`를 캡처하고, 렌더링이 끝난 뒤 모든 사운드를 하나의 트랙으로 믹싱해서 ffmpeg으로 결과 MP4에 먹싱해요(비디오 스트림은 다시 인코딩하지 않아요).

라이브 창 자체는 소리를 내지 않아요. 사운드는 오직 녹화 결과물에만 존재해요.

#### 예제: `Scene.add_sound`

두 번의 "삑" 소리: 첫 번째는 0.5초 지점에서 +6 dB 게인으로, 두 번째는 원이 완성되는 순간에 원래 볼륨으로(대조용) 재생돼요. 소리가 어디에 떨어지는지 들어본 뒤, 원 위의 `Indicate`가 박자를 맞추는지 확인해 보세요.

```python
import os

from real_time_manim import Scene, Circle, ORANGE, Create, Indicate
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddSoundDemo(Scene):
    GAIN = 6.0   #볼륨 게인(dB): 0으로 바꾸면 원래 볼륨, -6이면 더 조용해요

    def construct(self):
        win = MLWindow(960, 540)   #RTM 창을 만들어요
        win.scene = self   #"self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   #씬 메서드가 내부적으로 self.play를 호출하므로 먼저 연결해 둬요
        beep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "beep.wav")   #예제용 "삑" 소리
        self.add_sound(beep, time_offset=0.5, gain=self.GAIN)   #0.5초 지점에서 한 번 삑 (더 크게)
        dot = Circle(radius=0.9, color=ORANGE)   #원 하나
        self.add(dot)   #원을 화면에 올려요
        win.play(Create(dot), run_time=1.0)   #이 원을 1.0초 동안 그려요
        self.add_sound(beep, time_offset=0, gain=0)   #바로 지금(1.0초 지점) 한 번 더 삑, 게인 없이, 대조용으로
        win.play(Indicate(dot), run_time=0.6)   #원을 Indicate로 강조하면서 두 번째 소리와 박자를 맞춰요
        win.play(Wait(0.6))   #0.6초 기다려 소리의 잔향이 남을 여유를 줘요
        win.close()   #RTM 창을 닫아요
```

이 코드가 하는 일: 시작하자마자 첫 번째 "삑"을 등록하고(`time_offset=0.5`는 지금부터 0.5초 뒤에 울린다는 뜻이고, `gain=6.0`은 눈에 띄게 더 커요), 이어서 원을 1초에 걸쳐 그려요. 원이 완성되는 순간 두 번째 "삑"을 등록하고(게인 없음), 곧바로 `Indicate`로 원을 커졌다 작아지게 하며 그 소리와 박자를 맞춘 뒤, 마지막으로 0.6초를 기다려 마무리해요.

녹화된 MP4는 자체 오디오 트랙을 가지며, 두 "삑" 소리는 0.5초와 1.0초 지점에 떨어져요.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/04-Subcaptions-and-Sound-sound.mp4" controls width="560"></video>

> 참고: `gain`은 **dB** 단위예요. `1.5`는 아주 조금 커질 뿐이고, 눈에 띄는 차이를 원하면 `6.0` 정도로 쓰세요.
>
> RTM의 타임스탬프는 "녹화된 타임라인의 현재 위치"(`win.play`마다 갱신됨)이므로, `add_sound`를 둔 위치가 곧 소리가 떨어지는 위치예요. 라이브 미리보기 창은 소리를 내지 않으니, 내보낸 뒤 플레이어로 들어보세요.
>
> 예제 오디오 `beep.wav`는 `../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM code/beep.wav`에 있어요. `add_sound`의 상대 경로는 **작업 디렉터리** 기준으로 해석되므로, 두 버전 모두 각자의 코드 디렉터리에서 실행하세요.

### `Scene.next_section`

```python
def next_section(self, name: str = "unnamed", section_type: str = DefaultSectionType.NORMAL, skip_animations: bool = False) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `name` | `str` | `"unnamed"` | 섹션 이름 (고유하지 않음), 원래는 출력 파일 이름/인덱스에 쓰여요 |
| `section_type` | `str` | `DefaultSectionType.NORMAL` (`"default.normal"`) | 제3자(예: 프레젠테이션 도구)가 인식하기 위한 타입 태그예요 |
| `skip_animations` | `bool` | `False` | 이 섹션의 모든 애니메이션 렌더링을 건너뛰어요 |

**호출은 무해하지만 아무것도 만들어내지 않아요**: 섹션 출력은 명령줄의 `--save_sections`와 `sections_dir`에 의존하고(manim의 파일 라이터가 각 섹션을 개별 클립으로 렌더링해요), RTM에는 `manim` 명령줄이 없고 파일 라이터도 실행하지 않으므로, `next_section`은 메모리에 섹션 마커만 기록할 뿐 끝날 때 아무것도 쓰지 않아요.

긴 영상을 나누고 싶다면 섹션마다 씬을 하나씩 작성하고, 각각을 `fast_record_scene`으로 렌더링한 뒤 ffmpeg으로 이어 붙이거나 잘라내세요. 영상 없음.

### `Scene.add_subcaption` / `play(..., subcaption=...)`

```python
def add_subcaption(self, content: str, duration: float = 1, offset: float = 0) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `content` | `str` | — | 부제목 텍스트 |
| `duration` | `float` | `1` | 부제목이 표시되는 시간 (초) |
| `offset` | `float` | `0` | 시작 시각 오프셋 (초) |

두 경로 모두 같은 메모리 내 부제목 테이블에 들어가고 `.srt`를 자동으로 내보내요:

* `win.play(..., subcaption=..., subcaption_duration=..., subcaption_offset=...)`: "이 play의 시작 시각 + `subcaption_offset`"을 기준으로 시간이 잡혀요. `subcaption_duration`을 생략하면 이 play의 실제 길이를 사용해요.
* `self.add_subcaption(...)` (2026-10-18부터): **녹화된 타임라인의 현재 위치** + `offset`을 기준으로 시간이 잡혀요. `duration`을 생략하면 기본값 1초예요 — manim의 의미론과 일치해요.

녹화가 끝나면(`audio_track.apply_sounds`에 훅을 걸어) 출력 mp4 옆에 같은 이름의 `.srt`가 자동으로 기록돼요(부제목이 실제로 있을 때만 파일이 기록돼요. 엔드 투 엔드로 검증됨: 직접 호출과 play 두 큐 경로의 타임스탬프가 예전의 t=0이 아니라 0.5초 지점에 올바르게 떨어져요). 영상 없음.

### 대화형 디버그: `interactive_embed` / `embed` / `set_key_function`

```python
def interactive_embed(self) -> None:
def embed(self) -> None:
def set_key_function(self, char: str, func: Callable[[], Any]) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `char` | `str` | — | 키 문자 |
| `func` | `Callable[[], Any]` | — | 해당 키를 눌렀을 때 실행되는 함수 |

모두 아무것도 반환하지 않아요. 이 그룹은 OpenGL 렌더러의 대화형 디버그 기능이에요:

- `interactive_embed`는 IPython 셸 + 라이브 미리보기를 열어요
- `embed`는 미리보기 창 안에 IPython을 넣어요
- `set_key_function`은 단일 키를 바인딩해요

RTM은 자체 Vulkan 창과 Timeline으로 프레임을 내보내며 이런 대화형 연결이 없어서, 세 가지 모두 사용할 수 없어요. 보면서 이것저것 만져보고 싶다면 작은 씬을 작성하고 `fast_record_scene`으로 몇 초 만에 렌더링하세요. 영상 없음.

---

관련: [재생과 대기](03-Play-and-Wait.md) · [씬 기초](01-Scene-Basics.md) · [녹화 방법](../../00-Getting-Started/03-Recording-Methods.md) · [빠른 시작](../../00-Getting-Started/02-Quickstart.md)