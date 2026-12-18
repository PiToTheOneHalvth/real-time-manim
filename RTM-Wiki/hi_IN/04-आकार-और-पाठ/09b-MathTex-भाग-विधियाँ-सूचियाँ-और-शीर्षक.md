# MathTex भाग विधियाँ, सूचियाँ और शीर्षक

[LaTeX](09-LaTeX.md) से आगे बढ़ते हुए: सूत्र भागों के लिए रंग भरने / प्राप्त करने / अपारदर्शिता विधियाँ, साथ ही LaTeX बुलेटेड सूची और पृष्ठ-शीर्षक। प्रत्येक विधि के लिए एक उदाहरण, जो उस विधि के प्रत्येक **भरने योग्य पैरामीटर** को एक बार बदलता है।

> **भाग कैसे विभाजित होते हैं**: `{{ }}` मार्कर केवल **एकल स्ट्रिंग आर्ग्युमेंट के भीतर** प्रभावी होता है; `MathTex("{{x}}^2+{{y}}^2={{z}}^2")` वास्तव में केवल दो भागों में विभाजित होता है, `x` और `^2+{{y}}^2={{z}}^2` (परीक्षण में दोनों इंजनों में एक समान)। भाग के अनुसार रंगने या प्राप्त करने के लिए, प्रत्येक भाग को **अलग आर्ग्युमेंट** के रूप में लिखें: `MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2")`। नीचे प्रत्येक उदाहरण बाद वाला रूप इस्तेमाल करता है।

## पैरामीटर

### `MathTex.set_color_by_tex`

```python
def set_color_by_tex(self, tex: str, color: ParsableManimColor, **kwargs) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `tex` | `str` | आवश्यक | भाग का टेक्स्ट (उस भाग के `tex_string` के **बिल्कुल बराबर** होना चाहिए, जैसे `"x"`); उदाहरण `x`/`y`/`z` को बारी-बारी रंगता है |
| `color` | `ManimColor` | आवश्यक | लक्ष्य रंग; एक ही भाग को अलग-अलग सूत्रों में अलग रंगा जा सकता है (उदाहरण के अंतिम सूत्र में `x→ORANGE`, `z→PURPLE` दो बार श्रृंखलाबद्ध हैं) |

#### उदाहरण: x / y / z को बारी-बारी रंगना + दो बार श्रृंखलाबद्ध करना

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("09b-set_color_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        # —— वही सूत्र, तीनों में से प्रत्येक को एक बार रंगा गया (हर बार एक "tex / color" युग्म) ——
        pairs = [("x", RED), ("y", GREEN), ("z", BLUE)]   # "tex / color" पैरामीटर
        for i, (tex, col) in enumerate(pairs):
            eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
            eq.set_color_by_tex(tex, col)   # "tex = भाग टेक्स्ट / color = लक्ष्य रंग" पैरामीटर
            eq.move_to([-4.2 + i * 4.2, 0.9, 0])
            cap = Text('set_color_by_tex("%s")' % tex, font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
            win.play(Write(eq), FadeIn(cap), run_time=1.2)   # x को लाल, y को हरा, z को नीला बारी-बारी रंगें

        # —— एक ही भाग को अलग-अलग सूत्रों में अलग रंगा जा सकता है ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
        eq2.set_color_by_tex("x", ORANGE)   # वही "x", इस बार नारंगी
        eq2.set_color_by_tex("z", PURPLE)   # एक बार और, बैंगनी
        eq2.move_to([-1.6, -1.7, 0])
        cap2 = Text('x->ORANGE  z->PURPLE', font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # दो बार श्रृंखलाबद्ध
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: set_color_by_tex_to_color_map —— एक साथ कई भागों को रंगें
```

यह कोड क्या करता है: सूत्रों का वही समूह तीन बार बनाया जाता है, हर बार ठीक एक भाग रंगा जाता है (लाल `x`, हरा `y`, नीला `z`), और कैप्शन उस बार इस्तेमाल हुए `tex` का नाम बताता है। अंतिम सूत्र **उसी ऑब्जेक्ट** पर `set_color_by_tex` को लगातार दो बार कॉल करता है, जिससे `x` नारंगी और `z` बैंगनी हो जाता है जबकि `y` सफ़ेद रहता है—इसलिए यह उसी स्थान पर रंग बदलता है और श्रृंखलाबद्ध किया जा सकता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colorbytex.mp4" controls width="560"></video>

