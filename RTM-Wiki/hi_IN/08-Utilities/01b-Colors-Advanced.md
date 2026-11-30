# रंग (2): इंटरपोलेशन और मॉड्यूल-स्तरीय टूल्स

[Colors](01-Colors.md) से आगे बढ़ते हुए: `ManimColor` के लिए दो-रंग इंटरपोलेशन, प्रति-चैनल विधियों की एक त्वरित तालिका, और इंटरपोलेशन / औसत / यादृच्छिक रंग चयन के साथ रंग↔float रूपांतरण फ़ंक्शनों का एक समूह, जो सभी `from manim import ...` के ज़रिए उपलब्ध हैं। इस पृष्ठ के दोनों उदाहरण RTM में रेंडर किए गए हैं (यादृच्छिक-रंग वाला उदाहरण एक निश्चित seed का उपयोग करता है ताकि दोनों इंजन एक ही रंग बनाएँ)।

## पैरामीटर

### `ManimColor.interpolate`

```python
ManimColor.interpolate(other: Self, alpha: float) -> Self
```

RGBA स्थान में रैखिक इंटरपोलेशन: `alpha=0` स्वयं है, `alpha=1` `other` है; ग्रेडिएंट, मान-चालित रंगाई और एनिमेटेड रंग संक्रमण सभी इसी पर निर्भर हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `other` | `ManimColor` | required | लक्ष्य रंग; कोई भी पार्स करने योग्य रंग चलेगा |
| `alpha` | `float` | required | इंटरपोलेशन स्थिति 0-1; 0 = स्वयं, 1 = लक्ष्य, बीच में रैखिक |

> **रिटर्न**: एक नया `ManimColor` (मूल अपरिवर्तित रहता है)।

#### उदाहरण: नौ-चरणीय `RED → BLUE` इंटरपोलेशन बैंड

`alpha` को 0 से 1 तक 9 चरणों में समान रूप से बाँटा जाता है और ब्लॉक-दर-ब्लॉक प्रकाशित किया जाता है; बीच वाला ब्लॉक मॉड्यूल-स्तरीय `interpolate_color(...)` रूप पर स्विच होता है — उसका रंग `interpolate` के बिट-दर-बिट समान है।

```python
from real_time_manim import Scene, Square, Text, VGroup, ManimColor, interpolate_color, \
    RED, BLUE, YELLOW, WHITE, GREY_B, UP, DOWN, RIGHT, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorInterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("01b-interpolate", font_size=34, color=YELLOW).to_edge(UP)   #पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   #शीर्षक लिखकर दिखाएँ

        cols = [RED.interpolate(BLUE, i / 8) for i in range(9)]   #alpha को 0 से 1 तक 9 चरणों में समान रूप से बाँटा गया
        sq = VGroup(*[Square(side_length=0.85, stroke_width=1).set_fill(c, 1) for c in cols])   #9 रंग ब्लॉक
        sq.arrange(RIGHT, buff=0.12).move_to(UP * 0.55)   #बाएँ से दाएँ एक इंटरपोलेशन बैंड में व्यवस्थित करें
        sq[4].set_fill(interpolate_color(RED, BLUE, 0.5), 1)   #बीच वाला ब्लॉक फ़ंक्शन रूप पर स्विच होता है; रंग interpolate के बिट-दर-बिट समान
        lab = Text("RED.interpolate(BLUE, i / 8)", font_size=18, color=GREY_B)
        lab.next_to(sq, UP, buff=0.3)   #बैंड के ऊपर कॉल को लेबल करें
        l0 = Text("alpha=0  RED", font_size=16, color=GREY_B).next_to(sq[0], DOWN, buff=0.22)   #बायाँ सिरा = स्वयं
        l1 = Text("alpha=1  BLUE", font_size=16, color=GREY_B).next_to(sq[-1], DOWN, buff=0.22)   #दायाँ सिरा = लक्ष्य रंग
        lm = Text("interpolate_color(RED, BLUE, 0.5)", font_size=16, color=WHITE)
        lm.next_to(sq[4], DOWN, buff=0.55)   #बीच वाला ब्लॉक = फ़ंक्शन रूप के समान परिणाम
        self.add(lab, l0, l1, lm)   #लेबल पहले दृश्य में जोड़ें (ब्लॉक बाद में एक-एक करके फ़ेड इन होंगे)
        for m in sq:   #बढ़ते alpha में ब्लॉक-दर-ब्लॉक फ़ेड इन करें ताकि रंग परिवर्तन दिखे
            win.play(FadeIn(m), run_time=0.12)
        win.play(FadeIn(lab), FadeIn(l0), FadeIn(l1), FadeIn(lm), run_time=0.5)   #तीनों लेबल फ़ेड इन होते हैं
        win.play(Wait(0.6))   #0.6s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: नौ ब्लॉक लाल से नीले तक `alpha = 0, 1/8, …, 1` पर एक-एक करके प्रकाशित होते हैं; बीच वाले ब्लॉक को जानबूझकर `interpolate_color(RED, BLUE, 0.5)` के रूप में फिर से लिखा गया है — कोई रंग अंतर दिखाई नहीं देता, जिससे सिद्ध होता है कि दोनों रूप एक ही परिणाम देते हैं। बाएँ सिरे पर `alpha=0` (मूल) और दाएँ सिरे पर `alpha=1` (लक्ष्य) का लेबल है, जो दर्शाता है कि इंटरपोलेशन एक बार में एक खाँचा पार करता है।

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-interpolate.mp4" controls width="560"></video>

> नोट: `interpolate` **RGBA** स्थान में इंटरपोलेट करता है — जब दोनों सिरों की अपारदर्शिता भिन्न हो, तो बीच का `alpha` भी रैखिक रूप से खिसकता है; केवल रंग बदलना हो और अपारदर्शिता नहीं, तो इसे `opacity(...)` के साथ जोड़ें।

### अन्य अक्सर उपयोग होने वाली `ManimColor` विधियाँ (त्वरित तालिका)

ऑपरेटर `+ - * / // % **`, `~color`, `int()`, `color[i]` और `==` (इंडेक्सिंग और तुलना) समर्थित हैं; "कवर" चिह्नित प्रविष्टियाँ नीचे दिए दोनों उदाहरणों में आती हैं।

