# ग्रिड और सम्मिश्र तल (NumberPlane / ComplexPlane)

`Axes` के ऊपर एक पृष्ठभूमि ग्रिड बिछाने से सबसे सामान्य "कैनवास" निर्देशांक तंत्र मिलता है: `NumberPlane` ग्राफ़ पेपर देता है, और `ComplexPlane` उसका सम्मिश्र-संख्यांकित संस्करण है (y-अक्ष के लेबल पर एक `i` होता है)। `c2p`/`n2p`/`plot`/`add_coordinates` दोनों पर काम करते हैं; पैरामीटर के लिए देखें [2D coordinate systems](02-द्वि-आयामी-निर्देशांक-तंत्र-Axes.md)।

## NumberPlane

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             background_line_style: dict | None = None, faded_line_style: dict | None = None,
             faded_line_ratio: int = 1, make_smooth_after_applying_functions: bool = True,
             **kwargs: Any) -> None:
```

डिफ़ॉल्ट रूप से न टिक संख्याएँ और न तीर की नोकें; अक्ष के लेबल नीचे-दाएँ की ओर इंगित करते हैं; `c2p`/`plot`/`add_coordinates` सभी `Axes` से विरासत में मिले हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x_range` / `y_range` | `Sequence[float] \| None` | `±frame_x_radius` / `±frame_y_radius`, चरण 1 | `Axes` के समान; डिफ़ॉल्ट **बिना राउंड किए** फ़्रेम त्रिज्याओं का उपयोग करता है |
| `x_length` / `y_length` | `float \| None` | `None` | `None` ⇒ 1 डेटा इकाई = 1 Manim इकाई (ग्रिड स्क्रीन भर देता है) |
| `background_line_style` | `dict \| None` | `{"stroke_color": BLUE_D, "stroke_width": 2, "stroke_opacity": 1}` | मुख्य ग्रिड रेखाओं की शैली (`stroke_color`/`stroke_width`/`stroke_opacity` सभी समायोज्य हैं) |
| `faded_line_style` | `dict \| None` | मुख्य शैली, उसकी संख्याएँ आधी करके | फ़ेड उप-विभाजन रेखाओं की शैली |
| `faded_line_ratio` | `int` | `1` | उप-विभाजन घनत्व: `2` → प्रति सेल 4 भाग, `3` → 9 भाग, `0` कोई फ़ेड रेखा नहीं खींचता |
| `make_smooth_after_applying_functions` | `bool` | `True` | फ़िलहाल कोई प्रभाव नहीं, डिफ़ॉल्ट रखें |
| `**kwargs` | — | — | `Axes` को पास किए जाते हैं (`axis_config`, `y_axis_config`, `tips`…) |

> **लौटाता है**: एक `NumberPlane` इंस्टेंस। निर्माण के बाद, `background_lines` और `faded_lines` (दोनों `VGroup`) को अलग से निकाला जा सकता है।

#### उदाहरण: `background_line_style` / `faded_line_ratio` ग्रिड कैनवास

