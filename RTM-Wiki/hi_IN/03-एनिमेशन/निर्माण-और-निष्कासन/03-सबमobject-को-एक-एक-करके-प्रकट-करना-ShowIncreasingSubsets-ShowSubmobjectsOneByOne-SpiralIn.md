# सबमobject को एक-एक करके प्रकट करना: ShowIncreasingSubsets / ShowSubmobjectsOneByOne / SpiralIn

यह अनुभाग "सबमobject को एक-एक करके प्रकट करना" के अंतर्गत रखी गई तीन क्लासों को समेटता है; ये सभी किसी कंटेनर के प्रत्येक सबमobject पर काम करती हैं:

- `ShowIncreasingSubsets`: एक के बाद एक पॉप आउट होते हैं, और पिछले वाले बने रहते हैं।
- `ShowSubmobjectsOneByOne`: एक समय में केवल एक ही दिखाता है।
- `SpiralIn`: सर्पिल प्रक्षेपपथ के साथ उड़कर अंदर आते हैं।

## पैरामीटर

### `ShowIncreasingSubsets`

```python
ShowIncreasingSubsets(group, suspend_mobject_updating=False, int_func=np.floor,
                      reverse_rate_function=False, **kwargs)
```

`ShowIncreasingSubsets(Animation)` से विरासत लेता है। यह सबमobject को **एक के बाद एक ताल पर प्रकट करता है, और जो पहले प्रकट हो चुके हैं वे स्क्रीन पर बने रहते हैं** (अपारदर्शिता 0 से 1 पर उछलती है, इसलिए वे फ़ेड इन होने के बजाय "पॉप आउट" होते हैं)।

**नोट**: निर्माण के समय यह तुरंत सभी सबमobject को `set_opacity(0)` पर सेट कर देता है, इसलिए या तो पहले `self.add(group)` करें और फिर इसे बनाएँ, या सुनिश्चित करें कि यह केवल `play` के समय ही दृश्य में प्रवेश करे।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `group` | `Mobject` | —(आवश्यक) | एक-एक करके प्रकट होने वाला कंटेनर (`VGroup`, आदि) |
| `suspend_mobject_updating` | `bool` | `False` | **बदलना अनुशंसित नहीं**: डिफ़ॉल्ट रूप से updater निलंबित नहीं होता (अपारदर्शिता बाहरी रूप से नियंत्रित होती है) |
| `int_func` | `Callable` | `np.floor` | वह फ़ंक्शन जो सतत प्रगति को "प्रकट हुई संख्या" में गोल करता है। **स्वीकार करता है** `np.floor`/`np.ceil`/कस्टम callable |
| `reverse_rate_function` | `bool` | `False` | `True` उल्टे क्रम में एकत्र करता है (सभी प्रकट से लेकर एक-एक करके गायब होने तक) |
| शेष | — | — | `Animation` के सामान्य पैरामीटर (इस क्लास में `lag_ratio` को `int_func` से बदला जाता है) |

> **रिटर्न**: एक `ShowIncreasingSubsets` इंस्टेंस।

#### उदाहरण: चार आकृतियाँ ताल पर पॉप आउट होती हैं, पिछली बनी रहती हैं

