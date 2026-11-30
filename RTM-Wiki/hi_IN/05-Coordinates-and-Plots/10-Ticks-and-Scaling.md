# टिक्स और स्केलिंग

RTM सामान्य वेक्टर फ़ॉलबैक रेंडरर का उपयोग करता है (2026-10-11 को वास्तविक रेंडर द्वारा सत्यापित; फ़ॉलबैक सही ढंग से ड्रॉ करता है)। `scaling=` पैरामीटर एक `_ScaleBase` सबक्लास स्वीकार करता है और संख्या-रेखा के टिक्स की अरैखिक मैपिंग निर्धारित करता है।

## LogBase

`LogBase(base=10, custom_labels=True)`

एक लघुगणकीय-स्केल ऑब्जेक्ट; रैखिक स्टेप को दशक टिक्स `base**k` में बदलने और `10^2` के रूप के LaTeX लेबल उत्पन्न करने के लिए इसे `NumberLine(scaling=...)` या `Axes(y_axis_config={"scaling": LogBase(...)})` में पास करें।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `base` | `float` | `10` | लघुगणक का आधार |
| `custom_labels` | `bool` | `True` | क्या `10^k` रूप के कस्टम लेबल उपयोग करने हैं (`False` साधारण संख्याएँ दिखाता है) |

तीन मुख्य मेथड (सभी सिस्टम द्वारा स्वचालित रूप से कॉल होते हैं, और मैन्युअली भी कॉल किए जा सकते हैं):

| मेथड | सिग्नेचर | विवरण |
| --- | --- | --- |
| `function` | `(value) -> float` | `base ** value`: किसी "घातांक" को वास्तविक मान में बदलता है |
| `inverse_function` | `(value) -> float` | वास्तविक मान → घातांक; **`value <= 0` पर `ValueError` उठाता है** |
| `get_custom_labels` | `(val_range, unit_decimal_places=0, **base_config) -> list[Integer]` | `10^k` लेबल उत्पन्न करता है |

## LinearBase

`LinearBase(scale_factor=1.0)`

डिफ़ॉल्ट रैखिक स्केल (`function = scale_factor * value`); यह प्रत्येक अक्ष के लिए डिफ़ॉल्ट `scaling` है। आपको इसे स्पष्ट रूप से केवल तब पास करना होता है जब आप सभी टिक्स को किसी गुणक से गुणा करना चाहते हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `scale_factor` | `float` | `1.0` | ढलान; `LogBase` के समान मेथड (`function`/`inverse_function`), `custom_labels=False` |

## _ScaleBase (कस्टम-स्केल एक्सटेंशन पॉइंट)

```python
class _ScaleBase:
    def __init__(self, custom_labels: bool = False)
    def function(self, value) -> float            # इसे ओवरराइड करना अनिवार्य है
    def inverse_function(self, value) -> float    # इसे ओवरराइड करना अनिवार्य है
    def get_custom_labels(self, val_range, **kw_args) -> Iterable[VMobject]   # वैकल्पिक रूप से ओवरराइड करें
```

अग्रणी अंडरस्कोर के बावजूद, यह एक **सार्वजनिक एक्सटेंशन पॉइंट** है: कोई भी `scaling=` पैरामीटर इसके सबक्लास स्वीकार करता है (हैंडबुक में `SqrtBase` शामिल नहीं है; वर्गमूल / वर्ग स्केल के लिए, आप स्वयं इसका सबक्लास बनाएँ)।

- `function`: मान → अक्ष पर "तार्किक स्थिति" (`NumberLine` आंतरिक रूप से पूरे `x_range` को इसके माध्यम से चलाता है)।
- `inverse_function`: `function` का व्युत्क्रम; `n2p`/`p2c` इसका उपयोग वास्तविक मान पुनः प्राप्त करने के लिए करते हैं।
- `get_custom_labels(val_range)`: `val_range` के साथ एक-से-एक संबंध में लेबल लौटाता है; केवल `custom_labels=True` के साथ मिलकर उपयोग होता है।

## उदाहरण 1: `Axes` के y अक्ष को `LogBase` पर स्विच करना

यह पृष्ठ के `Example` का वास्तव में रेंडर किया गया संस्करण है: `Axes` **केवल y अक्ष** को लॉग स्केल में बदलता है और `y=x²` को `plot` करता है। वही वक्र रैखिक y अक्ष पर तेज़ी से ऊपर उठता है, जबकि लॉग y अक्ष पर यह धीरे-धीरे बढ़ते हुए वक्र में दबा हुआ दिखता है।

