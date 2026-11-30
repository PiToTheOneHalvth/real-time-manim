# 경로와 창

`config`에서 **출력 경로**(`media_dir` 주변의 디렉토리 템플릿 묶음)와 **창**(OpenGL 미리보기 창의 위치/크기/전체 화면)을 지배하는 키들은 RTM의 최종 클립 경로에는 **전혀 연결되어 있지 않습니다**: RTM의 출력은 정확히 여러분이 지정한 하나의 파일 경로(`out_path`)이며, 창은 `MLWindow(w, h, hidden)`에 의해 관리됩니다.

**예외**: `tex_dir` / `text_dir` / `assets_dir`는 **중간 산출물**(LaTeX/Typst 컴파일 디렉토리, `Text`의 svg, 이미지/오디오 조회 디렉토리)에 대해 여전히 적용되며, `tex_template` / `tex_template_file`은 실제로 적용됩니다(2026-10-17 측정, 아래 표 참조).

원하는 모든 작업을 수행할 수 있으며, 진입점만 바뀌었을 뿐입니다 — 대응 관계는 이 페이지 끝의 예제를, 매개변수 세부 사항은 [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md)를 참조하세요.

## 매개변수

### `config` 출력 경로 키 (치트시트 C; 최종 클립은 연결되지 않음, 중간 산출물은 `tex_dir` / `text_dir` / `assets_dir` 적용)

**이 코드가 하는 일**: ManimCE에서 이 키 묶음은 `media/videos/...` 및 `media/Tex`와 같은 디렉토리 템플릿을 조립합니다; RTM의 **최종 클립**은 이 템플릿을 거치지 않습니다 — 산출물은 단일 파일 `out_path`입니다(녹화 후 자동으로 정리되는 임시 manim `media/` 디렉토리 포함).

하지만 manim 자체의 LaTeX / Text / 이미지 파이프라인은 계속 실행되며, 그들이 읽는 디렉토리 키들은 여전히 적용됩니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `media_dir` | `str` | `./media` | 최종 클립에 연결되지 않음: 출력 루트 디렉토리 템플릿은 무용지물이며, RTM은 파일 경로 `out_path`를 직접 받습니다. 하지만 `tex_dir` / `text_dir`는 기본적으로 그 하위 디렉토리이므로, 이 값을 변경하면 LaTeX / Text 중간 산출물도 이동합니다; 또한 정리 헬퍼 `util.clear_media()`는 `<cwd>/media`만 삭제하며(`real_time_manim/util.py:144-166`) **`config.media_dir`를 따르지 않습니다** |
| `video_dir` | `str` | `{media_dir}/videos/{module_name}/{quality}` | 연결되지 않음: 위와 동일 |
| `sections_dir` | `str` | `{video_dir}/sections` | 연결되지 않음: 섹션 출력의 경우 장면으로 분할하여 별도로 녹화합니다 |
| `images_dir` | `str` | `{media_dir}/images/{module_name}` | 연결되지 않음 |
| `partial_movie_dir` | `str` | `{video_dir}/partial_movie_files/{scene_name}` | 연결되지 않음: RTM은 부분 캐시가 없으며 부분 동영상을 생성하지 않습니다 |
| `tex_dir` | `str` | `{media_dir}/Tex` | **중간 산출물에 적용됨**: LaTeX/Typst 컴파일 디렉토리는 정확히 `config.get_dir("tex_dir")`입니다(`manim/utils/tex_file_writing.py:105,202,277`, `manim/utils/typst_file_writing.py:84`); 이 값을 변경하면 `.tex`/`.svg` 중간 파일이 이동합니다(2026-10-17 측정: 임시 디렉토리로 설정한 후 `Tex('a + b')`의 `.tex`/`.svg`가 실제로 그곳에 생성됨); **연결되지 않은 것은 최종 클립 출력 경로뿐입니다**(RTM은 `out_path`만 사용). 기본적으로 `media/` 아래에 있으며; 레코더 `cleanup`은 이를 제거하지 않습니다(LaTeX 캐시를 지우려면 `clear_tex_cache()` 사용) |
| `text_dir` | `str` | `{media_dir}/texts` | **중간 산출물에 적용됨**: `Text`의 svg 캐시 디렉토리는 정확히 `config.get_dir("text_dir")`입니다(`manim/mobject/text/text_mobject.py:841,1388`; 2026-10-17 측정, `Text('hello rtm')`이 변경된 디렉토리에 생성됨), 위와 동일 |
| `log_dir` | `str` | `{media_dir}/logs` | 연결되지 않음: RTM은 로그 파일을 쓰지 않으며 출력은 터미널로 갑니다 |
| `assets_dir` | `str` | `./` | **조회 디렉토리에 적용됨**: `get_full_raster_image_path` / `get_full_svg_image_path`(`manim/utils/images.py:27-38`, 오디오 `manim/utils/sounds.py:24`도 동일)는 `config.get_dir("assets_dir")`를 기본 검색 디렉토리 중 하나로 취급합니다 — 먼저 여러분이 지정한 상대 경로를 그대로 시도한 다음, `assets_dir` 아래의 같은 이름 파일을 시도합니다(2026-10-17 측정: 변경 후 새 디렉토리의 같은 이름 png를 `ImageMobject`가 찾을 수 있었음). **연결되지 않은 것은 최종 클립 출력 경로뿐입니다** |
| `input_file` | `str \| Path` | — | 연결되지 않음: RTM에는 "렌더링 중인 스크립트" 개념이 없습니다 |
| `scene_names` | `list[str]` | `[]` | 연결되지 않음: 렌더링할 장면 = 여러분의 스크립트에서 호출하는 `fast_record_scene` |
| `custom_folders` | `str` | `False` | 연결되지 않음 (`media_dir`와 함께 사용자 정의 디렉토리 구조가 실패합니다) |
| `tex_template` | `TexTemplate` | 기본 템플릿 | **실제로 적용됨**: `config.tex_template`은 실제 `TexTemplate` 객체입니다(2026-10-17 측정, `type(...) == TexTemplate`, `hasattr(..., "add_to_preamble") == True`), 그리고 RTM은 manim 자체 LaTeX 파이프라인을 거칩니다(`manim/utils/tex_file_writing.py:56-57,98-99`는 `config["tex_template"]`을 직접 읽습니다) — 측정: 템플릿에 사용자 정의 주석 줄을 추가한 후 작성된 `.tex`에 해당 줄이 포함됨 |
| `tex_template_file` | `Path` | `""` | **실제로 적용됨**: `tex_template`의 getter는 이 키가 비어 있지 않으면 `TexTemplate.from_file(...)`을 수행합니다(`manim/_config/utils.py:1811-1820`); 이 값을 설정하면 전체 템플릿을 교체하는 것과 동일합니다 |
| `plugins` | `list[str]` | `[]` | 연결되지 않음: 플러그인은 manim 명령줄에 의해 로드되며, RTM은 명령줄을 거치지 않습니다 |
| `log_to_file` | `bool` | `False` | 연결되지 않음 |
| `ffmpeg_loglevel` | `str` | `ERROR` | 연결되지 않음: RTM은 자체적으로 ffmpeg를 시작하며(stderr는 직접 폐기됨) 이 키가 도달할 수 없습니다 |
| `notify_outdated_version` | `bool` | `True` | 연결되지 않음 |
| `no_latex_cleanup` | `bool` | `False` | 연결되지 않음: RTM의 `cleanup`은 이번 실행의 일시적 출력만 제거하며 `media/Tex`는 절대 제거하지 않습니다; LaTeX 중간물을 제거하려면 `clear_tex_cache()`를 사용하세요 |
| `preview_command` | `str` | `""` | 연결되지 않음: 렌더링 후 자신의 플레이어를 열어 시청하세요 |

