# प्रायिकता और प्रतिदर्श समष्टि SampleSpace

RTM सामान्य सदिश fallback रेंडरर का उपयोग करता है (2026-10-11 को वास्तविक रेंडर द्वारा सत्यापित; fallback सही ढंग से चित्रित करता है)। व्यवहार में हैंडबुक के अनुभाग 9 में केवल एक प्रविष्टि है, `SampleSpace` (अन्य प्रायिकता mobject जैसे `Tree` और `Bayes` शामिल नहीं हैं)।

## SampleSpace

`SampleSpace(height=3, width=3, fill_color=DARK_GREY, fill_opacity=1, stroke_width=0.5, stroke_color=LIGHT_GREY, default_label_scale_val=1)`

एक 2D आयताकार "प्रतिदर्श समष्टि" ब्लॉक (प्रायिकता वीडियो में प्रयुक्त बॉक्स); इसे प्रायिकता सूची द्वारा क्षैतिज / लंबवत रूप से उप-ब्लॉकों में विभाजित किया जा सकता है, साथ में ब्रेसिज़ और टेक्स्ट लेबल के साथ। यह `Rectangle` का उपवर्ग है, और `sample_space[i]` i-वें ब्लॉक को इंडेक्स करता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `height` / `width` | `float` | `3` / `3` | आकार |
| `fill_color` | `ParsableManimColor` | `DARK_GREY` | फ़िल रंग |
| `fill_opacity` | `float` | `1` | अपारदर्शिता |
| `stroke_width` | `float` | `0.5` | स्ट्रोक चौड़ाई |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | स्ट्रोक रंग |
| `default_label_scale_val` | `float` | `1` | लेबल स्केल गुणक |

## विधि अवलोकन

| विधि | सिग्नेचर | आवृत्ति | उद्देश्य |
| --- | --- | --- | --- |
| `add_title` | `(title="Sample space", buff=0.25) -> None` | 🟡 | ऊपर एक `Tex` शीर्षक जोड़ता है (बहुत चौड़ा होने पर स्वतः बॉक्स की चौड़ाई तक छोटा किया जाता है) |
| `divide_horizontally` | `(*args, **kwargs) -> None` | 🟡 | क्षैतिज रूप से विभाजित करता है; परिणाम `horizontal_parts` में संग्रहीत होता है और स्वयं में `add` किया जाता है |
| `divide_vertically` | `(*args, **kwargs) -> None` | 🟡 | लंबवत रूप से विभाजित करता है; परिणाम `vertical_parts` में संग्रहीत होता है |
| `get_horizontal_division` | `(p_list, colors=[GREEN_E, BLUE_E], vect=DOWN) -> VGroup` | ⚪ | केवल क्षैतिज टुकड़े उत्पन्न करता है, उन्हें जोड़ता नहीं |
| `get_vertical_division` | `(p_list, colors=[MAROON_B, YELLOW], vect=RIGHT) -> VGroup` | ⚪ | केवल लंबवत टुकड़े उत्पन्न करता है, उन्हें जोड़ता नहीं |
| `get_division_along_dimension` | `(p_list, dim, colors, vect) -> VGroup` | ⚪ | सामान्य विभाजन (`dim`: 0=लंबवत, 1=क्षैतिज) |
| `complete_p_list` | `(p_list) -> list[float]` | ⚪ | जब प्रायिकताओं का योग 1 से कम हो तो शेष स्वतः भर देता है |
| `add_label` | `(label) -> None` | ⚪ | `self.label` में एक लेबल स्ट्रिंग दर्ज करता है (कोई mobject नहीं बनाता) |
| `get_side_braces_and_labels` | `(labels, direction=LEFT, **kwargs) -> VGroup` | समर्थित नहीं | `horizontal_parts` में ब्रेसिज़ और लेबल जोड़ता है। **Upstream manim 0.21 में एक बग है; इसे कॉल करने पर क्रैश होता है** (नीचे देखें) |
| `get_top_braces_and_labels` | `(labels, **kwargs) -> VGroup` | समर्थित नहीं | ऊपर जैसा ही (`vertical_parts` के शीर्ष पर ब्रेसिज़ जोड़ता है) |
| `get_bottom_braces_and_labels` | `(labels, **kwargs) -> VGroup` | समर्थित नहीं | ऊपर जैसा ही (तल पर) |
| `get_subdivision_braces_and_labels` | `(parts, labels, direction, buff=0.1, min_num_quads=1) -> VGroup` | समर्थित नहीं | तीनों का सामान्य संस्करण; यही क्रैश का कारण है (नीचे देखें) |

