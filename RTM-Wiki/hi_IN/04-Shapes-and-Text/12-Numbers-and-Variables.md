# संख्याएँ और वेरिएबल

संख्यात्मक डिस्प्ले, काउंटर, और "वेरिएबल = मान" समीकरण टाइपसेटिंग सभी `mobject/text/numbers.py` में हैं। इन्हें अक्सर एक `ValueTracker` (एक एनिमेटेबल संख्या, जिसे मैनुअल के अपने अनुभाग में कवर किया गया है) के साथ `set_value()` अपडेट द्वारा संचालित किया जाता है।

चार क्लास, प्रत्येक का एक उदाहरण; प्रत्येक उदाहरण उस क्लास के प्रत्येक **भरने योग्य पैरामीटर** को एक बार बदलता है।

> **`Integer` और `DecimalNumber` समान पैरामीटर हैं जिनके दो अलग-अलग डिफ़ॉल्ट हैं**: `Integer` बस `num_decimal_places=0` वाला शॉर्टकट संस्करण है, और बाकी सभी पैरामीटर साझा हैं।
> `show_ellipsis=True` तब `...` जोड़ता है जब "संख्या राउंडिंग से काटी जाती है" (जैसे `3.14159` में 2 दशमलव स्थान → `3.14...`)।
>
> **RTM-विशिष्ट: `TextDecimalNumber`** (`real_time_manim/animations/text.py`, `class TextDecimalNumber(Text)`) — `Text` से रेंडर होने वाली समतुल्य डिस्प्ले क्लास, जिसे **LaTeX की आवश्यकता नहीं होती**, उन दृश्यों के लिए जो TeX पर निर्भर नहीं हैं।
> यह `DecimalNumber` का **प्रतिस्थापन नहीं** है: इसमें `unit`/`edge_to_fix` और अन्य पैरामीटर नहीं हैं, और इसके कंस्ट्रक्टर पैरामीटर केवल `number`/`font_size`/`font`/`num_decimal_places` हैं।
> ManimCE 0.21 में यह क्लास **मौजूद नहीं है**; इसे केवल RTM प्रदान करता है।

## पैरामीटर

### `DecimalNumber`

