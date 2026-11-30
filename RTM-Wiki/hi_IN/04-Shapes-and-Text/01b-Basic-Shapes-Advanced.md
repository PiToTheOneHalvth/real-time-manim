# मूल आकार (2): एनोटेशन डॉट्स, वलयाकार सेक्टर और मुक्त वक्र

[मूल आकार (1)](01-Basic-Shapes.md) में आर्क और वृत्त परिवार से आगे बढ़ते हुए: यह पेज तीन प्रकार की ऑब्जेक्ट्स को कवर करता है — ज़ोर देने वाले / लेबल डॉट्स और दीर्घवृत्त, पाई-चार्ट-शैली के वलयाकार सेक्टर और रिंग्स, और हाथ से बनाए गए क्यूबिक बेज़िये तथा ऐसे बहुभुज जिनके "किनारे शीर्षों के बीच आर्क होते हैं"।

**नेटिव** पाथ से जाने वाले:

- `Ellipse` (`Circle` का सबक्लास, कोर क्लास पहले से रेंडर-सत्यापित, 2026-10-11);
- `AnnotationDot` / `LabeledDot` (`Dot` सबक्लास, `arc.py:826/846` → नेटिव `_send_dot`);
- वलयाकार सेक्टर परिवार `AnnularSector` / `Sector` / `Annulus` (`Arc` / `Circle` सबक्लास → नेटिव `_send_arc`, साथ में समर्पित `tests/test_arc_fill.py` और `tests/test_passing_flash_and_fill.py`)।

`CubicBezier` / `ArcPolygon` / `ArcPolygonFromArcs` सीधे `VMobject` के वंशज हैं और जेनेरिक फ़ॉलबैक से जाते हैं, लेकिन इस पेज के उदाहरणों के साथ ये पहले से सही रेंडर होते हैं। इस पेज के दोनों उदाहरण RTM में रेंडर और सत्यापित किए जा चुके हैं।

## पैरामीटर

### AnnotationDot (`01b-Basic-Shapes-Advanced-dots_ellipse.mp4` में), LabeledDot (`01b-Basic-Shapes-Advanced-dots_ellipse.mp4` में), Ellipse

