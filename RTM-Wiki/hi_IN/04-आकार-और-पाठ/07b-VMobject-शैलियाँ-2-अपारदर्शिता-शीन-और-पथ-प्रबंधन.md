# VMobject शैलियाँ (2): अपारदर्शिता, शीन और पथ प्रबंधन

[VMobject शैलियाँ (1)](07-VMobject-शैलियाँ-1-फ़िल-स्ट्रोक-और-पूर्ण-ऑब्जेक्ट-शैली.md) से आगे: शेष `VMobject` शैली विधियाँ — अपारदर्शिता, शीन ग्रेडिएंट, पथ स्मूदिंग/ट्रिमिंग, एंड-कैप शैलियाँ इत्यादि। प्रत्येक विधि के लिए एक उदाहरण है, और प्रत्येक उदाहरण उस विधि के सभी **भरने योग्य पैरामीटर** एक बार बदलता है।

## पैरामीटर

### `VMobject.set_opacity`

```python
def set_opacity(self, opacity: float, family: bool = True) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `opacity` | `float` | आवश्यक | 0 से 1. 0 से 1 तक की कोई भी संख्या **स्वीकार करता है**; यह फ़िल और स्ट्रोक को एक साथ बदलता है (उदाहरण 0.25 / 0.6 / 1.0 की तुलना करता है) |
| `family` | `bool` | `True` | क्या submobjects को भी बदलना है। `True` के साथ कंटेनर और उसके submobjects सभी की अपारदर्शिता घटती है; `False` के साथ केवल कंटेनर ही बदलता है और submobjects अपनी अपारदर्शिता बनाए रखते हैं (उदाहरण दोनों की साथ-साथ तुलना करता है) |

#### उदाहरण: तीन अपारदर्शिता स्तर + `family` के दो मान

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से जोड़ें
        title = Text("07b-set_opacity", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        # —— तीन अपारदर्शिता स्तर: 0.25 / 0.6 / 1.0 (यदि आप कॉल नहीं करते तो 1.0) ——
        for i, op in enumerate([0.25, 0.6, 1.0]):
            sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.9)
            sq.move_to([-4.0 + i * 1.8, 1.3, 0])
            sq.set_opacity(op)   # "opacity" पैरामीटर: फ़िल और स्ट्रोक साथ बदलते हैं
            cap = Text("opacity=%.2f" % op, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # एक-एक करके बनाएँ + कैप्शन

        # —— family: उसी VGroup पर, True submobjects को भी बदलता है, False केवल कंटेनर को बदलता है ——
        g1 = VGroup(Square(side_length=0.9, color=GREEN).set_fill(GREEN, 0.9),
                    Circle(radius=0.5, color=GREEN).set_fill(GREEN, 0.9))
        g1.arrange(RIGHT, buff=0.3).move_to([-2.6, -1.4, 0])
        g1.set_opacity(0.3, family=True)   # "family=True" पैरामीटर: कंटेनर और submobjects साथ-साथ घटते हैं
        cap1 = Text("family=True", font_size=18, color=GREY_B).next_to(g1, DOWN, buff=0.2)
        win.play(FadeIn(g1), FadeIn(cap1), run_time=1.0)   # दोनों submobjects फीके पड़ते हैं

        g2 = VGroup(Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.9),
                    Circle(radius=0.5, color=ORANGE).set_fill(ORANGE, 0.9))
        g2.arrange(RIGHT, buff=0.3).move_to([2.6, -1.4, 0])
        g2.set_opacity(0.3, family=False)   # "family=False" पैरामीटर: केवल कंटेनर बदलता है
        cap2 = Text("family=False", font_size=18, color=GREY_B).next_to(g2, DOWN, buff=0.2)
        win.play(FadeIn(g2), FadeIn(cap2), run_time=1.0)   # submobjects अपना 0.9 बनाए रखते हैं
        win.play(Wait(1.6))   # दोनों समूहों की तुलना करने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: set_sheen / set_sheen_direction —— शीन ग्रेडिएंट =======
```

