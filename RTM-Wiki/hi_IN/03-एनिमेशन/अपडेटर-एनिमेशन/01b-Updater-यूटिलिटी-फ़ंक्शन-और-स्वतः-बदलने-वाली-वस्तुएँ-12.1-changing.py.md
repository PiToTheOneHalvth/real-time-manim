# Updater यूटिलिटी फ़ंक्शन और स्वतः बदलने वाली वस्तुएँ: 12.1 + changing.py

यह पृष्ठ दो चीज़ों को समेटता है: 12.1 updater यूटिलिटी फ़ंक्शन (मॉड्यूल-स्तरीय फ़ंक्शन, एनिमेशन क्लास नहीं), और वे वस्तुएँ जो समय के साथ स्वतः बदलती हैं (`changing.py`)।

पूर्व एक **updater संलग्न किया गया mobject** लौटाता है; उत्तर एक **Mobject है जो अपना updater स्वयं वहन करता है (Animation नहीं)**। दोनों का उपयोग एक ही तरह से होता है: पहले कॉल करें, फिर `self.add(...)`; किसी `play` की आवश्यकता नहीं।

सभी रेंडर और सत्यापित हैं (`override_animation` जोड़ा गया है परंतु इसमें कोई दृश्य पैरामीटर अंतर नहीं है; पृष्ठ के अंत में देखें)। एनिमेशन क्लास के लिए [01-Updater-एनिमेशन-और-updater-टूल्स-UpdateFromFunc-और-इसके-साथी](01-Updater-एनिमेशन-और-updater-टूल्स-UpdateFromFunc-और-इसके-साथी.md) देखें।

## पैरामीटर

### 12.1 Updater यूटिलिटी फ़ंक्शन (मॉड्यूल-स्तरीय फ़ंक्शन, एनिमेशन क्लास नहीं)

**उद्देश्य**: किसी वस्तु पर updater संलग्न करने के सुविधाजनक तरीके। **रिटर्न**: वह mobject जिसे updater मिला (बस उसे `self.add(...)` करें)।

| फ़ंक्शन (स्रोत `mobject_update_utils.py`) | सिग्नेचर | उद्देश्य |
| --- | --- | --- |
| `always_redraw` | `always_redraw(func) -> Mobject` | हर फ़्रेम पर `func()` से वस्तु को **पुनः जनरेट** करता है (`mob.become(func())`); इसे `ValueTracker` के साथ जोड़कर "किसी पैरामीटर के साथ बदलने वाला स्पर्श रेखा / सहायक वृत्त" खींचना इसका उत्कृष्ट उपयोग है |
| `always` | `always(method, *args, **kwargs) -> Mobject` | हर फ़्रेम पर `method(*args, **kwargs)` कॉल करता है (`method` किसी mobject की बाउंड मेथड होनी चाहिए), जैसे `always(sq.set_color, RED)` |
| `f_always` | `f_always(method, *arg_generators, **kwargs) -> Mobject` | `always` जैसा ही, परंतु आर्ग्युमेंट **जनरेटर फ़ंक्शन** होते हैं जिन्हें हर फ़्रेम पर पुनः मूल्यांकित किया जाता है, जैसे `f_always(label.next_to, mob.get_center, UP)` |
| `always_shift` | `always_shift(mobject, direction=RIGHT, rate=0.1) -> Mobject` | स्थिर गति से प्रति सेकंड `direction` के अनुदिश `rate` इकाई विस्थापित करता है |
| `always_rotate` | `always_rotate(mobject, rate=20*DEGREES, **kwargs) -> Mobject` | प्रति सेकंड `rate` रेडियन घुमाता है (`**kwargs` `rotate` को जाते हैं, जैसे `about_point`) |
| `turn_animation_into_updater` | `turn_animation_into_updater(animation, cycle=False, delay=0, **kwargs) -> Mobject` | किसी भी एनिमेशन को **उस mobject पर updater में बदल देता है**: कोई `play` नहीं; यह दृश्य समय के साथ स्वतः आगे बढ़ता है; `delay` सेकंड में देरी है |
| `cycle_animation` | `cycle_animation(animation, **kwargs) -> Mobject` | `turn_animation_into_updater(animation, cycle=True)`, एक अनंत लूप |
| `override_animation` | `override_animation(animation_class) -> decorator` | `Mobject` उपवर्ग की किसी मेथड को डेकोरेट करता है ताकि उस mobject पर दी गई एनिमेशन क्लास **ओवरराइड** हो जाए (स्रोत `animation/animation.py`)। अब जोड़ा गया है: RTM का `Animation.__new__` ओवरराइड रजिस्ट्री को देखता है, `animation_override_for` नेमस्पेस के आर-पार समान-नाम फ़ॉलबैक का समर्थन करता है, `use_override=False` मूल क्लास रखता है, और यह दोनों दिशाओं में काम करता है; कोई दृश्य पैरामीटर अंतर नहीं है, इसलिए इसे प्रदर्शित नहीं किया गया है |

