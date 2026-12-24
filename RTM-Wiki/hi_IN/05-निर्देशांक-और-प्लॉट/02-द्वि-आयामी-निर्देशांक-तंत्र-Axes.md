# द्वि-आयामी निर्देशांक तंत्र Axes

`Axes` दो `NumberLine`s से बना एक आयताकार निर्देशांक तंत्र है: `x_range`/`y_range` डेटा परास तय करते हैं और `x_length`/`y_length` स्क्रीन पर लंबाई तय करते हैं। `c2p`/`p2c` रूपांतरण संभालते हैं, `plot` वक्र खींचता है और `get_area` क्षेत्रफल की गणना करता है (रूपांतरण के लिए देखें [निर्देशांक रूपांतरण](03-निर्देशांक-रूपांतरण-c2p-p2c-add_coordinates.md), वक्रों के लिए देखें [05 फ़ंक्शन ग्राफ़](05-फ़ंक्शन-वक्रों-को-प्लॉट-करना-plot-और-पैरामीट्रिक-वक्र.md))।

## पैरामीटर

### class Axes

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             axis_config: dict | None = None, x_axis_config: dict | None = None,
             y_axis_config: dict | None = None, tips: bool = True, **kwargs: Any) -> None:
```

`x_range`/`y_range` **डेटा परास और टिक चरण** तय करते हैं, जबकि `x_length`/`y_length` **स्क्रीन पर भौतिक लंबाई** तय करते हैं; साथ में ये स्केल तय करते हैं (= `x_length / (x_max - x_min)`)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]`; दो-तत्वों वाला ट्यूपल स्वचालित रूप से `step=1` भर देता है; `step` केवल टिक/लेबल घनत्व को प्रभावित करता है, स्केल को नहीं |
| `y_range` | `Sequence[float] \| None` | `None` → `[-4, 4, 1]` | ऊपर जैसा ही |
| `x_length` | `float \| None` | `None` → फ़्रेम चौड़ाई से अनुमानित (लगभग 12) | x अक्ष की स्क्रीन पर लंबाई (Manim इकाइयाँ) |
| `y_length` | `float \| None` | `None` → फ़्रेम ऊँचाई से अनुमानित (लगभग 6) | y अक्ष की स्क्रीन पर लंबाई |
| `axis_config` | `dict \| None` | `{"include_tip": tips, "numbers_to_exclude": [0]}` | **दोनों** `NumberLine`s को भेजे जाने वाले सामान्य पैरामीटर (`font_size`, `include_numbers`, `scaling`…) |
| `x_axis_config` | `dict \| None` | `{}` | केवल x अक्ष पर लागू, `axis_config` के साथ मिलाया जाता है (बाद वाले की प्राथमिकता कम) |
| `y_axis_config` | `dict \| None` | `{"rotation": 90*DEGREES, "label_direction": LEFT}` | केवल y अक्ष पर लागू (डिफ़ॉल्ट रूप से 90° घुमाया गया) |
| `tips` | `bool` | `True` | क्या दोनों अक्षों पर एक तीर हो |
| `**kwargs` | — | — | `VGroup`/`CoordinateSystem` को अग्रेषित (`color`, `stroke_width`…) |

> **लौटाता है**: एक `Axes` इंस्टेंस। मुख्य अर्थ-विज्ञान: जब 0, `[min, max]` के अंदर नहीं होता है तो निर्देशांक तंत्र स्वचालित रूप से खिसक जाता है ताकि 0 (या निकटतम सिरा) स्क्रीन के केंद्र में आ जाए, और `c2p` सही बना रहता है। सामान्य विशेषताएँ: `x_axis`, `y_axis`, `axes`, `x_range`, `y_range`, `dimension=2`।

#### उदाहरण: `x_range`/`length`/`tips`/`axis_config` के साथ सामान्य निर्माण