```python
def __init__(self, number: float = 0, num_decimal_places: int = 2, mob_class: type[SingleStringMathTex] = MathTex, include_sign: bool = False, group_with_commas: bool = True, digit_buff_per_font_unit: float = 0.001, show_ellipsis: bool = False, unit: str | None = None, unit_buff_per_font_unit: float = 0, include_background_rectangle: bool = False, edge_to_fix: Vector3DLike = LEFT, font_size: float = 48, stroke_width: float = 0, fill_opacity: float = 1.0, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `number` | `int \| float` | `0` | प्रारंभिक मान (उदाहरण में `3.14159` / `1234567.89` / `-42` का उपयोग किया गया है) |
| `num_decimal_places` | `int` | `2` | दशमलव स्थान; उदाहरण 2 / 5 / 0 आज़माता है |
| `mob_class` | `class` | `MathTex` | वह क्लास जो संख्या को रेंडर करती है; उदाहरण इसे `Text` पर बदलता है (LaTeX की आवश्यकता नहीं) |
| `include_sign` | `bool` | `False` | क्या धनात्मक संख्याएँ भी `+` चिह्न दिखाएँ |
| `group_with_commas` | `bool` | `True` | हज़ार विभाजक (`1,234,567.89`); उदाहरण `True`/`False` की तुलना करता है |
| `digit_buff_per_font_unit` | `float` | `0.001` | अंक-अंतराल गुणक (फ़ॉन्ट आकार के साथ स्केल होता है); उदाहरण का `0.06` उन्हें स्पष्ट रूप से अलग करता है |
| `show_ellipsis` | `bool` | `False` | जब संख्या राउंडिंग से काटी जाती है तो `...` जोड़ें |
| `unit` | `str \| None` | `None` | इकाई प्रत्यय (स्ट्रिंग LaTeX से गुज़रती है, उदाहरण `r"\pi"` का उपयोग करता है) |
| `unit_buff_per_font_unit` | `float` | `0` | इकाई और संख्या के बीच अंतराल; उदाहरण `0.02` का उपयोग करता है |
| `include_background_rectangle` | `bool` | `False` | अपना अलग बैकग्राउंड आयत (व्यस्त दृश्यों में पठनीयता सुधारता है) |
| `edge_to_fix` | `array-like` | `LEFT` | मान बदलने पर कौन-सा किनारा स्थिर रहता है (बाएँ/दाएँ संरेखित, जिससे संख्या "हिलती" नहीं) |
| `font_size` | `float` | `48` | फ़ॉन्ट आकार |
| `stroke_width` | `float` | `0` | स्ट्रोक चौड़ाई |
| `fill_opacity` | `float` | `1.0` | अपारदर्शिता |

मेथड्स: `set_value(number)`, `get_value()`, `increment_value(delta_t=1)`; `font_size` एक पढ़ने और लिखने योग्य एट्रिब्यूट है। `digit_to_depth` और `show_tractable_zeros`, जो कुछ संदर्भों में दिखते हैं, वर्तमान स्रोत में **मौजूद नहीं हैं**।

#### उदाहरण: 13 कंस्ट्रक्टर पैरामीटरों + तीन मेथड्स में बारी-बारी से जाना

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class DecimalNumberDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("12-DecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें
        caps = VGroup()   # इस अनुभाग का हर कैप्शन: अनुभाग बदलने पर संख्याओं के साथ फ़ेड आउट होता है, इसलिए कुछ भी ओवरलैप नहीं होता
        def c(text, mob, buff=0.3):
            m = cap(text, mob, buff)
            caps.add(m)
            return m

        # —— डिफ़ॉल्ट 2 दशमलव स्थान / अधिक लंबा num_decimal_places / कटौती का संकेत देता show_ellipsis ——
        d1 = DecimalNumber(3.14159).move_to([-5.2, 2.0, 0])   # "number" पैरामीटर
        d2 = DecimalNumber(3.14159, num_decimal_places=5).move_to([-2.2, 2.0, 0])   # "num_decimal_places" पैरामीटर
        d3 = DecimalNumber(3.14159, num_decimal_places=2, show_ellipsis=True).move_to([1.2, 2.0, 0])   # "show_ellipsis" पैरामीटर
        win.play(Write(d1), FadeIn(c("default 2 places", d1)), run_time=0.5)
        win.play(Write(d2), FadeIn(c("num_decimal_places=5", d2)), run_time=0.5)
        win.play(Write(d3), FadeIn(c("show_ellipsis=True", d3)), run_time=0.5)

        # —— include_sign / group_with_commas: चिह्न और हज़ार विभाजक ——
        d4 = DecimalNumber(3.14, include_sign=True).move_to([-5.2, 0.6, 0])   # "include_sign" पैरामीटर
        d5 = DecimalNumber(1234567.89, group_with_commas=True).move_to([-2.0, 0.6, 0])   # "group_with_commas=True" पैरामीटर
        d6 = DecimalNumber(1234567.89, group_with_commas=False).move_to([2.0, 0.6, 0])
        win.play(Write(d4), FadeIn(c("include_sign=True", d4)), run_time=0.5)
        win.play(Write(d5), FadeIn(c("commas=True", d5)), run_time=0.5)
        win.play(Write(d6), FadeIn(c("commas=False", d6)), run_time=0.5)

        # —— digit_buff_per_font_unit / unit + unit_buff_per_font_unit ——
        d7 = DecimalNumber(2024, num_decimal_places=0, digit_buff_per_font_unit=0.06,
                           font_size=60).move_to([-5.0, -1.0, 0])   # "digit_buff_per_font_unit / font_size" पैरामीटर
        d8 = DecimalNumber(3.14, unit=r"\pi", unit_buff_per_font_unit=0.02).move_to([-1.6, -1.0, 0])   # "unit / unit_buff_per_font_unit" पैरामीटर
        win.play(Write(d7), FadeIn(c("digit_buff=0.06", d7)), run_time=0.5)
        win.play(Write(d8), FadeIn(c("unit=pi", d8)), run_time=0.5)

        # —— mob_class / include_background_rectangle / stroke_width / fill_opacity ——
        d9 = DecimalNumber(42, num_decimal_places=0, mob_class=Text).move_to([2.0, -1.0, 0])   # "mob_class" पैरामीटर
        d10 = DecimalNumber(7, num_decimal_places=0, include_background_rectangle=True,
                            stroke_width=2, fill_opacity=0.6,
                            color=ORANGE).move_to([4.6, -1.0, 0])   # "include_background_rectangle / stroke_width / fill_opacity" पैरामीटर
        win.play(Write(d9), FadeIn(c("mob_class=Text", d9)), run_time=0.5)
        win.play(Write(d10), FadeIn(c("bg rect + stroke + fill", d10)), run_time=0.5)
        win.play(FadeOut(VGroup(d1, d2, d3, d4, d5, d6, d7, d8, d9, d10)), FadeOut(caps), run_time=0.4)

        # —— edge_to_fix: मान बदलने पर कौन-सा किनारा स्थिर रहता है (संख्या "हिलती" नहीं) ——
        left = DecimalNumber(9.99, edge_to_fix=LEFT, font_size=60).move_to([-3.2, 1.4, 0])   # "edge_to_fix=LEFT" पैरामीटर
        right = DecimalNumber(9.99, edge_to_fix=RIGHT, font_size=60).move_to([1.6, 1.4, 0]).align_to([1.6, 0, 0], RIGHT)
        win.play(Write(left), Write(right),
                 FadeIn(cap("edge_to_fix=LEFT", left)), FadeIn(cap("edge_to_fix=RIGHT", right)), run_time=0.6)
        left.set_value(100.0)   # "set_value(number)" मेथड
        right.set_value(100.0)
        win.play(Write(left), Write(right), run_time=0.6)   # देखें कौन-सा किनारा हिला नहीं

        # —— get_value / increment_value ——
        n = DecimalNumber(5, num_decimal_places=0, font_size=60).move_to([-1.0, -1.6, 0])
        c7 = cap("get_value()=%s" % n.get_value(), n)
        win.play(FadeIn(n), FadeIn(c7), run_time=0.5)   # "get_value()" मेथड
        n.increment_value(3)   # "increment_value(delta_t)" मेथड
        c7.become(cap("increment_value(3) -> %s" % n.get_value(), n))
        win.play(Write(n), run_time=0.5)
        n.increment_value(-1)
        c7.become(cap("increment_value(-1) -> %s" % n.get_value(), n))
        win.play(Write(n), run_time=0.5)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: Integer —— एक पूर्णांक काउंटर =============================
```

