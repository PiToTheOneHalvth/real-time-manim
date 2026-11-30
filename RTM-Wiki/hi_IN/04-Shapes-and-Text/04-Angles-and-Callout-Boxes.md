# कोण और कॉलआउट बॉक्स (1): कोण और हाइलाइट बॉक्स

`Angle`/`RightAngle` `line.py` में हैं, कॉलआउट-बॉक्स क्लासें `shape_matchers.py` में हैं। प्रत्येक उदाहरण फ़ंक्शन के प्रत्येक **भरने योग्य पैरामीटर** को एक बार बदलता है, और तुलना के लिए एक ही वीडियो में श्रृंखलाबद्ध किया जाता है।

## पैरामीटर

### `Angle`

```python
def __init__(self, line1: Line, line2: Line, radius: float | None = None, quadrant: AngleQuadrant = (1, 1), other_angle: bool = False, dot: bool = False, dot_radius: float | None = None, dot_distance: float = 0.55, dot_color: ParsableManimColor = WHITE, elbow: bool = False, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `line1` | `Line` | आवश्यक | पहली भुजा। कोई भी `Line`/`Arrow` **स्वीकार करता है** (उदाहरण में दोनों भुजाएँ एक ही बिंदु से शुरू होती हैं) |
| `line2` | `Line` | आवश्यक | दूसरी भुजा। एक ऑब्जेक्ट का उपयोग केवल एक कोण चिह्नित करने के लिए किया जा सकता है; दो कोण चिह्नित करने के लिए, दो प्रतियाँ पास करें |
| `radius` | `float \| None` | `None` | चिह्नन चाप की त्रिज्या। कोई भी धनात्मक संख्या **स्वीकार करता है**; छोड़ने पर यह दोनों भुजाओं से प्राप्त होती है (उदाहरण तीन स्थितियों में 0.45 से 1.5 का उपयोग करता है) |
| `quadrant` | `tuple[int, int]` | `(1, 1)` | चार चतुर्थांशों में से एक चुनें: `(1,1)` / `(-1,1)` / `(1,-1)` / `(-1,-1)`; उदाहरण सभी चारों खींचता है |
| `other_angle` | `bool` | `False` | दूसरी भुजा (रिफ्लेक्स कोण) खींचें। उदाहरण `True` के लिए बड़ा लाल चाप देता है |
| `dot` | `bool` | `False` | चाप के अंदर एक बिंदु जोड़ें (कोण का "आकार" दर्शाने के लिए) |
| `dot_radius` | `float \| None` | `None` | बिंदु की त्रिज्या; छोड़ने पर यह चाप की त्रिज्या का 1/10 होती है |
| `dot_distance` | `float` | `0.55` | सापेक्ष बिंदु स्थिति: शीर्ष पर 0, चाप पर 1 |
| `dot_color` | `ManimColor` | `WHITE` | बिंदु का रंग (उदाहरण पीले बिंदु का उपयोग करता है) |
| `elbow` | `bool` | `False` | चाप के बजाय समकोण एल्बो का उपयोग करें (समकोण खींचने का सबसे आसान तरीका) |
| `get_value(degrees=False)` | मेथड | — | **उपयोग न करें**: ManimCE 0.21 में एक अपस्ट्रीम बग — `Angle` में `angle_value` विशेषता नहीं है, इसलिए दोनों इंजन क्रैश हो जाते हैं। कोण पढ़ने के लिए, दोनों भुजाओं के `get_angle()` का अंतर उपयोग करें (उदाहरण का अंतिम ब्लॉक ठीक यही करता है) |

#### उदाहरण: त्रिज्या / चार चतुर्थांश / रिफ्लेक्स कोण / बिंदु / समकोण एल्बो

एक पंक्ति में चार `quadrant` मान, फिर `other_angle=True`, `dot` परिवार, और `elbow=True` बारी-बारी से, प्रत्येक सेल में एक पैरामीटर कैप्शन।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("04-Angle", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— चार चतुर्थांश मान: वही कोण, चिह्नन चाप अलग चतुर्थांश में खींचा गया ——
        quads = [(1, 1), (-1, 1), (1, -1), (-1, -1)]   # "quadrant" पैरामीटर
        for i, q in enumerate(quads):
            l1 = Line(ORIGIN, RIGHT * 1.6)   # "line1" पैरामीटर
            l2 = Line(ORIGIN, UP * 1.6)   # "line2" पैरामीटर
            ang = Angle(l1, l2, radius=0.45, quadrant=q, color=ORANGE)   # "radius / quadrant" पैरामीटर
            grp = VGroup(l1, l2, ang).move_to([-4.3 + i * 2.6, 1.5, 0])
            cap = Text("quadrant=%s" % (q,), font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
            win.play(Create(grp), FadeIn(cap), run_time=0.5)   # कोणों को एक-एक करके खींचें + चतुर्थांश कैप्शन

        # —— other_angle (रिफ्लेक्स कोण) + dot परिवार: चाप के अंदर एक बिंदु जोड़ें और उसकी त्रिज्या/स्थिति/रंग बदलें ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        big = Angle(l1, l2, radius=1.5, other_angle=True, color=RED)   # "other_angle=True" पैरामीटर
        grp = VGroup(l1, l2, big).move_to([-1.4, -1.6, 0])
        cap = Text("other_angle=True", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=0.5)   # रिफ्लेक्स कोण + कैप्शन

        l1b = Line(ORIGIN, RIGHT * 1.6)   # दूसरी भुजा की एक और प्रतिलिपि (एक ऑब्जेक्ट केवल एक कोण चिह्नित कर सकता है)
        l2b = Line(ORIGIN, UP * 1.6)
        marked = Angle(l1b, l2b, radius=1.0, dot=True, dot_radius=0.12,
                       dot_distance=0.75, dot_color=YELLOW, color=TEAL)   # "dot / dot_radius / dot_distance / dot_color" पैरामीटर
        grp2 = VGroup(l1b, l2b, marked).move_to([1.6, -1.6, 0])
        cap2 = Text("dot=True dot_distance=0.75", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=0.5)   # बिंदु के साथ + कैप्शन

        # —— elbow=True: चाप के बजाय समकोण एल्बो का उपयोग करें; get_value() कोण मान पढ़ता है ——
        l1c = Line(ORIGIN, RIGHT * 1.6)
        l2c = Line(ORIGIN, UP * 1.6)
        elbow = Angle(l1c, l2c, radius=0.6, elbow=True, color=PURPLE)   # "elbow=True" पैरामीटर
        grp3 = VGroup(l1c, l2c, elbow).move_to([4.4, -1.6, 0])
        # get_value() ManimCE 0.21 में अपस्ट्रीम में टूटा हुआ है (Angle में angle_value विशेषता नहीं है,
        # दोनों इंजन क्रैश हो जाते हैं), इसलिए यहाँ हम वही मान दोनों भुजाओं के दिशा-कोणों के अंतर से पढ़ते हैं
        deg = (l2c.get_angle() - l1c.get_angle()) % (2 * PI)
        cap3 = Text("elbow=True (%.1f deg)" % (deg / PI * 180),
                    font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)   # दोनों दिशा-कोणों का अंतर = 90.0
        win.play(Create(grp3), FadeIn(cap3), run_time=0.6)   # एल्बो + कोण रीडआउट
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: Angle.from_three_points —— तीन बिंदुओं से कोण ======
```

