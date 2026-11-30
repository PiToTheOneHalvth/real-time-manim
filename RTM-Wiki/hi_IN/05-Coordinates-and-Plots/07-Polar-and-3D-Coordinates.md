# ध्रुवीय और 3D निर्देशांक

यह अनुभाग गैर-कार्तीय निर्देशांक और 3D के बारे में है:

- `PolarPlane`, ध्रुवीय तल (`plot_polar_graph` `r=f(θ)` के लिए रेखा खींचता है);
- `ThreeDAxes`, 3D निर्देशांक तंत्र (`c2p(x,y,z)` रूपांतरण, `move_camera` दृश्य को घुमाता है);
- `Axes.plot_surface`, पैरामीट्रिक सतहें।

तीनों उदाहरण वास्तव में रेंडर किए गए हैं (`surface` को अंतिम अनुभाग में शामिल किया गया है)।

> नोट: 3D दृश्य में `ThreeDScene` का उपयोग होना चाहिए, और `move_camera` से पहले `self.play = win.play` को जोड़ना होगा। `move_camera` आंतरिक रूप से `self.play` को कॉल करता है, इसलिए यदि आप इसे नहीं जोड़ते तो यह त्रुटि देता है या चित्र स्थिर हो जाता है।

## PolarPlane

```python
def __init__(
    self,
    radius_max: float = 4.0,
    size: float | None = None,
    radius_step: float = 1,
    azimuth_step: int | None = None,
    azimuth_units: str = "PI radians",
    azimuth_compact_fraction: bool = True,
    azimuth_offset: float = 0,
    azimuth_direction: str = "CCW",
    azimuth_label_buff: float = 0.1,
    azimuth_label_font_size: int = 24,
    radius_config: dict[str, Any] | None = None,
    background_line_style: dict[str, Any] | None = None,
    faded_line_style: dict[str, Any] | None = None,
    faded_line_ratio: int = 1,
    make_smooth_after_applying_functions: bool = True,
    **kwargs: Any,
):
```

ध्रुवीय तल: संकेंद्री वृत्त = त्रिज्या टिक, त्रैज्य रेखाएँ = कोण टिक; `add_coordinates()` (त्रिज्या संख्याएँ + कोण लेबल) का समर्थन करता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `radius_max` | `float` | `4.0` | अधिकतम त्रिज्या |
| `size` | `float \| None` | `None` | तल का व्यास (एक बार दिए जाने पर, यह त्रिज्या से होने वाले स्वचालित स्केलिंग को ओवरराइड कर देता है) |
| `radius_step` | `float` | `1` | संकेंद्री वृत्तों के बीच का अंतराल |
| `azimuth_units` | `str` | `"PI radians"` | कोण लेबल इकाई: `"PI radians"`/`"radians"`/`"degrees"` |
| `azimuth_step` | `int \| None` | `None` | त्रैज्य रेखा अंतराल (π भिन्नों की संख्या) |
| `azimuth_direction` | `str` | `"CCW"` | धनात्मक कोण दिशा (`CCW`/`CW`) |
| `azimuth_label_font_size` | `int` | `24` | कोण लेबल फ़ॉन्ट आकार |
| `background_line_style` | `dict \| None` | `None` | संकेंद्री वृत्तों और त्रैज्य रेखाओं की शैली (`stroke_color`/`stroke_width`…) |
| `faded_line_ratio` | `int` | `1` | फीकी उपविभाजन रेखाओं का घनत्व (`0` उन्हें बंद कर देता है) |

#### उदाहरण: `plot_polar_graph` से पाँच-पंखुड़ी गुलाब खींचना

