# स्वैपिंग / कॉपी ट्रांसफ़ॉर्म

यह पृष्ठ तीन प्रकार के ट्रांसफ़ॉर्म को कवर करता है:

- "कॉपी" ट्रांसफ़ॉर्म, जो मूल को अक्षुण्ण रखता है (`TransformFromCopy`)
- `ClockwiseTransform` / `CounterclockwiseTransform`, जो दो ऑब्जेक्ट्स को एक चाप के अनुदिश स्वैप करते हैं
- `CyclicReplace` / `Swap`, जो कई ऑब्जेक्ट्स को एक-दूसरे के स्लॉट में घुमाते हैं

## पैरामीटर

### TransformFromCopy

```python
TransformFromCopy(mobject, target_mobject, **kwargs)
```

**मूल को अचल छोड़ता है** और `target_mobject` को पहले मूल के आकार से संरेखित करता है, फिर उसे उसके अपने आकार और स्थिति में वापस इंटरपोल करता है; दृश्य रूप से यह "मूल से एक कॉपी विकसित होती हुई" दिखता है। जो लक्ष्य ऑब्जेक्ट दृश्य में नहीं है, वह स्वचालित रूप से जोड़ दिया जाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (required) | स्रोत ऑब्जेक्ट, **अपरिवर्तित छोड़ा गया** |
| `target_mobject` | `Mobject` | — (required) | लक्ष्य ऑब्जेक्ट; इसे दृश्य में जोड़ा जाता है और मॉर्फ किया जाता है |
| `**kwargs` | … | — | सामान्य `Transform`/`Animation` पैरामीटर |

> **रिटर्न करता है**: एक `TransformFromCopy` इंस्टेंस (`TransformFromCopy(Transform)` का उपवर्ग)।

### ClockwiseTransform / CounterclockwiseTransform

```python
ClockwiseTransform(mobject, target_mobject, path_arc=-np.pi, **kwargs)
CounterclockwiseTransform(mobject, target_mobject, path_arc=np.pi, **kwargs)
```

बिंदुओं को **घड़ी की दिशा में / घड़ी की दिशा के विपरीत आधे चाप** के अनुदिश लक्ष्य स्थिति तक ले जाने के लिए बाध्य करता है (डिफ़ॉल्ट चाप कोण `-π` / `+π`), ताकि दो ऑब्जेक्ट सीधी रेखा में एक-दूसरे को पार करने के बजाय "चारों ओर से स्वैप" हों। दोनों बिल्कुल समान पैरामीटर लेते हैं; केवल `path_arc` का डिफ़ॉल्ट अलग है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (required) | स्रोत ऑब्जेक्ट |
| `target_mobject` | `Mobject` | — (required) | लक्ष्य ऑब्जेक्ट |
| `path_arc` | `float` | Clockwise `-np.pi` / Counterclockwise `+np.pi` | चाप कोण; बदला जा सकता है |
| `**kwargs` | … | — | `Transform` (`path_func`, `path_arc_axis`, `path_arc_centers`, `replace_mobject_with_target_in_scene`) और सामान्य `Animation` पैरामीटर |

> **रिटर्न करता है**: संबंधित क्लास का एक इंस्टेंस (दोनों `Transform` के उपवर्ग हैं)।

### CyclicReplace / Swap

```python
CyclicReplace(*mobjects, path_arc=90 * DEGREES, **kwargs)
Swap(*mobjects, path_arc=90 * DEGREES, **kwargs)
```

