# LaTeX

यह अनुभाग तीन टाइपसेटिंग क्लासों को समझाया गया है: `Tex` / `MathTex` / `SingleStringMathTex`: मुख्य पाठ के साथ सूत्रों को मिलाना, शुद्ध सूत्र (विभाजन-योग्य भागों के साथ), और सबसे हल्का एकल-स्ट्रिंग सूत्र। प्रत्येक क्लास के साथ एक उदाहरण दिया गया है।

> **RTM और ManimCE दोनों LaTeX के माध्यम से जाते हैं**: `Tex` / `MathTex` के लिए मशीन पर एक कार्यशील LaTeX वितरण आवश्यक है; यदि आप LaTeX स्थापित नहीं करना चाहते, तो [Typst](10-Typst.md) का उपयोग करें (`Typst` / `TypstMath`, या बस `MathTex` लिखें और RTM इसे स्वतः रूट कर देगा)।
>
> **पहला रेंडर कंपाइलर की प्रतीक्षा करता है**: ठंडे कैश के साथ LaTeX कंपाइल 1–2 सेकंड तक रुक सकता है; दृश्यमान विंडो के साथ RTM एक छोटा "compiling formula" सूचना दिखाता है (देखें [क्विकस्टार्ट](../00-शुरुआत/02-क्विकस्टार्ट.md)); यह हैंग नहीं है।

## पैरामीटर

### `Tex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, tex_environment: str = "document", **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | आवश्यक | मुख्य पाठ के साथ सूत्रों को मिलाना; सूत्र `$...$` के अंदर जाते हैं, जैसे उदाहरण का `r"The area is $A = \pi r^2$."` |
| `font_size` | `float` | `48` | फ़ॉन्ट आकार; उदाहरण 40 / 48 / 36 का उपयोग करता है |
| `color` | `ManimColor \| None` | `None` | समग्र रंग (मुख्य पाठ और सूत्र साथ में बदलते हैं); उदाहरण `TEAL` का उपयोग करता है |
| `tex_environment` | `str` | `"document"` | बाहरी LaTeX वातावरण; उदाहरण इसे `"align*"` (एक गणित वातावरण) में बदलता है |

