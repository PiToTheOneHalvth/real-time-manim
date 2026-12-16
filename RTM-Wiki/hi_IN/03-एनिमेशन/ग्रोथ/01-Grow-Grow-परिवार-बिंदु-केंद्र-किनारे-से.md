# Grow: Grow परिवार (बिंदु / केंद्र / किनारे से)

RTM-native कार्यान्वयन में पूरा परिवार `GrowFromPoint(GrowArrow) ← GrowArrow(Animation)` से विरासत लेता है, जिसका एक साझा अर्थ है: **किसी दिए गए बिंदु पर शून्य आकार से बढ़ना**, वैकल्पिक रूप से शुरुआती रंग को `point_color` पर सेट करना। तीनों सदस्य केवल इस बात में भिन्न हैं कि "कहाँ से बढ़ता है": कोई दिया गया बिंदु, ऑब्जेक्ट का अपना केंद्र, या बाउंडिंग बॉक्स का एक किनारा।

## पैरामीटर

### `GrowFromPoint`

```python
GrowFromPoint(mobject, point, point_color=None, **kwargs)
```

ऑब्जेक्ट **किसी दिए गए बिंदु** से पूरे आकार तक स्केल होकर प्रकट होता है (प्रारंभिक अवस्था ऑब्जेक्ट पर `scale(0)` और `move_to(point)` करती है); यह परिवार का सामान्य रूप है, और `point` एक निर्देशांक या एक mobject हो सकता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | वह ऑब्जेक्ट जो प्रकट होता है |
| `point` | `Point3DLike` | — (आवश्यक) | वृद्धि का उद्गम। एक निर्देशांक सरणी (जैसे `ORIGIN`) या एक mobject (उसका केंद्र लिया जाता है) **स्वीकार करता है** |
| `point_color` | `ParsableManimColor \| None` | `None` | शुरुआती रंग; `None` ऑब्जेक्ट का अपना रंग बनाए रखता है (न पास करने जैसा ही)। कोई भी रंग **स्वीकार करता है** |
| `**kwargs` | `Any` | — | `Animation` के सामान्य पैरामीटर (`run_time=1.0`, `rate_func`…)। RTM-native Grow परिवार **`Transform` का सबक्लास नहीं है**: पास किए गए `path_arc` / `path_func` `**kwargs` में समा जाते हैं और **कुछ भी नहीं करते** — प्रवेश पथ को अनुकूलित करने के लिए इसके बजाय `Transform` या `MoveAlongPath` का उपयोग करें (देखें [Transform Core](../रूपांतरण/01-ट्रांसफ़ॉर्म-कोर-A-को-B-में-बदलें.md)) |

> **रिटर्न**: `GrowFromPoint` का एक इंस्टेंस।

### `GrowFromCenter`

```python
GrowFromCenter(mobject, point_color=None, **kwargs)
```

ऑब्जेक्ट के **अपने केंद्र** से बढ़ता है; सबसे अधिक उपयोग होने वाले प्रवेश एनिमेशन में से एक (यह `FadeIn` की तुलना में अधिक ठोस लगता है)। `point` केंद्र से स्वतः प्रदान किया जाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | वह ऑब्जेक्ट जो प्रकट होता है |
| `point_color` | `ParsableManimColor \| None` | `None` | शुरुआती रंग; `None` ऑब्जेक्ट का अपना रंग बनाए रखता है |
| `**kwargs` | `Any` | — | `GrowFromPoint` के समान (`point` केंद्र से स्वतः प्रदान किया जाता है) |

> **रिटर्न**: `GrowFromCenter` का एक इंस्टेंस।

### `GrowFromEdge`

```python
GrowFromEdge(mobject, edge, point_color=None, **kwargs)
```

ऑब्जेक्ट के बाउंडिंग बॉक्स के **एक किनारे** से बाहर की ओर बढ़ता है (`edge` दिशा में स्थित क्रिटिकल बिंदु); बार चार्ट्स और किनारे से खुलने वाले लेबल के लिए उपयुक्त।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | वह ऑब्जेक्ट जो प्रकट होता है |
| `edge` | `Vector3DLike` | — (आवश्यक) | जिस किनारे की दिशा से बढ़ना है। `DOWN`/`RIGHT`/`UR` जैसे दिशा सदिश **स्वीकार करता है** |
| `point_color` | `ParsableManimColor \| None` | `None` | शुरुआती रंग; `None` ऑब्जेक्ट का अपना रंग बनाए रखता है |
| `**kwargs` | `Any` | — | `GrowFromPoint` के समान |

> **रिटर्न**: `GrowFromEdge` का एक इंस्टेंस।

#### उदाहरण: तीन वृद्धि उद्गम, Point / Center / Edge

`GrowFromPoint` (दो उद्गम: निर्देशांक `point=ORIGIN` और `point=another mobject` / `point_color=RED` और `BLUE`), `GrowFromCenter` (`point_color=GREEN`) और `GrowFromEdge` (`edge=RIGHT` / `point_color=ORANGE`)।