परास `[-4,4]×[-3,3]`, स्क्रीन `8×5`, अक्ष-सिरे पर तीर नहीं, अक्ष पर छोटा फ़ॉन्ट आकार, फिर टिक संख्याएँ, अक्ष नाम और एक परवलय।

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesCtorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("02-Axes", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],   # पैरामीटर "x_range"/"y_range": डेटा परास और टिक चरण
                  x_length=8, y_length=5,                   # पैरामीटर "x_length"/"y_length": स्क्रीन पर भौतिक लंबाई
                  tips=False, axis_config={"font_size": 24})   # पैरामीटर "tips": अक्ष-सिरे पर तीर; "axis_config": दोनों अक्षों के लिए सामान्य पैरामीटर
        ax.add_coordinates()   # दोनों अक्षों पर टिक संख्याएँ जोड़ें
        labels = ax.get_axis_labels("x", "y")   # दो अक्ष नाम x/y (इन्हें आपको स्वयं दृश्य में जोड़ना होता है)
        curve = ax.plot(lambda x: 0.5 * x**2, color=BLUE)   # साथ में एक परवलय खींचें (पैरामीटर के लिए पृष्ठ 05 देखें)
        lab = Text("x_range=[-4,4,1]  y_range=[-3,3,1]  tips=False",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # पैरामीटर विवरण लेबल
        win.play(Create(ax), run_time=1.7)   # निर्देशांक तंत्र खींचें (टिक संख्याओं सहित)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # अक्ष नाम और विवरण लेबल फ़ेड इन होते हैं
        win.play(Create(curve), run_time=1.7)   # परवलय खींचें
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले "डेटा परास [-4,4]×[-3,3], स्क्रीन 8×5" से निर्देशांक तंत्र बनाता है, जो स्केल तय करता है (x में प्रति डेटा इकाई 1 Manim इकाई, y में लगभग 0.83)। `tips=False` अक्ष-सिरे के तीर हटा देता है और `axis_config={"font_size": 24}` दोनों अक्षों की संख्याएँ एक साथ छोटी कर देता है।

`add_coordinates()` टिक संख्याएँ जोड़ता है (0 डिफ़ॉल्ट रूप से बाहर रखा जाता है), `get_axis_labels("x", "y")` दो अक्ष नाम उत्पन्न करता है (लौटाए गए मान को आपको स्वयं दृश्य में जोड़ना होता है), और अंत में `plot` एक परवलय खींचकर "किसी फ़ंक्शन को सीधे निर्देशांक तंत्र पर खींचने" का प्रदर्शन करता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-ctor.mp4" controls width="560"></video>

> नोट:
>
> - `get_axis_labels(...)` का लौटाया गया मान **स्वचालित रूप से दृश्य में नहीं आता**; `self.add`/`FadeIn` भूल जाएँ तो यह बस खाली रहता है।
> - टिक संख्याओं से 0 का बाहर रहना `axis_config` के डिफ़ॉल्ट `numbers_to_exclude=[0]` का काम है; 0 दिखाने के लिए स्पष्ट रूप से `axis_config={"numbers_to_exclude": []}` भेजें।

### add_coordinates

```python
def add_coordinates(self, *axes_numbers: Iterable[float] | None | dict, **kwargs) -> Self
```

अक्षों में टिक संख्याएँ या कस्टम लेबल जोड़ता है, तर्कों को अक्ष क्रम में एक-एक करके लेता है:

- कोई तर्क नहीं: प्रत्येक अक्ष अपनी डिफ़ॉल्ट संख्याएँ उपयोग करता है
- `None`: वह अक्ष अपना डिफ़ॉल्ट बनाए रखता है
- `list`: केवल ये मान दिखाएँ
- `dict`: मानों को मनमाने लेबल से मैप करें

लेबल `ax.coordinate_labels` (एक `VGroup`) से प्राप्त करें।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*axes_numbers` | `Iterable[float] \| None \| dict` | सभी `None` | अक्ष क्रम (x, y, [z]) में एक-एक करके दिए जाते हैं; `None`=डिफ़ॉल्ट संख्याएँ, `list`=दिए गए मान, `dict`=मान→लेबल |
| `**kwargs` | — | — | `NumberLine.add_numbers`/`add_labels` को अग्रेषित (जैसे `font_size`) |

> **लौटाता है**: `Self` (चेन करने योग्य)।

#### उदाहरण: `add_coordinates` के list / dict रूप

x अक्ष मानों 1/2 को "Mon"/"Tue" पर मैप करने के लिए एक dict उपयोग करता है; y अक्ष केवल तीन संख्याएँ -2/0/2 दिखाने के लिए एक list उपयोग करता है; बिना तर्क वाला अक्ष अपनी डिफ़ॉल्ट संख्याएँ बनाए रखता है।

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesAddCoordDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("02-add_coordinates", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1], x_length=9, y_length=5)   # डिफ़ॉल्ट tips=True (अक्ष-सिरों पर तीर)
        ax.add_coordinates({1: "Mon", 2: "Tue"}, [-2, 0, 2])   # "add_coordinates": x अक्ष dict मान->लेबल, y अक्ष list केवल दिए गए मान दिखाता है
        labels = ax.get_axis_labels("x", "y")   # अक्ष नाम
        lab = Text("add_coordinates({1:Mon,2:Tue}, [-2,0,2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # पैरामीटर विवरण लेबल
        win.play(Create(ax), run_time=1.6)   # निर्देशांक तंत्र खींचें (तीरों और कस्टम लेबल सहित)
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # अक्ष नाम और विवरण लेबल फ़ेड इन होते हैं
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `add_coordinates` अक्ष क्रम में एक-एक करके तर्क लेता है — x अक्ष को एक dict मिलता है, इसलिए मान 1/2 "Mon"/"Tue" दिखाते हैं (शेष टिक अब लेबल नहीं होते); y अक्ष को list `[-2, 0, 2]` मिलती है और केवल उन तीन टिकों के नीचे संख्याएँ लगाता है। सब कुछ डिफ़ॉल्ट रखने के लिए, कोई तर्क न दें; एक अक्ष को अछूता छोड़ने के लिए `None` भेजें।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-addcoordinates.mp4" controls width="560"></video>

> नोट:
>
> - किसी dict का `str` मान `MathTex` (गणितीय इटैलिक) से रेंडर होता है; सीधे (upright) रूप के लिए एक `Tex`/`Text` ऑब्जेक्ट भेजें।
> - `add_coordinates` उस अक्ष पर पहले से मौजूद संख्याओं को **अधिलेखित** कर देता है; इसे दोबारा कॉल करने से पहले `ax.coordinate_labels` हटाएँ, अन्यथा पुराने और नए लेबल एक-दूसरे पर जमा हो जाएँगे।

### अक्ष गेटर: get_axis / get_axes / get_x_axis / get_y_axis / get_origin / get_*_unit_size (केवल तालिका)

```python
def get_axis(self, index: int) -> NumberLine
def get_axes(self) -> VGroup
def get_x_axis(self) -> NumberLine
def get_y_axis(self) -> NumberLine
def get_origin(self) -> Point3D
def get_x_unit_size(self) -> float
def get_y_unit_size(self) -> float
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `index` | `int` | आवश्यक | `0`=x, `1`=y; `get_origin()` `(0,0)` का दृश्य बिंदु लौटाता है, और `get_*_unit_size()` 1 डेटा इकाई की स्क्रीन पर लंबाई (स्केल) लौटाता है |

### अक्ष लेबल: get_axis_labels / get_x_axis_label / get_y_axis_label (केवल तालिका)

```python
def get_axis_labels(self, x_label: float | str | Mobject = "x", y_label: float | str | Mobject = "y") -> VGroup
def get_x_axis_label(self, label, edge=UR, direction=UR, buff=0.1, **kwargs) -> Mobject
def get_y_axis_label(self, label, edge=UR, direction=UP * 0.5 + RIGHT, buff=0.1, **kwargs) -> Mobject
```

एक कॉल में x/y लेबल उत्पन्न करें (जो `ax.axis_labels` में संग्रहीत होते हैं), या स्थिति को सटीक रूप से नियंत्रित करने के लिए अलग-अलग मेथड उपयोग करें; **लौटाए गए लेबल के लिए आपको स्वयं `self.add(...)` करना होगा** (ऊपर के उदाहरण में `FadeIn(labels)` देखें)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x_label` / `y_label` / `label` | `float \| str \| Mobject` | `"x"` / `"y"` | `str`/`float` `MathTex` से रेंडर होते हैं; आप सीधे `Tex`/`Text` भी भेज सकते हैं |
| `edge` | `Vector3D` | `UR` | वह अक्ष-किनारा जिससे लेबल चिपका रहता है |
| `direction` | `Vector3D` | सिग्नेचर देखें | `edge` के सापेक्ष आगे की स्थापन दिशा |
| `buff` | `float` | `0.1` | अक्ष से दूरी |
| `**kwargs` | — | — | अग्रेषित (`ThreeDAxes` संस्करण `rotation`, `rotation_axis` भी समर्थित करता है) |

---

इन्हें भी देखें: [निर्देशांक रूपांतरण](03-निर्देशांक-रूपांतरण-c2p-p2c-add_coordinates.md) · [गाइड रेखाएँ और रेखा ग्राफ़](02b-गाइड-लाइन-और-लाइन-ग्राफ़.md) · [फ़ंक्शन वक्र खींचना](05-फ़ंक्शन-वक्रों-को-प्लॉट-करना-plot-और-पैरामीट्रिक-वक्र.md) · [संख्या रेखा NumberLine](01-संख्या-रेखा-NumberLine.md)