कई ऑब्जेक्ट्स को **एक-दूसरे के स्लॉट में घूमते हुए** ले जाता है: पहला दूसरे की स्थिति में, दूसरा तीसरे की … और अंतिम पहले की स्थिति में, डिफ़ॉल्ट रूप से 90° चाप के अनुदिश; दो ऑब्जेक्ट्स के साथ यह बस एक "स्वैप" है। `Swap` का अपना कोई कंस्ट्रक्टर नहीं है — यह उसी चीज़ का सरल नाम है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*mobjects` | `Group`/`VGroup` or several `Mobject`s | — (required) | यदि एक ही `Group` पास किया जाता है तो उसे सीधे उपयोग किया जाता है, अन्यथा कोड आंतरिक रूप से `Group(*mobjects)` बनाता है |
| `path_arc` | `float` | `90 * DEGREES` | वह चाप कोण जिसका अनुसरण घूर्णन करता है |
| `**kwargs` | … | — | सामान्य `Transform`/`Animation` पैरामीटर |

> **रिटर्न करता है**: संबंधित क्लास का एक इंस्टेंस (`CyclicReplace(Transform)`, `Swap(CyclicReplace)`).

## उदाहरण

#### उदाहरण: TransformFromCopy / ClockwiseTransform / CounterclockwiseTransform / CyclicReplace / Swap

पृष्ठ-विशिष्ट उदाहरण (`../../../en_US/03-Animations/Transforms/assets/RTM code/04-Swapping-and-Copy-Transforms.py`):

- `Swap` दो अक्षरों को गैर-डिफ़ॉल्ट `path_arc=180 * DEGREES` का उपयोग करके स्वैप करता है;
- `TransformFromCopy` MathTex सूत्रों का उपयोग यह दिखाने के लिए करता है कि मूल अपनी जगह पर रहता है;
- `Clockwise` / `Counterclockwise` दो बिंदुओं को ±π आधे-चापों के अनुदिश स्वैप करते हैं;
- `CyclicReplace` तीन संख्याओं को एक-दूसरे के स्लॉट में घुमाता है।

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    RED,
    YELLOW,
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    MathTex,
    Scene,
    Text,
    VGroup,
    smooth,
)
# नीचे की पाँच क्लासें RTM की एक्सपोर्ट सूची में नहीं हैं; उन्हें bundled ManimCE के साथ real_time_manim से इंपोर्ट करें; परीक्षण किया गया और काम करता है
from real_time_manim import (
    ClockwiseTransform,
    CounterclockwiseTransform,
    CyclicReplace,
    Swap,
    TransformFromCopy,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_04_Swapping_and_Copy_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w / h / hidden
        win.scene = self                          # पैरामीटर win.scene

        title = Text("Swapping / copy transforms", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # --- 1. Swap: दो ऑब्जेक्ट एक चाप के अनुदिश स्थान बदलते हैं ---
        lab1 = VGroup(
            Text("Swap(a, b, path_arc=180 * DEGREES,", font_size=30, color=GREY_B),
            Text("     run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        a = Text("A", font_size=52, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        b = Text("B", font_size=52, color=GREEN).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(a, b)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(Swap(a, b, path_arc=180 * DEGREES, run_time=1.2), run_time=1.2)   # पैरामीटर *mobjects / path_arc ✓
        # नोट: RTM में, self.add से दृश्य में जोड़े गए ऑब्जेक्ट्स को अलग-अलग FadeOut करना होता है
        #     (VGroup फ़ेड केवल win.play एनिमेशन द्वारा जोड़े गए सदस्यों को प्रभावित करता है), इसलिए यहाँ उन्हें एक-एक करके फ़ेड आउट किया गया है।
        win.play(FadeOut(lab1), FadeOut(a), FadeOut(b), run_time=0.5)

        # --- 2. TransformFromCopy: मूल बना रहता है, लक्ष्य उससे विकसित होता है ---
        lab2 = Text("TransformFromCopy(eq1, eq2, run_time=1.2, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        eq1 = MathTex("x = 1").move_to(LEFT * 3.2 + DOWN * 1.3)
        eq2 = MathTex("x^2 = 1").move_to(RIGHT * 3.2 + DOWN * 1.3)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(Write(eq1), run_time=0.6)
        win.play(TransformFromCopy(eq1, eq2, run_time=1.2, rate_func=smooth), run_time=1.2)   # पैरामीटर ✓ (मूल बना रहता है)
        win.play(FadeOut(lab2), FadeOut(eq1), FadeOut(eq2), run_time=0.5)

        # --- 3. ClockwiseTransform: बिंदु घड़ी की दिशा के आधे चाप के अनुदिश स्वैप होता है ---
        lab3 = Text("ClockwiseTransform(p, q.copy(), path_arc=-np.pi)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        p = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.3)
        q = Dot(radius=0.16, color=ORANGE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p, q)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        win.play(ClockwiseTransform(p, q.copy(), path_arc=-np.pi, run_time=1.2), run_time=1.2)   # पैरामीटर path_arc ✓
        win.play(FadeOut(lab3), FadeOut(p), FadeOut(q), run_time=0.5)

        # --- 4. CounterclockwiseTransform: घड़ी की दिशा के विपरीत आधे चाप के अनुदिश स्वैप ((3) की विपरीत दिशा) ---
        lab4 = VGroup(
            Text("CounterclockwiseTransform(p2, q2.copy(),", font_size=30, color=GREY_B),
            Text("                           path_arc=np.pi)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        p2 = Dot(radius=0.16, color=RED).move_to(LEFT * 3.2 + DOWN * 1.3)
        q2 = Dot(radius=0.16, color=PURPLE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p2, q2)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.4)
        win.play(CounterclockwiseTransform(p2, q2.copy(), path_arc=np.pi, run_time=1.2), run_time=1.2)   # पैरामीटर ✓
        win.play(FadeOut(lab4), FadeOut(p2), FadeOut(q2), run_time=0.5)

        # --- 5. CyclicReplace: तीन ऑब्जेक्ट एक-दूसरे के स्लॉट में घूमते हैं ---
        lab5 = VGroup(
            Text("CyclicReplace(c1, c2, c3,", font_size=30, color=GREY_B),
            Text("              path_arc=90 * DEGREES, run_time=1.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        c1 = Text("1", font_size=48, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        c2 = Text("2", font_size=48, color=GREEN).move_to(DOWN * 1.3)
        c3 = Text("3", font_size=48, color=ORANGE).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(c1, c2, c3)
        win.play(FadeIn(lab5, shift=DOWN), run_time=0.4)
        win.play(CyclicReplace(c1, c2, c3, path_arc=90 * DEGREES, run_time=1.4), run_time=1.4)   # पैरामीटर ✓

        win.play(FadeOut(title), FadeOut(lab5),
                 FadeOut(c1), FadeOut(c2), FadeOut(c3), run_time=0.6)
        win.close()                                 # पैरामीटर win.close()
```

