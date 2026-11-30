# ट्रांसफ़ॉर्म कोर: A को B में बदलें

एक ऑब्जेक्ट को दूसरे में इंटरपोलेट करने के तीन मुख्य तरीके हैं:

- पूरे-ऑब्जेक्ट का मॉर्फ `Transform`
- हैंड-ओवर वाला `ReplacementTransform`
- "पहले टारगेट बदलो, फिर play करो" वाला `MoveToTarget`

जिन तरीकों में टारगेट हाथ से नहीं लिखा जाता, उनके लिए [मेथड- और फ़ंक्शन-चालित ट्रांसफ़ॉर्म](02-Method-and-Function-Driven.md) देखें।

## पैरामीटर

### Transform

```python
Transform(mobject, target_mobject, path_func=None, path_arc=0, path_arc_axis=None,
          path_arc_centers=None, replace_mobject_with_target_in_scene=False, **kwargs)
```

`mobject` के पॉइंट सेट को `target_mobject` में **इंटरपोलेट** करता है (ज़रूरत पड़ने पर पॉइंट संख्या / सबऑब्जेक्ट अपने आप पैड हो जाते हैं)। पूरा होने पर `mobject` दृश्य में ही रहता है और दिखने में टारगेट जैसा हो चुका होता है; `target_mobject` डिफ़ॉल्ट रूप से दृश्य में नहीं जोड़ा जाता।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | वह स्रोत ऑब्जेक्ट जिसे मॉर्फ किया जा रहा है (उसी स्थान पर बदला जाता है) |
| `target_mobject` | `Mobject` | — (**आवश्यक, कोई डिफ़ॉल्ट नहीं**) | मॉर्फ का टारगेट। RTM के अपने `Transform` में इसे **स्पष्ट रूप से पास करना ही होगा** (यहाँ कोई `=None` डिफ़ॉल्ट नहीं है) |
| `path_func` | `Callable \| None` | `None` | एक कस्टम पाथ फ़ंक्शन `(start_pts, end_pts, alpha) -> pts`, देखें `manim.utils.paths` |
| `path_arc` | `float` | `0` | चाप कोण (रेडियन); `>0` वामावर्त होता है |
| `path_arc_axis` | `np.ndarray \| None` | `None` (→ `OUT`) | चाप घूर्णन अक्ष (3D में उपयोग होता है); `None` होने पर इसे अंदरूनी रूप से `[0,0,1]` माना जाता है |
| `path_arc_centers` | `Point3DLike \| None` | `None` | चाप केंद्र; यदि दिया गया हो और `path_func` न दिया गया हो, तो अपने आप एक `path_along_circles` पाथ बन जाता है |
| `replace_mobject_with_target_in_scene` | `bool` | `False` | `True`: पूरा होने पर `mobject` के बदले `target_mobject` रख दिया जाता है (टारगेट दृश्य में बना रहता है) |
| `**kwargs` | … | — | सामान्य `Animation` पैरामीटर (`run_time`, `rate_func`…) |

> **रिटर्न**: एक `Transform` इंस्टेंस (`Transform(Animation)` का सबक्लास)।

### ReplacementTransform

```python
ReplacementTransform(mobject, target_mobject, **kwargs)
```

`Transform` जैसा ही मॉर्फ, लेकिन `replace_mobject_with_target_in_scene` को `True` पर पिन किया गया है: **पूरा होने पर स्रोत ऑब्जेक्ट गायब हो जाता है और टारगेट दृश्य संभाल लेता है**। सूत्र-व्युत्पत्ति / अवधारणा-प्रतिस्थापन के लिए पहली पसंद।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | मॉर्फ का स्रोत ऑब्जेक्ट |
| `target_mobject` | `Mobject` | — (आवश्यक) | मॉर्फ का टारगेट; पूरा होने पर यह दृश्य में बना रहता है |
| `**kwargs` | … | — | सभी `Transform` को आगे भेजे जाते हैं (`path_arc`, `path_func`, `path_arc_centers`, `replace_mobject_with_target_in_scene` — इसे स्पष्ट रूप से पास करने पर डिफ़ॉल्ट `True` ओवरराइड हो जाता है — और सामान्य `Animation` पैरामीटर) |

> **रिटर्न**: एक `ReplacementTransform` इंस्टेंस (`ReplacementTransform(Transform)` का सबक्लास)।

### MoveToTarget

```python
MoveToTarget(mobject, **kwargs)
```

`mobject` को `mobject.target` में मॉर्फ करता है — यानी उस कॉपी में जिसे आपने `generate_target` के बाद हाथ से संशोधित किया था; `.animate` सिंटैक्स इसी का शॉर्टकट है।