यह कोड क्या करता है: यह `DecimalNumber` के पैरामीटरों और मेथड्स को एक-एक अनुभाग में देखता है।

- ऊपरी आधा भाग पहले चार संख्याएँ प्रस्तुत करता है: डिफ़ॉल्ट 2 स्थान, `num_decimal_places=5`, `show_ellipsis=True`, `include_sign=True`।
- अगली पंक्ति हज़ार विभाजक को चालू और बंद करती है, साथ ही `digit_buff_per_font_unit` और `unit`+`unit_buff_per_font_unit` भी।
- फिर एक संख्या `mob_class=Text` से रेंडर की जाती है, और दूसरी को बैकग्राउंड आयत के साथ स्ट्रोक और फ़िल मिलता है।
- फिर एक अलग ब्लॉक `edge_to_fix=LEFT` की तुलना `RIGHT` से करता है: दोनों `9.99` से `100.0` होते हैं, और आप देख सकते हैं कि बाएँ-संरेखित अपना बायाँ किनारा बनाए रखता है और दाएँ-संरेखित अपना दायाँ किनारा।
- अंत में `get_value()` रीडिंग प्रिंट करता है, और `increment_value(3)` / `increment_value(-1)` संख्या को लगातार दो बार कूदने देते हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-decimal.mp4" controls width="560"></video>

