# रेखाएँ और तीर (1): रेखाखंड, बिंदुयुक्त रेखाएँ और तीर

"रेखाएँ" और "तीर" दो प्रकार के मूल निर्माण खंड हैं: `Line` परिवार (सीधी रेखाएँ, वक्र रेखाएँ, बिंदुयुक्त रेखाएँ, स्पर्शरेखाएँ, समकोण मोड़) और `Arrow` परिवार (एक- / दो-सिरे वाले तीर, सदिश)। ये सभी क्लासें `mobject/geometry/line.py` में परिभाषित हैं और सभी स्ट्रोक तथा फ़िल शैलियाँ लेती हैं (देखें [VMobject styles](07-VMobject-Styles.md)); तीर अपनी नोक का आकार भी बदल सकते हैं (देखें [Arrow tips](02b-Arrow-Tips.md))।

रेंडरिंग पथ पर:

- `Line` / `DashedLine` / `Arrow` मूल पथ का उपयोग करते हैं (कोर क्लासें पहले से ही रेंडर-सत्यापित हैं, 2026-10-11);
- `TangentLine` (`line.py:413`, एक `Line` उपवर्ग) मूल `_send_line` (`paint.py:996`) का उपयोग करता है;
- `Vector` / `DoubleArrow` (`line.py:714/819`, `Arrow` उपवर्ग) मूल `_send_arrow` (`paint.py:967`) का उपयोग करते हैं; (`DoubleArrow` के लिए एक समर्पित `tests/test_double_arrow.py` भी है);
- केवल `Elbow` (`line.py:465`, सीधा `VMobject` वंशज) सामान्य फ़ॉलबैक में जाता है।

इन सभी चारों को दोनों उदाहरणों के साथ रेंडर और सत्यापित किया गया है।

## पैरामीटर

### Line, DashedLine, TangentLine (`02-Lines-and-Arrows-lines.mp4` में), Elbow (`02-Lines-and-Arrows-lines.mp4` में, सामान्य फ़ॉलबैक)

```python
def __init__(self, start: Point3DLike | Mobject = [-1, 0, 0],
             end: Point3DLike | Mobject = [1, 0, 0], buff: float = 0,
             path_arc: float = 0, **kwargs: Any) -> None:  # Line

def __init__(self, *args: Any, dash_length: float = 0.05,
             dashed_ratio: float = 0.5, **kwargs: Any) -> None:  # DashedLine

def __init__(self, vmob: VMobject, alpha: float, length: float = 1,
             d_alpha: float = 1e-06, **kwargs: Any) -> None:  # TangentLine

def __init__(self, width: float = 0.2, angle: float = 0,
             **kwargs: Any) -> None:  # Elbow
```

रेखाखंड और बिंदुयुक्त रेखाएँ (`DashedLine` के स्थितीय आर्ग्युमेंट `Line` के समान हैं):

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `start` / `end` | `Point3DLike \| Mobject` | `[-1,0,0]` / `[1,0,0]` | आरंभ / अंत; निर्देशांक स्वीकार करता है, और एक `Mobject` भी (रेखा स्वचालित रूप से ऑब्जेक्ट से जुड़ जाती है) |
| `buff` | `float` | `0` | दोनों सिरों पर अंदर की ओर प्रविष्टि |
| `path_arc` | `float` | `0` | वह कोण (रेडियन) जो खंड को चाप में मोड़ता है; `0` का अर्थ सीधी रेखा है, और चिह्न मोड़ की दिशा नियंत्रित करता है |
| `dash_length` | `float` | `0.05` | (`DashedLine`) प्रत्येक ठोस डैश की लंबाई |
| `dashed_ratio` | `float` | `0.5` | (`DashedLine`) **"डैश + अंतराल" अवधि का ठोस अंश**: `0.5` डैश और अंतराल को बराबर बनाता है, और 1 के जितना निकट होगा उतना अधिक सतत दिखेगा |

> **Line / DashedLine का लौटाया गया मान**: एक रेखा ऑब्जेक्ट (`Line` `VMobject` से विरासत में मिलता है)। 0.21 से `DashedLine` में केवल ऊपर दिए गए दो डैश पैरामीटर हैं — `num_dashes=` नहीं है (पुराने संदर्भों की नकल न करें, यह या तो `**kwargs` में समा जाता है या त्रुटि उत्पन्न करता है)।