> नोट: `tex` को भाग के `tex_string` के **बिल्कुल बराबर** होना चाहिए (कोई सबस्ट्रिंग मिलान नहीं और खाली स्थान के अंतर के लिए कोई सहनशीलता नहीं); रंगना केवल रंग बदलता है, ज्यामिति नहीं, इसलिए यह `get_part_by_tex` लुकअप को प्रभावित नहीं करता।

### `MathTex.set_color_by_tex_to_color_map`

```python
def set_color_by_tex_to_color_map(self, texs_to_color_map: dict[str, ParsableManimColor], **kwargs) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `texs_to_color_map` | `dict[str, color]` | आवश्यक | भाग → रंग शब्दकोश, एक साथ कई भागों को रंगता है; बार-बार `set_color_by_tex` कॉल करने के बराबर। इसे निर्माण आर्ग्युमेंट `MathTex(..., tex_to_color_map={...})` के रूप में भी दिया जा सकता है (उदाहरण दोनों दिखाता है) |

#### उदाहरण: विधि रूप + निर्माण-आर्ग्युमेंट रूप

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("09b-set_color_by_tex_to_color_map", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        # —— विधि रूप: एक बार में एक शब्दकोश पास करें ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_color_by_tex_to_color_map({"x": RED, "y": GREEN, "z": BLUE})   # "texs_to_color_map" पैरामीटर
        eq.move_to([0, 0.9, 0])
        cap = Text("set_color_by_tex_to_color_map({...})", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)   # एक साथ तीन भाग रंगें

        # —— निर्माण-आर्ग्युमेंट रूप: पूरी तरह बराबर, बस इसे MathTex(...) में लिखें ——
        eq2 = MathTex("{{a}}^2", "+", "{{b}}^2", "=", "{{c}}^2", font_size=72,
                      tex_to_color_map={"a": ORANGE, "b": TEAL, "c": PURPLE})   # "tex_to_color_map" पैरामीटर
        eq2.move_to([0, -1.7, 0])
        cap2 = Text("MathTex(..., tex_to_color_map={...})", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # बनते समय ही रंगा गया
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: get_part_by_tex —— एक भाग प्राप्त करना =====================
```

यह कोड क्या करता है: ऊपर का सूत्र विधि रूप में `{"x": RED, "y": GREEN, "z": BLUE}` पास करता है, जिससे एक साथ तीन भाग रंगे जाते हैं; नीचे वाला वही शब्दकोश निर्माण आर्ग्युमेंट `tex_to_color_map=` में लिखता है, जिसका असर बिल्कुल वही है—अंतर केवल यह है कि यह ऑब्जेक्ट बनते समय दिया जाता है या बाद में।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colormap.mp4" controls width="560"></video>

> नोट: शब्दकोश में नामित ऐसे भाग जो सूत्र में मौजूद नहीं हैं, **चुपचाप अनदेखे कर दिए जाते हैं** (कोई त्रुटि नहीं), इसलिए गलत टाइप की गई कुंजी क्रैश नहीं करेगी, पर कुछ रंगेगी भी नहीं—बाद में फ़्रेम पर एक नज़र डालना सबसे सुरक्षित जाँच है।

### `MathTex.get_part_by_tex`

```python
def get_part_by_tex(self, tex: str, **kwargs) -> Mobject:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `tex` | `str` | आवश्यक | भाग का टेक्स्ट; **कुछ मेल न खाने पर `None` लौटाता है** (यह त्रुटि नहीं देता—`AttributeError` तभी आता है जब आगे `part.width` इस्तेमाल होता है, परीक्षण में दोनों इंजनों में एक समान) |

मेल खाने वाले भाग का उप-ऑब्जेक्ट लौटाता है।

#### उदाहरण: किसी भाग को प्राप्त कर उस पर बॉक्स बनाना / उसे अलग से हिलाना

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetPartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("09b-get_part_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        # —— प्राप्त उप-ऑब्जेक्ट को अलग से एनिमेट किया जा सकता है (यहाँ बॉक्स बनाकर) ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72).move_to([0, 0.9, 0])
        part = eq.get_part_by_tex("y")   # "tex = भाग टेक्स्ट" पैरामीटर
        box = Rectangle(width=part.width + 0.3, height=part.height + 0.3,
                        color=YELLOW).move_to(part.get_center())   # केवल "y" पर बॉक्स
        win.play(Write(eq), run_time=1.2)   # पहले सूत्र लिखें
        win.play(Create(box), run_time=1.0)   # प्राप्त भाग पर बॉक्स बनाएँ

        # —— प्राप्त भाग को अलग से हिलाया भी जा सकता है ——
        eq2 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72).move_to([0, -1.7, 0])
        part2 = eq2.get_part_by_tex("b")
        win.play(Write(eq2), run_time=1.2)
        win.play(part2.animate.shift(UP * 1.2), run_time=1.2)   # "b" को अलग से उठाएँ
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 4: set_opacity_by_tex —— एक को हाइलाइट करें, बाकी को धुँधला करें =========
```

