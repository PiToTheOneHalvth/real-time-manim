# प्रतीक्षा, rate function और गति: Wait / ChangeSpeed / Animation

"प्रतीक्षा और rate" के अंतर्गत रखी गई क्लासें:

- `Wait`: एक शुद्ध प्रतीक्षा।
- `ChangeSpeed`: किसी भी एनिमेशन को समय प्रतिशत के अनुसार गति गुणक देता है।
- `Animation`: आधार क्लास, सीधे प्लेसहोल्डर के रूप में इंस्टैंशिएट की जाती है।

तीनों को रेंडर होने के लिए मापा गया है (`Wait` RTM के अपने कार्यान्वयन का उपयोग करता है; `ChangeSpeed` को `window/patches.py` के `_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter` द्वारा जोड़ा गया है (`compat.py` में नहीं); `Animation` manim आधार क्लास है जिसे टाइमलाइन के माध्यम से रेंडर किया जाता है)। 8 `rate_func` का एक ही दृश्य में तुलना भी शामिल है।

## पैरामीटर

### `Wait`

```python
Wait(run_time=1, stop_condition=None, frozen_frame=None, rate_func=linear, **kwargs)
```

`Wait(Animation)` को इनहेरिट करता है। यह "कुछ न करें" वाला एनिमेशन है: `run_time` सेकंड की शुद्ध प्रतीक्षा।

`stop_condition` एक बिना-आर्ग्युमेंट वाला फ़ंक्शन है जिसे हर फ़्रेम पर मूल्यांकित किया जाता है; सत्य (truthy) मान वापस करने पर यह जल्दी समाप्त हो जाता है; `frozen_frame` नियंत्रित करता है कि यह स्थिर फ़्रेम के रूप में रेंडर होता है या नहीं (`None` दृश्य को स्वतः निर्णय लेने देता है, जबकि `False` अभी भी updaters चलाता है)। आपको `Wait` को स्पष्ट रूप से केवल तब बनाना होता है जब आप इसे **`Succession`/`AnimationGroup` टाइमलाइन पर रखना** चाहते हैं।

संबंधित API: `Scene.wait(duration=1.0, stop_condition=None, frozen_frame=None)`, `Scene.pause(duration)`, `Scene.wait_until(stop_condition, max_time=60)`.

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `run_time` | `float` | `1` | प्रतीक्षा सेकंड |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | अंतिम शर्त जिसे हर फ़्रेम पर मूल्यांकित किया जाता है; सत्य होने पर जल्दी समाप्त हो जाती है; **इसे `frozen_frame=True` के साथ देने पर `ValueError` उत्पन्न होता है** (manim के समान त्रुटि)। RTM का अपना `Wait` भी इसे समर्थित करता है, देखें [Play और Wait (दृश्य अध्याय)](../../01-दृश्य-और-कैमरे/दृश्य/03-play-और-wait-play-wait-परिवार.md) |
| `frozen_frame` | `bool \| None` | `None` | फ़्रेम को फ़्रीज़ करना है या नहीं; `None` स्वतः निर्णय लेता है (जब दृश्य में कोई भी updater न हो तो फ़्रीज़ करता है, अन्यथा स्टेप करता है); `True` के दौरान updaters को कभी नहीं चलाया जाता और चित्र फ़्रीज़ रहता है |
| `rate_func` | `Callable` | `linear` | प्रतीक्षा के दौरान प्रगति फ़ंक्शन (आमतौर पर बदलने की आवश्यकता नहीं — प्रतीक्षा के दौरान स्क्रीन पर इंटरपोलेट करने योग्य कुछ नहीं होता) |
| `**kwargs` | `Any` | — | `Animation` सामान्य पैरामीटर |

> **रिटर्न**: एक `Animation` (इसे `play` को दें, या इसे `Succession`/`AnimationGroup` टाइमलाइन पर रखें)।

#### उदाहरण: `run_time` शुद्ध 1.7 सेकंड की प्रतीक्षा