```python
def __init__(self, radius: float = 0.104, stroke_width: float = 5,
             stroke_color: ParsableManimColor = WHITE,
             fill_color: ParsableManimColor = BLUE,
             **kwargs: Any) -> None:  # AnnotationDot

def __init__(self, label: str | SingleStringMathTex | Text | Tex,
             radius: float | None = None, buff: float = 0.1,
             **kwargs: Any) -> None:  # LabeledDot

def __init__(self, width: float = 2, height: float = 1,
             **kwargs: Any) -> None:  # Ellipse
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `radius` | `float` | `0.104` | (`AnnotationDot`) त्रिज्या — `Dot` डिफ़ॉल्ट का 1.3x; कोई भी धनात्मक संख्या **स्वीकार करता है** |
| `stroke_width` | `float` | `5` | (`AnnotationDot`) स्ट्रोक चौड़ाई; `0` सफ़ेद रिंग हटा देता है |
| `stroke_color` | `ManimColor` | `WHITE` | (`AnnotationDot`) स्ट्रोक रंग |
| `fill_color` | `ManimColor` | `BLUE` | (`AnnotationDot`) फ़िल रंग; कोई भी रंग स्ट्रिंग / `ManimColor` **स्वीकार करता है** |
| `label` | `str \| MathTex \| Text \| Tex` | आवश्यक | (`LabeledDot`) डॉट के केंद्र पर लेबल; एक स्ट्रिंग अपने-आप `MathTex` के रूप में रेंडर होती है (गणितीय इटैलिक्स), इसलिए सामान्य फ़ॉन्ट चाहिए तो सीधे `Text` ऑब्जेक्ट पास करें |
| `radius` | `float \| None` | `None` | (`LabeledDot`) त्रिज्या; जब `None` हो तो लेबल के आकार के अनुसार समायोजित होती है |
| `buff` | `float` | `0.1` | (`LabeledDot`) लेबल और डॉट के किनारे के बीच का अंतर; केवल तब लागू होता है जब `radius=None` हो और यह अपने-आप समायोजित हो |
| `width` | `float` | `2` | (`Ellipse`) क्षैतिज अक्ष की लंबाई |
| `height` | `float` | `1` | (`Ellipse`) ऊर्ध्वाधर अक्ष की लंबाई |

> **रिटर्न**: एक डॉट / दीर्घवृत्त ऑब्जेक्ट (`Dot` या `Circle` का सबक्लास)। `AnnotationDot` `Dot` से ठीक "सफ़ेद स्ट्रोक + नीला फ़िल + एक साइज़ बड़ा" से अलग है; `LabeledDot` `label` को डॉट के केंद्र में रखता है और उसे अपने-आप स्केल करता है।

#### उदाहरण: ज़ोर देने वाले डॉट्स, लेबल डॉट्स और दो दीर्घवृत्त

बाईं ओर यह पहले `AnnotationDot` की तुलना डिफ़ॉल्ट `Dot` से करता है (कौन "ज़ोर देने वाला डॉट" है, एक नज़र में स्पष्ट है); बीच में एक ऐसा `LabeledDot` रखता है जिसकी त्रिज्या उसके लेबल के अनुसार समायोजित होती है और एक मैन्युअल `radius` वाला; दाईं ओर `width` / `height` का उपयोग करके दो दीर्घवृत्त बनाता है, एक चपटा और एक लंबा।

```python
from real_time_manim import Scene, AnnotationDot, LabeledDot, Ellipse, Dot, Text, \
    PURPLE, TEAL, YELLOW, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class DotsEllipseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim सीन को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("01b-AnnotationDot / LabeledDot / Ellipse", font_size=30, color=YELLOW)
        title.to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— AnnotationDot: सफ़ेद स्ट्रोक वाला ज़ोर देने का डॉट (डिफ़ॉल्ट Dot के विरुद्ध) ——
        ad = AnnotationDot().move_to([-4.2, 0.6, 0])   # डिफ़ॉल्ट: नीला फ़िल, सफ़ेद स्ट्रोक 5, त्रिज्या 0.104 (कोई positional argument नहीं, बनाने के बाद move करें)
        d = Dot([-2.7, 0.6, 0])   # तुलना के लिए: डिफ़ॉल्ट छोटा सफ़ेद डॉट (त्रिज्या 0.08, कोई स्ट्रोक नहीं)
        l1 = Text("AnnotationDot vs Dot", font_size=22, color=GREY_B)
        l1.move_to([-3.45, -0.15, 0])   # लेबल को दोनों डॉट्स के नीचे केंद्रित करें
        win.play(FadeIn(ad), FadeIn(d), run_time=0.5)   # दोनों डॉट्स को साथ फ़ेड इन करें
        win.play(FadeIn(l1), run_time=0.3)   # लेबल फ़ेड इन करें

        # —— LabeledDot: केंद्र में लेबल वाला डॉट (स्ट्रिंग अपने-आप MathTex के रूप में रेंडर होती है) ——
        ld1 = LabeledDot("x").shift([0, 0.7, 0])   # त्रिज्या लेबल के अनुसार समायोजित होती है
        ld2 = LabeledDot("42", radius=0.55).shift(DOWN * 1.15)   # त्रिज्या हाथ से दी गई
        l2 = Text("LabeledDot(label, radius)", font_size=22, color=GREY_B)
        l2.move_to([0, -2.35, 0])   # लेबल को दोनों लेबल डॉट्स के नीचे रखें
        win.play(FadeIn(ld1), run_time=0.5)   # समायोज्य त्रिज्या वाला लेबल डॉट
        win.play(FadeIn(ld2), run_time=0.5)   # मैन्युअल त्रिज्या वाला लेबल डॉट
        win.play(FadeIn(l2), run_time=0.3)   # लेबल फ़ेड इन करें

        # —— Ellipse: width / height, दोनों अक्षों की लंबाई ——
        e1 = Ellipse(width=4.2, height=1.6, color=PURPLE).shift([4.3, 0.9, 0])   # चपटा दीर्घवृत्त
        e2 = Ellipse(width=1.6, height=3.0, color=TEAL).shift([4.3, -1.4, 0])   # लंबा दीर्घवृत्त
        l3 = Text("Ellipse(width=, height=)", font_size=22, color=GREY_B)
        l3.move_to([4.3, -3.4, 0])   # लेबल को दोनों दीर्घवृत्तों के नीचे रखें
        win.play(Create(e1), run_time=0.6)   # चपटा दीर्घवृत्त बनाएँ
        win.play(Create(e2), run_time=0.6)   # लंबा दीर्घवृत्त बनाएँ
        win.play(FadeIn(l3), run_time=0.3)   # लेबल फ़ेड इन करें
        win.play(Wait(0.6))   # 0.6s रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: फ़्रेम बाएँ से दाएँ तीन ब्लॉकों में बँटा है।

