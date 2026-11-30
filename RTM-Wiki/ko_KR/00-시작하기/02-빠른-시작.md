# 빠른 시작

이 페이지는 real-time-manim을 빠르게 시작할 수 있도록 합니다: 첫 번째 씬, 변환, 그리고 `Hello, world!`를 `Hello, real-time-manim!`으로 바꾸는 애니메이션을 다룹니다. 이 페이지를 읽기 전에 설치 가이드를 완료하고 real-time-manim이 작동하도록 하는 것을 강력히 권장합니다. 그래야 읽으면서 따라 할 수 있습니다.

## 원 렌더링

1. real-time-manim이 설치된 프로젝트에서 새 파일(`main.py`)을 만듭니다.
2. 아래 코드를 파일에 복사합니다.

```python
from real_time_manim import *

class CreateCircle(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # 씬을 창에 바인딩
        circle = Circle()# 원 생성
        circle.set_fill(PINK, opacity=0.5)  # 원의 채우기와 불투명도 설정
        win.play(FadeIn(circle), run_time=1.0)   # 1초 동안 원을 페이드 인
        win.close()   # 창 닫기

fast_record_scene(CreateCircle)# 비디오를 ~/Downloads/output.mp4로 내보내기
```

3. 터미널을 열고 가상 환경을 활성화한 후(VS Code에서는 `source .venv/bin/activate` 실행을 권장합니다) 다음을 실행합니다:

```bash
python main.py
```

4. `~/Downloads/output.mp4`를 열면 렌더링된 비디오를 볼 수 있습니다.

### 설명

각 부분이 무엇을 하는지 살펴보겠습니다.

```py
from real_time_manim import *
```

```py
class CreateCircle(Scene):
    def construct(self):
        ...
```

이 스니펫에서 주요 코드는 `construct(self)` 안에 들어갑니다. 즉, `Scene` 클래스의 `construct` 메서드를 오버라이드합니다. `construct` 안에서 객체, 애니메이션, 시각 효과를 추가할 수 있습니다. 여기가 `real-time-manim` 라이브러리의 주요 애니메이션 프로그램이 작성되는 곳입니다.

```python
win = MLWindow(960, 540)
win.scene = self
```

이 두 줄은 RTM 창을 생성하고 현재 씬을 창에 바인딩합니다(RTM은 항상 1920×1080으로 렌더링하므로 괄호 안의 960×540은 자동으로 1920×1080으로 보정됩니다). `real-time-manim`에서는 창이 Vulkan 기반 `MLWindow`로 렌더링됩니다. Python `cairo renderer`는 Vulkan 엔진으로 완전히 대체되어 렌더링 속도가 빨라졌습니다.

```python
circle = Circle()# 원 생성
circle.set_fill(PINK, opacity=0.5)  # 원의 채우기와 불투명도 설정
```

여기서 원을 변수 이름 `circle`에 바인딩하여 이 이름을 통해 애니메이션을 제어할 수 있습니다. 각 객체에는 모양을 변경하는 속성(여기서의 `.set_fill` 호출처럼)을 지정할 수도 있습니다.

```py
win.play(FadeIn(circle), run_time=1.0)   # 1초 동안 원을 페이드 인
```

이것이 주요 애니메이션 렌더링 호출입니다. `FadeIn`은 원을 프레임에 페이드 인합니다. 애니메이션은 다른 것으로 교체할 수 있으며, 지속 시간은 뒤따르는 매개변수(여기서는 `run_time=1.0`)로 설정됩니다.

## `Hello, world! → Hello, real-time-manim` 애니메이션 렌더링

1. 아래 코드를 파일 끝에 추가합니다.

```python
class HelloWorld(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # 씬을 창에 바인딩
        text = Text("Hello, world!")# 텍스트 생성
        win.play(FadeIn(text), run_time=1.0)   # 1초 동안 텍스트를 페이드 인
        text2 = Text("Hello, real-time-manim!")# 두 번째 텍스트 생성
        win.play(Transform(text, text2), run_time=2.0)   # 2초 동안 두 번째 텍스트로 변환
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # 창 닫기

fast_record_scene(HelloWorld, "hello.mp4")# 비디오를 프로젝트 디렉터리의 hello.mp4로 내보내기
```

2. 가상 환경에서 다시 실행합니다.

```bash
python main.py
```

3. 프로젝트 디렉터리에서 `hello.mp4`를 열면 텍스트가 `Hello, world!`에서 `Hello, real-time-manim!`으로 변형되는 것을 볼 수 있습니다.

### 설명

```python
text = Text("Hello, world!")# 텍스트 생성
```

여기서 텍스트를 변수 이름 `text`에 바인딩합니다. `Text`는 문자열을 텍스트 객체(모브젝트)로 변환합니다. 이전 섹션의 `circle`처럼 이 변수 이름을 통해 텍스트 객체를 제어하고 `.set_fill`과 같은 속성을 지정할 수 있습니다.

```python
win.play(Transform(text, text2), run_time=2.0)   # 2초 동안 두 번째 텍스트로 변환
```

이것이 이 섹션의 핵심입니다. `Transform`은 첫 번째 객체를 두 번째 객체로 변형합니다. 여기서 `text`는 `Hello, world!`에서 `Hello, real-time-manim!`으로 부드럽게 변형됩니다. 변형 지속 시간은 이전 섹션과 마찬가지로 뒤따르는 `run_time=2.0`으로 설정됩니다.