`Wait(1.7)` के साथ एक नीला वर्ग बस 1.7 सेकंड के लिए रुकता है, और इसके चारों ओर `FadeIn`/`FadeOut` के साथ दृश्य में प्रवेश और निर्गम करता है।

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("01-Wait", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        lab = Text("win.play(Wait(1.7))   # run_time=1.7s",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        sq = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).next_to(lab, DOWN, buff=0.6)   # प्रतीक्षा के दौरान नीला वर्ग
        txt = Text("waiting...", font_size=30, color=GREY_B).next_to(sq, DOWN, buff=0.4)   # प्रतीक्षा संकेत पाठ
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), FadeIn(txt), run_time=0.9)   # लेबल और वर्ग फ़ेड इन होते हैं
        win.play(Wait(1.7))   # पैरामीटर "run_time": कुछ न करते हुए 1.7 सेकंड प्रतीक्षा करें
        win.play(FadeOut(VGroup(lab, sq, txt)), run_time=0.9)   # समाप्त करने के लिए पूरा समूह फ़ेड आउट होता है
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: लेबल फ़ेड इन होने के बाद, `win.play(Wait(1.7))` 1.7 सेकंड के लिए रुकता है — `run_time` उन सेकंडों की संख्या है जितनी देर वह रुकता है, चित्र फ़्रीज़ हो जाता है और कुछ नहीं होता, फिर समाप्त करने के लिए पूरा समूह फ़ेड आउट होता है।

प्रतीक्षा के इर्द-गिर्द 0.9 सेकंड का फ़ेड-इन और फ़ेड-आउट परिणाम को स्थिर होने देता है।

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-wait.mp4" controls width="560"></video>

### `ChangeSpeed`

```python
ChangeSpeed(anim, speedinfo, rate_func=None, affects_speed_updaters=True, **kwargs)
```

`ChangeSpeed(Animation)` को इनहेरिट करता है, `animation/speedmodifier.py` से; RTM पक्ष पर इसे **`window/patches.py`** द्वारा जोड़ा गया है (`_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter` RTM के अपने सब-एनिमेशन को manim के `ChangeSpeed` में ब्रिज करता है — **`compat.py` में नहीं**)।

**किसी अन्य एनिमेशन में गति परिवर्तन जोड़ना**: `run_time` के प्रतिशत के रूप में दिए गए नोड्स पर अलग-अलग गति गुणक निर्दिष्ट करें (`1` = सामान्य, `0.1` = स्लो मोशन, `0` = रुका हुआ), नोड्स के बीच स्मूद संक्रमण के साथ। आंतरिक रूप से यह सब-एनिमेशनों के `rate_func` को फिर से लिखता है और नई टाइमलाइन पर कुल अवधि की पुनर्गणना करता है।

एक समय में केवल एक ही `ChangeSpeed` जिसमें `affects_speed_updaters=True` हो, चल सकता है, अन्यथा `AssertionError`।

स्थैतिक विधि `ChangeSpeed.add_updater(mobject, update_function, index=None, call_updater=False)`: केवल इससे जोड़े गए updaters ही गति परिवर्तन का जवाब देते हैं (जब फ़ंक्शन सिग्नेचर `dt` लेता है, तो गति-परिवर्तित `dt` अंदर भेजा जाता है)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `anim` | `Animation \| _AnimationBuilder` | — | जिस एनिमेशन की गति बदली जा रही है (`AnimationGroup` को प्रत्येक सब-एनिमेशन के अनुसार संसाधित किया जाता है और जैसा है वैसा ही पुनर्निर्मित किया जाता है) |
| `speedinfo` | `dict[float, float]` | — | `{समय प्रतिशत: गति गुणक}`। **स्वीकार करता है** उदा. `{0.3:1, 0.6:0.1, 1:1}`; अनुपस्थित `0` को `1` से भरा जाता है, अनुपस्थित `1` को अंतिम गुणक से |
| `rate_func` | `Callable \| None` | `None` | लिपटे हुए एनिमेशन के rate function को ओवरराइड करता है (`None` इसका अपना उपयोग करता है) |
| `affects_speed_updaters` | `bool` | `True` | `ChangeSpeed.add_updater` के साथ जोड़े गए updaters भी गति परिवर्तन का पालन करते हैं या नहीं |
| `**kwargs` | `Any` | — | `Animation` सामान्य पैरामीटर (`run_time` की गणना आंतरिक रूप से नई टाइमलाइन पर की जाती है) |

> **रिटर्न**: एक `Animation` (इसे `play` को दें)।

#### उदाहरण: प्रतिशत के अनुसार `speedinfo`, दो टकराते बिंदु

