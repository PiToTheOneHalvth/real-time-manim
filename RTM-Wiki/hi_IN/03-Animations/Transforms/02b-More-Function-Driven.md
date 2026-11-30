# अधिक फ़ंक्शन-चालित रूपांतरण (केंद्र / सम्मिश्र / आव्यूह)

फ़ंक्शन-चालित परिवार की उन्नत प्रविष्टियाँ: केवल केंद्र बिंदु को हिलाकर पुनःस्थापित करना, सम्मिश्र फ़ंक्शन द्वारा कन्फ़ॉर्मल मैप, और आव्यूह द्वारा रैखिक रूपांतरण।

## पैरामीटर

### ApplyPointwiseFunctionToCenter

```python
ApplyPointwiseFunctionToCenter(function, mobject, **kwargs)
```

केवल **केंद्र बिंदु** पर `center -> center` फ़ंक्शन लागू करता है, फिर पूरी वस्तु को परिणाम पर `move_to` करता है — उन एनिमेशन के लिए अच्छा है जो आकृति बदले बिना "नियम से पुनःस्थापित" करते हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (आवश्यक) | केंद्र -> नया केंद्र |
| `mobject` | `Mobject` | — (आवश्यक) | रूपांतरित होने वाली वस्तु |
| `**kwargs` | … | — | `run_time=3.0` और सामान्य `Transform`/`Animation` पैरामीटर शामिल हैं |

> **लौटाता है**: एक `ApplyPointwiseFunctionToCenter` इंस्टेंस (`ApplyPointwiseFunctionToCenter(ApplyPointwiseFunction)` का उपवर्ग)।

### ApplyComplexFunction

```python
ApplyComplexFunction(function, mobject, **kwargs)
```

वस्तु के प्रत्येक बिंदु पर सम्मिश्र फ़ंक्शन `z -> f(z)` लागू करता है (आंतरिक रूप से `mobject.apply_complex_function` कॉल करता है); `exp`, घूर्णन और स्केलिंग जैसे कन्फ़ॉर्मल मैप के लिए अच्छा है। यह `log(f(1)).imag` से रोटेशन पथ चाप को स्वतः सेट भी करता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `function` | `Callable[[complex], complex]` | — (आवश्यक) | सम्मिश्र तल से सम्मिश्र तल तक एक मैप |
| `mobject` | `Mobject` | — (आवश्यक) | रूपांतरित होने वाली वस्तु |
| `**kwargs` | … | — | सामान्य `Transform`/`Animation` पैरामीटर |

> **लौटाता है**: एक `ApplyComplexFunction` इंस्टेंस (`ApplyComplexFunction(ApplyMethod)` ← `Transform` का उपवर्ग)।

### ApplyMatrix

```python
ApplyMatrix(matrix, mobject, about_point=ORIGIN, **kwargs)
```