यह कोड क्या करता है: पहला सूत्र `y` भाग प्राप्त करता है और उसकी चौड़ाई व ऊँचाई से एक पीला बॉक्स बनाता है ताकि वह ठीक उस पर फिट हो; दूसरा `b` भाग प्राप्त करता है और `.animate.shift(UP * 1.2)` से उसे **अलग से** उठाता है—दोनों दिखाते हैं कि जो मिलता है वह वास्तविक उप-ऑब्जेक्ट है जिसे अलग से मापा और एनिमेट किया जा सकता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-getpart.mp4" controls width="560"></video>

> नोट: जो लौटता है वह **दृश्य में मौजूद उप-ऑब्जेक्ट ही** है (प्रतिलिपि नहीं), इसलिए उसे रूपांतरित करने से स्क्रीन पर सूत्र सीधे बदलता है; कुछ मेल न खाने पर `None` मिलता है, इसलिए इस्तेमाल से पहले नल जाँचें।

### `MathTex.set_opacity_by_tex`

```python
def set_opacity_by_tex(self, tex: str, opacity: float = 0.5, remaining_opacity: float | None = None, **kwargs) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `tex` | `str` | आवश्यक | वह भाग जिसकी अपारदर्शिता सेट करनी है |
| `opacity` | `float` | `0.5` | उस भाग की अपारदर्शिता; उदाहरण पहले डिफ़ॉल्ट 0.5 इस्तेमाल करता है, फिर स्पष्ट रूप से `1.0` देता है |
| `remaining_opacity` | `float \| None` | `None` | शेष भागों की अपारदर्शिता; इसे छोड़ दें तो "केवल इसे बदलें", भर दें तो "एक को हाइलाइट करें और बाकी को धुँधला करें" (उदाहरण `0.25` / `0.3` इस्तेमाल करता है) |

#### उदाहरण: डिफ़ॉल्ट / स्पष्ट हाइलाइटिंग / फोकस बदलना

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("09b-set_opacity_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        # —— अपारदर्शिता डिफ़ॉल्ट 0.5; remaining_opacity के बिना बाकी कुछ नहीं बदलता ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_opacity_by_tex("y")   # केवल "tex" पैरामीटर: डिफ़ॉल्ट रूप से opacity=0.5
        eq.move_to([-2.2, 0.9, 0])
        cap = Text("set_opacity_by_tex('y')", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)

        # —— opacity स्पष्ट + remaining_opacity: फोकस चमकीला, बाकी गहरा ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq2.set_opacity_by_tex("y", opacity=1.0, remaining_opacity=0.25)   # "opacity / remaining_opacity" पैरामीटर
        eq2.move_to([2.2, 0.9, 0])
        cap2 = Text("opacity=1.0 remaining=0.25", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.4)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)

        # —— एक ही सूत्र पर दो कॉल: बारी-बारी अलग भाग हाइलाइट करें ——
        eq3 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72)
        eq3.set_opacity_by_tex("b", opacity=1.0, remaining_opacity=0.3)
        eq3.move_to([0, -1.7, 0])
        cap3 = Text("highlight 'b'", font_size=18, color=GREY_B).next_to(eq3, DOWN, buff=0.35)
        win.play(Write(eq3), FadeIn(cap3), run_time=1.2)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 5: MathTexPart —— भागों पर पुनरावृत्ति और tex_string पढ़ना =====
```

यह कोड क्या करता है:

- बाईं ओर वाला केवल `tex="y"` देता है, इसलिए `y` डिफ़ॉल्ट 0.5 तक फीका होता है और बाकी जैसे थे रहते हैं।
- दाईं ओर वाला `opacity=1.0` और `remaining_opacity=0.25` दोनों देता है, इसलिए `y` सबसे चमकीला है और बाकी सब धुँधले हैं ("फोकस हाइलाइट करना")।
- नीचे वाला वही उपयोग एक अलग सूत्र पर दोहराता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-opacitybytex.mp4" controls width="560"></video>

> नोट: `remaining_opacity` और `opacity` **दो स्वतंत्र** मान हैं—पहले को छोड़ दें तो अन्य भाग जैसे हैं वैसे रहते हैं; भर दें तो वे बदलते हैं; क्रमिक कॉल पिछली बार उन भागों पर सेट किए गए मानों को ओवरराइट कर देती हैं।

### `MathTexPart`

```python
# सीधे नहीं बनाया जाता: MathTex के विभाजन के बाद एकल भाग को दर्शाने वाला आंतरिक क्लास
```

| सदस्य | प्रकार | विवरण |
| --- | --- | --- |
| `.tex_string` | `str` | उस भाग का LaTeX टेक्स्ट, मिलान / प्रदर्शन के लिए उपयोगी |
| (सीधे नहीं बनाया जाता) | — | इंस्टेंस `MathTex` के अंदर बनते हैं; आप इन्हें `MathTex.submobjects` या `.family_members_with_points()` पर पुनरावृत्ति करते समय देखते हैं |

