# Grow: GrowArrow / SpinInFromNothing

Grow परिवार के दो विशेष रूप: `GrowArrow` किसी तीर को उसके आरंभ से नोक की ओर बढ़ाता है, और `SpinInFromNothing` किसी ऑब्जेक्ट को घुमाते हुए बढ़ाता है।

## पैरामीटर

### `GrowArrow`

```python
GrowArrow(arrow, point_color=None, **kwargs)
```

तीर **अपने आरंभ से नोक की ओर बढ़ता है**; तीरों और सदिशों को लाने का यही मानक तरीका है। प्रारंभिक अवस्था `scale(0)` और `move_to(arrow.get_start)` करती है, जिसे रेंडरर के `_grow_scale` / `_grow_point` चैनल निष्पादित करते हैं, इसलिए नोक हमेशा लक्ष्य दिशा की ओर बढ़ती है। `GrowArrow(Animation)` से विरासत लेता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `arrow` | `Arrow` | — (आवश्यक) | वह तीर ऑब्जेक्ट जो प्रकट होता है |
| `point_color` | `ParsableManimColor \| None` | `None` | प्रारंभिक रंग; `None` ऑब्जेक्ट का अपना रंग बनाए रखता है। **स्वीकार करता है** कोई भी रंग |
| `**kwargs` | `Any` | — | `Animation` के सामान्य पैरामीटर (`run_time=1.0`, `rate_func`…)। यह `Transform` का उपवर्ग नहीं है, इसलिए `path_arc`/`path_func` निगल लिए जाते हैं और कुछ नहीं करते |

> **लौटाता है**: एक `GrowArrow` इंस्टेंस।

### `SpinInFromNothing`

```python
SpinInFromNothing(mobject, angle=PI / 2, point_color=None, **kwargs)
```

**केंद्र से घूमते हुए बढ़ता है**: RTM का कार्यान्वयन रेंडरर में `_grow_rot = angle * alpha` लिखता है और किसी path function से नहीं गुज़रता। `angle` वृद्धि के दौरान कुल अतिरिक्त घुमाव है (`2*PI` = एक पूरा चक्कर)। `SpinInFromNothing(GrowFromCenter) ← GrowArrow(Animation)` से विरासत लेता है (RTM-मूल श्रृंखला)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | वह ऑब्जेक्ट जो प्रकट होता है |
| `angle` | `float` | `PI / 2` | वृद्धि के दौरान कुल अतिरिक्त घुमाव। **स्वीकार करता है** कोई भी रेडियन मान (`2*PI` एक पूरा चक्कर, `PI/2` केवल 90°) |
| `point_color` | `ParsableManimColor \| None` | `None` | प्रारंभिक रंग; `None` ऑब्जेक्ट का अपना रंग बनाए रखता है |
| `**kwargs` | `Any` | — | `Animation` के सामान्य पैरामीटर। RTM-मूल संस्करण में **`path_func` पैरामीटर बिल्कुल नहीं है** (घुमाव `_grow_rot` चैनल से होता है, path interpolation से नहीं), इसलिए `path_func=` देने पर वह केवल `**kwargs` में निगल लिया जाता है और कुछ नहीं करता |

> **लौटाता है**: एक `SpinInFromNothing` इंस्टेंस।

#### उदाहरण: अपने आरंभ से बढ़ता एक तीर / दो कोणों पर स्पिन-इन

`GrowArrow` (`point_color=RED`, तीर अपने आरंभ से नोक की ओर बढ़ता है) और `SpinInFromNothing` (`angle=2*PI` एक अतिरिक्त पूरा चक्कर + `point_color=BLUE`, जिसकी तुलना डिफ़ॉल्ट `angle=PI/2` के छोटे घुमाव से की गई है)।