दो टकराते बिंदु प्रत्येक 1-सेकंड का स्थानांतरण चलाते हैं (`AnimationGroup` उन्हें एक साथ शुरू करता है), और प्रगति प्रतिशत के अनुसार गति तय करने के लिए `ChangeSpeed` में लिपटे होते हैं: पहले 30% के लिए सामान्य गति, बीच में 0.25× स्लो मोशन, अंत में 2× फ़ास्ट-फ़ॉरवर्ड।

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("01-ChangeSpeed", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        lab3 = Text("ChangeSpeed(AnimationGroup(a.shift, b.shift),",
                    font_size=30, color=GREY_B)
        lab4 = Text("  speedinfo={0.3:1, 0.5:0.25, 1:2}, rate_func=linear)",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab3, lab4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # दो-पंक्ति सिग्नेचर लेबल
        a = Dot(radius=0.14, color=RED).move_to(LEFT * 3.2 + DOWN * 1.2)
        b = Dot(radius=0.14, color=BLUE).move_to(RIGHT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(a, b, trk)), run_time=0.9)   # लेबल और दो टकराते बिंदु फ़ेड इन होते हैं
        win.play(ChangeSpeed(
            AnimationGroup(a.animate(run_time=1.7).shift(RIGHT * 6.4),
                           b.animate(run_time=1.7).shift(LEFT * 6.4)),
            speedinfo={0.3: 1, 0.5: 0.25, 1: 2},   # पैरामीटर "speedinfo": पहले 30% के लिए सामान्य गति, बीच में 0.25x, अंत में 2x
            rate_func=linear,                      # पैरामीटर "rate_func"
            affects_speed_updaters=True))          # पैरामीटर "affects_speed_updaters"
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: लाल और नीले बिंदु एक-दूसरे की ओर स्थानांतरित होते हैं, और `speedinfo={0.3: 1, 0.5: 0.25, 1: 2}` प्रगति प्रतिशत के अनुसार उनकी गति तय करता है — पहले 30% के लिए सामान्य गति, 30% से 50% तक 0.25× स्लो मोशन तक गिरना (एक दृश्यमान ठहराव), फिर 50% के बाद अंत तक 2× फ़ास्ट-फ़ॉरवर्ड।

`rate_func=linear` प्रत्येक खंड के भीतर गति को ईज़िंग के बिना स्थिर रखता है।

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed.mp4" controls width="560"></video>

#### उदाहरण: `add_updater` से जोड़ा गया updater गति परिवर्तन का पालन करता है

पीले बिंदु का विस्थापन एनिमेशन के रूप में नहीं चलाया जाता, बल्कि `ChangeSpeed.add_updater` से जोड़े गए updater द्वारा `dt` के अनुसार संचित किया जाता है; `ChangeSpeed(Wait(2.5), ...)` में लिपटा होने पर, **यहाँ तक कि updater भी गति परिवर्तन का पालन करता है** — 0.15× वाले मध्य खंड के दौरान पीला बिंदु लगभग रुक जाता है।

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("01-ChangeSpeed-updater", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        lab5 = Text("ChangeSpeed.add_updater(m, fn)  +  ChangeSpeed(",
                    font_size=30, color=GREY_B)
        lab6 = Text("    Wait(2.5), speedinfo={0.3:1, 0.55:0.15, 1:1})",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab5, lab6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # दो-पंक्ति सिग्नेचर लेबल
        m = Dot(radius=0.14, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(m, trk)), run_time=0.9)   # लेबल और ट्रैक फ़ेड इन होते हैं
        ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))   # पैरामीटर "ChangeSpeed.add_updater": गति-परिवर्तक updater संलग्न करें
        win.play(ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1},   # पैरामीटर "speedinfo": बीच में 0.15x स्लो मोशन
                             affects_speed_updaters=True))
        m.clear_updaters()   # updater को अलग करें
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पीले बिंदु का विस्थापन `ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))` से जोड़े गए updater द्वारा `dt` के अनुसार संचित किया जाता है, जो `ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1})` में लिपटा है — पहले 30% के लिए सामान्य-गति ग्लाइड, बीच में 0.15× पर लगभग रुकना, फिर समाप्त करने के लिए सामान्य गति पर वापस।

चलाने के बाद, `clear_updaters` इसे अलग कर देता है।

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed_updater.mp4" controls width="560"></video>

> नोट:
>
> - `ChangeSpeed.speedinfo` की कुंजियाँ **प्रगति प्रतिशत** (0~1) हैं, सेकंड नहीं।
> - एक समय में केवल एक ही `affects_speed_updaters=True` चल सकता है; कई को एक साथ रखने पर `AssertionError` उत्पन्न होता है।
> - आपके अपने updater को गति परिवर्तन का जवाब देने के लिए उसे `ChangeSpeed.add_updater` के साथ जोड़ा जाना चाहिए; सामान्य `add_updater` का `dt` गति परिवर्तन से अप्रभावित रहता है।

### `Animation` (सीधे उपयोग की जाने वाली आधार क्लास)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth, reverse_rate_function=False,
          name=None, remover=False, suspend_mobject_updating=True, introducer=False, use_override=True)