स्पर्शरेखाएँ और समकोण:

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | आवश्यक | (`TangentLine`) वह वक्र जिसकी स्पर्शरेखा ली जाती है (कोई भी `VMobject` काम करता है) |
| `alpha` | `float` | आवश्यक | (`TangentLine`) वक्र पर स्थिति अनुपात; `0` आरंभ है, `1` अंत, मध्यबिंदु `0.5` |
| `length` | `float` | `1` | (`TangentLine`) स्पर्शरेखा खंड की कुल लंबाई |
| `d_alpha` | `float` | `1e-06` | (`TangentLine`) संख्यात्मक-विभेदन चरण; **इसे न बदलें** |
| `width` | `float` | `0.2` | (`Elbow`) दो छोटे खंडों की लंबाई |
| `angle` | `float` | `0` | (`Elbow`) समग्र घूर्णन (रेडियन); `PI/2` इसे 90° घुमाकर अभिमुखता बदल देता है |

> **TangentLine / Elbow का लौटाया गया मान**: एक सीधे खंड वाला ऑब्जेक्ट।

#### उदाहरण: सीधी, वक्र, बिंदुयुक्त, साथ में एक स्पर्शरेखा और एक समकोण

बाईं ओर के स्तंभ में ऊपर से नीचे चार रेखाएँ हैं: डिफ़ॉल्ट सीधी रेखा, `path_arc=0.6` के साथ समान अंत्य बिंदुओं से मोड़ा गया एक चाप, और `dash_length=0.15` वाली एक टील बिंदुयुक्त रेखा; ऊपरी दाईं ओर एक चाप पर उसके मध्यबिंदु पर एक लाल स्पर्शरेखा है, और निचली दाईं ओर `angle=0` तथा `angle=PI/2` के साथ दो `Elbow` खींचे गए हैं।

