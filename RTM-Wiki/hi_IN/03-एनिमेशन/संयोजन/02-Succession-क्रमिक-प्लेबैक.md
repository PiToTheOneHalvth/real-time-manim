# Succession: क्रमिक प्लेबैक

हैंडबुक के "8. Composing animations" का दूसरा भाग: एक सीरियल कंपोज़िशन जिसमें एक एनीमेशन पूरा होने के बाद अगला चलता है, और एक समय पर केवल एक ही चाइल्ड एनीमेशन चल रहा होता है। यह RTM के अपने इम्प्लीमेंटेशन का उपयोग करता है और रेंडर होने के लिए सत्यापित है; खाली जगह छोड़ने के लिए `Wait` को सीधे चाइल्ड एनीमेशन के रूप में उपयोग किया जा सकता है।

## पैरामीटर

### Succession

```python
Succession(*animations, lag_ratio=1, **kwargs)
```

`Succession(AnimationGroup)` से इनहेरिट करता है, स्रोत `animation/composition.py`। **एक पूरा होने के बाद अगला चलता है** (`lag_ratio` का डिफ़ॉल्ट `1` पर निश्चित है, यानी 100% succession), जिसका उपयोग कथा-क्रम व्यवस्थित करने के लिए किया जाता है: wait → add → wait → transform… यानी कई क्रियाओं को एक ही `play` में एकत्र करना।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | चाइल्ड एनीमेशन (सूचियाँ/जनरेटर स्वतः समतल हो जाते हैं; प्रत्येक `prepare_animation` से गुज़रता है)। **क्या पास किया जा सकता है**: कोई भी एनीमेशन, एक `.animate` बिल्डर और `Wait` |
| `lag_ratio` | `float` | `1` | 100% succession का निश्चित डिफ़ॉल्ट; इसे 1 से कम सेट करने पर आसन्न एनीमेशन ओवरलैप हो सकते हैं। RTM का अपना `Succession` अब RTM के `AnimationGroup` से इनहेरिट करता है, इसलिए यह पैरामीटर प्रभावी होता है |
| `**kwargs` | `Any` | — | `AnimationGroup` के समान: `group`, `run_time=None`, `rate_func=linear` और सामान्य `Animation` पैरामीटर; अब `run_time` स्वीकार किया जाता है: जब यह non-`None` हो तो पूरे सीरियल अक्ष को आनुपातिक रूप से खींचता है (`None` = चाइल्ड एनीमेशन के `run_time` का योग) |

> **रिटर्न करता है**: एक `Animation` (इसे `play` को दें)।

> `Wait` (पहले से समर्थित) को सीधे `Succession` टाइमलाइन में चाइल्ड एनीमेशन के रूप में डाला जा सकता है ताकि दो क्रियाओं के बीच खाली जगह छूटे; `Animation` बेस क्लास को भी फ़िलर के रूप में सीधे इंस्टैंशिएट किया जा सकता है (देखें [Wait, rate and speed](../प्रतीक्षा-और-दर/01-प्रतीक्षा-rate-function-और-गति-Wait-ChangeSpeed-Animation.md))।
>
> `AnimationGroup` और `LaggedStart`/`LaggedStartMap` के मापे गए निष्कर्षों के लिए देखें [01-AnimationGroup-और-lag-अनुपात-LaggedStart-LaggedStartMap](01-AnimationGroup-और-lag-अनुपात-LaggedStart-LaggedStartMap.md)।

#### उदाहरण: move → move → खाली जगह → रंग बदलें, चार खंड एक ही play में निर्धारित

तीन वर्ग एक पंक्ति में होते हैं, और एक ही `play` चारों खंडों "move → move → `Wait` खाली जगह → रंग बदलें" को सीरियल टाइमलाइन में निर्धारित करता है।

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        title = Text("02-Succession", font_size=34, color=YELLOW).to_edge(UP)   #पेज शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखें

        l1 = Text("Succession(sq1.animate.move_to(sq2),", font_size=30, color=GREY_B)
        l2 = Text("           sq2.animate.move_to(sq3), Wait(1.2),", font_size=30, color=GREY_B)
        l3 = Text("           sq3.animate(run_time=1.5).set_color(RED))", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #सिग्नेचर लेबल
        sq1 = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.6 + DOWN * 2.1)   #नीला वर्ग
        sq2 = Square(side_length=1.1, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.1)   #हरा वर्ग
        sq3 = Square(side_length=1.1, color=GREY_B).shift(RIGHT * 3.6 + DOWN * 2.1)   #धूसर वर्ग
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(sq1, sq2, sq3)), run_time=0.9)   #लेबल और वर्ग फ़ेड इन होते हैं
        win.play(Succession(                                      #पैरामीटर "*animations" (4 चाइल्ड एनीमेशन)
            sq1.animate(run_time=1.7).move_to(sq2.get_center()),
            sq2.animate(run_time=1.7).move_to(sq3.get_center()),
            Wait(1.2),                                            #पैरामीटर "*animations" (Wait सीधे खाली खंड के रूप में)
            sq3.animate(run_time=1.5).set_color(RED),
        ))
        win.play(Wait(1.6))   #परिणाम देखने के लिए रुकें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: नीला वर्ग हरे वर्ग की स्थिति तक जाता है (1 सेकंड), फिर हरा वर्ग धूसर वर्ग की स्थिति तक जाता है (1 सेकंड), फिर `Wait(0.6)` 0.6 सेकंड के लिए खाली जगह छोड़ता है, और अंत में धूसर वर्ग 0.8 सेकंड में लाल हो जाता है।

