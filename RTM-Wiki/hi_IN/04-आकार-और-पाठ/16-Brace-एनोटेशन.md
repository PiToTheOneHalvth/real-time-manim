# Brace एनोटेशन

"किसी ऑब्जेक्ट के पास ब्रेस + कैप्शन खींचना" के लिए एनोटेशन परिवार: `mobject/svg/brace.py` में परिभाषित; मैनुअल प्रविष्टि `BraceText` है (कोई `BraceWithText` नहीं है)। प्रत्येक क्लास के लिए एक उदाहरण, और प्रत्येक उदाहरण उस क्लास के प्रत्येक **सेट करने योग्य पैरामीटर** को एक बार बदलता है।

> **`get_text` / `get_tex` के kwargs केवल `put_at_tip` को जाते हैं**: `Brace.get_text(*text, **kwargs)` के अंदर सभी `**kwargs` `put_at_tip(mob, **kwargs)` को दिए जाते हैं (जो अंततः `mob.next_to(..., **kwargs)` बनता है), इसलिए `get_text("x", font_size=20)` / `get_tex("x", font_size=20)` `TypeError: Mobject.next_to got an unexpected keyword argument 'font_size'` उठाते हैं।
> फ़ॉन्ट आकार/रंग **ऑब्जेक्ट वापस मिलने के बाद** सेट करना होगा: `lbl = br.get_text("x"); lbl.scale(0.6).set_color(GREY)`; केवल `next_to` पैरामीटर जैसे `buff` और `aligned_edge` सीधे पास किए जा सकते हैं।

## पैरामीटर

### `Brace`