वस्तु पर रैखिक रूपांतरण आव्यूह लागू करता है (`2x2` या `3x3`; `2x2` स्वतः `3x3` में पैड किया जाता है, अन्य आकार `ValueError("Matrix has bad dimensions")` उठाते हैं); शियर, स्ट्रेच और मिरर के लिए अच्छा है। सूत्र है `p' = (p - about_point) @ matrix.T + about_point`.

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list` | — (आवश्यक) | 2x2 या 3x3 रैखिक रूपांतरण आव्यूह |
| `mobject` | `Mobject` | — (आवश्यक) | रूपांतरित होने वाली वस्तु |
| `about_point` | `np.ndarray` | `ORIGIN` | रूपांतरण का मूल बिंदु |
| `**kwargs` | … | — | `run_time=3.0` और सामान्य `Transform`/`Animation` पैरामीटर शामिल हैं |

> **लौटाता है**: एक `ApplyMatrix` इंस्टेंस (`ApplyMatrix(ApplyPointwiseFunction)` का उपवर्ग)।

## उदाहरण

#### उदाहरण: ApplyPointwiseFunctionToCenter / ApplyComplexFunction / ApplyMatrix

पृष्ठ-विशिष्ट उदाहरण (`../../../en_US/03-Animations/Transforms/assets/RTM code/02b-More-Function-Driven.py`): प्रति कक्षा एक खंड, जिसमें `run_time` हमेशा स्पष्ट रूप से पास किया गया है:

- केंद्र पुनःस्थापन: `lambda c: c + UP * 2.2`, आकृति वहीं रहती है।
- सम्मिश्र फ़ंक्शन द्वारा कन्फ़ॉर्मल मैप: `lambda z: np.exp(z)`।
- 2x2 शियर आव्यूह: `[[1, 1], [0, 2 / 3]]` साथ ही गैर-डिफ़ॉल्ट एंकर `about_point=DOWN * 2.6`।

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    VGroup,
    Write,
)
# नीचे की तीन कक्षाएँ RTM की export सूची में नहीं हैं; इन्हें bundled ManimCE के साथ real_time_manim से आयात करें; परीक्षित और कार्यशील
# (ApplyPointwiseFunctionToCenter का __init__ आयात के समय real_time_manim.compat द्वारा ठीक किया जाता है)
from real_time_manim import ApplyComplexFunction, ApplyMatrix, ApplyPointwiseFunctionToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02b_More_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w / h / hidden
        win.scene = self                          # पैरामीटर win.scene

        title = Text("More function-driven transforms: centre / complex / matrix", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # --- 1. ApplyPointwiseFunctionToCenter: केवल केंद्र बिंदु बदलता है, आकृति वहीं रहती है ---
        lab1 = VGroup(
            Text("ApplyPointwiseFunctionToCenter(", font_size=30, color=GREY_B),
            Text("  lambda c: c + UP * 2.2, d, run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        d = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.0 + DOWN * 1.5)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(Create(d), run_time=0.4)
        win.play(                                   # दिए गए नियम से केंद्र को पुनःस्थापित किया जाता है
            ApplyPointwiseFunctionToCenter(lambda c: c + UP * 2.2, d,
                                           run_time=1.2),   # पैरामीटर run_time ✓ (डिफ़ॉल्ट 3.0)
            run_time=1.2,
        )
        win.play(FadeOut(VGroup(lab1, d)), run_time=0.5)

        # --- 2. ApplyComplexFunction: सम्मिश्र फ़ंक्शन द्वारा एक कन्फ़ॉर्मल मैप (ORIGIN के सापेक्ष) ---
        lab2 = VGroup(
            Text("ApplyComplexFunction(lambda z: np.exp(z),", font_size=30, color=GREY_B),
            Text("                     sq, run_time=1.5)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=2.2, color=GREEN).set_fill(GREEN, 0.5).move_to(ORIGIN + DOWN * 0.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(Create(sq), run_time=0.5)
        win.play(ApplyComplexFunction(lambda z: np.exp(z), sq,   # पैरामीटर function + mobject ✓
                                      run_time=1.5), run_time=1.5)
        win.play(FadeOut(VGroup(lab2, sq)), run_time=0.5)

        # --- 3. ApplyMatrix: कस्टम एंकर के चारों ओर 2x2 रैखिक रूपांतरण ---
        lab3 = VGroup(
            Text("ApplyMatrix([[1, 1], [0, 2 / 3]], txt,", font_size=30, color=GREY_B),
            Text("  about_point=DOWN * 2.6, run_time=1.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("Hello", font_size=48, color=BLUE).move_to(LEFT * 1.6 + DOWN * 1.0)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        win.play(Write(txt), run_time=0.6)
        win.play(                                   # p' = (p - about_point) @ matrix.T + about_point
            ApplyMatrix([[1, 1], [0, 2 / 3]], txt,   # पैरामीटर matrix ✓ (2x2 स्वतः 3x3 में पैड किया जाता है)
                        about_point=DOWN * 2.6,      # पैरामीटर about_point ✓ (गैर-डिफ़ॉल्ट ORIGIN)
                        run_time=1.4),               # पैरामीटर run_time ✓ (डिफ़ॉल्ट 3.0)
            run_time=1.4,
        )

        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=0.6)
        win.close()                                 # पैरामीटर win.close()
```

यह कोड क्या करता है: तीन खंड, प्रत्येक में एक प्रकार का "फ़ंक्शन-चालित" रूपांतरण।

- (1) पीले बिंदु का केंद्र नियम `c + UP * 2.2` से पुनःस्थापित होता है — बिंदु स्वयं स्केल या विकृत नहीं होता, वह पूरी तरह ऊपर की ओर अनुवादित होता है।
- (2) हरा वर्ग ORIGIN के सापेक्ष `exp(z)` कन्फ़ॉर्मल मैप से गुज़रता है: सीधे किनारे चापों में मुड़ जाते हैं और पूरी आकृति ऊपर तथा दाईं ओर फैल जाती है।
- (3) `Hello` पाठ शियर आव्यूह `[[1, 1], [0, 2/3]]` से रूपांतरित होता है — क्षैतिज रूप से दाईं ओर शियर, ऊर्ध्वाधर रूप से संपीड़ित — एंकर फ़्रेम के निचले हिस्से में (`about_point=DOWN * 2.6`) होने के कारण पाठ अपने केंद्र के बजाय अपने निचले भाग के चारों ओर शियर होता है।

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02b-More-Function-Driven.mp4" controls width="560"></video>

> नोट: इन तीनों में से कोई भी कक्षा RTM की export सूची में नहीं है; इन्हें बस `real_time_manim` से आयात करें।
>
> **ManimCE 0.21 में `ApplyPointwiseFunctionToCenter` के कंस्ट्रक्टर में एक अपस्ट्रीम बग है** (`super().__init__` `mobject` पास करने में विफल रहता है, इसलिए इसे सीधे उपयोग करने पर `TypeError` उठता है); `real_time_manim.compat` आयात होने पर RTM इसे स्वतः ठीक कर देता है — इसी कारण नमूना टिप्पणी में कहा गया है कि "आयात के समय real_time_manim.compat द्वारा ठीक किया जाता है"।
>
> `ApplyMatrix` केवल 2x2 / 3x3 स्वीकार करता है; कोई भी अन्य आकार `ValueError("Matrix has bad dimensions")` उठाता है।

प्रदर्शित नहीं: कोई नहीं — इस पृष्ठ पर तीनों कक्षाओं का प्रत्येक दृश्यमान पैरामीटर स्पष्ट रूप से दिखाया गया है।

इन्हें भी देखें: [विधि- और फ़ंक्शन-चालित रूपांतरण](02-Method-and-Function-Driven.md) · [कोर Transform](01-Transform-Core.md) · [स्थिति सहेजना / उसी स्थान पर शैली](03-Saving-State-and-Style-Transform.md)