> नोट:
>
> - `edge_to_fix` का प्रभाव केवल तब दिखता है जब **मान लंबा या छोटा होता है** (`9.99 → 100.0`); जब लंबाई नहीं बदलती, तो कोई भी किनारा नहीं हिलता।
> - `set_value`/`increment_value` **ऑब्जेक्ट को तुरंत बदलते हैं**; बदलाव को एनिमेट करने के लिए, updater के साथ `ValueTracker` का उपयोग करें (अगला उदाहरण देखें)।

### `Integer`

```python
def __init__(self, number: int = 0, num_decimal_places: int = 0, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `number` | `int` | `0` | प्रारंभिक पूर्णांक |
| `num_decimal_places` | `int` | `0` | दशमलव स्थान (integer संस्करण इसे 0 पर स्थिर रखता है; उदाहरण इसे `DecimalNumber(5, num_decimal_places=2)` के साथ साथ रखता है) |
| अन्य | — | — | `DecimalNumber` के सभी पैरामीटर (उदाहरण `font_size`, `color`, `include_sign` का उपयोग करता है) |

मेथड्स: `get_value()` (`DecimalNumber` से विरासत में मिला)।

#### उदाहरण: डिफ़ॉल्ट / ऋणात्मक / `include_sign` / दशमलव संस्करण के साथ तुलना / `ValueTracker` से गिनती

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class IntegerDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("12-Integer", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट num_decimal_places=0: दशमलव बिंदु नहीं ——
        i1 = Integer(7).move_to([-5.0, 1.8, 0])   # "number" पैरामीटर
        i2 = Integer(-42, font_size=60).move_to([-2.4, 1.8, 0])
        i3 = Integer(2024, include_sign=True).move_to([1.4, 1.8, 0])   # अन्य पैरामीटर DecimalNumber के साथ साझा हैं
        win.play(Write(i1), FadeIn(cap("Integer(7)", i1)), run_time=0.5)
        win.play(Write(i2), FadeIn(cap("Integer(-42)", i2)), run_time=0.5)
        win.play(Write(i3), FadeIn(cap("include_sign=True", i3)), run_time=0.5)

        # —— integer संस्करण के लिए num_decimal_places 0 होना चाहिए (2 लिखने पर दशमलव स्थान आ जाते हैं) ——
        i4 = Integer(5, num_decimal_places=0).move_to([-4.2, -0.2, 0])   # "num_decimal_places" पैरामीटर
        i5 = DecimalNumber(5, num_decimal_places=2).move_to([-1.6, -0.2, 0])
        win.play(Write(i4), Write(i5),
                 FadeIn(cap("Integer vs DecimalNumber", i4)), run_time=0.6)

        # —— इसे "काउंट अप" करने के लिए ValueTracker के साथ जोड़ें: updater के अंदर set_value ——
        t = ValueTracker(0)   # एनिमेटेबल संख्या
        counter = Integer(0, font_size=72, color=TEAL).move_to([3.6, -0.6, 0])
        counter.add_updater(lambda m: m.set_value(int(t.get_value())))   # "set_value" मेथड
        win.play(FadeIn(counter), FadeIn(t), FadeIn(cap("tracker drives counter 0 -> 100", counter, buff=0.6)), run_time=0.6)
        win.play(t.animate.set_value(100), run_time=2.0)   # संख्या आगे बढ़ती है और डिस्प्ले साथ चलता है
        win.play(FadeIn(cap("get_value()=%s" % counter.get_value(), counter, buff=1.3)), run_time=0.4)   # "get_value()" मेथड
        win.play(Wait(0.4))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: Variable —— "वेरिएबल = मान" ============================
```

यह कोड क्या करता है: तीन ब्लॉक एक के बाद एक प्रदर्शित किए गए हैं।

