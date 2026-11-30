# 품질 및 출력

manim의 `config`에서 "품질 및 출력"을 관장하는 키 묶음 — 해상도, 프레임 레이트, 포맷, 출력 파일 이름 등 — 은 RTM에서 **대부분 연결되어 있지 않아요**: RTM은 manim 렌더러를 거치지 않고, 품질은 1920×1080@60으로 고정되며, 프레임 레이트와 출력 파일 이름은 녹화 함수의 `fps` / `out_path`로 주어져요.

이 페이지 전체에서 실제로 연결된 키는 단 하나, `background_color`(배경색)예요. 이걸 바꾸면 효과가 즉시 나타나요 — 아래에 클립이 있어요. 예외가 두 가지 더 있는데, `seed`는 간접적으로 효과가 있고, `renderer`는 오히려 채우지 말아야 하는 항목이에요.

## 매개변수

### `config` 품질 및 출력 키 (대부분 연결되어 있지 않음; `seed` / `renderer`는 표 참고)

**이 코드가 하는 일**: ManimCE에서 이 키 묶음은 해상도, 프레임 레이트, 출력 포맷, 파일 이름 등을 제어해요. RTM은 품질 및 출력 경로를 전혀 읽지 않아요 (스크립트에 적어도 화면에는 아무 효과가 없어요). 예외는 딱 두 가지예요. `seed`는 `Scene.__init__`을 통해 난수를 간접적으로 고정하고, `renderer`는 번들된 ManimCE가 읽어요 (그러니 채우지 마세요).

아래 표는 RTM의 연결 상태와 "누가 이걸 담당하는지"를 항목별로 표시한 거예요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `pixel_width` | `int` | `1920` | 연결되지 않음: 출력 너비는 항상 1920이며, `MLWindow(w, h)`의 크기로 결정돼요 (그리고 1920×1080만 넘길 수 있어요) |
| `pixel_height` | `int` | `1080` | 연결되지 않음: 출력 높이는 항상 1080이며, 위와 같아요 |
| `quality` | `str \| None` | `high_quality` | 연결되지 않음: `low_quality` / `medium_quality` / `high_quality` / `production_quality` / `fourk_quality`를 **채울 수는 있지만**, RTM에는 1920×1080@60 단일 등급만 있어서 무엇을 채우든 화면은 바뀌지 않아요 |
| `frame_rate` | `float` | `60` | 연결되지 않음: 프레임 레이트는 `fast_record_scene(fps=...)`로 주어지며 60만 지원해요; 그 외 값은 강제로 보정돼요 |
| `format` | `str \| None` | `mp4` | 연결되지 않음: `png` / `gif` / `mp4` / `webm` / `mov`를 **채울 수는 있지만**, RTM은 `mp4`만 출력해요; 프레임마다 이미지 하나가 필요하면 `segment=(...)`로 BMP를 내보내세요 |
| `output_file` | `str` | `""` | 연결되지 않음: 출력 파일 이름은 `fast_record_scene(out_path=...)`로 주어져요 |
| `background_color` | `ManimColor` | `BLACK` | **연결됨**: 유일하게 동작하는 키이며, 아래 섹션을 참고하세요 |
| `background_opacity` | `float` | `1` | 연결되지 않음: 0–1을 **채울 수는 있지만**, RTM이 내려보내는 클리어 색에는 RGB만 있어서 출력은 항상 불투명해요 |
| `transparent` | `bool` | `False` | 연결되지 않음: RTM은 투명 배경을 출력하지 않아요 (위 행에 0을 채워도 소용없어요) |
| `save_last_frame` | `bool` | `False` | 연결되지 않음: 프레임 하나만 원하면 `segment=(n, n+1)`로 BMP를 내보내세요 |
| `write_to_movie` | `bool` | `True` | 연결되지 않음: 파일을 쓰고 싶지 않으면 `count_only=True`(프레임만 세고 아무것도 쓰지 않음)를 쓰세요 |
| `write_all` | `bool` | `False` | 연결되지 않음: RTM에는 "파일 안의 모든 씬을 렌더링한다"는 개념이 없어요; 특정 씬을 렌더링하려면 자신의 스크립트에서 하나씩 호출하기만 하면 돼요 |
| `save_sections` | `bool` | `False` | 연결되지 않음: 구간별 출력을 원하면 여러 씬으로 나누어 각각 녹화하세요 |
| `zero_pad` | `int` | `4` | 연결되지 않음 (PNG 인덱스의 0 패딩 자릿수; RTM은 PNG 시퀀스를 출력하지 않아요) |
| `movie_file_extension` | `str` | `.mp4` | 연결되지 않음: 항상 `.mp4`예요 |
| `from_animation_number` | `int` | `0` | 연결되지 않음: N번째 애니메이션부터 렌더링하려면 그 앞의 `win.play(...)` 호출을 주석 처리하세요 |
| `upto_animation_number` | `int` | `-1` | 연결되지 않음: 위와 같아요 — 특정 지점까지만 렌더링하려면 그 뒤의 `win.play(...)` 호출을 삭제하세요 |
| `preview` | `bool` | `False` | 연결되지 않음: 렌더링하면서 보려면 `fast_record_scene(hidden=False)` 또는 `record_scene`을 쓰세요 |
| `show_in_file_browser` | `bool` | `False` | 연결되지 않음 |
| `verbosity` | `str` | `INFO` | 연결되지 않음: `DEBUG`/`INFO`/`WARNING`/`ERROR`/`CRITICAL`을 **채울 수는 있지만**, RTM이 로그를 얼마나 남기는지는 `fast_record_scene(verbose=...)`가 관장해요 |
| `progress_bar` | `str` | `display` | 연결되지 않음: `display`/`leave`/`none`을 **채울 수는 있지만**, RTM은 `[FastRecord] Saved: ...` 한 줄만 출력해요 |
| `disable_caching` | `bool` | `False` | 연결되지 않음: RTM에는 부분 동영상 캐시가 없어서 매번 실행이 전체 렌더링이에요 |
| `flush_cache` | `bool` | `False` | 연결되지 않음 (비울 캐시가 없어요) |
| `max_files_cached` | `int` | `100` | 연결되지 않음 (위와 같아요) |
| `disable_caching_warning` | `bool` | `False` | 연결되지 않음 |
| `seed` | `int \| None` | `None` | **간접적으로 효과 있음**: `Scene.__init__`의 `random_seed` 기본값은 `config.seed`예요 (명시적으로 넘기지 않으면 여기서 가져온 뒤 `random.seed(...)` / `np.random.seed(...)`, `manim/scene/scene.py:180,223-224`) — `config.seed = 42`도 마찬가지로 난수를 고정해요. 난수를 고정하려면 `random_seed=...`를 명시적으로 넘기는 것이 여전히 권장돼요 ([특수 씬 / 01-MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md) 참고) |
| `renderer` | `RendererType` | `cairo` | **채우지 마세요**: RTM의 렌더러는 정말로 Vulkan이라서 이 값 때문에 OpenGL로 바뀌지는 않아요. **하지만 번들된 ManimCE 코드가 이 값을 많이 읽어요** (`Scene.__init__`이 렌더러/`mouse_point`를 고르는 것, `VMobject` 클래스 선택 등); `opengl`을 채우면 동작이 바뀌거나 심지어 깨져서 결코 "아무 효과도 없음"이 아니에요 |
| `dry_run` | `bool` | `False` | 연결되지 않음: 파일을 쓰지 않고 파이프라인 실행 = `count_only=True` |
| `save_pngs` | `bool` | `False` | 연결되지 않음 (**deprecated**): 프레임별 이미지는 `segment=(...)`를 쓰세요 |
| `save_as_gif` | `bool` | `False` | 연결되지 않음 (**deprecated**): RTM은 GIF를 출력하지 않아요, mp4를 직접 변환하세요 |

