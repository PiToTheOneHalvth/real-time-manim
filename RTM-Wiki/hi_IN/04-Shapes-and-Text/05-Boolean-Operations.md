# बूलियन संक्रियाएँ

ये क्लास `mobject/geometry/boolean_ops.py` में परिभाषित हैं; इनपुट और आउटपुट दोनों `VMobject` हैं — आकृतियों के पाथ बंद और भरने योग्य होने चाहिए।

चारों फ़ंक्शनों में से प्रत्येक के लिए एक उदाहरण है, और प्रत्येक "इनपुट आकृतियाँ → परिणाम" को साथ-साथ खींचता है और रास्ते में एक बार शैली `**kwargs` बदलता है।

> **परिणाम एक नया ऑब्जेक्ट है**: चारों फ़ंक्शन एक **बिल्कुल नया** `VMobject` लौटाते हैं, अर्थात् संघ / अंतर / प्रतिच्छेद / सममित अंतर की रूपरेखा। आपके द्वारा पास किए गए मूल ऑब्जेक्ट बदले नहीं जाते — प्रत्येक उदाहरण तुलना के लिए मूल `a`/`b` को बिना छेड़े स्क्रीन पर वापस रखता है।
>
> शैली `**kwargs` (`color`, `stroke_width`, `.set_fill(...)` आदि) सीधे रिटर्न मान पर काम करती हैं।

## पैरामीटर

### `Union`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | required | विलय में भाग लेने वाली आकृतियाँ (कम से कम 2); उदाहरण 2-आकृति और 3-आकृति दोनों स्थितियाँ दिखाता है |
| `**kwargs` | — | — | परिणाम `VMobject` को दी गई शैली; उदाहरण `color=GOLD, stroke_width=6` और `.set_fill(GOLD, 0.85)` का उपयोग करता है |

Union: कई आकृतियों को एक रूपरेखा में मिलाएँ, जहाँ वे अतिव्यापी हों वहाँ केवल एक परत रखें।