```python
def __init__(self, mobject: Mobject, direction: Vector3DLike = DOWN, buff: float = 0.2, sharpness: float = 2, stroke_width: float = 0, fill_opacity: float = 1.0, background_stroke_width: float = 0, background_stroke_color: ParsableManimColor = BLACK, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | required | एनोटेट किया गया ऑब्जेक्ट (ब्रेस अपने आप इसकी स्थिति और लंबाई ले लेता है) |
| `direction` | `array-like` | `DOWN` | ब्रेस की दिशा; उदाहरण चारों दिशाएँ `DOWN`/`UP`/`LEFT`/`RIGHT` बनाता है |
| `buff` | `float` | `0.2` | ऑब्जेक्ट से दूरी; उदाहरण `0.9` की तुलना डिफ़ॉल्ट से करता है |
| `sharpness` | `float` | `2` | कोना कितना तीखा है; उदाहरण `6` इस्तेमाल करता है (अधिक तीखी टिप, अधिक तीव्र संक्रमण) |
| `stroke_width` | `float` | `0` | स्ट्रोक चौड़ाई; उदाहरण `2` इस्तेमाल करता है |
| `fill_opacity` | `float` | `1.0` | फ़िल अपारदर्शिता; उदाहरण `0.5` इस्तेमाल करता है |
| `background_stroke_width` | `float` | `0` | बैकग्राउंड स्ट्रोक चौड़ाई; उदाहरण `10` इस्तेमाल करता है (मोटा बाहरी रिंग) |
| `background_stroke_color` | `ManimColor` | `BLACK` | बैकग्राउंड स्ट्रोक रंग; उदाहरण `RED` इस्तेमाल करता है |

मेथड्स: `get_text(*text, **kwargs)` (टिप पर एक `Tex` रखता है और उसे लौटाता है), `get_tex(*tex, **kwargs)` (वही, लेकिन `MathTex` के साथ), `put_at_tip(mob, use_next_to=True, **kwargs)`, `get_tip()` (टिप निर्देशांक), `get_direction()` (दिशा वेक्टर)।

#### उदाहरण: चारों दिशाएँ / `buff` + `sharpness` / स्ट्रोक और फ़िल / पाँच मेथड्स

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("16-Brace", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— दिशा: ब्रेस ऑब्जेक्ट की किस ओर है ——
        group = VGroup()
        for i, (d, name) in enumerate([(DOWN, "DOWN"), (UP, "UP"), (LEFT, "LEFT"), (RIGHT, "RIGHT")]):   # "direction" पैरामीटर
            sq = Square(side_length=1.2, color=BLUE).move_to([-4.8 + i * 3.2, 1.1, 0])
            br = Brace(sq, direction=d, color=GREEN)   # "mobject / direction" पैरामीटर
            lbl = br.get_text(name, buff=0.06)   # "get_text" मेथड: kwargs केवल put_at_tip को जाते हैं (यानी next_to का buff)
            lbl.scale(0.55).set_color(GREY_B)   # Tex का फ़ॉन्ट आकार/रंग बाद में सेट करना होगा (get_text वे kwargs नहीं लेता)
            group.add(sq, br, lbl)
            win.play(Create(sq), GrowFromCenter(br), FadeIn(lbl), run_time=0.45)   # चारों दिशाएँ एक के बाद एक दिखाई देती हैं
        win.play(FadeOut(group), run_time=0.3)

        # —— buff / sharpness: ऑब्जेक्ट से दूरी, कोने की तीक्ष्णता ——
        sq2 = Square(side_length=1.4, color=BLUE).move_to([-2.0, 0.6, 0])
        br2 = Brace(sq2, direction=DOWN, buff=0.9, sharpness=6, color=ORANGE)   # "buff / sharpness" पैरामीटर
        lbl2 = br2.get_text("buff=0.9  sharpness=6")   # "get_text" मेथड
        lbl2.scale(0.6).set_color(GREY_B)
        win.play(Create(sq2), GrowFromCenter(br2), FadeIn(lbl2), run_time=0.6)
        win.play(FadeOut(sq2), FadeOut(br2), FadeOut(lbl2), run_time=0.25)

        # —— stroke_width / fill_opacity / background_stroke_width / background_stroke_color ——
        ln = Line(LEFT * 2.2, RIGHT * 2.2, color=BLUE)
        br3 = Brace(ln, direction=DOWN, stroke_width=2, fill_opacity=0.5,
                    background_stroke_width=10, background_stroke_color=RED)   # "stroke_width / fill_opacity / background_*" पैरामीटर
        lbl3 = br3.get_text("stroke 2 - fill 0.5 - bg 10 - RED")   # "get_text" मेथड (Tex मैथ मोड है: स्ट्रिंग में अंडरस्कोर न डालें)
        lbl3.scale(0.5).set_color(GREY_B)
        win.play(Create(ln), GrowFromCenter(br3), FadeIn(lbl3), run_time=0.7)
        win.play(FadeOut(ln), FadeOut(lbl3), run_time=0.25)

        # —— मेथड्स: get_tex / put_at_tip / get_tip / get_direction ——
        lbl4 = br3.get_tex(r"x^2+y^2=r^2")   # "get_tex" मेथड: MathTex लेबल पर स्विच करें
        lbl4.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl4), run_time=0.4)
        tip = br3.get_tip()   # "get_tip()" मेथड: टिप निर्देशांक प्राप्त करें
        dot = Dot(tip, color=YELLOW, radius=0.07)
        dirn = br3.get_direction()   # "get_direction()" मेथड: दिशा वेक्टर प्राप्त करें
        cap = Text("tip + direction = (%d, %d)" % (round(dirn[0]), round(dirn[1])),
                   font_size=20, color=GREY_B).next_to(lbl4, DOWN, buff=0.25)
        win.play(FadeIn(dot), FadeIn(cap), run_time=0.4)
        win.play(FadeOut(lbl4), run_time=0.25)   # टिप लेबल और get_tex लेबल एक ही स्थान साझा करते हैं; पहले पुराने को हटाएँ
        tag = Text("put_at_tip", font_size=22, color=PURPLE)
        br3.put_at_tip(tag)   # "put_at_tip(mob)" मेथड: ऑब्जेक्ट को टिप पर रखें
        win.play(FadeIn(tag), run_time=0.4)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: BraceText —— ब्रेस + सामान्य टेक्स्ट एक ही चरण में ==========
```