**दोनों संस्करण तब विफल होते हैं जब `target` मौजूद न हो, लेकिन विफलता का तरीका अलग-अलग है**:

- ManimCE संस्करण कंस्ट्रक्शन के दौरान `ValueError` उठाता है।
- RTM का अपना संस्करण `hasattr(mobject, "target")` जाँचता है, और `Mobject` **के साथ एक `.target` एट्रिब्यूट पहले से आता है जिसका मान `None` होता है**। जब आपने `generate_target` नहीं बुलाया होता, तो यह `None` पढ़ता है, इसलिए कंस्ट्रक्शन तो कोई त्रुटि नहीं देता — लेकिन `begin` पर `AttributeError: 'NoneType' object has no attribute 'copy'` उठता है।

**play करने से पहले `generate_target` बुलाएँ** और दोनों संस्करण स्थिर रहते हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | आपको पहले `generate_target()` बुलाना होगा और `mobject.target` सेट करना होगा |
| `**kwargs` | … | — | सामान्य `Transform` / `Animation` पैरामीटर आगे भेजता है |

> **रिटर्न**: एक `MoveToTarget` इंस्टेंस (`MoveToTarget(Transform)` का सबक्लास)।

## उदाहरण

#### उदाहरण: Transform / ReplacementTransform / MoveToTarget

पेज-विशिष्ट उदाहरण (`../../../en_US/03-Animations/Transforms/assets/RTM code/01-Transform-Core.py`): `Transform` के `path_arc` चाप-पाथ और एक कस्टम `path_func` के लिए एक-एक खंड, `ReplacementTransform` के "स्रोत गायब, टारगेट संभालता है" के लिए एक खंड, और `MoveToTarget` के `generate_target()` प्रवाह के लिए एक खंड। स्रोत और टारगेट आकार / स्थिति / रंग में भिन्न हैं, ताकि आप हर चरण पर ठीक-ठीक देख सकें कि क्या बदल रहा है।

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    OUT,
    RIGHT,
    UP,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    MoveToTarget,
    ReplacementTransform,
    Transform,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


def arc_up(start_pts, end_pts, alpha):
    """Custom path_func: (start_pts, end_pts, alpha) -> pts; the points arc upward while interpolating."""
    pts = start_pts + (end_pts - start_pts) * alpha
    return pts + np.array([0.0, 1.1 * np.sin(np.pi * alpha), 0.0])


