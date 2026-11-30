# रेखाएँ और तीर (2): टिप बेस क्लास और सात एरोहेड आकार

[रेखाएँ और तीर (1)](02-Lines-and-Arrows.md) से आगे बढ़ते हुए: `TipableVMobject` उन सभी ऑब्जेक्ट की बेस क्लास है जो "एरो टिप ले सकते हैं" (`Line` / `Arrow` / `Arc` / `Circle` सभी इसे इनहेरिट करते हैं)। यह पेज पहले इसके तीन कंस्ट्रक्टर पैरामीटर और दो मेथड `add_tip` / `get_tip` को कवर करता है, फिर सात बदले जा सकने वाले टिप आकार देता है (`mobject/geometry/tips.py`)।

टिप कस्टम कर्व होते हैं और सामान्य bezier fallback से गुज़रते हैं — टिप बेस क्लास और सात एरोहेड आकार रेंडर-सत्यापित हैं (2026-10-11), और इस पेज के दोनों उदाहरण रेंडर और सत्यापित किए गए हैं।

## पैरामीटर

### TipableVMobject: tip_length / add_tip / get_tip

```python
def __init__(self, tip_length: float = 0.35,
             normal_vector: Vector3DLike = [0, 0, 1],
             tip_style: dict | None = None, **kwargs: Any) -> None:  # TipableVMobject

def add_tip(self, tip: ArrowTip | None = None,
            tip_shape: type[ArrowTip] | None = None,
            tip_length: float | None = None,
            tip_width: float | None = None,
            at_start: bool = False) -> Self:  # TipableVMobject.add_tip

def get_tip(self) -> VMobject:  # TipableVMobject.get_tip
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `tip_length` | `float` | `0.35` | टिप की लंबाई (कंस्ट्रक्शन के समय दी जाती है; `add_tip(tip_length=)` इसे ओवरराइड कर सकता है) |
| `normal_vector` | `array-like` | `OUT` (`[0,0,1]`) | उस तल का नॉर्मल वेक्टर जिसमें टिप स्थित है; **इसे न बदलें** |
| `tip_style` | `dict \| None` | `None` | टिप-स्टाइल ओवरराइड का dict, सामान्यतः `None` ही रहने दें |
| `tip` | `ArrowTip \| None` | `None` | (`add_tip`) सीधे एक **तैयार टिप इंस्टेंस** दें — इसमें से या `tip_shape` में से एक चुनें |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | (`add_tip`) **क्लास ही** पास करें (कोष्ठक के बिना), जैसे `ArrowSquareTip` |
| `tip_length` | `float \| None` | `None` | (`add_tip`) कंस्ट्रक्शन के समय दी गई टिप लंबाई को ओवरराइड करें |
| `tip_width` | `float \| None` | `None` | (`add_tip`) टिप की चौड़ाई को ओवरराइड करें |
| `at_start` | `bool` | `False` | `True` = टिप **शुरुआती** सिरे पर लगाएँ (डिफ़ॉल्ट रूप से यह दूर वाले सिरे पर जाती है) |

> **रिटर्न**: `add_tip(...)` ऑब्जेक्ट को ही लौटाता है (चेन करने योग्य, `.animate` के साथ काम करता है); `get_tip()` टिप ऑब्जेक्ट लौटाता है — ध्यान दें कि यह **कोई आर्ग्युमेंट नहीं** लेता (यह `get_tip(0)` नहीं है), और दो टिप होने पर यह दूर वाले सिरे वाली लौटाता है; सभी एक साथ पाने के लिए `get_tips()` का उपयोग करें (जिस क्रम में लगाई गईं उसी क्रम में लौटाई जाती हैं)। `TipableVMobject` को सामान्यतः सीधे इंस्टैंशिएट नहीं किया जाता; इसके बजाय आप इसकी मेथड किसी तैयार ऑब्जेक्ट जैसे `Line` / `Arc` पर कॉल करते हैं।

#### उदाहरण: रेखाओं और आर्क्स पर टिप लगाना, प्राप्त करना और बदलना

पाँच पंक्तियाँ:

- पहली एक सादी **बिना-टिप** रेखा है;
- दूसरी को कंस्ट्रक्शन के समय `tip_length=0.6` दिया गया है, फिर `add_tip()` एक टिप लगाता है और `get_tip()` उसे वापस प्राप्त करके पीला रंग देता है (यह सिद्ध करता है कि वह प्राप्त हुई);
- तीसरी टिप को `at_start=True` के साथ बाएँ सिरे पर लगाती है;
- चौथी `tip=` के साथ एक तैयार चौकोर टिप देती है;
- दाईं ओर एक आर्क के भी अपने पुच्छ पर टिप लगाई गई है।

```python
from real_time_manim import Scene, Line, Arc, Text, \
    BLUE, RED, GREEN, TEAL, YELLOW, GREY_B, UP, DOWN, PI, \
    ArrowSquareTip, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipsBaseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim scene को "win" नामक RTM विंडो से बाँधें
        title = Text("02b-add_tip / get_tip / tip_length", font_size=30, color=YELLOW)
        title.to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— रेखाओं में डिफ़ॉल्ट रूप से टिप नहीं होती, add_tip() उसी स्थान पर एक लगा देता है ——
        ln1 = Line([-5.5, 2.0, 0], [0.5, 2.0, 0], color=BLUE, stroke_width=7)   # Line में डिफ़ॉल्ट रूप से टिप नहीं होती
        c1 = Text("Line (no tip yet)", font_size=22, color=GREY_B).next_to(ln1, DOWN, buff=0.15)
        win.play(Create(ln1), FadeIn(c1), run_time=0.6)   # सादी रेखा + कैप्शन बनाएँ

        # —— tip_length कंस्ट्रक्शन के समय दी जाती है; get_tip() टिप ऑब्जेक्ट वापस प्राप्त करता है ——
        ln2 = Line([-5.5, 0.75, 0], [0.5, 0.75, 0], color=RED, stroke_width=7, tip_length=0.6)   # कंस्ट्रक्शन के समय tip_length दें
        c2 = Text("tip_length=0.6 + add_tip() + get_tip()", font_size=20, color=GREY_B)
        c2.next_to(ln2, DOWN, buff=0.15)   # कैप्शन नीचे है
        win.play(Create(ln2), run_time=0.5)   # पहले सादी रेखा बनाएँ
        win.play(ln2.animate.add_tip(), run_time=0.5)   # tip_length=0.6 के साथ टिप लगाएँ
        tip = ln2.get_tip()   # अभी लगाई गई टिप वापस प्राप्त करें (get_tip कोई आर्ग्युमेंट नहीं लेता)
        win.play(tip.animate.set_color(YELLOW), FadeIn(c2), run_time=0.4)   # टिप को पीला रंगें ताकि सिद्ध हो कि वह प्राप्त हुई

        # —— at_start: टिप को शुरुआती सिरे पर लगाएँ ——
        ln3 = Line([-5.5, -0.5, 0], [0.5, -0.5, 0], color=GREEN, stroke_width=7)   # शुरुआत बाईं ओर है
        c3 = Text("add_tip(at_start=True)", font_size=22, color=GREY_B).next_to(ln3, DOWN, buff=0.15)
        win.play(Create(ln3), run_time=0.4)   # पहले सादी रेखा बनाएँ
        win.play(ln3.animate.add_tip(at_start=True), FadeIn(c3), run_time=0.5)   # टिप बाएँ सिरे पर लगाएँ

        # —— tip=: सीधे एक तैयार टिप इंस्टेंस दें ——
        ln4 = Line([-5.5, -1.75, 0], [0.5, -1.75, 0], color=TEAL, stroke_width=7)   # चौकोर टिप लगाने वाले हैं
        c4 = Text("add_tip(tip=ArrowSquareTip(...))", font_size=18, color=GREY_B)
        c4.next_to(ln4, DOWN, buff=0.15)   # कैप्शन नीचे है
        win.play(Create(ln4), run_time=0.4)   # पहले सादी रेखा बनाएँ
        win.play(ln4.animate.add_tip(tip=ArrowSquareTip(length=0.42)), FadeIn(c4), run_time=0.5)   # तैयार चौकोर टिप इंस्टेंस लगाएँ

        # —— कोई भी आर्क भी टिप ले सकता है (आर्क के पुच्छ पर एक एरोहेड) ——
        arc = Arc(radius=1.1, start_angle=-PI / 4, angle=PI / 2, color=YELLOW, stroke_width=7)
        arc.shift([4.6, 1.0, 0])   # ऊपर दाईं ओर एक आर्क
        c5 = Text("arc.add_tip(tip_length=0.3)", font_size=22, color=GREY_B).move_to([4.6, -0.6, 0])
        win.play(Create(arc), run_time=0.5)   # पहले आर्क बनाएँ
        win.play(arc.animate.add_tip(tip_length=0.3), FadeIn(c5), run_time=0.5)   # आर्क के पुच्छ पर टिप लगाएँ + कैप्शन
        win.play(Wait(0.6))   # 0.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पहली चार पंक्तियाँ `add_tip` का उपयोग करने के चार तरीकों से गुज़रती हैं।