यह कोड क्या करता है: चार खंड।

- पहला खंड उसी वर्ग पर चारों `direction` में से प्रत्येक के लिए एक ब्रेस खींचता है, और `get_text` से प्रत्येक ब्रेस पर दिशा का नाम लिखता है।
- दूसरा `buff` को 0.9 और `sharpness` को 6 तक बढ़ाता है; ब्रेस स्पष्ट रूप से अधिक दूर है और टिप अधिक तीखी है।
- तीसरा एक क्षैतिज रेखा में ब्रेस जोड़ता है और एक साथ `stroke_width` (2), `fill_opacity` (0.5), `background_stroke_width` (10) और `background_stroke_color` (RED) बदलता है।
- अंतिम खंड मेथड्स प्रदर्शित करता है: सूत्र लेबल के लिए `get_tex`, टिप निर्देशांक लेकर पीला बिंदु खींचने के लिए `get_tip()`, दिशा वेक्टर को रीडिंग के रूप में प्रिंट करने के लिए `get_direction()`, और टिप पर दूसरा ऑब्जेक्ट रखने के लिए `put_at_tip()`।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-brace.mp4" controls width="560"></video>

> नोट: जब `sharpness` बहुत छोटा हो (जैसे 1) तो टिप कुंद हो जाती है और आर्क जैसी दिखती है; `background_stroke_*` ब्रेस के **बाहरी** रिंग पर मोटा बॉर्डर खींचता है (`stroke_width` भीतरी रिंग है), इसलिए दोनों परतें अलग-अलग रंगों की हो सकती हैं।

### `BraceText`

```python
def __init__(self, obj: Mobject, text: str, label_constructor: type[SingleStringMathTex | Text] = Text, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `obj` | `Mobject` | required | एनोटेट किया गया ऑब्जेक्ट |
| `text` | `str \| Mobject` | required | एनोटेशन टेक्स्ट |
| `label_constructor` | `class` | `Text` | टेक्स्ट रेंडरिंग क्लास; उदाहरण तुलना के लिए इसे `MathTex` में बदलता है (`MathTex` LaTeX से गुज़रता है, इसलिए सूत्र अधिक साफ़ दिखते हैं) |
| `brace_direction` | `array-like` | `DOWN` | ब्रेस की दिशा; उदाहरण `RIGHT` / `UP` इस्तेमाल करता है |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | लेबल फ़ॉन्ट आकार; उदाहरण `24` / `60` इस्तेमाल करता है |
| `buff` | `float` | `0.2` | ब्रेस और ऑब्जेक्ट के बीच दूरी; उदाहरण `0.7` इस्तेमाल करता है |
| `brace_config` | `dict \| None` | `None` | आंतरिक `Brace` को पास किया गया स्टाइल; उदाहरण `{"color": ORANGE}` इस्तेमाल करता है |

यह `BraceLabel` का `Text` संस्करण है: यह "ब्रेस + सामान्य टेक्स्ट" को एक ही बार में बनाता है, और टेक्स्ट अपने आप टिप के ठीक बाहर रखा जाता है।

#### उदाहरण: डिफ़ॉल्ट / `MathTex` पर स्विच / दिशा + दूरी + स्टाइल / बड़ा फ़ॉन्ट

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceTextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("16-BraceText", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: label_constructor=Text, ब्रेस नीचे ——
        sq = Square(side_length=1.6, color=BLUE).move_to([-3.4, 0.9, 0])
        bt = BraceText(sq, "square", font_size=28)   # "obj / text" पैरामीटर
        win.play(Create(sq), GrowFromCenter(bt), run_time=0.6)   # टेक्स्ट अपने आप टिप के ठीक बाहर रखा जाता है

        # —— label_constructor: लेबल को MathTex में बदलें ——
        sq2 = Square(side_length=1.6, color=TEAL).move_to([0.6, 0.9, 0])
        bt2 = BraceText(sq2, r"a^2", label_constructor=MathTex, font_size=40)   # "label_constructor" पैरामीटर
        win.play(Create(sq2), GrowFromCenter(bt2), run_time=0.6)

        # —— brace_direction / buff / brace_config: दिशा, दूरी, ब्रेस स्टाइल ——
        sq3 = Square(side_length=1.6, color=GOLD).move_to([-3.4, -1.6, 0])
        bt3 = BraceText(sq3, "buff & config", brace_direction=RIGHT, font_size=24,
                        buff=0.7, brace_config={"color": ORANGE})   # "brace_direction / buff / brace_config" पैरामीटर
        win.play(Create(sq3), GrowFromCenter(bt3), run_time=0.7)

        # —— ब्रेस ऊपर, बड़े फ़ॉन्ट के साथ ——
        sq4 = Square(side_length=1.6, color=PURPLE).move_to([2.8, -2.2, 0])
        bt4 = BraceText(sq4, "font_size=32", brace_direction=UP, font_size=32)   # "font_size" पैरामीटर
        win.play(Create(sq4), GrowFromCenter(bt4), run_time=0.7)
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: BraceLabel —— डिफ़ॉल्ट MathTex लेबल + चार मेथड्स =======
```

