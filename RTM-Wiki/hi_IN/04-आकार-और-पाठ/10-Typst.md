# Typst

RTM में एक अंतर्निहित **Typst** रेंडरिंग पथ है: LaTeX इंस्टॉल किए बिना सूत्रों और टेक्स्ट को टाइपसेट करें। तीन उदाहरण हैं `Typst` (सामग्री के पूरे ब्लॉक को टाइपसेट करना), `TypstMath` (केवल एक गणितीय व्यंजक लिखना), और `MathTex` का **स्वचालित रूटिंग** (LaTeX सामान्य रूप से लिखें और इसे आंतरिक रूप से Typst टाइपसेटिंग में बदल दिया जाता है)।

> **केवल RTM**: `Typst` / `TypstMath` RTM टाइपसेटिंग क्लास हैं; ManimCE 0.21 में `TypstMath` **नहीं** है, इसलिए इस अनुभाग के सभी तीन उदाहरण **केवल RTM रेंडर** हैं (इनका कोई ManimCE समकक्ष नहीं है)।
>
> **पहला रेंडर कंपाइलर की प्रतीक्षा करता है**: ठंडे कैश के साथ एक Typst (या fallback LaTeX) कंपाइल में कुछ सौ मिलीसेकंड से एक या दो सेकंड तक लग सकते हैं; दृश्यमान विंडो के साथ RTM एक छोटा "compiling formula" सूचना दिखाता है (देखें [क्विकस्टार्ट](../00-शुरुआत/02-क्विकस्टार्ट.md)); यह हैंग नहीं है।

## पैरामीटर

### `Typst`

```python
def __init__(self, typst_code: str, *, font_size: float = 48, typst_preamble: str = "", color: ParsableManimColor | None = None, stroke_width: float | None = None, font_paths: list[str | Path] | None = None, track_baselines: bool = False, should_center: bool = True, height: float | None = None) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `typst_code` | `str` | required | Typst स्रोत; गणित `$...$` के अंदर जाता है (जैसे `"The area is\n$ pi r^2 $"`) |
| `font_size` | `float` | `48` | फ़ॉन्ट आकार; उदाहरण 40 / 36 का उपयोग करता है |
| `typst_preamble` | `str` | `""` | स्रोत से **पहले जोड़ी गई परिभाषाएँ** (`#set`, `#let`, आदि); उदाहरण इसे टेक्स्ट का आकार सेट करने के लिए उपयोग करता है |
| `color` | `ManimColor \| None` | `None` | समग्र रंग; उदाहरण `TEAL` का उपयोग करता है |
| `stroke_width` | `float \| None` | `None` | स्ट्रोक चौड़ाई; उदाहरण `1` का उपयोग करता है |
| `font_paths` | `list \| None` | `None` | अतिरिक्त फ़ॉन्ट निर्देशिकाएँ (कस्टम फ़ॉन्ट के लिए) |
| `track_baselines` | `bool` | `False` | क्या बेसलाइन पर लेआउट करना है (बहु-पंक्ति टेक्स्ट के लिए उपयोगी) |
| `should_center` | `bool` | `True` | क्या परिणाम को मूल बिंदु पर केंद्रित करना है; उदाहरण में `False` मूल स्थिति बनाए रखता है |
| `height` | `float \| None` | `None` | किसी दी गई ऊँचाई तक स्केल करें (`font_size` का विकल्प) |

