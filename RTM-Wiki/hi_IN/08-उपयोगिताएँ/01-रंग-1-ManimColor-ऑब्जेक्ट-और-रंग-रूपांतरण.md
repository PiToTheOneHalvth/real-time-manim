# रंग (1): ManimColor ऑब्जेक्ट और रंग रूपांतरण

`ManimColor` Manim का एकीकृत रंग ऑब्जेक्ट है; लगभग हर `color=` / `fill_color=` पैरामीटर इसे सीधे लेता है। यह रंग लिखने के तरीके को लेकर काफ़ी उदार है: रंग-नाम स्ट्रिंग, हेक्स, पूर्णांक और ट्यूपल सभी काम करते हैं।

यह `utils/color/core.py` में रहता है और सब कुछ `from manim import ...` से उपलब्ध है। हाथ से लिखे रंगों के लिए पूर्वनिर्धारित स्थिरांक (`RED`, `BLUE_C`, …) पसंद करें और सीधे इसके साथ केवल तब काम करें जब आपको गणना, ग्रेडिएंट या प्रोग्रामेटिक जनरेशन चाहिए।

इस पृष्ठ के सभी तीन उदाहरण RTM में रेंडर किए गए हैं (RTM में समर्पित रंग मॉड्यूल नहीं है; रंग सामान्य रेंडरिंग के माध्यम से सदिश ज्यामिति के साथ चलते हैं)।

## पैरामीटर

### `ManimColor(value, alpha)`

```python
ManimColor(value: ParsableManimColor | None, alpha: float = 1.0)
```

आंतरिक रूप से यह चार 0-1 फ़्लोट्स `[r, g, b, a]` है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `value` | `ParsableManimColor \| None` | आवश्यक (`None` = शुद्ध काला) | नीचे दी गई तालिका में बताया गया है कि क्या पास किया जा सकता है: एक `ManimColor` स्वयं, एक पूर्वनिर्धारित रंग-नाम स्ट्रिंग, एक हेक्स स्ट्रिंग, एक int, एक int/float ट्यूपल… |
| `alpha` | `float` | `1.0` | अपारदर्शिता 0-1; जब `value` में पहले से 8-अंकीय हेक्स या 4-ट्यूपल है, तो alpha शामिल होता है — **`alpha` फिर से पास करने पर यह ओवरराइड हो जाता है** |

> **रिटर्न**: एक `ManimColor` इंस्टेंस।

**समर्थित `value` रूप (`ParsableManimColor`)**:

| रूप | उदाहरण | विवरण |
| --- | --- | --- |
| `ManimColor` | `ManimColor(RED)` | आंतरिक मान को सीधे पुनः उपयोग करता है |
| पूर्वनिर्धारित रंग-नाम स्ट्रिंग | `"RED"`, `"blue_e"` | केस-असंवेदी; अज्ञात नाम `ValueError` उठाता है |
| हेक्स स्ट्रिंग | `"#FF8800"`, `"0xFF8800"`, `"#F80"`, `"#FF880080"` | 3/4-अंकीय रूप स्वतः विस्तारित होते हैं; 8 अंकों में से अंतिम दो alpha हैं |
| int | `0xFF8800`, `16744448` | `0xRRGGBB` के रूप में व्याख्यायित |
| int ट्यूपल/ऐरे | `(255, 0, 0)`, `np.array([255,0,0])` | 0-255 के रूप में व्याख्यायित |
| float ट्यूपल/ऐरे | `(1.0, 0.0, 0.0)`, `(1.0, 0.0, 0.0, 0.5)` | 0-1 के रूप में व्याख्यायित; 4-ट्यूपल में alpha शामिल |
| ऑब्जेक्ट जिसमें `get_hex()` है | — | इसे कॉल करता है, फिर हेक्स के रूप में पार्स करता है |

**निर्माण के लिए स्टैटिक / क्लास मेथड**:

| सिग्नेचर | अर्थ |
| --- | --- |
| `ManimColor.parse(color, alpha=1.0) -> ManimColor \| list[ManimColor]` | एक रंग → एक `ManimColor`; एक अनुक्रम → `list` (**एक ट्यूपल को अनुक्रम माना जाता है** और तत्व-दर-तत्व पार्स किया जाता है) |
| `ManimColor.from_rgb(rgb, alpha=1.0)` | 3-तत्व RGB से बनाएँ (int या float स्वतः पहचाना जाता है) |
| `ManimColor.from_rgba(rgba)` | 4-तत्व RGBA से बनाएँ |
| `ManimColor.from_hex(hex_str, alpha=1.0)` | `"#XXXXXX"` से बनाएँ |
| `ManimColor.from_hsv(hsv, alpha=1.0)` | `[h, s, v]` से बनाएँ (प्रत्येक 0-1); RTM में परखा गया: **ट्यूपल पास करें** — `list` को int RGB ऐरे के रूप में गलत पार्स किया जाता है और गलत रंग देता है |
| `ManimColor.from_hsl(hsl, alpha=1.0)` | `[h, l, s]` से बनाएँ (प्रत्येक 0-1) |