- पहले तीन स्थिर मान: `Integer(7)`, `Integer(-42, font_size=60)`, `Integer(2024, include_sign=True)`।
- फिर `Integer(5)` और `DecimalNumber(5, num_decimal_places=2)` साथ-साथ, यह दिखाते हुए कि "integer संस्करण" बस 0 दशमलव स्थान है।
- अंत में एक `ValueTracker(0)` को `counter.add_updater(lambda m: m.set_value(int(t.get_value())))` से जोड़ा गया है, ताकि `t.animate.set_value(100)` काउंटर को 0 से 100 तक गिनाए, और अंत में `get_value()` रीडिंग के रूप में प्रिंट हो।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-integer.mp4" controls width="560"></video>

> नोट: `set_value` एक संख्या की अपेक्षा करता है, इसलिए updater के अंदर जो प्रदर्शित होना चाहिए उसके अनुसार राउंड करना सबसे अच्छा है (`int(...)`)। updater हर फ़्रेम चलता है, इसलिए इसके अंदर नए ऑब्जेक्ट न बनाएँ, वरना कचरा जमा होता रहेगा।

### `Variable`

```python
def __init__(self, var: float, label: str | Tex | MathTex | Text | SingleStringMathTex, var_type: type[DecimalNumber | Integer] = DecimalNumber, num_decimal_places: int = 2, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `var` | `int \| float` | आवश्यक | वेरिएबल का प्रारंभिक मान |
| `label` | `str \| Tex \| Text \| MathTex` | आवश्यक | वेरिएबल नाम; स्ट्रिंग स्वचालित रूप से `MathTex` में परिवर्तित होती है (उदाहरण `"v"` और `r"{a}_{i}"` देता है), और `Text` भी सीधे पास किया जा सकता है |
| `var_type` | `class` | `DecimalNumber` | वह क्लास जो मान को रेंडर करती है; उदाहरण इसे `Integer` पर बदलता है |
| `num_decimal_places` | `int` | `2` | दशमलव स्थान; उदाहरण `4` का उपयोग करता है |

एक `Variable` (एक `VGroup`) लौटाता है; एट्रिब्यूट `variable.label` (लेबल), `variable.value` (मान ऑब्जेक्ट) और `variable.tracker` (एक `ValueTracker`), तथा `tracker.animate.set_value(x)` प्रदर्शित मान को अपडेट करता है।

#### उदाहरण: डिफ़ॉल्ट / फ़ॉर्मूला लेबल + स्थान / `var_type=Integer` / `tracker` अपडेट / तीन एट्रिब्यूट

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class VariableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("12-Variable", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: var_type=DecimalNumber, num_decimal_places=2 ——
        v1 = Variable(2.5, "v").move_to([-4.4, 1.6, 0])   # "var / label" पैरामीटर
        win.play(Write(v1), FadeIn(cap('Variable(2.5, "v")', v1)), run_time=0.6)

        # —— num_decimal_places + एक फ़ॉर्मूला लेबल ——
        v2 = Variable(3.14159, r"{a}_{i}", num_decimal_places=4).move_to([-0.6, 1.6, 0])   # "label (LaTeX) / num_decimal_places" पैरामीटर
        win.play(Write(v2), FadeIn(cap("num_decimal_places=4", v2)), run_time=0.6)

        # —— var_type: मान को Integer से रेंडर करें; लेबल सीधे Text के रूप में भी दिया जा सकता है ——
        v3 = Variable(2024, Text("count", font_size=30), var_type=Integer).move_to([3.4, 1.6, 0])   # "var_type" पैरामीटर
        win.play(Write(v3), FadeIn(cap("var_type=Integer", v3)), run_time=0.6)

        # —— tracker: प्रदर्शित मान को एनिमेट करें ——
        win.play(v1.tracker.animate.set_value(8.75), run_time=1.2)   # "tracker" एट्रिब्यूट: एक ValueTracker
        win.play(FadeIn(cap("v1.tracker.animate.set_value(8.75)", v1)), run_time=0.5)

        # —— तीन एट्रिब्यूट: label / value / tracker ——
        info = VGroup(cap("label=%s" % type(v1.label).__name__, v1, buff=1.0),
                      cap("value=%s" % type(v1.value).__name__, v1, buff=1.5),
                      cap("tracker=%s" % type(v1.tracker).__name__, v1, buff=2.0))
        win.play(FadeIn(info), run_time=0.6)
        win.play(FadeIn(cap("value.get_value()=%s" % v1.value.get_value(), v1, buff=2.5)), run_time=0.5)
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 4: TextDecimalNumber —— LaTeX के बिना संख्याएँ (RTM-विशिष्ट) ==
```