#### उदाहरण: 2 आकृतियाँ / 3 आकृतियाँ / शैली kwargs / मूल अपरिवर्तित

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class UnionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("05-Union", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— दो आकृतियों का संघ: अतिव्यापन में केवल एक रूपरेखा परत रहती है ——
        a = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.55 + UP * 1.2)
        b = Square(side_length=1.5, color=RED).shift(RIGHT * 0.55 + UP * 1.2)
        src = inputs(a, b).move_to([-4.4, 1.2, 0])
        merged = Union(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.2, 0])   # "*vmobjects" पैरामीटर
        win.play(FadeIn(src), FadeIn(Text("a + b", font_size=18, color=GREY_B).next_to(src, DOWN, buff=0.25)), run_time=0.5)
        win.play(FadeIn(merged), FadeIn(Text("Union(a, b, color=GREEN)", font_size=18, color=GREY_B).next_to(merged, DOWN, buff=0.25)), run_time=0.6)

        # —— तीन आकृतियों का संघ: फिर भी केवल एक रूपरेखा ——
        c = Circle(radius=0.7, color=TEAL).move_to([2.2, 1.9, 0])
        d = Square(side_length=1.1, color=ORANGE).move_to([3.3, 0.9, 0])
        e = Triangle(color=PURPLE).scale(0.65).move_to([2.0, 0.7, 0])
        three = Union(c, d, e).set_fill(PURPLE, 0.35).move_to([2.7, 1.2, 0])
        win.play(FadeIn(three), FadeIn(Text("Union(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.25)), run_time=0.6)

        # —— शैली kwargs: संघ भी एक साधारण VMobject है ——
        a2 = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.5 + DOWN * 1.6)
        b2 = Square(side_length=1.4, color=RED).shift(RIGHT * 0.5 + DOWN * 1.6)
        src2 = inputs(a2, b2).move_to([-4.4, -1.7, 0])
        styled = Union(a2, b2, color=GOLD, stroke_width=6).set_fill(GOLD, 0.85).move_to([-1.0, -1.7, 0])   # "**kwargs" पैरामीटर
        win.play(FadeIn(src2), run_time=0.4)
        win.play(FadeIn(styled), FadeIn(Text("color=GOLD stroke_width=6 fill=0.85", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=0.6)

        # —— मूल अप्रभावित हैं: तुलना के लिए a / b को जैसे थे वैसे वापस रखें ——
        originals = VGroup(a.copy(), b.copy()).move_to([2.7, -1.7, 0])
        win.play(FadeIn(originals), FadeIn(Text("originals a / b unchanged", font_size=18, color=GREY_B).next_to(originals, DOWN, buff=0.25)), run_time=0.6)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: Difference —— अंतर ===============================
```

यह कोड क्या करता है: स्क्रीन पर चार तुलना ब्लॉक रखे गए हैं।

- ऊपर बाएँ पहले भाग लेने वाले वृत्त और वर्ग को रखता है (तुलना के लिए हल्के फ़िल के साथ), और दाईं ओर `Union(a, b, color=GREEN)` का परिणाम बैठता है।
- फिर तीन आकृतियों पर `Union(c, d, e)` लगाया जाता है और परिणाम में अभी भी केवल एक बाहरी रूपरेखा होती है।
- नीचे बाएँ `color=GOLD, stroke_width=6` और `.set_fill(GOLD, 0.85)` दोनों लगाता है, जो सिद्ध करता है कि रिटर्न मान एक साधारण `VMobject` है।
- अंत में मूल `a`/`b` को स्क्रीन पर वापस रखा जाता है और उनकी आकृतियाँ पूरी तरह अपरिवर्तित रहती हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-union.mp4" controls width="560"></video>

> नोट:
>
> - भाग लेने वाली आकृतियाँ **बंद** होनी चाहिए; `Circle`/`Square`/`Polygon` सभी काम करते हैं; `Line` जैसी गैर-बंद ऑब्जेक्ट के साथ परिणाम भरोसेमंद नहीं होता।
> - संघ में रूपरेखा पाथ की संख्या "दिखाई देने वाली सीमाओं" की संख्या के बराबर होती है, इसलिए यह आकृतियों की साधारण "परत" नहीं है।

### `Difference`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `subject` | `VMobject` | required | वह मुख्य आकृति जिससे घटाया जा रहा है |
| `clip` | `VMobject` | required | घटाने के लिए उपयोग की जाने वाली आकृति (इसे मुख्य आकृति से काटें) |
| `**kwargs` | — | — | परिणाम शैली; उदाहरण `color=PURPLE, stroke_width=6` का उपयोग करता है |

Difference: `subject` में से वह भाग घटाएँ जो `clip` से अतिव्यापी है। **घटाव की दिशा होती है**, इसलिए दोनों पैरामीटर बदलने पर अलग परिणाम मिलता है।

#### उदाहरण: वृत्त घटा वर्ग / वर्ग घटा वृत्त / शैली kwargs / छेद काटकर वलय बनाना

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DifferenceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("05-Difference", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— subject घटा clip: वर्ग वृत्त का एक टुकड़ा काट लेता है ——
        subj = Circle(radius=1.0, color=BLUE).move_to([-4.4, 1.3, 0])
        clip = Square(side_length=1.4, color=RED).move_to([-3.8, 0.9, 0])
        diff = Difference(subj, clip, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.3, 0])   # "subject / clip" पैरामीटर
        win.play(FadeIn(inputs(subj, clip)), FadeIn(diff),
                 FadeIn(Text("Difference(circle, square)", font_size=18, color=GREY_B).next_to(diff, DOWN, buff=0.25)), run_time=0.7)

        # —— बदला हुआ: वर्ग घटा वृत्त (घटाव की दिशा होती है) ——
        subj2 = Square(side_length=1.6, color=ORANGE).move_to([2.2, 1.3, 0])
        clip2 = Circle(radius=0.85, color=TEAL).move_to([2.9, 1.3, 0])
        diff2 = Difference(subj2, clip2, color=ORANGE).set_fill(ORANGE, 0.5).move_to([4.7, 1.3, 0])
        win.play(FadeIn(inputs(subj2, clip2)), FadeIn(diff2),
                 FadeIn(Text("Difference(square, circle)", font_size=18, color=GREY_B).next_to(diff2, DOWN, buff=0.25)), run_time=0.7)

        # —— शैली kwargs ——
        subj3 = Circle(radius=0.95, color=PURPLE).move_to([-4.4, -1.7, 0])
        clip3 = Triangle(color=GOLD).scale(0.9).move_to([-3.9, -1.9, 0])
        diff3 = Difference(subj3, clip3, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.0, -1.7, 0])   # "**kwargs" पैरामीटर
        win.play(FadeIn(inputs(subj3, clip3)), FadeIn(diff3),
                 FadeIn(Text("color=PURPLE stroke_width=6 fill=0.8", font_size=18, color=GREY_B).next_to(diff3, DOWN, buff=0.25)), run_time=0.7)

        # —— कट-आउट: जब clip पूरी तरह subject के अंदर हो तो परिणाम एक "छेद" होता है ——
        ring = Difference(Circle(radius=0.95, color=RED).move_to([2.7, -1.7, 0]),
                          Circle(radius=0.5, color=RED).move_to([2.7, -1.7, 0]),
                          color=RED).set_fill(RED, 0.7)   # भीतरी वृत्त खाली रहता है = एक वलय
        win.play(FadeIn(ring), FadeIn(Text("cut out inside (ring)", font_size=18, color=GREY_B).next_to(ring, DOWN, buff=0.25)), run_time=0.7)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: Intersection —— प्रतिच्छेद ===========================
```

यह कोड क्या करता है: चारों उदाहरण बारी-बारी से अंतर के मुख्य बिंदु लेते हैं।

- पहला है "वर्ग वृत्त का एक टुकड़ा काट लेता है"।
- दूसरा पैरामीटर बदलता है (वर्ग घटा वृत्त) और परिणामी आकृति स्पष्ट रूप से अलग होती है, जिससे पता चलता है कि क्रम मायने रखता है।
- तीसरा `color`/`stroke_width`/`.set_fill` लगाता है।
- चौथा `clip` को पूरी तरह `subject` के अंदर रखता है, जिससे भीतरी वृत्त के आकार का छेद बनता है — जो ठीक एक वलय खींचता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-difference.mp4" controls width="560"></video>

> नोट:
>
> - `Difference` एक ही बूलियन घटाव करता है और स्वतः "वलय में छेद" नहीं बनाता; वलय "भीतरी वृत्त के पूरी तरह कट जाने" का स्वाभाविक परिणाम है।
> - कई छेद बनाने के लिए बार-बार घटाएँ, या सममित अंतर के लिए `Exclusion` पर स्विच करें।

### `Intersection`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | required | प्रतिच्छेद में भाग लेने वाली आकृतियाँ (कम से कम 2); उदाहरण 2 और 3 का उपयोग करता है |
| `**kwargs` | — | — | परिणाम शैली; उदाहरण `color=ORANGE, stroke_width=6` का उपयोग करता है |

Intersection: केवल वह सामान्य क्षेत्र रखें जहाँ सभी आकृतियाँ अतिव्यापी हों।

#### उदाहरण: दो वृत्त / तीन वृत्त / शैली kwargs / पूरी तरह अलग खाली परिणाम

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntersectionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("05-Intersection", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— दो आकृतियाँ: केवल सामान्य क्षेत्र रखें ——
        a = Circle(radius=0.9, color=BLUE).move_to([-4.6, 1.2, 0])
        b = Circle(radius=0.9, color=RED).move_to([-3.4, 1.2, 0])
        inter = Intersection(a, b, color=YELLOW).set_fill(YELLOW, 0.8).move_to([-1.4, 1.2, 0])   # "*vmobjects" पैरामीटर
        win.play(FadeIn(inputs(a, b)), FadeIn(inter),
                 FadeIn(Text("Intersection(a, b)", font_size=18, color=GREY_B).next_to(inter, DOWN, buff=0.25)), run_time=0.7)

        # —— तीन आकृतियाँ: सामान्य क्षेत्र छोटा है ——
        c = Circle(radius=0.85, color=TEAL).move_to([2.1, 1.4, 0])
        d = Circle(radius=0.85, color=GREEN).move_to([3.3, 1.4, 0])
        e = Circle(radius=0.85, color=PURPLE).move_to([2.7, 0.4, 0])
        three = Intersection(c, d, e, color=WHITE).set_fill(WHITE, 0.8).move_to([2.7, 1.3, 0])
        win.play(FadeIn(three), FadeIn(Text("Intersection(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.25)), run_time=0.7)

        # —— शैली kwargs ——
        a2 = Square(side_length=1.5, color=BLUE).move_to([-4.6, -1.8, 0])
        b2 = Circle(radius=0.95, color=RED).move_to([-3.9, -1.4, 0])
        styled = Intersection(a2, b2, color=ORANGE, stroke_width=6).set_fill(ORANGE, 0.9).move_to([-1.4, -1.8, 0])   # "**kwargs" पैरामीटर
        win.play(FadeIn(inputs(a2, b2)), FadeIn(styled),
                 FadeIn(Text("color=ORANGE stroke_width=6", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=0.7)

        # —— जब कोई अतिव्यापन नहीं हो तो प्रतिच्छेद खाली होता है: एक छोटा संकेत दें (खाली परिणाम कुछ नहीं खींचता) ——
        far = Intersection(Circle(radius=0.6, color=GOLD).move_to([2.0, -1.8, 0]),
                           Circle(radius=0.6, color=GOLD).move_to([4.4, -1.8, 0]), color=GOLD)
        win.play(FadeIn(Text("fully separated -> empty result", font_size=18, color=GREY_B).move_to([3.2, -2.6, 0])), run_time=0.5)
        win.play(FadeIn(far.set_fill(GOLD, 0.8)), run_time=0.5)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 4: Exclusion —— सममित अंतर ======================
```

यह कोड क्या करता है: चारों उदाहरण प्रत्येक एक स्थिति खींचते हैं।

- बाईं ओर के दो वृत्त बीच में "लेंस" क्षेत्र बनाते हैं।
- ऊपर दाईं ओर के तीन वृत्तों का प्रतिच्छेद किया जाता है और सामान्य क्षेत्र छोटा होता है।
- नीचे बाएँ वर्ग और वृत्त पर स्विच करके एक शैली लगाई जाती है।
- नीचे दाईं ओर दो वृत्तों को पूरी तरह अलग रखा गया है; प्रतिच्छेद में कुछ नहीं है, इसलिए स्क्रीन पर केवल व्याख्या की एक पंक्ति बचती है — अतः चित्र में कोई नई आकृति न दिखना **सामान्य परिणाम** है, रेंडर विफलता नहीं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-intersection.mp4" controls width="560"></video>

> नोट:
>
> - जब आकृतियाँ बिल्कुल भी प्रतिच्छेद नहीं करतीं तो परिणाम एक खाली ऑब्जेक्ट होता है: यह फिर भी एक `VMobject` लौटाता है, बस उसमें कोई दृश्य बिंदु नहीं होता।
> - एनिमेशन लिखते समय, यह पता लगाने के लिए प्रतीक्षा न करें कि `Create`/`Write` चलाने के बाद "कुछ नहीं" है — पहले पुष्टि करें कि दोनों आकृतियाँ वास्तव में अतिव्यापी हैं।

### `Exclusion`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `subject` | `VMobject` | required | मुख्य आकृति |
| `clip` | `VMobject` | required | मुख्य आकृति के साथ सममित अंतर लेने वाली आकृति |
| `**kwargs` | — | — | परिणाम शैली; उदाहरण `color=PURPLE, stroke_width=6` का उपयोग करता है |

सममित अंतर (XOR): `subject` और `clip` के वे भाग रखें जो **अतिव्यापी नहीं** हैं, और अतिव्यापन काट दें।

#### उदाहरण: वृत्त और वर्ग / वृत्त और वृत्त (दो अर्धचंद्र) / शैली kwargs

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ExclusionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("05-Exclusion", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— वृत्त और वर्ग: केवल गैर-अतिव्यापी भाग रखें (अतिव्यापन काट दें) ——
        a = Circle(radius=0.95, color=BLUE).move_to([-4.5, 1.2, 0])
        b = Square(side_length=1.5, color=RED).move_to([-3.7, 1.2, 0])
        ex = Exclusion(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.3, 1.2, 0])   # "subject / clip" पैरामीटर
        win.play(FadeIn(inputs(a, b)), FadeIn(ex),
                 FadeIn(Text("Exclusion(circle, square)", font_size=18, color=GREY_B).next_to(ex, DOWN, buff=0.25)), run_time=0.7)

        # —— दो वृत्त: आपको दो अर्धचंद्र मिलते हैं (XOR) ——
        c = Circle(radius=0.85, color=ORANGE).move_to([2.2, 1.2, 0])
        d = Circle(radius=0.85, color=TEAL).move_to([3.2, 1.2, 0])
        ex2 = Exclusion(c, d, color=YELLOW).set_fill(YELLOW, 0.7).move_to([4.6, 1.2, 0])
        win.play(FadeIn(inputs(c, d)), FadeIn(ex2),
                 FadeIn(Text("Exclusion(circle, circle) = two crescents", font_size=18, color=GREY_B).next_to(ex2, DOWN, buff=0.25)), run_time=0.7)

        # —— शैली kwargs ——
        a2 = Circle(radius=0.9, color=PURPLE).move_to([-4.5, -1.7, 0])
        b2 = Triangle(color=GOLD).scale(0.95).move_to([-3.6, -1.8, 0])
        ex3 = Exclusion(a2, b2, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.3, -1.7, 0])   # "**kwargs" पैरामीटर
        win.play(FadeIn(inputs(a2, b2)), FadeIn(ex3),
                 FadeIn(Text("color=PURPLE stroke_width=6", font_size=18, color=GREY_B).next_to(ex3, DOWN, buff=0.25)), run_time=0.7)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: तीन उदाहरण।

- पहला एक वृत्त और एक वर्ग का सममित अंतर लेता है, और अतिव्यापी क्षेत्र काट दिया जाता है।
- दूसरा दो प्रतिच्छेदी वृत्तों का सममित अंतर लेता है और बाएँ-दाएँ दो अर्धचंद्र देता है — व्यवहार में XOR ऐसा दिखता है।
- तीसरा `color`/`stroke_width`/`.set_fill` लगाता है, जो दिखाता है कि रिटर्न मान अन्य तीन फ़ंक्शनों की तरह ही एक साधारण `VMobject` है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-exclusion.mp4" controls width="560"></video>

> नोट: `Exclusion(a, b)` और `Union(a, b)` सटीक पूरक हैं — एक केवल गैर-अतिव्यापी भाग रखता है, दूसरा केवल संघ की रूपरेखा रखता है।
>
> यह जोड़ी अक्सर "कट-आउट हाइलाइटिंग" के लिए साथ में उपयोग की जाती है: पहले `Union` बनाएँ, फिर `Exclusion` को ओवरले करें, और दृश्य रूप से आपको "समग्र रूपरेखा + काटकर निकाला गया प्रतिच्छेद" मिलता है।

---

इन्हें भी देखें: [बहुभुज और तारे](03-Polygons-and-Stars.md) · [आयत और विशेष बहुभुज](03b-Rectangles-and-Special-Polygons.md) · [VMobject शैलियाँ](07-VMobject-Styles.md)