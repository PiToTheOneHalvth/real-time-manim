# गाइड लाइन और लाइन ग्राफ़

`Axes` पर "ग्राफ़ पढ़ने" के एनोटेशन और "असतत-डेटा लाइन ग्राफ़" के लिए मेथड्स: किसी कर्व/बिंदु पर क्षैतिज और ऊर्ध्वाधर गाइड लाइन जोड़ना (`get_vertical_line` आदि), और असतत डेटा बिंदुओं से लाइन ग्राफ़ बनाना (`plot_line_graph`)।

## मेथड्स

### get_vertical_line / get_horizontal_line / get_lines_to_point

```python
def get_vertical_line(self, point: Point3DLike, **kwargs) -> Line
def get_horizontal_line(self, point: Point3DLike, **kwargs) -> Line
def get_lines_to_point(self, point: Point3DLike, **kwargs) -> VGroup
```

x अक्ष / y अक्ष से किसी दृश्य बिंदु तक एक गाइड लाइन खींचता है (डिफ़ॉल्ट रूप से एक `DashedLine`); "ग्राफ़ पढ़ते समय" सबसे आम एनोटेशन; `get_lines_to_point` एक साथ क्षैतिज और ऊर्ध्वाधर दोनों लाइनें देता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | आवश्यक | लक्ष्य बिंदु (आमतौर पर `ax.c2p(...)` से) |
| `**kwargs` | — | — | `get_line_from_axis_to_point` को अग्रेषित: `line_func` (जैसे `Line`), `line_config` (जैसे `{"dashed_ratio": 0.85}`), `color`, `stroke_width` |

> **रिटर्न**: `Line` / `VGroup` (इसे `play` में दें, या दृश्य में `add` करें)।

### get_line_from_axis_to_point

```python
def get_line_from_axis_to_point(self, index: int, point: Point3DLike, line_func: type[Line] = DashedLine,
                                line_config: dict | None = None, color: ParsableManimColor | None = None,
                                stroke_width: float = 2) -> Line
```

ऊपर के दोनों मेथड्स के पीछे का सामान्य संस्करण: अक्ष संख्या `index` से `point` तक एक लाइन खींचता है, कस्टमाइज़ करने योग्य लाइन क्लास के साथ।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `index` | `int` | आवश्यक | `0`=x अक्ष, `1`=y अक्ष |
| `point` | `Point3DLike` | आवश्यक | लक्ष्य बिंदु |
| `line_func` | `type[Line]` | `DashedLine` | लाइन क्लास, जैसे `Line`, `Arrow` |
| `line_config` | `dict \| None` | `None` | `line_func` को पास किए गए पैरामीटर |
| `color` | `ParsableManimColor \| None` | mobject का डिफ़ॉल्ट रंग | लाइन का रंग |
| `stroke_width` | `float` | `2` | स्ट्रोक की चौड़ाई |

> **रिटर्न**: `Line`।

#### उदाहरण: एक ऊर्ध्वाधर डैशड लाइन / दोनों लाइनें / चुनी गई लाइन क्लास के साथ सामान्य संस्करण

एक ही निर्देशांक तंत्र पर तीन प्रकार की गाइड लाइनें एक के बाद एक खींची गई हैं: x अक्ष से बिंदु तक एक नीली ऊर्ध्वाधर डैशड लाइन, धूसर रंग की क्षैतिज और ऊर्ध्वाधर लाइनों की जोड़ी, और y अक्ष से बिंदु तक एक हरी **ठोस** लाइन (सामान्य संस्करण, `line_func=Line` के साथ)।