चार आकृतियों की एक पंक्ति पहले `self.add` से दृश्य में जोड़ी जाती है, फिर पाँचों पैरामीटर एक-एक करके नामित किए जाते हैं — `int_func=np.floor` प्रगति को "प्रकट हुई संख्या" में गोल करता है, और आकृतियाँ एक के बाद एक पॉप आउट होती हैं और सभी स्क्रीन पर बनी रहती हैं।

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IncreasingSubsetsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("03-ShowIncreasingSubsets", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ

        l1 = Text("ShowIncreasingSubsets(group, suspend_mobject_updating=False,",
                  font_size=30, color=GREY_B)
        l2 = Text("    int_func=np.floor, reverse_rate_function=False)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # दो पंक्ति का सिग्नेचर लेबल
        g1 = VGroup(Circle(radius=0.35, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.6),
                    Circle(radius=0.35, color=RED),
                    ).arrange(RIGHT, buff=0.7).next_to(lab1, DOWN, buff=0.6)   # एक-एक करके प्रकट होने वाली चार आकृतियाँ
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        self.add(g1)   # निर्माण के समय सबमobject set_opacity(0) होते हैं, इसलिए पहले दृश्य में जोड़ें
        win.play(
            ShowIncreasingSubsets(                  # पैरामीटर "group"
                g1,
                suspend_mobject_updating=False,     # पैरामीटर "suspend_mobject_updating"
                int_func=np.floor,                  # पैरामीटर "int_func": प्रकट संख्या को गोल करें
                reverse_rate_function=False,        # पैरामीटर "reverse_rate_function"
                run_time=3.2,                       # पैरामीटर "run_time"
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: चार आकृतियाँ एक पंक्ति में व्यवस्थित होती हैं, `self.add(g1)` उन्हें पहले दृश्य में डालता है (`ShowIncreasingSubsets` बनाने पर सबमobject पहले ही `set_opacity(0)` पर सेट हो चुके होते हैं), फिर `ShowIncreasingSubsets(g1, suspend_mobject_updating=False, int_func=np.floor, reverse_rate_function=False, run_time=2.0)` ताल पर चलता है। `int_func=np.floor` सतत प्रगति को "प्रकट हुई संख्या" में गोल करता है; आकृतियाँ एक के बाद एक पॉप आउट होती हैं और जो पहले पॉप आउट हो चुकी थीं वे सभी स्क्रीन पर बनी रहती हैं।

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-increasing_subsets.mp4" controls width="560"></video>

> नोट: `ShowIncreasingSubsets` निर्माण के समय सभी सबमobject को `set_opacity(0)` पर सेट कर देता है — उदाहरण में `self.add(g1)` पंक्ति इसलिए है कि "पहले दृश्य में जोड़ें, फिर एनिमेशन चलाएँ"; उस पंक्ति को छोड़ दें तो स्क्रीन पर आते समय वस्तुएँ अदृश्य रहेंगी।

### `ShowSubmobjectsOneByOne`

```python
ShowSubmobjectsOneByOne(group, int_func=np.ceil, **kwargs)
```

`ShowSubmobjectsOneByOne(ShowIncreasingSubsets) ← Animation` से विरासत लेता है। यह `ShowIncreasingSubsets` का उल्टा है — **एक समय में केवल एक** सबमobject दिखाता है और पिछले वालों को स्वतः छिपा देता है ("बारी-बारी से चमकना")। निर्माण के समय यह पास किए गए iterable को `Group` में लपेट देता है। यह क्लास RTM की export सूची में नहीं है; यह `real_time_manim` से आयातित साथ में बंडल ManimCE के साथ आता है और इसे चलता हुआ मापा गया है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `group` | `Iterable[Mobject]` | —(आवश्यक) | सबमobject का iterable कंटेनर (आंतरिक रूप से `Group` में बदला जाता है) |
| `int_func` | `Callable` | `np.ceil` | प्रगति-गोलन फ़ंक्शन। **स्वीकार करता है** ऊपर जैसा ही |
| शेष | — | — | `ShowIncreasingSubsets` के `suspend_mobject_updating=False`, `reverse_rate_function=False` तथा `Animation` के सामान्य पैरामीटर विरासत में मिलते हैं |

> **रिटर्न**: एक `ShowSubmobjectsOneByOne` इंस्टेंस।

#### उदाहरण: एक समय में केवल एक जलता है, चार आकृतियाँ बारी-बारी चमकती हैं

आकृतियों का वही समूह `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)` पर बदल दिया जाता है — `int_func=np.ceil` पिछले वाले के ठीक उल्टा है; एक समय में केवल एक जलता है और पिछले वाले स्वतः छिप जाते हैं। फिर भी पहले `self.add` से जोड़ें, फिर चलाएँ।

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class OneByOneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("03-ShowSubmobjectsOneByOne", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ

        l3 = Text("ShowSubmobjectsOneByOne(group, int_func=np.ceil, run_time=3.2)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        g2 = VGroup(Circle(radius=0.35, color=YELLOW),
                    Square(side_length=0.9, color=RED),
                    Triangle(color=BLUE).scale(0.6),
                    Circle(radius=0.35, color=GREEN),
                    ).arrange(RIGHT, buff=0.7).next_to(l3, DOWN, buff=0.6)   # बारी-बारी चमकने वाली चार आकृतियाँ
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        self.add(g2)   # निर्माण के समय 0 पर सेट होता है, इसलिए पहले दृश्य में जोड़ें
        win.play(
            ShowSubmobjectsOneByOne(                # पैरामीटर "group"
                g2,
                int_func=np.ceil,                   # पैरामीटर "int_func": गोलन फ़ंक्शन
                run_time=3.2,                       # पैरामीटर "run_time"
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: आकृतियों का वही समूह `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)` पर बदल दिया जाता है। `int_func=np.ceil` प्रगति को "अभी कौन जलना चाहिए" में गोल करता है; एक समय में केवल एक सबमobject जलता है और पिछले वाले स्वतः छिप जाते हैं, इसलिए चार आकृतियाँ बारी-बारी चमकती हैं। यह `ShowIncreasingSubsets` से विरासत लेता है और निर्माण के समय सबमobject को 0 पर सेट करता है, इसलिए पहले `self.add(g2)` भी आवश्यक है।

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-one_by_one.mp4" controls width="560"></video>

> नोट: `ShowSubmobjectsOneByOne` RTM की export सूची में नहीं है; इसे `real_time_manim` से आयात करें (कोड ब्लॉक देखें), और इसे चलता हुआ मापा गया है; `int_func` को किसी अन्य callable पर बदलें तो गोलन नियम भी उसी के साथ बदल जाता है।

### `SpiralIn`

```python
SpiralIn(shapes, scale_factor=8, fade_in_fraction=0.3, **kwargs)
```

`SpiralIn(Animation)` से विरासत लेता है। `shapes` का **प्रत्येक सबमobject** "पूरे समूह के केंद्र के सापेक्ष `scale_factor` गुना बढ़ी हुई स्थिति" से **सर्पिल प्रक्षेपपथ** के साथ उड़कर अपनी जगह पहुँचता है, और प्रगति के पहले `fade_in_fraction` भाग में फ़ेड इन होता है; आकृतियों के समूह के लिए एक आकर्षक प्रवेश के रूप में अच्छा है।

**सावधानी**: कंस्ट्रक्टर **सबमobject को तुरंत हिला देता है** (उन्हें सर्पिल के प्रारंभ पर ले जाता है), इसलिए पहले से `self.add(shapes)` न करें। इस पृष्ठ का डेमो `real_time_manim` के शीर्ष स्तर से आयात करता है, इसलिए यह play समय पर एक introducer के रूप में दृश्य में प्रवेश करता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `shapes` | `Mobject` | —(आवश्यक) | एनिमेट किया जाने वाला कंटेनर; **प्रत्येक सबमobject अलग-अलग उड़कर आता है** |
| `scale_factor` | `float` | `8` | पूरे समूह के केंद्र के सापेक्ष प्रारंभ स्थिति कितने गुना बाहर फैलाई जाती है। **स्वीकार करता है** कोई भी धनात्मक संख्या (बड़ा = अधिक दूर से उड़कर आना) |
| `fade_in_fraction` | `float` | `0.3` | प्रगति का कितना भाग फ़ेड इन पर खर्च होता है। **स्वीकार करता है** `0`~`1` |
| `introducer` | `bool` | `False` | RTM का अपना संस्करण इसे **स्वीकार करता है** (यह `Animation` के डिफ़ॉल्ट `False` से जाता है; स्पष्ट रूप से `True` पास करने पर प्रभावी होता है) |
| शेष | — | — | `Animation` के सामान्य पैरामीटर |

> **रिटर्न**: एक `SpiralIn` इंस्टेंस।

#### उदाहरण: चार आकृतियाँ सर्पिल प्रक्षेपपथ के साथ उड़कर आती हैं

`samples` में `scale_factor=6` गैर-डिफ़ॉल्ट है (डिफ़ॉल्ट 8), और `fade_in_fraction=0.3` पहले 30% में फ़ेड इन करता है; यह खंड पहले से `self.add` **नहीं** करता।

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpiralInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("03-SpiralIn", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ

        l5 = Text("SpiralIn(shapes, scale_factor=6, fade_in_fraction=0.3,",
                  font_size=30, color=GREY_B)
        l6 = Text("        run_time=2.9)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # दो पंक्ति का सिग्नेचर लेबल
        g3 = VGroup(Circle(radius=0.4, color=GREEN),
                    Square(side_length=1.0, color=BLUE),
                    Triangle(color=RED).scale(0.7),
                    Circle(radius=0.4, color=ORANGE),
                    ).arrange(RIGHT, buff=0.7).next_to(lab3, DOWN, buff=0.6)   # सर्पिल के साथ उड़कर आने वाली चार आकृतियाँ
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        # पहले से न जोड़ें: SpiralIn निर्माण के समय सबमobject को सर्पिल प्रारंभ पर ले जाता है और introducer के रूप में दृश्य में प्रवेश करता है
        win.play(
            SpiralIn(g3,                            # पैरामीटर "shapes"
                     scale_factor=6,                # पैरामीटर "scale_factor": गैर-डिफ़ॉल्ट 8
                     fade_in_fraction=0.3,          # पैरामीटर "fade_in_fraction"
                     run_time=2.9),                 # पैरामीटर "run_time"
            run_time=2.9,
        )
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `SpiralIn(g3, scale_factor=6, fade_in_fraction=0.3, run_time=1.8)` चारों आकृतियों को "पूरे समूह के केंद्र के सापेक्ष 6 गुना बढ़ी हुई स्थिति" से सर्पिल प्रक्षेपपथ के साथ उड़कर अपनी जगह पहुँचाता है, और प्रगति के पहले 30% में फ़ेड इन कराता है। ध्यान दें कि यह खंड पहले से `self.add` नहीं करता — `SpiralIn` निर्माण के समय सबमobject को सर्पिल प्रारंभ पर ले जाता है, जिससे यह play समय पर introducer के रूप में दृश्य में प्रवेश करता है।

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-spiral_in.mp4" controls width="560"></video>

> नोट: `SpiralIn` पहले दो के उल्टा है — पहले से `self.add` **न** करें (निर्माण के समय यह सबमobject को सर्पिल प्रारंभ पर ले जाता है; जल्दी जोड़ने से वह प्रारंभ स्थिति सीधे स्क्रीन पर आ जाएगी)।

प्रदर्शित नहीं किया जा सकता:

- `introducer`: RTM का अपना `SpiralIn` इसे **स्वीकार करता है**; `ShowIncreasingSubsets` में ऐसा कोई पैरामीटर नहीं है, और दोनों संस्करण इस पर सहमत हैं।
- mobject प्रकार जाँच: RTM का अपना संस्करण कोई प्रकार जाँच नहीं करता।

---

इन्हें भी देखें: [Create और ड्राइंग परिवार](01-Create-और-ड्राइंग-परिवार-Create-Write-DrawBorderThenFill-ShowPartial.md) · [उल्टा निष्कासन](02-रिवर्स-रिमूवल-Uncreate-Unwrite-Add.md) · [लाइफ़साइकल और सामान्य पैरामीटर](../सामान्य/01-एनिमेशन-जीवनचक्र-और-सामान्य-कंस्ट्रक्टर-पैरामीटर.md)