```python
import os
from real_time_manim import (
    BLUE,
    GOLD,
    GREY_B,
    PURPLE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    PI,
    Arrow,
    Circle,
    Scene,
    Star,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowArrow,
    SpinInFromNothing,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01b_Arrows_and_Spin_In(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow: GrowArrow / SpinInFromNothing", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=0.8), run_time=0.8)

        # --- 1. GrowArrow: तीर अपने आरंभ से नोक की ओर बढ़ता है ---
        l1 = Text("GrowArrow(arrow, point_color=RED, run_time=1.7)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        arr = Arrow(ORIGIN + LEFT * 3.2 + DOWN * 1.0, ORIGIN + RIGHT * 1.2 + DOWN * 1.0,
                    buff=0, color=GOLD, stroke_width=6).next_to(l1, DOWN, buff=0.9).shift(LEFT * 1.0)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.4)
        win.play(
            GrowArrow(arr,                          # पैरामीटर arrow
                      point_color=RED,              # पैरामीटर point_color=RED (आरंभ में लालिमा, बढ़ते हुए सुनहरे रंग में लौटता है)
                      run_time=1.7),                # पैरामीटर **kwargs(run_time)
            run_time=1.7,
        )
        win.play(FadeOut(VGroup(l1, arr)), run_time=0.5)

        # --- 2. SpinInFromNothing: घूमते हुए बढ़ता है (angle डिफ़ॉल्ट नहीं: एक अतिरिक्त पूरा चक्कर) ---
        l2 = Text("SpinInFromNothing(mobject, angle=2*PI, point_color=BLUE)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        star = Star(n=5, outer_radius=1.0, color=PURPLE).next_to(l2, DOWN, buff=0.8).shift(LEFT * 2.2)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.4)
        win.play(
            SpinInFromNothing(                      # पैरामीटर mobject
                star,
                angle=2 * PI,                       # पैरामीटर angle=2*PI (बढ़ते हुए एक अतिरिक्त पूरा चक्कर)
                point_color=BLUE,                   # पैरामीटर point_color=BLUE
                run_time=1.9),                      # पैरामीटर **kwargs(run_time)
            run_time=1.9,
        )
        # तुलना: डिफ़ॉल्ट angle PI/2 पर छोटा घुमाव
        l3 = Text("SpinInFromNothing(mobject, angle=PI/2)   # default angle for comparison",
                  font_size=32, color=GREY_B).next_to(l2, DOWN, buff=1.9).shift(RIGHT * 2.4)
        ci = Circle(radius=0.6, color=GREY_B).next_to(l3, DOWN, buff=0.6)
        win.play(FadeIn(VGroup(l3, ci), shift=DOWN), run_time=0.4)
        win.play(
            SpinInFromNothing(                      # पैरामीटर mobject
                ci,
                angle=PI / 2,                       # पैरामीटर angle=PI/2 (= डिफ़ॉल्ट, केवल 90°)
                run_time=1.5),                      # पैरामीटर **kwargs(run_time)
            run_time=1.5,
        )

        win.play(Wait(0.5))
        win.play(FadeOut(VGroup(title, star, l3, ci)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01b_Arrows_and_Spin_In,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Arrows-and-Spin-In.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

यह कोड क्या करता है: बारी-बारी से तीन खंड।

- (1) `GrowArrow(arr, point_color=RED, run_time=1.7)` सुनहरे तीर को उसके बाएँ आरंभ से दाईं नोक की ओर बढ़ाता है, आरंभ में थोड़ी लालिमा के साथ।
- (2) `SpinInFromNothing(star, angle=2*PI, point_color=BLUE, run_time=1.9)` बैंगनी तारे को बढ़ाता है और साथ ही वह एक अतिरिक्त पूरा चक्कर घूमता है, नीली छटा से आरंभ करते हुए।
- (3) नियंत्रण समूह `SpinInFromNothing(ci, angle=PI/2, run_time=1.5)` डिफ़ॉल्ट angle का उपयोग करता है और केवल 90° घूमता है; चक्करों की संख्या का अंतर एक नज़र में स्पष्ट है।

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01b-Arrows-and-Spin-In.mp4" controls width="560"></video>

> नोट:
>
> - `angle` केवल यह प्रभावित करता है कि "बढ़ते समय कितना घूमता है" और अंतिम मुद्रा को नहीं (अंतिम अवस्था हमेशा ऑब्जेक्ट का अपना कोण ही होता है)।
> - **प्रवेश पथ** को अनुकूलित करने के लिए (वक्र के साथ उड़कर आना, आदि), ध्यान दें कि RTM के अपने `SpinInFromNothing` / `GrowArrow` में **`path_func` नहीं है** (ये `Transform` के उपवर्ग नहीं हैं, इसलिए वह निगल लिया जाता है); इसके बजाय `Transform(path_func=...)` या `MoveAlongPath` का उपयोग करें।

प्रदर्शित नहीं:

- `point_color=None`: अलग क्लिप नहीं (डिफ़ॉल्ट = ऑब्जेक्ट का अपना रंग बनाए रखता है)।
- कस्टम `path_func` पथ: RTM के अपने `SpinInFromNothing` में **ऐसा कोई पैरामीटर नहीं है** (घुमाव `_grow_rot` से होता है, path interpolation से नहीं), इसलिए इसे देने पर कुछ नहीं होता; केवल CE संस्करण ही `path_func` को भरने के लिए `spiral_path(angle)` का उपयोग करता है।

उदाहरणों के docstring में पुरानी शब्दावली CE श्रृंखला का अनुसरण करती है; इस पृष्ठ की पैरामीटर तालिका ही मानक है।

---

इन्हें भी देखें: [The Grow Family (Point / Center / Edge)](01-Grow-Grow-परिवार-बिंदु-केंद्र-किनारे-से.md) · [Emphasis and Flashing](../ज़ोर-और-हाइलाइट्स/01-Indicate-और-Flash-Indicate-Flash-Blink.md) · [Transform Core](../रूपांतरण/01-ट्रांसफ़ॉर्म-कोर-A-को-B-में-बदलें.md)
