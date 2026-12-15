# बार चार्ट BarChart

RTM सामान्य वेक्टर फ़ॉलबैक रेंडरर का उपयोग करता है (2026-10-11 को वास्तविक रेंडर द्वारा सत्यापित; फ़ॉलबैक सही ढंग से बनाता है)। बार चार्ट `Axes` से विरासत में मिलते हैं, इसलिए `c2p`, `plot`, `get_area`, `x_axis_config` / `y_axis_config` सभी उपलब्ध हैं।

## BarChart

`BarChart(values, bar_names=None, y_range=None, x_length=None, y_length=None, bar_colors=["#003f5c", "#58508d", "#bc5090", "#ff6361", "#ffa600"], bar_width=0.6, bar_fill_opacity=0.7, bar_stroke_width=3, **kwargs)`

निर्माण बार्स को व्यवस्थित करता है, y अक्ष पर संख्याएँ और x अक्ष पर `bar_names` लेबल स्वचालित रूप से जोड़ता है। आंतरिक रूप से `x_range=[0, len(values), 1]` और `tips=False` निश्चित हैं; x अक्ष का डिफ़ॉल्ट `font_size=24` और `label_constructor=Tex` है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `values` | `MutableSequence[float]` | आवश्यक | प्रत्येक बार का मान, **ऋणात्मक भी हो सकता है** |
| `bar_names` | `Sequence[str] \| None` | `None` | x-अक्ष लेबल; `values` से छोटा होना ठीक है, **`values` से लंबा होने पर इंडेक्स सीमा से बाहर चला जाएगा**; ऋणात्मक बार्स के लेबल स्वचालित रूप से अक्ष के ऊपर रखे जाते हैं |
| `y_range` | `Sequence[float] \| None` | स्वचालित `[min(0,min(v)), max(0,max(v)), round(max(v)/y_length, 2)]` | y-अक्ष की सीमा और चरण; 2-ट्यूपल देने पर चरण स्वचालित रूप से भर दिया जाता है |
| `x_length` | `float \| None` | `min(len(values), frame_width-2)` | x-अक्ष की लंबाई |
| `y_length` | `float \| None` | `frame_height - 4` (=4) | y-अक्ष की लंबाई |
| `bar_colors` | `Iterable[str]` | 5-रंग पैलेट (सिग्नेचर देखें) | बार का रंग; लंबाई `values` से भिन्न होने पर स्वचालित रूप से ग्रेडिएंट इंटरपोलेट करता है; **सूची होना चाहिए** (`str` पास करना v0.17 के बाद हटा दिया गया है और चेतावनी देता है) |
| `bar_width` | `float` | `0.6` | बार की चौड़ाई (0~1, सेल का अनुपात) |
| `bar_fill_opacity` | `float` | `0.7` | फ़िल ओपैसिटी |
| `bar_stroke_width` | `float` | `3` | बार स्ट्रोक की चौड़ाई |
| `**kwargs` | — | — | `Axes` को अग्रेषित: `x_axis_config`, `y_axis_config`, `y_range`, आदि। |

मुख्य विशेषताएँ: `bars` (`VGroup[Rectangle]`), `values`, `bar_names`, `bar_colors`, `x_labels`, `bar_labels`.

## BarChart.get_bar_labels

`BarChart.get_bar_labels(color=None, font_size=24, buff=0.25, label_constructor=Tex) -> VGroup`

प्रत्येक बार के शीर्ष पर एक मान लेबल जोड़ता है (धनात्मक बार्स के लिए ऊपर, ऋणात्मक के लिए नीचे)। यह **केवल लौटाता है; स्वचालित रूप से नहीं जोड़ता** — आपको स्वयं `self.add(...)` कॉल करना होगा। यह `chart.bar_labels` में भी वापस नहीं लिखता (वह विशेषता निर्माण के समय `None` होती है); लौटाए गए मान को किसी वेरिएबल में सहेजें।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `color` | `ParsableManimColor \| None` | `None` (बार के फ़िल रंग का अनुसरण करता है) | लेबल का रंग |
| `font_size` | `float` | `24` | फ़ॉन्ट आकार |
| `buff` | `float` | `0.25` | बार से दूरी |
| `label_constructor` | `type[MathTex]` | `Tex` | टेक्स्ट क्लास (गणितीय फ़ॉन्ट के लिए `MathTex` पास करें) |