- बाईं ओर एक नीला और एक सफ़ेद डॉट साथ-साथ हैं: `AnnotationDot` का फ़िल नीला और स्ट्रोक सफ़ेद है तथा यह बगल के डिफ़ॉल्ट `Dot` से एक साइज़ बड़ा है, इसलिए तुरंत स्पष्ट हो जाता है कि "ज़ोर देने वाला डॉट" कौन-सा है।
- बीच में, लेबल-अनुसार समायोज्य त्रिज्या वाला `LabeledDot("x")` पहले आता है, फिर मैन्युअल `radius=0.55` वाला `LabeledDot("42")`।
- दाईं ओर, एक "चपटा" और एक "लंबा" दीर्घवृत्त एक के बाद एक बनाए जाते हैं, जिससे सीधे दिखता है कि कौन-सा अक्ष `width` / `height` से खिंचता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-dots_ellipse.mp4" controls width="560"></video>

> नोट:
>
> - `LabeledDot` पर स्ट्रिंग लेबल `MathTex` से होकर जाता है (गणितीय इटैलिक्स); सामान्य फ़ॉन्ट (जैसे बॉडी टेक्स्ट) के लिए सीधे `Text("label")` ऑब्जेक्ट पास करें।
> - `AnnotationDot` कंस्ट्रक्टर में **कोई पोज़िशनल आर्ग्युमेंट नहीं** है — पहला पोज़िशनल आर्ग्युमेंट `radius` है। निर्देशांकों को `AnnotationDot([-4.2, 0.6, 0])` की तरह लिखने पर उन्हें त्रिज्या मान लिया जाता है और मूल बिंदु पर एक बहुत बड़ा अजीब वृत्त बन जाता है (इस पेज के उदाहरण ने परीक्षण के दौरान यह समस्या देखी); इसके बजाय इसे `.move_to(...)` / `.shift(...)` से खिसकाएँ।
> - `AnnotationDot` का डिफ़ॉल्ट नीला फ़िल अन्य नीले-से आकारों से टकरा सकता है, इसलिए जब आकृति में पहले से कोई प्रमुख रंग हो तो `fill_color=` बदलना याद रखें।

### AnnularSector / Sector / Annulus (नेटिव `_send_arc`, `01b-Basic-Shapes-Advanced-sectors.mp4` में), CubicBezier / ArcPolygon / ArcPolygonFromArcs (जेनेरिक फ़ॉलबैक, उसी वीडियो में)

```python
def __init__(self, inner_radius: float = 1, outer_radius: float = 2,
             angle: float = TAU / 4, start_angle: float = 0,
             fill_opacity: float = 1, stroke_width: float = 0,
             color: ParsableManimColor = WHITE,
             **kwargs: Any) -> None:  # AnnularSector

def __init__(self, radius: float = 1, **kwargs: Any) -> None:  # Sector

def __init__(self, start_anchor: Point3DLike, start_handle: Point3DLike,
             end_handle: Point3DLike, end_anchor: Point3DLike,
             **kwargs: Any) -> None:  # CubicBezier

def __init__(self, *vertices: Point3DLike, angle: float = TAU / 4,
             radius: float | None = None, arc_config: list[dict] | None = None,
             **kwargs: Any) -> None:  # ArcPolygon

def __init__(self, *arcs: Arc | ArcBetweenPoints, **kwargs: Any) -> None:  # ArcPolygonFromArcs
```

