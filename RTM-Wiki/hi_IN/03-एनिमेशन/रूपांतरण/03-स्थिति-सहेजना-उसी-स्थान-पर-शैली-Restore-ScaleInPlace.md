# स्थिति सहेजना / उसी स्थान पर शैली (Restore, ScaleInPlace)

"बिगाड़ो, फिर वापस रखो" के लिए `save_state()` + `Restore` की जोड़ी, साथ ही `ScaleInPlace`, वह उसी स्थान पर स्केलिंग एनिमेशन जिसका अर्थ सबसे स्पष्ट रूप से पढ़ा जाता है।

## पैरामीटर

### Restore

```python
Restore(mobject, **kwargs)
```

ऑब्जेक्ट को **सबसे हाल के `save_state()` द्वारा सहेजी गई स्थिति** में बहाल करता है (स्थिति, आकार, रंग, अपारदर्शिता…), अक्सर "इसे बिगाड़ो, फिर वापस रखो" के लिए `.animate` के साथ संयोजित किया जाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | आपको पहले `mobject.save_state()` **कॉल करना ही होगा**, अन्यथा यह डिफ़ॉल्ट स्थिति में बहाल हो जाता है |
| `**kwargs` | … | — | सामान्य `Transform`/`Animation` पैरामीटर |

> **रिटर्न**: एक `Restore` इंस्टेंस (`Restore(ApplyMethod)` ← `Transform` का सबक्लास)।

### ScaleInPlace

```python
ScaleInPlace(mobject, scale_factor, **kwargs)
```

उसी स्थान पर स्केलिंग के लिए एक एनिमेशन रैपर (`ApplyMethod(m.scale, factor)` के समतुल्य); इसका अर्थ `.animate.scale()` की तुलना में अधिक स्पष्ट रूप से पढ़ा जाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | स्केल किया जाने वाला ऑब्जेक्ट |
| `scale_factor` | `float` | — (आवश्यक) | स्केल फैक्टर |
| `**kwargs` | … | — | सामान्य `Transform`/`Animation` पैरामीटर |

> **रिटर्न**: एक `ScaleInPlace` इंस्टेंस (`ScaleInPlace(ApplyMethod)` ← `Transform` का सबक्लास)।

## उदाहरण

#### उदाहरण: Restore / ScaleInPlace

पेज-विशिष्ट उदाहरण (`../../../en_US/03-Animations/Transforms/assets/RTM code/03-Saving-State-and-Style-Transform.py`): पहले `sq.save_state()`, फिर वर्ग को बैंगनी बनाने और बड़ा करने के लिए `.animate` का उपयोग करें, और `run_time` / `rate_func` के साथ `Restore` उसे वापस रखता है; `ScaleInPlace` उसी स्थान पर बड़ा करने और छोटा करने को दिखाने के लिए दो गैर-डिफ़ॉल्ट फैक्टर 1.8 / 0.6 का उपयोग करता है।

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    DOWN,
    LEFT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
    Restore, ScaleInPlace,
)
# Restore / ScaleInPlace RTM की एक्सपोर्ट सूची में नहीं हैं; उन्हें बंडल किए गए ManimCE के साथ real_time_manim से आयात करें; परीक्षण किया गया और काम कर रहा है
from real_time_manim import Restore, ScaleInPlace
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03_Saving_State_and_Style_Transform(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w / h / hidden
        win.scene = self                          # पैरामीटर win.scene

        title = Text("Saving state / in-place style", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. save_state() + इसे बिगाड़ने के लिए .animate ---
        lab1 = VGroup(
            Text("sq.save_state()", font_size=30, color=GREY_B),
            Text("sq.animate.set_color(PURPLE).scale(1.8)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        sq.save_state()                            # पैरामीटर save_state() ✓ (Restore के लिए पूर्वापेक्षा)
        win.play(sq.animate.set_color(PURPLE).scale(1.8), run_time=1.8)   # पैरामीटर .animate ✓
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. Restore: सबसे हाल के save_state() पर वापस जाएँ ---
        lab2 = Text("Restore(sq, run_time=2.0, rate_func=smooth)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Restore(sq, run_time=2.0, rate_func=smooth), run_time=2.0)   # पैरामीटर Restore(mobject) ✓
        win.play(FadeOut(VGroup(lab2, sq)), run_time=1.0)

        # --- 3. ScaleInPlace: उसी स्थान पर स्केलिंग, फैक्टर स्पष्ट रूप से पढ़ा जाता है ---
        lab3 = VGroup(
            Text("ScaleInPlace(txt, 1.8, run_time=1.7)", font_size=30, color=GREY_B),
            Text("ScaleInPlace(txt, 0.6, run_time=1.7)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("ScaleInPlace", font_size=40, color=GREEN).move_to(DOWN * 1.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(Write(txt), run_time=1.2)
        win.play(ScaleInPlace(txt, 1.8, run_time=1.7, rate_func=smooth), run_time=1.7)   # पैरामीटर scale_factor=1.8 ✓
        win.play(ScaleInPlace(txt, 0.6, run_time=1.7, rate_func=smooth), run_time=1.7)   # पैरामीटर scale_factor=0.6 ✓

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=1.2)
        win.close()                                 # पैरामीटर win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03_Saving_State_and_Style_Transform,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03-Saving-State-and-Style-Transform.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

यह कोड क्या करता है: यह पहले एक नीला वर्ग बनाता है और उसके अभी भी "सामान्य" रहते हुए `save_state()` कॉल करता है; फिर उसे बैंगनी बनाने और 1.8 गुना बड़ा करने के लिए `.animate` का उपयोग करता है (बिगाड़ने का चरण); फिर एक बार `Restore(sq)` वर्ग को उसके संग्रहीत आकार, रंग और स्थिति में वापस लाता है। तीसरा खंड हरे टेक्स्ट पर `ScaleInPlace` का उपयोग करता है, पहले उसे 1.8 गुना बड़ा करता है और फिर उसे 0.6 गुना छोटा करता है — फैक्टर सीधे आर्ग्युमेंट में लिखा जाता है, इसलिए आपको लक्ष्य आकार की गणना स्वयं कभी नहीं करनी पड़ती।

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03-Saving-State-and-Style-Transform.mp4" controls width="560"></video>

> नोट: `Restore` **सबसे हाल का** `save_state()` स्नैपशॉट वापस लाता है — `save_state()` कई बार कॉल किया जा सकता है, हर बार पिछले को ओवरराइट करता है; यदि आप `save_state()` कॉल करना भूल जाते हैं और सीधे `Restore` कॉल करते हैं, तो यह ऑब्जेक्ट की डिफ़ॉल्ट स्थिति में बहाल हो जाता है, जो "कुछ नहीं हुआ" जैसा दिखता है।
>
> `Restore` / `ScaleInPlace` RTM की एक्सपोर्ट सूची में नहीं हैं; बस उन्हें `real_time_manim` से आयात करें — परीक्षण में वे ठीक चलते हैं।

प्रदर्शित नहीं: कोई नहीं — इस पेज पर दोनों क्लासों का हर दृश्यमान पैरामीटर स्पष्ट रूप से दिखाया गया है।

इन्हें भी देखें: [छोटा करें और रंग बदलें](03b-उसी-स्थान-पर-शैली-ShrinkToCenter-FadeToColor.md) · [मेथड- और फ़ंक्शन-चालित ट्रांसफ़ॉर्म](02-मेथड-और-फ़ंक्शन-चालित-रूपांतरण.md) · [मुख्य Transform](01-ट्रांसफ़ॉर्म-कोर-A-को-B-में-बदलें.md)