#### उदाहरण: पाँच `value` रूप और `to_hex`

एक पंक्ति में पाँच ब्लॉक, प्रत्येक अलग `value` रूप से बना; प्रत्येक ब्लॉक के ऊपर स्रोत रूप है और नीचे `to_hex()` आउटपुट। अंतिम ब्लॉक `alpha` पैरामीटर का पारदर्शी प्रभाव भी दर्शाता है।

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorParseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("01-ManimColor", font_size=34, color=YELLOW).to_edge(UP)   #पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखकर दिखाएँ

        vals = [ManimColor("#FF8800"), ManimColor((255, 0, 0)), ManimColor(0x00FF00),   #हेक्स स्ट्रिंग / 0-255 int ट्यूपल / int
                ManimColor("RED"), ManimColor("BLUE", alpha=0.4)]   #पूर्वनिर्धारित रंग नाम / रंग नाम + "alpha" पैरामीटर
        labs = ["'#FF8800'", "(255, 0, 0)", "0x00FF00", "'RED'", "alpha=0.4"]   #स्रोत में प्रत्येक रंग कैसे लिखा गया है
        sw = VGroup(*[Square(side_length=1.0, stroke_width=2).set_fill(c, 1) for c in vals])   #पाँच रंग ब्लॉक, 0.9 अपारदर्शी भराव
        sw.arrange(RIGHT, buff=0.5).move_to(UP * 0.55)   #एक पंक्ति में बाएँ से दाएँ व्यवस्थित करें
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.18)
                       for s, m in zip(labs, sw)])   #प्रत्येक ब्लॉक के ऊपर: value कैसे लिखा गया है
        hx = VGroup(*[Text(c.to_hex(), font_size=16, color=WHITE).next_to(m, DOWN, buff=0.18)
                      for c, m in zip(vals, sw)])   #प्रत्येक ब्लॉक के नीचे: to_hex() परिणाम
        hint = Text("to_hex() -> '#RRGGBB'", font_size=22, color=YELLOW).to_edge(DOWN)   #नोट करें कि निचली पंक्ति to_hex से आती है
        self.add(sw, src, hx, hint)   #ब्लॉक, दोनों लेबल पंक्तियाँ और संकेत दृश्य में जोड़ें
        win.play(FadeIn(sw), run_time=1.2)   #ब्लॉकों की पूरी पंक्ति फ़ेड इन होती है
        win.play(FadeIn(src), FadeIn(hx), run_time=1.2)   #स्रोत-रूप और हेक्स-परिणाम पंक्तियाँ फ़ेड इन होती हैं
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: पाँच ब्लॉक एक हेक्स स्ट्रिंग, एक `0-255` int ट्यूपल, एक int, एक रंग-नाम स्ट्रिंग, और एक रंग नाम + `alpha=0.4` से बनाए जाते हैं, और एक पंक्ति में रखे जाते हैं।

ऊपरी पंक्ति यह दर्शाती है कि प्रत्येक ब्लॉक स्रोत में कैसे लिखा गया है; निचली पंक्ति वह `#RRGGBB` है जो `to_hex()` वापस प्रिंट करता है — एक ही रंग के दोनों निरूपण एक-दूसरे के साथ संरेखित होते हैं।

अंतिम ब्लॉक काली पृष्ठभूमि पर स्पष्ट रूप से गहरा दिखता है क्योंकि `alpha=0.4` है — यह प्रमाण है कि अपारदर्शिता ने प्रभाव डाला।

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-parse.mp4" controls width="560"></video>

> नोट:
>
> - `alpha` पैरामीटर `value` के अंदर किसी भी alpha से टकराता है: `ManimColor("#FF880080")` में `80` पहले से alpha है, इसलिए `alpha=0.9` लिखने पर यह उसे ओवरराइड कर देता है।
> - रंग नाम केस-असंवेदी हैं (`"RED"`, `"blue_e"` दोनों काम करते हैं); गलत नाम सीधे `ValueError` उठाता है।

### `ManimColor.to_hex(with_alpha)`

```python
ManimColor.to_hex(with_alpha: bool = False) -> str
```

आउटपुट ऊपरी-केस `"#RRGGBB"` देता है; प्रिंट / config लिखने / लॉगिंग के समय सबसे आम रूपांतरण। **रिटर्न** `str`। इसका दृश्य प्रभाव पिछले उदाहरण में समाहित है — प्रत्येक ब्लॉक के नीचे की पंक्ति इसका आउटपुट है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `with_alpha` | `bool` | `False` | `False` 6-अंकीय `#RRGGBB` आउटपुट करता है; `True` 8-अंकीय `#RRGGBBAA` आउटपुट करता है |