## BarChart.change_bar_values

`BarChart.change_bar_values(values, update_colors=True) -> None`

**बार की ऊँचाइयों को उसी स्थान पर अपडेट करता है** (चार्ट को फिर से बनाए बिना); यह "मान वृद्धि" एनिमेशन (`Transform` / `always_redraw`) के लिए मुख्य विधि है। नए `values` का लंबाई पुराने के समान होना आवश्यक नहीं है (अतिरिक्त प्रविष्टियाँ अनदेखी की जाती हैं); जिस बार की पुरानी ऊँचाई 0 थी वह फिर से बनाया जाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `values` | `Iterable[float]` | आवश्यक | बार के नए मान |
| `update_colors` | `bool` | `True` | क्या `bar_colors` ग्रेडिएंट को फिर से लागू करना है |

## उदाहरण 1: निर्माण + `get_bar_labels`

निर्माण बार्स को व्यवस्थित करता है, y अक्ष पर संख्याएँ और x अक्ष पर `bar_names` लेबल स्वचालित रूप से जोड़ता है; `get_bar_labels` अतिरिक्त रूप से बार के शीर्ष पर मान लेबल **लौटाता** है। उदाहरण में `values` में ऋणात्मक संख्याएँ हैं ताकि ऋणात्मक बार्स स्वचालित रूप से नीचे की ओर इंगित हों, और `y_range` केवल 2-ट्यूपल के रूप में दिया गया है ताकि चरण स्वचालित रूप से भर दिया जाए।

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("08-BarChart", font_size=34, color=YELLOW).to_edge(UP)   #पेज शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखकर दिखाएँ

        chart = BarChart(values=[-4, 6, -2, 3],   #पैरामीटर "values": ऋणात्मक हो सकता है; ऋणात्मक बार्स स्वचालित रूप से नीचे इंगित होते हैं
                         bar_names=["one", "two", "three", "four"],   #पैरामीटर "bar_names": x-अक्ष लेबल
                         y_range=[-7, 9, 2],   #पैरामीटर "y_range": 2-ट्यूपल चरण स्वचालित रूप से भर देता है
                         y_length=5.5, x_length=10,   #दोनों अक्षों की स्क्रीन पर लंबाई
                         x_axis_config={"font_size": 24})   #Axes को अग्रेषित: x-अक्ष टिक फ़ॉन्ट आकार
        labels = chart.get_bar_labels(color=WHITE, font_size=24)   #"get_bar_labels": बार के शीर्ष पर मान लेबल (केवल लौटाता है; स्वयं जोड़ें)
        win.play(FadeIn(chart), run_time=1.5)   #पूरा निर्देशांक तंत्र और बार्स फ़ेड इन होते हैं
        win.play(FadeIn(labels), run_time=0.9)   #मान लेबल फ़ेड इन होते हैं
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है:

- `BarChart` `Axes` से विरासत में मिलता है; निर्माण के समय यह `values` को `Rectangle`s की एक पंक्ति (`chart.bars`) में बदल देता है, ऋणात्मक बार्स नीचे की ओर खींचे जाते हैं; y-अक्ष के टिक नंबर और x-अक्ष के `bar_names` लेबल साथ में उत्पन्न होते हैं (`label_constructor` का डिफ़ॉल्ट `Tex` है)।
- `get_bar_labels()` फिर प्रत्येक बार के शीर्ष पर (ऋणात्मक बार्स के लिए नीचे) मान लेबल का एक `VGroup` उत्पन्न करता है — यह **केवल लौटाता है और स्वचालित रूप से स्क्रीन पर कुछ नहीं रखता**; उदाहरण स्पष्ट रूप से `FadeIn(labels)` करता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-basic.mp4" controls width="560"></video>

