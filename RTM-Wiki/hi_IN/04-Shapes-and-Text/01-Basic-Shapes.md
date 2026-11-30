# आधारभूत आकृतियाँ (1): चाप, वृत्त और बिंदु

यह खंड ज्यामिति की सबसे आधारभूत आकृतियों के समूह को कवर करता है: चाप परिवार (`Arc` / `ArcBetweenPoints` / `TangentialArc`), दो बिंदुओं के बीच का वक्र तीर, तथा वृत्त और भरे हुए बिंदु।

ये सभी क्लासें `mobject/geometry/arc.py` में परिभाषित हैं, और विरासत श्रृंखला `Arc → TipableVMobject → VMobject` है। इसलिए ये सीधे तौर पर तीर की नोक ले सकती हैं (देखें [तीर की नोकें](02b-Arrow-Tips.md)), और फ़िल व स्ट्रोक शैलियाँ भी ले सकती हैं (देखें [VMobject शैलियाँ](07-VMobject-Styles.md))।

इस पृष्ठ के तीनों उदाहरण RTM में रेंडर और सत्यापित किए जा चुके हैं।

## पैरामीटर

### Arc, ArcBetweenPoints (`01-Basic-Shapes-arc.mp4` में), TangentialArc (`01-Basic-Shapes-arc.mp4` में)