```python
from real_time_manim import Scene, Axes, Dot, Line, Text, \
    YELLOW, RED, BLUE, GREEN, GREY, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class GuideLinesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("02b-guide-lines", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखकर दिखाएँ

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # टिक संख्याओं सहित एक निर्देशांक तंत्र
        p = ax.c2p(2, 1.5)   # लक्ष्य बिंदु: डेटा निर्देशांक (2, 1.5)
        dot = Dot(p, color=RED)   # लक्ष्य बिंदु की डॉट
        vline = ax.get_vertical_line(p, color=BLUE)   # "get_vertical_line": x अक्ष से बिंदु तक एक ऊर्ध्वाधर डैशड लाइन
        both = ax.get_lines_to_point(ax.c2p(-3, -1), color=GREY)   # "get_lines_to_point": क्षैतिज और ऊर्ध्वाधर दोनों गाइड लाइन
        solid = ax.get_line_from_axis_to_point(   # "get_line_from_axis_to_point": सामान्य संस्करण, चुनी गई लाइन क्लास के साथ
            1, ax.c2p(3, -2), line_func=Line, color=GREEN)   # y अक्ष (index=1) से बिंदु तक एक ठोस लाइन खींचें
        lab = Text("vertical / lines_to_point / from_axis(1, Line)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # मेथड विवरण लेबल
        win.play(Create(ax), run_time=0.8)   # निर्देशांक तंत्र बनाएँ
        win.play(FadeIn(lab), run_time=0.3)   # विवरण लेबल फ़ेड इन होता है
        win.play(FadeIn(dot), run_time=0.3)   # लक्ष्य बिंदु फ़ेड इन होता है
        win.play(Create(vline), run_time=0.6)   # नीली ऊर्ध्वाधर डैशड लाइन x अक्ष से बिंदु तक बढ़ती है
        win.play(Create(both), run_time=0.6)   # धूसर क्षैतिज और ऊर्ध्वाधर गाइड लाइन
        win.play(Create(solid), run_time=0.6)   # हरी ठोस लाइन y अक्ष को बिंदु से जोड़ती है
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: डेटा निर्देशांक (2, 1.5) पर एक लाल डॉट पिन किया गया है, और `get_vertical_line` **x अक्ष** से ऊपर की ओर एक डैशड लाइन खींचता है; `get_lines_to_point` (-3, -1) पर एक साथ क्षैतिज और ऊर्ध्वाधर लाइन देता है; अंत में सामान्य संस्करण `get_line_from_axis_to_point(1, ...)` **y अक्ष** (`index=1`) से (3, -2) तक एक **ठोस** लाइन (`line_func=Line`) खींचता है। तीनों मेथड्स के परिणाम साधारण `Line`-परिवार के ऑब्जेक्ट हैं जिन्हें `Create` सीधे बना सकता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-lines.mp4" controls width="560"></video>

> नोट:
>
> - गाइड लाइन का एंकर एक **दृश्य बिंदु** होता है, डेटा निर्देशांक नहीं: पहले `ax.c2p(...)` कॉल करें, फिर उसे पास करें।
> - `get_vertical_line` हमेशा x अक्ष से शुरू होता है; y अक्ष से शुरू करने के लिए, `index=1` के साथ सामान्य संस्करण का उपयोग करें।

### plot_line_graph

```python
def plot_line_graph(self, x_values: Iterable[float], y_values: Iterable[float],
                    z_values: Iterable[float] | None = None, line_color: ParsableManimColor = PURE_YELLOW,
                    add_vertex_dots: bool = True, vertex_dot_radius: float = 0.08,
                    vertex_dot_style: dict | None = None, **kwargs) -> VDict
```

**असतत डेटा बिंदुओं** से एक लाइन ग्राफ़ बनाता है (फ़ंक्शन सैंपलिंग से नहीं): प्रत्येक बिंदु `c2p` से परिवर्तित होकर सीधे खंडों से जोड़ा जाता है, और डिफ़ॉल्ट रूप से हर शीर्ष पर एक `Dot` रखी जाती है। एक `VDict` लौटाता है; पॉलीलाइन `line_graph["line_graph"]` है और डॉट्स `line_graph["vertex_dots"]` हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float]` | आवश्यक | x डेटा |
| `y_values` | `Iterable[float]` | आवश्यक | y डेटा (x के समान लंबाई होनी चाहिए) |
| `z_values` | `Iterable[float] \| None` | `None` (सभी 0) | 3D डेटा |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | पॉलीलाइन का रंग |
| `add_vertex_dots` | `bool` | `True` | शीर्ष डॉट्स बनाएँ या नहीं |
| `vertex_dot_radius` | `float` | `0.08` | डॉट की त्रिज्या |
| `vertex_dot_style` | `dict \| None` | `None` | `Dot` को पास की गई स्टाइल |
| `**kwargs` | — | — | पॉलीलाइन `VGroup` को पास किए गए (जैसे `stroke_width=4`) |

