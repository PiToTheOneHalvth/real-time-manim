# .animate सिंटैक्स और generate_target() / MoveToTarget

`Mobject.animate` "किसी प्रॉपर्टी को बदलो और वह एनिमेट हो जाती है" के लिए सिंटैक्टिक शुगर है; RTM के `win.play` / `AnimationGroup` / `Succession` सभी `.animate` builder को स्पष्ट रूप से पहचानते हैं और उसे स्वचालित रूप से बदल देते हैं, तथा `MoveToTarget` भी समर्थित है।

## पैरामीटर

### `Mobject.animate` (`_AnimationBuilder`)

```python
@property
def animate(self) -> _AnimationBuilder: ...

win.play(sq.animate.shift(RIGHT))                    # shift
win.play(sq.animate.set_fill(RED).set_opacity(0.5))  # चेनिंग: कई मेथड एक एनिमेशन बनाते हैं
win.play(sq.animate(run_time=2).rotate(PI / 2))      # एनिमेशन पैरामीटर .animate(...) के ठीक बाद जाते हैं, केवल एक बार पास किए जाते हैं
win.play(sq.animate(rate_func=there_and_back).shift(RIGHT))
```

`Mobject.animate` एक प्रॉपर्टी है जो `_AnimationBuilder` लौटाती है: आंतरिक रूप से यह पहले `generate_target()` कॉल करती है, चेन पर प्रत्येक मेथड को एक सूची में रिकॉर्ड करती है, और `win.play` उन्हें **एक** एनिमेशन में संयोजित करता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `**kwargs` (`.animate(...)` के ठीक बाद) | `Any` | — | **क्या पास किया जा सकता है**: ऐसे एट्रिब्यूट्स जिन्हें एनिमेशन ऑब्जेक्ट पर `setattr` किया जा सकता है: `run_time`, `rate_func`, `reverse_rate_function`, … **केवल एक बार, किसी भी मेथड को एक्सेस करने से पहले पास किए जा सकते हैं**; किसी चेन किए गए मेथड के बाद इन्हें लिखना या दो बार पास करना `ValueError` उठाता है। `lag_ratio=...` हटाया नहीं जाता: इसे build time पर एनिमेशन ऑब्जेक्ट पर `setattr` किया जाता है — submobjects के साथ यह family के अनुसार stagger करता है और RTM सामान्य रूप से रेंडर करता है; बिना children वाले एकल एनिमेशन के लिए इस पैरामीटर का कोई प्रभाव नहीं होता, लेकिन अब यह चुप रहने के बजाय स्पष्ट रूप से `UserWarning` उठाता है |
| चेन किए गए मेथड कॉल | — | — | जैसे `.shift(RIGHT)`, `.set_fill(RED)`, `.rotate(PI/2)`: ये स्वयं पैरामीटर नहीं हैं; सभी सूची में रिकॉर्ड किए जाते हैं और `win.play` द्वारा एक एनिमेशन में संयोजित किए जाते हैं |

> **रिटर्न**: `_AnimationBuilder`; `win.play(...)` इसे स्वचालित रूप से एनिमेशन में बदल देता है।

### `generate_target` / `MoveToTarget`

```python
def generate_target(self) -> None: ...
MoveToTarget(mobject, **kwargs)
```

`.animate` `generate_target()` + `MoveToTarget` के लिए शुगर है; जब **target स्थिति के लिए जटिल गणना आवश्यक हो** (पहले `target` को लेआउट और संरेखित करें, फिर play करें), तो स्पष्ट रूप का उपयोग करें: `c.generate_target()` एक को `c.target` में कॉपी करता है, `c.target` को स्वतंत्र रूप से बदलें, और अंत में `win.play(MoveToTarget(c))` करें।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | वह ऑब्जेक्ट जो अपने स्वयं के `target` की ओर चलता है; इसके `target` होने के लिए आपको पहले `generate_target()` कॉल करना होगा। उस कॉल के बिना play करने पर: ManimCE संस्करण construction पर `ValueError` उठाता है, और RTM का अपना संस्करण `begin()` में `AttributeError: 'NoneType' object has no attribute 'copy'` उठाता है (`Mobject` का अंतर्निहित `.target` `None` है) |
| `**kwargs` | `Any` | — | सामान्य `Animation` पैरामीटर (`run_time`, `rate_func`, `lag_ratio`, …), कोई अतिरिक्त पैरामीटर नहीं |