```python
from real_time_manim import (
    Axes, Create, DOWN, FadeIn, GREY_B, LEFT, LinearBase, LogBase,
    NumberLine, Scene, Text, UP, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LogBaseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("10-LogBase", font_size=34, color=YELLOW).to_edge(UP)   #पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   #शीर्षक लिखें

        ax = Axes(x_range=[0, 10, 1], y_range=[-2, 6, 1], tips=False,   #दोनों अक्षों की डेटा रेंज
                  axis_config={"include_numbers": True},   #दोनों अक्षों पर टिक संख्याएँ हैं
                  y_axis_config={"scaling": LogBase(custom_labels=True)})   #पैरामीटर "scaling": y अक्ष को लॉग स्केल में बदलें
        graph = ax.plot(lambda x: x**2,   #y=x^2 प्लॉट करें: लॉग y अक्ष पर यह "दबकर" बढ़ता वक्र बन जाता है
                        x_range=[0.001, 10],   #x_min > 0 होना चाहिए (LogBase का inverse_function ≤0 पर ValueError उठाता है)
                        use_smoothing=False)
        lab = Text("y_axis_config={'scaling': LogBase()}",
                   font_size=24, color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   #कैप्शन को शीर्षक के नीचे रखें
        win.play(Create(ax), FadeIn(lab), run_time=0.8)   #अक्ष और कैप्शन साथ में प्रकट होते हैं
        win.play(Create(graph), run_time=0.8)   #वक्र बनाएँ
        win.play(Wait(0.8))   #0.8s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है:

- `scaling=` अक्ष ऑब्जेक्ट का पैरामीटर है (`axis_config` / `x_axis_config` / `y_axis_config` के माध्यम से पास किया जा सकता है); `LogBase(custom_labels=True)` रैखिक स्टेप को दशक टिक्स `base**k` में बदलता है और `10^2` के रूप के लेबल उत्पन्न करता है।
- `plot` का प्रत्येक x पहले `function` से गुज़रता है ताकि अक्ष पर उसकी स्थिति प्राप्त हो सके।
- ध्यान दें कि `LogBase.inverse_function(value<=0)` `ValueError: log(0) is undefined` उठाता है, इसलिए **`plot` / `x_range` की निचली सीमा > 0 होनी चाहिए**।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-logbase.mp4" controls width="560"></video>

> **`LogBase` का सीधे `NumberLine` पर उपयोग न करें**:
>
> - `NumberLine(x_range=[0, 6, 1], scaling=LogBase(base=10), include_numbers=True)` क्रैश हो जाता है (`x_range` में 0 शामिल है, जो 0 का लॉग लेने के समान है)।
> - `x_range=[1, 6, 1]` के साथ भी, manim टिक्स को रेखा से बाहर रखता है (`length=9` पर मापा गया, टिक्स x≈-6.3…-4.9 पर गिरते हैं और `include_numbers` 0 लेबल उत्पन्न करता है)।
> - लॉग स्केल प्रदर्शित करने के लिए, `Axes(y_axis_config={"scaling": LogBase(...)})` का उपयोग करें; यही वह मार्ग है जो काम करता है।

## उदाहरण 2: `LinearBase` द्वारा सभी टिक्स को किसी गुणक से गुणा करना

`LinearBase(scale_factor)` केवल `function(v) = scale_factor * v` है; बिना आर्ग्युमेंट के यह `1.0` होता है, अर्थात् सभी अक्षों के लिए डिफ़ॉल्ट स्केल। उदाहरण दो `NumberLine` को एक के ऊपर एक रखता है, दूसरे को `1.5` पास करता है, और टिक का अंतराल समग्र रूप से बदल जाता है।

```python
from real_time_manim import (
    Axes, Create, DOWN, FadeIn, GREY_B, LEFT, LinearBase, LogBase,
    NumberLine, Scene, Text, UP, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinearBaseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("10-LinearBase", font_size=34, color=YELLOW).to_edge(UP)   #पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   #शीर्षक लिखें

        base = NumberLine(x_range=[0, 6, 1], length=9,   #डिफ़ॉल्ट स्केल: LinearBase(scale_factor=1.0)
                          include_numbers=True).shift(UP * 0.9 + LEFT * 0.6)
        wide = NumberLine(x_range=[0, 6, 1], length=9,   #पैरामीटर "scale_factor": सभी टिक्स को 1.5 से गुणा करें
                          scaling=LinearBase(scale_factor=1.5),
                          include_numbers=True).shift(DOWN * 0.9)
        la = Text("LinearBase(scale_factor=1.0)  # default", font_size=22,
                  color=GREY_B).next_to(base, UP, buff=0.25)
        lb = Text("LinearBase(scale_factor=1.5)", font_size=22,
                  color=GREY_B).next_to(wide, DOWN, buff=0.25)
        win.play(Create(base), Create(wide), FadeIn(la), FadeIn(lb), run_time=0.8)   #दोनों संख्या-रेखाएँ साथ में प्रकट होती हैं
        win.play(Wait(0.8))   #0.8s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: किसी `NumberLine` की टिक स्थिति = अक्ष पर मैप किया गया `scaling.function(value)`, इसलिए `scale_factor=1.5` प्रत्येक टिक को 1.5× बाहर की ओर धकेलता है (0 बिंदु अपनी जगह रहता है) जबकि लेबल मान वही रहते हैं — दृश्य रूप में, "टिक्स खिंच जाते हैं"।

`inverse_function` इसका व्युत्क्रम है; `n2p` / `p2c` इसका उपयोग वास्तविक मान पुनः प्राप्त करने के लिए करते हैं।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-linearbase.mp4" controls width="560"></video>

> दोनों संख्या-रेखाएँ **एक ही `x_range` का उपयोग करती हैं, केवल `scaling` बदला गया है**: जब `scale_factor ≠ 1` होता है तो टिक्स पूरी रेखा को नहीं भरते (manim स्वचालित रूप से पुनः-सामान्यीकृत नहीं करता); यह अपस्ट्रीम व्यवहार है, दोनों इंजनों में समान।
>
> स्केल को अनुकूलित करने के लिए (जैसे वर्गमूल / वर्ग अक्ष), `_ScaleBase` को सबक्लास करें और `function` / `inverse_function` को ओवरराइड करें (वैकल्पिक रूप से `get_custom_labels`)।

इन्हें भी देखें: [संख्या रेखा NumberLine](01-NumberLine.md) · [द्वि-आयामी निर्देशांक तंत्र](02-Axes.md) · [ग्रिड और सम्मिश्र तल](04-Grids-and-Complex-Plane.md)