यह कोड क्या करता है: पहली पंक्ति के तीन वर्गों को `opacity` 0.25 / 0.6 / 1.0 मिलता है, इसलिए जितना दाएँ उतना अधिक ठोस।

नीचे के दोनों `VGroup` (एक वर्ग + एक वृत्त) दोनों 0.3 का उपयोग करते हैं, और एकमात्र अंतर `family` है: बाईं ओर `True` submobjects को भी फीका करता है; दाईं ओर `False` केवल कंटेनर को बदलता है, और दोनों submobjects अपना 0.9 बनाए रखते हैं, इसलिए वे अब भी ठोस दिखते हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-opacity.mp4" controls width="560"></video>

> नोट: `set_opacity` फ़िल और स्ट्रोक को **एक साथ** बदलता है, यही इसे `set_fill(BLUE, 0.3)` से अलग करता है। किसी लीफ ऑब्जेक्ट पर `family` कोई दिखने वाला अंतर नहीं देता; केवल कंटेनर (`VGroup`/`Text`) पर ही दोनों मानों को अलग पहचाना जा सकता है।

### `VMobject.set_sheen`

```python
def set_sheen(self, factor: float, direction: Vector3DLike | None = None, family: bool = True) -> Self:
def set_sheen_direction(self, direction: Vector3DLike, family: bool = True) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `factor` | `float` | आवश्यक | शीन की शक्ति। 0 इसे बंद कर देता है (वापस सपाट रंग में); 0.2 से 1.5 सामान्य सीमा है; उदाहरण 0.0 / 0.6 / 1.5 का उपयोग करता है |
| `direction` | `array-like \| None` | `None` | ग्रेडिएंट दिशा; छोड़े जाने पर यह ऑब्जेक्ट की मौजूदा `sheen_direction` का पुनः उपयोग करता है; उदाहरण प्रत्येक को एक बार `UP` / `RIGHT` का उपयोग करता है |
| `family` | `bool` | `True` | क्या इसे submobjects पर लागू करना है |
| `set_sheen_direction(direction, family=True)` | विधि | — | केवल दिशा बदलें, शक्ति के लिए पिछले `factor` का पुनः उपयोग करते हुए (उदाहरण पहले `set_sheen(1.0, UP)` कॉल करता है और फिर दिशा को `DOWN` में बदलता है) |

#### उदाहरण: तीन शक्ति स्तर + दो दिशाएँ + दिशा को अलग से बदलना

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SheenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से जोड़ें
        title = Text("07b-set_sheen", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        # —— factor के तीन स्तर ——
        for i, f in enumerate([0.0, 0.6, 1.5]):
            sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 1.0)
            sq.move_to([-4.0 + i * 1.7, 1.3, 0])
            sq.set_sheen(f, direction=UP)   # "factor / direction=UP" पैरामीटर
            cap = Text("factor=%.1f" % f, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # 0 इसे बंद कर देता है / 0.6 / 1.5

        # —— direction को RIGHT पर बदला, इसलिए शीन बाएँ से दाएँ जाता है ——
        sq2 = Square(side_length=1.2, color=TEAL).set_fill(TEAL, 1.0).move_to([1.4, -1.2, 0])
        sq2.set_sheen(1.0, direction=RIGHT)   # "direction=RIGHT" पैरामीटर
        cap2 = Text("direction=RIGHT", font_size=18, color=GREY_B).next_to(sq2, DOWN, buff=0.2)
        win.play(Create(sq2), FadeIn(cap2), run_time=1.0)

        # —— set_sheen_direction: केवल दिशा बदलें, शक्ति के लिए पिछले factor का पुनः उपयोग करें ——
        sq3 = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 1.0).move_to([4.4, -1.2, 0])
        sq3.set_sheen(1.0, direction=UP)   # पहले UP का उपयोग करें
        sq3.set_sheen_direction(DOWN)   # फिर केवल दिशा बदलें (family का डिफ़ॉल्ट True है)
        cap3 = Text("set_sheen_direction(DOWN)", font_size=18, color=GREY_B).next_to(sq3, DOWN, buff=0.2)
        win.play(Create(sq3), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # ग्रेडिएंट दिशा देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: make_smooth —— एक पॉलीलाइन को चिकने वक्र में बदलना ======
```