class Page_01_Transform_Core(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w / h / hidden
        win.scene = self                          # पैरामीटर win.scene

        title = Text("Transform core · turn A into B", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # --- 1. Transform: हर प्रलेखित पैरामीटर स्पष्ट रूप से पास किया गया; स्रोत और टारगेट आकार / स्थिति / रंग में भिन्न ---
        lab1 = VGroup(
            Text("Transform(sq, circ, path_arc=PI / 2,", font_size=30, color=GREY_B),
            Text("  path_func=None, path_arc_axis=OUT,", font_size=30, color=GREY_B),
            Text("  replace_mobject_with_target_in_scene=False)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        circ = Circle(radius=0.8, color=GREEN).set_fill(GREEN, 0.6).move_to(RIGHT * 2.8 + DOWN * 0.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(Create(sq), run_time=0.5)
        win.play(                                                    # पॉइंट-सेट इंटरपोलेशन के साथ एक चाप पाथ
            Transform(sq, circ,                                     # पैरामीटर mobject / target_mobject ✓
                      path_func=None,                               # पैरामीटर path_func=None ✓ (अगले चरण में कस्टम फ़ंक्शन आता है)
                      path_arc=PI / 2,                              # पैरामीटर path_arc ✓ (गैर-डिफ़ॉल्ट 0: 90° चाप का अनुसरण)
                      path_arc_axis=OUT,                            # पैरामीटर path_arc_axis ✓ (2D में सदैव z-अक्ष)
                      path_arc_centers=None,                        # पैरामीटर path_arc_centers ✓ ("Not demonstrated" देखें)
                      replace_mobject_with_target_in_scene=False,   # पैरामीटर ✓ (डिफ़ॉल्ट; पूरा होने पर स्रोत दृश्य में बना रहता है)
                      run_time=1.5),                                # पैरामीटर run_time / **kwargs ✓
            run_time=1.5,
        )
        win.play(FadeOut(VGroup(lab1, sq)), run_time=0.5)

        # --- 2. Transform का path_func: एक कस्टम इंटरपोलेशन पाथ ---
        lab2 = VGroup(
            Text("Transform(sq2, tri, path_func=arc_up,", font_size=30, color=GREY_B),
            Text("                      run_time=1.3)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        tri = Triangle(color=RED).scale(0.8).set_fill(RED, 0.6).move_to(RIGHT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(Create(sq2), run_time=0.5)
        win.play(                                     # इंटरपोलेट किए गए पॉइंट कस्टम पाथ पर ऊपर चढ़ते हैं, फिर नीचे उतरते हैं
            Transform(sq2, tri, path_func=arc_up, run_time=1.3),
            run_time=1.3,
        )
        win.play(FadeOut(VGroup(lab2, sq2)), run_time=0.5)

        # --- 3. ReplacementTransform: पूरा होने पर स्रोत गायब और टारगेट दृश्य संभाल लेता है ---
        lab3 = VGroup(
            Text("ReplacementTransform(left, right,", font_size=30, color=GREY_B),
            Text("                     run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        left = Text("left", font_size=44, color=BLUE).move_to(LEFT * 3.2 + DOWN * 1.2)
        right = Text("right", font_size=44, color=GREEN).move_to(RIGHT * 3.2 + DOWN * 1.2)
        self.add(left)                              # स्रोत ऑब्जेक्ट पहले दृश्य में डालें
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        win.play(ReplacementTransform(left, right, run_time=1.2), run_time=1.2)
        win.play(FadeOut(VGroup(lab3, right)), run_time=0.5)

        # --- 4. MoveToTarget: पहले generate_target() बुलाकर .target सेट करें, फिर play करें ---
        lab4 = VGroup(
            Text("sq3.generate_target(); sq3.target.shift(", font_size=30, color=GREY_B),
            Text("  RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)", font_size=30, color=GREY_B),
            Text("MoveToTarget(sq3, run_time=1.3)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq3 = Square(side_length=0.9, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.4 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.4)
        win.play(Create(sq3), run_time=0.5)
        sq3.generate_target()                       # पैरामीटर mobject.target ✓ (पहले टारगेट अवस्था सेट करें)
        sq3.target.shift(RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)
        win.play(MoveToTarget(sq3, run_time=1.3), run_time=1.3)

        win.play(FadeOut(VGroup(title, lab4, sq3)), run_time=0.6)
        win.close()                                 # पैरामीटर win.close()
```

यह कोड क्या करता है: चार खंड।

- पहला खंड एक नीले वर्ग को 90° चाप के साथ हरे वृत्त में मॉर्फ करता है (`path_arc=PI/2`; आकार / स्थिति / रंग तीनों बदलते हैं, और पूरा होने पर वर्ग वृत्त जैसा आकार लिए अपनी जगह पर बना रहता है)।
- दूसरा खंड कस्टम `path_func=arc_up` लगाता है: जैसे-जैसे वर्ग त्रिभुज में बदलता है, हर इंटरपोलेट किया गया पॉइंट ऊपर चढ़ता है और फिर नीचे उतरता है।
- तीसरा खंड `ReplacementTransform` से बाईं ओर के `left` टेक्स्ट को दाईं ओर के `right` टेक्स्ट में बदलता है — स्रोत बस गायब हो जाता है और टारगेट संभाल लेता है।
- चौथा खंड `generate_target()` बुलाकर टारगेट अवस्था सेट करता है (तीन इकाई दाईं ओर खिसकाएँ, 1.6 गुना स्केल, हरा फ़िल), फिर `MoveToTarget` एक ही बार में play करता है।

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/01-Transform-Core.mp4" controls width="560"></video>

> नोट: उदाहरण में `Transform` / `ReplacementTransform` / `MoveToTarget` / `Write` को `real_time_manim.vulkan_bind` से आयात किया गया है — इस कोर ट्रांसफ़ॉर्म समूह का RTM के पास अपना कार्यान्वयन है; `FadeIn` / `FadeOut` / `Create` और `Wait` (RTM संस्करण) भी `vulkan_bind` से आते हैं, जबकि सामान्य एनिमेशन क्लासेस `real_time_manim` से आती हैं।
>
> - `Transform` पूरा होने पर भी स्रोत ऑब्जेक्ट दृश्य में रहता है, बस अब वह टारगेट जैसा दिखता है।
> - "इसे बदल देना" वाला प्रभाव पाने के लिए या तो स्पष्ट रूप से `replace_mobject_with_target_in_scene=True` पास करें, या सीधे `ReplacementTransform` का उपयोग करें।

इन्हें भी देखें: [मेथड- और फ़ंक्शन-चालित ट्रांसफ़ॉर्म](02-Method-and-Function-Driven.md) · [स्वैपिंग / कॉपी ट्रांसफ़ॉर्म](04-Swapping-and-Copy-Transforms.md) · [फ़ेड-आउट / फ़ेड-इन ट्रांसफ़ॉर्म](05-Fade-Through-Transforms.md)