```python
from real_time_manim import Scene, Line, DashedLine, TangentLine, Elbow, Arc, Text, \
    BLUE, YELLOW, ORANGE, TEAL, GREEN, RED, GREY_B, UP, DOWN, PI, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाँधें
        title = Text("02-Line / DashedLine / TangentLine / Elbow", font_size=28, color=YELLOW)
        title.to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— Line: start और end + path_arc "सीधी रेखा" को मोड़ता है ——
        ln = Line([-5.6, 2.2, 0], [0.4, 2.2, 0], stroke_width=6, color=YELLOW)   # डिफ़ॉल्ट path_arc=0: सीधी
        c1 = Text("Line(start, end)", font_size=22, color=GREY_B).next_to(ln, DOWN, buff=0.15)
        win.play(Create(ln), FadeIn(c1), run_time=0.6)   # सीधी रेखा + कैप्शन खींचें

        ln2 = Line([-5.6, 0.9, 0], [0.4, 0.9, 0], path_arc=0.6, stroke_width=6, color=ORANGE)   # वही अंत्य बिंदु, path_arc≠0 इसे चाप में मोड़ देता है
        c2 = Text("Line(path_arc=0.6)", font_size=22, color=GREY_B).next_to(ln2, DOWN, buff=0.15)
        win.play(Create(ln2), FadeIn(c2), run_time=0.6)   # चाप + कैप्शन खींचें

        # —— DashedLine: dash_length / dashed_ratio ——
        dl = DashedLine([-5.6, -0.7, 0], [0.4, -0.7, 0], dash_length=0.15,
                       dashed_ratio=0.55, color=TEAL, stroke_width=5)   # डैश 0.15, ठोस अंश 0.55
        c3 = Text("DashedLine(dash_length=0.15)", font_size=22, color=GREY_B).next_to(dl, DOWN, buff=0.15)
        win.play(Create(dl), FadeIn(c3), run_time=0.6)   # बिंदुयुक्त रेखा + कैप्शन खींचें

        # —— TangentLine: alpha पर वक्र की स्पर्शरेखा ——
        arc = Arc(radius=1.0, start_angle=-PI / 3, angle=2 * PI / 3, color=BLUE, stroke_width=6)
        arc.shift([4.6, 1.9, 0])   # ऊपरी दाईं ओर एक चाप रखें
        tl = TangentLine(arc, 0.5, length=2.4, color=RED, stroke_width=6)   # चाप के मध्यबिंदु पर स्पर्शरेखा (alpha=0.5)
        c4 = Text("TangentLine(arc, 0.5)", font_size=22, color=GREY_B).move_to([4.6, 0.3, 0])   # स्पर्शरेखा के नीचे
        win.play(Create(arc), run_time=0.5)   # पहले चाप खींचें
        win.play(Create(tl), FadeIn(c4), run_time=0.6)   # फिर स्पर्शरेखा + कैप्शन

        # —— Elbow: एक समकोण मोड़ (angle दिशा घुमाता है) ——
        e1 = Elbow(width=0.5, angle=0, color=GREEN, stroke_width=6).shift([3.8, -1.9, 0])   # मूल अभिमुखता
        e2 = Elbow(width=0.5, angle=PI / 2, color=GREEN, stroke_width=6).shift([5.4, -1.9, 0])   # 90° घुमाया गया
        c5 = Text("Elbow(angle=0 / PI/2)", font_size=22, color=GREY_B).move_to([4.6, -2.9, 0])
        win.play(FadeIn(e1), FadeIn(e2), run_time=0.5)   # दोनों कोने साथ में प्रकट होते हैं
        win.play(FadeIn(c5), run_time=0.3)   # कैप्शन फ़ेड-इन करें
        win.play(Wait(0.6))   # 0.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: फ़्रेम को तीन खंडों में बाँटा गया है।

- बाईं ओर के स्तंभ की तीनों रेखाएँ एक ही अंत्य बिंदु युग्म साझा करती हैं: पहली डिफ़ॉल्ट का उपयोग करती है (एक सीधी पीली रेखा), दूसरी केवल `path_arc=0.6` जोड़ती है और एक नारंगी चाप में मुड़ जाती है, और तीसरी, एक `DashedLine`, `dash_length=0.15` के साथ एक टील बिंदुयुक्त रेखा खींचती है।
- ऊपरी दाईं ओर पहले एक नीला चाप खींचा जाता है, फिर चाप के मध्यबिंदु पर (`alpha=0.5`) 2.4 लंबी एक लाल स्पर्शरेखा उत्पन्न की जाती है।
- निचली दाईं ओर, दो समकोण मोड़ — एक मूल अभिमुखता में और एक 90° घुमाया गया — सीधे `angle` के प्रभाव का तुलनात्मक अवलोकन कराते हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-lines.mp4" controls width="560"></video>

> नोट:
>
> - जब `start` / `end` को एक `Mobject` दिया जाता है, तो रेखा उस ऑब्जेक्ट से जुड़ जाती है ("कनेक्टर रेखाओं" के लिए बहुत सामान्य)।
> - `path_arc` की मोड़ दिशा चिह्न से तय होती है — धनात्मक और ऋणात्मक विपरीत दिशाओं में मुड़ते हैं।
> - `TangentLine` का `alpha` **वक्र-पैरामीटर अनुपात** है, न कि x निर्देशांक — जब वक्र बहुत दूर तक फैला हो, तो "मध्यबिंदु" आवश्यक रूप से ज्यामितीय मध्यबिंदु नहीं होता।
> - `Elbow` डिफ़ॉल्ट रूप से केवल 0.2 लंबा है; यह एक छोटा कोना-चिह्न है, न कि कोई निर्देशांक अक्ष।

### Arrow, Vector (`02-Lines-and-Arrows-arrows.mp4` में), DoubleArrow (`02-Lines-and-Arrows-arrows.mp4` में, समर्पित `tests/test_double_arrow.py`)

```python
def __init__(self, *args: Any, stroke_width: float = 6, buff: float = 0.25,
             max_tip_length_to_length_ratio: float = 0.25,
             max_stroke_width_to_length_ratio: float = 5,
             **kwargs: Any) -> None:  # Arrow

def __init__(self, direction: array-like = RIGHT, buff: float = 0,
             **kwargs: Any) -> None:  # Vector