यह कोड क्या करता है: ऊपर के तीन नीले वर्ग केवल `factor` में भिन्न हैं — 0 एक सपाट रंग है, 0.6 में एक धुँधला हाइलाइट है, और 1.5 लगभग सफ़ेद-से-नीला ग्रेडिएंट बन जाता है।

नीचे के दो दिशा को स्वयं प्रदर्शित करते हैं: `direction=RIGHT` वाला टील वर्ग बाएँ-से-दाएँ ग्रेडिएंट बन जाता है; बैंगनी वर्ग पहले `set_sheen(1.0, UP)` कॉल करता है और फिर शक्ति को दोबारा पास किए बिना `set_sheen_direction(DOWN)` से दिशा बदल देता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-sheen.mp4" controls width="560"></video>

> नोट: शीन **फ़िल** का एक ग्रेडिएंट है; स्ट्रोक इसमें भाग नहीं लेता। `direction` ग्रेडिएंट की दिशा देता है (हाइलाइट **विपरीत** सिरे पर होता है), इसलिए `UP` "ऊपर चमकीला, नीचे की ओर गहरा" जैसा दिखता है। मल्टी-स्टॉप कस्टम ग्रेडिएंट रंग भी बनाए जा सकते हैं (इंजन पहला और अंतिम स्टॉप लेता है और एक नेटिव लीनियर ग्रेडिएंट चलाता है)।

### `VMobject.make_smooth`

```python
def make_smooth(self) -> Self:
```

कोई पैरामीटर नहीं; इसे सीधे किसी ऑब्जेक्ट पर कॉल करें। यह वर्तमान पथ के कोने के बिंदुओं को चिकने एंकर में बदल देता है (`change_anchor_mode("smooth")` के समतुल्य), "एक पॉलीलाइन को वक्र में बदलने" के लिए।