यह कोड क्या करता है: पहली पंक्ति में समान दो भुजाओं वाले चार समूह हैं, केवल `quadrant` बदलता है, इसलिए चारों चतुर्थांशों के चिह्नन चाप एक के बाद एक दिखाई देते हैं — एक नज़र में पता चलता है कि यह पैरामीटर चुनता है "चाप किस ओर खींचा जाए"। इसके बाद:

- `other_angle=True` दूसरी ओर लाल रिफ्लेक्स कोण खींचता है;
- `dot=True`+`dot_radius`+`dot_distance`+`dot_color` चाप के अंदर एक बिंदु रखते हैं जिसकी स्थिति, आकार और रंग सभी समायोज्य हैं;
- अंत में, `elbow=True` चाप को समकोण एल्बो से बदल देता है और दोनों भुजाओं के दिशा-कोणों के अंतर से `90.0` पढ़कर कैप्शन पर लिखता है (`get_value()` स्वयं अपस्ट्रीम में टूटा हुआ है, पैरामीटर तालिका देखें)।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle.mp4" controls width="560"></video>

> नोट: जब `radius` छोड़ा जाता है तो यह दोनों भुजाओं से प्राप्त होता है; बहुत छोटी भुजाओं के साथ चिह्नन चाप शीर्ष से चिपक जाता है, इसलिए यदि आप निश्चित आकार चाहते हैं तो इसे स्पष्ट रूप से पास करें; `quadrant` और `other_angle` दो अलग चीज़ें हैं — पहला चतुर्थांश चुनता है, दूसरा "संपूरक-कोण वाली भुजा" चुनता है, और दोनों का एक साथ उपयोग करने पर चारों दिशाओं में खींचने के हर तरीके को कवर किया जाता है।