#### उदाहरण: फ़ॉन्ट आकार / रंग और स्ट्रोक / preamble / केंद्रित नहीं + ऊँचाई

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("10-Typst", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: font_size=48, केंद्रित; Typst सिंटैक्स ($...$ में गणित होता है) ——
        t1 = Typst("The area is\n$ pi r^2 $", font_size=40).move_to([0, 1.4, 0])   # "typst_code / font_size" पैरामीटर
        win.play(Write(t1), FadeIn(cap("Typst(...font_size=40)", t1)), run_time=1.3)

        # —— color / stroke_width: समग्र रंग और स्ट्रोक ——
        t2 = Typst("bold text #text(fill: red)[red]", font_size=40,
                   color=TEAL, stroke_width=1).move_to([0, -0.2, 0])   # "color / stroke_width" पैरामीटर
        win.play(Write(t2), FadeIn(cap("color=TEAL, stroke_width=1", t2)), run_time=1.3)

        # —— typst_preamble: पूरे ब्लॉक से पहले परिभाषाएँ जोड़ें (यहाँ एक रंग परिभाषित करना) ——
        t3 = Typst("#let hot = rgb(\"#ff6600\")\nA #text(fill: hot)[hot] word",
                   font_size=36, typst_preamble='#set text(size: 12pt)')   # "typst_preamble" पैरामीटर
        t3.move_to([0, -1.8, 0])
        win.play(Write(t3), FadeIn(cap("typst_preamble definitions", t3)), run_time=1.3)

        # —— should_center / height: केंद्रित नहीं, ऊँचाई द्वारा स्केल किया गया ——
        t4 = Typst("H", font_size=72, should_center=False, height=1.2)   # "should_center / height" पैरामीटर
        t4.move_to([4.6, 1.4, 0])
        win.play(Write(t4), FadeIn(cap("height=1.2", t4)), run_time=1.2)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: TypstMath —— केवल एक गणितीय व्यंजक लिखना =============
```

यह कोड क्या करता है: चार `Typst` ऑब्जेक्ट, प्रत्येक पैरामीटर के एक समूह को प्रदर्शित करता है।

- पहला सबसे सादा Typst टेक्स्ट है (`$pi r^2$` गणित है)।
- दूसरा `color=TEAL` और `stroke_width=1` जोड़ता है।
- तीसरा `typst_preamble` का उपयोग करके पहले `#set text(size: 12pt)` लिखता है, जिससे बॉडी में `#text(fill: hot)[hot]` प्रभावी हो जाता है।
- ऊपरी दाएँ में `should_center=False` और `height=1.2` सेट है, इसलिए यह केवल स्केल किया गया परिणाम दिखाता है और मूल बिंदु पर नहीं लौटता।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typst.mp4" controls width="560"></video>

> नोट: Typst गणित `$...$` में लिपटा होता है (LaTeX के `$` के विपरीत, जिसे स्ट्रिंग के अंदर जोड़ों में लिखना होता है), और `#let` से परिभाषित रंग जैसी चीज़ें `typst_preamble` में या बॉडी से पहले जानी चाहिए; जब `height` और `font_size` दोनों दिए जाएँ, तो `height` प्राथमिकता लेता है।

### `TypstMath`

```python
def __init__(self, math_expression: str, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `math_expression` | `str` | required | केवल गणितीय व्यंजक लिखें (इसे आंतरिक रूप से `$ ... $` में लपेटा जाता है); उदाहरण `sum_(i=1)^n i = (n(n+1))/2`, `mat(1, 2; 3, 4)` का उपयोग करता है |
| `**kwargs` | `Any` | — | `Typst` को पास किया जाता है (`font_size` / `color` / `stroke_width` …); उदाहरण `color=ORANGE` देता है |

#### उदाहरण: योग / समाकल / आव्यूह / वर्गमूल

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstMathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("10-TypstMath", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: व्यंजक सीधे लिखें (यह स्वतः $ ... $ में लिपटा होता है) ——
        m1 = TypstMath("sum_(i=1)^n i = (n(n+1))/2", font_size=44).move_to([0, 1.4, 0])   # "math_expression" पैरामीटर
        win.play(Write(m1), FadeIn(cap("TypstMath(display sum formula)", m1)), run_time=1.5)

        # —— शेष पैरामीटर Typst को पास होते हैं: color / font_size ——
        m2 = TypstMath("integral_0^1 x^2 dif x = 1/3", font_size=44,
                       color=ORANGE).move_to([0, -0.4, 0])   # "**kwargs (color)" पैरामीटर
        win.play(Write(m2), FadeIn(cap("color=ORANGE", m2)), run_time=1.5)

        # —— भिन्न / वर्गमूल / आव्यूह ——
        m3 = TypstMath("mat(1, 2; 3, 4)", font_size=40).move_to([-3.4, -2.2, 0])
        m4 = TypstMath("sqrt(2) approx 1.414", font_size=40).move_to([2.6, -2.2, 0])
        win.play(Write(m3), FadeIn(cap("mat(1, 2; 3, 4)", m3)), run_time=1.3)
        win.play(Write(m4), FadeIn(cap("sqrt(2)", m4)), run_time=1.3)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: स्वचालित रूटिंग —— RTM के अंतर्गत MathTex, Typst से होकर जाता है =
```

यह कोड क्या करता है:

- ऊपर योग सूत्र है (डिफ़ॉल्ट आकार 44)।
- बीच में `color=ORANGE` के साथ एक निश्चित समाकल है (पैरामीटर पास किए गए)।
- निचली पंक्ति में, बाईं ओर `mat(1, 2; 3, 4)` एक आव्यूह टाइपसेट करता है और दाईं ओर `sqrt(2) approx 1.414`, जो Typst के गणित-फ़ंक्शन सिंटैक्स (`mat` / `sqrt` / `integral` / `approx`) को दर्शाता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typstmath.mp4" controls width="560"></video>

> नोट: Typst गणित सिंटैक्स LaTeX से भिन्न है (`\sqrt{x}` के बजाय `sqrt(x)`, भिन्न `a/b` के रूप में, आव्यूह `mat(...)` के रूप में); `TypstMath` के अंदर **स्वयं `$` न लिखें**, अन्यथा दो नेस्टेड परतें बन जाएँगी।

### स्वचालित रूटिंग: `MathTex` सामान्य रूप से LaTeX लिखता है

```python
MathTex(r"\frac{a}{b} + \sqrt{x}")   # RTM के अंतर्गत इसे आंतरिक रूप से Typst टाइपसेटिंग में बदला जाता है
```

| मद | विवरण |
| --- | --- |
| `MathTex` | LaTeX की तरह ही लिखा जाता है (`\frac`, `\sqrt`…), और RTM इसे आंतरिक रूप से **Typst में बदल देता** है, इसलिए स्थानीय रूप से LaTeX इंस्टॉलेशन की आवश्यकता नहीं है |
| Part इंटरफ़ेस | `MathTex` का part रंगाई / प्राप्ति (`set_color_by_tex`, `get_part_by_tex`, आदि) सामान्य रूप से काम करता है; देखें [Part methods](09b-MathTex-भाग-विधियाँ-सूचियाँ-और-शीर्षक.md) |
| `TypstMath` समकक्ष | वही सूत्र Typst सिंटैक्स में लिखा गया (`a/b + sqrt(x)`), समान आकार और स्थिति के साथ |

#### उदाहरण: `MathTex` / `TypstMath` एक ही सूत्र पर साथ-साथ / part रंगाई

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class AutoRouteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("10-Typst autoroute", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— MathTex सामान्य रूप से LaTeX लिखता है; RTM इसे आंतरिक रूप से Typst टाइपसेटिंग में बदलता है (स्थानीय LaTeX की आवश्यकता नहीं) ——
        mt = MathTex(r"\frac{a}{b} + \sqrt{x}").move_to([0, 1.0, 0])   # "MathTex (automatic routing)" पैरामीटर
        win.play(Write(mt), FadeIn(cap("MathTex(\\frac{a}{b}+\\sqrt{x})", mt)), run_time=1.5)

        # —— वही सूत्र TypstMath से लिखा गया, समान आकार और स्थिति ——
        tm = TypstMath("a/b + sqrt(x)", font_size=48).move_to([0, -0.6, 0])
        win.play(Write(tm), FadeIn(cap("TypstMath(a/b + sqrt(x))", tm)), run_time=1.5)

        # —— MathTex का part-रंगाई और अन्य इंटरफ़ेस अभी भी सामान्य रूप से काम करते हैं ——
        mt2 = MathTex(r"E = mc^2").move_to([0, -2.2, 0])
        mt2[0].set_color(YELLOW)
        win.play(Write(mt2), FadeIn(cap("MathTex part colouring as usual", mt2)), run_time=1.5)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: ऊपर, `MathTex(r"\frac{a}{b} + \sqrt{x}")` LaTeX लिखता है; नीचे, `TypstMath("a/b + sqrt(x)")` वही व्यंजक लिखता है, और दोनों लगभग एक जैसे टाइपसेट होते हैं—इसलिए RTM के अंतर्गत LaTeX सिंटैक्स Typst में बदल दिया जाता है; अंत में `MathTex(r"E = mc^2")` के साथ `mt2[0].set_color(YELLOW)` एक part को रंगता है, जो दर्शाता है कि part इंटरफ़ेस अभी भी काम करता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-autoroute.mp4" controls width="560"></video>

> नोट: स्वचालित रूटिंग **सामान्य LaTeX कमांड** के लिए काम करती है, लेकिन बहुत कम मैक्रो (कस्टम `\newcommand`, जटिल `tikz`-शैली वाले) का कोई समकक्ष नहीं होता; जब कुछ टाइपसेट न हो, तो `TypstMath` पर स्विच करें और सीधे Typst सिंटैक्स लिखें।

---

इन्हें भी देखें: [LaTeX](09-LaTeX.md) · [Text](08-टेक्स्ट.md) · [Part methods](09b-MathTex-भाग-विधियाँ-सूचियाँ-और-शीर्षक.md)