> **रिटर्न**: एक `VDict` (कुंजी `"line_graph"` पॉलीलाइन, `"vertex_dots"` डॉट्स)।

#### उदाहरण: एक `plot_line_graph` असतत लाइन ग्राफ़

चार असतत डेटा बिंदुओं को एक सुनहरी पॉलीलाइन (स्ट्रोक की चौड़ाई 4) में जोड़ा गया है, फिर शीर्ष डॉट्स फ़ेड इन होती हैं — दो खंडों के बीच का "कोना" स्वयं डेटा बिंदु है।

```python
from real_time_manim import Scene, Axes, Text, \
    YELLOW, GREY_B, UP, DOWN, GOLD_E, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class LineGraphDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("02b-plot_line_graph", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखकर दिखाएँ

        ax = Axes(x_range=[0, 5, 1], y_range=[0, 5, 1],
                  x_length=8, y_length=5).add_coordinates()   # प्रथम चतुर्थांश का निर्देशांक तंत्र
        lg = ax.plot_line_graph(x_values=[0, 1.5, 2.8, 4],   # "plot_line_graph": असतत डेटा बिंदुओं को जोड़ता है (फ़ंक्शन सैंपलिंग नहीं)
                                y_values=[1, 3, 4, 2.5],
                                line_color=GOLD_E, stroke_width=4)   # पैरामीटर "line_color"/"stroke_width": पॉलीलाइन का रंग और स्ट्रोक की चौड़ाई
        lab = Text("plot_line_graph(x=[0,1.5,2.8,4], y=[1,3,4,2.5])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # पैरामीटर विवरण लेबल
        win.play(Create(ax), run_time=0.7)   # निर्देशांक तंत्र बनाएँ
        win.play(FadeIn(lab), run_time=0.3)   # विवरण लेबल फ़ेड इन होता है
        win.play(Create(lg["line_graph"]), run_time=1.0)   # पॉलीलाइन स्वयं (लौटाए गए VDict की "line_graph" कुंजी)
        win.play(FadeIn(lg["vertex_dots"]), run_time=0.5)   # शीर्ष डॉट्स ("vertex_dots" कुंजी)
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `plot_line_graph` चार डेटा बिंदु `(0,1) (1.5,3) (2.8,4) (4,2.5)` लेता है, प्रत्येक को `c2p` से परिवर्तित करके सीधे खंडों से जोड़ता है — यह एक **असतत पॉलीलाइन** बनाता है और बिंदुओं के बीच कोई इंटरपोलेशन नहीं करता, इसलिए "कोने" स्वयं डेटा बिंदु होते हैं। रिटर्न मान एक `VDict` है: पॉलीलाइन `lg["line_graph"]` से और शीर्ष डॉट्स `lg["vertex_dots"]` से लें, और दोनों को अलग-अलग एनिमेट किया जा सकता है (उदाहरण पहले लाइन बनाता है और बाद में डॉट्स को जगमगाता है)।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-linegraph.mp4" controls width="560"></video>

> नोट: `x_values`/`y_values` की लंबाई समान होनी चाहिए (आंतरिक रूप से `zip(strict=True)`, मेल न खाने पर `ValueError` उठता है); चिकने कर्व के लिए इसके बजाय [`ax.plot`](05-Function-Graphs.md) का उपयोग करें।

---

इन्हें भी देखें: [द्वि-आयामी निर्देशांक तंत्र](02-Axes.md) · [निर्देशांक रूपांतरण](03-Coordinate-Conversion.md) · [प्लॉट लेबल और सहायक लाइनें](05b-Plot-Labels-and-Helper-Lines.md)