यह कोड क्या करता है: चार वर्ग, प्रत्येक पर एक `BraceText`।

- पहला डिफ़ॉल्ट है: एक `Text` लेबल, ब्रेस नीचे।
- दूसरा `label_constructor` को `MathTex` में बदलता है और उसे `a^2` देता है।
- तीसरा `brace_direction=RIGHT`, `buff=0.7`, `brace_config={"color": ORANGE}` पर स्विच करता है।
- चौथा `font_size` को 60 तक बढ़ाता है और ब्रेस को ऊपर की ओर करता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracetext.mp4" controls width="560"></video>

> नोट: `BraceText` के `**kwargs` आगे `BraceLabel` को पास होते हैं, इसलिए `BraceLabel` के सभी पैरामीटर (`brace_direction`, `font_size`, `buff`, `brace_config`) यहाँ उपलब्ध हैं।

### `BraceLabel`

```python
def __init__(self, obj: Mobject, text: str, brace_direction: Vector3DLike = DOWN, label_constructor: type[SingleStringMathTex | Text] = MathTex, font_size: float = DEFAULT_FONT_SIZE, buff: float = 0.2, brace_config: dict | None = None, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `obj` | `Mobject` | required | एनोटेट किया गया ऑब्जेक्ट |
| `text` | `str \| Mobject` | required | लेबल सामग्री (स्ट्रिंग LaTeX से गुज़रती है, इसलिए डिफ़ॉल्ट रूप से सूत्र सीधे लिखे जा सकते हैं) |
| `brace_direction` | `array-like` | `DOWN` | ब्रेस की दिशा; उदाहरण `LEFT` इस्तेमाल करता है |
| `label_constructor` | `class` | `MathTex` | लेबल रेंडरिंग क्लास (`BraceText` बस इसे `Text` में बदलकर बनाया गया है) |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | लेबल फ़ॉन्ट आकार; उदाहरण `30` इस्तेमाल करता है |
| `buff` | `float` | `0.2` | दूरी |
| `brace_config` | `dict \| None` | `None` | ब्रेस स्टाइल; उदाहरण `{"color": TEAL}` इस्तेमाल करता है |

मेथड्स: `creation_anim(label_anim=FadeIn, brace_anim=GrowFromCenter)` (एक एनिमेशन समूह जो ब्रेस और लेबल को साथ में लाता है), `change_label(*text)` (केवल लेबल बदलें), `change_brace_label(obj, *text)` (ऑब्जेक्ट + लेबल बदलें), `shift_brace(obj)` (ब्रेस को ऑब्जेक्ट से फिर से जोड़ें)।

#### उदाहरण: डिफ़ॉल्ट / `creation_anim` / `change_label` / `shift_brace` / `change_brace_label`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceLabelDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("16-BraceLabel", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: label_constructor=MathTex ——
        sq = Square(side_length=2.0, color=BLUE).move_to([0, 0.6, 0])
        bl = BraceLabel(sq, r"2 \times 2")   # "obj / text" पैरामीटर
        win.play(Create(sq), bl.creation_anim(), run_time=0.6)   # "creation_anim" मेथड

        # —— change_label: लेबल टेक्स्ट बदलें ——
        old_label = bl.label   # एंट्रेंस एनिमेशन पुराने लेबल को अलग से दृश्य में जोड़ता है: लेबल बदलते समय उसे भी हटाएँ
        bl.change_label(r"\sqrt{2}")   # "change_label(*text)" मेथड
        win.play(FadeOut(old_label), FadeIn(bl.label), run_time=0.5)

        # —— shift_brace: ब्रेस को दूसरी ओर ले जाएँ (टेक्स्ट साथ चलता है) ——
        bl2 = BraceLabel(sq, "LEFT", brace_direction=LEFT, font_size=30,
                         brace_config={"color": TEAL})   # "brace_direction / font_size / brace_config" पैरामीटर
        bl.shift_brace(sq)   # "shift_brace(obj)" मेथड: ऑब्जेक्ट से फिर से जोड़ें
        win.play(GrowFromCenter(bl2), run_time=0.6)   # तुलना के लिए बाईं ओर एक और

        # —— change_brace_label: ऑब्जेक्ट + लेबल बदलें ——
        sq2 = Square(side_length=1.4, color=GREEN).move_to([-4.4, -2.0, 0])
        bl2.change_brace_label(sq2, "moved")   # "change_brace_label(obj, *text)" मेथड
        win.play(Create(sq2), run_time=0.5)
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 4: BraceBetweenPoints —— दो बिंदुओं के बीच की दूरी चिह्नित करना
```