| सिग्नेचर | आवृत्ति | अर्थ |
| --- | --- | --- |
| `to_rgb() -> FloatRGB` | 🟡 | 3 float 0-1 |
| `to_int_rgb() -> IntRGB` | ⚪ | 3 int 0-255 |
| `to_rgba() -> FloatRGBA` | 🟡 | 4 float 0-1 (alpha सहित) |
| `to_int_rgba() -> IntRGBA` | ⚪ | 4 int 0-255 |
| `to_rgba_with_alpha(alpha) -> FloatRGBA` | ⚪ | भिन्न alpha वाला RGBA ऐरे |
| `to_int_rgba_with_alpha(alpha) -> IntRGBA` | ⚪ | वही, int रूप में |
| `to_integer() -> int` | ⚪ | `0xRRGGBB` int (alpha छोड़ देता है) |
| `to_hsv() -> FloatHSV` | 🟡 | `[h, s, v]`, प्रत्येक 0-1 |
| `to_hsl() -> FloatHSL` | ⚪ | `[h, l, s]`, प्रत्येक 0-1 |
| `invert(with_alpha=False) -> Self` | 🟡 | प्रति-चैनल रैखिक व्युत्क्रमण (नया ऑब्जेक्ट लौटाता है) — **उदाहरण 2 में दिखाया गया** |
| `opacity(opacity) -> Self` | 🟡 | केवल alpha बदलता है, रंग रखता है — **उदाहरण 2 में दिखाया गया** |
| `contrasting(threshold=0.5, light=None, dark=None) -> Self` | 🟡 | चमक के आधार पर किसी जोड़ी में से अधिक पठनीय लौटाता है (डिफ़ॉल्ट रूप से सफ़ेद/काला) — गहरे बैकग्राउंड पर सफ़ेद टेक्स्ट, हल्के बैकग्राउंड पर काला टेक्स्ट — **उदाहरण 2 में दिखाया गया** |
| `into(class_type) -> Self` | ⚪ | किसी अन्य रंग-स्थान क्लास (जैसे `HSV`) में बदलें, आंतरिक मान अपरिवर्तित |
| `gradient(colors, length)` | ⚪ | **`NotImplementedError` उठाता है** — इसके बजाय मॉड्यूल-स्तरीय `color_gradient` का उपयोग करें |
| `ManimColorDType` | ⚪ | आंतरिक float dtype, केवल numpy-स्तरीय कार्य के लिए |

### `interpolate_color` / `average_color` / `random_color` / `random_bright_color`

```python
interpolate_color(color1: ManimColorT, color2: ManimColorT, alpha: float) -> ManimColorT
average_color(*colors: ParsableManimColor) -> ManimColor
random_color() -> ManimColor
random_bright_color() -> ManimColor
```

रंग-चयन फ़ंक्शन अपना-अपना काम करते हैं:

- `interpolate_color(c1, c2, alpha)` `c1.interpolate(c2, alpha)` का फ़ंक्शन रूप है, जो `lambda` के लिए सुविधाजनक है;
- `average_color(*colors)` बीच वाले रंग के लिए प्रति-चैनल औसत निकालता है (**alpha की उपेक्षा करता है**; परिणाम की अपारदर्शिता 1.0);
- `random_color()` पूरे Manim पैलेट में से एक रंग यादृच्छिक रूप से चुनता है;
- `random_bright_color()` एक यादृच्छिक रंग है जो आधा `WHITE` के साथ मिलाया गया है (**महँगा** — इसे किसी लूप के अंदर बड़ी संख्या में न कॉल करें)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `color1` / `color2` | `ManimColor` | required | इंटरपोलेशन के दोनों सिरे; कोई भी पार्स करने योग्य रंग चलेगा |
| `alpha` | `float` | required | `0` = color1, `1` = color2 |
| `*colors` | `ParsableManimColor` | required | औसत निकालने के लिए रंग (≥1) |

> **रिटर्न**: एक `ManimColor`।

#### उदाहरण: रंग-चयन फ़ंक्शन और तीन इंस्टेंस विधियाँ एक साथ

तीन पंक्तियाँ, प्रत्येक एक समूह दर्शाती है:

- पहली पंक्ति में तीन रंग-चयन फ़ंक्शन हैं (औसत / यादृच्छिक / चमकीला यादृच्छिक, यादृच्छिक भाग `random.seed(7)` द्वारा स्थिर);
- दूसरी पंक्ति में `invert()` / `opacity(0.35)` हैं;
- तीसरी पंक्ति वह टेक्स्ट रंग है जो `contrasting()` गहरे और हल्के पैनलों पर स्वतः चुनता है।