`PolarPlane(size=6)` कोणों को π भिन्नों में लेबल करता है, `add_coordinates()` टिक संख्याएँ जोड़ता है; `plot_polar_graph(lambda th: 2*sin(5θ))` पाँच-पंखुड़ी गुलाब खींचता है।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, Text, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PolarDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        title = Text("07-PolarPlane", font_size=34, color=YELLOW).to_edge(UP)   #पेज शीर्षक
        win.play(Write(title), run_time=0.5)   #शीर्षक लिखें

        plane = PolarPlane(size=5,   #पैरामीटर "size": तल का व्यास
                           azimuth_units="PI radians",   #पैरामीटर "azimuth_units": अज़ीमुथ कोणों को π भिन्नों में लेबल करें
                           background_line_style={"stroke_color": TEAL, "stroke_width": 2},   #संकेंद्री वृत्तों और त्रैज्य रेखाओं की शैली
                           ).add_coordinates()   #"add_coordinates": त्रिज्या संख्याएँ + कोण लेबल
        rose = plane.plot_polar_graph(lambda th: 2 * np.sin(th * 5),   #"plot_polar_graph": r=f(θ) के लिए ध्रुवीय वक्र खींचें
                                      theta_range=[0, TAU], color=ORANGE)   #पाँच-पंखुड़ी गुलाब
        lab = Text("plot_polar_graph(2*sin(5*theta))",
                   font_size=18, color=GREY_B).to_edge(DOWN, buff=0.3)   #पैरामीटर कैप्शन लेबल
        win.play(Create(plane), FadeIn(lab), run_time=1.0)   #ध्रुवीय तल (लेबल सहित) और कैप्शन एक साथ दिखाई देते हैं
        win.play(Create(rose), run_time=1.2)   #गुलाब वक्र खींचें
        win.play(Wait(0.6))   #0.6s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें


# ===== उदाहरण 2: ThreeDAxes 3D निर्देशांक तंत्र ==========================
```

यह कोड क्या करता है:

- `PolarPlane` के संकेंद्री वृत्त और त्रैज्य रेखाएँ एक ग्रिड हैं जिसे `background_line_style` द्वारा एकसमान रूप से स्टाइल किया जाता है।
- `plot_polar_graph` एक स्केलर `r(θ)` फ़ंक्शन स्वीकार करता है (`(x,y)` सदिश नहीं), इसे `theta_range=[0, TAU]` पर सैंपल करता है, और जोड़ने के लिए कार्तीय बिंदुओं में परिवर्तित करता है; `2*sin(5θ)` क्लासिक पाँच-पंखुड़ी गुलाब है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-polar.mp4" controls width="560"></video>

> नोट:
>
> - `plot_polar_graph` को दिया गया फ़ंक्शन एक **त्रिज्या** (स्केलर) लौटाता है, निर्देशांक नहीं।
> - RTM और CE में `Create(PolarPlane)` के मध्यवर्ती फ़्रेमों के ड्रॉइंग क्रम में थोड़ा अंतर है (अंतिम चित्र समान है); फ़्रेम-दर-फ़्रेम तुलना करते समय अंतिम फ़्रेम पर स्वीकार करें।

## ThreeDAxes

```python
def __init__(
    self,
    x_range: Sequence[float] | None = (-6, 6, 1),
    y_range: Sequence[float] | None = (-5, 5, 1),
    z_range: Sequence[float] | None = (-4, 4, 1),
    x_length: float | None = 10.5,
    y_length: float | None = 10.5,
    z_length: float | None = 6.5,
    z_axis_config: dict[str, Any] | None = None,
    z_normal: Vector3DLike = array([0.0, -1.0, 0.0]),
    num_axis_pieces: int = 20,
    light_source: Point3DLike = array([-7.0, -9.0, 10.0]),
    depth: Any = None,
    gloss: float = 0.5,
    **kwargs,
):
```

3D निर्देशांक तंत्र (`Axes` का 3D संस्करण): x/y/z अक्ष + `c2p(x, y, z)` 3D रूपांतरण, `add_coordinates(x, y, z)` प्रत्येक अक्ष के टिक जोड़ता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `(-6,6,1)`/`(-5,5,1)`/`(-4,4,1)` | प्रत्येक अक्ष की डेटा रेंज और टिक चरण |
| `x_length` / `y_length` / `z_length` | `float \| None` | `10.5`/`10.5`/`6.5` | प्रत्येक अक्ष की ऑन-स्क्रीन लंबाई |
| `z_axis_config` | `dict \| None` | `None` | z-अक्ष शैली |
| `z_normal` | `Vector3DLike` | `[0,-1,0]` | z-अक्ष अभिविन्यास |
| `gloss` | `float` | `0.5` | **अपस्ट्रीम पैरामीटर; RTM का Vulkan रेंडर पथ इसे नहीं पढ़ता (कोई दृश्य प्रभाव नहीं)** — यह केवल manim के अपने OpenGL शेडरों (`manim/renderer/shaders/**/*.glsl`) में आता है; RTM उस पथ से नहीं गुज़रता, इसलिए इस मान को बदलने का कोई प्रभाव नहीं पड़ता |

#### उदाहरण: गहराई देखने के लिए `ThreeDAxes` + `move_camera`

`ThreeDAxes` पर टिक सेट करने के बाद, दो अंतरिक्ष बिंदु `c2p(1,1,2)` / `c2p(-2,2,-3)` रखें; `move_camera(theta=-0.6, phi=1.1)` 3D दृश्य में घुमाता है और दोनों बिंदुओं के बीच गहराई का अंतर तुरंत दिखाई देने लगता है।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, Text, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ThreeDAxesDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   #move_camera आंतरिक रूप से self.play को कॉल करता है, इसलिए पहले इसे जोड़ें
        title = Text("07-ThreeDAxes", font_size=34, color=YELLOW).to_edge(UP)   #पेज शीर्षक
        win.play(Write(title), run_time=0.5)   #शीर्षक लिखें

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-4, 4, 1),   #तीनों अक्षों की डेटा रेंज
                        x_length=7, y_length=7, z_length=5)   #प्रत्येक अक्ष की ऑन-स्क्रीन लंबाई
        ax.add_coordinates(range(-2, 3), None, range(-4, 5, 2))   #"add_coordinates": x/z के लिए दिए गए टिक, y के लिए डिफ़ॉल्ट
        d1 = Dot(ax.c2p(1, 1, 2), color=RED)   #"c2p": 3D डेटा निर्देशांक -> दृश्य बिंदु
        d2 = Dot(ax.c2p(-2, 2, -3), color=GREEN)
        lab = Text("ThreeDAxes + c2p(1,1,2) / c2p(-2,2,-3)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   #विधि कैप्शन लेबल
        win.play(Create(ax), FadeIn(lab), run_time=0.8)   #3D अक्ष और कैप्शन एक साथ दिखाई देते हैं
        win.play(FadeIn(d1), FadeIn(d2), run_time=0.4)   #दोनों अंतरिक्ष बिंदु फ़ेड इन होते हैं
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.0)   #"move_camera": गहराई दिखाने के लिए 3D दृश्य में घुमाएँ
        win.play(Wait(0.6))   #0.6s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें


# ===== उदाहरण 3: Axes.plot_surface पैरामीट्रिक सतह =====================
```