यह कोड क्या करता है: यह एक वर्ग को डिफ़ॉल्ट `BraceLabel` (एक `MathTex` लेबल `2 \times 2`) देता है और उसे सीधे `creation_anim()` से लाता है, फिर तीन मेथड्स बारी-बारी प्रदर्शित करता है।

- `change_label(r"\sqrt{2}")` टेक्स्ट बदल देता है।
- तुलना के लिए बाईं ओर इंगित करने वाला एक और इंस्टेंस टील ब्रेस के साथ बनाया जाता है, और बीच में "ऑब्जेक्ट से फिर से जोड़ना" प्रदर्शित करने के लिए एक बार `shift_brace(sq)` कॉल किया जाता है।
- अंत में लेबल इंस्टेंस को `change_brace_label(sq2, "moved")` से दूसरे हरे वर्ग पर ले जाया जाता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracelabel.mp4" controls width="560"></video>

> नोट: `change_label` / `change_brace_label` / `shift_brace` सभी **ऑब्जेक्ट को तुरंत बदलते हैं** (ये एनिमेशन नहीं हैं); प्रक्रिया देखने के लिए, बाद में `win.play(bl.creation_anim())` करें या `bl.label` पर अलग से `Write`/`Transform` करें।

### `BraceBetweenPoints`

