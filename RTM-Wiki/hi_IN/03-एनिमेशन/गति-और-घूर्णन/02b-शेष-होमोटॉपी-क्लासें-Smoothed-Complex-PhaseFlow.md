# शेष होमोटॉपी क्लासें: Smoothed / Complex / PhaseFlow

मैनुअल के "7.3 Homotopy" में `Homotopy` के अलावा तीन क्लासें हैं: एक स्मूद किया गया बिंदुवार रीमैप, एक कॉम्प्लेक्स-फ़ंक्शन ड्राइव, और एक सदिश क्षेत्र जो विस्थापन संचित करता है।

तीनों क्लासें रेंडर करने योग्य सत्यापित हैं (सिग्नेचर मैनुअल से लिए गए हैं, स्रोत `animation/movement.py`), और तीनों उदाहरणों की अपनी-अपनी क्लिप है। साधारण कमांड-लाइन रेंडरिंग के अंतर्गत `SmoothedVectorizedHomotopy` को अपस्ट्रीम-बग के लिए एक वर्कअराउंड चाहिए (उदाहरण और नोट देखें)।

## पैरामीटर

### SmoothedVectorizedHomotopy

```python
SmoothedVectorizedHomotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

`SmoothedVectorizedHomotopy(Homotopy)` को इनहेरिट करता है (**इसका अपना `__init__` नहीं है**, सिग्नेचर पूरी तरह `Homotopy` से विरासत में मिलता है), `animation/movement.py` से (कोई डॉकस्ट्रिंग नहीं; स्रोत से व्यवस्थित)। `Homotopy` की तरह उपयोग होता है, लेकिन यह वक्र को स्मूद रखने के लिए हर फ़्रेम में परिणाम पर `make_smooth()` कॉल करता है (केवल `VMobject` के लिए मान्य, अन्यथा एक `assert` विफल होता है)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | पुराने निर्देशांक और समय इनपुट लेता है, नए निर्देशांक आउटपुट करता है (`Homotopy` जैसा)। **स्वीकार करता है** कोई भी चार-आर्गुमेंट वाला फ़ंक्शन |
| `mobject` | `Mobject` | — | जिस वस्तु को विकृत किया जा रहा है, **उसे `VMobject` होना चाहिए** (एक सदिश वस्तु) |
| `run_time` | `float` | `3` | अवधि (सेकंड) |
| `apply_function_kwargs` | `dict \| None` | `None` | `Mobject.apply_function` को आगे भेजे जाने वाले पैरामीटर। ठीक किया गया (2026-10-16, परीक्षण `tests/test_gap_transform_motion.py`): असली कारण अपस्ट्रीम `VMobject.apply_function` था जो `about_point` / `about_edge` घोषित करता है पर उन्हें पेरेंट क्लास तक नहीं भेजता (0.19-0.21 में पूरे समय सत्य), और RTM इसे एम्बेडेड कॉपी में एक-पंक्ति परिवर्तन तथा एक इडेम्पोटेंट रनटाइम पैच के ज़रिए ठीक करता है (जो पहले से आयातित बाहरी manim के लिए भी प्रभावी होता है) |
| `**kwargs` | `Any` | — | `Animation` के सामान्य पैरामीटर (`rate_func`…) |

> **रिटर्न**: `Animation` (इसे चलाने के लिए `play` को सौंपें)।

#### उदाहरण: एक वृत्त जो स्मूद रूप से दबाया और फिर खींचा जाता है

एक नीला वृत्त `squash(x, y, z, t)` द्वारा बिंदु-दर-बिंदु मैप होता है: जैसे-जैसे `t` बढ़ता है यह x के अनुदिश खिंचता है और y के अनुदिश दबता है, और इसकी रूपरेखा पूरे समय स्मूद बनी रहती है।

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SmoothedHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("02b-SmoothedVectorizedHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l1 = Text("SmoothedVectorizedHomotopy(squash, c, run_time=2.9,", font_size=30, color=GREY_B)
        l2 = Text("                            rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        c = Circle(radius=1.0, color=BLUE).set_fill(BLUE, 0.4).shift(DOWN * 1.5)   # नीला वृत्त
        win.play(FadeIn(sig, shift=DOWN), FadeIn(c), run_time=0.9)   # लेबल और वृत्त को फ़ेड-इन करें

        def squash(x, y, z, t):   # पैरामीटर "homotopy": x को खींचें, y को दबाएँ
            return (x * (1.0 + 0.9 * t), y * (1.0 - 0.45 * t), z)
        note = Text("resampled every frame: edges slide along the curve -- inherent to the Smoothed class",
                    font_size=22, color=GREY_B).to_edge(DOWN)   #say it up front so it does not look like a bug
        self.add(note)
        win.play(SmoothedVectorizedHomotopy(squash, c, run_time=2.9, rate_func=linear))
        win.play(Wait(1.6))   #hold to view the result

        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `squash(x, y, z, t)` हर बिंदु को `(x*(1+0.9t), y*(1-0.45t))` पर मैप करता है — 1.8 सेकंड में नीला वृत्त बगल की ओर 1.9 गुना खिंचता है जबकि इसकी ऊँचाई आधी हो जाती है।

`SmoothedVectorizedHomotopy` हर फ़्रेम में परिणाम पर `make_smooth()` कॉल करता है, इसलिए खिंचते समय रूपरेखा एक स्मूद वक्र बनी रहती है और कभी कोने नहीं बनते।

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-smoothed.mp4" controls width="560"></video>

> नोट: अपस्ट्रीम manim 0.21 का `SmoothedVectorizedHomotopy.interpolate_submobject` `VMobject` का उपयोग बिना उसे आयात किए करता है, इसलिए साधारण manim के अंतर्गत पहला इंटरपोलेशन `NameError` उठाता है; `movement.VMobject = VMobject` जोड़ने से यह ठीक हो जाता है (RTM का `compat.py` यह फ़िक्स पहले से प्रदान करता है, और उदाहरण ठीक से रेंडर होता है)।

### ComplexHomotopy

```python
ComplexHomotopy(complex_homotopy, mobject, **kwargs)
```

`ComplexHomotopy(Homotopy)` को इनहेरिट करता है, `animation/movement.py` से। यह विरूपण को एक कॉम्प्लेक्स फ़ंक्शन `C × [0,1] -> C` से वर्णित करता है: आंतरिक रूप से यह `(x, y)` को कॉम्प्लेक्स संख्या `z` के रूप में लेता है, `complex_homotopy(complex(x, y), t)` की गणना करता है और फिर वास्तविक और काल्पनिक भाग लेता है (`z` निर्देशांक अपरिवर्तित रहता है)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `complex_homotopy` | `Callable[[complex, float], complex]` | — | एक कॉम्प्लेक्स संख्या और समय इनपुट लेता है, नई कॉम्प्लेक्स संख्या आउटपुट करता है। **स्वीकार करता है** जैसे `lambda z, t: z * np.exp(1j * t * PI / 2)` (कॉम्प्लेक्स तल में एक घूर्णन) |
| `mobject` | `Mobject` | — | जिस वस्तु को विकृत किया जा रहा है |
| `**kwargs` | `Any` | — | `Homotopy` के `run_time=3`, `apply_function_kwargs`, और `Animation` के सामान्य पैरामीटर |

> **रिटर्न**: `Animation` (इसे चलाने के लिए `play` को सौंपें)।

#### उदाहरण: e^(i*t*PI/2) से गुणा करने पर यह कॉम्प्लेक्स तल में उसी स्थान पर 90° घूम जाता है

लाल वर्ग के हर बिंदु को एक कॉम्प्लेक्स संख्या माना जाता है; घूर्णन गुणक से गुणा करने के बाद यह उसी स्थान पर 90° घूम जाता है।

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("02b-ComplexHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l1 = Text("ComplexHomotopy(lambda z, t: z*e^(i*t*PI/2), sq,", font_size=30, color=GREY_B)
        l2 = Text("                run_time=2.9)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        sq = Square(side_length=1.6, color=RED).set_fill(RED, 0.4).shift(DOWN * 1.5)   # लाल वर्ग
        win.play(FadeIn(sig, shift=DOWN), FadeIn(sq), run_time=0.9)   # लेबल और वर्ग को फ़ेड-इन करें
        win.play(ComplexHomotopy(lambda z, t: z * np.exp(1j * t * np.pi / 2), sq,   # पैरामीटर "complex_homotopy" (कॉम्प्लेक्स तल में घूर्णन)
                                 run_time=2.9))
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `lambda z, t: z * np.exp(1j * t * np.pi / 2)` का अर्थ है "एक कॉम्प्लेक्स संख्या को ऐसी संख्या से गुणा करना जिसका मापांक 1 है और जिसका कोण `t` के साथ 0 से PI/2 तक बढ़ता है", जो ज्यामितीय रूप से हर बिंदु को मूल बिंदु के चारों ओर 90° वामावर्त घुमाने के बराबर है।

1.8 सेकंड में लाल वर्ग उसी स्थान पर अपना 90° घूर्णन पूरा कर लेता है, और `z` निर्देशांक (पेज के लंबवत) अप्रभावित रहता है।

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-complex.mp4" controls width="560"></video>

### PhaseFlow

```python
PhaseFlow(function, mobject, virtual_time=1, suspend_mobject_updating=False,
          rate_func=linear, **kwargs)