#### उदाहरण: फ़ॉन्ट आकार / रंग / वातावरण बदलना

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("09-Tex", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: मुख्य पाठ के अंदर $...$ में सूत्र लिखें; font_size समग्र आकार नियंत्रित करता है ——
        t1 = Tex(r"The area is $A = \pi r^2$.", font_size=40).move_to([0, 1.5, 0])   # "*tex_strings / font_size" पैरामीटर
        win.play(Write(t1), FadeIn(cap("Tex(...font_size=40)", t1)), run_time=1.3)

        # —— color: समग्र रंग (मुख्य पाठ और सूत्र साथ में बदलते हैं) ——
        t2 = Tex(r"$E = mc^2$", font_size=48, color=TEAL).move_to([0, 0.2, 0])   # "color" पैरामीटर
        win.play(Write(t2), FadeIn(cap("color=TEAL", t2)), run_time=1.3)

        # —— tex_environment: एक गणित वातावरण में बदलें (डिफ़ॉल्ट रूप से document) ——
        t3 = Tex(r"a + b = c", font_size=36,
                 tex_environment="align*").move_to([0, -1.4, 0])   # "tex_environment" पैरामीटर
        win.play(Write(t3), FadeIn(cap('tex_environment="align*"', t3)), run_time=1.3)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== Sample 2: MathTex —— विभाजन-योग्य भागों वाले शुद्ध सूत्र ===========
```

यह कोड क्या करता है:

- पहला मुख्य पाठ के साथ मिश्रित है (`$A = \pi r^2$` एक इनलाइन सूत्र है, फ़ॉन्ट आकार 40)।
- दूसरे में केवल एक सूत्र है, जिसे पूर्ण रूप से `TEAL` रंग दिया गया है।
- तीसरा `tex_environment` को `"align*"` में बदलता है ताकि देखा जा सके कि वही सामग्री गणित वातावरण में कैसे व्यवस्थित होती है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-tex.mp4" controls width="560"></video>

> नोट: `tex_environment="document"` के अंतर्गत मैन्युअल रूप से पंक्ति तोड़ने के लिए `\\` का उपयोग **न करें** (यह कंपाइल नहीं होता, परीक्षण में दोनों इंजनों में एक समान); पंक्ति विराम पाने के लिए कई `Tex` ऑब्जेक्ट में विभाजित करें या `align*`/`gather*` जैसे वातावरण में बदलें।

### `MathTex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | आवश्यक | प्रत्येक स्थितीय आर्ग्युमेंट एक भाग है; `{{ }}` फिर एक भाग को कई में विभाजित करता है (देखें [Part methods](09b-MathTex-भाग-विधियाँ-सूचियाँ-और-शीर्षक.md)) |
| `font_size` | `float` | `48` | फ़ॉन्ट आकार; उदाहरण 48 / 44 का उपयोग करता है |
| `color` | `ManimColor \| None` | `None` | समग्र रंग; उदाहरण `ORANGE` का उपयोग करता है |

#### उदाहरण: एक संपूर्ण सूत्र स्ट्रिंग / स्पष्ट भागों को रंगना / समग्र शैली

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MathTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("09-MathTex", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: प्रत्येक स्थितीय आर्ग्युमेंट एक भाग है; एक स्ट्रिंग में कई $...$ हो सकते हैं ——
        m1 = MathTex(r"x^2 + y^2 = z^2", font_size=48).move_to([0, 1.4, 0])   # "*tex_strings" पैरामीटर
        win.play(Write(m1), FadeIn(cap("MathTex(r\"x^2 + y^2 = z^2\")", m1)), run_time=1.5)

        # —— स्पष्ट भाग: प्रत्येक भाग अपनी इकाई है, बाद में एक को रंगने के लिए सुविधाजनक ——
        m2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=48).move_to([0, 0.0, 0])   # "{{ }}" भाग विभाजन
        m2[0].set_color(RED)
        m2[2].set_color(GREEN)
        m2[4].set_color(BLUE)
        win.play(Write(m2), FadeIn(cap("each part coloured separately", m2)), run_time=1.5)

        # —— color / font_size: समग्र शैली ——
        m3 = MathTex(r"\int_0^1 x^2\,dx = \frac{1}{3}", font_size=44,
                     color=ORANGE).move_to([0, -1.6, 0])   # "color / font_size" पैरामीटर
        win.play(Write(m3), FadeIn(cap("color=ORANGE, font_size=44", m3)), run_time=1.5)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== Sample 3: SingleStringMathTex —— एकल सूत्र स्ट्रिंग ===========
```

यह कोड क्या करता है: पहला सीधे एक संपूर्ण सूत्र स्ट्रिंग लिखता है; दूसरा `{{ }}` का उपयोग करके `x^2+y^2=z^2` को पाँच भागों में विभाजित करता है और `x`/`y`/`z` भागों को लाल, हरे और नीले रंग में रंगता है; तीसरा एक निश्चित समाकल है, जिसे `color=ORANGE` और फ़ॉन्ट आकार 44 दिया गया है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-mathtex.mp4" controls width="560"></video>

> नोट: `MathTex` के अंदर आप `$` फिर से नहीं लिखते (यह पहले से गणित मोड में है); भाग द्वारा प्राप्त करने के लिए स्पष्ट रूप से विभाजित करें, क्योंकि एक ही स्ट्रिंग के अंदर `{{ }}` केवल पहला भाग ही अलग करता है (परीक्षण में दोनों इंजनों में एक समान)।

### `SingleStringMathTex`

```python
def __init__(self, tex_string: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `tex_string` | `str` | आवश्यक | केवल **एक** स्ट्रिंग लेता है और भागों को विभाजित नहीं करता; यह `Text` / `MathTex` का ग्लिफ़ लीफ़ है |
| `font_size` | `float` | `48` | फ़ॉन्ट आकार; उदाहरण 44 / 64 का उपयोग करता है |
| `color` | `ManimColor \| None` | `None` | समग्र रंग; उदाहरण `TEAL` का उपयोग करता है |

#### उदाहरण: एक योग / पूरी स्ट्रिंग को रंगना / फ़ॉन्ट आकार बड़ा करना

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class SingleStringDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("09-SingleStringMathTex", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— केवल एकल स्ट्रिंग लेता है: कोई भाग विभाजन नहीं, सबसे हल्का सूत्र ऑब्जेक्ट ——
        s1 = SingleStringMathTex(r"\sum_{i=1}^{n} i = \frac{n(n+1)}{2}",
                                 font_size=44).move_to([0, 1.2, 0])   # "tex_string" पैरामीटर
        win.play(Write(s1), FadeIn(cap("SingleStringMathTex(sum)", s1)), run_time=1.5)

        # —— MathTex से अंतर: इसमें एक ही भाग होता है, इसलिए भाग द्वारा प्राप्त नहीं किया जा सकता ——
        s2 = SingleStringMathTex(r"[a, b] = [c, d]", font_size=44,
                                 color=TEAL).move_to([0, -0.4, 0])
        win.play(Write(s2), FadeIn(cap("one object for the whole string (color=TEAL)", s2)), run_time=1.5)

        # —— स्केलिंग देखने के लिए font_size को एक बार और बदलें ——
        s3 = SingleStringMathTex(r"f(x) = e^{-x^2}", font_size=64).move_to([0, -2.2, 0])
        win.play(Write(s3), FadeIn(cap("font_size=64", s3)), run_time=1.5)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है:

- पहला एक योग सूत्र है (आकार 44)।
- दूसरा पूरी स्ट्रिंग को `TEAL` रंग देता है।
- तीसरा `font_size` को 64 तक बढ़ाता है ताकि आनुपातिक स्केलिंग देखी जा सके—तीनों एक ही भाग हैं जिनमें विभाजित करने के लिए कोई उप-भाग नहीं है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-singlestring.mp4" controls width="560"></video>

> नोट: `SingleStringMathTex` तीनों में सबसे हल्का है (ग्लिफ़ लीफ़ की एकल परत) और उन मामलों के लिए उपयुक्त है जहाँ किसी सूत्र को केवल प्रदर्शित करना हो, भागों में विभाजित नहीं करना हो; पद के अनुसार रंगने के लिए, `MathTex` का उपयोग करें और स्पष्ट रूप से विभाजित करें।

---

इन्हें भी देखें: [Substrings and lists](09b-MathTex-भाग-विधियाँ-सूचियाँ-और-शीर्षक.md) · [Typst](10-Typst.md) · [Text](08-टेक्स्ट.md)