- एक सादी रेखा में कोई टिप नहीं होती।
- कंस्ट्रक्शन के समय `0.6` लंबाई वाली टिप तय की गई (`get_tip()` उसे प्राप्त करके पीला रंगता है, ताकि आप स्पष्ट रूप से देख सकें कि वह "प्राप्त हुई")।
- `at_start=True` टिप को दूसरे सिरे पर लगाता है।
- `tip=ArrowSquareTip(...)` एक तैयार इंस्टेंस लगाता है।

दाईं ओर दिखाता है कि "टिप केवल रेखाओं की ही नहीं होती": एक `Arc` को उसके पुच्छ पर टिप मिलती है, जिसमें कैप्शन `tip_length=0.3` दर्शाता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tips_base.mp4" controls width="560"></video>

> नोट:
>
> - `get_tip()` **कोई आर्ग्युमेंट नहीं** लेता (कोई भी पुराना संदर्भ जो `get_tip(0)` दिखाता है गलत है); सभी टिप के लिए `get_tips()` का उपयोग करें।
> - `tip=` एक **इंस्टेंस** लेता है जबकि `tip_shape=` एक **क्लास** लेता है — `tip_shape=ArrowSquareTip` बिना कोष्ठक के लिखें, और `tip=ArrowSquareTip(length=0.42)` कोष्ठक के साथ।
> - जब कंस्ट्रक्शन-समय की `tip_length` और `add_tip(tip_length=)` दोनों आएँ, तो बाद वाला जीतता है।
> - `Line` डिफ़ॉल्ट रूप से सादी होती है और उसमें कोई टिप नहीं होती; `Arrow` वह है जो टिप के साथ आता है — `Line` पर अपने आप टिप दिखने का इंतज़ार न करें।

