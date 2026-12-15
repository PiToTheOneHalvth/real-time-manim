# उसी स्थान पर शैली: ShrinkToCenter / FadeToColor

दो "उसी स्थान पर शैली" एनिमेशन रैपर: `ShrinkToCenter`, जो किसी ऑब्जेक्ट को उसके केंद्र में तब तक सिकोड़ता है जब तक वह गायब न हो जाए, और `FadeToColor`, जो रंग को दिए गए रंग में फेड करता है।

## पैरामीटर

### ShrinkToCenter

```python
ShrinkToCenter(mobject, **kwargs)
```

ऑब्जेक्ट को 0 तक सिकोड़ता है (केंद्र में समेटते हुए तब तक जब तक वह गायब न हो जाए)। **नोट**: यह रिमूवर नहीं है — समाप्त होने पर ऑब्जेक्ट अभी भी दृश्य में रहता है (बस अदृश्य); इसे वास्तव में हटाने के लिए बाद में `self.remove(m)` कॉल करें, या `FadeOut` / `Uncreate` पर स्विच करें।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | जिस ऑब्जेक्ट को सिकोड़ा जा रहा है |
| `**kwargs` | … | — | आंतरिक रूप से `scale_factor=0` सेट करता है; शेष सामान्य `Transform`/`Animation` पैरामीटर हैं |

> **वापस करता है**: एक `ShrinkToCenter` इंस्टेंस (`ShrinkToCenter(ScaleInPlace)` ← `ApplyMethod` ← `Transform` का उपवर्ग)।

### FadeToColor

```python
FadeToColor(mobject, color, **kwargs)
```

ऑब्जेक्ट के रंग को दिए गए रंग में **फेड करता है** (`ApplyMethod(m.set_color, color)` के बराबर)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | जिस ऑब्जेक्ट का रंग बदला जा रहा है |
| `color` | `str \| ManimColor` | — (आवश्यक) | लक्ष्य रंग |
| `**kwargs` | … | — | सामान्य `Transform`/`Animation` पैरामीटर |

> **वापस करता है**: एक `FadeToColor` इंस्टेंस (`FadeToColor(ApplyMethod)` ← `Transform` का उपवर्ग)।

## उदाहरण

#### उदाहरण: ShrinkToCenter / FadeToColor

पृष्ठ-विशिष्ट उदाहरण (`../../../en_US/03-Animations/Transforms/assets/RTM code/03b-Shrink-and-Recolor.py`): `ShrinkToCenter` द्वारा ऑब्जेक्ट को केंद्र में समेटने के बाद तुरंत एक `self.remove(word)` पंक्ति आती है (यह दिखाते हुए कि यह रिमूवर नहीं है); `FadeToColor` उसी टेक्स्ट को दो अलग लक्ष्य रंगों में फेड करता है (सफ़ेद → लाल → पीला)।

```python
import os

from real_time_manim import (
    GREY_B,
    ORANGE,
    RED,
    WHITE,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    Scene,
    Text,
    VGroup,
    smooth,
    FadeToColor, ShrinkToCenter,
)
# ShrinkToCenter / FadeToColor RTM की एक्सपोर्ट सूची में नहीं हैं; इन्हें बंडल किए गए ManimCE के साथ real_time_manim से इम्पोर्ट करें; परीक्षणित और कार्यशील
from real_time_manim import FadeToColor, ShrinkToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03b_Shrink_and_Recolor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w / h / hidden
        win.scene = self                          # पैरामीटर win.scene

        title = Text("ShrinkToCenter / FadeToColor", font_size=40, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. ShrinkToCenter: 0 तक सिकोड़ें, केंद्र में समेटते हुए ---
        lab1 = Text("ShrinkToCenter(word, run_time=2.3, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        word = Text("Bye", font_size=48, color=YELLOW).move_to(LEFT * 2.0 + DOWN * 1.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Write(word), run_time=1.5)
        win.play(ShrinkToCenter(word, run_time=2.3, rate_func=smooth), run_time=2.3)   # पैरामीटर ShrinkToCenter ✓
        self.remove(word)      # नोट: ShrinkToCenter हटाने वाला नहीं है; पूरा होने पर ऑब्जेक्ट अभी भी दृश्य में रहता है (बस अदृश्य)
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. FadeToColor: रंग को दिए गए रंग में फेड करें (दो अलग लक्ष्य रंग दिखाते हुए) ---
        lab2 = VGroup(
            Text("FadeToColor(msg, RED, run_time=2.0)", font_size=30, color=GREY_B),
            Text("FadeToColor(msg, YELLOW, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        msg = Text("Hello World!", font_size=44, color=WHITE).move_to(DOWN * 1.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Write(msg), run_time=1.5)
        win.play(FadeToColor(msg, RED, run_time=2.0, rate_func=smooth), run_time=2.0)      # पैरामीटर color=RED ✓
        win.play(FadeToColor(msg, YELLOW, run_time=2.0, rate_func=smooth), run_time=2.0)   # पैरामीटर color=YELLOW ✓

        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(title, lab2, msg)), run_time=1.2)
        win.close()                                 # पैरामीटर win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03b_Shrink_and_Recolor,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03b-Shrink-and-Recolor.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

यह कोड क्या करता है: पहला खंड `Bye` लिखता है, फिर `ShrinkToCenter` चलाता है — टेक्स्ट अपने ही केंद्र पर 0 तक सिकुड़कर गायब हो जाता है; अनुसरण करने वाली `self.remove(word)` पंक्ति दर्शाती है कि "यह रिमूवर नहीं है": उस पंक्ति के बिना ऑब्जेक्ट अभी भी दृश्य में जगह घेरता रहेगा।

दूसरा खंड `Hello World!` लेता है और उसे `FadeToColor` से लाल में फेड करता है, फिर पीले में — दोनों सहज रंग संक्रमण हैं (तत्काल रंग बदलाव नहीं), लक्ष्य रंग सीधे आर्ग्युमेंट में लिखा गया है।

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03b-Shrink-and-Recolor.mp4" controls width="560"></video>

> नोट: जब `ShrinkToCenter` समाप्त होता है तो ऑब्जेक्ट **अभी भी दृश्य में** रहता है (`points` 0 तक सिकुड़े हुए, अदृश्य)। यदि आप बाद में इसे एनिमेट करना या पूरे दृश्य को फेड आउट करना चाहते हैं, तो पहले `self.remove` करना याद रखें, या किसी वास्तविक रिमूवर (`FadeOut` / `Uncreate`) पर स्विच करें।
>
> इन दोनों में से कोई भी क्लास RTM की एक्सपोर्ट सूची में नहीं है; इन्हें बस `real_time_manim` से इम्पोर्ट करें।

प्रदर्शित नहीं: कोई नहीं — इस पृष्ठ पर दोनों क्लासों का प्रत्येक दृश्यमान पैरामीटर स्पष्ट रूप से दिखाया गया है।

इन्हें भी देखें: [स्थिति सहेजना / उसी स्थान पर स्केलिंग](03-स्थिति-सहेजना-उसी-स्थान-पर-शैली-Restore-ScaleInPlace.md) · [फेड-आउट / फेड-इन ट्रांसफ़ॉर्म](05-फ़ेड-आउट-फ़ेड-इन-ट्रांसफ़ॉर्म.md) · [मुख्य Transform](01-ट्रांसफ़ॉर्म-कोर-A-को-B-में-बदलें.md)