> 참고:
>
> - 가장 흔한 함정: `media_dir` 템플릿에서 출력 파일을 "배치"한 다음 `media/videos/xxx/1080p60/`을 찾는 것 — RTM은 그 경로를 생성하지 않습니다; 파일은 정확히 `out_path`가 지정한 위치에 있습니다(존재하지 않는 하위 디렉토리는 자동 생성됨).
> - RTM의 `cleanup`은 이번 실행의 일시적 출력만 제거하며 공유 `media/Tex` 및 `media/texts` 캐시는 그대로 유지됩니다.

### `config` 창 키 (치트시트 D, 모두 연결되지 않음)

**이 코드가 하는 일**: ManimCE에서 이 키 묶음은 OpenGL 미리보기 창(위치, 크기, 전체 화면, 디버그 스위치)을 구성합니다; RTM의 창은 `MLWindow(w, h, hidden)`에 의해 생성되며 크기는 1920×1080만 가능합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `enable_gui` | `bool` | `False` | 연결되지 않음 (DearPyGUI 제어판; RTM에는 없음) |
| `gui_location` | `tuple[int,...]` | `(0,0)` | 연결되지 않음 |
| `fullscreen` | `bool` | `False` | 연결되지 않음: 녹화된 출력은 창이 전체 화면인지 여부와 관계없이 항상 1920×1080 프레임입니다 |
| `window_position` | `str` | `UR` | 연결되지 않음: RTM은 창 위치를 관리하지 않습니다(팝업 위치는 시스템을 따름) |
| `window_size` | `str \| tuple` | `default` | 연결되지 않음: 창 크기 = `MLWindow(w, h)`의 두 매개변수이며 1920×1080만 가능합니다 |
| `window_monitor` | `int` | `0` | 연결되지 않음 (렌더링할 모니터 선택) |
| `force_window` | `bool` | `False` | 연결되지 않음: 창을 열려면 `fast_record_scene(hidden=False)` 또는 `record_scene`을 사용하세요 |
| `enable_wireframe` | `bool` | `False` | 연결되지 않음 (와이어프레임 디버그) |
| `use_projection_fill_shaders` | `bool` | `False` | 연결되지 않음 (OpenGL 셰이더 호환성 스위치; RTM은 자체 렌더 파이프라인 사용) |
| `use_projection_stroke_shaders` | `bool` | `False` | 연결되지 않음 (위와 동일) |
| `media_embed` | `bool \| None` | `False` | 연결되지 않음 (Jupyter 임베디드 비디오) |
| `media_width` | `str` | `60%` | 연결되지 않음 (위와 동일) |