```

सभी एनिमेशनों की आधार क्लास, `animation/animation.py` से। सीधे इंस्टैंशिएट करने पर यह "**`run_time` सेकंड लेती है बिना कुछ बदले**" (यह हर फ़्रेम पर mobject को उसी में वापस इंटरपोलेट करती है), आमतौर पर `Succession`/`LaggedStartMap` में प्लेसहोल्डर के रूप में उपयोग की जाती है।

यह कस्टम एनिमेशन के लिए भी प्रारंभिक बिंदु है: इसे सबक्लास करें और अपना एनिमेशन लिखने के लिए `interpolate_mobject()` को ओवरराइड करें।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | जिस ऑब्जेक्ट पर क्रिया की जाती है |
| `lag_ratio` | `float` | `0.0` | अन्य एनिमेशनों के साथ संयोजित होने पर स्टैगर अनुपात |
| `run_time` | `float` | `1.0` | अवधि (सेकंड) |
| `rate_func` | `Callable` | `smooth` | प्रगति फ़ंक्शन |
| `reverse_rate_function` | `bool` | `False` | प्रगति फ़ंक्शन को उलटना है या नहीं |
| `name` | `str \| None` | `None` | एनिमेशन नाम |
| `remover` | `bool` | `False` | समाप्त होने पर दृश्य से हटाना है या नहीं |
| `suspend_mobject_updating` | `bool` | `True` | प्लेबैक के दौरान mobject के अपने updater को निलंबित करना है या नहीं |
| `introducer` | `bool` | `False` | चलाने से पहले दृश्य में जोड़ना है या नहीं |
| `use_override` | `bool` | `True` | `override_animation` रीराइट का उपयोग करना है या नहीं |

> **रिटर्न**: एक `Animation`। एक नंगा `Animation` चित्र नहीं बदलता; `name` / `lag_ratio` / `suspend_mobject_updating` / `introducer` / `use_override` / `reverse_rate_function` का कोई दृश्यमान प्रभाव नहीं होता (देखें "प्रदर्शन योग्य नहीं")।

#### उदाहरण: 2.0 सेकंड के लिए आधार-क्लास प्लेसहोल्डर

एक नंगा `Animation` 2.0 सेकंड लेता है बिना कुछ बदले — हरा वर्ग बिल्कुल नहीं हिलता, और टाइमलाइन पर प्लेसहोल्डर के रूप में इसका उपयोग ठीक इसी तरह होता है।

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimationDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("01-Animation", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        lab = Text("Animation(sq, run_time=2.0, rate_func=linear)  # placeholder",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        sq = Square(side_length=1.3, color=GREEN).set_fill(GREEN, 0.5).next_to(lab, DOWN, buff=0.6)   # प्लेसहोल्डर के रूप में स्थिर रहने वाला हरा वर्ग
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), run_time=0.9)   # लेबल और वर्ग फ़ेड इन होते हैं
        win.play(Animation(sq, run_time=2.0, rate_func=linear))   # पैरामीटर "mobject" / "run_time" / "rate_func": 2.0 सेकंड लेता है
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `Animation(sq, run_time=2.0, rate_func=linear)` हर फ़्रेम पर हरे वर्ग को उसी में वापस इंटरपोलेट करता है — स्क्रीन पर कुछ नहीं होता, और टाइमलाइन वास्तव में 2.0 सेकंड बीत जाती है।

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-animation.mp4" controls width="560"></video>

## एक नज़र में rate functions

`rate_func` सभी एनिमेशनों का सामान्य पैरामीटर है (सिंटैक्स और डिफ़ॉल्ट के लिए [सामान्य पैरामीटर](../सामान्य/01-एनिमेशन-जीवनचक्र-और-सामान्य-कंस्ट्रक्टर-पैरामीटर.md) देखें)।

एक ही स्थानांतरण एनिमेशन की तुलना एक साथ 8 सबसे अधिक उपयोग किए जाने वाले rate functions से की जाती है: पहले 4 स्मूदिंग/इम्पल्स परिवार चलते हैं, फिर वही बिंदु रीसेट किए जाते हैं और 4 राउंड-ट्रिप/ओवरशूट परिवार चलते हैं।

#### उदाहरण: वही स्थानांतरण एनिमेशन × 8 rate functions

चार रंगीन बिंदु वही `dot.animate(run_time=1.8, rate_func=F).shift(RIGHT*6.4)` चलाते हैं, केवल `rate_func` बदलते हुए: पहला बैच `linear` / `smooth` / `rush_into` / `rush_from`, और रीसेट के बाद दूसरा बैच `there_and_back` / `exponential_decay` / `squish(.35,.65)` / `wiggle`।

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("01-rate_func", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        cols = [RED, BLUE, GREEN, ORANGE]
        names1 = ["linear", "smooth", "rush_into", "rush_from"]
        funcs1 = [linear, smooth, rush_into, rush_from]
        lab1 = Text("dot.animate(run_time=2.9, rate_func=F).shift(RIGHT*6.4)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        tracks = VGroup()
        labels1 = VGroup()
        dots1 = []
        for i, nm in enumerate(names1):
            y = 0.55 - i * 1.15
            labels1.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * y))
            trk = Line(LEFT * 3.2 + UP * y, RIGHT * 3.2 + UP * y, stroke_width=2, color=GREY_B)
            trk.set_stroke(opacity=0.4)
            tracks.add(trk)
            dots1.append(Dot(radius=0.12, color=cols[i]).move_to(trk.get_start()))
        win.play(FadeIn(labels1), FadeIn(tracks), FadeIn(VGroup(*dots1)), run_time=0.9)   # चारों ट्रैक स्थान पर आ जाते हैं
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs1)])   # पैरामीटर "rate_func" x4: स्थितियों को अलग करने के लिए एक साथ चलना
        win.play(Wait(0.9))   # परिणाम देखने के लिए रोकें
        win.play(FadeOut(lab1), FadeOut(labels1), run_time=0.8)   # लेबल बदलें
        for d in dots1:   # उन्हें बिना एनिमेशन के शुरुआत में वापस रखें: सीधे एट्रिब्यूट बदलें
            d.move_to(LEFT * 3.2 + UP * d.get_center()[1])
        names2 = ["there_and_back", "exponential_decay", "squish(.35,.65)", "wiggle"]
        funcs2 = [there_and_back, exponential_decay, squish_rate_func(linear, 0.35, 0.65), wiggle]
        labels2 = VGroup()
        for i, nm in enumerate(names2):
            labels2.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * (0.55 - i * 1.15)))
        lab2 = Text("reset: 4 more rate_funcs (round-trip / overshoot)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # दूसरे बैच का सिग्नेचर लेबल
        win.play(FadeIn(lab2, shift=DOWN), FadeIn(labels2), run_time=0.8)   # दूसरे बैच का लेबल फ़ेड इन होता है
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs2)])   # पैरामीटर "rate_func" x4: राउंड-ट्रिप / डिके / स्क्विश / वॉबल
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: चार ट्रैक पर चार रंगीन बिंदु **वही** स्थानांतरण एनिमेशन चलाते हैं, केवल `rate_func` बदलते हुए और एक साथ शुरू होते हुए, इसलिए स्थितियाँ तुरंत अलग हो जाती हैं:

- `linear` बीच में स्थिर गति;
- `smooth` दोनों सिरों पर धीमा;
- `rush_into` धीमा अंदर, तेज़ बाहर;
- `rush_from` तेज़ अंदर, धीमा बाहर।

फिर वही बिंदु बिना एनिमेशन के शुरुआत में वापस रखे जाते हैं और दूसरा बैच चलता है:

- `there_and_back` शुरुआत में लौटता है;
- `exponential_decay` एक ही चरण में सीधे अंत तक पहुँच जाता है;
- `squish_rate_func(linear, .35, .65)` बीच में तेज़, दोनों सिरों पर धीमा;
- `wiggle` ओवरशूट के साथ आगे-पीछे डोलता है।

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-ratefunc.mp4" controls width="560"></video>

> नोट:
>
> - `squish_rate_func(linear, 0.35, 0.65)` "कॉल एक फ़ंक्शन लौटाता है" वाली शैली है — पहले इसे कॉल करके लिपटा हुआ फ़ंक्शन प्राप्त करें, फिर उसे अंदर पास करें।
> - `rate_func` **विस्थापन वाले एनिमेशन** के लिए है; `Wait` पर इसका उपयोग करने का कोई दृश्यमान प्रभाव नहीं होता।

---

इन्हें भी देखें: [play और wait पैरामीटर](../सामान्य/02-Scene.play-wait-pause-wait_until-के-पैरामीटर.md) · [Succession](../संयोजन/02-Succession-क्रमिक-प्लेबैक.md) · [Updater एनिमेशन](../अपडेटर-एनिमेशन/01-Updater-एनिमेशन-और-updater-टूल्स-UpdateFromFunc-और-इसके-साथी.md)
