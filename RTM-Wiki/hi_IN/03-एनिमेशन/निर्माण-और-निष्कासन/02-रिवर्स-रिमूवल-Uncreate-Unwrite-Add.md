# रिवर्स रिमूवल: Uncreate / Unwrite / Add

यह अनुभाग "रिवर्स रिमूवल" के अंतर्गत आने वाली कक्षाओं को कवर करता है:

- `Uncreate`: उल्टी दिशा में चलाया गया `Create`।
- `Unwrite`: हाथ से टेक्स्ट मिटाने का अनुकरण करता है।
- `Add`: "दृश्य में रखने" का एनिमेटेड संस्करण — यह कुछ भी मिटाता नहीं, पर ऊपर के दोनों की तरह एनिमेशन के माध्यम से वस्तुओं के दृश्य में आने-जाने को नियंत्रित करता है, और इसे टाइमलाइन पर क्रमबद्ध किया जा सकता है।

## पैरामीटर

### `Uncreate`

```python
Uncreate(mobject, run_time=1.0, lag_ratio=1.0, remover=True,
         rate_func=None, reverse_rate_function=True, **kwargs)
```

`Uncreate(Create)` को इनहेरिट करता है। यह उल्टी दिशा में चलाया गया `Create` है: यह पहले से खींची गई वस्तु को **पथ के साथ उल्टी दिशा में मिटाता है**, और डिफ़ॉल्ट रूप से समाप्त होने पर वस्तु को दृश्य से हटा देता है। `FadeOut` से अंतर: यह एक "रिवर्स रीड्रॉ" है जो स्ट्रोक पथ को उजागर करता है, जबकि `FadeOut` पूरी वस्तु की अपारदर्शिता को फ़ेड आउट करता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(required) | मिटाने के लिए सदिश वस्तु |
| `reverse_rate_function` | `bool` | `True` | उल्टी दिशा में चलाएँ। 2026-10-16 से यह डिफ़ॉल्ट रूप से CE के `smooth(1-t)` वक्र का उपयोग करता है (इस पैरामीटर को स्पष्ट रूप से पास किया जा सकता है); यह अब रैखिक रिवर्स नहीं है |
| `remover` | `bool` | `True` | समाप्त होने पर दृश्य से हटा दें; इसे `False` करना **अनुशंसित नहीं** है (मिटाने के बाद दृश्य में बने रहना आमतौर पर वांछित नहीं होता) |
| `introducer` | `bool` | `False` | RTM संस्करण इसे **स्वीकार करता है** (यह `Animation` के डिफ़ॉल्ट `False` से होकर जाता है; `True` स्पष्ट रूप से पास करने पर प्रभावी होता है) |
| `run_time` / `lag_ratio` | `float` | `1.0` / `1.0` | `Create` के समान डिफ़ॉल्ट |
| rest | — | — | `Create`/`Animation` के सामान्य पैरामीटर (`rate_func=smooth`, आदि) |

> **रिटर्न करता है**: एक `Uncreate` इंस्टेंस।

#### उदाहरण: पहले खींचें, फिर पथ के साथ उल्टी दिशा में मिटाएँ