```python
def __init__(self, radius: float | None = 1.0, start_angle: float = 0,
             angle: float = TAU / 4, num_components: int = 9,
             arc_center: Point3DLike = ORIGIN, **kwargs: Any) -> None:  # Arc

def __init__(self, start: Point3DLike, end: Point3DLike,
             angle: float = TAU / 4, radius: float | None = None,
             **kwargs: Any) -> None:  # ArcBetweenPoints

def __init__(self, line1: Line, line2: Line, radius: float,
             corner: Any = (1, 1), **kwargs: Any) -> None:  # TangentialArc
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `1.0` (`Arc`) | चाप की त्रिज्या, कोई भी धनात्मक संख्या; `ArcBetweenPoints` में यह डिफ़ॉल्ट रूप से `None` होती है (`angle` से निकाली जाती है) |
| `start_angle` | `float` | `0` | (`Arc`) प्रारंभ कोण (रेडियन): 0 का अर्थ सीधे दाएँ, वामावर्त धनात्मक |
| `angle` | `float` | `TAU/4` (90°) | स्वीप कोण (रेडियन): ऋणात्मक दक्षिणावर्त चलता है; `ArcBetweenPoints` / `TangentialArc` इसका उपयोग मोड़ की दिशा और आकार नियंत्रित करने के लिए करते हैं |
| `num_components` | `int` | `9` | (`Arc`) चाप में खंडों की संख्या, ज़्यादा होने पर अधिक चिकना; **इसे न बदलें**, डिफ़ॉल्ट पहले से ही पर्याप्त है |
| `arc_center` | `Point3DLike` | `ORIGIN` | (`Arc`) केंद्र के निर्देशांक |
| `start` / `end` | `Point3DLike` | आवश्यक | (`ArcBetweenPoints`) चाप के दोनों अंतिम बिंदुओं के निर्देशांक |
| `line1` / `line2` | `Line` | आवश्यक | (`TangentialArc`) प्रतिच्छेदन में भाग लेने वाली दो **रेखा ऑब्जेक्टें** (चाप का केंद्र तय करने के लिए प्रतिच्छेदन आंतरिक रूप से गणना किया जाता है), दिशा सदिश नहीं |
| `radius` | `float` | आवश्यक | (`TangentialArc`) कोने के चाप की त्रिज्या, **कोई डिफ़ॉल्ट नहीं, आपको इसे पास करना ही होगा** |
| `corner` | `tuple[int,int]` | `(1, 1)` | (`TangentialArc`) `(±1, ±1)` में से एक चुनें, जो प्रतिच्छेदन के चार चतुर्थांशों में से एक कोना चुनता है |

> **लौटाता है**: एक चाप ऑब्जेक्ट (किसी `Arc` का उपवर्ग)। सामान्य रीड-ओनली मेथड: `get_start()` / `get_end()` / `get_center()` (`Arc`), `get_arc_angle()` (वास्तविक स्वीप कोण)।

#### उदाहरण: एक पंक्ति में तीन चाप

एक ही वीडियो में तीन चाप क्लासें बनाएँ:

- `Arc` सीधे `arc_center` से केंद्र तय करता है, ऊपरी अर्ध वृत्त बनाता है, और केंद्र की स्थिति पर बिंदु लगाता है।
- `ArcBetweenPoints` धनात्मक / ऋणात्मक `angle` मानों की एक जोड़ी से दिखाता है कि "किस ओर मुड़ता है"।
- `TangentialArc` पहले दो प्रतिच्छेदी डैश रेखाएँ बनाता है, फिर प्रतिच्छेदन पर एक कोने का चाप बनाता है।

```python
from real_time_manim import Scene, Arc, ArcBetweenPoints, TangentialArc, DashedLine, \
    Dot, Text, BLUE, GREEN, ORANGE, TEAL, YELLOW, GREY_B, UP, DOWN, PI, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArcDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("01-Arc family", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— Arc: radius / start_angle / angle / arc_center ——
        arc = Arc(radius=1.2, start_angle=0, angle=PI, color=BLUE, stroke_width=8,
                  arc_center=[-4.6, -1.0, 0])   # त्रिज्या 1.2, सीधे दाएँ से 180° वामावर्त स्वीप
        cdot = Dot([-4.6, -1.0, 0], radius=0.06, color=YELLOW)   # केंद्र बिंदु = arc_center
        l1 = Text("Arc(angle=PI)", font_size=24, color=GREY_B)   # चाप के लिए लेबल
        l1.next_to(arc, DOWN, buff=0.3)   # इसे चाप के ठीक नीचे रखें
        win.play(Create(arc), FadeIn(cdot), run_time=0.8)   # चाप बनाएँ और केंद्र पर बिंदु लगाएँ
        win.play(FadeIn(l1), run_time=0.3)   # लेबल फ़ेड इन करें

        # —— ArcBetweenPoints: angle मोड़ की दिशा और आकार नियंत्रित करता है ——
        ab1 = ArcBetweenPoints([-1.7, -0.3, 0], [1.7, -0.3, 0], angle=PI / 2,
                               color=GREEN, stroke_width=8)   # धनात्मक angle (वामावर्त): नीचे गिरकर घाटी बनाता है
        ab2 = ArcBetweenPoints([-1.7, -2.1, 0], [1.7, -2.1, 0], angle=-PI / 2,
                               color=ORANGE, stroke_width=8)   # ऋणात्मक angle (दक्षिणावर्त): ऊपर उठकर पहाड़ी बनाता है
        lu = Text("angle=+PI/2", font_size=24, color=GREY_B).next_to(ab1, UP, buff=0.15)
        ld = Text("angle=-PI/2", font_size=24, color=GREY_B).next_to(ab2, DOWN, buff=0.15)
        win.play(Create(ab1), FadeIn(lu), run_time=0.7)   # धनात्मक-angle चाप + ऊपरी लेबल
        win.play(Create(ab2), FadeIn(ld), run_time=0.7)   # ऋणात्मक-angle चाप + निचला लेबल

        # —— TangentialArc: दो प्रतिच्छेदी रेखाओं के लिए कोने का चाप (corner चतुर्थांश चुनता है) ——
        ln1 = DashedLine([3.1, -1.0, 0], [6.1, -1.0, 0], color=GREY_B)   # प्रतिच्छेदन में भाग लेने वाली क्षैतिज रेखा
        ln2 = DashedLine([4.6, -2.7, 0], [4.6, 0.7, 0], color=GREY_B)   # प्रतिच्छेदन में भाग लेने वाली ऊर्ध्वाधर रेखा
        ta = TangentialArc(ln1, ln2, radius=0.9, corner=(1, 1), color=TEAL)   # प्रतिच्छेदन पर कोने का चाप
        lt = Text("TangentialArc(corner=(1,1))", font_size=22, color=GREY_B)
        lt.next_to(ln1, DOWN, buff=0.25)   # इसे क्षैतिज डैश रेखा के नीचे रखें ताकि सहायक रेखाओं से टकराए नहीं
        win.play(Create(ln1), Create(ln2), run_time=0.6)   # पहले दो सहायक रेखाएँ बनाएँ
        win.play(Create(ta), FadeIn(lt), run_time=0.7)   # फिर कोने का चाप + लेबल
        win.play(Wait(0.6))   # 0.6s रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह फ़्रेम पर एक के बाद एक तीन प्रकार के चाप बनाता है।

- बाईं ओर, `Arc` को केंद्र `arc_center=[-4.6, -1.0, 0]`, त्रिज्या 1.2 और `PI` का स्वीप दिया गया है, जो एक ऊपरी अर्ध वृत्त बनाता है और केंद्र पर पीला बिंदु लगाता है।
- बीच में, `ArcBetweenPoints` की एक जोड़ी अपने अंतिम बिंदु साझा करती है जबकि `angle` एक पर धनात्मक और दूसरे पर ऋणात्मक है: धनात्मक कोण प्रारंभ से वामावर्त चलता है, जिससे "घाटी" बनती है जो दोनों सिरों पर ऊँची और बीच में नीची होती है; ऋणात्मक कोण दक्षिणावर्त चलता है, जिससे "पहाड़ी" बनती है जो बीच में ऊँची और सिरों पर नीची होती है।
- दाईं ओर, पहले दो प्रतिच्छेदी धूसर डैश रेखाएँ बनाई जाती हैं, फिर `TangentialArc` प्रतिच्छेदन पर 0.9 त्रिज्या का कोने का चाप बनाता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-arc.mp4" controls width="560"></video>

> नोट:
>
> - `TangentialArc` दो **`Line` ऑब्जेक्टें** लेता है (चाप का केंद्र तय करने के लिए यह आंतरिक रूप से प्रतिच्छेदन की गणना करता है); दिशा सदिश न पास करें। इसके `radius` का कोई डिफ़ॉल्ट नहीं है, और इसे भूलने पर तुरंत `TypeError` आता है।
> - `Arc` को कहीं और बनाने के लिए, पहले बनाकर `shift` करने की तुलना में `arc_center=` अधिक सहज है।
> - `ArcBetweenPoints` का मोड़ नियम: दोनों अंतिम बिंदु समान ऊँचाई पर हों और बाएँ से दाएँ देखें, तो धनात्मक `angle` वामावर्त चलता है और "नीचे घाटी" देता है, जबकि ऋणात्मक `angle` दक्षिणावर्त चलता है और "ऊपर पहाड़ी" देता है।

### CurvedArrow (`01-Basic-Shapes-curved.mp4` में), CurvedDoubleArrow (`01-Basic-Shapes-curved.mp4` में)

```python
def __init__(self, start_point: Point3DLike, end_point: Point3DLike,
             **kwargs: Any) -> None:  # CurvedArrow / CurvedDoubleArrow
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `start_point` / `end_point` | `Point3DLike` | आवश्यक | वक्र तीर का प्रारंभ / अंत |
| `angle` | `float` | `TAU/4` | (`ArcBetweenPoints` से विरासत में) मोड़ कोण: धनात्मक = वामावर्त चाप, ऋणात्मक = दूसरी ओर मोड़ |
| `radius` | `float \| None` | `None` | (विरासत में) स्पष्ट त्रिज्या; `None` इसे `angle` से निकालता है |
| `**kwargs` | — | — | बाकी सब कुछ चाप और नोक को अग्रेषित होता है: `color`, `stroke_width`, …; नोक का आकार बदलने के लिए देखें [तीर की नोकें](02b-Arrow-Tips.md) |

> **लौटाता है**: तीर की नोक वाला एक चाप ऑब्जेक्ट। `CurvedDoubleArrow` के दोनों सिरों पर नोक होती है और बाकी सब में यह `CurvedArrow` के बिल्कुल समान है।

#### उदाहरण: एक-सिरा और दो-सिरा वक्र तीर

साथ-साथ तीन वक्र तीर: डिफ़ॉल्ट मोड़ (धनात्मक `angle`, नीचे गिरकर घाटी), दूसरी ओर मुड़ने वाला ऋणात्मक `angle` (ऊपर उठकर पहाड़ी), और दोनों सिरों पर नोक वाला `CurvedDoubleArrow`।

```python
from real_time_manim import Scene, CurvedArrow, CurvedDoubleArrow, Text, \
    BLUE, RED, GREEN, YELLOW, GREY_B, UP, TAU, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class CurvedArrowDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("01-CurvedArrow / CurvedDoubleArrow", font_size=32, color=YELLOW)
        title.to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        ca1 = CurvedArrow([-3.2, 1.4, 0], [3.2, 1.4, 0], color=BLUE, stroke_width=6)   # डिफ़ॉल्ट angle=TAU/4: नीचे गिरकर घाटी बनाता है
        l1 = Text("CurvedArrow (default angle)", font_size=24, color=GREY_B)
        l1.next_to(ca1, UP, buff=0.1)   # लेबल को तीर के ऊपर रखें
        win.play(Create(ca1), FadeIn(l1), run_time=0.8)   # डिफ़ॉल्ट-मोड़ वाला वक्र तीर बनाएँ

        ca2 = CurvedArrow([-3.2, -0.4, 0], [3.2, -0.4, 0], angle=-TAU / 4,
                          color=GREEN, stroke_width=6)   # ऋणात्मक angle: मोड़ पलट जाता है (ऊपर उठकर पहाड़ी)
        l2 = Text("CurvedArrow(angle=-TAU/4)", font_size=24, color=GREY_B)
        l2.next_to(ca2, DOWN, buff=0.15)   # लेबल को नीचे रखें (वक्र बीच में ऊँचा, सिरों पर नीचा)
        win.play(Create(ca2), FadeIn(l2), run_time=0.8)   # उल्टे-मोड़ वाला वक्र तीर बनाएँ

        cda = CurvedDoubleArrow([-3.2, -2.3, 0], [3.2, -2.3, 0], color=RED, stroke_width=6)   # दोनों सिरों पर नोक
        l3 = Text("CurvedDoubleArrow", font_size=24, color=GREY_B)
        l3.next_to(cda, UP, buff=0.2)   # लेबल को घाटी के अंदर रखें (अवतल भाग, ताकि स्क्रीन पर बना रहे)
        win.play(Create(cda), FadeIn(l3), run_time=0.8)   # दो-सिरा वक्र तीर बनाएँ
        win.play(Wait(0.6))   # 0.6s रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: ऊपर से नीचे तीन वक्र तीर रखे गए हैं।

- पहला डिफ़ॉल्ट का उपयोग करता है (`angle=TAU/4`, वामावर्त चलता है), दोनों अंतिम बिंदुओं के बीच नीचे गिरकर "घाटी" बनाता है।
- दूसरा `angle=-TAU/4` पास करता है: वही अंतिम बिंदु, पर मोड़ पलट जाता है और यह ऊपर उठकर "पहाड़ी" बनाता है।
- तीसरा, `CurvedDoubleArrow`, आकार में पहले जैसा ही है पर हर सिरे पर एक अतिरिक्त तीर की नोक है जिसका अर्थ है "दो-तरफ़ा संबंध"; इसका लेबल घाटी के अवतल भाग में बैठता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-curved.mp4" controls width="560"></video>

> नोट: सीधे तीर के लिए `Arrow` का उपयोग करें (देखें [रेखाएँ और तीर](02-Lines-and-Arrows.md)); `CurvedArrow` "वक्रता सहित" संस्करण है, और मोड़ केवल `angle` के चिह्न और परिमाण से तय होता है। मोड़ को और स्पष्ट करने के लिए `angle` बढ़ाएँ (जैसे `PI`), या सीधे `radius` पास करें।

### Circle, Dot

```python
def __init__(self, radius: float | None = None,
             color: ParsableManimColor = RED, **kwargs: Any) -> None:  # Circle

def __init__(self, point: Point3DLike = ORIGIN, radius: float = 0.08,
             stroke_width: float = 0, fill_opacity: float = 1.0,
             color: ParsableManimColor = WHITE, **kwargs: Any) -> None:  # Dot
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `None` (`1.0` माना जाता है) | (`Circle`) त्रिज्या; कोई भी धनात्मक संख्या |
| `color` | `ManimColor` | `RED` | (`Circle`) स्ट्रोक रंग — ध्यान दें कि डिफ़ॉल्ट **लाल** है और डिफ़ॉल्ट रूप से **कोई फ़िल नहीं** होता |
| `point` | `Point3DLike` | `ORIGIN` | (`Dot`) बिंदु का केंद्र |
| `radius` | `float` | `0.08` | (`Dot`) त्रिज्या; टिप्पणियों के लिए `0.12` ~ `0.2` सामान्य है |
| `stroke_width` | `float` | `0` | (`Dot`) स्ट्रोक चौड़ाई; डिफ़ॉल्ट रूप से कोई स्ट्रोक नहीं |
| `fill_opacity` | `float` | `1.0` | (`Dot`) फ़िल अपारदर्शिता; `<1` होने पर अर्ध-पारदर्शी बिंदु मिलता है |
| `color` | `ManimColor` | `WHITE` | (`Dot`) फ़िल रंग |

> **लौटाता है**: एक वृत्त / बिंदु ऑब्जेक्ट। सामान्य `Circle` मेथड: `surround(mobject)` (इसे तब तक स्केल करें जब तक यह किसी भी ऑब्जेक्ट को घेर न ले), `point_at_angle(angle)` (वृत्त पर एक बिंदु लें), `Circle.from_three_points(p1, p2, p3)` (तीन बिंदुओं से गुजरने वाला वृत्त)।

#### उदाहरण: वृत्त पर `surround` और बिंदु-चयन, डिफ़ॉल्ट लाल वृत्त, और तीन बिंदु

बाईं ओर एक छोटा वृत्त एक वर्ग को `animate.surround()` करता है और वृत्त पर 45° पर एक पीला बिंदु लगाया जाता है; बीच में एक नंगा `Circle()` "डिफ़ॉल्ट त्रिज्या 1, लाल स्ट्रोक" दिखाता है; दाईं ओर तीन `Dot` डिफ़ॉल्ट शैली, एक स्केल किया हुआ व रंग बदला हुआ, और एक अर्ध-पारदर्शी प्रदर्शित करते हैं।

```python
from real_time_manim import Scene, Circle, Dot, Square, Text, GREEN, BLUE, \
    YELLOW, ORANGE, TEAL, GREY_B, UP, DOWN, LEFT, RIGHT, DEGREES, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class CircleDotDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("01-Circle / Dot", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— Circle.surround(): वृत्त को तब तक स्केल करें जब तक यह किसी भी ऑब्जेक्ट को घेर न ले ——
        sq = Square(side_length=1.3, color=GREEN, fill_opacity=0.4).shift(LEFT * 4.2)   # घेरा जाने वाला वर्ग
        cir = Circle(radius=0.55, color=BLUE, stroke_width=7).shift(LEFT * 4.2 + UP * 1.7)   # वृत्त शुरू में इसे नहीं घेरता
        l1 = Text("Circle.surround()", font_size=24, color=GREY_B)
        l1.next_to(sq, DOWN, buff=0.5)   # लेबल को वर्ग के नीचे रखें
        self.add(sq)   # पहले वर्ग को स्थिर रूप से दृश्य में जोड़ें
        win.play(FadeIn(cir), run_time=0.5)   # पहले वह छोटा वृत्त देखें जो कुछ नहीं घेरता
        win.play(cir.animate.surround(sq), run_time=0.8)   # वृत्त तब तक चलता और स्केल होता है जब तक यह वर्ग को ठीक से घेर न ले (1.2x मार्जिन)
        win.play(FadeIn(l1), run_time=0.3)   # लेबल फ़ेड इन करें
        pdot = Dot(cir.point_at_angle(45 * DEGREES), radius=0.07, color=YELLOW)   # वृत्त पर 45° पर एक बिंदु लें
        win.play(FadeIn(pdot), run_time=0.3)   # वृत्त पर उस बिंदु पर डॉट लगाएँ

        # —— Circle डिफ़ॉल्ट: radius=None का अर्थ 1, color=RED ——
        red_c = Circle().shift(RIGHT * 3.0)   # डिफ़ॉल्ट: त्रिज्या 1, लाल स्ट्रोक
        l2 = Text("Circle() default: r=1, RED", font_size=24, color=GREY_B)
        l2.next_to(red_c, DOWN, buff=0.35)   # लेबल को लाल वृत्त के नीचे रखें
        win.play(Create(red_c), FadeIn(l2), run_time=0.7)   # डिफ़ॉल्ट लाल वृत्त बनाएँ

        # —— Dot: point / radius / color / fill_opacity ——
        d1 = Dot(point=[0.6, -2.5, 0])   # डिफ़ॉल्ट: त्रिज्या 0.08, सफ़ेद भरा हुआ
        d2 = Dot(point=[2.2, -2.5, 0], radius=0.2, color=ORANGE)   # एक बड़ा नारंगी बिंदु
        d3 = Dot(point=[3.8, -2.5, 0], radius=0.12, color=TEAL, fill_opacity=0.5)   # एक अर्ध-पारदर्शी टील बिंदु
        l3 = Text("Dot(radius=...)", font_size=24, color=GREY_B)
        l3.next_to(d2, DOWN, buff=0.4)   # लेबल को बीच वाले बिंदु के नीचे रखें (लाल वृत्त के लेबल से अलग)
        win.play(FadeIn(d1), FadeIn(d2), FadeIn(d3), run_time=0.5)   # तीनों बिंदुओं को एक साथ फ़ेड इन करें
        win.play(FadeIn(l3), run_time=0.3)   # लेबल फ़ेड इन करें
        win.play(Wait(0.6))   # 0.6s रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: फ़्रेम बाएँ से दाएँ तीन खंडों में बँटा है।

- बाईं ओर पहले वर्ग प्रवेश करता है, ऊपर से एक छोटा वृत्त आता है जो "कुछ नहीं घेरता", फिर `surround()` वृत्त को तब तक चलाता और स्केल करता है जब तक यह वर्ग को ठीक से घेर न ले (डिफ़ॉल्ट 1.2x मार्जिन छोड़ते हुए); फिर `point_at_angle(45°)` परिधि पर पीला बिंदु लगाता है।
- बीच वाला `Circle()` कोई भी आर्ग्युमेंट नहीं लेता, जो "त्रिज्या 1, लाल स्ट्रोक, कोई फ़िल नहीं" का डिफ़ॉल्ट रूप दिखाता है।
- दाईं ओर, तीन बिंदु बाएँ से दाएँ: डिफ़ॉल्ट सफ़ेद बिंदु, एक बड़ा रंग बदला हुआ नारंगी बिंदु, और एक अर्ध-पारदर्शी टील बिंदु।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-circle_dot.mp4" controls width="560"></video>

> नोट:
>
> - `Circle` में डिफ़ॉल्ट रूप से **कोई फ़िल नहीं** होता, केवल स्ट्रोक; भरे हुए वृत्त के लिए स्वयं `.set_fill(colour, opacity)` कॉल करें।
> - `Circle` का डिफ़ॉल्ट रंग **लाल** है, इसलिए इसे "डिफ़ॉल्ट रूप से सफ़ेद" न समझें।
> - `Dot` की डिफ़ॉल्ट त्रिज्या केवल 0.08 है, जो 1080p फ़्रेम पर बहुत छोटी है; अंतिम बिंदुओं और नोड टिप्पणियों के लिए `radius=0.12` से शुरू करें।

---

इन्हें भी देखें: [आधारभूत आकृतियाँ – उन्नत](01b-Basic-Shapes-Advanced.md) · [रेखाएँ और तीर](02-Lines-and-Arrows.md) · [बहुभुज और तारे](03-Polygons-and-Stars.md) · [VMobject शैलियाँ](07-VMobject-Styles.md)