> **रिटर्न**: `generate_target()` कुछ नहीं लौटाता (यह कॉपी को `mobject.target` से जोड़ता है); `MoveToTarget(...)` `win.play(...)` को देने के लिए एक एनिमेशन इंस्टेंस लौटाता है।

#### उदाहरण: तीन .animate रूप + generate_target / MoveToTarget

यह उदाहरण तीन `.animate` रूपों के साथ-साथ स्पष्ट `generate_target()` + `MoveToTarget` को दर्शाता है:

- चेन किया गया `.animate.shift(...)`;
- `.animate(run_time=1.3).set_color(RED).rotate(PI/5)` (`.animate(...)` के ठीक बाद kwargs, कई मेथड एक एनिमेशन में संयोजित);
- `.animate(rate_func=there_and_back).scale(0.55)`;
- स्पष्ट `ci.generate_target()` + `MoveToTarget(ci, run_time=1.2)`.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    RED,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    VGroup,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    MoveToTarget,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_03_animate_Syntax(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w / h / hidden
        win.scene = self                          # पैरामीटर win.scene

        title = Text("03-.animate syntax and MoveToTarget", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.2 + DOWN * 1.9)
        ci = Circle(radius=0.7, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 3.2 + DOWN * 1.9)

        # —— चरण 1: sq.animate.shift(...) ——
        l1 = Text("win.play(sq.animate.shift(RIGHT * 1.6))", font_size=30, color=GREY_B)
        l1.to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l1, shift=DOWN), FadeIn(sq), FadeIn(ci), run_time=0.4)
        win.play(sq.animate.shift(RIGHT * 1.6))                  # पैरामीटर .animate + चेन किया गया मेथड shift
        win.play(Wait(0.2))

        # —— चरण 2: .animate(...) के ठीक बाद kwargs, कई चेन किए गए मेथड ——
        win.play(FadeOut(l1), run_time=0.3)
        l2 = Text("win.play(sq.animate(run_time=1.3)", font_size=30, color=GREY_B)
        l3 = Text("              .set_color(RED).rotate(PI/5))", font_size=30, color=GREY_B)
        sig2 = VGroup(l2, l3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.4)
        win.play(sq.animate(run_time=1.3)                         # पैरामीटर .animate(run_time=…) (केवल एक बार पास किया जा सकता है)
                 .set_color(RED)                                  # चेन किया गया मेथड 1
                 .rotate(PI / 5))                                 # चेन किया गया मेथड 2 (एक एनिमेशन में संयोजित)
        win.play(Wait(0.2))

        # —— चरण 3: .animate(...) में rate_func लिखा गया ——
        win.play(FadeOut(sig2), run_time=0.3)
        l4 = Text("win.play(sq.animate(rate_func=there_and_back).scale(0.55))",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.4)
        win.play(sq.animate(rate_func=there_and_back).scale(0.55))   # पैरामीटर rate_func (बाहर जाता है और वापस आता है)
        win.play(Wait(0.2))

        # —— चरण 4: स्पष्ट generate_target() + MoveToTarget ——
        win.play(FadeOut(l4), run_time=0.3)
        l5 = Text("ci.generate_target();  ci.target.set_fill(RED, 0.4)", font_size=28, color=GREY_B)
        l6 = Text("                 .shift(2 * RIGHT + UP).scale(0.5)", font_size=28, color=GREY_B)
        l7 = Text("win.play(MoveToTarget(ci, run_time=1.2))", font_size=28, color=GREY_B)
        sig4 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.4)
        ci.generate_target()                                      # पैरामीटर generate_target()
        ci.target.set_fill(RED, 0.4).shift(2 * RIGHT + UP).scale(0.5)
        win.play(MoveToTarget(ci, run_time=1.2))                  # पैरामीटर MoveToTarget(mobject, run_time)
        win.play(Wait(0.3))

        win.play(FadeOut(VGroup(title, sq, ci, sig4)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_03_animate_Syntax,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "03-animate-Syntax.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

यह कोड क्या करता है: चार चरण —

- ① `sq.animate.shift(RIGHT * 1.6)`, सबसे सीधा "किसी प्रॉपर्टी को बदलो और वह एनिमेट हो जाती है";
- ② `sq.animate(run_time=1.3).set_color(RED).rotate(PI / 5)`, जिसमें एनिमेशन पैरामीटर `.animate(...)` के ठीक बाद हैं और दो और चेन किए गए मेथड हैं, जो एक 1.3-सेकंड के रंग-परिवर्तन + रोटेशन एनिमेशन में संयोजित हैं;
- ③ `sq.animate(rate_func=there_and_back).scale(0.55)`, rate function को `.animate(...)` में लिखकर, जिससे स्केल "बाहर जाकर वापस आता है";
- ④ `ci.generate_target()` सर्कल के लिए एक target कॉपी बनाता है; `ci.target` का रंग/स्थिति/आकार बदलने के बाद, `MoveToTarget(ci, run_time=1.2)` उसे एक ही बार में वहाँ ले जाता है।

<video src="../../../en_US/03-Animations/Common/assets/RTM output/03-animate-Syntax.mp4" controls width="560"></video>

> नोट: एक ही mobject में एकल `play` में केवल एक `.animate` हो सकता है; कई चरणों के लिए उन्हें चेन करें। `.animate` "बदलाव से पहले सेट किए गए बिंदु ↔ बदलाव के बाद सेट किए गए बिंदु" के बीच इंटरपोलेट करता है, इसलिए किसी जटिल पथ के साथ या लंबे रास्ते से घुमाने पर वह चाप के बजाय सीधी रेखा में चलता है — ऐसी आवश्यकताओं के लिए `Rotate`, `MoveAlongPath` या `ValueTracker + updater` का उपयोग करें। जब play करने से पहले target स्थिति की गणना करनी हो, तो `generate_target()` + `MoveToTarget` अधिक सहज है।

प्रदर्शित नहीं: .animate(lag_ratio=...) — कोई वीडियो नहीं: जाँच का निष्कर्ष — पैरामीटर हटाया नहीं जाता (इसे build time पर एनिमेशन ऑब्जेक्ट पर `setattr` किया जाता है), submobjects के साथ यह family के अनुसार stagger करता है और RTM सामान्य रूप से रेंडर करता है; बिना children वाले एकल एनिमेशन के लिए इसका कोई प्रभाव नहीं होता, लेकिन अब यह चुप रहने के बजाय स्पष्ट रूप से `UserWarning` उठाता है; `@override_animate` / `@override_animation` — वायर किया गया (`Animation.__new__` override registry + `animation_override_for` समान-नाम फ़ॉलबैक को नेमस्पेस के पार देखता है, `use_override=False` मूल class रखता है, `.animate` `@override_animate` रिग्रेशन लॉक से गुजरता है), फिर भी प्रदर्शित नहीं: इसके लिए कस्टम Mobject सबक्लास चाहिए।

---

इन्हें भी देखें: [लाइफ़साइकल और सामान्य पैरामीटर](01-एनिमेशन-जीवनचक्र-और-सामान्य-कंस्ट्रक्टर-पैरामीटर.md) · [play और wait पैरामीटर](02-Scene.play-wait-pause-wait_until-के-पैरामीटर.md) · [Create और ड्राइंग परिवार](../निर्माण-और-निष्कासन/01-Create-और-ड्राइंग-परिवार-Create-Write-DrawBorderThenFill-ShowPartial.md)
