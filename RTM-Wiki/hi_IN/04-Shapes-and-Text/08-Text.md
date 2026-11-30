# टेक्स्ट

तीन टेक्स्ट क्लास `Text` / `MarkupText` / `Paragraph`, साथ में `register_font` (किसी फ़ॉन्ट फ़ाइल को अस्थायी रूप से पंजीकृत करें)। चारों में से प्रत्येक के लिए एक उदाहरण।

> **`remove_invisible_chars` उपलब्ध नहीं है**: वर्तमान संस्करण इस फ़ंक्शन को `real_time_manim` से एक्सपोर्ट नहीं करता (`from real_time_manim import remove_invisible_chars` सीधे `ImportError` देता है); यदि आपको अदृश्य वर्ण हटाने हैं, तो ग्लिफ़ के आधार पर स्वयं फ़िल्टर करें।

## पैरामीटर

### `Text`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = 48, line_spacing: float = -1, font: str = "", slant: str = "NORMAL", weight: str = "NORMAL", t2c: dict | None = None, t2f: dict | None = None, t2w: dict | None = None, t2s: dict | None = None, disable_ligatures: bool = False, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `text` | `str` | आवश्यक | पाठ सामग्री; पंक्ति विराम के लिए `\n` |
| `font` | `str` | `""` (डिफ़ॉल्ट फ़ॉन्ट) | फ़ॉन्ट फ़ैमिली नाम; उदाहरण `"Arial"` का उपयोग करता है |
| `font_size` | `float` | `48` | फ़ॉन्ट आकार; उदाहरण 40 / 34 का उपयोग करता है |
| `weight` | `str` | `"NORMAL"` | फ़ॉन्ट वज़न; उदाहरण `"BOLD"` का उपयोग करता है |
| `slant` | `str` | `"NORMAL"` | तिरछापन (इटैलिक); उदाहरण `"ITALIC"` का उपयोग करता है |
| `color` | `ManimColor \| None` | `None` | समग्र रंग; उदाहरण `TEAL` का उपयोग करता है |
| `line_spacing` | `float` | `-1` (स्वचालित) | पंक्ति अंतराल; उदाहरण `1.2` का उपयोग करता है |
| `t2c` | `dict \| None` | `None` | सबस्ट्रिंग → रंग (`{"red": RED}`) |
| `t2f` / `t2w` / `t2s` | `dict \| None` | `None` | सबस्ट्रिंग → फ़ॉन्ट / वज़न / तिरछापन |
| `fill_opacity` / `stroke_width` | `float` | `1` / `0` | फ़िल और स्ट्रोक |