यह कोड क्या करता है: पहले तीन "वेरिएबल = मान" टुकड़े साथ-साथ।

- `Variable(2.5, "v")`: डिफ़ॉल्ट 2 दशमलव स्थान, `MathTex` लेबल के साथ।
- `Variable(3.14159, r"{a}_{i}", num_decimal_places=4)`: LaTeX लेबल + 4 दशमलव स्थान।
- `Variable(2024, Text("count"), var_type=Integer)`: लेबल सीधे `Text` के रूप में दिया गया है, और मान integer के रूप में रेंडर होता है।

फिर `v1.tracker.animate.set_value(8.75)` समीकरण के अंदर मान को एनिमेट करता है, और अंत में तीन एट्रिब्यूट `v1.label` / `v1.value` / `v1.tracker` के प्रकार और `value.get_value()` रीडिंग के रूप में प्रिंट किए जाते हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-variable.mp4" controls width="560"></video>

> नोट: एनिमेट करने वाली चीज़ **`tracker`** है (`v.tracker.animate.set_value(...)`), `value` नहीं — `v.value.set_value(...)` को सीधे कॉल करने पर यह बिना किसी ट्रांज़िशन के तुरंत बदल जाता है। साथ ही, `Variable` का लेबल स्ट्रिंग LaTeX से गुज़रता है, इसलिए `"{a}_{i}"` जैसा कुछ सीधे लिखा जा सकता है।

### `TextDecimalNumber` RTM-विशिष्ट