मुख्य ग्रिड रेखाएँ अर्ध-पारदर्शी मोटी टील रेखाएँ बन जाती हैं (`stroke_opacity=0.6`, `stroke_width=4`), और `faded_line_ratio=2` हर सेल को फिर से 2×2 फ़ेड रेखाओं में उप-विभाजित करता है, इसलिए पूरी स्क्रीन एक समान रूप से उप-विभाजित ग्राफ़ पेपर की शीट बन जाती है।

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाँधें
        title = Text("04-NumberPlane", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ

        plane = NumberPlane(
            background_line_style={"stroke_color": TEAL, "stroke_width": 4, "stroke_opacity": 0.6},   # पैरामीटर "background_line_style": मुख्य ग्रिड रेखाओं की शैली
            faded_line_ratio=2,   # पैरामीटर "faded_line_ratio": हर सेल को 2x2 फ़ेड रेखाओं में उप-विभाजित करें
        )
        lab = Text("faded_line_ratio=2  (each cell -> 4)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # पैरामीटर सारांश लेबल
        win.play(Create(plane), run_time=2.0)   # मुख्य ग्रिड + फ़ेड उप-विभाजन रेखाएँ खींचें
        win.play(FadeIn(lab), run_time=0.8)   # सारांश लेबल फ़ेड इन होता है
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: बिना कोई रेंज पास किए `NumberPlane()` "स्क्रीन भरने वाली डिफ़ॉल्ट ग्राफ़ पेपर शीट" है; `background_line_style` केवल मुख्य ग्रिड का रंग/चौड़ाई/अपारदर्शिता बदलता है, और `faded_line_ratio` हर सेल के उप-विभाजन घनत्व को नियंत्रित करता है (इसे `0` पर सेट करने पर केवल मुख्य ग्रिड खींचा जाता है)। `Create` मुख्य ग्रिड और फ़ेड रेखाओं को क्रम से एक साथ खींचता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-numberplane.mp4" controls width="560"></video>

> नोट: `NumberPlane` का डिफ़ॉल्ट `x_length=None` है (1 डेटा इकाई = 1 Manim इकाई), इसलिए `x_range` बदलने से सीधे ग्रिड का घनत्व बदल जाता है; स्क्रीन पर अनुपात स्थिर रखने के लिए `x_length`/`y_length` स्पष्ट रूप से पास करें, ठीक `Axes` की तरह।

## ComplexPlane

```python
def __init__(self, **kwargs: Any) -> None:
```

सम्मिश्र संख्याओं के लिए अनुकूलित `NumberPlane`: y-अक्ष के लेबल पर स्वतः एक `i` आ जाता है (`1i, 2i, -1i…`), और हर पैरामीटर `NumberPlane` से विरासत में मिलता है (`x_range`, `y_range`, `background_line_style`…)।

| विधि | सिग्नेचर | विवरण |
| --- | --- | --- |
| `number_to_point` / `n2p` | `(number: float \| complex) -> np.ndarray` | `n2p(2 + 1j)` → दृश्य बिंदु; एक सम्मिश्र संख्या सीधे बिंदु का पता लगाती है |
| `point_to_number` / `p2n` | `(point) -> complex` | दृश्य बिंदु → सम्मिश्र संख्या (`n2p` का व्युत्क्रम) |
| `get_coordinate_labels` | `(*numbers, **kwargs) -> VGroup` | डिफ़ॉल्ट रूप से x अक्ष पर वास्तविक लेबल और y अक्ष पर `1i, 2i…` बनाता है |
| `add_coordinates` | `(*numbers, **kwargs) -> Self` | निर्देशांक लेबल जोड़ता है; अनुकूलित करने के लिए `[2, 1j, -3, -2j]` पास करें |

#### उदाहरण: `n2p` से सम्मिश्र संख्या बिठाना + `get_vector` से सदिश

एक नीले सम्मिश्र तल पर: एक पीला बिंदु सीधे `n2p(2+1j)` से रखा जाता है और उसके साथ एक `MathTex` लेबल जोड़ा जाता है, और एक हरा तीर मूल बिंदु से `1-2i` तक `get_vector([1, -2])` के साथ जाता है।

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाँधें
        title = Text("04-ComplexPlane", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ

        cplane = ComplexPlane(
            x_range=[-3, 3, 1], y_range=[-3, 3, 1],   # रेंज/चरण पैरामीटर NumberPlane के समान हैं
            background_line_style={"stroke_color": BLUE_E, "stroke_width": 2},   # ग्रिड रेखाओं को नीले रंगों में बदलें
        ).add_coordinates()   # y-अक्ष के लेबल पर स्वतः i आ जाता है (1i, 2i…)
        d1 = Dot(cplane.n2p(2 + 1j), color=YELLOW)   # "n2p": सम्मिश्र संख्या 2+i को सीधे दृश्य बिंदु में बदलें
        label = MathTex("2+i").next_to(d1, UR, buff=0.2)   # सम्मिश्र-संख्या लेबल
        vec = cplane.get_vector([1, -2], color=GREEN)   # "get_vector": मूल बिंदु से (1,-2) तक एक तीर
        lab = Text("n2p(2+1j) + get_vector([1,-2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # विधि सारांश लेबल
        win.play(Create(cplane), run_time=1.7)   # सम्मिश्र तल खींचें (i लेबल सहित)
        win.play(FadeIn(lab), run_time=0.8)   # सारांश लेबल फ़ेड इन होता है
        win.play(FadeIn(d1), Write(label), run_time=1.2)   # पीला बिंदु और "2+i" लेबल प्रवेश करते हैं
        win.play(GrowArrow(vec), run_time=1.2)   # हरा तीर मूल बिंदु से बढ़ता है
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `ComplexPlane` वस्तुतः सम्मिश्र-संख्या अर्थपूर्णता वाला `NumberPlane` ही है। `add_coordinates()` के बाद y-अक्ष के लेबल `1i/2i` हो जाते हैं; `n2p(2+1j)` सम्मिश्र संख्या को सीधे पीले बिंदु के दृश्य निर्देशांकों में बदल देता है; `get_vector([1, -2])` मूल बिंदु से `1-2i` तक एक तीर खींचता है (निर्देशांक x/y क्रम में पास किए जाते हैं)।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-complexplane.mp4" controls width="560"></video>

> नोट:
>
> - `get_vector` एक **x/y संख्या अनुक्रम** `[1, -2]` लेता है, सम्मिश्र संख्या नहीं; सम्मिश्र संख्या के लिए पहले `n2p` कॉल करें और फिर तीर हाथ से खींचें।
> - y अक्ष पर `i` लेबल `MathTex` से गुज़रते हैं; फ़ॉन्ट RTM/CE टाइपसेटिंग इंजन पर निर्भर करता है और यह एक सामान्य अंतर है।

## NumberPlane.get_vector (केवल तालिका)

```python
def get_vector(self, coords: Sequence[float], **kwargs) -> Arrow
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `coords` | अनुक्रम | आवश्यक | डेटा निर्देशांक (x, y क्रम); **मूल बिंदु** से उस बिंदु तक एक `Arrow` लौटाता है (`buff=0`) |
| `**kwargs` | — | — | `Arrow` को पास किए जाते हैं (`color`, `stroke_width`, `max_stroke_width_to_length_ratio`…) |

> **लौटाता है**: एक `Arrow`; उदाहरण के लिए ऊपर ComplexPlane अनुभाग देखें (`GrowArrow` इसे बढ़ाता है)।

## NumberPlane.prepare_for_nonlinear_transform (केवल तालिका)

```python
def prepare_for_nonlinear_transform(self, num_inserted_curves: int = 50) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `num_inserted_curves` | `int` | `50` | हर पथ में डाले जाने वाले बेज़िए खंडों की न्यूनतम संख्या, ताकि बाद के `ApplyFunction` जैसे अरैखिक एनिमेशन सहज हों; विरूपण एनिमेशन से पहले इसे एक बार कॉल करें |

---

इन्हें भी देखें: [2D coordinate systems](02-द्वि-आयामी-निर्देशांक-तंत्र-Axes.md) · [Coordinate conversion](03-निर्देशांक-रूपांतरण-c2p-p2c-add_coordinates.md) · [Polar and 3D coordinate systems](07-ध्रुवीय-और-3D-निर्देशांक.md)