### `Angle.from_three_points`

```python
@classmethod
def from_three_points(cls, A: Point3DLike, B: Point3DLike, C: Point3DLike, **kwargs) -> Angle:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `A` | `Point3DLike` | आवश्यक | पहली भुजा का अंतिम बिंदु (शीर्ष नहीं) |
| `B` | `Point3DLike` | आवश्यक | **शीर्ष**: कोण B पर चिह्नित होता है, और दोनों भुजाएँ B→A और B→C हैं |
| `C` | `Point3DLike` | आवश्यक | दूसरी भुजा का अंतिम बिंदु |
| `**kwargs` | — | — | शेष पैरामीटर `Angle` के समान हैं (उदाहरण `radius=0.7, color=GOLD` देता है) |

#### उदाहरण: तीन बिंदुओं से कोण चिह्नित करना

तीन सफेद बिंदु स्क्रीन पर A/B/C रखते हैं और कोण मध्य बिंदु B पर चिह्नित होता है — आपको पहले `Line` खींचने की आवश्यकता नहीं है।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleThreePointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("04-Angle.from_three_points", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        a = ORIGIN + LEFT * 2.2 + DOWN * 1.2   # "A" पैरामीटर: प्रारंभ बिंदु
        b = ORIGIN + LEFT * 0.2 + DOWN * 1.2   # "B" पैरामीटर: शीर्ष
        c = ORIGIN + RIGHT * 0.6 + UP * 0.8   # "C" पैरामीटर: अंतिम बिंदु
        dots = VGroup(Dot(a, radius=0.07, color=WHITE), Dot(b, radius=0.07, color=WHITE),
                      Dot(c, radius=0.07, color=WHITE))   # तीनों शीर्षों को छोटे बिंदुओं से चिह्नित करें
        ang = Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)   # तीन बिंदुओं से एक कोण (B शीर्ष है)
        cap = Text("Angle.from_three_points(A, B, C)", font_size=20, color=GREY_B).to_edge(DOWN, buff=1.0)
        win.play(FadeIn(dots), run_time=0.4)   # पहले बिंदु दिखाएँ
        win.play(Create(ang), FadeIn(cap), run_time=0.7)   # फिर कोण खींचें
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: RightAngle —— समकोण चिह्न की लंबाई और रंग =====
```

यह कोड क्या करता है: `a`/`b`/`c` तीन स्क्रीन निर्देशांक हैं; पहले `FadeIn(dots)` तीनों बिंदु खींचता है (ताकि आप स्थितियाँ जाँच सकें), फिर `Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)` — ध्यान दें **कोण मध्य बिंदु B पर चिह्नित होता है**, दोनों भुजाएँ B→A और B→C हैं। `**kwargs` बिल्कुल `Angle` के समान है, इसलिए radius, रंग, `dot` आदि सभी अभी भी काम करते हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle3p.mp4" controls width="560"></video>