```python
def __init__(self, number: float = 0, font_size: float = 48, font: str = "Times New Roman", num_decimal_places: int = 2, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `number` | `float` | `0` | प्रारंभिक मान (`f"{number:.Nf}"` से फ़ॉर्मेट करके `Text` को दिया जाता है) |
| `font_size` | `float` | `48` | फ़ॉन्ट आकार (कैश कुंजी का हिस्सा) |
| `font` | `str` | `"Times New Roman"` | फ़ॉन्ट नाम (Pango से गुज़रता है, उदाहरण इसे `"Arial"` पर बदलता है) |
| `num_decimal_places` | `int` | `2` | दशमलव स्थान; उदाहरण 2 / 4 / 0 प्रत्येक को एक बार करता है |
| `**kwargs` | — | — | बाकी `Text` को दिया जाता है (जैसे `color`) |

**ManimCE 0.21 में यह क्लास मौजूद नहीं है** (यह केवल `real_time_manim.animations.text` में रहती है)। यह `Text` की सबक्लास है, और इसका मेथड `set_value(number)` आंतरिक `_value_cache` में ग्लिफ़्स का पुन: उपयोग करता है, इसलिए मान बदलने पर दोबारा टाइपसेट नहीं होता।

चूँकि इसे स्ट्रिंग की आवश्यकता होती है, यह **केवल संख्याएँ स्वीकार करता है**; इसमें `DecimalNumber` के `unit`/`edge_to_fix`/`include_sign` पैरामीटर नहीं हैं।

#### उदाहरण: `number` / `num_decimal_places` / `font_size`+`font` / `tracker` से संचालित / पैरेंट क्लास

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class TextDecimalDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("12-TextDecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— number / num_decimal_places: प्रारंभिक मान और दशमलव स्थान ——
        t1 = TextDecimalNumber(3.14159).move_to([-5.0, 1.6, 0])   # "number" पैरामीटर (डिफ़ॉल्ट 2 दशमलव स्थान)
        t2 = TextDecimalNumber(3.14159, num_decimal_places=4).move_to([-1.6, 1.6, 0])   # "num_decimal_places" पैरामीटर
        win.play(FadeIn(t1), FadeIn(cap("number=3.14159", t1)), run_time=0.5)
        win.play(FadeIn(t2), FadeIn(cap("num_decimal_places=4", t2)), run_time=0.5)

        # —— font_size / font: फ़ॉन्ट आकार और फ़ॉन्ट (दोनों Text से रेंडर होते हैं, LaTeX की आवश्यकता नहीं) ——
        t3 = TextDecimalNumber(2024, num_decimal_places=0, font_size=72,
                               font="Arial").move_to([-4.6, -0.6, 0])   # "font_size / font" पैरामीटर
        win.play(FadeIn(t3), FadeIn(cap('font_size=72 font="Arial"', t3)), run_time=0.5)

        # —— मान बदलना: set_value इसे तुरंत बदलता है, केवल updater वाला ValueTracker एनिमेट करता है ——
        t4 = TextDecimalNumber(0, num_decimal_places=1, font_size=60,
                               color=TEAL).move_to([1.6, -0.6, 0])
        tracker = ValueTracker(0)
        t4.add_updater(lambda m: m.set_value(tracker.get_value()))   # "set_value" मेथड
        win.play(FadeIn(t4), FadeIn(tracker), FadeIn(cap("tracker 0 -> 9.5", t4, buff=0.6)), run_time=0.6)
        win.play(tracker.animate.set_value(9.5), run_time=1.6)   # संख्या लगातार बदलती है

        # —— यह वास्तव में एक Text है: हर Text एट्रिब्यूट काम करता है ——
        t5 = TextDecimalNumber(12.5, num_decimal_places=1).move_to([4.4, 1.6, 0])
        win.play(FadeIn(t5), FadeIn(cap("parent = %s" % type(t5).__mro__[1].__name__, t5)), run_time=0.6)
        win.play(FadeIn(cap("accepts only number/font_size/font/num_decimal_places", t5, buff=0.8, size=16)), run_time=0.5)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: चार अनुभाग।

- पहले `TextDecimalNumber(3.14159)` (डिफ़ॉल्ट 2 स्थान) और `num_decimal_places=4` (दो स्थान अधिक)।
- फिर `font_size=72` और `font="Arial"` साथ दिए गए हैं, यह दिखाते हुए कि फ़ॉन्ट आकार और फ़ॉन्ट दोनों बदले जा सकते हैं और **LaTeX की आवश्यकता नहीं है**।
- फिर एक `ValueTracker(0)` को इसके `set_value` से जोड़ा गया है, जो संख्या को 0 से 9.5 तक लगातार घुमाता है (आंतरिक रूप से यह LaTeX दोबारा कंपाइल करने के बजाय कैश किए ग्लिफ़्स बदलता है, इसलिए रोल बहुत हल्का है)।
- अंत में इसकी पैरेंट क्लास का नाम स्क्रीन पर प्रिंट होता है, जिस पर लेबल है "accepts only `number/font_size/font/num_decimal_places`"।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-textdecimal.mp4" controls width="560"></video>

> नोट: यह `DecimalNumber` का **प्रतिस्थापन नहीं** है — `DecimalNumber` के अंक LaTeX से गुज़रते हैं (गणितीय फ़ॉन्ट, `unit` लिख सकता है, `edge_to_fix` कर सकता है), जबकि यह साधारण टेक्स्ट टाइपसेटिंग है। TeX के बिना वातावरण में संख्याएँ दिखाने के लिए यह उपयुक्त है; संख्या के "गणितीय स्वाद" के लिए, `DecimalNumber` का उपयोग करें।

---

इन्हें भी देखें: [LaTeX](09-LaTeX.md) · [Text](08-Text.md) · [Matrices](13-Matrices.md)