पहले `Create` एक नीला वर्ग खींचता है, फिर पाँच `Uncreate` पैरामीटर एक-एक करके नामित किए जाते हैं ताकि उसे उल्टा चलाकर मिटाया जा सके, और समाप्त होने पर उसे दृश्य से हटा दिया जाए।

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UncreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("02-Uncreate", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l1 = Text("Uncreate(mobject, reverse_rate_function=True, remover=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         lag_ratio=1.0, run_time=2.0, rate_func=smooth)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # दो पंक्तियों वाला "Uncreate" सिग्नेचर लेबल
        sq = Square(side_length=1.6, color=BLUE).next_to(lab1, DOWN, buff=0.6)   # नीला वर्ग जिसे पहले खींचना और बाद में मिटाना है
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        win.play(Create(sq, run_time=1.7), run_time=1.7)   # पहले वर्ग खींचें
        win.play(
            Uncreate(sq,                            # पैरामीटर "mobject"
                     reverse_rate_function=True,    # पैरामीटर "reverse_rate_function": उल्टी दिशा में चलाएँ
                     remover=True,                  # पैरामीटर "remover": मिटने के बाद दृश्य से हटा दिया जाता है
                     lag_ratio=1.0,                 # पैरामीटर "lag_ratio"
                     run_time=2.0,                  # पैरामीटर "run_time"
                     rate_func=smooth),             # पैरामीटर "rate_func"
            run_time=2.0,
        )
        win.play(Wait(1.6))   # 1.6 सेकंड रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पहले `Create(sq, run_time=1.0)` नीला वर्ग पूरी तरह खींचता है, फिर `Uncreate(sq, reverse_rate_function=True, remover=True, lag_ratio=1.0, run_time=1.2, rate_func=smooth)` उसी पथ के साथ उल्टी दिशा में मिटाता है — स्क्रीन पर यह "स्ट्रोक-दर-स्ट्रोक गायब" होता है, और मिटने के बाद पूरा वर्ग दृश्य से चला जाता है। उल्टा प्लेबैक `reverse_rate_function=True` से आता है (यह डिफ़ॉल्ट है; यहाँ इसे एक-एक करके इसलिए नामित किया गया है ताकि बात स्पष्ट हो जाए)।

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-uncreate.mp4" controls width="560"></video>

### `Unwrite`

```python
Unwrite(mobject, rate_func=linear, reverse=True, run_time=1.0, **kwargs)
```

`Unwrite(Write) ← DrawBorderThenFill(Animation)` को इनहेरिट करता है। यह हाथ से टेक्स्ट/आकृतियाँ मिटाने का अनुकरण करता है: चित्र **पूर्ण → गायब** होता जाता है (`_apply_two_phase` हाथ से `rate_func(1 - sub_alpha)` की गणना करता है)।

`reverse` केवल यह तय करता है कि **किस सिरे से मिटाना है** — `True` (डिफ़ॉल्ट) पहले अंतिम सबऑब्जेक्ट मिटाता है, `False` पहले सबऑब्जेक्ट से शुरू करता है। `run_time` **स्पष्ट रूप से `1.0` पर डिफ़ॉल्ट है** (RTM संस्करण `Write` का "लंबाई से चुनें" नहीं लेता), और `lag_ratio` अभी भी पास न किए जाने पर स्वचालित रूप से `min(4/length, 0.2)` चुना जाता है।

इनहेरिट किया गया `DrawBorderThenFill.interpolate` **`reverse_rate_function` पढ़ता है** (यह पहले `alpha` को पलटता है, फिर उसे ऊपर की रिवर्स गणना को सौंप देता है), इसलिए `True` पास करने पर चित्र एक बार और पलट जाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(required) | मिटाने के लिए वस्तु |
| `rate_func` | `Callable` | `linear` | **इसे बदलना अनुशंसित नहीं**: स्थिर गति से मिटाना "हाथ से मिटाने" के भाव से सबसे अच्छी तरह मेल खाता है |
| `reverse` | `bool` | `True` | `True`: अंतिम सबऑब्जेक्ट से मिटाएँ; `False`: पहले से। RTM संस्करण में `reverse` **अब `remover` को साथ नहीं खींचता** (`remover` अगली पंक्ति में है) |
| `run_time` | `float` | `1.0` | कोई भी धनात्मक संख्या **स्वीकार करता है**। RTM संस्करण **डिफ़ॉल्ट को `1.0` पर हार्ड-कोड करता है** और लंबाई से नहीं चुनता |
| `lag_ratio` | `float \| None` | `None` (→ स्वचालित) | `0`~`1` **स्वीकार करता है**; पास न किए जाने पर यह `min(4/max(1,length), 0.2)` होता है |
| `remover` | `bool` | `False` | RTM संस्करण में यह डिफ़ॉल्ट रूप से **हमेशा `False`** होता है और **अब `reverse` से जुड़ा नहीं है**। RTM पक्ष पर स्ट्रोक/सबऑब्जेक्ट प्रगति 0 पर सेट की जाती है ताकि यह अदृश्य हो जाए, लेकिन `Unwrite` का अपना `clean_up_from_scene` नहीं है (बेस क्लास `pass` है), इसलिए **समाप्त होने पर यह दृश्य से अलग नहीं होता** — `remover=True` स्पष्ट रूप से पास करने पर भी इसे अलग नहीं किया जा सकता, केवल एट्रिब्यूट मान बदलता है |
| `reverse_rate_function` | `bool` | `False` | **काम करता** पाया गया (इनहेरिट किया गया `DrawBorderThenFill.interpolate` पहले इसके द्वारा `alpha` को पलटता है और फिर उसे रिवर्स गणना को सौंपता है): डिफ़ॉल्ट `False` = पूर्ण से गायब तक मिटाना; `True` पास करने पर एक बार और पलट जाता है ताकि चित्र वापस "कुछ नहीं से पूर्ण" की ओर जाए। RTM संस्करण का डिफ़ॉल्ट `False`, ManimCE संस्करण का `True` (दोनों डिफ़ॉल्ट विपरीत हैं); इस पेज पर तैयार `unwrite` **टॉप लेवल पर इम्पोर्ट किए गए CE संस्करण** का उपयोग करता है (ऊपर "इम्पोर्ट" नोट देखें), इसलिए यह फ़्रेम-दर-फ़्रेम CE के साथ संरेखित होता है और इसका यह अर्थ नहीं कि RTM संस्करण के मध्यवर्ती फ़्रेम भी फ़्रेम-दर-फ़्रेम मेल खाते हैं |
| rest | — | — | `Write`/`DrawBorderThenFill`/`Animation` के सामान्य पैरामीटर |

> **रिटर्न करता है**: एक `Unwrite` इंस्टेंस।

#### उदाहरण: स्थिर गति से रैखिक रूप से हाथ से मिटाना, reverse=False से शुरुआत से मिटाना

पहले "Goodbye Manim" लिखें, फिर गैर-डिफ़ॉल्ट `reverse=False` का उपयोग करके पहले अक्षर से हाथ से मिटाएँ, जिसमें `run_time`/`lag_ratio` स्वचालित मानों को स्पष्ट रूप से ओवरराइड करते हैं।

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UnwriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("02-Unwrite", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l3 = Text("Unwrite(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.3, lag_ratio=0.2)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # दो पंक्तियों वाला "Unwrite" सिग्नेचर लेबल
        txt = Text("Goodbye Manim", font_size=44, color=GREEN).next_to(lab2, DOWN, buff=0.6)   # वह टेक्स्ट जिसे पहले लिखना और बाद में मिटाना है
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        win.play(Write(txt, rate_func=linear, run_time=1.7), run_time=1.7)   # पहले टेक्स्ट लिखें
        win.play(
            Unwrite(txt,                            # पैरामीटर "vmobject"
                    rate_func=linear,               # पैरामीटर "rate_func": स्थिर गति से हाथ से मिटाना
                    reverse=False,                  # पैरामीटर "reverse": गैर-डिफ़ॉल्ट, शुरुआत से मिटाएँ
                    run_time=2.3,                   # पैरामीटर "run_time"
                    lag_ratio=0.2),                 # पैरामीटर "lag_ratio"
            run_time=2.3,
        )
        win.play(Wait(1.6))   # 1.6 सेकंड रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पहले `Write(txt, rate_func=linear, run_time=1.0)` "Goodbye Manim" लिखता है, फिर `Unwrite(txt, rate_func=linear, reverse=False, run_time=1.4, lag_ratio=0.2)` हाथ से मिटाता है; `reverse=False` गैर-डिफ़ॉल्ट दिशा है — **पहले** सबऑब्जेक्ट से मिटाएँ (डिफ़ॉल्ट `True` अंतिम से मिटाता है)। RTM संस्करण समाप्त होने पर इसे दृश्य से स्वचालित रूप से **नहीं** हटाता (`remover` हमेशा `False` होता है, यह केवल प्रगति को 0 पर सेट करता है), इसलिए मिटने के बाद भी टेक्स्ट स्क्रीन पर बना रहता है।

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-unwrite.mp4" controls width="560"></video>

> नोट: `Unwrite` की रिवर्स गणना क्लास के अंदर हाथ से `rate_func(1-alpha)` के रूप में की जाती है। हालाँकि `reverse_rate_function` स्वयं `Unwrite` का पैरामीटर नहीं है, इनहेरिटेंस श्रृंखला इसे पढ़ती है: डिफ़ॉल्ट `False` पूर्ण से गायब तक मिटाता है, और `True` पास करने पर एक बार और पलट जाता है (पैरामीटर तालिका देखें)। RTM संस्करण में `run_time` **डिफ़ॉल्ट रूप से हार्ड-कोडेड `1.0`** है और लंबाई से नहीं चुना जाता; `lag_ratio` पास न किए जाने पर अभी भी स्वचालित है।
>
> इस पेज के डेमो में `Uncreate` / `Unwrite` / `Create` / `Write` **`real_time_manim` के टॉप लेवल** से इम्पोर्ट किए गए हैं; **RTM संस्करण को `from real_time_manim.vulkan_bind import` का उपयोग करना चाहिए**, और दोनों संस्करणों के कई डिफ़ॉल्ट विपरीत हैं। उदाहरण स्पष्ट रूप से `run_time=1.4, lag_ratio=0.2` और `reverse=False` पास करता है, इसलिए चित्र की दिशा समान रहती है।

### `Add`

```python
Add(*mobjects, run_time=0.0, **kwargs)
```

`Add(Animation)` को इनहेरिट करता है। यह एक या अधिक mobject को **तुरंत दृश्य में रखने** का एनिमेटेड संस्करण है, जो `Scene.add` के समतुल्य है, लेकिन चूँकि यह एक एनिमेशन है इसे `Succession`/`AnimationGroup` द्वारा संयोजित किया जा सकता है और टाइमलाइन पर क्रमबद्ध किया जा सकता है। कई mobject एक `Group` में संयोजित हो जाते हैं; डिफ़ॉल्ट `run_time=0.0` का अर्थ है "प्रविष्टि ही पूर्णता है", और `run_time>0` इसे "रखने के बाद इतनी देर रुकें" में बदल देता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(required) | एक या अधिक; 1 से अधिक को आंतरिक रूप से एक `Group` में लपेट दिया जाता है |
| `run_time` | `float` | `0.0` | जोड़े जाने के बाद कितनी देर रुकना है (प्रविष्टि स्वयं तात्कालिक है)। `0` या कोई भी धनात्मक संख्या **स्वीकार करता है** |
| `introducer` | `bool` | `False` | RTM के अपने `Add` में यह पैरामीटर **तय नहीं है** (यह `Animation` के डिफ़ॉल्ट `False` से होकर जाता है; `True` स्पष्ट रूप से पास करने पर प्रभावी होता है) |
| rest | — | — | `Animation` के सामान्य पैरामीटर |

> **रिटर्न करता है**: एक `Add` इंस्टेंस।

#### उदाहरण: Succession टाइमलाइन पर क्रमबद्ध Add, तात्कालिक जोड़ना बनाम आधे सेकंड का होल्ड

पीले बॉक्स में तीन बिंदु दो बैचों में दृश्य में प्रवेश करते हैं: हरा बिंदु `run_time=0.0` के साथ तुरंत जोड़ा जाता है, और 0.4 सेकंड बाद लाल और नीले बिंदुओं को एक `Group` में लपेटकर साथ में जोड़ा जाता है और आधे सेकंड तक होल्ड किया जाता है — सब एक ही `Succession` टाइमलाइन पर क्रमबद्ध।

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("02-Add", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l5 = Text("Add(*mobjects, run_time=0.0 instant / 0.5 hold) in Succession",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        rect = (Rectangle(width=3.4, height=1.4, color=YELLOW)
                .next_to(l5, DOWN, buff=0.6))   # बिंदुओं को रखने वाला पीला बॉक्स
        dot_a = Circle(radius=0.16, color=GREEN).move_to(rect.get_left() + RIGHT * 0.7)   # पहला बिंदु जिसे जोड़ा जाना है
        dot_b = Circle(radius=0.16, color=RED).move_to(rect.get_center() + RIGHT * 0.7)   # दूसरा बिंदु जिसे जोड़ा जाना है
        dot_c = Circle(radius=0.16, color=BLUE).move_to(rect.get_right() + LEFT * 0.7)   # "dot_b" के साथ उसी समूह में जोड़ा जाता है
        win.play(FadeIn(l5, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        win.play(Create(rect, run_time=1.5), run_time=1.5)   # पीला बॉक्स खींचें
        win.play(
            Succession(
                Add(dot_a, run_time=0.0),           # पैरामीटर "run_time=0.0": तुरंत जोड़ा जाता है
                Wait(0.9),                          # 0.9 सेकंड का अंतराल
                Add(dot_b, dot_c, run_time=1.0),    # 1.7 से अधिक को Group में लपेटा जाता है; run_time=0.5 आधे सेकंड तक होल्ड करता है
            ),
        )
        win.play(Wait(1.6))   # 1.6 सेकंड रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पीला बॉक्स खींचे जाने के बाद, एक `Succession` तीन चरणों को क्रम में रखता है — `Add(dot_a, run_time=0.0)` हरे बिंदु को तुरंत दृश्य में लाता है (प्रविष्टि ही पूर्णता है), `Wait(0.4)` 0.4 सेकंड प्रतीक्षा करता है, और `Add(dot_b, dot_c, run_time=0.5)` लाल और नीले बिंदुओं को एक `Group` में लपेटकर साथ में जोड़ता है और आधे सेकंड तक होल्ड करता है। तीनों बिंदु केवल तभी प्रकट होते हैं जब उनका अपना स्लॉट आता है, जो `run_time=0` (तात्कालिक) और `run_time>0` (जोड़ने के बाद होल्ड) का सुंदर विरोधाभास दर्शाता है।

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-add.mp4" controls width="560"></video>

> नोट: दो या अधिक mobject को `Add` एक `Group` में लपेटकर एक ही एनिमेशन के रूप में चलाता है (उदाहरण में, `dot_b` और `dot_c`)।
>
> इस पेज का डेमो `Add` / `Succession` को `real_time_manim.vulkan_bind` से इम्पोर्ट करने की शैली रखता है। पहले वाली इंटरऑप समस्या — "RTM `Wait` को रखे हुए manim `Succession` ने `TypeError` उठाया, और manim `Add` दृश्य में पंजीकृत नहीं हुआ" — **ठीक कर दी गई है** (`window/patches.py`: कंपोज़िशन/सीन मॉड्यूल में `prepare_animation` रीबाइंडिंग + `_RtmAnimationAdapter` सिमेंटिक्स ब्रिजिंग + manim `Add` पहचान, परीक्षण `tests/test_gap_interop.py`), और अब दोनों को `manim` से इम्पोर्ट करना भी काम करता है। `win.play(Add(x))` को सीधे चलाना `self.add(x)` के समतुल्य है, लेकिन यह `run_time` ले सकता है।

---

इन्हें भी देखें: [Create और ड्राइंग परिवार](01-Create-और-ड्राइंग-परिवार-Create-Write-DrawBorderThenFill-ShowPartial.md) · [सबसेट्स को प्रकट करना](03-सबमobject-को-एक-एक-करके-प्रकट-करना-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md) · [Fade परिवार](../फ़ेड/01-Fade-परिवार-FadeIn-FadeOut.md)