> नोट: तीन बिंदुओं का क्रम A (एक भुजा पर बिंदु) → B (शीर्ष) → C (दूसरी भुजा पर बिंदु) है, इसलिए शीर्ष को बीच में रखें; क्रम बदलने पर कोण किसी अन्य बिंदु पर चिह्नित होगा, जो चित्र में तुरंत दिखाई देगा।

### `RightAngle`

```python
def __init__(self, line1: Line, line2: Line, length: float | None = None, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `line1` | `Line` | आवश्यक | पहली भुजा |
| `line2` | `Line` | आवश्यक | दूसरी भुजा |
| `length` | `float \| None` | `None` | छोटे वर्ग कोने की भुजा की लंबाई। कोई भी धनात्मक संख्या **स्वीकार करता है**; छोड़ने पर यह दोनों भुजाओं से प्राप्त होती है (उदाहरण 0.25 / 0.6 / छोड़ा गया का उपयोग करता है) |
| `**kwargs` | — | — | रंग जैसे सामान्य पैरामीटर (उदाहरण लाल/हरा/नीला का उपयोग करता है) |

#### उदाहरण: 0.25 / 0.6 / डिफ़ॉल्ट का छोटा वर्ग कोना

तीन समान समकोण, केवल `length` और रंग बदलते हुए: `0.25`, `0.6`, और इसे पास न करना (स्वचालित)।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RightAngleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("04-RightAngle", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— length स्पष्ट रूप से 0.25 / 0.6 दिया गया, अलग-अलग रंगों के साथ ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        small = RightAngle(l1, l2, length=0.25, color=RED)   # "length=0.25" पैरामीटर
        grp = VGroup(l1, l2, small).move_to([-2.6, 0.8, 0])
        cap = Text("length=0.25", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=0.5)   # छोटा समकोण चिह्न + कैप्शन

        l3 = Line(ORIGIN, RIGHT * 1.6)
        l4 = Line(ORIGIN, UP * 1.6)
        big = RightAngle(l3, l4, length=0.6, color=GREEN)   # "length=0.6" पैरामीटर
        grp2 = VGroup(l3, l4, big).move_to([1.2, 0.8, 0])
        cap2 = Text("length=0.6", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=0.5)   # बड़ा समकोण चिह्न + कैप्शन

        # —— length छोड़ा गया: दोनों भुजाओं से प्राप्त ——
        l5 = Line(ORIGIN, RIGHT * 1.6)
        l6 = Line(ORIGIN, UP * 1.6)
        auto = RightAngle(l5, l6, color=BLUE)   # length पास न करें (डिफ़ॉल्ट None)
        grp3 = VGroup(l5, l6, auto).move_to([4.6, 0.8, 0])
        cap3 = Text("length=None (auto)", font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)
        win.play(Create(grp3), FadeIn(cap3), run_time=0.5)   # स्वचालित लंबाई + कैप्शन
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 4: SurroundingRectangle —— रंग / buff / कोने की त्रिज्या ======
```

यह कोड क्या करता है: तीन समकोण अगल-बगल; `length` 0.25 से 0.6 तक और फिर छोड़े गए तक जाता है, और छोटा वर्ग कोना पैरामीटर के साथ बढ़ता है और अंत में दोनों भुजाओं से प्राप्त आकार लेता है; रंग लाल/हरा/नीला हैं, यह पुष्टि करने के लिए कि `**kwargs` भी सामान्य रूप से काम करता है। यह `Angle(..., elbow=True)` का शॉर्टहैंड है, और इस तरह समकोण खींचना चाप की त्रिज्या को हाथ से ट्यून करने से कम परेशानी है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-rightangle.mp4" controls width="560"></video>

> नोट: `length` वर्ग कोने के दो छोटे किनारों की **भुजा की लंबाई** है (त्रिज्या नहीं); इसे बहुत बड़ा करने पर यह स्वयं दोनों भुजाओं की लंबाई से अधिक हो जाता है, इसलिए ऐसा लगता है कि यह कोण को "लपेट" लेता है; जब दोनों भुजाएँ विशेष रूप से छोटी हों, तो छोटा स्पष्ट मान पास करें।