चारों खंड एक ही `play` में एकत्र होते हैं; एक समय पर केवल एक छोटा खंड चलता है, इसलिए क्रम पूरी तरह विश्वसनीय है (`AnimationGroup` के समानांतर/स्टैगरड व्यवहार के विपरीत)। जब समूह-स्तरीय `run_time` पास नहीं किया जाता, तो कुल अवधि चाइल्ड एनीमेशन के `run_time` का योग होती है।

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-succession.mp4" controls width="560"></video>

> नोट: जब `Succession` को समूह-स्तरीय `run_time` नहीं दिया जाता, तो कुल अवधि = चाइल्ड एनीमेशन के `run_time` का **योग**; `run_time` पास करने पर पूरे सीरियल अक्ष को आनुपातिक रूप से खींचा जाता है। `Wait` को सीधे चाइल्ड एनीमेशन के रूप में पास किया जा सकता है। यदि आप चाहते हैं कि चाइल्ड एनीमेशन **ओवरलैप** हों, तो `lag_ratio` को 1 से कम सेट करें, या `AnimationGroup(lag_ratio=0.5)` / `LaggedStart` पर स्विच करें।

#### उदाहरण: rate_func=smooth पूरे सीरियल टाइमलाइन पर लागू

दो वृत्त एक के बाद एक ऊपर जाते हैं; समूह-स्तरीय `rate_func=smooth` पूरे सीरियल टाइमलाइन पर लागू होता है।

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionRateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        title = Text("02-SuccessionRateFunc", font_size=34, color=YELLOW).to_edge(UP)   #पेज शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखें

        l1 = Text("Succession(a.animate.shift(UP), b.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("           rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #सिग्नेचर लेबल
        a = Circle(radius=0.55, color=RED).set_fill(RED, 0.5).shift(LEFT * 2.2 + DOWN * 2.3)   #लाल वृत्त
        b = Circle(radius=0.55, color=BLUE).set_fill(BLUE, 0.5).shift(RIGHT * 2.2 + DOWN * 2.3)   #नीला वृत्त
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(a, b)), run_time=0.9)   #लेबल और वृत्त फ़ेड इन होते हैं
        win.play(Succession(                                      #पैरामीटर "rate_func" (पूरे सीरियल टाइमलाइन पर लागू)
            a.animate(run_time=1.7).shift(UP * 1.6),
            b.animate(run_time=1.7).shift(UP * 1.6),
            rate_func=smooth,
        ))
        win.play(Wait(1.6))   #परिणाम देखने के लिए रुकें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: दो वृत्त एक के बाद एक ऊपर जाते हैं, और `smooth` पूरे सीरियल टाइमलाइन पर **समूह-स्तरीय** `rate_func` के रूप में काम करता है — पूरी प्रक्रिया का आरंभ और अंत ईज़-इन/ईज़-आउट होता है और बीच का जोड़ भी सहज रहता है, बजाय इसके कि प्रत्येक चाइल्ड एनीमेशन अलग से एक बार ईज़ करे।

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-ratefunc.mp4" controls width="560"></video>

> नोट: समूह-स्तरीय `rate_func` **पूरे सीरियल टाइमलाइन** पर काम करता है (आरंभ/अंत पर ईज़िंग, जोड़ों पर सहजता); किसी एक चाइल्ड एनीमेशन की लय बदलने के लिए `rate_func` उसी चाइल्ड एनीमेशन के अपने कंस्ट्रक्टर में लिखें।

### lag अनुपातों से अंतर

| | `Succession` | `AnimationGroup(lag_ratio=...)` | `LaggedStart` |
| --- | --- | --- | --- |
| डिफ़ॉल्ट लय | `lag_ratio=1`, पूरी तरह सीरियल | `lag_ratio=0`, पूरी तरह समानांतर | `lag_ratio=0.05`, हल्का स्टैगर |
| किसी भी क्षण | केवल एक चाइल्ड एनीमेशन | सभी / अनुपात के अनुसार ओवरलैप | अधिकतर ओवरलैप |
| सामान्य उपयोग | कथा-क्रम, चरण-दर-चरण व्याख्या | साथ-साथ क्रियाएँ, समग्र कंपोज़िशन | एक-एक करके स्ट्रीमिंग उपस्थिति |

प्रदर्शित नहीं: `lag_ratio` — समर्थित, यहाँ प्रदर्शित नहीं; `run_time` — समर्थित (जब non-`None` हो तो पूरे सीरियल अक्ष को आनुपातिक रूप से खींचता है), यहाँ प्रदर्शित नहीं (उदाहरण इसे पास नहीं करते, इसलिए डिफ़ॉल्ट चाइल्ड एनीमेशन के `run_time` का योग है)।

---

इन्हें भी देखें: [AnimationGroup and lag ratios](01-AnimationGroup-और-lag-अनुपात-LaggedStart-LaggedStartMap.md) · [Wait, rate and speed](../प्रतीक्षा-और-दर/01-प्रतीक्षा-rate-function-और-गति-Wait-ChangeSpeed-Animation.md) · [Updater animations](../अपडेटर-एनिमेशन/01-Updater-एनिमेशन-और-updater-टूल्स-UpdateFromFunc-और-इसके-साथी.md)
