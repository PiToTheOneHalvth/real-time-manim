# Fade परिवार: FadeIn / FadeOut

सबसे अधिक उपयोग होने वाले प्रवेश और विलोपन एनिमेशन: `FadeIn` "पूरी तरह पारदर्शी + (वैकल्पिक) ऑफ़सेट/स्केल" से सामान्य स्थिति तक फ़ेड इन होता है, `FadeOut` उल्टे क्रम में फ़ेड आउट होकर स्वयं को दृश्य से स्वतः हटा देता है; `shift` / `target_position` / `scale` मिलकर विस्थापन, स्केलिंग और अपारदर्शिता का संयुक्त प्रभाव बनाते हैं।

## पैरामीटर

### `FadeIn`

```python
FadeIn(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> स्रोत में, `FadeIn.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)` (RTM का अपना कार्यान्वयन, `real_time_manim/animations/fade_in.py`)। ऊपर की पंक्ति **वास्तव में प्रयोग करने योग्य मर्ज किया गया सिग्नेचर** है, दोनों संस्करणों में समान।

`FadeIn(Animation)` को इनहेरिट करता है। तीन वैकल्पिक पैरामीटर में से प्रत्येक एक काम संभालता है:

- `shift` दिशा तय करता है;
- `target_position` प्रारंभिक स्थिति तय करता है;
- `scale` प्रारंभिक आकार तय करता है।

RTM पक्ष पर `introducer` **निश्चित नहीं** है (डिफ़ॉल्ट `False`; स्पष्ट रूप से `True` पास करना प्रभावी होता है और हानिरहित है)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(आवश्यक) | एक या अधिक (1 से अधिक होने पर एक `Group` में लपेटे जाते हैं)। कम से कम एक पास करें: CE संस्करण `ValueError("At least one mobject must be passed.")` उठाता है, जबकि RTM का अपना संस्करण खाली `mobjects` पर त्रुटि नहीं देता और एनिमेट करने के लिए उसके पास कोई ऑब्जेक्ट ही नहीं होता |
| `shift` | `np.ndarray \| None` | `None` | फ़ेड इन के समय विस्थापन सदिश (`-shift` से प्रवेश करता है)। **स्वीकार करता है** `UP`/`DOWN`/`LEFT`/`RIGHT`/कोई भी सदिश; जब `None` हो और `target_position` न दिया गया हो तो यह `ORIGIN` होता है (केवल अपारदर्शिता में परिवर्तन) |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | फ़ेड इन की प्रारंभिक स्थिति। **स्वीकार करता है** निर्देशांक या एक mobject (उसका **केंद्र** लेता है और स्वतः `shift = target_position - mobject.get_center()` की गणना करता है) |
| `scale` | `float` | `1` | प्रारंभिक स्केल गुणक: `scale` गुना से मूल आकार तक स्केल होते हुए फ़ेड इन होता है। **स्वीकार करता है** कोई भी धनात्मक संख्या। 2026-10-16 से यह **लीफ़ VMobjects** (`Circle`/`Square`/`Dot`) पर भी प्रभावी होता है (पहले यह केवल सबमॉब्जेक्ट वाले कंटेनरों पर काम करता था और लीफ़ चुपचाप अनदेखे रह जाते थे) |
| `introducer` | `bool` | `False` | RTM पक्ष पर **निश्चित नहीं** है और पास किया जा सकता है (डिफ़ॉल्ट `False`) |
| rest | — | — | `Animation` के सामान्य पैरामीटर (`run_time=1.0`, `rate_func=smooth`, `lag_ratio=0`, `name`, `suspend_mobject_updating`, `reverse_rate_function`, `use_override`)। RTM का अपना `FadeIn` **`Transform` सबक्लास नहीं** है और इसमें `path_arc` / `path_func` पैरामीटर नहीं हैं (उन्हें पास करने पर वे `**kwargs` में निगल लिए जाते हैं और कोई प्रभाव नहीं होता) |

> **लौटाता है**: एक `FadeIn` इंस्टेंस।

#### उदाहरण: प्रवेश के तीन तरीके shift / scale / target_position

वर्ग `FadeIn(sq, shift=DOWN, scale=0.5, ...)` आधे आकार में नीचे से अपने स्थान पर वापस बढ़ता है, और वृत्त `FadeIn(ci, target_position=ORIGIN, ...)` चित्र के केंद्र से अंदर आता है।

यही पंक्ति `Animation` के सामान्य पैरामीटर `run_time` / `lag_ratio` / `name` आदि को भी एक-एक करके नाम देती है, और दोनों `FadeIn` को एक ही `win.play` में डालकर साथ समाप्त करती है।

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    smooth, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("01-FadeIn", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   #write the title
        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=24, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')",
                  font_size=24, color=GREY_B)
        l3 = Text("FadeIn(c, target_position=ORIGIN)", font_size=24, color=GREY_B)
        lab1 = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #two-line "FadeIn" signature label

        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # डेमो ऑब्जेक्ट "sq"
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # डेमो ऑब्जेक्ट "ci"
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        win.play(
            FadeIn(sq,                               # "*mobjects" में से एक
                   shift=DOWN,                       # पैरामीटर "shift": नीचे से प्रवेश करता है
                   scale=0.5,                        # पैरामीटर "scale": आधे आकार से पूर्ण आकार तक वापस बढ़ता है
                   run_time=1.8,                     # पैरामीटर "run_time"
                   lag_ratio=0.0,                    # पैरामीटर "lag_ratio"
                   name="FadeIn(Square)",            # पैरामीटर "name"
                   suspend_mobject_updating=True,    # पैरामीटर "suspend_mobject_updating"
                   reverse_rate_function=False,      # पैरामीटर "reverse_rate_function"
                   use_override=True),               # पैरामीटर "use_override"
            FadeIn(ci,                               # "*mobjects" में से दूसरा (एक और इंस्टेंस)
                   target_position=ORIGIN,           # पैरामीटर "target_position": केंद्र से अंदर आता है
                   run_time=1.8),                    # पैरामीटर "run_time"
            run_time=1.8, rate_func=smooth,          # play-स्तर का "rate_func"
        )
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: लेबल पहले पूरा कॉल प्रदर्शित करता है, फिर दोनों ऑब्जेक्ट अलग-अलग फ़ेड इन होते हैं।

- वर्ग नीचे से आधे आकार में अपने स्थान पर "वापस बढ़ता" है — `shift` दिशा देता है, `scale` प्रारंभिक आकार।
- वृत्त चित्र के केंद्र `ORIGIN` से अंदर आता है — `target_position` प्रारंभिक बिंदु देता है।

कोष्ठकों के भीतर, `run_time` / `lag_ratio` / `name` / `suspend_mobject_updating` / `reverse_rate_function` / `use_override` सभी `Animation` के सामान्य पैरामीटर हैं; पंक्ति-दर-पंक्ति व्याख्या के लिए [जीवनचक्र और सामान्य पैरामीटर](../सामान्य/01-एनिमेशन-जीवनचक्र-और-सामान्य-कंस्ट्रक्टर-पैरामीटर.md) देखें। फ़ेड इन समाप्त होने पर ऑब्जेक्ट दृश्य में अपरिवर्तित बने रहते हैं।

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadein.mp4" controls width="560"></video>

### `FadeOut`

```python
FadeOut(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> `FadeIn` की तरह ही: RTM का अपना `FadeOut.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)`, जिसमें तीन वैकल्पिक पैरामीटर पैरेंट क्लास `_Fade` द्वारा लिए जाते हैं। ऊपर की पंक्ति **वास्तव में प्रयोग करने योग्य मर्ज किया गया सिग्नेचर** है, दोनों संस्करणों में समान।

`FadeOut(Animation)` को इनहेरिट करता है। ऑब्जेक्ट **फ़ेड आउट** होकर गायब हो जाता है, और समाप्त होने पर दृश्य से स्वतः हटा दिया जाता है।

RTM के अपने संस्करण में `remover=True` एक **निश्चित मान** है: यह पहले `super.__init__` कॉल करता है और फिर `self.remover = True` को ओवरराइट कर देता है, इसलिए `remover=False` पास करना ओवरराइड हो जाता है।

`shift=UP*2` जैसा कुछ "दूर बह जाने" का प्रभाव बना सकता है, और `target_position=other` किसी ऑब्जेक्ट को दूसरे ऑब्जेक्ट की ओर फ़ेड करा सकता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(आवश्यक) | एक या अधिक (1 से अधिक होने पर एक `Group` में लपेटे जाते हैं)। कम से कम एक पास करें: CE संस्करण `ValueError` उठाता है, जबकि RTM का अपना संस्करण त्रुटि नहीं देता पर एनिमेट करने के लिए कोई ऑब्जेक्ट नहीं होता |
| `shift` | `np.ndarray \| None` | `None` | फ़ेड आउट के समय विस्थापन सदिश (उसी दिशा में बहकर बाहर जाता है)। **स्वीकार करता है** `FadeIn` जैसा ही; जब `None` हो और `target_position` न दिया गया हो तो यह `ORIGIN` होता है (उसी स्थान पर फ़ेड आउट) |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | फ़ेड आउट की अंतिम स्थिति। **स्वीकार करता है** निर्देशांक या एक mobject (केंद्र लेकर स्वतः `shift` की गणना करता है) |
| `scale` | `float` | `1` | अंतिम स्केल गुणक: फ़ेड आउट के दौरान `scale` गुना तक सिकुड़ता है। **स्वीकार करता है** कोई भी धनात्मक संख्या। 2026-10-16 से यह **लीफ़ VMobjects** पर भी प्रभावी होता है (`FadeIn` के समान) |
| rest | — | — | `FadeIn` के समान: `Animation` के सामान्य पैरामीटर (`introducer` का डिफ़ॉल्ट `False` है और इसे पास किया जा सकता है, `remover` **`True` पर निश्चित** है)। RTM के अपने संस्करण में एक अतिरिक्त आंतरिक विधि `_park_opacity(mob, value)` है (यह एनिमेशन की अपारदर्शिता को उस नोड पर पार्क करती है जिसे paint walk देखता है, इसलिए केवल detached wrappers वाले सबक्लासों को ही इसे ओवरराइड करना होता है), एक गैर-सार्वजनिक पैरामीटर |

> **लौटाता है**: एक `FadeOut` इंस्टेंस।

#### उदाहरण: shift बहाव / scale सिकुड़न / target_position फ़ेड अवे

पिछले खंड द्वारा छोड़े गए वर्ग और वृत्त को पहले स्थिर रूप से दृश्य में रखा जाता है, फिर दो `FadeOut` से प्रदर्शन किया जाता है:

- `FadeOut(sq, shift=UP, ...)` वर्ग को ऊपर की ओर बहा ले जाता है;
- `FadeOut(ci, scale=0.3, target_position=ORIGIN, ...)` वृत्त को केंद्र की ओर फ़ेड होते हुए 30% तक सिकोड़ देता है।

स्वैप लेबल को भी एक `FadeOut` के साथ नए लेबल से बदल दिया जाता है।

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    linear, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeOutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("01-FadeOut", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=30, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')   FadeIn(c, target_position=ORIGIN)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # पिछले खंड द्वारा छोड़ा गया सिग्नेचर लेबल
        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # फ़ेड आउट करने वाला ऑब्जेक्ट "sq"
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # फ़ेड आउट करने वाला ऑब्जेक्ट "ci"
        self.add(lab1, sq, ci)   # डेमो ऑब्जेक्ट पहले स्थिर रूप से दृश्य में डालें (इस उदाहरण का मुख्य कलाकार "FadeOut" है)
        l3 = Text("FadeOut(sq, shift=UP, run_time=1.7)   FadeOut(ci, scale=0.3, ...)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # स्वैप लेबल (lab1 वाले ही स्थान पर)
        win.play(FadeOut(lab1), FadeIn(l3, shift=DOWN), run_time=0.9)   # पुराना लेबल फ़ेड आउट होता है और नया उसी स्थान पर स्वैप होता है
        win.play(
            FadeOut(sq,                              # "*mobjects" में से एक
                    shift=UP,                        # पैरामीटर "shift": ऊपर की ओर बहकर बाहर जाता है
                    run_time=1.7,                    # पैरामीटर "run_time"
                    lag_ratio=0.0),                  # पैरामीटर "lag_ratio"
            FadeOut(ci,                              # "*mobjects" में से दूसरा
                    scale=0.3,                       # पैरामीटर "scale": फ़ेड आउट के दौरान 0.3 गुना तक सिकुड़ता है
                    target_position=ORIGIN,          # पैरामीटर "target_position": केंद्र की ओर फ़ेड होता है
                    run_time=1.7,                    # पैरामीटर "run_time"
                    name="FadeOut(Circle)"),         # पैरामीटर "name"
            run_time=1.7, rate_func=linear,          # play-स्तर का "rate_func"
        )
        win.play(FadeOut(l3), run_time=0.9)   # लेबल भी फ़ेड आउट होता है
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पिछले खंड का "परिणाम" `self.add` के साथ सीधे दृश्य में रखा जाता है (इस खंड का मुख्य कलाकार फ़ेड आउट है, इसलिए प्रवेश को फिर से अभिनय करने की आवश्यकता नहीं है), और शुरुआत में एक `FadeOut(lab1)` पुराने लेबल को नए से स्वैप कर देता है।

फिर वर्ग `shift=UP` के साथ ऊपर की ओर बहता है और वृत्त `scale=0.3` के साथ 30% तक सिकुड़ता हुआ `target_position=ORIGIN` की ओर केंद्र की ओर फ़ेड होता है।

`FadeOut` समाप्त होने पर ऑब्जेक्ट को दृश्य से स्वतः हटा देता है (`remover=True`), इसलिए अंत में लेबल के फ़ेड आउट होने के बाद चित्र साफ़-सुथरे ढंग से बंद हो जाता है।

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadeout.mp4" controls width="560"></video>

### मैनुअल-शैली का "पेज स्वैप": `AnimationGroup` एक-के-बदले-एक

मैनुअल का क्लासिक पेज-स्वैप तरीका: एक `AnimationGroup(FadeOut(old, shift=UP), FadeIn(new1, new2, shift=UP), lag_ratio=0.0)` पुराने ऑब्जेक्ट को ऊपर की ओर बाहर स्वैप करता है जबकि नए ऑब्जेक्ट उसी समय नीचे से अंदर स्वैप होते हैं (`AnimationGroup` के अपने पैरामीटर और अधिक उपयोग के लिए [AnimationGroup और लैग अनुपात](../संयोजन/01-AnimationGroup-और-lag-अनुपात-LaggedStart-LaggedStartMap.md) देखें)।

`real_time_manim` के टॉप स्तर से आयातित `AnimationGroup` RTM के अंतर्गत सामान्य रूप से काम करता है, और उदाहरण इसे ही उपयोग करता है। RTM का **अपना संस्करण** पहले इस संयोजन को "स्वैप आउट सामान्य रूप से होता था, पर स्वैप इन गायब था" बना देता था; इसे 2026-10-16 को ठीक किया गया और अब दोनों संस्करण काम करते हैं (नीचे दिया गया नोट देखें)।

#### उदाहरण: एक स्वैप आउट, एक स्वैप इन

पहले `Create` से एक लाल वर्ग बनाया जाता है, फिर एक `AnimationGroup(FadeOut(x, shift=UP), FadeIn(ya, yb, shift=UP), lag_ratio=0.0)` उसे "पीले वृत्त + हरे त्रिभुज" से स्वैप कर देता है।

```python
from real_time_manim import Scene, Square, Circle, Triangle, Text, \
    RED, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, \
    AnimationGroup, Create, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class SwapGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("01-AnimationGroup swap", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l4 = Text("AnimationGroup(FadeOut(x, shift=UP), FadeIn(y1, y2, shift=UP))",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # संयोजन का सिग्नेचर लेबल
        x = (Square(side_length=1.2, color=RED).set_fill(RED, 0.6)
             .next_to(l4, DOWN, buff=0.7).shift(LEFT * 2.0))   # स्वैप आउट होने वाला लाल वर्ग "x"
        ya = Circle(radius=0.5, color=YELLOW).move_to(x)   # स्वैप-इन ऑब्जेक्ट एक: "x" की मूल स्थिति पर रखा गया
        yb = (Triangle(color=GREEN).scale(0.9)
              .next_to(l4, DOWN, buff=0.7).shift(RIGHT * 2.0))   # स्वैप-इन ऑब्जेक्ट दो
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        win.play(Create(x), run_time=1.3)   # पहले स्वैप आउट होने वाला वर्ग बनाएँ
        win.play(
            AnimationGroup(
                FadeOut(x, shift=UP),                # स्वैप आउट: ऊपर की ओर बहकर बाहर जाता है
                FadeIn(ya, yb, shift=UP),            # स्वैप इन: नए ऑब्जेक्ट नीचे से फ़ेड इन होते हैं
                lag_ratio=0.0,                       # पैरामीटर "lag_ratio": साथ-साथ उठना और गिरना
            ),
            run_time=2.0,
        )
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `AnimationGroup` "स्वैप आउट" और "स्वैप इन" को एक ही `win.play` में डालता है, और `lag_ratio=0.0` दोनों हिस्सों को साथ-साथ उठने-गिरने देता है — वीडियो में, जैसे ही लाल वर्ग ऊपर की ओर बहकर दूर जाता है, पीला वृत्त और हरा त्रिभुज "x" की मूल स्थिति पर नीचे से फ़ेड इन होते हैं, जो देखने में ऐसा लगता है जैसे एक पुराना कार्ड नए कार्डों से बदल दिया गया हो।

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-swap.mp4" controls width="560"></video>

> नोट:
>
> - `FadeIn`/`FadeOut` के `introducer`/`remover` **CE संस्करण में** कंस्ट्रक्टर के निश्चित मान हैं, इसलिए उन्हें स्पष्ट रूप से पास न करें (यह `TypeError` देता है); RTM का अपना संस्करण `FadeIn(introducer=...)` स्वीकार करता है।
> - `FadeTransform` / `FadeTransformPieces` "transforms" अध्याय के अंतर्गत आते हैं और इस पृष्ठ पर नहीं हैं।

प्रदर्शित नहीं किया जा सकता:

- `introducer`: RTM का अपना `FadeIn` इसे **निश्चित नहीं** करता और इसे पास किया जा सकता है (डिफ़ॉल्ट `False`); केवल CE संस्करण इसे `True` पर निश्चित करता है और पास करने पर `TypeError` देता है; दोनों संस्करणों में कोई चित्र-अंतर नहीं है। `FadeOut` का `remover` दोनों ओर `True` पर निश्चित है, कोई अंतर नहीं।
- `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` / `replace_mobject_with_target_in_scene`: RTM के अपने `FadeIn`/`FadeOut` `Transform` सबक्लास नहीं हैं और इनमें ये पैरामीटर नहीं हैं (पास करने पर वे निगल लिए जाते हैं और शुद्ध फ़ेड इन/आउट में दिखाई नहीं देते)।
- खाली `*mobjects`: CE संस्करण `ValueError` उठाता है, RTM का अपना संस्करण त्रुटि नहीं देता, और किसी में भी दृश्य चित्र नहीं होता।

---

इन्हें भी देखें: [जीवनचक्र और सामान्य पैरामीटर](../सामान्य/01-एनिमेशन-जीवनचक्र-और-सामान्य-कंस्ट्रक्टर-पैरामीटर.md) · [Create और ड्रॉइंग परिवार](../निर्माण-और-निष्कासन/01-Create-और-ड्राइंग-परिवार-Create-Write-DrawBorderThenFill-ShowPartial.md) · [रिवर्स रिमूवल](../निर्माण-और-निष्कासन/02-रिवर्स-रिमूवल-Uncreate-Unwrite-Add.md)