```python
def __init__(self, point_1: Point3DLike, point_2: Point3DLike, direction: Vector3DLike = ORIGIN, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `point_1` | `array-like` | required | अंतिम बिंदु 1 |
| `point_2` | `array-like` | required | अंतिम बिंदु 2 |
| `direction` | `array-like` | `ORIGIN` | दिशा (`ORIGIN` के साथ यह अपने आप जोड़ने वाली रेखा के लंबवत दिशा लेता है); उदाहरण `DOWN` / `UP` / `LEFT` इस्तेमाल करता है |

यह किसी Mobject पर निर्भर नहीं करता और सीधे दो बिंदुओं के बीच ब्रेस खींचता है, जो "दो बिंदुओं के बीच की दूरी / किसी अंतराल" को एनोटेट करने के लिए अच्छा है; इसे भी `get_text` / `get_tex` से लेबल किया जा सकता है।

#### उदाहरण: क्षैतिज `DOWN`/`UP` + सूत्र लेबल + ऊर्ध्वाधर `LEFT`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceBetweenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("16-BraceBetweenPoints", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— direction=DOWN: दो क्षैतिज बिंदुओं के नीचे ——
        a, b = LEFT * 4.0 + UP * 1.4, RIGHT * 1.0 + UP * 1.4
        d1 = Dot(a, color=BLUE)
        d2 = Dot(b, color=BLUE)
        bb = BraceBetweenPoints(a, b, direction=DOWN, color=GREEN)   # "point_1 / point_2 / direction" पैरामीटर
        lbl = bb.get_text("distance")   # "get_text" मेथड
        lbl.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(d1), FadeIn(d2), GrowFromCenter(bb), FadeIn(lbl), run_time=0.7)

        # —— direction=UP: उन्हीं बिंदुओं के ऊपर ——
        bb2 = BraceBetweenPoints(a, b, direction=UP, color=ORANGE)   # पैरामीटर UP में बदला गया
        win.play(GrowFromCenter(bb2), run_time=0.5)

        # —— get_tex: लेबल के रूप में सूत्र इस्तेमाल करें; उसी ऑब्जेक्ट पर बस लेबल लगाया जा सकता है ——
        lbl2 = bb2.get_tex(r"\Delta x")   # "get_tex" मेथड
        lbl2.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl2), run_time=0.5)

        # —— दो ऊर्ध्वाधर बिंदु + LEFT दिशा ——
        c, d = LEFT * 1.0 + DOWN * 2.4, LEFT * 1.0 + UP * 0.4
        bb3 = BraceBetweenPoints(c, d, direction=LEFT, color=PURPLE)
        lbl3 = bb3.get_text("dy")
        lbl3.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(Dot(c, color=YELLOW)), FadeIn(Dot(d, color=YELLOW)),
                 GrowFromCenter(bb3), FadeIn(lbl3), run_time=0.7)
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 5: ArcBrace —— एक घुमावदार ब्रेस ===============================
```

यह कोड क्या करता है: यह बाएँ और दाएँ दो नीले बिंदुओं के बीच ब्रेस खींचता है, तीन दिशाओं में से प्रत्येक के लिए एक बार।

- पहले नीचे (`direction=DOWN`), `get_text("distance")` से लेबल किया गया।
- फिर उन्हीं बिंदुओं के ऊपर एक (`direction=UP`), `get_tex(r"\Delta x")` पर स्विच करते हुए।
- अंत में ऊर्ध्वाधर रूप से व्यवस्थित दो बिंदुओं के बाईं ओर एक, `direction=LEFT` के साथ, `dy` लेबल के साथ।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracebetween.mp4" controls width="560"></video>

> नोट: जब `direction` `ORIGIN` (डिफ़ॉल्ट) होता है तो ब्रेस स्वयं "जोड़ने वाली रेखा के लंबवत" दिशा खोज लेता है; पर जब रेखा स्वयं तिरछी हो तो परिणाम दिशा निर्दिष्ट करने की तुलना में कम सहज हो सकता है, इसलिए तिरछी रेखाओं के लिए `UP`/`DOWN` स्पष्ट रूप से देना बेहतर है।

### `ArcBrace`