품질/출력을 바꾸려면 RTM에서 대응하는 진입점은 다음과 같아요 (자세한 매개변수는 [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md) 참고):

| 바꾸고 싶은 것 | RTM에서 사용 | 설명 |
| --- | --- | --- |
| 해상도 | `MLWindow(w, h)` | 1920×1080만 가능; 다른 값을 넘기면 강제 보정되고 힌트가 출력돼요 |
| 프레임 레이트 | `fast_record_scene(fps=...)` | 60만 가능, 위와 같아요 |
| 출력 파일 이름 | `fast_record_scene(out_path=...)` | 파일 경로를 직접 주세요; `media_dir` 디렉터리 템플릿을 거치지 않아요 |
| 배경색 | `self.camera.background_color` | 이 페이지 아래의 예제 |
| 로그 양 | `fast_record_scene(verbose=...)` | `True`는 창마다 진행 줄을 출력하고, `False`는 조용한 모드예요 |

이 키들은 화면에 보여줄 것이 없어요 (`background_color` 외에는 바꿔도 화면이 나오지 않아요), 그래서 이 섹션에는 클립이 없어요; 실제로 볼 수 있는 유일한 것은 배경색이며, 다음 섹션에서 다뤄요.

> 참고: 스크립트에 이 키 묶음을 적어도 **오류가 나지 않고**, 대부분은 **효과도 없어요** (예외 두 가지: `seed`는 `Scene.__init__`의 `random_seed` 기본값을 통해 난수를 간접적으로 고정하고; `renderer`는 오히려 **채우지 말아야** 하는 항목이며, 번들된 ManimCE가 읽어요).
>
> 가장 빠지기 쉬운 함정은 `config.frame_rate = 30`이 30fps 동영상을 만들어 준다고 생각하는 거예요 — 실제로 RTM은 항상 60fps로 출력해요. 60fps가 아닌 동영상을 원한다면 유일한 방법은 렌더링 후 ffmpeg로 직접 변환하는 거예요.
>
> ManimCE에서 이 키들에 대응하는 명령줄 플래그는 [04-ManimCE-CLI-Cheat-Sheet](04-ManimCE-CLI-Cheat-Sheet.md)를 참고하세요.

