# कोड ब्लॉक

`Code` स्रोत के एक टुकड़े को **सिंटैक्स-हाइलाइटेड** कोड ब्लॉक में प्रस्तुत करता है (Pygments पर आधारित, 50 रंग योजनाएँ), जिससे स्क्रीन पर कोड दिखाया जा सके। दोनों फ़ंक्शन में से प्रत्येक के लिए एक उदाहरण।

> **इसे बनाने के दो तरीके**: `code_string=` सीधे स्रोत स्ट्रिंग लेता है (हर उदाहरण इसे ही उपयोग करता है), जबकि `code_file=` एक फ़ाइल पथ लेता है (और फ़ाइल को पढ़ता है); दोनों में से एक चुनें। यदि `language` नहीं दिया गया है तो इसे फ़ाइल एक्सटेंशन से अनुमानित किया जाता है, इसलिए स्ट्रिंग निर्माण के साथ इसे स्पष्ट रूप से लिखना सबसे अच्छा है।

## पैरामीटर

### `Code`

```python
def __init__(self, code_file: StrPath | None = None, code_string: str | None = None, language: str | None = None, formatter_style: str | Style = "vim", tab_width: int = 4, add_line_numbers: bool = True, line_numbers_from: int = 1, background: Literal["rectangle", "window"] = "rectangle", background_config: dict | None = None, paragraph_config: dict | None = None) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `code_file` | `str \| Path \| None` | `None` | स्रोत के रूप में एक फ़ाइल पढ़ता है; `code_string` का विकल्प |
| `code_string` | `str \| None` | `None` | सीधे स्रोत स्ट्रिंग देता है (उदाहरण इसे उपयोग करता है; पंक्ति विराम के लिए `\n`, इंडेंट के लिए `\t`) |
| `language` | `str \| None` | `None` | सिंटैक्स हाइलाइटिंग के लिए भाषा का नाम (`"python"`, `"javascript"`…); यदि नहीं दिया गया है तो इसे फ़ाइल एक्सटेंशन से अनुमानित किया जाता है |
| `formatter_style` | `str \| Style` | `"vim"` | रंग योजना; उदाहरण `"vim"` / `"monokai"` उपयोग करता है; विकल्पों के लिए `Code.get_styles_list()` देखें |
| `tab_width` | `int` | `4` | टैब चौड़ाई (एक `\t` कितने अक्षर चौड़ा है); उदाहरण `8` उपयोग करता है |
| `add_line_numbers` | `bool` | `True` | पंक्ति संख्याएँ दिखानी हैं या नहीं |
| `line_numbers_from` | `int` | `1` | पहली पंक्ति संख्या; उदाहरण `10` से शुरू होता है |
| `background` | `"rectangle" \| "window"` | `"rectangle"` | पृष्ठभूमि शैली: `rectangle` एक सपाट रंग खंड है, `window` शीर्षक पट्टी वाली विंडो जैसा दिखता है |
| `background_config` | `dict \| None` | `None` | पृष्ठभूमि आयत को पास-through की गई शैली (जैसे `{"stroke_color": TEAL, "fill_opacity": 0.3}`) |
| `paragraph_config` | `dict \| None` | `None` | आंतरिक `Paragraph` को पास-through किया गया config (जैसे फ़ॉन्ट) |

एक `Code` लौटाता है (एक `VGroup`: पृष्ठभूमि और पाठ की प्रत्येक पंक्ति), जिसे आप पूर्ण रूप से `scale`/`move_to` कर सकते हैं, या अलग-अलग रंगने के लिए पंक्ति के अनुसार उप-ऑब्जेक्ट प्राप्त कर सकते हैं।

#### उदाहरण: language / पंक्ति संख्याएँ / टैब / पृष्ठभूमि शैली / रंग योजना / दोनों config

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CodeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("11-Code", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— code_string + language: डिफ़ॉल्ट tab_width=4, पंक्ति संख्याएँ चालू, rectangle पृष्ठभूमि ——
        c1 = Code(code_string="def f(x):\n    return x ** 2\n\nprint(f(3))",
                  language="python")   # "code_string / language" पैरामीटर
        c1.scale(0.75).move_to([0, 0.9, 0])
        win.play(Write(c1), FadeIn(cap('language="python"', c1)), run_time=0.8)

        # —— tab_width / add_line_numbers / line_numbers_from ——
        c2 = Code(code_string="a = 1\nif a:\n\tprint(a)",
                  language="python", tab_width=8,   # "tab_width" पैरामीटर
                  add_line_numbers=True, line_numbers_from=10)   # "add_line_numbers / line_numbers_from" पैरामीटर
        c2.scale(0.75).move_to([-3.6, -1.9, 0])
        win.play(Write(c2), FadeIn(cap("tab_width=8, line numbers from 10", c2)), run_time=0.7)

        # —— background="window" + formatter_style: विंडो-शैली की पृष्ठभूमि और रंग योजना ——
        c3 = Code(code_string="x = [1, 2, 3]\nprint(sum(x))",
                  language="python", background="window",   # "background" पैरामीटर
                  formatter_style="monokai")   # "formatter_style" पैरामीटर
        c3.scale(0.75).move_to([3.4, -1.9, 0])
        win.play(Write(c3), FadeIn(cap('background="window", style="monokai"', c3)), run_time=0.7)

        # —— background_config / paragraph_config: शैलियाँ पास-through करना ——
        c4 = Code(code_string="s = 'hi'",
                  language="python",
                  background_config={"stroke_color": TEAL, "fill_opacity": 0.3},   # "background_config" पैरामीटर
                  paragraph_config={"font": "monospace"})   # "paragraph_config" पैरामीटर
        c4.scale(0.75).move_to([0, -3.2, 0])
        win.play(Write(c4), run_time=0.6)
        win.play(Wait(0.5))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: Code.get_styles_list —— उपलब्ध रंग योजनाएँ =====
```