यह कोड क्या करता है:

- `self.play = win.play` manim के `self.play` को RTM विंडो से जोड़ता है (`move_camera` इसे आंतरिक रूप से कॉल करता है)।
- `c2p(1,1,2)` 3D डेटा निर्देशांक को दृश्य बिंदु में परिवर्तित करता है, सीधे `Dot` को दिया जाता है।
- `move_camera(theta=-0.6, phi=1.1)` कैमरा घुमाता है — प्रारंभिक दृश्य में लाल और हरे बिंदुओं का अतिव्यापन गहराई छिपा देता है, लेकिन घुमाने के बाद z के अनुदिश दूरी तुरंत खुल जाती है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-threed.mp4" controls width="560"></video>

> नोट:
>
> - **क्रम** यह है कि पहले `win.scene = self`, फिर `self.play = win.play`, ताकि `move_camera` प्रभावी हो।
> - `add_coordinates` के तीन आर्ग्युमेंट x/y/z अक्षों के संगत हैं (`None` = डिफ़ॉल्ट टिक)।

## plot_surface

`Axes.plot_surface(function, u_range, v_range, resolution)` `f(u, v)` को पैरामीट्रिक सतह में सैंपल करता है (`resolution=(u खंड, v खंड)`) और एक `Surface` लौटाता है। इसे साधारण mobject की तरह `FadeIn` / `Create` / रूपांतरित किया जा सकता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `function` | `Callable[[float, float], float]` | आवश्यक | पैरामीट्रिक ऊँचाई फ़ंक्शन `f(u, v)` |
| `u_range` / `v_range` | `Sequence[float]` | `(0,1)` | दोनों पैरामीटर अंतराल |
| `resolution` | `Sequence[int]` | `(32,32)` | u/v के अनुदिश कितने खंड काटने हैं (कम खंड, मोटे फलक) |