> 참고: `hidden`은 RTM 창의 유일한 가시성 스위치입니다(생성자 매개변수 또는 `fast_record_scene(hidden=...)`); 이는 **여러분의 데스크톱**에 창이 팝업되는지 여부에만 영향을 미치며 — 녹화된 비디오 내용은 정확히 동일합니다 — 이에 대한 클립 비교는 [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md)의 `MLWindow` 예제를 참조하세요.

### RTM 측 대응: 경로는 `out_path`로, 창은 `MLWindow`로

| 원하는 작업 | RTM에서 사용할 것 | 참조 |
| --- | --- | --- |
| 출력 파일 지정 | `fast_record_scene(..., out_path="my.mp4")` | [05](05-RTM-Record-and-Window-Options.md)의 `out_path` 예제 |
| 하위 디렉토리에 출력 | `out_path="clips/my.mp4"` (디렉토리 자동 생성) | 위와 동일 |
| 창 크기 | `MLWindow(w, h)` (1920×1080만 가능) | [05](05-RTM-Record-and-Window-Options.md)의 `MLWindow` 예제 |
| 창 가시성 | `fast_record_scene(..., hidden=...)` | 위와 동일 |
| 렌더링 중 시청 / 라이브 녹화 | `record_scene(...)` | [05](05-RTM-Record-and-Window-Options.md)의 `record_scene` 예제 |
| manim 임시 디렉토리 유지 | `fast_record_scene(..., cleanup=False)` | [05](05-RTM-Record-and-Window-Options.md) |

#### 예제: config -> RTM 대응

이 예제는 단일 매개변수를 시연하지 않습니다; 대신 위의 두 표의 "누가 책임자인가" 관계를 화면에 애니메이션으로 보여줍니다: `config` 키에 대한 한 줄, RTM의 실제 진입점에 대한 한 줄.

```python
from real_time_manim import Scene, Text, VGroup, ORANGE, GREY_B, UP, DOWN, LEFT, Write, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ConfigToRtmDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("config  ->  RTM", font_size=42, color=ORANGE).to_edge(UP, buff=0.7)   # 제목 줄
        rows = VGroup(
            Text("media_dir / video_dir  ->  out_path = my.mp4", font_size=30, color=GREY_B),
            Text("window_size / window_position  ->  MLWindow(w, h)", font_size=30, color=GREY_B),
            Text("fullscreen / force_window  ->  hidden", font_size=30, color=GREY_B),
            Text("preview  ->  hidden=False", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(title, DOWN, buff=0.7)   # 네 줄을 배치합니다
        self.add(title)   # 제목을 씬에 추가합니다
        win.play(Write(title), run_time=0.7)   # 제목을 씁니다
        for row in rows:   # 대응 줄을 하나씩 화면에 가져옵니다
            win.play(FadeIn(row, shift=UP * 0.15), run_time=0.4)   # 한 줄을 페이드 인합니다
        win.play(Wait(0.5))   # 0.5초 대기합니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 먼저 "config -> RTM" 제목을 쓰고, 그 다음 네 개의 대응 줄을 하나씩 페이드 인합니다:

- 디렉토리 템플릿은 `out_path`가 됩니다;
- 창 크기/위치는 `MLWindow(w, h)`가 됩니다;
- 전체 화면/강제 열기 창은 `hidden`이 됩니다;
- 렌더링 후 미리보기는 `hidden=False`가 됩니다.

마지막으로 0.5초 대기 후 정지합니다. 이 비디오는 이 페이지의 축약 버전입니다: 왼쪽의 `config` 키는 모두 연결되지 않았고, 오른쪽은 RTM의 실제 진입점입니다.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/03-Paths-and-Windows-config_to_rtm.mp4" controls width="560"></video>

> 참고: 대응 관계가 기억나지 않을 때는 한 문장이면 충분합니다 — "경로 = `out_path`, 창 = `MLWindow`, 나머지 config 키는 존재하지 않는 것으로 취급하세요".
>
> RTM의 `cleanup`은 이번 실행의 일시적 출력만 제거합니다; `media/Tex`와 `media/texts`는 남아 있으므로 캐시는 렌더 간에 계속 작동합니다.

두 엔진은 픽셀 단위로 동일합니다(168 프레임 / 2.80초); 이 페이지의 모든 `config` 키는 화면상 효과가 없으며 클립을 생성하는 유일한 것은 이 대응 애니메이션입니다.

---

관련: [01-Quality-and-Output](01-Quality-and-Output.md) | [02-Frame-and-Coordinates](02-Frame-and-Coordinates.md) | [04-ManimCE-CLI-Cheat-Sheet](04-ManimCE-CLI-Cheat-Sheet.md) | [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md)