यह कोड क्या करता है: पाँच खंड जो पाँच प्रकार के "स्वैप / कॉपी" दिखाते हैं।

- (1) `Swap(a, b, path_arc=180°)` A और B को आधे चाप के अनुदिश स्थान बदलवाता है।
- (2) `TransformFromCopy` मूल `x = 1` से "कॉपी" करता है और उससे `x^2 = 1` विकसित करता है, जबकि मूल बाईं ओर अपनी जगह पर बना रहता है।
- (3) (4) दो बिंदु घड़ी की दिशा / घड़ी की दिशा के विपरीत आधे चाप के अनुदिश उड़कर एक-दूसरे की स्थिति में जाते हैं (विपरीत दिशाएँ, सममित पथ)।
- (5) `CyclicReplace` 1 को 2 की स्थिति में, 2 को 3 की स्थिति में और 3 को वापस 1 की स्थिति में भेजता है, तीनों एक साथ 90° चाप के अनुदिश घूमते हैं।

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/04-Swapping-and-Copy-Transforms.mp4" controls width="560"></video>

> नोट: इन पाँच क्लासों में से कोई भी RTM की एक्सपोर्ट सूची में नहीं है; उन्हें बस `real_time_manim` से इंपोर्ट करें — परीक्षण में वे ठीक चलती हैं।
>
> उदाहरण में RTM पक्ष की दो चेतावनियाँ भी हैं:
>
> - `self.add` से दृश्य में जोड़े गए ऑब्जेक्ट्स को **प्रत्येक को अलग-अलग `FadeOut` करना होगा** (VGroup फ़ेड केवल `win.play` एनिमेशन द्वारा जोड़े गए सदस्यों को प्रभावित करता है; सीधे `self.add` से जोड़े गए ऑब्जेक्ट्स फ़ेड नहीं होंगे, भले ही आप उन्हें किसी एक में लपेट दें)।
> - `Clockwise` / `CounterclockwiseTransform` की चाप दिशा बदलने के लिए बस `path_arc` बदलें; उदाहरण दस्तावेज़ी डिफ़ॉल्ट ±π को स्पष्ट रूप से पास करता है ताकि चाप आँखों को दिखे।

इन्हें भी देखें: [कोर ट्रांसफ़ॉर्म](01-Transform-Core.md) · [कॉपी बनाम फ़ेड-थ्रू ट्रेड-ऑफ़, फ़ेड-थ्रू पृष्ठ देखें](05-Fade-Through-Transforms.md) · [Grow परिवार](../Growth/01-The-Grow-Family.md)