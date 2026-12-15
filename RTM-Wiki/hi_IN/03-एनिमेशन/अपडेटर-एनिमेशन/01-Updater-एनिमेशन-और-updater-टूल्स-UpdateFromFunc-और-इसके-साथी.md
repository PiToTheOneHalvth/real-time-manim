# Updater एनिमेशन और updater टूल्स: UpdateFromFunc और इसके साथी

तीनों एनिमेशन क्लास प्लेबैक के दौरान प्रति-फ़्रेम कॉलबैक के साथ ऑब्जेक्ट की स्थिति को ड्राइव करती हैं।

ये manim के अपने `animation/updaters/update.py` से आते हैं — ये RTM की `vulkan_bind` एक्सपोर्ट सूची में नहीं हैं, लेकिन RTM के रेंडर हुक्स हमेशा की तरह संभाल लेते हैं। रेंडर और सत्यापित; दोनों इंजन फ़्रेम-दर-फ़्रेम मेल खाते हैं।

12.1 updater उपयोगिता फ़ंक्शंस और स्वतः बदलने वाले ऑब्जेक्ट्स के लिए, देखें [01b-Updater-यूटिलिटी-फ़ंक्शन-और-स्वतः-बदलने-वाली-वस्तुएँ-12.1-changing.py](01b-Updater-यूटिलिटी-फ़ंक्शन-और-स्वतः-बदलने-वाली-वस्तुएँ-12.1-changing.py.md)।

## पैरामीटर

### `UpdateFromFunc`

```python
UpdateFromFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

प्लेबैक के दौरान यह ऑब्जेक्ट की स्थिति को ड्राइव करने के लिए **हर फ़्रेम में `update_function(mobject)` कॉल करता है**; "एक ऑब्जेक्ट की स्थिति किसी दूसरे चलते ऑब्जेक्ट पर निर्भर हो" के लिए उपयुक्त (उदाहरण के लिए, एक रेखा जो हमेशा दो चलते डॉट्स को जोड़ती है)।

इसका `rate_func` फ़ंक्शन को पास नहीं किया जाता; यह क्या करता है यह फ़ंक्शन पर ही निर्भर है। **इनहेरिट करता है** `UpdateFromFunc(Animation)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | ड्राइव किया जा रहा ऑब्जेक्ट |
| `update_function` | `Callable[[Mobject], Any]` | — | हर फ़्रेम में कॉल होता है; आर्ग्युमेंट वही mobject है |
| `suspend_mobject_updating` | `bool` | `False` | इसके अपने updater को सस्पेंड करना है या नहीं (**`False` रखें** ताकि यह इस एनिमेशन के साथ सह-अस्तित्व में रह सके) |
| `**kwargs` | … | — | सामान्य `Animation` पैरामीटर (`run_time` स्पष्ट रूप से देना होगा, अन्यथा 1 सेकंड के बाद कॉल करना बंद कर देता है) |

> **रिटर्न**: एक `UpdateFromFunc` इंस्टेंस।

त्वरित शुरुआत:

```python
dot = Dot()
label = Text("hi").next_to(dot, UP)
self.add(dot, label)
win.play(dot.animate.shift(RIGHT * 3),
          UpdateFromFunc(label, lambda l: l.next_to(dot, UP), run_time=3),
          rate_func=linear)
```

### `UpdateFromAlphaFunc`