> **ऊपर दिए गए चारों "ब्रेसिज़ + लेबल" हेल्पर manim 0.21 में अप्रयोग्य हैं** (दोनों इंजनों में समान):
> `get_subdivision_braces_and_labels` `min_num_quads` को `Brace(...)` तक पास करता है
> (`manim/mobject/graphing/probability.py:159`), लेकिन 0.21 के `Brace` में अब वह औपचारिक पैरामीटर नहीं है,
> इसलिए यह `TypeError: Mobject.__init__() got an unexpected keyword argument 'min_num_quads'` उठाता है।
> ब्रेस लेबल पाने के लिए, **`Brace(part, direction)` + `brace.get_text(...)` के साथ स्वयं करें**, जो ठीक वही है जो इस पृष्ठ के उदाहरण करते हैं।
| `add_braces_and_labels` | `() -> None` | ⚪ | पहले से उत्पन्न ब्रेसिज़ और लेबल को स्वयं में मिला देता है |

## पैरामीटर (विभाजन के लिए)

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `p_list` | `float \| Iterable[float]` | आवश्यक | प्रत्येक ब्लॉक का हिस्सा (जब योग < 1 हो तो `1-sum` स्वतः भरता है) |
| `colors` | `Sequence[ParsableManimColor]` | विधि तालिका देखें | रंग योजना (`color_gradient` लागू किया जाता है) |
| `vect` | `Vector3D` | विधि तालिका देखें | विभाजन/लेबल की दिशा |
| `labels` | `list[str \| VMobject]` | आवश्यक | प्रत्येक ब्लॉक का लेबल |
| `buff` | `float` | `0.1` | ब्रेस buff |
| `min_num_quads` | `int` | `1` | ब्रेस उपविभाजन खंडों की संख्या |

## उदाहरण 1: `divide_vertically` + ब्रेस लेबल

`divide_vertically(p_list, colors, vect)` बॉक्स को प्रायिकता सूची द्वारा लंबवत रूप से कई ब्लॉकों में विभाजित करता है; परिणाम `poly.vertical_parts` में संग्रहीत होता है और स्वयं में `add` किया जाता है; `poly[i]` भी सीधे i-वें ब्लॉक को इंडेक्स करता है। यह उदाहरण तीन ब्लॉकों 0.37 / 0.13 / 0.50 में विभाजित करता है, फिर पहले और अंतिम ब्लॉक पर एक `Brace` + मान लेबल संलग्न करता है।

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class VerticalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("09-SampleSpace", font_size=34, color=YELLOW).to_edge(UP)   #पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखकर दिखाएँ

        poly = SampleSpace(width=2, height=2, stroke_width=5, fill_opacity=0.1)   #प्रतिदर्श समष्टि बॉक्स
        poly.divide_vertically(   #"divide_vertically": प्रायिकता सूची द्वारा लंबवत विभाजित करें
            p_list=np.array([0.37, 0.13, 0.5]),   #पैरामीटर "p_list": प्रत्येक ब्लॉक का हिस्सा (योग 1.7 से कम होने पर शेष स्वतः भरता है)
            colors=[BLACK, WHITE, GRAY],   #पैरामीटर "colors": रंग योजना (gradient स्वतः लागू होता है)
            vect=RIGHT)   #पैरामीटर "vect": विभाजन दिशा
        poly.add_title("Sample space")   #"add_title": बॉक्स के ऊपर शीर्षक
        win.play(Create(poly), run_time=1.5)   #बॉक्स और विभाजित ब्लॉक बनाएँ
        win.play(Wait(1.0))   #1.7s प्रतीक्षा करें

        b0 = Brace(poly.vertical_parts[0], LEFT)   #ब्लॉक 0 के बाईं ओर एक ब्रेस लगाएँ
        t0 = b0.get_text("0.37")   #"get_text": ब्रेस के बगल का लेबल
        b2 = Brace(poly.vertical_parts[2], RIGHT)   #सबसे दाएँ ब्लॉक के दाईं ओर एक लगाएँ
        t2 = b2.get_text("0.50")
        win.play(FadeIn(b0), FadeIn(t0), run_time=0.9)   #दोनों लेबल एक के बाद एक फ़ेड इन होते हैं
        win.play(FadeIn(b2), FadeIn(t2), run_time=0.9)
        win.play(Wait(1.6))   #1.6s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है:

- `divide_vertically` चौड़ाई को `p_list` के अनुपातों के अनुसार विभाजित करता है; `colors` में केवल 3 प्रविष्टियाँ हैं → प्रत्येक ब्लॉक के लिए एक रंग (3 से अधिक ब्लॉक होने पर यह `color_gradient` से इंटरपोलेट करता है)।
- `add_title` बॉक्स के ऊपर `Tex` के साथ शीर्षक लिखता है (बहुत चौड़ा होने पर स्वतः बॉक्स की चौड़ाई तक छोटा किया जाता है)।
- ब्रेसिज़ मानक `Brace` हैं जो `vertical_parts[i]` के बाएँ / दाएँ संलग्न हैं, और `get_text` उनके बगल की लेबल पंक्ति देता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-basic.mp4" controls width="560"></video>

> नोट:
>
> - `add_title` आंतरिक रूप से `Tex(title)` का उपयोग करता है, इसलिए **शीर्षक में `_` न रखें** (math-mode सबस्क्रिप्ट, `Missing $ inserted` उठाता है); अंडरस्कोर पाने के लिए उसे एस्केप करें या इसके बजाय `Text` का उपयोग करें।
> - जब तक `p_list` का योग ≤1 है, `complete_p_list` कमी को स्वतः अंतिम ब्लॉक में भर देता है।

## उदाहरण 2: `divide_horizontally` + कमी का स्वतः भरना

`divide_horizontally` उसी तर्क का क्षैतिज संस्करण है; परिणाम `grid.horizontal_parts` में संग्रहीत होता है। यह उदाहरण केवल `[0.4, 0.25]` देता है; शेष 0.35 स्वतः तीसरे ब्लॉक के रूप में भर दिया जाता है।

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HorizontalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("09-divide_horizontally", font_size=34, color=YELLOW).to_edge(UP)   #पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखकर दिखाएँ

        grid = SampleSpace(height=2.5, width=3, fill_opacity=0.6)   #एक अधिक चपटी प्रतिदर्श समष्टि
        grid.divide_horizontally(   #"divide_horizontally": प्रायिकता सूची द्वारा क्षैतिज विभाजित करें
            p_list=[0.4, 0.25],   #केवल दो ब्लॉक = 0.65; शेष 0.35 complete_p_list द्वारा तीसरे ब्लॉक के रूप में भरा जाता है
            colors=[GREEN_E, BLUE_E],
            vect=DOWN)   #पैरामीटर "vect": विभाजन दिशा
        grid.add_title("horizontal division")   #शीर्षक विभाजन विधि बताता है (Tex में `_` न रखें)
        win.play(Create(grid), run_time=1.5)   #तीनों ब्लॉक बनाएँ
        win.play(Wait(1.0))   #1.7s प्रतीक्षा करें

        labels = ["0.40", "0.25", "0.35"]
        braces = [Brace(grid.horizontal_parts[i], LEFT) for i in range(3)]   #प्रत्येक पंक्ति के बाईं ओर एक ब्रेस
        texts = [braces[i].get_text(labels[i]) for i in range(3)]
        win.play(*[FadeIn(b) for b in braces], run_time=0.9)   #तीनों ब्रेसिज़ एक साथ फ़ेड इन होती हैं
        win.play(*[FadeIn(t) for t in texts], run_time=0.9)   #तीनों लेबल एक साथ फ़ेड इन होते हैं
        win.play(Wait(1.6))   #1.6s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: क्षैतिज विभाजन के बाद, `horizontal_parts` ऊपर से नीचे की ओर व्यवस्थित होते हैं; `colors=[GREEN_E, BLUE_E]` केवल दो रंग देता है → तीनों ब्लॉक एक gradient के साथ रंगे जाते हैं। `complete_p_list` 1 से कम वाले भाग को अंत में भर देता है, इसलिए तीसरे ब्लॉक का लेबल स्वतः गणना किया गया `0.35` है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-horizontal.mp4" controls width="560"></video>

> नोट:
>
> - `horizontal_parts[i]` एक **उप-ब्लॉक mobject** है, इसलिए आप उस पर सीधे `Brace` / रंग / एनिमेशन लगा सकते हैं।
> - `parts.braces` और `parts.labels` केवल तब लिखे जाते हैं जब आप उन चार हेल्पर से गुज़रते हैं (0.21 में टूटे हुए)।

इन्हें भी देखें: [बार चार्ट BarChart](08-बार-चार्ट-BarChart.md) · [कंटेनर और समूहन](../04-आकार-और-पाठ/06-कंटेनर-VGroup-और-समूहीकरण.md) · [बूलियन संक्रियाएँ](../04-आकार-और-पाठ/05-बूलियन-संक्रियाएँ.md)