def __init__(self, *args: Any, **kwargs: Any) -> None:  # DoubleArrow
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*args` | — | `[-1,0,0]`, `[1,0,0]` | (`Arrow` / `DoubleArrow`) पहले दो स्थितीय आर्ग्युमेंट `start` और `end` हैं, अर्थात् `Arrow(LEFT*2, RIGHT*2)`; एक `Mobject` भी काम करता है |
| `stroke_width` | `float` | `6` | रेखा की चौड़ाई (डंड सहित) |
| `buff` | `float` | `0.25` | दोनों सिरों पर अंदर की ओर प्रविष्टि — ध्यान दें `Arrow` का डिफ़ॉल्ट **0.25** है (`Line` का 0 है), इसलिए नोक अंत्य बिंदु के पूरी तरह भीतर रुकती है |
| `max_tip_length_to_length_ratio` | `float` | `0.25` | नोक की लंबाई / तीर की लंबाई पर ऊपरी सीमा; तीर जितना छोटा होगा नोक उतनी ही अधिक स्वचालित रूप से सिकुड़ेगी, **इसे हाथ से समायोजित न करें** |
| `max_stroke_width_to_length_ratio` | `float` | `5` | स्ट्रोक चौड़ाई / तीर लंबाई पर ऊपरी सीमा, ताकि छोटा तीर "मोटा गोला" न बन जाए; **इसे हाथ से समायोजित न करें** |
| `direction` | `array-like` | `RIGHT` | (`Vector`) मूल बिंदु से लेकर दिशा / अंत्य निर्देशांक |
| `buff` | `float` | `0` | (`Vector`) आरंभ प्रविष्टि; डिफ़ॉल्ट रूप से यह ठीक मूल बिंदु से प्रारंभ होता है |

> **लौटाया गया मान**: नोक वाली एक रेखा। सामान्य विधियाँ: `Arrow.scale(factor, scale_tips=True)` (क्या नोक भी साथ में स्केल होती है), `Arrow.get_normal_vector()`; `Vector.coordinate_label(integer_labels=True, n_dim=2, color=None)` अंत्य निर्देशांकों का एक लेबल (एक `Matrix`) लौटाता है। `DoubleArrow` बिल्कुल `Arrow` के समान पैरामीटर लेता है, बस इसके दोनों सिरों पर नोक होती है।

#### उदाहरण: एक साधारण तीर, एक छोटा मोटा तीर, एक दो-सिरे वाला, और एक सदिश निर्देशांक लेबल

तीरों के चार समूह:

- साधारण लंबाई का एक नीला `Arrow`;
- एक लाल तीर जो छोटा और मोटा है — `max_*_ratio` सीमाएँ नोक को स्वचालित रूप से सिकोड़ती हैं और स्ट्रोक चौड़ाई को सीमित करती हैं, इसलिए सिर और डंड अनुपात में रहते हैं;
- एक बैंगनी `DoubleArrow` जो एक माप-रेखा दर्शाता है;
- नीचे दो `Vector`, जिनमें दाईं ओर वाला `coordinate_label()` के साथ अपने अंत्य बिंदु के पास `(2, 1)` का लेबल लगाता है।

```python
from real_time_manim import Scene, Arrow, Vector, DoubleArrow, Text, \
    BLUE, RED, GREEN, TEAL, PURPLE, YELLOW, WHITE, GREY_B, UP, DOWN, UR, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाँधें
        title = Text("02-Arrow / Vector / DoubleArrow", font_size=30, color=YELLOW)
        title.to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— Arrow: अनुपात स्वचालित रूप से नियंत्रित होते हैं, छोटी रेखा कभी सिर-भारी नहीं दिखती ——
        a1 = Arrow([-5.6, 2.0, 0], [0.6, 2.0, 0], color=BLUE, buff=0)   # साधारण लंबाई
        c1 = Text("Arrow(start, end, buff=0)", font_size=22, color=GREY_B).next_to(a1, DOWN, buff=0.15)
        win.play(Create(a1), FadeIn(c1), run_time=0.7)   # साधारण तीर + कैप्शन खींचें

        a2 = Arrow([-5.6, 0.6, 0], [-2.4, 0.6, 0], color=RED, buff=0, stroke_width=14)   # छोटा और मोटा: नोक का अनुपात स्वचालित रूप से सीमित होता है
        c2 = Text("short arrow + stroke_width=14", font_size=22, color=GREY_B).next_to(a2, DOWN, buff=0.15)
        win.play(Create(a2), FadeIn(c2), run_time=0.7)   # छोटा मोटा तीर + कैप्शन खींचें

        # —— DoubleArrow: दोनों सिरों पर नोक ——
        da = DoubleArrow([3.4, 2.0, 0], [6.6, 2.0, 0], color=PURPLE, buff=0)   # दो-सिरे वाला (एक माप-रेखा, निर्देशांक लेबल के लिए जगह बनाने हेतु दाईं ओर सरकाया गया)
        c3 = Text("DoubleArrow", font_size=22, color=GREY_B).next_to(da, DOWN, buff=0.15)
        win.play(Create(da), FadeIn(c3), run_time=0.7)   # दो-सिरे वाला तीर + कैप्शन खींचें

        # —— Vector: मूल बिंदु से प्रारंभ + coordinate_label निर्देशांकों का लेबल लगाता है ——
        v = Vector([2.4, 1.4, 0], color=GREEN).shift([-4.8, -1.7, 0])   # दिशा सदिश ("मूल" से direction की ओर)
        c4 = Text("Vector([2.4, 1.4])", font_size=22, color=GREY_B).move_to([-4.4, -3.0, 0])
        win.play(Create(v), FadeIn(c4), run_time=0.7)   # सदिश + कैप्शन खींचें

        v2 = Vector([2, 1, 0], color=TEAL)   # इसे मूल बिंदु पर रखें: coordinate_label अंत्य बिंदु के विश्व निर्देशांकों को गोल करता है
        lab = v2.coordinate_label(color=WHITE).next_to(v2.get_end(), UR, buff=0.2)   # अंत्य बिंदु के पास लेबल (2, 1)
        c5 = Text("coordinate_label()", font_size=22, color=GREY_B).move_to([1.4, -0.9, 0])
        win.play(Create(v2), run_time=0.5)   # सदिश खींचें
        win.play(FadeIn(lab), FadeIn(c5), run_time=0.5)   # निर्देशांक लेबल + कैप्शन
        win.play(Wait(0.6))   # 0.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: तीरों के चार समूह एक के बाद एक प्रकट होते हैं।