```python
UpdateFromAlphaFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

ऊपर जैसा ही, लेकिन कॉलबैक को एक अतिरिक्त **प्रगति आर्ग्युमेंट** मिलता है: `update_function(mobject, rate_func(alpha))`। `alpha` 0 से 1 तक मोनोटोनिक रूप से आगे बढ़ता है, "प्रगति के अनुसार किसी स्थिति तक इंटरपोलेट करने" के लिए उपयुक्त। **इनहेरिट करता है** `UpdateFromAlphaFunc(UpdateFromFunc)` — **इसका अपना `__init__` नहीं है**; यह केवल इंटरपोलेशन का तरीका ओवरराइड करता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | ड्राइव किया जा रहा ऑब्जेक्ट |
| `update_function` | `Callable[[Mobject, float], Any]` | — | दूसरा आर्ग्युमेंट `rate_func` के बाद की प्रगति है |
| `suspend_mobject_updating` | `bool` | `False` | इनबिल्ट updater को सस्पेंड करना है या नहीं |
| `**kwargs` | … | — | सामान्य `Animation` पैरामीटर |

> **रिटर्न**: एक `UpdateFromAlphaFunc` इंस्टेंस।

त्वरित शुरुआत:

```python
sq = Square()
self.add(sq)
win.play(UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a), run_time=2))
```

### `MaintainPositionRelativeTo`

```python
MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs)
```

प्लेबैक के दौरान यह `mobject` और `tracked_mobject` के बीच **शुरुआत में सापेक्ष विस्थापन** को अपरिवर्तित रखता है: जब बाद वाला चलता है, तो पहला उसका अनुसरण करता है। कोई डॉकस्ट्रिंग नहीं; स्रोत से संकलित। **इनहेरिट करता है** `MaintainPositionRelativeTo(Animation)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | अनुसरण करने वाला |
| `tracked_mobject` | `Mobject` | — | जिसका अनुसरण किया जा रहा है |
| `**kwargs` | … | — | सामान्य `Animation` पैरामीटर |

> **रिटर्न**: एक `MaintainPositionRelativeTo` इंस्टेंस।

त्वरित शुरुआत:

```python
a, b = Dot(LEFT * 2), Dot(RIGHT * 2)
self.add(a, b)
win.play(a.animate.shift(UP * 2), MaintainPositionRelativeTo(b, a, run_time=2))
```

#### उदाहरण: UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo को एक-एक करके

इस पेज के लिए तैयार क्लिप क्रम UpdateFromFunc → UpdateFromAlphaFunc → MaintainPositionRelativeTo में प्रत्येक के लिए एक खंड दिखाती है, और हर पैरामीटर स्क्रीन पर लेबल किया गया है।

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    UpdateFromAlphaFunc,
    UpdateFromFunc,
    MaintainPositionRelativeTo,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  फ़ाइल के अंत में __main__ द्वारा उपयोग किया जाता है


