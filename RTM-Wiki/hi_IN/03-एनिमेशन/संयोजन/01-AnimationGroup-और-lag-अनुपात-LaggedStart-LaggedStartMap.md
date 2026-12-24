# AnimationGroup और lag अनुपात: LaggedStart / LaggedStartMap

हैंडबुक के "8. Composing animations" का पहला भाग: वह मूल composition टूल जो कई animations को एक के रूप में चलाता है, साथ ही उसके दो streaming staggered variants।

`AnimationGroup` RTM के अपने implementation का उपयोग करता है। `LaggedStart` / `LaggedStartMap` RTM की अपनी export सूची में नहीं हैं; ये manim के native classes का उपयोग करते हैं जिन्हें RTM की timeline के माध्यम से render किया जाता है, और streaming stagger तथा batch animation दोनों के प्रभाव मापे जाने पर समान थे।

## पैरामीटर

### AnimationGroup

```python
AnimationGroup(*animations, group=None, run_time=None, rate_func=linear, lag_ratio=0, **kwargs)
```

`AnimationGroup(Animation)` को inherit करता है, स्रोत `animation/composition.py`। यह कई animations को **एक ही animation के रूप में** चलाता है: `run_time=None` होने पर कुल अवधि स्वतः उस timeline का अधिकतम end time बन जाती है जो `lag_ratio` द्वारा निर्धारित होती है; यदि `run_time` दिया गया हो, तो पूरी चीज़ उस अवधि तक खींची/दबाई जाती है। `lag_ratio` यह तय करता है कि **पिछली animation के किस अंश पर अगली शुरू होती है** (`start[i+1] = start[i] + run_time[i] * lag_ratio`)।

children कोई भी animation या कोई `.animate` builder हो सकते हैं, और `AnimationGroup`s को **nest** किया जा सकता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | child animations (lists/generators स्वतः flatten हो जाते हैं; प्रत्येक `prepare_animation` से गुज़रता है)। **क्या पास किया जा सकता है**: कोई भी animation और कोई `.animate` builder |
| `group` | `Group \| None` | `None` | पूरे group के लिए container मैन्युअली निर्दिष्ट करें; डिफ़ॉल्ट रूप से सभी non-introducer child animations के mobjects एक `Group` में एकत्र किए जाते हैं। CE semantics के साथ स्वीकार किया जाता है (container mobjects समूह में एकत्र होते हैं और `get_all_mobjects()` द्वारा लौटाए जाते हैं) |
| `run_time` | `float \| None` | `None` | कुल अवधि; `None` = child timeline से स्वतः गणना की जाती है। constructor में पास करना अब समर्थित है: जब यह non-`None` हो, तो child timeline को CE semantics के साथ पूर्ण रूप से खींचा/दबाया जाता है; attribute assignment `ag.run_time = 1.8` अभी भी काम करता है (उदाहरण इसे उपयोग करता है) |
| `rate_func` | `Callable` | `linear` | **group-स्तरीय** rate function (पूरी timeline पर लागू; child animations के अपने `rate_func` अभी भी रहते हैं)। **क्या पास किया जा सकता है**: `linear`, `smooth`, … |
| `lag_ratio` | `float` | `0` | `0` सभी साथ में शुरू; `0.5` अगली तब शुरू जब पिछली आधी हो जाए; `1` पूरी तरह क्रमिक रूप से |
| `**kwargs` | `Any` | — | सामान्य `Animation` पैरामीटर (`name`, `remover`, `introducer`, `suspend_mobject_updating`, …); `synchronize_with_wall_clock` असमर्थित है और **स्पष्ट रूप से अस्वीकृत**: `True` देने पर `ValueError` उठता है |

> **लौटाता है**: एक `Animation` (इसे `play` को सौंपें)।

Composition युक्तियाँ (वही हैंडबुक अनुभाग):

- `play` स्तर पर `run_time=1.5` पास करने से कई animations एकसमान रूप से flatten हो जाती हैं;
- `lag_ratio=0.3` से "बारी-बारी से शुरू होने" का प्रभाव मिलता है;
- nest करते समय, बाहरी स्तर बड़ी लय बनाता है और भीतरी स्तर छोटी गतियाँ;
- बाहरी `lag_ratio=1` का अर्थ है "पिछला group पूरी तरह समाप्त होने के बाद ही अगला चलेगा"।