```

`PhaseFlow(Animation)` को इनहेरिट करता है, `animation/movement.py` से (कोई डॉकस्ट्रिंग नहीं; स्रोत से व्यवस्थित)। यह सदिश क्षेत्र `function(point) -> velocity` के अनुदिश **फ़्रेम-दर-फ़्रेम विस्थापन संचित करता है** (प्रति-फ़्रेम विस्थापन `Δ = virtual_time * (rate_func(a2) - rate_func(a1)) * function(p)`), जिससे आकृति फ़ेज़ फ़्लो के अनुदिश चलती है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | सदिश क्षेत्र: एक बिंदु इनपुट लेता है, वेग आउटपुट करता है। **स्वीकार करता है** जैसे `lambda p: np.array([-p[1], p[0], 0])` (मूल बिंदु के चारों ओर घूमता एक क्षेत्र) |
| `mobject` | `Mobject` | — | जिस वस्तु को धकेला जा रहा है |
| `virtual_time` | `float` | `1` | विस्थापन गुणक |
| `suspend_mobject_updating` | `bool` | `False` | updater को निलंबित करना है या नहीं (बिना updater वाले दृश्य में `True`/`False` एक जैसे दिखते हैं) |
| `rate_func` | `Callable` | `linear` | प्रगति फ़ंक्शन |
| `**kwargs` | `Any` | — | `Animation` के सामान्य पैरामीटर |

> **रिटर्न**: `Animation` (इसे चलाने के लिए `play` को सौंपें)।

#### उदाहरण: सदिश क्षेत्र द्वारा धकेला गया एक बिंदु जो केंद्र के चारों ओर चाप बनाता है

एक धूसर बिंदु घूमते सदिश क्षेत्र द्वारा धकेला जाता है और नीचे बाईं ओर के एक केंद्र बिंदु के चारों ओर चाप बनाता है।

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class PhaseFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("02b-PhaseFlow", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l1 = Text("PhaseFlow(lambda p: [-p[1]-1.3, p[0], 0], dot,", font_size=30, color=GREY_B)
        l2 = Text("          virtual_time=1.2, run_time=3.2, rate_func=linear)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        dot = Dot(radius=0.13, color=GREY_B).shift(LEFT * 1.9 + DOWN * 1.3)   # सदिश क्षेत्र द्वारा धकेला गया बिंदु
        center = Dot(radius=0.06, color=GREY_B).shift(DOWN * 1.3)   # सदिश क्षेत्र के घूर्णन का केंद्र
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(dot, center)), run_time=0.9)   # लेबल और बिंदुओं को फ़ेड-इन करें
        win.play(PhaseFlow(lambda p: np.array([-p[1] - 1.3, p[0], 0.0]), dot,   # पैरामीटर "function" (सदिश क्षेत्र)
                           virtual_time=1.2, run_time=3.2, rate_func=linear))   # पैरामीटर "virtual_time / run_time / rate_func"
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: सदिश क्षेत्र `lambda p: [-p[1]-1.3, p[0], 0]` "बिंदु `(-1.3, 0)` के चारों ओर वामावर्त घूर्णन" वाला क्षेत्र है — `PhaseFlow` हर फ़्रेम में वर्तमान वेग पर एक छोटा कदम इंटीग्रेट करता है, और धूसर बिंदु नीचे के धूसर बिंदु केंद्र के चारों ओर चाप बनाते हुए धकेला जाता है।

`virtual_time=1.2` कदम गुणक है (बड़ा मान तेज़ चलता है), और `rate_func=linear` पूरे रन को स्थिर दर पर रखता है।

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-phaseflow.mp4" controls width="560"></video>

प्रदर्शित नहीं:

- `SmoothedVectorizedHomotopy` का `apply_function_kwargs` — ठीक किया गया और उपयोग योग्य (2026-10-16, परीक्षण `tests/test_gap_transform_motion.py`); डिफ़ॉल्ट `None` के साथ चित्र पुराने संस्करण जैसा ही रहता है, इसलिए इस पेज पर इसके लिए अलग क्लिप नहीं है।
- `PhaseFlow` का `suspend_mobject_updating` — कोई वीडियो नहीं: बिना updater वाले दृश्य में `True`/`False` भेजने पर बिल्कुल एक जैसा दिखता है (`PhaseFlow` में `apply_function_kwargs` पैरामीटर बिल्कुल नहीं है, इसकी `**kwargs` पंक्ति देखें)।

---

इन्हें भी देखें: [Along Path and Homotopy](02-पथ-के-अनुदिश-गति-और-होमोटॉपी-MoveAlongPath-Homotopy.md) · [Rotation animations](01-रोटेशन-एनिमेशन-Rotate-और-Rotating.md)