### `ManimColor.darker` / `ManimColor.lighter`

```python
ManimColor.darker(blend: float = 0.2) -> Self
ManimColor.lighter(blend: float = 0.2) -> Self
```

`darker` गहरे रंग के लिए `BLACK` की ओर इंटरपोलेट करता है; `lighter` चमकीले रंग के लिए `WHITE` की ओर (पूरी तरह सममित उपयोग)। **नया ऑब्जेक्ट लौटाता है, मूल को अपरिवर्तित छोड़ता है**, अपारदर्शिता सुरक्षित रहती है। एक ही ह्यू में रंग-छटाएँ बनाने का सबसे आसान तरीका (हेडर / सेल / छाया)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `blend` | `float` | `0.2` | `darker`: 0 = अपरिवर्तित, 1 = शुद्ध काला; `lighter`: 0 = अपरिवर्तित, 1 = शुद्ध सफ़ेद। 0-1 का कोई भी फ़्लोट काम करता है |

> **रिटर्न**: एक नया `ManimColor` (मूल अछूता रहता है)।

#### उदाहरण: एक ही ह्यू के भीतर रंग-छटाएँ

`RED` से शुरू करके दो कदम चमकीले और दो कदम गहरे, बीच में मूल रखा हुआ — सफ़ेद / काले की ओर ग्रेडिएंट एक नज़र में स्पष्ट है।

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorDepthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("01-darker-lighter", font_size=34, color=YELLOW).to_edge(UP)   #पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखकर दिखाएँ

        base = ManimColor("RED")   #आधार रंग: पूर्वनिर्धारित नाम "RED"
        cols = [base.lighter(0.6), base.lighter(0.3), base,   #सफ़ेद की ओर दो कदम + मूल
                base.darker(0.3), base.darker(0.6)]   #काले की ओर दो कदम
        labs = ["lighter(0.6)", "lighter(0.3)", "'RED'", "darker(0.3)", "darker(0.6)"]   #प्रत्येक ब्लॉक कहाँ से आया है
        sw = VGroup(*[Square(side_length=1.1, stroke_width=2).set_fill(c, 1) for c in cols])   #पाँच रंग ब्लॉक
        sw.arrange(RIGHT, buff=0.45).move_to(UP * 0.55)   #एक पंक्ति में बाएँ से दाएँ व्यवस्थित करें
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.2)
                       for s, m in zip(labs, sw)])   #प्रत्येक ब्लॉक के ऊपर blend कॉल लेबल करें
        note = Text("new object, original unchanged", font_size=20, color=YELLOW).to_edge(DOWN)   #"नया ऑब्जेक्ट लौटाता है" पर ज़ोर दें
        self.add(sw, src, note)   #ब्लॉक, लेबल और नोट दृश्य में जोड़ें
        win.play(FadeIn(sw), run_time=1.2)   #ब्लॉकों की पूरी पंक्ति फ़ेड इन होती है
        win.play(FadeIn(src), FadeIn(note), run_time=1.2)   #लेबल और नोट फ़ेड इन होते हैं
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: `ManimColor("RED")` को आधार बनाकर, बाएँ के दो ब्लॉक `lighter(0.6)` / `lighter(0.3)` हैं (और बायाँ वाला हल्के गुलाबी के अधिक निकट), बीच वाला मूल स्वयं है, और दाएँ के दो ब्लॉक `darker(0.3)` / `darker(0.6)` हैं (और दायाँ वाला गहरे लाल के अधिक निकट)। बीच का ब्लॉक शुद्ध लाल रहता है, यह दिखाते हुए कि ये मेथड **नया ऑब्जेक्ट लौटाते हैं** और `base` को स्वयं कभी नहीं बदलते।

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-depth.mp4" controls width="560"></video>

> नोट:
>
> - 1 से ऊपर या 0 से नीचे `blend` त्रुटि नहीं देता, बल्कि 0/1 अंतिम-बिंदु प्रभावों तक सीमित (clamp) कर दिया जाता है।
> - `darker` / `lighter` केवल रंग बदलते हैं, अपारदर्शिता नहीं: alpha वाले रंग की भी रंगत बदलती है, उसकी अपारदर्शिता जैसी थी वैसी रहती है।

### `color_gradient(reference_colors, length_of_output)`

```python
color_gradient(reference_colors: Iterable[ParsableManimColor], length_of_output: int) -> list[ManimColor]
```