- पहली पंक्ति में एक नीला साधारण तीर है (`buff=0` नोक को अंत्य बिंदु के साथ संरेखित करता है)।
- दूसरी पंक्ति का लाल तीर केवल 3.2 लंबा है फिर भी उसे `stroke_width=14` दिया गया है — `max_*_ratio` सीमाएँ नोक को स्वचालित रूप से सिकोड़ती हैं और स्ट्रोक चौड़ाई को सीमित करती हैं, इसलिए यह अब भी संतुलित दिखता है।
- ऊपरी दाईं ओर का बैंगनी `DoubleArrow` दोनों सिरों पर नोक रखता है और "दो बिंदुओं के बीच की दूरी" को अंकित करने का मानक तरीका है।
- नीचे के दो `Vector`s में से दूसरा अपनी तीर-नोक के पास `coordinate_label()` के साथ `(2, 1)` निर्देशांक लेबल लगाता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-arrows.mp4" controls width="560"></video>

> नोट:
>
> - `Arrow` का `buff` डिफ़ॉल्ट रूप से **0.25** है (`Line` का 0 है); यदि नोक को ठीक अंत्य बिंदु तक दबाना हो तो स्पष्ट रूप से `buff=0` लिखें।
> - दो `max_*_ratio` पैरामीटर "गलती-रोधी" हैं — केवल इन्हीं के कारण एक छोटा मोटा तीर विकृत नहीं होता, इसलिए इन्हें **कम न करें**।
> - `Vector` `buff=0` के साथ मूल बिंदु पर उत्पन्न होता है; इसे स्थानांतरित करने के लिए `.shift(...)` का उपयोग करें; `coordinate_label()` एक साधारण `Matrix` लौटाता है, इसलिए आप इसे स्वयं `.next_to(...)` से रखते हैं (उदाहरण यही करता है)।
> - **ध्यान दें**: `coordinate_label()` **अंत्य बिंदु के वर्तमान विश्व निर्देशांकों** का लेबल लगाता है और उन्हें गोल करता है क्योंकि `integer_labels=True` है — उदाहरण जानबूझकर सदिश को मूल बिंदु पर रखता है ताकि अंत्य बिंदु ठीक `(2,1)` हो; यदि आप लेबल लगाने से पहले `.shift(...)` करते हैं, तो जिसका लेबल लगेगा वह सरकाया गया निर्देशांक होगा (परीक्षण में इस पृष्ठ ने एक बार `shift([2.8,-2.6])` के बाद `(5, -2)` का लेबल लगा दिया था)।

---

इन्हें भी देखें: [Arrow tips](02b-Arrow-Tips.md) · [Angles and callout boxes](04-Angles-and-Callout-Boxes.md) · [VMobject styles](07-VMobject-Styles.md)