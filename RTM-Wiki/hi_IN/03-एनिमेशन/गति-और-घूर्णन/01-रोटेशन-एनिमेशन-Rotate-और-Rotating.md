# रोटेशन एनिमेशन: Rotate और Rotating

मैनुअल के "7.1 Rotation" में दो क्लास हैं: `Rotate` किसी ऑब्जेक्ट को `angle` से **एक ही बार में** घुमाता है (RTM-नेटिव संस्करण तब वास्तविक प्रति-फ़्रेम रोटेशन बेक करता है जब स्पष्ट pivot या गैर-z अक्ष दिया गया हो); `Rotating` एक सतत घूर्णन है जो "वास्तव में फ़्रेम-दर-फ़्रेम घूमता है"।

दोनों क्लास रेंडर-योग्य सत्यापित हैं (`Rotate`/`Rotating` RTM-नेटिव कार्यान्वयन से गुज़रते हैं), और तीनों उदाहरणों की अपनी क्लिप है।

## पैरामीटर

### Rotate

```python
Rotate(mobject, angle=PI, axis=OUT, about_point=None, about_edge=None, **kwargs)
```

`Rotate(Animation)` को इनहेरिट करता है (RTM-नेटिव कार्यान्वयन, `real_time_manim/animations/rotate.py`; **न** कि `Transform` का सबक्लास)। यह ऑब्जेक्ट को `angle` रेडियन से **एक ही बार में** घुमाता है (डिफ़ॉल्ट `PI`)।

RTM **प्रति-फ़्रेम बेकिंग** का उपयोग करता है — जब स्पष्ट `about_point`/`about_edge` (या गैर-z अक्ष) दिया जाता है, तो हर फ़्रेम बिंदु समुच्चय का वास्तविक रोटेशन / pivot के चारों ओर परिक्रमा लागू करता है, और अंतिम स्थिति CE से बिंदु-दर-बिंदु मेल खाती है; जब यह केवल ऑब्जेक्ट के स्वयं के केंद्र के चारों ओर z के समांतर अक्ष के साथ घूमता है, तो यह रेंडरर के स्केलर ड्रॉइंग चैनल (सबसे सस्ता) पर वापस चला जाता है।

जब `about_point` नहीं दिया जाता तो ऑब्जेक्ट का केंद्र उपयोग होता है; `about_edge` किसी बाउंडिंग-बॉक्स किनारे को घूर्णन केंद्र बनने देता है (जैसे `about_edge=UP`)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | जिस ऑब्जेक्ट को घुमाया जा रहा है |
| `angle` | `float` | `PI` | घूर्णन कोण (रेडियन)। **स्वीकार करता है** `PI`, `2*PI/3`, `90 * DEGREES` जैसे रेडियन मान |
| `axis` | `Vector3DLike` | `OUT` | घूर्णन अक्ष (2D में यह z अक्ष है)। पहले से जोड़ा गया है (2026-10-16 को पूर्ण, टेस्ट `tests/test_gap_transform_motion.py`): ±z के समांतर अक्ष के साथ यह स्केलर ड्रॉइंग चैनल का उपयोग करता है और अक्ष के चिह्न से कोण को पलटता है (`axis=IN` उल्टी दिशा में घुमाता है, जो पहले बिल्कुल कुछ नहीं करता था); अन्य अक्ष प्रति-फ़्रेम 3D रोड्रिग्स रोटेशन लेते हैं (2D दृश्य में यह परिप्रेक्ष्य संपीड़न के रूप में दिखता है, 3D दृश्य में पूर्ण घूर्णन के रूप में)। **उपयोग नोट**: `axis` मूल रूप से एक 3D पैरामीटर है, इसलिए 2D में इसे बदलने का आमतौर पर कोई दृश्य प्रभाव नहीं होता (z के समांतर यह दर्पण/उत्क्रमण के समतुल्य है) |
| `about_point` | `Point3DLike \| None` | `None` | घूर्णन केंद्र; `None` `mobject.get_center()` का उपयोग करता है; **स्वीकार करता है** एक निर्देशांक बिंदु |
| `about_edge` | `Vector3DLike \| None` | `None` | जब `about_point` `None` हो, तो एक बाउंडिंग-बॉक्स किनारा केंद्र की जगह ले सकता है (जैसे `UP`)। पहले से जोड़ा गया है (2026-10-16 को पूर्ण): प्राथमिकता `about_point` > `about_edge` (`get_critical_point(about_edge)` लेता है) > यदि दोनों नहीं दिए गए, तो डिफ़ॉल्ट स्वयं-केंद्र रखा जाता है |
| `**kwargs` | `Any` | — | `Animation` के सामान्य पैरामीटर (`run_time`, `rate_func`…). RTM-नेटिव `Rotate` `Transform` का सबक्लास नहीं है, इसलिए `path_arc`/`path_func` दो kwargs अभी भी `Rotate` पर निगल लिए जाते हैं — चाप पथ के लिए `Transform` से जाना आवश्यक है (देखें [Transform कोर](../रूपांतरण/01-ट्रांसफ़ॉर्म-कोर-A-को-B-में-बदलें.md)) |