त्वरित शुरुआत:

```python
alpha = ValueTracker(0)
dot = always_redraw(lambda: Dot(
    [np.cos(alpha.get_value()) * 2, np.sin(alpha.get_value()) * 2, 0], color=BLUE))
self.add(dot)
win.play(alpha.animate.set_value(PI), run_time=2, rate_func=linear)
```

```python
words = Text("Welcome").scale(0.8)
turn_animation_into_updater(Write(words, run_time=0.9))   # कोई play नहीं; समय के साथ स्वतः लिखता है
self.add(words)
```

### `TracedPath`

```python
TracedPath(traced_point_func, stroke_width=2, stroke_color=WHITE, dissipating_time=None, **kwargs)
```

**किसी पॉइंट फ़ंक्शन द्वारा ट्रेस किए गए पथ को रिकॉर्ड करता है और उसे एक रेखा के रूप में खींचता है**: हर फ़्रेम पर यह `traced_point_func()` कॉल करता है (एक बिना-आर्ग्युमेंट वाला फ़ंक्शन, सामान्यतः `dot.get_center`) और नए बिंदु को स्वयं में जोड़ देता है। जब `dissipating_time` दिया जाता है, तो ट्रेस उतने सेकंड के बाद **खंड-दर-खंड क्षय** होता है, जिससे एक ट्रेलिंग प्रभाव उत्पन्न होता है। **विरासत में मिलता है** `TracedPath(VMobject)` (`metaclass=ConvertToOpenGL`)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `traced_point_func` | `Callable[[], point]` | — | एक बिना-आर्ग्युमेंट वाला फ़ंक्शन जो ट्रैक किया गया बिंदु लौटाता है (जैसे `circ.get_start`, `dot.get_center`) |
| `stroke_width` | `float` | `2` | ट्रेस रेखा की चौड़ाई |
| `stroke_color` | `ParsableManimColor \| None` | `WHITE` | ट्रेस का रंग |
| `dissipating_time` | `float \| None` | `None` | क्षय अवधि; `None` = सदैव बना रहता है |
| `**kwargs` | … | — | अन्य `VMobject` पैरामीटर (`stroke_opacity=[0,1]` पारदर्शी ट्रेल देता है, `fill_opacity`, …) |

> **रिटर्न**: एक `TracedPath` इंस्टेंस (यह एक `VMobject` है; बस इसे `self.add(...)` करें)।

त्वरित शुरुआत:

```python
circ = Circle(color=RED).shift(4 * LEFT)
dot = Dot(color=RED).move_to(circ.get_start())
group = VGroup(circ, dot)
trace = TracedPath(circ.get_start, dissipating_time=0.5, stroke_opacity=[0, 1])
group.add_updater(lambda m: m.rotate(-0.3))
self.add(trace, group)
win.play(group.animate.shift(8 * RIGHT), run_time=4, rate_func=linear)
```

### `AnimatedBoundary`

```python
AnimatedBoundary(vmobject, colors=[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN], max_stroke_width=3,
                 cycle_rate=0.5, back_and_forth=True, draw_rate_func=smooth,
                 fade_rate_func=smooth, **kwargs)
```