### `background_color` / `background_opacity`

```python
self.camera.background_color: ManimColor = BLACK   # 클리어 색: RTM이 매 프레임 읽으며, 없으면 config.background_color로 폴백
self.camera.background_opacity: float = 1.0        # 카메라에 기록만 될 뿐; 불투명 MP4는 흐려지지 않음 (ManimCE와 일치)
```

| 매개변수                   | 타입           | 기본값     | 설명                                                                                                                                        |
| -------------------- | ------------ | ------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `background_color`   | `ManimColor` | `BLACK` | 연결됨: 어떤 manim 색이든 **채울 수 있어요** — `"#12233a"`, `BLUE`, `"#e8e4d8"`, ...; RTM은 매 프레임 `scene.camera.background_color`에서 클리어 색을 읽어 (설정되지 않으면 `config.background_color`로 폴백) 네이티브 계층으로 내려보내요 |
| `background_opacity` | `float`      | `1`     | 연결되지 않음: 0–1을 읽고 쓸 수 있지만 화면은 바뀌지 않아요 — CE는 이것을 프레임의 알파 채널에 넣기만 하고, 불투명 동영상으로 쓰일 때 알파가 버려져서 두 엔진의 최종 클립 모두 완전한 색이에요 (2026-10-19부터 RTM과 CE는 프레임 단위로 일치해요, [01-Camera](../Cameras/01-Camera.md) 참고) |

#### 예제: `background_color` 바꾸기

같은 씬에서 `background_color`만 하나의 값으로 바꾸고 (텍스트가 읽히도록 라벨 색도 함께 바꿈), 화면 전체의 기본 색이 바뀌어요; 두 클립을 이어 붙였는데, 하나는 짙은 파랑이고 하나는 미색이에요.

```python
from real_time_manim import Scene, Square, Text, WHITE, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundColorDemo(Scene):
    BG = "#12233a"    # 배경색: "#e8e4d8"로 바꿔 다시 실행하면 클리어 색 전체가 따라감
    TXT = "#e8e4d8"   # 라벨 색: 밝은 배경에서는 어두운 색이어야 읽힘

    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        self.camera.background_color = self.BG   # "background_color"를 카메라에 넘김: 이것이 클리어 색
        label = Text("background_color = %s" % self.BG, font_size=38,
                     color=self.TXT).to_edge(UP)   # 현재 배경색을 화면에 표시
        sq = Square(side_length=2.0, color=WHITE).set_fill(WHITE, 0.8).set_stroke(width=4)   # 흰 사각형: 배경과 대비
        self.add(label)   # 라벨을 씬에 추가
        win.play(Create(sq), run_time=0.8)   # 흰 사각형을 그림
        win.play(sq.animate.scale(1.25), run_time=0.6)   # 사각형을 조금 확대
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기


class BackgroundColorLight(BackgroundColorDemo):
    BG = "#e8e4d8"    # 같은 씬, "background_color"만 미색으로 교체
    TXT = "#12233a"   # 라벨을 다시 짙은 파랑으로 교체
```

이 코드가 하는 일: RTM 창을 열고 씬을 창에 바인딩한 다음, `self.camera.background_color`를 짙은 파랑으로 설정해요 — 그 프레임부터 화면 전체의 클리어 색이 그 색이 돼요.

그다음 현재 색을 보여주는 텍스트 한 줄을 화면에 올리고, 흰 사각형을 그려 조금 확대한 뒤 0.5초 대기하고 멈춰요; `BackgroundColorLight` 서브클래스는 `BG`만 미색으로 (그리고 라벨 색을 다시 짙은 파랑으로) 바꿔서 동영상의 두 번째 클립을 만들어요.

그래서 동영상에서는 기본 색이 화면 전체에서 짙은 파랑에서 미색으로 바뀌는 것을 볼 수 있고, 사각형, 텍스트, 애니메이션은 완전히 동일해요 — 달라지는 것은 단 하나의 매개변수, 클리어 색뿐이에요.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/01-Quality-and-Output-background_color.mp4" controls width="560"></video>

> 참고:
>
> - `background_color`는 매 프레임 다시 읽히므로 중간에 바꿔도 즉시 반영돼요 (예제는 시작할 때 한 번만 설정해요).
> - 색 문자열은 16진수 `"#rrggbb"`가 가장 견고해요; 텍스트/도형 색은 배경과 대비되게 유지하는 것을 잊지 마세요 — 예제에서는 밝은 배경에서 라벨을 짙은 파랑으로 바꿔요.
> - `background_opacity` / `transparent`를 기대하지 마세요 — RTM의 출력은 항상 불투명 mp4예요.

---

관련: [02-Frame-and-Coordinates](02-Frame-and-Coordinates.md) | [03-Paths-and-Windows](03-Paths-and-Windows.md) | [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md)