```python
import os
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    Dot,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    GrowFromEdge,
    GrowFromPoint,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_The_Grow_Family(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow family: Point / Center / Edge", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=1.5), run_time=1.5)

        # --- 1. GrowFromPoint: किसी दिए गए बिंदु से बढ़ाएँ (point एक निर्देशांक या mobject हो सकता है) ---
        l1 = Text("GrowFromPoint(mobject, point, point_color, run_time=2.1)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.4, color=BLUE).next_to(l1, DOWN, buff=0.7).shift(LEFT * 2.6)
        anchor = Dot(radius=0.1, color=GREY_B).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 1.4)
        tri = Triangle(color=RED).scale(0.8).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 3.4)
        win.play(FadeIn(VGroup(l1, anchor), shift=DOWN), run_time=0.9)
        win.play(
            GrowFromPoint(                          # पैरामीटर mobject=sq
                sq,
                ORIGIN,                              # पैरामीटर point=ORIGIN (उद्गम के रूप में एक निर्देशांक)
                point_color=RED,                     # पैरामीटर point_color=RED (उद्गम लाल है)
                run_time=2.1,                        # पैरामीटर **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(
            GrowFromPoint(                          # पैरामीटर mobject=tri
                tri,
                anchor,                              # पैरामीटर point=another mobject (उसका केंद्र लिया जाता है)
                point_color=BLUE,                    # पैरामीटर point_color=BLUE
                run_time=2.1,                        # पैरामीटर **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(l1, sq, anchor, tri)), run_time=1.0)

        # --- 2. GrowFromCenter: ऑब्जेक्ट के अपने केंद्र से बढ़ाएँ ---
        l2 = Text("GrowFromCenter(mobject, point_color=GREEN, run_time=2.1)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        ci = Circle(radius=0.85, color=GREEN).next_to(l2, DOWN, buff=0.7)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.9)
        win.play(
            GrowFromCenter(                         # पैरामीटर mobject
                ci,                                 # (point उसके अपने केंद्र से स्वतः प्रदान किया जाता है)
                point_color=GREEN,                  # पैरामीटर point_color=GREEN
                run_time=2.1,                       # पैरामीटर **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(l2, ci)), run_time=1.0)

        # --- 3. GrowFromEdge: बाउंडिंग बॉक्स के एक किनारे से बाहर की ओर बढ़ाएँ ---
        l3 = Text("GrowFromEdge(mobject, edge=RIGHT, point_color=ORANGE)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        rect = (Rectangle(width=3.4, height=1.1, color=ORANGE)
                .next_to(l3, DOWN, buff=0.8))
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)
        win.play(
            GrowFromEdge(                           # पैरामीटर mobject
                rect,
                RIGHT,                              # पैरामीटर edge=RIGHT (दाएँ किनारे से बाहर की ओर बढ़ता है)
                point_color=ORANGE,                 # पैरामीटर point_color=ORANGE
                run_time=2.1,                       # पैरामीटर **kwargs(run_time)
            ),
            run_time=2.1,
        )

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(l3, rect)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_The_Grow_Family,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-The-Grow-Family.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

यह कोड क्या करता है: बारी-बारी से तीन खंड।

- (1) `GrowFromPoint(sq, ORIGIN, point_color=RED, run_time=1.3)` नीले वर्ग को फ़्रेम के केंद्र (उद्गम के रूप में एक निर्देशांक) से लाल ग्रेडिएंट के साथ बढ़ाता है; फिर `GrowFromPoint(tri, anchor, point_color=BLUE, run_time=1.3)` लाल त्रिभुज को ग्रे डॉट `anchor` (उद्गम के रूप में एक mobject, उसका केंद्र लिया जाता है) से बढ़ाता है।
- (2) `GrowFromCenter(ci, point_color=GREEN, run_time=1.3)` हरे वृत्त को उसके अपने केंद्र से बढ़ाता है।
- (3) `GrowFromEdge(rect, RIGHT, point_color=ORANGE, run_time=1.3)` नारंगी पट्टी को उसके बाउंडिंग बॉक्स के दाएँ किनारे से बाहर की ओर बढ़ाता है।

खंडों के बीच लेबल और ऑब्जेक्ट साथ-साथ फेड आउट होते हैं, जिससे फ़्रेम साफ़ रहता है।

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01-The-Grow-Family.mp4" controls width="560"></video>

> नोट:
>
> - `point_color=None` (डिफ़ॉल्ट) न पास करने के बिल्कुल बराबर है, दोनों ही ऑब्जेक्ट का अपना रंग बनाए रखते हैं; यदि आप "उद्गम का रंग बदलने" वाला प्रभाव चाहते हैं, तो स्पष्ट रूप से एक रंग दें।
> - जब `point` एक mobject हो तो उसका **केंद्र** लिया जाता है, इसलिए ऐसा mobject न दें जिसे अभी स्थित न किया गया हो।

---

इन्हें भी देखें: [Arrows और Spin-In वृद्धि](01b-Grow-GrowArrow-SpinInFromNothing.md) · [ज़ोर और फ़्लैशिंग](../ज़ोर-और-हाइलाइट्स/01-Indicate-और-Flash-Indicate-Flash-Blink.md) · [Transform Core](../रूपांतरण/01-ट्रांसफ़ॉर्म-कोर-A-को-B-में-बदलें.md)
