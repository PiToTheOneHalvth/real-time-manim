# मेथड- और फ़ंक्शन-चालित रूपांतरण

लक्ष्य को हाथ से लिखने के बजाय, आप "किसी मेथड / फ़ंक्शन को कॉल करें" को सीधे एनिमेशन में बदल देते हैं: यह ऑब्जेक्ट की प्रति बनाता है, प्रति पर कॉल चलाता है, फिर मूल को उस पर इंटरपोलेट करता है। `Transform` ("पहले लक्ष्य सेट करें") की तुलना में एक कदम कम।

## पैरामीटर

### ApplyMethod

```python
ApplyMethod(method, *args, **kwargs)
```

"किसी mobject मेथड को कॉल करें" को एनिमेशन में बदलता है: आंतरिक रूप से यह ऑब्जेक्ट की प्रति बनाता है, लक्ष्य प्राप्त करने के लिए प्रति पर `method(*args)` चलाता है, फिर मूल को उस पर इंटरपोलेट करता है। **आपको एक bound method पास करना होगा, और मेथड को mobject लौटाना होगा**; `sq.shift(RIGHT)` (पहले से कॉल किया गया) लिखने पर `ValueError` उठता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `method` | `Callable` (एक bound method) | — (आवश्यक) | उदा. `sq.shift`, `sq.set_color`, `sq.rotate` |
| `*args` | any | — | मेथड को पास किए गए positional arguments; **अंतिम स्लॉट में एक dict हो सकता है**, जिसे मेथड के keyword arguments माना जाता है |
| `**kwargs` | … | — | `Transform`/`Animation` को फ़ॉरवर्ड किए जाते हैं (`run_time`, `rate_func`, `path_arc`…) |

> **लौटाता है**: एक `ApplyMethod` इंस्टेंस (`ApplyMethod(Transform)` का सबक्लास)।

### ApplyFunction

```python
ApplyFunction(function, mobject, **kwargs)
```

किसी भी **pure function** `mobject copy -> mobject` को एनिमेशन में बदलता है (`ApplyMethod` से अधिक स्वतंत्रता); यदि लौटाया गया मान `Mobject` नहीं है तो यह `TypeError` उठाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `function` | `Callable[[Mobject], Mobject]` | — (आवश्यक) | mobject की प्रति लेता है और एक नया mobject लौटाता है |
| `mobject` | `Mobject` | — (आवश्यक) | रूपांतरित किया जा रहा ऑब्जेक्ट |
| `**kwargs` | … | — | सामान्य `Transform`/`Animation` पैरामीटर |

> **लौटाता है**: एक `ApplyFunction` इंस्टेंस (`ApplyFunction(Transform)` का सबक्लास)।

### ApplyPointwiseFunction

```python
ApplyPointwiseFunction(function, mobject, run_time=3.0, **kwargs)
```

`point -> point` फ़ंक्शन को **हर बिंदु** पर लागू करता है (आंतरिक रूप से `mobject.apply_function` कॉल करता है), आकृतियों को वार्प / बेंड करने के लिए।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (आवश्यक) | निर्देशांक -> निर्देशांक |
| `mobject` | `Mobject` | — (आवश्यक) | रूपांतरित किया जा रहा ऑब्जेक्ट |
| `run_time` | `float` | `3.0` | अवधि (constant `DEFAULT_POINTWISE_FUNCTION_RUN_TIME`) |
| `**kwargs` | … | — | सामान्य `Transform`/`Animation` पैरामीटर |

> **लौटाता है**: एक `ApplyPointwiseFunction` इंस्टेंस (`ApplyPointwiseFunction(ApplyMethod)` का सबक्लास ← `Transform`)।

## उदाहरण

#### उदाहरण: ApplyMethod / ApplyFunction / ApplyPointwiseFunction

पेज-विशिष्ट उदाहरण (`../../../en_US/03-Animations/Transforms/assets/RTM code/02-Method-and-Function-Driven.py`) चार उपयोगों को कवर करता है:

- `ApplyMethod`, दो खंड: एक bound method + एक positional argument + `run_time` / `path_arc` / `rate_func` फ़ॉरवर्डिंग; अंतिम `*args` स्लॉट में एक dict, जो मेथड का keyword argument `{'about_edge': UP}` है।
- `ApplyPointwiseFunction`, एक खंड: बिंदु-दर-बिंदु तरंग में वार्पिंग, `run_time=1.5` डिफ़ॉल्ट 3.0 को ओवरराइड करता है।
- `ApplyFunction`, एक खंड: एक pure function, प्रति -> नया ऑब्जेक्ट।

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
)
# ApplyMethod / ApplyFunction / ApplyPointwiseFunction RTM की export सूची में नहीं हैं;
# इन्हें real_time_manim से import करें (= bundled native ManimCE संस्करण); परीक्षण किया गया और win.play उन्हें ठीक चलाता है
from real_time_manim import ApplyFunction, ApplyMethod, ApplyPointwiseFunction
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02_Method_and_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w / h / hidden
        win.scene = self                          # पैरामीटर win.scene

        title = Text("Method / function-driven transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        m = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 4.0 + DOWN * 1.2)

        # --- 1. ApplyMethod: एक bound method + एक positional argument + **kwargs ---
        lab1 = VGroup(
            Text("ApplyMethod(m.shift, RIGHT * 4.5,", font_size=30, color=GREY_B),
            Text("            run_time=1.1, path_arc=0.6)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(Create(m), run_time=0.5)
        win.play(                                   # "किसी मेथड को कॉल करना" एनिमेशन में बदला गया
            ApplyMethod(m.shift, RIGHT * 4.5,       # पैरामीटर method + *args ✓ (bound method + positional argument)
                        run_time=1.1,               # पैरामीटर run_time ✓
                        path_arc=0.6,               # पैरामीटर path_arc ✓ (**kwargs Transform को फ़ॉरवर्ड)
                        rate_func=smooth),          # पैरामीटर rate_func ✓
            run_time=1.1,
        )
        win.play(FadeOut(lab1), run_time=0.45)

        # --- 2. ApplyMethod: अंतिम *args स्लॉट में dict को मेथड के keyword arguments माना जाता है ---
        lab2 = Text("ApplyMethod(m.scale, 1.5, {'about_edge': UP})",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(                                   # शीर्ष किनारे को स्थिर रखते हुए scale करें (about_edge=UP केवल प्रति पर लागू होता है)
            ApplyMethod(m.scale, 1.5, {'about_edge': UP}, run_time=1.0),
            run_time=1.0,
        )
        win.play(FadeOut(lab2), run_time=0.45)

        # --- 3. ApplyPointwiseFunction: हर बिंदु अपने रास्ते जाता है ---
        lab3 = VGroup(
            Text("ApplyPointwiseFunction(lambda p: p +", font_size=30, color=GREY_B),
            Text("  0.5 * np.sin(p[1] * 2) * RIGHT, m,", font_size=30, color=GREY_B),
            Text("  run_time=1.5)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        win.play(                                   # प्रत्येक बिंदु अपने y निर्देशांक से क्षैतिज रूप से शिफ्ट होता है -> वर्ग एक तरंग में बदल जाता है
            ApplyPointwiseFunction(lambda p: p + 0.5 * np.sin(p[1] * 2) * RIGHT, m,
                                   run_time=1.5),    # पैरामीटर run_time ✓ (डिफ़ॉल्ट 3.0)
            run_time=1.5,
        )
        win.play(FadeOut(lab3), run_time=0.45)

        # --- 4. ApplyFunction: कोई भी pure function (copy -> new object) ---
        lab4 = VGroup(
            Text("ApplyFunction(lambda m: m.scale(0.6)", font_size=30, color=GREY_B),
            Text("  .set_color(GREEN), m, run_time=1.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.4)
        win.play(                                   # pure function: प्रति लेता है और नया ऑब्जेक्ट लौटाता है
            ApplyFunction(lambda m: m.scale(0.6).set_color(GREEN), m, run_time=1.1),
            run_time=1.1,
        )

        win.play(FadeOut(VGroup(title, lab4, m)), run_time=0.6)
        win.close()                                 # पैरामीटर win.close()
```

यह कोड क्या करता है: वही नीला वर्ग चार अलग-अलग तरीकों से "दूसरी आकृति में बदला जाता है"।

- (1) `ApplyMethod(m.shift, RIGHT * 4.5)` इसे 0.6-रेडियन चाप के साथ दाईं ओर अनुवादित करता है।
- (2) फिर `ApplyMethod(m.scale, 1.5, {'about_edge': UP})` इसे शीर्ष किनारे को स्थिर रखते हुए scale करता है (अंतिम dict `scale` को जैसा है वैसा ही दिया जाता है)।
- (3) `ApplyPointwiseFunction` हर बिंदु को उसके अपने y निर्देशांक से क्षैतिज रूप से शिफ्ट करता है, जिससे वर्ग एक तरंग में मुड़ जाता है।
- (4) अंत में, `ApplyFunction` का pure function प्रति को 0.6x तक scale करता है और उसे हरा कर देता है।

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02-Method-and-Function-Driven.mp4" controls width="560"></video>

> नोट: `ApplyMethod` / `ApplyFunction` / `ApplyPointwiseFunction` **RTM की export सूची में नहीं हैं**; इन्हें सीधे `real_time_manim` से import करें, और परीक्षण में `win.play(...)` उन्हें ठीक चलाता है।
>
> - `ApplyMethod` का आर्गुमेंट `sq.shift(RIGHT)` न लिखें — यह पहले से कॉल किया गया रिटर्न मान है, bound method नहीं, और `ValueError` उठाता है; `m.shift` (कोष्ठकों के बिना) सही रूप है।
> - `ApplyPointwiseFunction` का डिफ़ॉल्ट `run_time` 3.0 (`DEFAULT_POINTWISE_FUNCTION_RUN_TIME`) है, जो अन्य एनिमेशन से स्पष्ट रूप से लंबा है; उदाहरण इसे स्पष्ट रूप से 1.5 पर ओवरराइड करता है।

इन्हें भी देखें: [मुख्य Transform](01-Transform-Core.md) · [अधिक फ़ंक्शन-चालित रूपांतरण](02b-More-Function-Driven.md) · [स्थिति सहेजना / उसी स्थान पर शैली](03-Saving-State-and-Style-Transform.md)