#### उदाहरण: सतह की ऊबड़-खाबड़ता देखने के लिए `plot_surface(sin(u)·cos(v))`

उसी `ThreeDAxes` पर `sin(u)*cos(v)` खींचें; `resolution=(12, 12)` फलकों को स्पष्ट रूप से दृश्यमान रखता है; अंत में `move_camera` ऊबड़-खाबड़ता दिखाने के लिए 3D दृश्य में घुमाता है।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, Text, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   #move_camera आंतरिक रूप से self.play को कॉल करता है, इसलिए पहले इसे जोड़ें
        title = Text("07-plot_surface", font_size=34, color=YELLOW).to_edge(UP)   #पेज शीर्षक
        win.play(Write(title), run_time=0.5)   #शीर्षक लिखें

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-2, 2, 1))   #तीनों अक्षों की डेटा रेंज
        surf = ax.plot_surface(lambda u, v: np.sin(u) * np.cos(v),   #"plot_surface": पैरामीट्रिक सतह
                               u_range=(-3, 3), v_range=(-3, 3), resolution=(12, 12))   #u/v रेंज और ग्रिड रेज़ोल्यूशन
        lab = Text("plot_surface(sin(u)*cos(v))",
                   font_size=24, color=GREY_B).to_edge(DOWN)   #विधि कैप्शन लेबल
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   #अक्ष और कैप्शन एक साथ दिखाई देते हैं
        win.play(FadeIn(surf), run_time=0.6)   #सतह फ़ेड इन होती है
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.0)   #सतह की ऊबड़-खाबड़ता दिखाने के लिए 3D दृश्य में घुमाएँ
        win.play(Wait(0.6))   #0.6s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: `plot_surface` पहले `resolution` के अनुसार `u_range × v_range` को पैरामीट्रिक ग्रिड में काटता है; प्रत्येक ग्रिड सेल के लिए यह चारों कोनों `c2p(u, v, f(u,v))` को लेता है और उन्हें एक फलक में जोड़ता है, फिर उसे रेंडरर को सौंप देता है।

`resolution=(12, 12)` कुल 144 फलक देता है; `FadeIn` के बाद प्रत्येक फलक अपने स्वयं के नॉर्मल द्वारा शेड किया जाता है, इसलिए दृश्य घुमाने के बाद आप `sin(u)·cos(v)` के शिखर और गर्त देख सकते हैं। यह एक **पैरामीट्रिक सतह** है — `u` / `v` `c2p` से नहीं गुज़रते; वे सीधे `plot_surface` के अपने ऊँचाई फ़ंक्शन को दिए जाते हैं।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-surface.mp4" controls width="560"></video>

> नोट:
>
> - `plot_surface` एक **पैरामीट्रिक सतह** है (`(u,v) → f(u,v)`), यह `plot` (`x → f(x)`) के समान नहीं है।
> - `resolution` **खंडों** की गणना करता है, बिंदुओं की नहीं: `(12, 12)` से 12×12 = 144 फलक मिलते हैं; बहुत कम खंड होने पर सतह बहुभुज जैसी दिखती है।
>
> इस पृष्ठ का RTM संस्करण ManimCE संस्करण के साथ फ़्रेम-दर-फ़्रेम संरेखित है (198 फ़्रेम / 3.30s, `frames>4.0: 0`, `tests/test_plot_surface.py` द्वारा कवर किया गया)।

---

इन्हें भी देखें: [द्वि-आयामी निर्देशांक तंत्र](02-Axes.md) · [ग्रिड और सम्मिश्र तल](04-Grids-and-Complex-Plane.md) · [फ़ंक्शन वक्र आरेखित करना](05-Function-Graphs.md)