यह कोड क्या करता है: चारों कोड ब्लॉक पैरामीटर के एक-एक समूह को प्रदर्शित करते हैं।

- पहला सबसे सादा `language="python"` है (डिफ़ॉल्ट रूप से 4-चौड़े टैब, पंक्ति संख्याएँ चालू, rectangle पृष्ठभूमि)।
- निचला बायाँ `tab_width` को 8 पर सेट करता है और पंक्ति संख्याएँ 10 से शुरू करता है।
- निचला दायाँ `background="window"` को `formatter_style="monokai"` के साथ जोड़ता है, जिससे विंडो-शैली का आधार और गहरी योजना स्पष्ट रूप से दिखती है।
- अंतिम ब्लॉक `background_config` (टील स्ट्रोक, 0.3 फ़िल) और `paragraph_config` (मोनोस्पेस फ़ॉन्ट) दोनों पास करता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-code.mp4" controls width="560"></video>

> नोट: `code_string` के अंदर की पंक्तियों को या तो रिक्त स्थानों से या `\t` से इंडेंट करें—इन्हें मिलाने पर `tab_width` "काम नहीं कर रहा" जैसा लगता है; `background="window"` एक शीर्षक पट्टी जोड़ता है और `rectangle` की तुलना में अधिक ऊँचाई लेता है, इसलिए लेआउट करते समय थोड़ी अतिरिक्त जगह छोड़ें।

### `Code.get_styles_list`

```python
def get_styles_list() -> list[str]:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| (कोई पैरामीटर नहीं) | — | — | हर उपलब्ध रंग-योजना का नाम लौटाता है (वर्तमान में 50, जैसे `vim`, `monokai`, `friendly`…) |

यह एक **classmethod** है: इसे सीधे `Code.get_styles_list()` के रूप में कॉल करें; यह स्ट्रिंग्स की एक सूची लौटाता है, जो बताती है कि `formatter_style` क्या स्वीकार करता है।

#### उदाहरण: पहले 6 की सूची + तीन रंग योजनाओं में वही कोड

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class StylesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("11-Code.get_styles_list", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        styles = Code.get_styles_list()   # "get_styles_list()" विधि: हर उपलब्ध रंग-योजना का नाम लौटाती है
        # —— पहले छह नाम एक-एक करके स्क्रीन पर (जो यह भी दर्शाता है कि सामान्य कुछ से कहीं अधिक हैं) ——
        names = VGroup(*[Text(s, font_size=22, color=GREY_B) for s in styles[:6]])
        names.arrange(DOWN, buff=0.18).move_to([-4.2, 0.4, 0])
        cnt = Text("%d styles" % len(styles), font_size=24, color=TEAL).next_to(names, DOWN, buff=0.4)
        win.play(FadeIn(names), FadeIn(cnt), run_time=0.7)

        # —— तीन शैलियों में वही कोड ब्लॉक, अंतर एक नज़र में देखें ——
        for i, style in enumerate(("vim", "monokai", "friendly")):
            code = Code(code_string="def f(x):\n    return x ** 2",
                        language="python", formatter_style=style)   # "formatter_style" पैरामीटर
            code.scale(0.6).move_to([0.6 + (i % 2) * 3.2, 0.9 - i * 1.9, 0])
            win.play(Write(code), FadeIn(cap(style, code, buff=0.2, size=16)), run_time=0.6)
        win.play(Wait(0.5))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: बाईं ओर `get_styles_list()` से पहले 6 नाम एक कॉलम में कुल संख्या (वर्तमान में 50) के साथ नीचे रखे गए हैं; दाईं ओर वही Python का टुकड़ा तीन `formatter_style`s में प्रस्तुत किया गया है—`vim`, `monokai` और `friendly`—ताकि रंग योजना का अंतर एक नज़र में स्पष्ट हो।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-styles.mp4" controls width="560"></video>

> नोट: `get_styles_list()` जो सूची लौटाता है वह Pygments संस्करण के साथ बदलती है, इसलिए किसी नाम को हार्ड-कोड करने से पहले उसके मौजूद होने की पुष्टि के लिए विधि को एक बार चलाएँ; उदाहरण पूरी स्क्रीन भरने से बचने के लिए केवल पहले 6 दिखाता है।

---

इन्हें भी देखें: [Text](08-Text.md) · [LaTeX](09-LaTeX.md) · [Tables](14-Tables.md)