वलयाकार सेक्टर परिवार (`Sector` और `Annulus` दोनों `AnnularSector` के साथ निम्नलिखित पैरामीटर साझा करते हैं):

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `inner_radius` | `float` | `1` | आंतरिक त्रिज्या; `Sector` में यह पैरामीटर नहीं है (यह `inner_radius=0` वाला विशेष मामला है और केवल `radius` लेता है) |
| `outer_radius` | `float` | `2` | बाहरी त्रिज्या (`Annulus` के लिए भी वही); आंतरिक त्रिज्या से बड़ी कोई भी धनात्मक संख्या **स्वीकार करता है** |
| `radius` | `float` | `1` | (`Sector`) सेक्टर की त्रिज्या |
| `angle` | `float` | `TAU/4` (90°) | स्वीप कोण (रेडियन); ऋणात्मक मान इसे उलट देता है |
| `start_angle` | `float` | `0` | प्रारंभ कोण (रेडियन) |
| `fill_opacity` | `float` | `1` | फ़िल अपारदर्शिता; डिफ़ॉल्ट रूप से सपाट ठोस रंग |
| `stroke_width` | `float` | `0` | स्ट्रोक चौड़ाई; डिफ़ॉल्ट रूप से **कोई स्ट्रोक नहीं**; आउटलाइन चाहिए तो इसे खुद सेट करें |
| `color` | `ManimColor` | `WHITE` | रंग (डिफ़ॉल्ट रूप से सफ़ेद; चार्ट दृश्यों में इसे बदलना याद रखें) |
| `mark_paths_closed` | `bool` | `False` | (`Annulus`) पाथ-क्लोज़्ड फ़्लैग, **इसे न बदलें** |

हाथ से बनाए गए वक्र और आर्क बहुभुज:

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `start_anchor` / `end_anchor` | `Point3DLike` | आवश्यक | (`CubicBezier`) वक्र का प्रारंभ / अंत (एंकर वक्र पर स्थित होते हैं) |
| `start_handle` / `end_handle` | `Point3DLike` | आवश्यक | (`CubicBezier`) प्रारंभ / अंत पर नियंत्रण हैंडल (ये बिंदु वक्र पर नहीं होते, केवल उसे "खींचते" हैं) |
| `*vertices` | `Point3DLike...` | आवश्यक | (`ArcPolygon`) शीर्ष निर्देशांक — **हर पैरामीटर के लिए एक समूह? नहीं — हर पोज़िशनल आर्ग्युमेंट एक शीर्ष है** |
| `angle` | `float` | `TAU/4` | (`ArcPolygon`) हर किनारे पर साझा मोड़ कोण (रेडियन) |
| `radius` | `float \| None` | `None` | (`ArcPolygon`) निश्चित त्रिज्या पर मोड़; `angle` दिए जाने पर इसे अनदेखा किया जाता है |
| `arc_config` | `list[dict] \| None` | `None` | (`ArcPolygon`) प्रति-किनारे कस्टम मोड़ (हर किनारे के लिए एक `{"radius":..., "arc_center":...}` dict); इसमें से और `angle` में से एक चुनें |
| `*arcs` | `Arc \| ArcBetweenPoints...` | आवश्यक | (`ArcPolygonFromArcs`) पहले से बने आर्क, जिन्हें **सिरे से सिरे तक जोड़ा** जाना आवश्यक है (पिछले का `end` == अगले का `start`) |

> **रिटर्न**: एक भरा हुआ ब्लॉक / वक्र ऑब्जेक्ट। `Sector` ≡ `AnnularSector(inner_radius=0)`; `CubicBezier` `VMobject` को इनहेरिट करता है, और इसके एंडपॉइंट्स `get_start()` / `get_end()` से पढ़े जा सकते हैं।

#### उदाहरण: तीन-भाग वाला वलयाकार सेक्टर परिवार, एक बेज़िये और आर्क-किनारे वाला बहुभुज