> नोट:
>
> - `bar_names` **`values` से लंबा** होने पर **इंडेक्स सीमा से बाहर चला जाएगा** (छोटा होना ठीक है)।
> - `get_bar_labels` का वापसी मान `chart.bar_labels` में वापस नहीं लिखा जाता (वह विशेषता निर्माण के समय `None` होती है); स्क्रीन पर रखने से पहले उसे स्वयं किसी वेरिएबल में सहेजें।

## उदाहरण 2: `change_bar_values` बार की ऊँचाइयों को उसी स्थान पर बदलता है

`change_bar_values(values)` चार्ट को फिर से बनाए बिना **बार की ऊँचाइयों को उसी स्थान पर बदलता है**; इसे `.animate` के माध्यम से चलाने पर सहज वृद्धि / संकोचन मिलता है। उदाहरण `[3, 4, 2]` से `[7, 5, 3]` और फिर `[1, 2, 9]` तक जाता है।

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeValuesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("08-change_bar_values", font_size=34, color=YELLOW).to_edge(UP)   #पेज शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखकर दिखाएँ

        chart = BarChart(values=[3, 4, 2],   #प्रारंभिक बार ऊँचाइयाँ
                         bar_names=["A", "B", "C"],
                         y_range=[0, 10, 2],
                         y_length=5, x_length=9,
                         x_axis_config={"font_size": 24})
        lab = Text("chart.animate.change_bar_values(...)", font_size=24,
                   color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   #कैप्शन को शीर्षक के नीचे रखें
        win.play(FadeIn(chart), FadeIn(lab), run_time=1.5)   #निर्देशांक तंत्र और कैप्शन साथ में प्रकट होते हैं
        win.play(chart.animate.change_bar_values([7, 5, 3]),   #"change_bar_values": बार की ऊँचाइयाँ उसी स्थान पर बदलें
                 run_time=1.7)   #.animate के माध्यम से सहज संक्रमण
        win.play(chart.animate.change_bar_values([1, 2, 9]),
                 run_time=1.7)   #उन्हें फिर से बदलें
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: `change_bar_values` स्वयं एक सिंक्रोनस विधि है, इसलिए इसे सीधे कॉल करने पर केवल अगले फ़्रेम में तुरंत बदल जाता है। उदाहरण इसे `chart.animate.change_bar_values(...)` के साथ एक एनिमेशन के रूप में लपेटता है, ताकि बार की ऊँचाइयाँ और रंग 1 सेकंड में लगातार इंटरपोलेट हों।

यह "मान वृद्धि" एनिमेशन की मुख्य तकनीक है; `always_redraw` / `ValueTracker` के साथ मिलाकर यह फ़्रेम-दर-फ़्रेम अनुसरण कर सकता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-changevalues.mp4" controls width="560"></video>

> नोट:
>
> - नए `values` की लंबाई पुराने के समान होना **आवश्यक नहीं** है (अतिरिक्त प्रविष्टियाँ अनदेखी की जाती हैं; जिस बार की पुरानी ऊँचाई 0 थी वह फिर से बनाया जाता है)।
> - `update_colors=True` (डिफ़ॉल्ट) `bar_colors` ग्रेडिएंट को फिर से लागू करता है।

इन्हें भी देखें: [द्वि-आयामी निर्देशांक तंत्र](02-द्वि-आयामी-निर्देशांक-तंत्र-Axes.md) · [निर्देशांक रूपांतरण](03-निर्देशांक-रूपांतरण-c2p-p2c-add_coordinates.md) · [क्षेत्रफल और रीमैन आयत](06-क्षेत्रफल-और-Riemann-आयत.md)