### सात टिप आकार: tip_shape के लिए वैध मान

```python
StealthTip(fill_opacity=1, stroke_width=3, length=0.175, start_angle=PI, **kwargs)
ArrowTriangleTip(fill_opacity=0, stroke_width=3, length=0.35, width=0.35, start_angle=PI, **kwargs)
ArrowTriangleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowCircleTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowCircleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowSquareTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowSquareFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `fill_opacity` | `float` | खोखला `0` / भरा हुआ `1` | क्या यह भरा हुआ है; ध्यान दें कि `StealthTip` डिफ़ॉल्ट रूप से **भरा हुआ** है (`1`) |
| `stroke_width` | `float` | खोखला `3` / भरा हुआ `0` | स्ट्रोक की चौड़ाई, फ़िल के पूरक |
| `length` | `float` | `0.35` (`StealthTip` के लिए `0.175`) | टिप की लंबाई; भरे हुए संस्करणों पर यह `**kwargs` के माध्यम से आगे जाती है (सत्यापित: `ArrowTriangleFilledTip(length=0.5)` प्रभावी होता है) |
| `width` | `float` | `0.35` | टिप की चौड़ाई; केवल `ArrowTriangleTip` इसे स्पष्ट रूप से सूचीबद्ध करता है, अन्य आकार "लंबाई बराबर चौड़ाई" हैं या इसे `**kwargs` के माध्यम से लेते हैं |
| `start_angle` | `float` | `PI` | टिप का अभिविन्यास (रेडियन); **इसे न बदलें** |

> **रिटर्न**: टिप क्लास ही (एक `ArrowTip` उपवर्ग; `ArrowTip` `VMobject` को इनहेरिट करता है)। सात जोड़ों में आते हैं — खोखले संस्करण `fill_opacity=0 + stroke_width=3` हैं और भरे हुए संस्करण `fill_opacity=1 + stroke_width=0` हैं; एकमात्र अपवाद `StealthTip` है, जिसका कोई जोड़ीदार खोखला संस्करण नहीं है, जो भरा हुआ आता है और छोटा व नन्हा है।

#### उदाहरण: सात टिप की पंक्ति-दर-पंक्ति तुलना

समान पैरामीटर वाले सात नीले तीर (`buff=0`, `stroke_width=6`), प्रत्येक केवल `tip_shape=` बदलता है, दाईं ओर क्लास के नाम नीचे की ओर सूचीबद्ध हैं। ध्यान दें कि `tip_shape` एक **क्लास** लेता है (कोष्ठक के बिना); `StealthTip` एक छोटी भरी हुई टिप है, और तीनों `Arrow*Tip` समूहों में प्रत्येक का एक खोखला और एक भरा हुआ संस्करण है।

```python
from real_time_manim import Scene, Arrow, Text, \
    StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip, \
    ArrowCircleTip, ArrowCircleFilledTip, ArrowSquareTip, ArrowSquareFilledTip, \
    YELLOW, GREY_B, UP, RIGHT, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipShapesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim scene को "win" नामक RTM विंडो से बाँधें
        title = Text("02b-7 tip shapes (tip_shape=...)", font_size=30, color=YELLOW)
        title.to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        names = ["StealthTip", "ArrowTriangleTip", "ArrowTriangleFilledTip",
                 "ArrowCircleTip", "ArrowCircleFilledTip",
                 "ArrowSquareTip", "ArrowSquareFilledTip"]   # सात टिप क्लास के नाम
        shapes = [StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
                  ArrowCircleTip, ArrowCircleFilledTip,
                  ArrowSquareTip, ArrowSquareFilledTip]   # सात क्लास स्वयं (क्लास पास करें, इंस्टेंस नहीं)
        ys = [2.6, 1.7, 0.8, -0.1, -1.0, -1.9, -2.8]   # सात पंक्तियों के y निर्देशांक
        for name, shape, y in zip(names, shapes, ys):   # पंक्ति-दर-पंक्ति बनाएँ: तीर + दाईं ओर क्लास का नाम
            a = Arrow([-5.2, y, 0], [2.2, y, 0], buff=0, stroke_width=6,
                      tip_shape=shape)   # tip_shape एक "क्लास" लेता है, कोष्ठक के बिना
            lab = Text(name, font_size=22, color=GREY_B).next_to(a, RIGHT, buff=0.3)
            win.play(Create(a), FadeIn(lab), run_time=0.45)   # तीर + क्लास-नाम कैप्शन बनाएँ
        win.play(Wait(0.6))   # 0.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `zip` तीन सूचियों को पंक्तिबद्ध करता है — क्लास के नाम, क्लास, और y निर्देशांक — और सात पंक्तियों पर लूप करता है; प्रत्येक पंक्ति समान पैरामीटर वाला एक नीला तीर है जिसका एकमात्र चर `tip_shape=` है, और दाईं ओर क्लास का नाम टिका हुआ है। वे एक नज़र में तुलना करते हैं: `StealthTip` भरी हुई है और उसकी टिप सबसे छोटी है; त्रिभुज / वृत्त / चौकोर समूहों में प्रत्येक का खोखला संस्करण (पतला स्ट्रोक) ऊपर और भरा हुआ संस्करण (ठोस) नीचे होता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tip_shapes.mp4" controls width="560"></video>

> नोट: `tip_shape=` एक **क्लास लेता है, इंस्टेंस नहीं** — यदि आप `tip_shape=ArrowSquareTip()` (कोष्ठक के साथ) लिखते हैं तो आपको `tip=ArrowSquareTip(...)` पर स्विच करना चाहिए। किसी `Arrow` की डिफ़ॉल्ट टिप को किसी आकार में बदलने के लिए, बस `Arrow(..., tip_shape=...)` करें (जो ठीक वही है जो यह उदाहरण करता है); बड़े पैमाने पर शैलियाँ बदलते समय, `tip_shape` को एक वेरिएबल में संग्रहीत करके पास करना सबसे कम परेशानी का काम है।

---

इन्हें भी देखें: [रेखाएँ और तीर](02-Lines-and-Arrows.md) · [कोण और कॉलआउट बॉक्स](04-Angles-and-Callout-Boxes.md) · [VMobject शैलियाँ](07-VMobject-Styles.md)