class Page_01_Updater_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w=1280 / h=720 / hidden=True
        win.scene = self                          # पैरामीटर win.scene

        title = Text("UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo",
                     font_size=24, color=GREEN).to_edge(UP)   # title केवल ASCII उपयोग करता है: दो-इंजन फ़ॉन्ट फ़ॉलबैक अधिक स्थिर है
        win.play(Write(title), run_time=1.5)

        # —— चरण 1: UpdateFromFunc(mobject, update_function, suspend..., run_time) ——
        s1a = Text("UpdateFromFunc(label, lambda l: l.next_to(dot, UP),",
                   font_size=28, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=RED).next_to(sig1, DOWN, buff=1.1).shift(LEFT * 3.5)
        label = Text("hi", font_size=40, color=RED).next_to(dot, UP, buff=0.3)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(dot, label)
        win.play(                                    # पैरामीटर mobject=dot + हर फ़्रेम में label को ड्राइव करता है
            dot.animate.shift(RIGHT * 7),
            UpdateFromFunc(
                label,                               # पैरामीटर mobject ✓
                lambda l: l.next_to(dot, UP),        # पैरामीटर update_function ✓ (हर फ़्रेम में कॉल होता है)
                suspend_mobject_updating=False,      # पैरामीटर suspend_mobject_updating=False ✓
                run_time=3.7,                        # पैरामीटर **kwargs: run_time=2.4 ✓ (स्पष्ट रूप से देना होगा)
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig1), FadeOut(dot), FadeOut(label), run_time=1.0)

        # —— चरण 2: UpdateFromAlphaFunc(mobject, update_function, ...) ——
        s2a = Text("UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a),",
                   font_size=26, color=GREY_B)
        s2b = Text("    suspend_mobject_updating=False, run_time=3.2)",
                   font_size=26, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=2.0, color=GREEN).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(sq)
        win.play(
            UpdateFromAlphaFunc(
                sq,                                   # पैरामीटर mobject ✓
                lambda m, a: m.set_fill(RED, opacity=a),   # पैरामीटर update_function ✓ (एक अतिरिक्त प्रगति आर्ग्युमेंट प्राप्त करता है)
                suspend_mobject_updating=False,       # पैरामीटर suspend_mobject_updating=False ✓
                run_time=3.2,                         # पैरामीटर **kwargs: run_time=2.0 ✓
            ),
        )
        win.play(FadeOut(sig2), FadeOut(sq), run_time=1.0)

        # —— चरण 3: MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs) ——
        s3a = Text("MaintainPositionRelativeTo(b, a, run_time=3.4)",
                   font_size=30, color=GREY_B)
        sig3 = s3a.next_to(title, DOWN, buff=0.4)
        a = Dot(radius=0.14, color=GREEN).next_to(sig3, DOWN, buff=1.1).shift(LEFT * 2)
        b = Dot(radius=0.14, color=PURPLE).next_to(a, RIGHT, buff=1.2)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(a, b)
        win.play(                                    # पैरामीटर mobject=b / tracked_mobject=a
            a.animate.shift(RIGHT * 2.5 + DOWN * 0.9),
            MaintainPositionRelativeTo(
                b,                                   # पैरामीटर mobject (अनुसरण करने वाला) ✓
                a,                                   # पैरामीटर tracked_mobject (जिसका अनुसरण किया जाता है) ✓
                run_time=3.4,                        # पैरामीटर **kwargs: run_time=2.2 ✓
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig3), FadeOut(a), FadeOut(b), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Updater_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Updater-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

यह कोड क्या करता है: तीनों खंड "प्रति-फ़्रेम कॉलबैक" हैं।

- खंड 1: एक लाल डॉट बाएँ से दाएँ 7 यूनिट चलता है, और `UpdateFromFunc` "hi" लेबल को हर फ़्रेम में `next_to(dot, UP)` फिर से चलवाता है ताकि वह डॉट से चिपका रहे — कॉलबैक को केवल ऑब्जेक्ट मिलता है; यह क्या करता है यह उसी पर निर्भर है।
- खंड 2: एक हरा वर्ग `UpdateFromAlphaFunc` का उपयोग करके प्रगति `a` के अनुसार अपना फ़िल लाल करता है (`opacity=a` पारदर्शी से ठोस तक फ़ेड इन करता है)।
- खंड 3: एक हरा डॉट चलता है, और एक बैंगनी डॉट `MaintainPositionRelativeTo` के साथ उसका अनुसरण करता है, शुरुआती सापेक्ष विस्थापन बनाए रखते हुए।

तीनों कॉलबैक `suspend_mobject_updating=False` का उपयोग करते हैं, ऑब्जेक्ट्स के इनबिल्ट updater के साथ सह-अस्तित्व में रहते हुए।

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01-Updater-Animations.mp4" controls width="560"></video>

> नोट:
>
> - `UpdateFromFunc` का `run_time` **स्पष्ट रूप से देना होगा**। यदि नहीं दिया, तो 1 सेकंड का आंतरिक डिफ़ॉल्ट कॉलबैक को कॉल करना बंद कर देता है और आपका ऑब्जेक्ट बीच में रुक जाता है।
> - `suspend_mobject_updating` को `False` पर रखें। `True` पास करने से ऑब्जेक्ट का अपना updater भी सस्पेंड हो जाता है, जिससे "प्रति-फ़्रेम ड्राइविंग" टूट जाती है।
> - `UpdateFromAlphaFunc` के कॉलबैक को एक अतिरिक्त प्रगति आर्ग्युमेंट मिलता है (जो पहले से `rate_func` द्वारा प्रोसेस किया गया होता है); गलत सिग्नेचर पहले ही फ़्रेम में एरर देता है।

इन्हें भी देखें: [Updater उपयोगिता फ़ंक्शंस और स्वतः बदलने वाले ऑब्जेक्ट्स](01b-Updater-यूटिलिटी-फ़ंक्शन-और-स्वतः-बदलने-वाली-वस्तुएँ-12.1-changing.py.md) · [Updaters (Mobject मेथड्स)](../../02-Mobject/08-Updaters-Mobject-पर-मेथड्स.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-एनिमेट-किए-जा-सकने-वाली-संख्याएँ.md)