ऊपरी पंक्ति में बाएँ से दाएँ तीन भरे हुए आकार हैं: समायोज्य आंतरिक और बाहरी त्रिज्या वाला एक `AnnularSector`, पाई-चार्ट `Sector`, और डोनट `Annulus`; निचली पंक्ति में तीन "रेखाएँ" हैं: चार बिंदुओं से खींचा गया S-आकार का `CubicBezier`, वह `ArcPolygon` जिसके तीन शीर्ष `PI/6` मुड़े किनारों से जुड़े हैं, और दो आर्क को सिरे से सिरे तक जोड़कर बनाया गया `ArcPolygonFromArcs`।

```python
from real_time_manim import Scene, AnnularSector, Sector, Annulus, CubicBezier, \
    ArcPolygon, ArcPolygonFromArcs, ArcBetweenPoints, Text, \
    ORANGE, RED, GREEN, BLUE, TEAL, PURPLE, YELLOW, GREY_B, \
    UP, DOWN, LEFT, RIGHT, PI, TAU, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class SectorsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim सीन को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("01b-AnnularSector / Sector / Annulus / Bezier / ArcPolygon",
                     font_size=24, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— पहली पंक्ति: तीन भरे हुए "वलयाकार सेक्टर / रिंग" ब्लॉक ——
        asec = AnnularSector(inner_radius=0.5, outer_radius=1.2, angle=2.0,
                             start_angle=PI / 2, color=ORANGE).shift(LEFT * 4.4 + UP * 0.9)   # वलयाकार सेक्टर
        cap1 = Text("AnnularSector", font_size=20, color=GREY_B).next_to(asec, DOWN, buff=0.3)
        win.play(Create(asec), FadeIn(cap1), run_time=0.6)   # वलयाकार सेक्टर बनाएँ

        sec = Sector(radius=0.95, angle=TAU / 3, color=RED).shift(UP * 0.9)   # ठोस सेक्टर (पाई चार्ट का एक टुकड़ा)
        cap2 = Text("Sector", font_size=20, color=GREY_B).next_to(sec, DOWN, buff=0.3)
        win.play(Create(sec), FadeIn(cap2), run_time=0.6)   # ठोस सेक्टर बनाएँ

        ann = Annulus(inner_radius=0.4, outer_radius=1.0, color=GREEN).shift(RIGHT * 4.4 + UP * 0.9)   # रिंग (डोनट)
        cap3 = Text("Annulus", font_size=20, color=GREY_B).next_to(ann, DOWN, buff=0.3)
        win.play(Create(ann), FadeIn(cap3), run_time=0.6)   # रिंग बनाएँ

        # —— दूसरी पंक्ति: हाथ से बनाया गया बेज़िये, और शीर्षों के बीच आर्क वाला बहुभुज ——
        cb = CubicBezier([-6.2, -2.6, 0], [-4.9, -0.9, 0], [-3.9, -3.5, 0], [-2.7, -1.8, 0],
                         color=PURPLE, stroke_width=6)   # दो एंकर + दो नियंत्रण हैंडल
        cap4 = Text("CubicBezier(4 pts)", font_size=20, color=GREY_B).move_to([-4.45, -3.7, 0])
        win.play(Create(cb), FadeIn(cap4), run_time=0.6)   # S-आकार का बेज़िये वक्र बनाएँ

        ap = ArcPolygon([-1.7, -2.9, 0], [0, -1.5, 0], [1.7, -2.9, 0],
                        angle=PI / 6, color=BLUE, stroke_width=6)   # तीन शीर्ष, किनारे आर्क से जुड़े
        cap5 = Text("ArcPolygon(angle=PI/6)", font_size=20, color=GREY_B).move_to([0, -3.7, 0])
        win.play(Create(ap), FadeIn(cap5), run_time=0.6)   # आर्क-किनारे वाला त्रिभुज बनाएँ

        a1 = ArcBetweenPoints([2.7, -2.9, 0], [4.4, -1.6, 0], angle=-PI / 3, color=TEAL)   # पहला आर्क, ऊपर की ओर मुड़ता हुआ
        a2 = ArcBetweenPoints([4.4, -1.6, 0], [6.1, -2.9, 0], angle=PI / 3, color=TEAL)   # दूसरा आर्क, नीचे की ओर झुकता हुआ
        apa = ArcPolygonFromArcs(a1, a2)   # दोनों आर्क को सिरे से सिरे तक जोड़कर एक ऑब्जेक्ट बनाएँ
        cap6 = Text("ArcPolygonFromArcs", font_size=20, color=GREY_B).move_to([4.4, -3.7, 0])
        win.play(Create(a1), run_time=0.4)   # पहला आर्क बनाएँ
        win.play(Create(a2), run_time=0.4)   # फिर दूसरा
        win.play(FadeIn(cap6), run_time=0.3)   # लेबल फ़ेड इन करें
        win.play(Wait(0.6))   # 0.6s रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: ऊपरी पंक्ति एक के बाद एक तीन भरे हुए आकार बनाती है, हर एक के साथ छोटा कैप्शन है।

- नारंगी वलयाकार सेक्टर: `inner_radius=0.5` केंद्र को खोखला कर देता है।
- लाल पाई-चार्ट टुकड़ा: एक `Sector`, केंद्र तक पूरी तरह ठोस।
- हरा रिंग: 0.4 आंतरिक त्रिज्या और 1.0 बाहरी त्रिज्या वाला डोनट।

निचली पंक्ति एक के बाद एक तीन "रेखाएँ" बनाती है: पहले चार बिंदुओं से खींचा गया बैंगनी S-आकार का क्यूबिक बेज़िये, फिर आर्क-किनारे वाला त्रिभुज "जिसके तीन शीर्षों के किनारे `angle=PI/6` से मुड़ते हैं", और अंत में दो `ArcBetweenPoints` (एक ऊपर की ओर मुड़ता हुआ, एक नीचे की ओर झुकता हुआ) जिन्हें `ArcPolygonFromArcs` एक सतत ऑब्जेक्ट में जोड़ता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-sectors.mp4" controls width="560"></video>

> नोट:
>
> - `Sector` वह सेक्टर है जो "केंद्र तक कटा" है; रिंग के केंद्र को खोखला करने के लिए `AnnularSector` का उपयोग करना होगा; वलयाकार सेक्टर परिवार का डिफ़ॉल्ट `fill_opacity=1, stroke_width=0` है (सपाट रंग, कोई रेखा नहीं), इसलिए वायरफ़्रेम जैसा रूप चाहिए तो `stroke_width=2` खुद जोड़ें।
> - `ArcPolygonFromArcs` के लिए ज़रूरी है कि पड़ोसी आर्क **सख्ती से सिरे से सिरे तक जुड़े** हों (पहले आर्क का `end` दूसरे के `start` के समान बिंदु पर हो); थोड़ा भी हटा हो तो अंतराल रह जाता है।
> - `CubicBezier` के चार पोज़िशनल आर्ग्युमेंट्स का क्रम "प्रारंभ एंकर → प्रारंभ हैंडल → अंत हैंडल → अंत एंकर" है; एंकर और हैंडल की अदला-बदली न करें — बदलने पर वक्र अपेक्षित सीमा से बाहर उड़ जाता है।
> - `ArcPolygon` के हर किनारे की अवतलता **शीर्षों को लिखे जाने के क्रम और `angle` के चिह्न** से तय होती है: यह उदाहरण बिंदुओं को "ऊपर → बाएँ → दाएँ" लिखता है और अंदर की ओर अवतल आर्क किनारे पाता है (तीन-नोकीले तारे जैसे); शीर्षों का क्रम या `angle` का चिह्न बदलने से अवतलता उलट जाती है।

---

इन्हें भी देखें: [मूल आकार](01-Basic-Shapes.md) · [रेखाएँ और तीर](02-Lines-and-Arrows.md) · [बहुभुज और तारे](03-Polygons-and-Stars.md) · [आयत और विशेष बहुभुज](03b-Rectangles-and-Special-Polygons.md)