```python
import random

from real_time_manim import Scene, Square, Rectangle, Text, VGroup, ManimColor, \
    average_color, random_color, random_bright_color, RED, BLUE, YELLOW, \
    WHITE, GREY_B, UP, DOWN, LEFT, RIGHT, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorHelpersDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("01b-ColorHelpers", font_size=34, color=YELLOW).to_edge(UP)   #पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   #शीर्षक लिखकर दिखाएँ

        random.seed(7)   #random seed स्थिर करें ताकि हर रन (किसी भी इंजन पर) एक ही रंग बनाए
        # —— पंक्ति 1: तीन रंग-चयन फ़ंक्शन ——
        gen = [average_color(RED, BLUE), random_color(), random_bright_color()]   #औसत / यादृच्छिक / चमकीला यादृच्छिक
        glab = ["average_color(RED, BLUE)", "random_color()", "random_bright_color()"]
        gsw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in gen])
        gsw.arrange(RIGHT, buff=1.2).move_to(UP * 1.7)   #एक पंक्ति में तीन ब्लॉक, लेबल के लिए जगह छोड़कर
        gt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(glab, gsw)])   #प्रत्येक ब्लॉक के नीचे फ़ंक्शन का नाम
        gh = VGroup(*[Text(c.to_hex(), font_size=15, color=WHITE).next_to(m, UP, buff=0.18)
                      for c, m in zip(gen, gsw)])   #प्रत्येक ब्लॉक के ऊपर hex परिणाम
        # —— पंक्ति 2: तीन इंस्टेंस विधियाँ ——
        src = ManimColor("RED")
        meth = [src, src.invert(), src.opacity(0.35)]   #मूल / प्रति-चैनल व्युत्क्रमण / केवल alpha बदलना
        mlab = ["'RED'", "invert()", "opacity(0.35)"]
        msw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in meth])
        msw.arrange(RIGHT, buff=1.2).move_to(DOWN * 0.35)   #एक पंक्ति में तीन ब्लॉक
        mt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(mlab, msw)])   #प्रत्येक ब्लॉक के नीचे विधि का नाम
        # —— पंक्ति 3: contrasting एक पठनीय टेक्स्ट रंग चुनता है ——
        dark = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#333333", 1)
        dark.set_stroke(GREY_B, 1).move_to(LEFT * 2.1 + DOWN * 2.5)   #गहरा बैकिंग पैनल
        dtx = Text("dark bg -> white text", font_size=20,
                   color=ManimColor("#333333").contrasting()).move_to(dark)   #गहरे पैनल पर सफ़ेद टेक्स्ट चुनता है
        lite = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#DDDDDD", 1)
        lite.set_stroke(GREY_B, 1).move_to(RIGHT * 2.1 + DOWN * 2.5)   #हल्का बैकिंग पैनल
        ltx = Text("light bg -> black text", font_size=20,
                   color=ManimColor("#DDDDDD").contrasting()).move_to(lite)   #हल्के पैनल पर काला टेक्स्ट चुनता है
        self.add(gt, gh, mt)   #लेबल पहले जोड़े जाते हैं
        win.play(FadeIn(gsw), FadeIn(gt), FadeIn(gh), run_time=0.6)   #पंक्ति 1 के ब्लॉक और लेबल
        win.play(FadeIn(msw), FadeIn(mt), run_time=0.6)   #पंक्ति 2 के ब्लॉक और लेबल
        win.play(FadeIn(VGroup(dark, dtx, lite, ltx)), run_time=0.6)   #पंक्ति 3 के कंट्रास्ट पैनल
        win.play(Wait(0.6))   #0.6s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: तीन पंक्तियाँ, प्रत्येक एक समूह दर्शाती है।

- पहली पंक्ति के तीन ब्लॉक हैं "लाल-नीला औसत" (गुलाबी-बैंगनी), `random_color()` द्वारा चुना गया रंग, और वह हल्का रंग जो `random_bright_color()` सफ़ेद के साथ आधा मिलाकर बनाता है; प्रत्येक ब्लॉक के ऊपर उसका `to_hex()` है।
- दूसरी पंक्ति शुद्ध लाल से शुरू होती है: `invert()` सियान-नीला पूरक देता है, `opacity(0.35)` पारदर्शी लाल देता है (काले बैकग्राउंड पर गहरा लाल)।
- तीसरी पंक्ति के दो पैनल गहरे और हल्के हैं, और `contrasting()` उनके लिए सफ़ेद और काला टेक्स्ट चुनता है — "गहरा बैकग्राउंड, सफ़ेद टेक्स्ट; हल्का बैकग्राउंड, काला टेक्स्ट" का एक-पंक्ति समाधान।

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-helpers.mp4" controls width="560"></video>

> नोट:
>
> - `random_color()` / `random_bright_color()` Python की वैश्विक random स्थिति का उपयोग करते हैं, इसलिए **हर रन में रंग भिन्न होते हैं** — उदाहरण के आरंभ में `random.seed(7)` इसलिए है ताकि दोनों इंजन और हर रेंडर एक ही रंग बनाएँ; वास्तविक परियोजनाओं में seed स्वयं नियंत्रित करना याद रखें।
> - `random_bright_color()` आधिकारिक रूप से "महँगा" चिह्नित है — इसे बड़े लूप में न डालें।

### अन्य रंग मॉड्यूल टूल्स

| सिग्नेचर | अर्थ |
| --- | --- |
| `color_to_rgb(color) -> FloatRGB` | कोई भी पार्स करने योग्य रंग → 3 float 0-1 |
| `color_to_rgba(color, alpha=1.0) -> FloatRGBA` | → 4 float 0-1 |
| `color_to_int_rgb(color) -> IntRGB` | → 3 int 0-255 |
| `color_to_int_rgba(color, alpha=1.0) -> IntRGBA` | → 4 int 0-255 |
| `rgb_to_color(rgb) -> ManimColor` | 3-ऐरे → रंग |
| `rgba_to_color(rgba) -> ManimColor` | 4-ऐरे → रंग |
| `rgb_to_hex(rgb) -> str` | 3-ऐरे → `"#RRGGBB"` |
| `hex_to_rgb(hex_code) -> FloatRGB` | `"#RRGGBB"` → 3 float |
| `invert_color(color) -> ManimColor` | `color.invert()` का फ़ंक्शन रूप |
| `get_shaded_rgb(rgb, point, unit_normal_vect, light_source) -> FloatRGB` | प्रकाश स्रोत की तुलना में सतह के अभिविन्यास से छाया (कस्टम 3D शेडिंग) |
| `HSV` | `HSV([h, s, v], alpha=1.0)` जिसमें पढ़ने/लिखने योग्य attr `hue/saturation/value` (उपनाम `h/s/v`); `RGBA` एक `ManimColor` उपनाम है |
| `RandomColorGenerator(seed=None, sample_colors=None)` + `.next() -> ManimColor` | seed-योग्य रंग जनरेटर; `sample_colors` उम्मीदवार पैलेट को सीमित करता है |

प्रदर्शित नहीं: `to_rgb` / `to_int_rgb` / `to_rgba` / `to_int_rgba` / `to_rgba_with_alpha` / `to_integer` / `to_hsv` / `to_hsl` / `into` — ये सभी मान-पठन / निरूपण-परिवर्तन हैं जो संख्याएँ लौटाते हैं और कोई दृश्य उत्पन्न नहीं करते।

`ManimColor.gradient` — हमेशा `NotImplementedError` उठाता है; इसके बजाय `color_gradient` का उपयोग करें।

`color_to_*` / `rgb_to_*` / `hex_to_rgb` / `invert_color` / `get_shaded_rgb` / `HSV` / `RGBA` / `RandomColorGenerator` — उदाहरणों में पहले से दिखाई गई संगत विधियों के बिट-दर-बिट समतुल्य (`RandomColorGenerator(seed=...)` बस एक नियंत्रणीय `random_color()` है), इसलिए अलग क्लिप में कोई नई जानकारी नहीं।

---

इन्हें भी देखें: [Colors](01-Colors.md) | [Rate Functions](02-Rate-Functions.md)