#### उदाहरण: तीन .animate builders बारी-बारी से शुरू, पूरा अक्ष 1.8 सेकंड तक खींचा गया

एक लाल वर्ग, एक नीला वृत्त और एक हरा त्रिभुज — प्रत्येक को एक `.animate.shift` मिलता है और उन्हें एक `AnimationGroup` में पैक किया जाता है; `lag_ratio=0.5` तीनों क्रियाओं को बारी-बारी से शुरू करता है; attribute assignment `ag.run_time = 1.8` पूरी timeline को 1.8 सेकंड तक खींच देता है।

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class AnimationGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("01-AnimationGroup", font_size=34, color=YELLOW).to_edge(UP)   #पेज शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखकर दिखाएँ

        l1 = Text("AnimationGroup(sq.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("              ci.animate.shift(DOWN), tr.animate.shift(UP),", font_size=28, color=GREY_B)
        l3 = Text("              lag_ratio=0.5, rate_func=linear);  ag.run_time = 1.8", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #signature लेबल
        sq = Square(side_length=1.2, color=RED).set_fill(RED, 0.5).shift(LEFT * 3.4 + DOWN * 1.6)   #लाल वर्ग
        ci = Circle(radius=0.65, color=BLUE).set_fill(BLUE, 0.5).shift(DOWN * 1.6)   #नीला वृत्त
        tr = Triangle(color=GREEN).scale(0.8).set_fill(GREEN, 0.5).shift(RIGHT * 3.4 + DOWN * 1.6)   #हरा त्रिभुज
        win.play(FadeIn(sig), FadeIn(VGroup(sq, ci, tr)), run_time=0.9)   #लेबल और आकृतियाँ फ़ेड इन होती हैं
        ag = AnimationGroup(                                      #पैरामीटर "*animations" (3 .animate builders)
            sq.animate.shift(UP * 1.4),
            ci.animate.shift(DOWN * 1.4),
            tr.animate.shift(UP * 1.4),
            lag_ratio=0.5,                                        #पैरामीटर "lag_ratio" (लाल → नीला → हरा बारी-बारी से शुरू)
            rate_func=linear,                                     #पैरामीटर "rate_func" (group-स्तरीय)
        )
        ag.run_time = 1.8                                         #पैरामीटर "run_time" (attribute assignment पूरे अक्ष को 2.9s तक खींचता है)
        win.play(ag)   #तीनों क्रियाएँ बारी-बारी से शुरू होती हैं
        win.play(Wait(1.6))   #परिणाम देखने के लिए रुकें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: लाल वर्ग पहले चलता है, नीला वृत्त तभी शुरू होता है जब लाल वर्ग आधा हो चुका हो, और हरा त्रिभुज एक और दौर प्रतीक्षा करता है — `lag_ratio=0.5` का अर्थ है "अगली तब शुरू जब पिछली 50% हो जाए"।

तीनों क्रियाओं को एक ही `play` में एकत्र करने के बाद, attribute assignment `ag.run_time = 1.8` पूरी timeline को 1.8 सेकंड तक खींच देता है।

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-animationgroup.mp4" controls width="560"></video>

> नोट: `lag_ratio` का अर्थ है "**पिछली animation के किस अंश पर** अगली शुरू होती है", सेकंड में कोई अंतराल नहीं।
>
> - `0.5` = आधा हो चुकने पर
> - `1` = पूरी तरह क्रमिक रूप से
> - `0` = सभी साथ में
>
> constructor में `run_time` पास करना और attribute assignment `ag.run_time = 1.8` — दोनों काम करते हैं।

### LaggedStart

```python
LaggedStart(*animations, lag_ratio=0.05, **kwargs)
```

`LaggedStart(AnimationGroup)` को inherit करता है, स्रोत `animation/composition.py`। यह `AnimationGroup` का सुविधाजनक संस्करण है: `lag_ratio` का डिफ़ॉल्ट **0.05** है, अर्थात् "पिछली 5% चल चुकने के बाद अगली शुरू होती है", जिसका उपयोग **streaming stagger** बनाने के लिए होता है। semantics बिल्कुल `AnimationGroup` जैसे ही हैं; केवल डिफ़ॉल्ट simultaneous के बजाय staggered है।

उदाहरण manim के अपने `LaggedStart` का उपयोग करता है जिसे RTM की timeline के माध्यम से render किया गया; stagger सामान्य रूप से काम करता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | child animations, जैसे `AnimationGroup` में। **क्या पास किया जा सकता है**: उदाहरण के लिए `*[FadeIn(d, shift=DOWN) for d in dots]` |
| `lag_ratio` | `float` | `0.05` | lag अनुपात (`AnimationGroup` के `0` से भिन्न)। **क्या पास किया जा सकता है**: 0~1 |
| `**kwargs` | `Any` | — | `AnimationGroup` जैसे ही: `group`, `run_time=None`, `rate_func=linear` और सामान्य `Animation` पैरामीटर |

> **लौटाता है**: एक `Animation` (इसे `play` को सौंपें)।

#### उदाहरण: 5 रंगीन बिंदु streaming stagger के साथ फ़ेड इन होते हैं

पाँच अलग-अलग रंगों के `FadeIn` `LaggedStart` को दिए जाते हैं, lag अनुपात 0.3 तक बढ़ाया गया है; बिंदु धारा की तरह एक के बाद एक फ़ेड इन होते हैं।

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("01-LaggedStart", font_size=34, color=YELLOW).to_edge(UP)   #पेज शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखकर दिखाएँ

        l1 = Text("LaggedStart(*[FadeIn(d, shift=DOWN) for d in dots],", font_size=30, color=GREY_B)
        l2 = Text("            lag_ratio=0.3, run_time=2.5)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #signature लेबल
        cols = [RED, YELLOW, GREEN, BLUE, PURPLE]   #5 पंक्तियों के रंग
        dots = VGroup(*[Dot(radius=0.18, color=c).shift(LEFT * 4.4 + RIGHT * 2.2 * i + DOWN * 1.8)   #5 रंगीन बिंदु
                        for i, c in enumerate(cols)])
        win.play(FadeIn(sig, shift=DOWN), run_time=0.9)   #लेबल फ़ेड इन होते हैं
        win.play(LaggedStart(                                    #पैरामीटर "*animations" (अलग-अलग रंगों के 5 FadeIn)
            *[FadeIn(d, shift=DOWN) for d in dots],
            lag_ratio=0.3,                                       #पैरामीटर "lag_ratio" (streaming stagger)
            run_time=2.5,                                        #पैरामीटर "run_time"
        ))
        win.play(Wait(1.6))   #परिणाम देखने के लिए रुकें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: `AnimationGroup` से एकमात्र अंतर डिफ़ॉल्ट का है — `LaggedStart` `lag_ratio` को डिफ़ॉल्ट रूप से 0.05 रखता है, और यहाँ इसे 0.3 तक बढ़ाया गया है। पाँच बिंदु धारा की तरह एक के बाद एक फ़ेड इन होते हैं, और `run_time=1.6` group की कुल अवधि नियंत्रित करता है।

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstart.mp4" controls width="560"></video>

> नोट: `LaggedStart` / `LaggedStartMap` RTM की 39 classes वाली अपनी export सूची में नहीं हैं। उदाहरण (कोड ब्लॉक देखें) बस `from real_time_manim import LaggedStart` कर सकता है; जो मिलता है वह **अंतर्निहित ManimCE संस्करण** है (top level = `from manim import *`, अतः `from manim import LaggedStart` वही class है)। timeline इसे सामान्य रूप से चलाती है, CE के साथ frame-दर-frame समान।

### LaggedStartMap

```python
LaggedStartMap(animation_class, mobject, arg_creator=None, run_time=2, lag_ratio=0.05, **kwargs)
```

`LaggedStartMap(LaggedStart)` को inherit करता है, स्रोत `animation/composition.py`। यह `mobject` के **प्रत्येक submobject** के लिए एक `animation_class` बनाता है और उन्हें staggered रूप से चलाता है — "किसी class द्वारा पूरे परिवार पर animation लागू करने" का सबसे छोटा तरीका। `arg_creator(submob)` किसी submobject को उस animation की argument सूची में बदलता है; जब यह नहीं दिया जाता, तो डिफ़ॉल्ट रूप से submobject स्वयं पास किया जाता है।

उदाहरण भी manim की अपनी class का उपयोग करता है और वास्तव में render किया गया था।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | वह animation class जिसे थोक में instantiate करना है। **क्या पास किया जा सकता है**: `FadeIn`, `ApplyMethod`, … |
| `mobject` | `Mobject` | — | वह container जिसे **submobject** दर submobject घुमा जाता है |
| `arg_creator` | `Callable \| None` | `None` | `submob -> (animation argument tuple)`; `None` होने पर `submob` ही एकमात्र argument के रूप में पास होता है। **क्या पास किया जा सकता है**: उदाहरण के लिए `lambda m: (m.set_color, YELLOW)` |
| `run_time` | `float` | `2` | group की कुल अवधि |
| `lag_ratio` | `float` | `0.05` | lag अनुपात (यदि `**kwargs` में दोबारा पास किया जाए तो हटा दिया जाता है; यही पैरामीटर जीतता है) |
| `**kwargs` | `Any` | — | **प्रत्येक** `animation_class` instance को पास किए जाने वाले पैरामीटर (जैसे `rate_func=there_and_back`) |

> **लौटाता है**: एक `Animation` (इसे `play` को सौंपें)।

#### उदाहरण: arg_creator प्रत्येक अक्षर को बारी-बारी से पीला रंगता है, फिर वापस

`arg_creator` "manim" के प्रत्येक अक्षर को `ApplyMethod(set_color)` में बदलता है; प्रत्येक अक्षर पीला रंगा जाता है और फिर, `there_and_back` के माध्यम से, अपने मूल रंग में लौट आता है।

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("01-LaggedStartMap", font_size=34, color=YELLOW).to_edge(UP)   #पेज शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखकर दिखाएँ

        l1 = Text("LaggedStartMap(ApplyMethod, words,", font_size=30, color=GREY_B)
        l2 = Text("   lambda m: (m.set_color, YELLOW),", font_size=30, color=GREY_B)
        l3 = Text("   lag_ratio=0.15, run_time=3.2, rate_func=there_and_back)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #signature लेबल
        words = Text("manim", font_size=64, color=GREY_B).shift(DOWN * 1.9)   #अक्षर-दर-अक्षर रंगा जाने वाला शब्द
        win.play(FadeIn(sig, shift=DOWN), FadeIn(words), run_time=0.9)   #लेबल और शब्द फ़ेड इन होते हैं
        win.play(LaggedStartMap(                                 #पैरामीटर "animation_class / mobject / arg_creator"
            ApplyMethod, words,
            lambda m: (m.set_color, YELLOW),                     #पैरामीटर "arg_creator" (submob -> argument tuple)
            lag_ratio=0.15,                                      #पैरामीटर "lag_ratio"
            run_time=3.2,                                        #पैरामीटर "run_time"
            rate_func=there_and_back,                            #पैरामीटर "**kwargs" (प्रत्येक child animation को पास)
        ))
        win.play(Wait(1.6))   #परिणाम देखने के लिए रुकें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: 5 `ApplyMethod`s हाथ से लिखने की आवश्यकता नहीं — `LaggedStartMap` "manim" के प्रत्येक अक्षर से गुज़रता है और `arg_creator` किसी submobject को animation arguments में बदलता है (यहाँ, उसे पीला रंगना)। `there_and_back` `**kwargs` के माध्यम से प्रत्येक child animation को पास होता है, इसलिए अक्षर रंगे जाने के बाद अपने मूल रंग में लौट आता है।

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstartmap.mp4" controls width="560"></video>

> नोट: `LaggedStartMap` के `**kwargs` **प्रत्येक child animation** को पास होते हैं (जैसे यहाँ `rate_func=there_and_back`), group-स्तरीय पैरामीटर नहीं; जब `arg_creator` नहीं दिया जाता, तो submobject स्वयं ही एकमात्र argument के रूप में उपयोग होता है।

---

इन्हें भी देखें: [Succession](02-Succession-क्रमिक-प्लेबैक.md) · [Special entrances](../गति-और-घूर्णन/03-विशेष-प्रवेश-Broadcast.md) · [play और wait पैरामीटर](../सामान्य/02-Scene.play-wait-pause-wait_until-के-पैरामीटर.md)