किसी वस्तु को **ऐसी सीमा में लपेटता है जो रंग बदलती रहती है और आगे-पीछे खींचती रहती है**, स्वतः चक्रण करती हुई; किसी पाठ को लगातार आकर्षक बनाए रखने के लिए उपयुक्त। सीमा दो रूपरेखा-प्रतियों से बनी होती है, एक "खींचती हुई" और एक "फीकी पड़ती हुई"। **विरासत में मिलता है** `AnimatedBoundary(VGroup)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — | वह वस्तु जिसके चारों ओर सीमा खींची जाती है |
| `colors` | `Sequence` | `[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN]` | चक्रीय रूप से उपयोग किया जाने वाला रंग-क्रम |
| `max_stroke_width` | `float` | `3` | अधिकतम स्ट्रोक चौड़ाई |
| `cycle_rate` | `float` | `0.5` | चक्रण गति गुणक |
| `back_and_forth` | `bool` | `True` | `True` आगे-पीछे खींचता है, `False` एक ही दिशा में चक्रण करता है |
| `draw_rate_func` / `fade_rate_func` | `RateFunction` | `smooth` | खींचने / फीका करने के लिए rate function |
| `**kwargs` | … | — | `VGroup` पैरामीटर |

> **रिटर्न**: एक `AnimatedBoundary` इंस्टेंस (यह एक `VGroup` है; बस इसे `self.add(...)` करें)।

त्वरित शुरुआत:

```python
text = Text("So shiny!")
boundary = AnimatedBoundary(text, colors=[RED, GREEN, BLUE], cycle_rate=3)
self.add(text, boundary)
win.play(Wait(2))
```

#### उदाहरण: 12.1 यूटिलिटी / TracedPath / AnimatedBoundary मद-दर-मद

इस पृष्ठ की तैयार क्लिप क्रम में always_redraw → always/f_always → always_shift/always_rotate → turn_animation_into_updater/cycle_animation → TracedPath → AnimatedBoundary के अनुसार एक-एक खंड प्रदर्शित करती है, जिसमें स्क्रीन पर प्रत्येक पैरामीटर लेबल है।

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PI,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    AnimatedBoundary,
    ApplyWave,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    TracedPath,
    Triangle,
    ValueTracker,
    VGroup,
    Write,
    always,
    always_redraw,
    always_rotate,
    always_shift,
    cycle_animation,
    f_always,
    linear,
    smooth,
    turn_animation_into_updater,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  फ़ाइल के अंत में __main__ द्वारा उपयोग किया जाता है


class Page_01b_Updater_Tools(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w=1280 / h=720 / hidden=True
        win.scene = self                          # पैरामीटर win.scene

        title = Text("Update utils 12.1 / TracedPath / AnimatedBoundary",
                     font_size=34, color=GREEN).to_edge(UP)   #title केवल ASCII प्रयोग करता है: दो-इंजन फ़ॉन्ट फ़ॉलबैक अधिक स्थिर है
        win.play(Write(title), run_time=1.5)

        # —— चरण 1: always_redraw(func) —— हर फ़्रेम पर func() से वस्तु पुनः जनरेट करें ——
        s1a = Text("alpha = ValueTracker(0)", font_size=28, color=GREY_B)
        s1b = Text("dot = always_redraw(lambda: Dot([2cos t, 2sin t-1, 0], BLUE))",
                   font_size=26, color=GREY_B)
        s1c = Text("win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        alpha = ValueTracker(0)
        dot = always_redraw(lambda: Dot(                    # पैरामीटर func: हर फ़्रेम पर पुनः जनरेट होता है ✓
            [np.cos(alpha.get_value()) * 2,
             np.sin(alpha.get_value()) * 2 - 1.2, 0], color=BLUE))
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.9)
        self.add(dot)
        win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)
        win.play(FadeOut(sig1), FadeOut(dot), run_time=0.9)

        # —— चरण 2: always / f_always —— हर फ़्रेम पर बाउंड मेथड कॉल करें / हर फ़्रेम पर आर्ग्युमेंट पुनः मूल्यांकित करें ——
        s2a = Text("always(sq.next_to, dot2, DOWN)", font_size=30, color=GREY_B)
        s2b = Text("f_always(lbl.next_to, dot2.get_center, direction=UP)", font_size=28, color=GREY_B)
        s2c = Text("win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot2 = Dot(radius=0.1, color=RED).next_to(sig2, DOWN, buff=0.9).shift(LEFT * 2.5)
        sq = Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.7)
        lbl = Text("f_always", font_size=30, color=ORANGE)
        always(sq.next_to, dot2, DOWN)                      # पैरामीटर method(*args): निश्चित आर्ग्युमेंट, हर फ़्रेम पर कॉल ✓
        f_always(lbl.next_to, dot2.get_center, direction=UP)  # पैरामीटर method(*generator functions): हर फ़्रेम पर पुनः मूल्यांकित ✓
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.9)
        self.add(dot2, sq, lbl)
        win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)
        sq.clear_updaters()
        lbl.clear_updaters()
        win.play(FadeOut(sig2), FadeOut(dot2), FadeOut(sq), FadeOut(lbl), run_time=0.9)

        # —— चरण 3: always_shift / always_rotate —— कोई play नहीं, समय के साथ स्वतः बदलता है ——
        s3a = Text("always_shift(tri, direction=UP, rate=0.9)", font_size=30, color=GREY_B)
        s3b = Text("always_rotate(tri, rate=PI)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        tri = Triangle().set_fill(GREEN, 0.7).set_stroke(GREEN, width=4)
        tri.next_to(sig3, DOWN, buff=0.8).shift(LEFT * 3 + DOWN * 0.8)
        always_shift(tri, direction=UP, rate=0.9)           # पैरामीटर direction=UP / rate=0.9 ✓
        always_rotate(tri, rate=PI)                         # पैरामीटर rate=PI ✓ (डिफ़ॉल्ट 20*DEGREES)
        win.play(FadeIn(sig3, shift=DOWN), run_time=0.9)
        self.add(tri)
        win.play(Wait(2.4))
        tri.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(tri), run_time=0.9)

        # —— चरण 4: turn_animation_into_updater / cycle_animation ——
        s4a = Text("turn_animation_into_updater(Write(words), cycle=False, delay=0.3)",
                   font_size=24, color=GREY_B)
        s4b = Text("cycle_animation(ApplyWave(wave, amplitude=0.3, ripples=2))",
                   font_size=26, color=GREY_B)
        s4c = Text("win.play(Wait(3.2))", font_size=26, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        words = Text("Welcome", font_size=46, color=YELLOW).next_to(sig4, DOWN, buff=0.9).shift(LEFT * 3)
        wave = Text("wave", font_size=46, color=BLUE).next_to(sig4, DOWN, buff=0.9).shift(RIGHT * 3)
        turn_animation_into_updater(                        # पैरामीटर animation ✓
            Write(words, run_time=2.0), cycle=False, delay=0.3)   # पैरामीटर cycle=False / delay=0.3 ✓
        cycle_animation(                                    # पैरामीटर animation ✓ (= turn_animation_into_updater(cycle=True))
            ApplyWave(wave, amplitude=0.3, ripples=2, run_time=1.7))
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.9)
        self.add(words, wave)
        win.play(Wait(3.2))                                 # एनिमेशन स्वयं नहीं चलाया जाता; updater समय के साथ आगे बढ़ता है
        wave.clear_updaters()
        win.play(FadeOut(sig4), FadeOut(words), FadeOut(wave), run_time=0.9)

        # —— चरण 5: TracedPath(traced_point_func, stroke_width, stroke_color,
        #                      dissipating_time) —— किसी बिंदु के पथ को रिकॉर्ड करके उसे रेखा के रूप में खींचें ——
        s5a = Text("trace = TracedPath(circ.get_start, stroke_width=5,", font_size=26, color=GREY_B)
        s5b = Text("                     stroke_color=YELLOW, dissipating_time=0.6)", font_size=24, color=GREY_B)
        s5c = Text("group.add_updater(lambda m: m.rotate(-0.3))", font_size=28, color=GREY_B)
        s5d = Text("win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig5 = VGroup(s5a, s5b, s5c, s5d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        circ = Circle(radius=0.7, color=RED, stroke_width=4).next_to(sig5, DOWN, buff=0.5)
        dot5 = Dot(radius=0.08, color=RED).move_to(circ.get_start())
        group = VGroup(circ, dot5)
        group.add_updater(lambda m: m.rotate(-0.3))
        trace = TracedPath(                                 # पैरामीटर traced_point_func ✓
            circ.get_start,
            stroke_width=5,                                 # पैरामीटर stroke_width=5 ✓ (डिफ़ॉल्ट 2)
            stroke_color=YELLOW,                            # पैरामीटर stroke_color=YELLOW ✓ (डिफ़ॉल्ट WHITE)
            dissipating_time=0.6,                           # पैरामीटर dissipating_time=0.6 ✓ (ट्रेल क्षय होता है)
        )
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.9)
        self.add(trace, group)
        win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)
        group.clear_updaters()
        win.play(FadeOut(sig5), FadeOut(trace), FadeOut(group), run_time=0.9)

        # —— चरण 6: AnimatedBoundary(vmobject, colors, max_stroke_width, cycle_rate,
        #                             back_and_forth, draw/fade_rate_func) ——
        s6a = Text("AnimatedBoundary(txt, colors=[RED, GREEN, BLUE],", font_size=28, color=GREY_B)
        s6b = Text("    max_stroke_width=4, cycle_rate=3, back_and_forth=True,",
                   font_size=26, color=GREY_B)
        s6c = Text("    draw_rate_func=smooth, fade_rate_func=smooth)",
                   font_size=26, color=GREY_B)
        sig6 = VGroup(s6a, s6b, s6c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        txt = Text("So shiny!", font_size=46, color=GREEN).next_to(sig6, DOWN, buff=1.0)
        boundary = AnimatedBoundary(                        # पैरामीटर vmobject ✓
            txt,
            colors=[RED, GREEN, BLUE],                      # पैरामीटर colors ✓ (डिफ़ॉल्ट [BLUE_D, BLUE_B, BLUE_E, GREY_BROWN])
            max_stroke_width=4,                             # पैरामीटर max_stroke_width=4 ✓ (डिफ़ॉल्ट 3)
            cycle_rate=3,                                   # पैरामीटर cycle_rate=3 ✓ (डिफ़ॉल्ट 0.5)
            back_and_forth=True,                            # पैरामीटर back_and_forth=True ✓ (आगे-पीछे खींचता है)
            draw_rate_func=smooth,                          # पैरामीटर draw_rate_func=smooth ✓
            fade_rate_func=smooth,                          # पैरामीटर fade_rate_func=smooth ✓
        )
        win.play(FadeIn(sig6, shift=DOWN), run_time=0.9)
        self.add(txt, boundary)
        win.play(Wait(2.4))
        win.play(FadeOut(sig6), FadeOut(txt), FadeOut(boundary), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Updater_Tools,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Updater-Tools.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

यह कोड क्या करता है: "यह play के बिना भी चलता है" के छह खंड।

- खंड 1: `always_redraw` `ValueTracker` कोण से हर फ़्रेम पर एक नीला बिंदु पुनः जनरेट करता है; `alpha` को 0 से π तक बढ़ाएँ और बिंदु को एक चाप के अनुदिश दौड़ते देखें।
- खंड 2: `always` एक नारंगी वर्ग को हर फ़्रेम पर `next_to(लाल बिंदु, DOWN)` चलाता है; `f_always` लेबल को **पुनः मूल्यांकित** किए गए `dot2.get_center` का उपयोग करके लाल बिंदु से चिपकाए रखता है। लाल बिंदु 5 इकाई दाईं ओर चलता है।
- खंड 3: `always_shift` + `always_rotate` एक त्रिभुज को एक साथ ऊपर उठाते और घुमाते हैं; आप केवल `Wait(1.5)` करते हैं और समय स्वयं आगे बढ़ता है।
- खंड 4: `turn_animation_into_updater(Write(...))` 0.3 सेकंड की देरी के बाद "Welcome" को स्वतः लिखता है, और `cycle_animation(ApplyWave(...))` एक तरंग को अनंत लूप में चलाता है; `Wait(2.0)` के दौरान केवल updater चलते हैं।
- खंड 5: `TracedPath` घूमते वृत्त के प्रारंभ बिंदु की प्रक्षेपवक्र को एक पीले ट्रेल के रूप में खींचता है (`dissipating_time=0.6`; जैसे-जैसे खिंचता है वैसे-वैसे क्षय होता है)।
- खंड 6: `AnimatedBoundary` "So shiny!" को लाल/हरा/नीला चक्रण करने वाली आगे-पीछे की सीमा में लपेटता है।

प्रत्येक खंड मंच साफ़ करने से पहले `clear_updaters()` के साथ समाप्त होता है, ताकि कोई updater अगले खंड में जीवित न रहे।

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01b-Updater-Tools.mp4" controls width="560"></video>

> नोट:
>
> - ये "स्वतः बदलने वाली" वस्तुएँ केवल इसलिए चलती हैं क्योंकि **दृश्य समय आगे बढ़ता है**। RTM में समय बहने देने के लिए आपको `win.play(Wait(...))` (या कोई अन्य play) चाहिए; केवल `self.add` करके प्रतीक्षा करने से कुछ नहीं होता।
> - `turn_animation_into_updater` / `cycle_animation` अब RTM की अपनी एनिमेशन क्लास से जोड़े गए हैं (`t = origin + alpha*run_time` सामान्यीकृत ड्राइविंग, अंत में हटा दिया जाता है; manim एनिमेशन अब भी अपने मूल फ़ंक्शन से गुज़रते हैं), और दोनों स्रोत दिए जा सकते हैं; इस पृष्ठ के उदाहरण manim की मूल क्लास के साथ ही हैं (डेमो पुनः रेंडर नहीं किया गया)।
> - `always`/`f_always` की `method` किसी mobject की **बाउंड मेथड** होनी चाहिए।
> - खंड बदलने से पहले `clear_updaters()` याद रखें, अन्यथा वस्तु पुराने updater द्वारा लगातार खींची जाती रहेगी।

इन्हें भी देखें: [Updater एनिमेशन](01-Updater-एनिमेशन-और-updater-टूल्स-UpdateFromFunc-और-इसके-साथी.md) · [Updaters (Mobject मेथड)](../../02-Mobject/08-Updaters-Mobject-पर-मेथड्स.md) · [Updater यूटिलिटी फ़ंक्शन (Mobject)](../../02-Mobject/08b-Updater-उपयोगिताएँ-मॉड्यूल-स्तर.md)