#### उदाहरण: वही पॉलीलाइन, अछूती और स्मूद की हुई, साथ-साथ

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeSmoothDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से जोड़ें
        title = Text("07b-make_smooth", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        verts = [[-3.2, 1.0, 0], [-1.6, -0.6, 0], [-0.2, 1.2, 0], [1.4, -0.4, 0]]   # पॉलीलाइन के शीर्ष
        raw = Polygon(*verts, color=GREY_B, stroke_width=5)   # अछूती (कोनों के साथ)
        smoothed = Polygon(*verts, color=GREEN, stroke_width=5)   # स्मूद की जाने वाली प्रतिलिपि
        smoothed.make_smooth()   # कोने के बिंदुओं को चिकने एंकर में बदलें: पॉलीलाइन एक वक्र बन जाती है
        raw.shift(DOWN * 1.4)   # ऊपर: अछूती
        smoothed.shift(DOWN * 1.4)
        cap1 = Text("jagged (raw)", font_size=20, color=GREY_B).next_to(raw, LEFT, buff=0.35)
        cap2 = Text("make_smooth()", font_size=20, color=GREEN).next_to(smoothed, RIGHT, buff=0.35)
        win.play(Create(raw), FadeIn(cap1), run_time=1.2)   # पहले पॉलीलाइन देखें
        win.play(Create(smoothed), FadeIn(cap2), run_time=1.2)   # फिर स्मूदिंग के बाद वही पथ
        win.play(Wait(1.6))   # तुलना करने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 4: make_jagged —— एक चिकने वक्र को वापस पॉलीलाइन में बदलना ===
```

यह कोड क्या करता है: शीर्षों का वही समूह दो बार बनाया जाता है — ग्रे वाला अपने कोने बनाए रखता है और हरा वाला `make_smooth()` कॉल करता है। दोनों पथ एक के बाद एक बनाए जाते हैं, और हरा प्रत्येक मूल कोने पर चापों में उभर आता है: यही है "एक पॉलीलाइन को वक्र में बदलना"; शीर्षों की संख्या और स्थिति अपरिवर्तित रहती है, और केवल एंकर मोड भिन्न होता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-smooth.mp4" controls width="560"></video>

> नोट: `make_smooth()` ऑब्जेक्ट को **उसी स्थान पर** बदलता है (यह `self` लौटाता है, इसलिए यह चेन करने योग्य है); मूल पॉलीलाइन बनाए रखने के लिए, `poly.copy().make_smooth()` करें।

### `VMobject.make_jagged`

```python
def make_jagged(self) -> Self:
```

कोई पैरामीटर नहीं। `make_smooth()` का व्युत्क्रम: यह चिकने एंकर को वापस कोनों में बदल देता है (`change_anchor_mode("jagged")` के समतुल्य)।

#### उदाहरण: वही वृत्त, अछूता और उसके "पॉलीलाइन संस्करण" में

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeJaggedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से जोड़ें
        title = Text("07b-make_jagged", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        circle = Circle(radius=1.2, color=BLUE).set_fill(BLUE, 0.3)   # एक वृत्त शुरू से ही चिकना होता है
        circle.move_to(LEFT * 2.2 + DOWN * 0.6)
        jagged = Circle(radius=1.2, color=ORANGE).set_fill(ORANGE, 0.3)
        jagged.make_jagged()   # चिकने एंकर को वापस कोनों में बदलें: वृत्त बहुभुज बन जाता है
        jagged.move_to(RIGHT * 2.2 + DOWN * 0.6)
        cap1 = Text("Circle (smooth)", font_size=20, color=BLUE).next_to(circle, UP, buff=0.25)
        cap2 = Text("make_jagged()", font_size=20, color=ORANGE).next_to(jagged, UP, buff=0.25)
        win.play(Create(circle), FadeIn(cap1), run_time=1.2)   # पहले वृत्त देखें
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # फिर उसी त्रिज्या का "पॉलीलाइन वृत्त"
        win.play(Wait(1.6))   # तुलना करने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 5: pointwise_become_partial —— पथ पर एक खंड को ट्रिम करना ===
```

यह कोड क्या करता है: समान त्रिज्या के दो वृत्त; दाईं ओर वाले के `make_jagged()` कॉल करने के बाद इसकी रूपरेखा एक बहुभुज बन जाती है (बिंदु संख्या अपरिवर्तित रहती है और खंड अब सुचारु रूप से परिवर्तित नहीं होते), जो तुरंत दिखाता है कि यह वास्तव में बहुभुज का पुनर्निर्माण करने के बजाय उसी बिंदु समूह पर एंकर मोड बदलता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-jagged.mp4" controls width="560"></video>

> नोट: `make_jagged` के बाद ऑब्जेक्ट अब भी एक VMobject है और अब भी भरने योग्य है, केवल इसकी रूपरेखा अब वक्र नहीं है; वक्र पुनः प्राप्त करने के लिए, फिर से `make_smooth()` कॉल करें।

### `VMobject.pointwise_become_partial`

```python
def pointwise_become_partial(self, vmobject: VMobject, a: float, b: float) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | आवश्यक | स्रोत ऑब्जेक्ट (इसका पथ पढ़ा जाता है) |
| `a` | `float` | आवश्यक | प्रारंभ अनुपात 0 से 1 (पथ के अनुदिश) |
| `b` | `float` | आवश्यक | अंत अनुपात 0 से 1; `[0, 1]` पूरा पथ है |

#### उदाहरण: चार चौथाई खंड + पूरा पथ

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से जोड़ें
        title = Text("07b-pointwise_become_partial", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        # —— वही वृत्त, एक बार में एक [a, b] खंड ट्रिम करते हुए, चार बार ——
        spans = [(0.0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.0)]   # "a / b" पैरामीटर
        for i, (a, b) in enumerate(spans):
            src = Circle(radius=0.9, color=TEAL, stroke_width=6)   # स्रोत ऑब्जेक्ट
            part = Circle(radius=0.9)   # वह ऑब्जेकट जो ट्रिम किया गया परिणाम प्राप्त करता है
            part.pointwise_become_partial(src, a, b)   # "vmobject / a / b" पैरामीटर
            part.set_stroke(TEAL, 6)
            part.move_to([-4.0 + i * 2.2, 1.2, 0])
            cap = Text("[%.2f, %.2f]" % (a, b), font_size=18, color=GREY_B).next_to(part, DOWN, buff=0.25)
            win.play(Create(part), FadeIn(cap), run_time=1.0)   # चार चौथाई चाप

        # —— [0, 1] पूरा पथ है (स्रोत ऑब्जेक्ट के समान लंबाई) ——
        src = Circle(radius=0.9, color=GOLD, stroke_width=6)
        whole = Circle(radius=0.9)
        whole.pointwise_become_partial(src, 0, 1)   # a=0, b=1: पूरा पथ
        whole.set_stroke(GOLD, 6).move_to([-1.0, -1.4, 0])
        cap = Text("[0, 1] = whole path", font_size=18, color=GREY_B).next_to(whole, DOWN, buff=0.25)
        win.play(Create(whole), FadeIn(cap), run_time=1.0)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 6: get_stroke_width —— वर्तमान स्ट्रोक चौड़ाई पढ़ना =======
```

यह कोड क्या करता है: समान त्रिज्या का एक वृत्त स्रोत है, और चार "प्राप्तकर्ता ऑब्जेक्ट" प्रत्येक `pointwise_become_partial(src, a, b)` कॉल करते हैं, इसलिए प्रत्येक को केवल एक चौथाई चाप मिलता है, कैप्शन पर अपने `[a, b]` के साथ। अंतिम वाला, `[0, 1]`, पूरा पथ प्राप्त करता है, जिसकी चाप लंबाई स्रोत ऑब्जेक्ट के समान है — यह `ShowPassingFlash` जैसे "केवल एक खंड प्रकट करें" प्रभावों के पीछे की अंतर्निहित विधि है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-partial.mp4" controls width="560"></video>

> नोट: `a > b` कोई त्रुटि नहीं उठाता, लेकिन जो आपको मिलता है वह एक उलटा (खाली / पीछे की ओर) पथ है; `a == b` एक बिंदु में विघटित हो जाता है। वास्तव में स्वीप प्रभाव करते समय आप आमतौर पर `b - a` को स्थिर रखते हैं और उस विंडो को साथ-साथ खिसकाते हैं।

### `VMobject.get_stroke_width`

```python
def get_stroke_width(self, background: bool = False) -> float:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `background` | `bool` | `False` | `False` वर्तमान स्ट्रोक चौड़ाई पढ़ता है; `True` पृष्ठभूमि स्ट्रोक चौड़ाई पढ़ता है (यदि कभी सेट नहीं किया गया तो 0) |

एक `float` लौटाता है।

#### उदाहरण: स्ट्रोक चौड़ाई पढ़ें → बदलें → फिर पढ़ें

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetWidthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से जोड़ें
        title = Text("07b-get_stroke_width", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        ln = Line([-4.4, 1.0, 0], [-0.4, 1.0, 0], color=BLUE, stroke_width=4)   # प्रारंभिक स्ट्रोक चौड़ाई 4 है
        info = Text("get_stroke_width() = %.1f" % ln.get_stroke_width(), font_size=24, color=WHITE)
        info.next_to(ln, DOWN, buff=0.4)
        win.play(Create(ln), FadeIn(info), run_time=1.0)   # रीडआउट 4.0 है

        ln.set_stroke(width=14)   # स्ट्रोक चौड़ाई बदलें
        info.become(Text("after set_stroke(width=14) = %.1f" % ln.get_stroke_width(),
                         font_size=24, color=WHITE).next_to(ln, DOWN, buff=0.4))
        win.play(Create(ln), run_time=0.9)   # रेखा मोटी हो जाती है
        win.play(FadeIn(info), run_time=0.8)   # रीडआउट 14.0 हो जाता है

        # —— background=True: यह "पृष्ठभूमि स्ट्रोक चौड़ाई" पढ़ता है (डिफ़ॉल्ट रूप से 0, और यदि कभी सेट नहीं किया गया तो 0) ——
        info2 = Text("get_stroke_width(background=True) = %.1f" % ln.get_stroke_width(background=True),
                     font_size=24, color=ORANGE).next_to(info, DOWN, buff=0.25)
        win.play(FadeIn(info2), run_time=0.9)   # "background=True" पैरामीटर
        win.play(Wait(1.6))   # रीडआउट देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 7: set_cap_style —— तीन रेखा एंड-कैप शैलियाँ ============
```

यह कोड क्या करता है: पहले एक रेखा `stroke_width=4` के साथ बनाई जाती है और `get_stroke_width()` रीडआउट कैप्शन पर रखा जाता है (4.0); फिर `set_stroke(width=14)` रेखा को मोटा करता है और वही रीडआउट 14.0 हो जाता है; अंतिम पंक्ति `background=True` रीडआउट दिखाती है — यह "पृष्ठभूमि स्ट्रोक" चैनल है, जिसे इस ऑब्जेक्ट ने कभी सेट नहीं किया, इसलिए यह 0.0 है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-strokewidth.mp4" controls width="560"></video>

> नोट: रीडआउट ठीक वही मान है जो आपने निर्माण के समय / `set_stroke` में दिया था (यह `scale()` के साथ नहीं बदलता), इसलिए स्ट्रोक चौड़ाई की भरपाई के लिए इसका उपयोग करते समय आपको स्वयं स्केल फ़ैक्टर से गुणा करना होगा।

### `VMobject.set_cap_style`

```python
def set_cap_style(self, cap_style: CapStyleType) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `cap_style` | `CapStyleType` | आवश्यक | रेखा एंड-कैप शैली। स्वीकृत मान हैं `CapStyleType.ROUND` (गोल) / `BUTT` (सपाट, ठीक अंतिम बिंदु पर रुकता है) / `SQUARE` (वर्गाकार, प्रत्येक सिरे से आधी स्ट्रोक चौड़ाई आगे बढ़ता है) / `AUTO` (स्ट्रोक डिफ़ॉल्ट का पालन करें) |

#### उदाहरण: तीन एंड-कैप शैलियाँ, केवल मोटी रेखा पर दिखती हैं

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CapStyleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से जोड़ें
        title = Text("07b-set_cap_style", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        from manim import CapStyleType   # तीन एंड-कैप शैलियों का एनम
        styles = [("ROUND", CapStyleType.ROUND), ("BUTT", CapStyleType.BUTT),
                  ("SQUARE", CapStyleType.SQUARE)]   # "cap_style" पैरामीटर
        for i, (name, style) in enumerate(styles):
            ln = Line([-4.4, 1.4 - i * 1.5, 0], [-1.2, 1.4 - i * 1.5, 0],
                      color=TEAL, stroke_width=40)   # केवल मोटी रेखा ही एंड कैप को दृश्यमान बनाती है
            ln.set_cap_style(style)   # "cap_style=CapStyleType.%s" पैरामीटर % name
            cap = Text("CapStyleType.%s" % name, font_size=20, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=1.0)   # तीनों एंड कैप बारी-बारी से प्रकट होते हैं
        win.play(Wait(1.6))   # तुलना करने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 8: change_anchor_mode —— दो मोड, smooth / jagged ======
```

यह कोड क्या करता है: समान लंबाई और मोटाई (`stroke_width=40`) की तीन रेखाओं को ऊपर से नीचे तक `ROUND` / `BUTT` / `SQUARE` पर सेट किया जाता है: गोल कैप दोनों सिरों पर अर्धवृत्त में उभरता है, सपाट कैप ठीक अंतिम बिंदु पर रुकता है, और वर्गाकार कैप प्रत्येक ओर आधी स्ट्रोक चौड़ाई आगे बढ़ता है (इसलिए यह सबसे लंबा दिखता है)। पतली रेखा के साथ ये तीनों लगभग अलग नहीं पहचाने जा सकते, इसलिए इन्हें प्रदर्शित करने के लिए मोटी रेखा आवश्यक है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-capstyle.mp4" controls width="560"></video>

> नोट: यह एक **स्ट्रोक** गुण है और केवल खुले पथ के दोनों सिरों को प्रभावित करता है; बंद पथ (एक वृत्त, एक आयत) के कोई अंतिम बिंदु नहीं होते, इसलिए इसे सेट करने से कोई दिखने वाला अंतर नहीं पड़ता।

### `VMobject.change_anchor_mode`

```python
def change_anchor_mode(self, mode: Literal["jagged", "smooth"]) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mode` | `str` | आवश्यक | केवल दो मान स्वीकार करता है `"smooth"` (चिकना) और `"jagged"` (कोना), जो वास्तव में `make_smooth`/`make_jagged` के पीछे का अंतर्निहित स्विच हैं |

#### उदाहरण: वही शीर्ष समूह स्मूद मोड में और कोना मोड में

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AnchorModeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से जोड़ें
        title = Text("07b-change_anchor_mode", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        verts = [[-3.0, 0.8, 0], [-1.4, -0.8, 0], [0.2, 1.0, 0], [1.8, -0.6, 0]]
        smooth = Polygon(*verts, color=GREEN, stroke_width=5)
        smooth.change_anchor_mode("smooth")   # "mode="smooth"" पैरामीटर
        smooth.shift(UP * 0.9 + LEFT * 1.4)
        jagged = Polygon(*verts, color=ORANGE, stroke_width=5)
        jagged.change_anchor_mode("jagged")   # "mode="jagged"" पैरामीटर
        jagged.shift(DOWN * 1.2 + LEFT * 1.4)
        cap1 = Text('mode="smooth"', font_size=20, color=GREEN).next_to(smooth, RIGHT, buff=0.4)
        cap2 = Text('mode="jagged"', font_size=20, color=ORANGE).next_to(jagged, RIGHT, buff=0.4)
        win.play(Create(smooth), FadeIn(cap1), run_time=1.2)   # स्मूद मोड
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # कोना मोड
        win.play(Wait(1.6))   # तुलना करने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 9: apply_function —— कस्टम विरूपण और about बिंदु ===
```

यह कोड क्या करता है: शीर्षों का वही समूह दो बार बनाया जाता है, एक `change_anchor_mode("smooth")` के साथ और एक `"jagged"` के साथ, दोनों मोड एक के ऊपर एक — हरा वाला कोनों पर वक्रित है और नारंगी वाले में सख्त कोने हैं; `make_smooth()` / `make_jagged()` केवल इन दो मानों के चारों ओर के रैपर हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-anchor.mp4" controls width="560"></video>

> नोट: `mode` केवल दो स्ट्रिंग `"smooth"`/`"jagged"` स्वीकार करता है (शुरुआती दस्तावेज़ों में लिखा गया `"corners"` गलत है और `ValueError` उठाता है)।

### `VMobject.apply_function` (`about_point` / `about_edge` का अपस्ट्रीम में कोई प्रभाव नहीं)

```python
def apply_function(self, function: MappingFunction, *, about_point: Point3DLike | None = None, about_edge: Vector3DLike | None = None) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `function` | `callable` | आवश्यक | एक फ़ंक्शन जो एक बिंदु लेता है और एक नया बिंदु लौटाता है; प्रति-बिंदु कोई भी मैपिंग **स्वीकार करता है** (उदाहरण चार देता है: एक तरंग, एक स्केल, एक स्केल + स्थानांतरण, और केवल y को दबाना) |
| `about_point` | `array-like \| None` | `None` | **इस पर भरोसा न करें**: ManimCE 0.21 का `apply_function` इस पैरामीटर को नहीं पढ़ता — इसे पास करना या न करना बिल्कुल एक ही परिणाम देता है (परीक्षण में, सभी चारों प्रकार एक ही स्थान पर केंद्रित होते हैं), जबकि RTM संदर्भ बिंदु के चारों ओर रूपांतरित करता है, इसलिए **दोनों इंजन अलग-अलग तरीके से बनाते हैं**, यही कारण है कि उदाहरण इसे प्रदर्शित नहीं करता |
| `about_edge` | `array-like \| None` | `None` | ऊपर के समान (अपस्ट्रीम में भी अनदेखा) |

#### उदाहरण: चार प्रति-बिंदु मैपिंग

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ApplyFunctionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से जोड़ें
        title = Text("07b-apply_function", font_size=30, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        # —— प्रति-बिंदु विरूपण: x को बदलने वाली साइन तरंग ——
        wave = lambda p: p + 0.35 * np.sin(p[1] * PI) * RIGHT   # "function" पैरामीटर: बिंदु-दर-बिंदु x बदलें
        a = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to([-3.6, 1.2, 0])
        a.apply_function(wave)   # "function" पैरामीटर
        cap1 = Text("apply_function(wave)", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.25)
        win.play(Create(a), FadeIn(cap1), run_time=1.0)   # वर्ग एक लहरदार किनारे में मुड़ जाता है

        # —— सब कुछ स्केल अप करें: p * 1.5 ——
        b = Square(side_length=1.2, color=GREEN).set_fill(GREEN, 0.6).move_to([1.2, 1.2, 0])
        b.apply_function(lambda p: p * 1.5)   # "function" पैरामीटर: एक समान स्केल
        cap2 = Text("function = p * 1.5", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.25)
        win.play(Create(b), FadeIn(cap2), run_time=1.0)   # पूरा वर्ग बड़ा हो जाता है

        # —— स्केल + स्थानांतरण: p * 0.8 + UP * 0.4 ——
        c = Square(side_length=1.2, color=RED).set_fill(RED, 0.6).move_to([1.2, -1.4, 0])
        c.apply_function(lambda p: p * 0.8 + UP * 0.4)   # "function" पैरामीटर: स्केल करें और फिर पूरी चीज़ को ऊपर खिसकाएँ
        cap3 = Text("function = p * 0.8 + UP*0.4", font_size=18, color=GREY_B).next_to(c, UP, buff=0.3)   #caption on top; the bottom belongs to the purple square
        win.play(Create(c), FadeIn(cap3), run_time=1.0)   # सिकुड़ा और ऊपर खिसका

        # —— केवल एक निर्देशांक बदलें: y को दबाएँ ——
        d = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 0.6).move_to([4.2, -1.4, 0])
        d.apply_function(lambda p: p * [1.0, 0.5, 1.0])   # "function" पैरामीटर: केवल y को दबाएँ
        cap4 = Text("function = p * [1, 0.5, 1]", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.25)
        win.play(Create(d), FadeIn(cap4), run_time=1.0)   # वर्ग दब जाता है
        win.play(Wait(1.6))   # तुलना करने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: चारों में से प्रत्येक वर्ग को एक `function` दिया जाता है।

- साइन तरंग ऊर्ध्वाधर किनारों को एक तरंग में मोड़ देती है;
- `p * 1.5` सब कुछ स्केल अप करता है;
- `p * 0.8 + UP * 0.4` इसे सिकोड़ता है और ऊपर ले जाता है;
- `p * [1, 0.5, 1]` केवल y को आधा कर देता है।

चारों बिंदु-दर-बिंदु नए निर्देशांक लिखते हैं, इसलिए वर्ग वास्तव में विकृत होता है (यह पूरे ऑब्जेक्ट का स्थानांतरण नहीं है), और `function` को तीन संख्याएँ `[x, y, z]` लौटानी चाहिए।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-applyfunc.mp4" controls width="560"></video>

> नोट: `function` **निरपेक्ष निर्देशांक** प्राप्त करता है (ऑब्जेक्ट के केंद्र के सापेक्ष निर्देशांक नहीं), इसलिए `p * 1.5` ऑब्जेक्ट को मूल बिंदु से दूर धकेलता है — इसे उसी स्थान पर स्केल करने के लिए आपको स्वयं `center + (p - center) * 1.5` लिखना होगा (पहले `center` की गणना करें और उसे एक चर में संग्रहीत करें)।

---

इन्हें भी देखें: [VMobject शैलियाँ (1)](07-VMobject-शैलियाँ-1-फ़िल-स्ट्रोक-और-पूर्ण-ऑब्जेक्ट-शैली.md) · [मूल आकृतियाँ](01-आधारभूत-आकृतियाँ-1-चाप-वृत्त-और-बिंदु.md) · [रेखाएँ और तीर](02-रेखाएँ-और-तीर-1-रेखाखंड-बिंदुयुक्त-रेखाएँ-और-तीर.md)