### `SurroundingRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor = PURE_YELLOW, buff: float | tuple[float, float] = SMALL_BUFF, corner_radius: float = 0.0, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | आवश्यक | फ़्रेम करने के लिए ऑब्जेक्ट; कोई भी संख्या **स्वीकार करता है**; कई ऑब्जेक्ट के साथ यह **समग्र बाउंडिंग बॉक्स** लेता है (उदाहरण एक और दो में से प्रत्येक को एक बार देता है) |
| `color` | `ManimColor` | `PURE_YELLOW` | फ़्रेम का रंग (उदाहरण लाल/टील में से प्रत्येक को एक बार उपयोग करता है) |
| `buff` | `float \| tuple[float, float]` | `SMALL_BUFF` (0.1) | ऑब्जेक्ट से दूरी; आप `(horizontal, vertical)` युग्म भी पास कर सकते हैं |
| `corner_radius` | `float` | `0.0` | कोने की त्रिज्या; 0 का अर्थ तीखे कोने |

#### उदाहरण: एकल ऑब्जेक्ट / गोल कोनों के साथ बड़ा buff / दो ऑब्जेक्ट

बाएँ से दाएँ: डिफ़ॉल्ट फ़्रेम, `buff=0.45` और गोल कोने, और "दो ऑब्जेक्ट को एक साथ फ़्रेम करना" (समग्र बाउंडिंग बॉक्स)।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurroundingDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("04-SurroundingRectangle", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— एकल ऑब्जेक्ट: डिफ़ॉल्ट चमकीला पीला, buff 0.1, कोई गोल कोने नहीं ——
        sq = Square(side_length=1.4, color=BLUE, fill_opacity=0.5).move_to([-3.4, 1.2, 0])
        f1 = SurroundingRectangle(sq)   # केवल एक ऑब्जेक्ट के साथ "*mobjects" पैरामीटर
        cap = Text("SurroundingRectangle(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, f1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.4)   # पहले फ़्रेम किया गया ऑब्जेक्ट खींचें
        win.play(Create(f1), FadeIn(cap), run_time=0.5)   # फिर डिफ़ॉल्ट फ़्रेम + कैप्शन जोड़ें

        # —— बड़ा buff + गोल कोने + अलग रंग ——
        ci = Circle(radius=0.7, color=GREEN, fill_opacity=0.5).move_to([0, 1.2, 0])
        f2 = SurroundingRectangle(ci, color=RED, buff=0.45, corner_radius=0.25)   # "color / buff / corner_radius" पैरामीटर
        cap2 = Text("buff=0.45 corner_radius=0.25", font_size=18, color=GREY_B).next_to(VGroup(ci, f2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.4)
        win.play(Create(f2), FadeIn(cap2), run_time=0.5)   # चौड़ा, गोल फ़्रेम + कैप्शन

        # —— कई ऑब्जेक्ट: समग्र बाउंडिंग बॉक्स लें ——
        tri = Triangle(color=PURPLE, fill_opacity=0.5).scale(0.6).move_to([3.0, 1.0, 0])
        dot = Dot(point=[4.6, 1.8, 0], radius=0.1, color=ORANGE)
        f3 = SurroundingRectangle(tri, dot, color=TEAL, buff=0.2)   # दो ऑब्जेक्ट के साथ "*mobjects" पैरामीटर: समग्र बाउंडिंग बॉक्स
        cap3 = Text("SurroundingRectangle(tri, dot)", font_size=18, color=GREY_B).next_to(VGroup(tri, dot, f3), DOWN, buff=0.25)
        win.play(Create(tri), FadeIn(dot), run_time=0.4)
        win.play(Create(f3), FadeIn(cap3), run_time=0.5)   # समग्र बाउंडिंग बॉक्स + कैप्शन
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 5: BackgroundRectangle —— बैकड्रॉप / स्ट्रोक / अपारदर्शिता / buff ===
```

यह कोड क्या करता है: तीन फ़्रेम बारी-बारी से दिखाई देते हैं।

- पहला कुछ भी पास नहीं करता और डिफ़ॉल्ट चमकीला पीला, buff 0.1, तीखे कोने पाता है।
- दूसरा `buff` को 0.45 तक बढ़ाता है, `corner_radius` को 0.25 सेट करता है और लाल में बदलता है, इसलिए फ़्रेम ऑब्जेक्ट से स्पष्ट रूप से दूर है और गोल कोने हैं।
- तीसरा एक साथ दो ऑब्जेक्ट (एक त्रिभुज + एक बिंदु) पास करता है और फ़्रेम दोनों को घेरता है — `*mobjects` जितने भी ऑब्जेक्ट एकत्र करता है, वही समग्र बाउंडिंग बॉक्स है जिसका वह उपयोग करता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-surrounding.mp4" controls width="560"></video>

> नोट: `buff` एक `(horizontal, vertical)` युग्म भी हो सकता है जिससे दोनों दिशाओं को अलग-अलग ट्यून किया जा सके; फ़्रेम केवल स्ट्रोक खींचता है (कोई फ़िल नहीं), इसलिए इसे किसी ऑब्जेक्ट पर ओवरले करने से सामग्री अवरुद्ध नहीं होती — यदि आप वास्तव में अवरुद्ध करना चाहते हैं, तो इसे `z_index` के साथ जोड़ें या `BackgroundRectangle` पर स्विच करें।

### `BackgroundRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor | None = None, stroke_width: float = 0, stroke_opacity: float = 0, fill_opacity: float = 0.75, buff: float | tuple[float, float] = 0, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | आवश्यक | बैक करने के लिए ऑब्जेक्ट; कई की अनुमति है (एक बाउंडिंग बॉक्स के रूप में बैक किए जाते हैं) |
| `color` | `ManimColor \| None` | `None` (काला माना जाता है) | बैकड्रॉप का रंग; छोड़ने पर यह काला बैकड्रॉप होता है, जो गहरे चित्र पर पठनीयता सुधारने के लिए अच्छा है |
| `stroke_width` | `float` | `0` | बैकड्रॉप ब्लॉक की स्ट्रोक चौड़ाई; 0 का अर्थ कोई स्ट्रोक नहीं |
| `stroke_opacity` | `float` | `0` | स्ट्रोक अपारदर्शिता |
| `fill_opacity` | `float` | `0.75` | फ़िल अपारदर्शिता; 0.75 = बैकग्राउंड का 25% दिखाई देता है |
| `buff` | `float \| tuple[float, float]` | `0` | यह ऑब्जेक्ट से कितना बड़ा है |

#### उदाहरण: डिफ़ॉल्ट काला बैकड्रॉप / स्ट्रोक वाला रंगीन / बड़ा buff

तीन बैकड्रॉप: डिफ़ॉल्ट (75% काला), अर्ध-पारदर्शी स्ट्रोक वाला बैंगनी, और बड़े `buff` वाला टील, जो पाठ से बड़ा एक छल्ला है।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("04-BackgroundRectangle", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: सफेद पाठ के नीचे 75% अपारदर्शी काला बैकड्रॉप ——
        t1 = Text("readable", font_size=34, color=WHITE).move_to([-3.0, 1.2, 0])
        b1 = BackgroundRectangle(t1)   # डिफ़ॉल्ट पैरामीटर मान: color=None (काला माना जाता है), fill_opacity=0.75, buff=0
        win.play(FadeIn(b1), run_time=0.4)   # पहले बैकड्रॉप बिछाएँ
        win.play(FadeIn(t1), run_time=0.4)   # फिर पाठ जोड़ें

        # —— रंग बदलें + स्ट्रोक जोड़ें + अपारदर्शिता ट्यून करें ——
        t2 = Text("tinted", font_size=34, color=WHITE).move_to([1.4, 1.2, 0])
        b2 = BackgroundRectangle(t2, color=PURPLE, stroke_width=4, stroke_opacity=1,
                                 fill_opacity=0.5)   # "color / stroke_width / stroke_opacity / fill_opacity" पैरामीटर
        win.play(FadeIn(b2), run_time=0.4)
        win.play(FadeIn(t2), run_time=0.4)

        # —— बड़ा buff: बैकड्रॉप पाठ से बड़ा एक छल्ला है ——
        t3 = Text("padded", font_size=34, color=WHITE).move_to([-1.0, -1.4, 0])
        b3 = BackgroundRectangle(t3, color=TEAL, fill_opacity=0.9, buff=0.35)   # "buff=0.35" पैरामीटर
        cap = Text("buff=0.35", font_size=18, color=GREY_B).next_to(VGroup(t3, b3), DOWN, buff=0.25)
        win.play(FadeIn(b3), FadeIn(cap), run_time=0.4)
        win.play(FadeIn(t3), run_time=0.4)   # बैकड्रॉप पाठ से बड़ा एक छल्ला है
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 6: Cross / Underline —— नकारने के दो तरीके ====================
```

यह कोड क्या करता है: प्रत्येक ब्लॉक "पहले बैकड्रॉप ब्लॉक को `FadeIn` करें, फिर पाठ को `FadeIn` करें", और वही क्रम स्टैकिंग क्रम है।

- पहला कुछ भी पास नहीं करता: 75% अपारदर्शी काला बैकड्रॉप (गहरे चित्र पर ज़रूरी नहीं कि दिखे, लेकिन हल्के रंग पर स्विच करने या स्ट्रोक जोड़ने पर स्पष्ट हो जाता है)।
- दूसरा बैंगनी में बदलता है, 4px स्ट्रोक जोड़ता है और फ़िल को 0.5 तक घटाता है।
- तीसरा `buff` को 0.35 सेट करता है, इसलिए बैकड्रॉप ब्लॉक सभी ओर से पाठ से बड़ा एक छल्ला है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-background.mp4" controls width="560"></video>

> नोट: बैकड्रॉप एक **स्वतंत्र mobject** है, इसलिए दृश्य में पहले से मौजूद किसी चीज़ को ढकने के लिए आपको इसे बाद में सॉर्ट करना होगा (`add` क्रम या `z_index`); डिफ़ॉल्ट `color=None` को काला माना जाता है और यह शुद्ध काली पृष्ठभूमि पर लगभग अदृश्य होता है — जो गहरे चित्र पर इसका "पठनीयता सुधारें" उपयोग है।

### `Cross` / `Underline`

```python
def __init__(self, mobject: Mobject | None = None, stroke_color: ParsableManimColor = RED, stroke_width: float = 6.0, scale_factor: float = 1.0, **kwargs) -> None:   # Cross
def __init__(self, mobject: Mobject, buff: float = SMALL_BUFF, **kwargs) -> None:                                                                                     # Underline
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `Cross.mobject` | `Mobject \| None` | `None` | काटने के लिए ऑब्जेक्ट: क्रॉस की स्थिति और आकार इसका अनुसरण करते हैं; छोड़ने पर आपको डिफ़ॉल्ट आकार का क्रॉस मिलता है |
| `Cross.stroke_color` | `ManimColor` | `RED` | क्रॉस का रंग |
| `Cross.stroke_width` | `float` | `6.0` | स्ट्रोक चौड़ाई |
| `Cross.scale_factor` | `float` | `1.0` | काटे गए ऑब्जेक्ट के सापेक्ष स्केल |
| `Underline.mobject` | `Mobject` | आवश्यक | रेखांकित करने के लिए ऑब्जेक्ट: रेखा की लंबाई स्वचालित रूप से इसकी चौड़ाई के बराबर होती है |
| `Underline.buff` | `float` | `SMALL_BUFF` (0.1) | ऑब्जेक्ट से ऊर्ध्वाधर दूरी |

#### उदाहरण: क्रॉस का रंग / चौड़ाई / स्केल + दो अंडरलाइन buff

बाईं ओर दो क्रॉस (डिफ़ॉल्ट बनाम 1.4x स्केल किया गया मोटा पीला), दाईं ओर दो अंडरलाइन (पाठ से सटा हुआ बनाम उससे दूर)।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CrossUnderlineDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("04-Cross / Underline", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— Cross: स्थिति और आकार काटे गए ऑब्जेक्ट द्वारा तय होते हैं ——
        sq = Square(side_length=1.2, color=BLUE, fill_opacity=0.5).move_to([-3.4, 0.6, 0])
        x1 = Cross(sq)   # "mobject=sq" पैरामीटर: क्रॉस वर्ग पर बैठता है और उसका आकार वर्ग का अनुसरण करता है
        cap1 = Text("Cross(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, x1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.4)
        win.play(Create(x1), FadeIn(cap1), run_time=0.5)

        # —— अलग रंग / चौड़ाई / स्केल ——
        ci = Circle(radius=0.6, color=GREEN, fill_opacity=0.5).move_to([0, 0.6, 0])
        x2 = Cross(ci, stroke_color=YELLOW, stroke_width=14, scale_factor=1.4)   # "stroke_color / stroke_width / scale_factor" पैरामीटर
        cap2 = Text("stroke_width=14 scale_factor=1.4", font_size=18, color=GREY_B).next_to(VGroup(ci, x2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.4)
        win.play(Create(x2), FadeIn(cap2), run_time=0.5)

        # —— Underline: केवल चौड़ाई और buff दें (लंबाई ऑब्जेक्ट की चौड़ाई का अनुसरण करती है) ——
        t = Text("underlined", font_size=34, color=WHITE).move_to([3.4, 0.6, 0])
        u1 = Underline(t, buff=0.08, color=RED)   # "buff=0.08" पैरामीटर
        cap3 = Text("Underline(t, buff=0.08)", font_size=18, color=GREY_B).next_to(VGroup(t, u1), DOWN, buff=0.35)
        win.play(FadeIn(t), run_time=0.4)
        win.play(Create(u1), FadeIn(cap3), run_time=0.5)

        t2 = Text("loose", font_size=34, color=WHITE).move_to([3.4, -1.6, 0])
        u2 = Underline(t2, buff=0.5, color=ORANGE)   # "buff=0.5" पैरामीटर: पाठ से अधिक दूर
        cap4 = Text("buff=0.5", font_size=18, color=GREY_B).next_to(VGroup(t2, u2), DOWN, buff=0.35)
        win.play(FadeIn(t2), run_time=0.4)
        win.play(Create(u2), FadeIn(cap4), run_time=0.5)
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `Cross(sq)` का क्रॉस स्वचालित रूप से वर्ग को भरता है; दूसरा क्रॉस पीले में बदलता है जिसकी स्ट्रोक चौड़ाई 14 और `scale_factor=1.4` है, जो स्पष्ट रूप से वृत्त से बड़ा और मोटा है। `Underline` केवल ऑब्जेक्ट और `buff` लेता है — रेखा की लंबाई हमेशा ऑब्जेक्ट की चौड़ाई के बराबर होती है, इसलिए `buff=0.08` पाठ से सटा रहता है और `buff=0.5` उससे दूर बैठता है; अगल-बगल रखे जाने पर दोनों buff पैरामीटर को एक नज़र में स्पष्ट कर देते हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-cross.mp4" controls width="560"></video>

> नोट: `Cross` का `scale_factor` **काटे गए ऑब्जेक्ट** के आकार के सापेक्ष है, न कि पूर्ण लंबाई; `Underline` का रंग/चौड़ाई बदलने के लिए बस `**kwargs` (`color=`, `stroke_width=`) के माध्यम से जाएँ और लंबाई को अकेला छोड़ दें।

---

इन्हें भी देखें: [कोण और कॉलआउट बॉक्स (2)](04b-Labeled-Annotations.md) · [रेखाएँ और तीर](02-Lines-and-Arrows.md) · [VMobject शैलियाँ](07-VMobject-Styles.md)