> **रिटर्न**: `Animation` (इसे `play` को दें ताकि चले)।

#### उदाहरण: नारंगी स्थिर बिंदु के चारों ओर 120° घुमाएँ

नारंगी बिंदु घूर्णन केंद्र है; नीला वर्ग उसके चारों ओर 120° परिक्रमा करता है; `rate_func=smooth` शुरू और अंत में ईज़िंग करता है।

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("01-Rotate", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l1 = Text("Rotate(sq, angle=2*PI/3, about_point=PIVOT,", font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.5, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        pivot = Dot(point=ORIGIN + DOWN * 1.4, radius=0.09, color=ORANGE)   # घूर्णन केंद्र
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).move_to(pivot.get_center() + RIGHT * 2.6)   # नीला वर्ग
        win.play(FadeIn(sig), FadeIn(VGroup(pivot, sq)), run_time=0.9)   # लेबल और आकृतियों को फ़ेड इन करें
        win.play(Rotate(sq, angle=2 * PI / 3, about_point=pivot.get_center(),   # पैरामीटर "angle / about_point"
                        run_time=2.5, rate_func=smooth))                        # पैरामीटर "run_time / rate_func"
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: RTM-नेटिव `Rotate`, जब स्पष्ट `about_point` दिया जाता है, **हर फ़्रेम वास्तविक रोटेशन बेक करता है** — नीले वर्ग का हर बिंदु नारंगी बिंदु के चारों ओर 120° परिक्रमा करता है; केवल जब `about_point` नहीं दिया जाता, तब यह ऑब्जेक्ट के स्वयं के केंद्र के चारों ओर घूमने पर वापस चला जाता है।

120° का घुमाव 1.6 सेकंड लेता है, और `rate_func=smooth` शुरू और अंत में ईज़िंग करता है।

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotate.mp4" controls width="560"></video>

> नोट:
>
> - `Rotate` एक **इंटरपोलेटेड अंतिम स्थिति** तक घूमता है; लेकिन RTM-नेटिव संस्करण, जब स्पष्ट `about_point`/`about_edge` दिया जाता है (जैसा उदाहरण करता है), **प्रति फ़्रेम वास्तविक रोटेशन/परिक्रमा बेक करता है**, इसलिए अंतिम स्थिति CE से बिंदु-दर-बिंदु मेल खाती है। केवल जब यह अपने ही केंद्र के चारों ओर z के समांतर अक्ष के साथ घूमता है, तब यह रेंडरर के स्केलर चैनल का उपयोग करता है।
> - `axis`/`about_edge` RTM पक्ष पर पहले से जोड़े गए हैं (पैरामीटर तालिका में चिह्नित, टेस्ट `tests/test_gap_transform_motion.py`)। 2D में, `axis` का दृश्य प्रभाव केवल ±z के समांतर होने पर होता है (`axis=IN` उल्टी दिशा में घुमाता है); एक सतत घुमाव के लिए जो "वास्तव में हर फ़्रेम घूमता है", नीचे दो `Rotating` उदाहरण देखें।

### Rotating

```python
Rotating(mobject, angle=TAU, axis=None, about_point=None, about_edge=None,
         run_time=5, rate_func=linear, **kwargs)
```

`Rotating(Animation)` को इनहेरिट करता है (**न** कि `Rotate` का सबक्लास, और न ही `Transform` का), `real_time_manim/animations/rotating.py` से। यह एक **सतत रोटेशन** एनिमेशन है: हर फ़्रेम यह ऑब्जेक्ट को उसकी प्रारंभिक स्थिति में रीसेट करता है, फिर उसे `rate_func(alpha)*angle` से घुमाता है (स्पष्ट `about_point`/`about_edge` या गैर-z अक्ष के साथ यह प्रति फ़्रेम वास्तविक 3D / pivot-केंद्रित रोटेशन बेक करता है)।

इसलिए यह "वास्तव में घूमता है" और इंटरपोलेशन से विकृत नहीं होता। डिफ़ॉल्ट रूप से यह 5 सेकंड में स्थिर दर से पूरा चक्कर लगाता है, जो गियर्स, घड़ी की सुइयों और 3D ऑब्जेक्ट के लिए अच्छा है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | जिस ऑब्जेक्ट को घुमाया जा रहा है |
| `angle` | `float` | `TAU` | कुल घूर्णन कोण (रेडियन)। **स्वीकार करता है** `TAU`, `180 * DEGREES`, `PI`… |
| `axis` | `Vector3DLike \| None` | **`None`** | RTM-नेटिव सिग्नेचर का डिफ़ॉल्ट **`None`** है (अर्थ में `OUT` के समतुल्य: `_is_3d_axis()` `None` को गैर-3D अक्ष मानता है, और `interpolate` इसे `OUT` के रूप में संभालता है); **ManimCE सिग्नेचर का डिफ़ॉल्ट `OUT` लिखा है** — दोनों एक जैसा व्यवहार करते हैं, केवल डिफ़ॉल्ट की वर्तनी अलग है। **स्वीकार करता है** `OUT` (आगे) और `IN` (2D फ़्रेम में उल्टा घुमाव) |
| `about_point` | `Point3DLike \| None` | `None` | घूर्णन केंद्र; `None` ऑब्जेक्ट का केंद्र उपयोग करता है। स्पष्ट मान देने पर प्रति फ़्रेम वास्तविक परिक्रमा बेक होती है |
| `about_edge` | `Vector3DLike \| None` | `None` | जब `about_point` `None` हो, तो बाउंडिंग-बॉक्स किनारा pivot का काम करता है (जैसे `UP` = ऊपरी किनारा बतौर कब्जा) |
| `run_time` | `float` | `5` | कुल अवधि (सेकंड) |
| `rate_func` | `Callable` | `linear` | प्रगति फ़ंक्शन। **स्वीकार करता है** `linear` (स्थिर दर), `rush_into`, `smooth`… |
| `**kwargs` | `Any` | — | `Animation` के सामान्य पैरामीटर। `Transform` का सबक्लास नहीं है, इसलिए `path_arc`/`path_func` निगल लिए जाते हैं और कुछ नहीं करते |

> **रिटर्न**: `Animation` (इसे `play` को दें ताकि चले)।

#### उदाहरण: 2D फ़्रेम में axis=IN घुमाव की दिशा उलट देता है

एक सुनहरा तीर `Rotating` के साथ लगातार 180° घूमता है, और `axis=IN` 2D फ़्रेम में घुमाव की दिशा उलट देता है।

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingAxisDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("01-RotatingAxis", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l1 = Text("Rotating(arrow, angle=180*DEGREES, axis=IN,", font_size=30, color=GREY_B)
        l2 = Text("          run_time=2.3, rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        arrow = Arrow(ORIGIN, RIGHT * 2.0, buff=0, color=GOLD).shift(DOWN * 1.6)   # सुनहरा तीर
        win.play(FadeIn(sig, shift=DOWN), FadeIn(arrow), run_time=0.9)   # लेबल और तीर को फ़ेड इन करें
        win.play(Rotating(arrow, angle=180 * DEGREES, axis=IN,   # पैरामीटर "angle / axis=IN" (2D फ़्रेम में उल्टा घुमाव)
                          run_time=2.3, rate_func=linear))       # पैरामीटर "run_time / rate_func"
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `Rotating` हर फ़्रेम ऑब्जेक्ट को उसकी प्रारंभिक स्थिति में रीसेट करता है, फिर उसे `rate_func(alpha)*angle` से घुमाता है, इसलिए यह "वास्तव में घूमता है" और इंटरपोलेशन से विकृत नहीं होता; `linear` स्थिर दर है। समान `angle=180*DEGREES` के साथ, `axis` को डिफ़ॉल्ट `OUT` से `IN` करने पर 2D फ़्रेम में घुमाव की दिशा उलट जाती है।

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_axis.mp4" controls width="560"></video>

#### उदाहरण: about_edge ऊपरी किनारे को कब्जा बनाकर 90° पलटता है

एक टील त्रिभुज अपने ऊपरी किनारे को कब्जे की तरह 90° पलटता है।

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingEdgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("01-RotatingEdge", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l1 = Text("Rotating(tri, angle=90*DEGREES, about_edge=UP,", font_size=30, color=GREY_B)
        l2 = Text("           run_time=2.5, rate_func=rush_into)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        tri = Triangle(color=TEAL).scale(1.1).set_fill(TEAL, 0.5).shift(DOWN * 2.0)   # टील त्रिभुज
        win.play(FadeIn(sig, shift=DOWN), FadeIn(tri), run_time=0.9)   # लेबल और त्रिभुज को फ़ेड इन करें
        win.play(Rotating(tri, angle=90 * DEGREES, about_edge=UP,   # पैरामीटर "about_edge=UP" (ऊपरी किनारा बतौर कब्जा)
                          run_time=2.5, rate_func=rush_into))       # पैरामीटर "run_time / rate_func"
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `about_edge=UP`, जब `about_point` नहीं दिया गया हो, बाउंडिंग बॉक्स के ऊपरी किनारे को pivot के रूप में उपयोग करता है — त्रिभुज अपने ऊपरी किनारे पर टंगे कब्जे की तरह झूल जाता है; `rate_func=rush_into` पहले धीमा और बाद में तेज़ है, और अंत साफ़-सुथरे ढंग से करता है।

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_edge.mp4" controls width="560"></video>

प्रदर्शित नहीं: `Rotate` के `axis` / `about_edge` — पहले से जोड़े गए हैं (2026-10-16 को पूर्ण, टेस्ट `tests/test_gap_transform_motion.py` `axis=IN` उल्टे घुमाव, `about_edge` pivot प्राथमिकता और गैर-z 3D रोड्रिग्स पथ को कवर करता है), लेकिन इस पेज पर अभी कोई समर्पित क्लिप नहीं है। `Rotating` के समान-नाम वाले पैरामीटर ऊपर के दोनों उदाहरणों में प्रदर्शित हैं।

---

इन्हें भी देखें: [Along Path और Homotopy](02-पथ-के-अनुदिश-गति-और-होमोटॉपी-MoveAlongPath-Homotopy.md) · [Wait, Rate और Speed](../प्रतीक्षा-और-दर/01-प्रतीक्षा-rate-function-और-गति-Wait-ChangeSpeed-Animation.md) · [Scaling, Rotation और Stretching (Mobject विधियाँ)](../../02-Mobject/04-स्केलिंग-रोटेशन-और-स्ट्रेचिंग.md)