```python
def __init__(self, arc: Arc | None = None, direction: Vector3DLike = RIGHT, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `arc` | `Arc \| None` | `None` | एनोटेट किया गया आर्क; `None` होने पर यह **इकाई वृत्त** इस्तेमाल करता है (उदाहरण का अंतिम खंड इसे दर्शाता है) |
| `direction` | `array-like` | `RIGHT` | ब्रेस की दिशा (आर्क के बाहर/भीतर); उदाहरण `RIGHT` / `LEFT` इस्तेमाल करता है |

आर्क के साथ खींचा गया घुमावदार ब्रेस, जो किसी कोण/आर्क खंड को एनोटेट करने के लिए उपयोग होता है; इसे भी `get_text` से लेबल किया जा सकता है।

#### उदाहरण: दोनों दिशाएँ `RIGHT`/`LEFT` + कस्टम आर्क + `arc=None`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ArcBraceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("16-ArcBrace", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— आर्क में ब्रेस जोड़ें: direction=RIGHT ——
        arc = Arc(radius=1.4, start_angle=0, angle=90 * DEGREES, color=BLUE).move_to([-3.2, 0.4, 0])
        ab = ArcBrace(arc, direction=RIGHT, color=ORANGE)   # "arc / direction" पैरामीटर
        win.play(Create(arc), GrowFromCenter(ab), run_time=0.7)

        # —— direction=LEFT: आर्क के दूसरी ओर झूलता है ——
        ab2 = ArcBrace(arc, direction=LEFT, color=TEAL)   # पैरामीटर LEFT में बदला गया
        win.play(GrowFromCenter(ab2), run_time=0.5)

        # —— अपने स्वयं के आर्क के साथ: बड़ा आर्क + लेबल ——
        arc2 = Arc(radius=1.4, start_angle=90 * DEGREES, angle=90 * DEGREES, color=GREEN).move_to([3.2, 0.4, 0])
        ab3 = ArcBrace(arc2, direction=RIGHT, color=PURPLE)
        lbl = ab3.get_text("90 deg")   # "get_text" मेथड
        lbl.scale(0.6).set_color(GREY_B)
        win.play(Create(arc2), GrowFromCenter(ab3), FadeIn(lbl), run_time=0.7)

        # —— arc=None: डिफ़ॉल्ट रूप से इकाई वृत्त ——
        ab4 = ArcBrace(direction=RIGHT, color=RED).move_to([0, -2.2, 0])   # "arc=None" पैरामीटर
        cap = Text("arc=None (unit circle)", font_size=20, color=GREY_B).next_to(ab4, DOWN, buff=0.35)
        win.play(GrowFromCenter(ab4), FadeIn(cap), run_time=0.7)
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: तीन ब्लॉक।

- बाईं ओर 90° आर्क में ब्रेस जोड़ा जाता है (`direction=RIGHT`), फिर तुलना के लिए उसी आर्क पर `direction=LEFT` के साथ एक और जोड़ा जाता है।
- दाईं ओर ब्रेस के साथ एक और 90° आर्क खींचा जाता है, और कोण को `get_text("90 deg")` से लेबल किया जाता है।
- अंत में `arc` को कुछ नहीं पास किया जाता, जिससे इकाई वृत्त से चिपका ब्रेस मिलता है, जिसे `arc=None (unit circle)` लेबल किया जाता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-arcbrace.mp4" controls width="560"></video>

> नोट: `ArcBrace` की ब्रेस त्रिज्या आर्क का अनुसरण करती है, इसलिए आर्क जितना छोटा होगा ब्रेस उतना ही चपटा होगा; कोण एनोटेट करते समय आम तौर पर `direction` को आर्क के बाहर रखा जाता है (डिफ़ॉल्ट `RIGHT` बाहर की ओर वाला है)।

---

इन्हें भी देखें: [कोण और कॉलआउट बॉक्स](04-कोण-और-कॉलआउट-बॉक्स-1-कोण-और-हाइलाइट-बॉक्स.md) · [लेबल किए गए एनोटेशन](04b-कोण-और-कॉलआउट-बॉक्स-2-लेबल-वाले-एनोटेशन.md) · [छवियाँ और SVG](15-छवियाँ-और-SVG.md)