संदर्भ रंगों की सूची को समान रूप से `length_of_output` रंगों में विस्तारित करता है (आसन्न स्टॉप के बीच रैखिक इंटरपोलेशन); इसे हीट बार, रंग मापक्रम और `VGroup` को एक-एक करके रंगने के लिए उपयोग करें। **रिटर्न** `list[ManimColor]`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `reference_colors` | `Iterable[ParsableManimColor]` | आवश्यक | संदर्भ रंग (≥1; एकल वाला आउटपुट भरने के लिए प्रतिलिपित होता है); कोई भी पार्स करने योग्य रंग काम करता है |
| `length_of_output` | `int` | आवश्यक | आउटपुट रंगों की संख्या (`0` खाली सूची लौटाता है); कोई भी गैर-ऋणात्मक int काम करता है |

#### उदाहरण: वही संदर्भ रंग, दो `length_of_output`

तीन संदर्भ रंग `RED → YELLOW → BLUE` 6 और 14 रंगों के दो रैंप में विस्तारित होते हैं; केवल संख्या भिन्न है।

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorGradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("01-color_gradient", font_size=34, color=YELLOW).to_edge(UP)   #पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखकर दिखाएँ

        ramp6 = color_gradient([RED, YELLOW, BLUE], 6)   #तीन संदर्भ रंगों को 6 में विस्तारित करें
        sq6 = VGroup(*[Square(side_length=0.7, stroke_width=1).set_fill(c, 1) for c in ramp6])   #6 बड़े रंग ब्लॉक
        sq6.arrange(RIGHT, buff=0.08).move_to(UP * 1.0)   #मोटे रैंप में व्यवस्थित करें
        lab6 = Text("color_gradient([RED, YELLOW, BLUE], 6)", font_size=17, color=GREY_B)
        lab6.next_to(sq6, UP, buff=0.25)   #मोटे रैंप के ऊपर कॉल लेबल करें

        ramp14 = color_gradient([RED, YELLOW, BLUE], 14)   #वही संदर्भ रंग 14 में विस्तारित
        sq14 = VGroup(*[Square(side_length=0.45, stroke_width=1).set_fill(c, 1) for c in ramp14])   #14 छोटे रंग ब्लॉक
        sq14.arrange(RIGHT, buff=0.05).move_to(DOWN * 0.7)   #पतले रैंप में व्यवस्थित करें
        lab14 = Text("color_gradient([RED, YELLOW, BLUE], 14)", font_size=17, color=GREY_B)
        lab14.next_to(sq14, UP, buff=0.22)   #पतले रैंप के ऊपर कॉल लेबल करें
        note = Text("same reference colors, different length_of_output", font_size=19,
                    color=YELLOW).to_edge(DOWN)   #दोनों पंक्तियाँ केवल संख्या में भिन्न हैं
        win.play(FadeIn(sq6), FadeIn(lab6), run_time=1.2)   #coarse bar first
        win.play(FadeIn(sq14), FadeIn(lab14), FadeIn(note), run_time=1.2)   #fine bar and note next
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: वही संदर्भ रंग `[RED, YELLOW, BLUE]` दो बार `color_gradient` से गुज़रते हैं — ऊपर 6-सेल की पंक्ति और नीचे 14-सेल की पंक्ति, दोनों लाल से पीले होते हुए नीले तक। संदर्भ रंग अपरिवर्तित रहते हैं और केवल `length_of_output` बदलता है, इसलिए केवल नमूनाकरण घनत्व बदलता है: अधिक सेल का अर्थ महीन रंग कदम, इसलिए हीट बार के लिए जितनी चिकनाई चाहिए उतनी बड़ी संख्या चुनें।

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-gradient.mp4" controls width="560"></video>

> नोट: `color_gradient` एक **मॉड्यूल-स्तरीय फ़ंक्शन** है (`from manim import color_gradient`); इसी नाम की मेथड `ManimColor.gradient(...)` सीधे `NotImplementedError` उठाती है — इन्हें न मिलाएँ।

प्रदर्शित नहीं: `ManimColor.parse` / `from_rgb` / `from_rgba` / `from_hex` / `from_hsv` / `from_hsl` — ये सभी छह निर्माण शॉर्टकट हैं जिनके रंग `ManimColor(...)` को सीधे कॉल करने से बिट-समान होते हैं (उदाहरण 1 पहले से अंतिम परिणाम कवर करता है), इसलिए अलग क्लिप से कोई अतिरिक्त जानकारी नहीं मिलती।

`to_hex(with_alpha=True)` बस दो और alpha अंक प्रिंट करता है और इसका भी स्वतंत्र दृश्य नहीं है; `alpha` और 8-अंकीय हेक्स में से कौन जीतता है यह केवल संख्याओं में दिखता है, और उदाहरण 1 का पारदर्शी ब्लॉक पहले से दृश्य निष्कर्ष दे देता है।

---

इन्हें भी देखें: [उन्नत रंग](01b-रंग-2-इंटरपोलेशन-और-मॉड्यूल-स्तरीय-टूल्स.md) | [Rate Functions](02-रेट-फ़ंक्शन.md)