#### उदाहरण: फ़ॉन्ट / फ़ॉन्ट आकार / वज़न / तिरछापन / पंक्ति अंतराल / प्रति-सबस्ट्रिंग रंग

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TextDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("08-Text", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: टेक्स्ट की एक पंक्ति ——
        t1 = Text("Hello RTM").move_to([0, 1.6, 0])   # "text" पैरामीटर
        win.play(Write(t1), FadeIn(cap('Text("Hello RTM")', t1)), run_time=0.6)

        # —— font / font_size / weight / slant ——
        t2 = Text("Arial 40 bold italic", font="Arial", font_size=40,
                  weight="BOLD", slant="ITALIC").move_to([0, 0.5, 0])   # "font / font_size / weight / slant" पैरामीटर
        win.play(Write(t2), FadeIn(cap('font="Arial" weight=BOLD slant=ITALIC', t2)), run_time=0.7)

        # —— color / line_spacing: दो पंक्तियों का समग्र रंग और पंक्ति अंतराल ——
        t3 = Text("first line\nsecond line", font_size=34, color=TEAL,
                  line_spacing=1.2).move_to([0, -1.0, 0])   # "color / line_spacing" पैरामीटर
        win.play(Write(t3), FadeIn(cap("color=TEAL, line_spacing=1.2", t3)), run_time=0.7)

        # —— t2c: किसी दिए गए सबस्ट्रिंग को अलग रंगें ——
        t4 = Text("red green blue", font_size=34,
                  t2c={"red": RED, "green": GREEN, "blue": BLUE}).move_to([0, -2.3, 0])   # "t2c" पैरामीटर
        win.play(Write(t4), FadeIn(cap('t2c={"red": RED, …}', t4)), run_time=0.7)
        win.play(Wait(0.5))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: MarkupText —— Pango मार्कअप टेक्स्ट ==========================
```

यह कोड क्या करता है: टेक्स्ट की चारों पंक्तियों में से प्रत्येक पैरामीटर के एक समूह को प्रदर्शित करती है।

- पहली पंक्ति डिफ़ॉल्ट टेक्स्ट है।
- दूसरी पंक्ति एक साथ `font="Arial"`, `font_size=40`, `weight="BOLD"` और `slant="ITALIC"` देती है।
- तीसरी में टेक्स्ट की दो पंक्तियाँ हैं, जो पंक्ति अंतराल दिखाने के लिए `color=TEAL` और `line_spacing=1.2` का उपयोग करती हैं।
- चौथी `t2c` का उपयोग करके `red`/`green`/`blue` शब्दों को क्रमशः लाल, हरा और नीला रंगती है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-text.mp4" controls width="560"></video>

> नोट: `t2c`/`t2f`/`t2w`/`t2s` की कुंजियाँ **सबस्ट्रिंग** हैं और उपस्थिति के क्रम में मिलान की जाती हैं; `line_spacing=-1` का अर्थ "स्वचालित" है, इसलिए केवल स्पष्ट धनात्मक संख्या को गुणक माना जाता है।

### `MarkupText`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = DEFAULT_FONT_SIZE, line_spacing: float = -1, font: str = "", slant: str = NORMAL, weight: str = NORMAL, justify: bool = False, gradient: Iterable[ParsableManimColor] | None = None, tab_width: int = 4, height: int | None = None, width: int | None = None, should_center: bool = True, disable_ligatures: bool = False, warn_missing_font: bool = True, **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `text` | `str` | आवश्यक | Pango मार्कअप टेक्स्ट; उदाहरण केवल `<b>` / `<i>` का उपयोग करता है |
| `font_size` | `float` | `48` | फ़ॉन्ट आकार; उदाहरण 36 / 32 / 30 का उपयोग करता है |
| `color` | `ManimColor \| None` | `None` | समग्र रंग; उदाहरण `TEAL` का उपयोग करता है |
| `line_spacing` | `float` | `-1` | पंक्ति अंतराल; उदाहरण `1.4` का उपयोग करता है |
| `font` / `weight` / `slant` | `str` | डिफ़ॉल्ट / `NORMAL` | `Text` के समान |
| `justify` | `bool` | `False` | Pango दोनों मार्जिन तक जस्टिफ़ाई (बहु-पंक्ति) |
| `gradient` | `Iterable[color] \| None` | `None` | पूरी स्ट्रिंग का रंग ग्रेडिएंट |
| `height` / `width` | `int \| None` | `None` | टेक्स्ट को दिए गए आकार में बॉक्स करें (`should_center` केंद्रण नियंत्रित करता है) |
| `tab_width` | `int` | `4` | प्रति `\t` स्पेस |
| `warn_missing_font` | `bool` | `True` | जब `font` लोड न हो सके तो चेतावनी दें |

#### उदाहरण: `<b>`/`<i>` / समग्र रंग / पंक्ति अंतराल

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MarkupDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("08-MarkupText", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— मार्कअप सिंटैक्स: <b> / <i> / <span foreground=…> ——
        m1 = MarkupText('<b>bold</b> and <i>italic</i>',
                        font_size=36).move_to([0, 1.3, 0])   # "text" पैरामीटर (Pango मार्कअप)
        win.play(Write(m1), FadeIn(cap('MarkupText("<b>…</b> <i>…</i>")', m1)), run_time=0.8)

        # —— color / font_size: समग्र रंग और फ़ॉन्ट आकार (मार्कअप में दिए रंग हावी होते हैं) ——
        m2 = MarkupText('colored markup text',
                        font_size=32, color=TEAL).move_to([0, 0.0, 0])   # "color / font_size" पैरामीटर
        win.play(Write(m2), FadeIn(cap("color=TEAL", m2)), run_time=0.8)

        # —— line_spacing / justify: कई पंक्तियाँ और संरेखण ——
        m3 = MarkupText("line one\nline two is longer", font_size=30,
                        line_spacing=1.4).move_to([0, -1.5, 0])   # "line_spacing" पैरामीटर
        win.play(Write(m3), FadeIn(cap("line_spacing=1.4", m3)), run_time=0.8)
        win.play(Wait(0.5))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: Paragraph —— कई टेक्स्ट ब्लॉक, पंक्ति-दर-पंक्ति संरेखित ===
```

यह कोड क्या करता है: पहली पंक्ति बोल्ड और इटैलिक के लिए `<b>` और `<i>` टैग का उपयोग करती है; दूसरी पूरी स्ट्रिंग को `TEAL` रंगती है; तीसरी में टेक्स्ट की दो पंक्तियाँ हैं जिन्हें `line_spacing=1.4` फैलाता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-markup.mp4" controls width="560"></video>

> नोट: RTM मार्कअप को Pango→SVG पथ से पार्स करता है, और **`<span foreground=…>` जैसे एट्रिब्यूट पार्स नहीं हो पाते** (`ElementTree.ParseError: no element found`, इसीलिए उदाहरण केवल `<b>`/`<i>` का उपयोग करता है); किसी एक चीज़ को अलग रंगने के लिए, पूरी स्ट्रिंग को `color` दें, या `Text` पर `t2c` का उपयोग करें।

### `Paragraph`

```python
def __init__(self, *text: str, line_spacing: float = -1, alignment: str | None = None, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*text` | `str...` | आवश्यक | प्रत्येक स्थितीय आर्ग्युमेंट एक ब्लॉक है; उदाहरण 3 ब्लॉक / 2 ब्लॉक का उपयोग करता है |
| `line_spacing` | `float` | `-1` | ब्लॉक अंतराल; उदाहरण `0.6` का उपयोग करता है |
| `alignment` | `str \| None` | `None` | पूरे ब्लॉक का संरेखण (`left`/`center`/`right`); उदाहरण `"left"` / `"center"` का उपयोग करता है |
| `**kwargs` | `Any` | — | टेक्स्ट को पास किए गए (`font_size` / `color` / `font`); उदाहरण `color=ORANGE, font="Arial"` का उपयोग करता है |

#### उदाहरण: तीन ब्लॉक बाएँ-संरेखित / ब्लॉक अंतराल 0.6 / रंग और फ़ॉन्ट पास थ्रू

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ParagraphDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("08-Paragraph", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— प्रत्येक स्थितीय आर्ग्युमेंट एक ब्लॉक है; alignment पूरे ब्लॉक को नियंत्रित करता है ——
        p1 = Paragraph("first paragraph", "second paragraph", "third",
                       alignment="left", font_size=32).move_to([-0.6, 0.9, 0])   # "*text / alignment" पैरामीटर
        win.play(Write(p1), FadeIn(cap('alignment="left"', p1)), run_time=0.8)

        # —— line_spacing: ब्लॉकों के बीच अंतराल ——
        p2 = Paragraph("tight", "spacing", line_spacing=0.6,
                       alignment="center", font_size=32).move_to([-0.6, -1.4, 0])   # "line_spacing" पैरामीटर
        win.play(Write(p2), FadeIn(cap("line_spacing=0.6", p2)), run_time=0.8)

        # —— **kwargs पास थ्रू: रंग / फ़ॉन्ट ——
        p3 = Paragraph("colored", "paragraph", font_size=32, color=ORANGE,
                       font="Arial").move_to([2.6, -1.4, 0])   # "**kwargs (color / font)" पैरामीटर
        win.play(Write(p3), FadeIn(cap("color=ORANGE, font=Arial", p3)), run_time=0.8)
        win.play(Wait(0.5))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 4: register_font —— किसी फ़ॉन्ट फ़ाइल को अस्थायी रूप से पंजीकृत करें ========
```

यह कोड क्या करता है: ऊपर बाईं ओर `alignment="left"` वाले तीन टेक्स्ट ब्लॉक हैं; नीचे के दो `line_spacing` को 0.6 तक कसते हैं और केंद्रित पर स्विच करते हैं; दाईं ओर का दूसरा ब्लॉक `**kwargs` के साथ `color=ORANGE` और `font="Arial"` को पूरे ब्लॉक तक पास करता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-paragraph.mp4" controls width="560"></video>

> नोट: `alignment` **पूरे ब्लॉक** को संरेखित करता है, प्रत्येक ब्लॉक को अलग-अलग नहीं; ब्लॉकों के बीच का अंतराल `line_spacing` से नियंत्रित होता है, `\n` से नहीं (`\n` उसी ब्लॉक के अंदर पंक्ति विराम बन जाता है)।

### `register_font` ✅

```python
@contextmanager
def register_font(font_file: str | Path) -> Iterator[None]:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `font_file` | `str \| Path` | आवश्यक | फ़ॉन्ट फ़ाइल का पथ; उदाहरण `C:\Windows\Fonts\arial.ttf` का उपयोग करता है |

**कॉन्टेक्स्ट मैनेजर**: `with register_font(path):` ब्लॉक के अंदर पंजीकरण करने का अर्थ है कि ब्लॉक के अंदर बनाया गया `Text` उस फ़ॉन्ट को उसके फ़ैमिली नाम से उपयोग कर सकता है।

#### उदाहरण: `with` ब्लॉक के अंदर पंजीकरण + बाहर पुनः उपयोग + पंजीकरण न होने पर फ़ॉलबैक

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RegisterFontDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("08-register_font", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— उपयोग: with ब्लॉक के अंदर एक फ़ॉन्ट फ़ाइल पंजीकृत करें; ब्लॉक में बनाया गया Text उस फ़ैमिली नाम का उपयोग कर सकता है ——
        font_file = r"C:\Windows\Fonts\arial.ttf"   # "font_file" पैरामीटर: फ़ॉन्ट फ़ाइल का पथ
        with register_font(font_file):   # "font_file" पैरामीटर
            t1 = Text("Registered: Arial", font="Arial", font_size=44).move_to([0, 0.9, 0])
            win.play(Write(t1), FadeIn(cap("with register_font(arial.ttf): Text(..., font=\"Arial\")", t1)), run_time=0.8)

        # —— ब्लॉक के बाहर वही फ़ैमिली नाम: पहले से फ़ॉन्ट कैश में है, इसलिए यह अभी भी लेआउट होता है ——
        t2 = Text("outside the with-block", font="Arial", font_size=36,
                  color=TEAL).move_to([0, -0.8, 0])
        win.play(Write(t2), FadeIn(cap("same family name outside the block", t2)), run_time=0.8)

        # —— पंजीकरण न करने वाला नियंत्रण मामला: सिस्टम में न मौजूद फ़ैमिली नाम चेतावनी देता है और फ़ॉलबैक करता है ——
        t3 = Text("fallback family", font_size=36, color=GREY_B).move_to([0, -2.2, 0])
        win.play(Write(t3), FadeIn(cap("an unregistered family falls back to the default font", t3)), run_time=0.8)
        win.play(Wait(0.5))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `with register_font(r"C:\Windows\Fonts\arial.ttf"):` के अंदर एक पंक्ति `font="Arial"` के साथ लेआउट की जाती है; `with` ब्लॉक से बाहर निकलने के बाद भी वही फ़ैमिली नाम लेआउट होता है (फ़ॉन्ट कैश इसे पहले से जानता है); अंतिम पंक्ति `font` छोड़ देती है और नियंत्रण के रूप में डिफ़ॉल्ट फ़ॉन्ट का उपयोग करती है—जिससे पता चलता है कि पंजीकृत होने वाली चीज़ फ़ैमिली नाम से फ़ाइल का मैपिंग है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-registerfont.mp4" controls width="560"></video>

> नोट: पंजीकरण **फ़ॉन्ट फ़ाइल के अंदर के फ़ैमिली नाम** से प्रभावी होता है (फ़ाइल नाम से नहीं); `with` ब्लॉक केवल यह प्रभावित करता है कि पंजीकरण कब होता है, बाद के उपयोग को नहीं (यह उसी प्रोसेस में कैश होता है), इसलिए अलग प्रोसेस को फिर से पंजीकरण करना होगा।

---

इन्हें भी देखें: [LaTeX](09-LaTeX.md) · [Typst](10-Typst.md) · [कंटेनर और समूहन](06-Containers-and-Grouping.md)