#### उदाहरण: भागों पर पुनरावृत्ति और प्रत्येक का `tex_string` सूचीबद्ध करना

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("09b-MathTexPart", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        # —— उप-ऑब्जेक्ट्स पर पुनरावृत्ति: प्रत्येक MathTexPart का अपना .tex_string होता है ——
        eq = MathTex(r"{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=64)
        eq.move_to([0, 1.4, 0])
        win.play(Write(eq), run_time=1.5)   # पहले सूत्र लिखें

        labels = VGroup()   # नीचे बारी-बारी प्रत्येक भाग का tex_string छापें
        for i, part in enumerate(eq.submobjects):
            txt = getattr(part, "tex_string", "(no tex_string)")   # "tex_string" विशेषता
            labels.add(Text("%d: %s" % (i, txt), font_size=18, color=GREY_B))
        labels.arrange(DOWN, buff=0.08).next_to(eq, DOWN, buff=0.35)
        win.play(FadeIn(labels), run_time=1.2)   # भाग टेक्स्ट एक-एक करके सूचीबद्ध करें
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 6: BulletedList —— एक बुलेटेड सूची =========================
```

यह कोड क्या करता है: यह सूत्र के `submobjects` पर एक-एक करके पुनरावृत्ति करता है, प्रत्येक `MathTexPart` का `tex_string` पढ़ता है और उन्हें नीचे लेबल सूची के रूप में व्यवस्थित करता है—स्क्रीन पर आप `0: x`, `1: ^2`, `2: +`… जैसे युग्म देख सकते हैं और यही टेक्स्ट ऊपर की विधियाँ भागों का मिलान करने के लिए उपयोग करती हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-parts.mp4" controls width="560"></video>

> नोट: **`submobjects` का क्रम LaTeX का लेखन क्रम है** (`^2` और `+` जैसे गैर-अक्षर भागों सहित), इसलिए इंडेक्स-आधारित लुकअप करते समय उसी क्रम में गिनें।

### `BulletedList`

```python
def __init__(self, *items: str, buff: float = MED_LARGE_BUFF, dot_scale_factor: float = 2, tex_environment: str | None = None, dot_buff: float = SMALL_BUFF, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*items` | `str...` | आवश्यक | प्रति आइटम एक स्ट्रिंग; उदाहरण तीन / तीन आइटम इस्तेमाल करता है |
| `buff` | `float` | `MED_LARGE_BUFF` (0.5) | आइटम स्पेसिंग; तुलना के लिए उदाहरण इसे `0.6 ×` तक कसता है |
| `dot_scale_factor` | `float` | `2` | बुलेट बिंदु का स्केलिंग; उदाहरण इसे 4 तक बड़ा करता है |
| `tex_environment` | `str \| None` | `None` | **न बदलें**: बाहरी LaTeX एनवायरनमेंट; सामान्यतः इसे डिफ़ॉल्ट पर ही छोड़ें (इसे बदलने से पूरी सूची का टाइपसेटिंग एनवायरनमेंट बदल जाता है) |
| `fade_all_but(index_or_string, opacity=0.5)` | विधि | — | केवल **इंडेक्स** समर्थित हैं: स्ट्रिंग पास करने पर `Exception: Could not locate part by provided tex string '…'` उठता है (`BulletedList` आइटम के `tex_string` के अंत में `\\` लाइन ब्रेक होता है, इसलिए न सादा टेक्स्ट और न `\item x` मेल खाता है; **दोनों इंजनों में एक समान**)। उदाहरण केवल इंडेक्स इस्तेमाल करता है |

#### उदाहरण: डिफ़ॉल्ट स्पेसिंग / कसी हुई स्पेसिंग + बड़ा बिंदु / ध्यान बदलने वाला `fade_all_but`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BulletedListDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("09b-BulletedList", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        # —— buff अपने डिफ़ॉल्ट पर, dot_scale_factor अपने डिफ़ॉल्ट 2 पर ——
        bl = BulletedList("first item", "second item", "third item",
                          font_size=40)   # "*items" पैरामीटर
        bl.move_to([-3.2, 0.9, 0])
        win.play(Write(bl), run_time=1.3)   # डिफ़ॉल्ट स्पेसिंग और बिंदु आकार

        # —— buff कसा गया + dot_scale_factor बड़ा किया गया ——
        bl2 = BulletedList("tight", "spacing", "list", font_size=40,
                           buff=MED_LARGE_BUFF * 0.6,   # "buff" पैरामीटर: आइटम स्पेसिंग
                           dot_scale_factor=3,
                           dot_buff=SMALL_BUFF * 2.0)   # "dot_scale_factor" पैरामीटर: बिंदु बड़ा करना
        bl2.move_to([2.6, 0.9, 0])
        cap2 = Text("buff=0.6x  dot_scale_factor=3", font_size=18, color=GREY_B).next_to(bl2, DOWN, buff=0.4)
        win.play(Write(bl2), FadeIn(cap2), run_time=1.3)

        # —— fade_all_but: "इंडेक्स" के अनुसार एक को छोड़कर हर आइटम धुँधला करें ——
        bl3 = BulletedList("alpha", "beta", "gamma", font_size=40).move_to([-1.6, -1.3, 0])
        win.play(Write(bl3), run_time=1.2)
        cap3 = Text("fade_all_but(1, opacity=0.25)", font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45)
        bl3.fade_all_but(1, opacity=0.25)   # "index_or_string=1" पैरामीटर: केवल आइटम 1 जैसा है वैसा रहता है
        win.play(FadeIn(cap3), run_time=0.9)
        bl3.fade_all_but(2, opacity=0.25)   # पैरामीटर को 2 पर बदलें: अब आइटम 0 और 1 धुँधले
        cap3.become(Text("fade_all_but(2, opacity=0.25)",
                         font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45))
        win.play(Wait(0.9))
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 7: Title —— पृष्ठ-शीर्षक और उसकी अंडरलाइन ==========
```

यह कोड क्या करता है:

- बाईं ओर डिफ़ॉल्ट पैरामीटर वाली सूची है।
- दाईं ओर `buff` को 0.6× तक कसा गया है और `dot_scale_factor` को 4 तक बड़ा किया गया है, इसलिए आइटम अधिक पास-पास हैं और बिंदु बड़े हैं।
- नीचे वाला `fade_all_but` के दो इंडेक्स दिखाता है—पहले `1` (केवल `beta` चमकीला), फिर `2` (`alpha` और `beta` दोनों धुँधले, केवल `gamma` बचता है)।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-bulletedlist.mp4" controls width="560"></video>

> नोट: `fade_all_but` केवल **धुँधले** आइटमों को दिए गए `opacity` में बदलता है; पहले धुँधले किए गए और इस कॉल के "शेष" में न आने वाले आइटम **स्वचालित रूप से बहाल नहीं होते** (उदाहरण की दूसरी कॉल के बाद `beta` अब भी धुँधला है); उन्हें एक-एक करके बहाल करने के लिए प्रत्येक आइटम पर स्वयं `set_opacity` कॉल करें।

### `Title`

```python
def __init__(self, *text_parts: str, include_underline: bool = True, match_underline_width_to_text: bool = False, underline_buff: float = MED_SMALL_BUFF, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*text_parts` | `str...` | आवश्यक | शीर्षक टेक्स्ट; इसे कई भागों में विभाजित किया जा सकता है (ताकि उन्हें अलग-अलग रंगा जा सके); उदाहरण एकल भाग वाले चार रूप देता है |
| `include_underline` | `bool` | `True` | अंडरलाइन खींचनी है या नहीं; `False` का अर्थ है रेखा बिल्कुल नहीं होगी |
| `match_underline_width_to_text` | `bool` | `False` | अंडरलाइन की चौड़ाई: `False` स्क्रीन की चौड़ाई भर लेती है, `True` टेक्स्ट की चौड़ाई से मेल खाती है |
| `underline_buff` | `float` | `MED_SMALL_BUFF` (0.25) | अंडरलाइन और टेक्स्ट के बीच का अंतराल; उदाहरण स्पष्ट रूप से चौड़े अंतराल के लिए `0.55` इस्तेमाल करता है |

#### उदाहरण: चार संयोजन (डिफ़ॉल्ट / टेक्स्ट-चौड़ाई पट्टी / बिना अंडरलाइन / चौड़ा अंतराल)

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TitleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें

        # —— डिफ़ॉल्ट: स्क्रीन जितनी चौड़ी अंडरलाइन के साथ आता है ——
        t1 = Title("Chapter 1")   # "*text_parts" पैरामीटर
        win.play(Write(t1), run_time=1.2)   # डिफ़ॉल्ट अंडरलाइन स्क्रीन की चौड़ाई भरती है
        win.play(FadeOut(t1), run_time=0.8)

        # —— match_underline_width_to_text: अंडरलाइन केवल टेक्स्ट जितनी चौड़ी ——
        t2 = Title("Chapter 2", match_underline_width_to_text=True)   # "match_underline_width_to_text=True" पैरामीटर
        win.play(Write(t2), run_time=1.2)
        win.play(FadeOut(t2), run_time=0.8)

        # —— include_underline=False: बिल्कुल अंडरलाइन नहीं ——
        t3 = Title("Chapter 3", include_underline=False)   # "include_underline=False" पैरामीटर
        win.play(Write(t3), run_time=1.2)
        win.play(FadeOut(t3), run_time=0.8)

        # —— underline_buff: अंडरलाइन और टेक्स्ट के बीच का अंतराल ——
        t4 = Title("Chapter 4", match_underline_width_to_text=True,
                   underline_buff=0.55)   # "underline_buff=0.55" पैरामीटर (डिफ़ॉल्ट रूप से MED_SMALL_BUFF)
        win.play(Write(t4), run_time=1.5)   # अंडरलाइन टेक्स्ट से स्पष्ट रूप से दूर बैठती है
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: चार शीर्षक बारी-बारी प्रकट होते हैं और फेड आउट होते हैं।

- पहला कुछ नहीं पास करता, इसलिए अंडरलाइन स्क्रीन की चौड़ाई भरती है।
- दूसरा `match_underline_width_to_text=True` इस्तेमाल करता है, इसलिए अंडरलाइन टेक्स्ट की चौड़ाई से मेल खाती है।
- तीसरा `include_underline=False` इस्तेमाल करता है, इसलिए कोई अंडरलाइन नहीं है।
- चौथा `underline_buff` को 0.55 तक बढ़ाता है, जिससे टेक्स्ट से अंतराल स्पष्ट रूप से चौड़ा हो जाता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-title.mp4" controls width="560"></video>

> नोट: डिफ़ॉल्ट रूप से `Title` स्क्रीन के **ऊपरी किनारे** से चिपका रहता है और पूरी चौड़ाई भरता है, इसलिए यह पृष्ठ शीर्षक की तरह काम करता है; कई टेक्स्ट भाग (`Title("A", "B")`) एक पंक्ति में जोड़े जाते हैं और अलग-अलग रंगे जा सकते हैं।

---

इन्हें भी देखें: [LaTeX](09-LaTeX.md) · [Text](08-टेक्स्ट.md) · [Braces](16-Brace-एनोटेशन.md)
