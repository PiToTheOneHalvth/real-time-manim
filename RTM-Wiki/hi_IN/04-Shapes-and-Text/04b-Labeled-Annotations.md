# कोण और कॉलआउट बॉक्स (2): लेबल वाले एनोटेशन

लेबल वाली रेखा/बहुभुज क्लासें `mobject/geometry/labeled.py` में परिभाषित हैं और सभी `Label` पर आधारित हैं ("टेक्स्ट + बैकग्राउंड बॉक्स + फ़्रेम" का तीन-परत संयोजन)। प्रत्येक क्लास का एक उदाहरण है, और प्रत्येक उदाहरण उस क्लास के प्रत्येक **भरण योग्य पैरामीटर** को एक बार बदलता है।

> **config डिक्शनरी केवल तभी प्रभावी होती हैं जब लेबल एक स्ट्रिंग हो**: `label_config` / `box_config` / `frame_config` का उपयोग केवल तभी होता है जब `label` एक `str` हो (स्ट्रिंग को `MathTex` से रेंडर किया जाता है); जब आप सीधे एक तैयार `Text`/`MathTex` ऑब्जेक्ट पास करते हैं, तो तीनों डिक्शनरी अनदेखी की जाती हैं और ऑब्जेक्ट की अपनी शैली हावी होती है (उदाहरण का पहला ब्लॉक इसे प्रदर्शित करता है)।

## पैरामीटर

### `Label`

```python
def __init__(self, label: str | ManimTextLabel, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | required | लेबल सामग्री; एक **स्ट्रिंग** को `MathTex` से रेंडर किया जाता है (और केवल तभी नीचे दी गई तीनों डिक्शनरी प्रभावी होती हैं), या आप सीधे एक तैयार ऑब्जेक्ट पास कर सकते हैं |
| `label_config` | `dict \| None` | `None` | लेबल को पास की गई config (केवल स्ट्रिंग के लिए प्रभावी; डिफ़ॉल्ट हैं `color=WHITE`, `font_size=48`), जैसे `{"color": RED, "font_size": 72}` |
| `box_config` | `dict \| None` | `None` | बैकग्राउंड बॉक्स को पास की गई config, जैसे `{"color": TEAL, "fill_opacity": 0.8}` |
| `frame_config` | `dict \| None` | `None` | फ़्रेम को पास की गई config, जैसे `{"color": ORANGE, "stroke_width": 6}` |

एक `VGroup` (फ़्रेम + बैकग्राउंड बॉक्स + टेक्स्ट, तीन परतें) लौटाता है, जिसे आप पूर्ण रूप से `.scale()` और `.move_to()` कर सकते हैं।

#### उदाहरण: डिफ़ॉल्ट / तीनों डिक्शनरी में से प्रत्येक को एक बार बदला गया / एक तैयार ऑब्जेक्ट पास करना

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabelDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("04b-Label", font_size=30, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=0.5)   # write the title

        # —— default: white text + the default background box ——
        l1 = Label("x")   # the "label" parameter: a string is rendered with MathTex
        l1.move_to([-4.2, 1.2, 0])
        cap1 = Text('Label("x")', font_size=18, color=GREY_B).next_to(l1, DOWN, buff=0.3)
        win.play(FadeIn(l1), FadeIn(cap1), run_time=0.5)

        # —— label_config: only effective for string labels (colour / font size) ——
        l2 = Label("y", label_config={"color": RED, "font_size": 72})   # the "label_config" parameter
        l2.move_to([-0.6, 1.2, 0])
        cap2 = Text('label_config={"color": RED, "font_size": 72}', font_size=18, color=GREY_B).next_to(l2, DOWN, buff=0.3)
        win.play(FadeIn(l2), FadeIn(cap2), run_time=0.5)

        # —— box_config: colour and opacity of the background box ——
        l3 = Label("z", box_config={"color": TEAL, "fill_opacity": 0.8})   # the "box_config" parameter
        l3.move_to([3.0, 1.2, 0])
        cap3 = Text('box_config={"color": TEAL, "fill_opacity": 0.8}', font_size=18, color=GREY_B).next_to(l3, DOWN, buff=0.3)
        win.play(FadeIn(l3), FadeIn(cap3), run_time=0.5)

        # —— frame_config: colour and stroke width of the frame ——
        l4 = Label("w", frame_config={"color": ORANGE, "stroke_width": 6})   # the "frame_config" parameter
        l4.move_to([-4.2, -1.0, 0])
        cap4 = Text('frame_config={"color": ORANGE, "stroke_width": 6}', font_size=18, color=GREY_B).next_to(l4, DOWN, buff=0.3)
        win.play(FadeIn(l4), FadeIn(cap4), run_time=0.5)

        # —— when label is not a string, *_config is not read: use a ready-made mobject as the label ——
        l5 = Label(Text("hi", color=YELLOW, font_size=40),
                   label_config={"color": RED})   # the "label" parameter given a Mobject: config is ignored
        l5.move_to([-0.6, -1.0, 0])
        cap5 = Text("Label(Text(...))  config ignored", font_size=18, color=GREY_B).next_to(l5, DOWN, buff=0.3)
        win.play(FadeIn(l5), FadeIn(cap5), run_time=0.5)
        win.play(Wait(0.4))   # hold to see the result
        win.close()   # close the RTM window


# ===== Sample 2: LabeledLine —— a label on a line ===========================
```

यह कोड क्या करता है: पहला ब्लॉक डिफ़ॉल्ट शैली है। अगले तीन ब्लॉक प्रत्येक केवल एक डिक्शनरी बदलते हैं, और प्रत्येक के नीचे दिया गया कैप्शन बताता है कि यह ब्लॉक कौन सा पैरामीटर बदलता है:

- `label_config` (लाल टेक्स्ट, आकार 72);
- `box_config` (एक टील अर्ध-पारदर्शी बैकड्रॉप);
- `frame_config` (एक मोटा नारंगी फ़्रेम)।

अंतिम ब्लॉक सीधे एक `Text` को लेबल के रूप में पास करता है और फिर भी `label_config={"color": RED}` देता है, लेकिन स्क्रीन पर टेक्स्ट अब भी `Text` का अपना छोटा पीला टेक्स्ट है — यह दर्शाता है कि डिक्शनरी केवल स्ट्रिंग लेबल के लिए प्रभावी होती है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-label.mp4" controls width="560"></video>

> नोट: किसी तैयार `Text`/`MathTex` को पुनः शैली देने के लिए, उसे उसी ऑब्जेक्ट पर सेट करें (`Text("hi", color=YELLOW)`) और `label_config` से इसकी अपेक्षा न करें।

### `LabeledLine`

```python
def __init__(self, label: str | ManimTextLabel, label_position: float = 0.5, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, *args, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | required | रेखा पर लेबल (स्ट्रिंग को `MathTex` से रेंडर किया जाता है) |
| `label_position` | `float` | `0.5` | रेखा के अनुदिश लेबल की स्थिति का अनुपात (0 आरंभ से 1 अंत तक); उदाहरण क्रमशः 0.2 / 0.5 / 0.8 की तुलना करता है |
| `label_config` | `dict \| None` | `None` | लेबल config (केवल स्ट्रिंग लेबल के लिए प्रभावी) |
| `box_config` | `dict \| None` | `None` | बैकग्राउंड-बॉक्स config |
| `frame_config` | `dict \| None` | `None` | फ़्रेम config |
| `*args` / `**kwargs` | — | — | **`start`/`end` को कीवर्ड के रूप में लिखा जाना चाहिए** (`LabeledLine("3cm", start=..., end=...)`): सिग्नेचर के पहले 5 स्थितीय पैरामीटर `label` / `label_position` / `label_config` / `box_config` / `frame_config` द्वारा लिए जाते हैं, इसलिए 2रे से 6ठे पैरामीटर को स्थितीय रूप से पास करने से वे सभी खिसक जाते हैं (यह manim के एक अपस्ट्रीम बग से टकराता है, जिसे 98-Feature-List §5.2 में नोट किया गया है) |

#### उदाहरण: तीन `label_position` मान + config त्रयी + लेबल के रूप में एक तैयार ऑब्जेक्ट

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledLineDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("04b-LabeledLine", font_size=30, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=0.5)   # write the title

        # —— label_position: ratio of the label's position along the line (0 start to 1 end) ——
        for i, pos in enumerate([0.2, 0.5, 0.8]):   # the "label_position" parameter
            ln = LabeledLine("3cm", start=[-4.4, 1.5 - i * 1.5, 0], end=[-0.4, 1.5 - i * 1.5, 0],
                             label_position=pos)   # the "start / end must be keywords" parameters
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=0.5)   # the label slides along the line

        # —— the label_config / box_config / frame_config trio ——
        ln2 = LabeledLine("L", start=[1.6, 0.4, 0], end=[5.4, 0.4, 0],
                          label_config={"color": RED, "font_size": 64},
                          box_config={"color": TEAL, "fill_opacity": 0.8},
                          frame_config={"color": ORANGE, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(ln2, DOWN, buff=0.4)
        win.play(Create(ln2), FadeIn(cap2), run_time=0.6)

        # —— the same line can also take a ready-made mobject as the label ——
        ln3 = LabeledLine(Text("Tetra", color=YELLOW, font_size=32),
                          start=[1.6, -1.4, 0], end=[5.4, -1.4, 0], label_position=0.35)
        cap3 = Text("label=Text(...)  label_position=0.35", font_size=18, color=GREY_B).next_to(ln3, DOWN, buff=0.4)
        win.play(Create(ln3), FadeIn(cap3), run_time=0.6)
        win.play(Wait(0.4))   # hold to see the result
        win.close()   # close the RTM window


# ===== Sample 3: LabeledArrow —— the arrow version ==========================
```

यह कोड क्या करता है: चित्र एक बाएँ और एक दाएँ ब्लॉक में विभाजित होता है।

- बाईं ओर, तीन समान रेखाओं को क्रमशः `label_position` 0.2 / 0.5 / 0.8 मिलते हैं, और लेबल रेखा के अनुदिश बाएँ से दाएँ सरकता है।
- दाईं ओर, ऊपरी रेखा साथ में `label_config` / `box_config` / `frame_config` देती है (लाल टेक्स्ट, टील बैकड्रॉप, नारंगी फ़्रेम)।
- निचली एक `Text` को लेबल के रूप में पास करती है और `label_position` को 0.35 पर सेट करती है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledline.mp4" controls width="560"></video>

> नोट: `label_position=0` / `1` के साथ लेबल बिल्कुल एक अंतिम बिंदु पर बैठता है (रेखा खींचते समय अंतिम बिंदुओं पर जगह छोड़ें); `start`/`end` के अलावा अन्य पैरामीटर, जैसे रंग और स्ट्रोक चौड़ाई, फिर भी अंतर्निहित `Line` को कीवर्ड के रूप में पास किए जाते हैं।

### `LabeledArrow`

```python
def __init__(self, *args, **kwargs) -> None:   # forwards to LabeledLine / Arrow; signature is the same as LabeledLine
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `label` / `label_position` / `label_config` / `box_config` / `frame_config` | — | `LabeledLine` के समान | `LabeledLine` के समान पैरामीटर सेट |
| `start` / `end` | `array-like` | required | इसी तरह **कीवर्ड होने चाहिए** |
| `**kwargs` | — | — | बाकी सब कुछ `Arrow` को अग्रेषित करता रहता है (उदाहरण `color=GOLD` देता है) |

#### उदाहरण: दो `label_position` मान + config त्रयी

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledArrowDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("04b-LabeledArrow", font_size=30, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=0.5)   # write the title

        # —— the same set of parameters as LabeledLine, only the shape is an arrow ——
        for i, pos in enumerate([0.2, 0.6]):   # the "label_position" parameter
            arr = LabeledArrow("5m", start=[-4.4, 1.2 - i * 1.9, 0], end=[0.4, 1.2 - i * 1.9, 0],
                               label_position=pos, color=GOLD)   # colour and the like keep forwarding to Arrow
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(arr, DOWN, buff=0.35)
            win.play(Create(arr), FadeIn(cap), run_time=0.6)

        # —— the config trio works here too ——
        arr2 = LabeledArrow("A", start=[2.0, 0.2, 0], end=[5.6, 0.2, 0],
                            label_config={"color": RED, "font_size": 60},
                            box_config={"color": PURPLE, "fill_opacity": 0.8},
                            frame_config={"color": YELLOW, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(arr2, DOWN, buff=0.4)
        win.play(Create(arr2), FadeIn(cap2), run_time=0.6)
        win.play(Wait(0.4))   # hold to see the result
        win.close()   # close the RTM window


# ===== Sample 4: LabeledPolygram —— it finds the position inside the polygon ===
```

यह कोड क्या करता है: ऊपर के दो सुनहरे तीर केवल `label_position` (0.2 / 0.6) में भिन्न हैं; नीचे वाला पूरी config त्रयी देता है — लाल टेक्स्ट, बैंगनी बैकड्रॉप, पीला फ़्रेम — यह सिद्ध करता है कि यह `LabeledLine` के समान ही कॉन्फ़िगरेशन इंटरफ़ेस है, केवल आकृति एक तीर है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledarrow.mp4" controls width="560"></video>

> नोट: तीर के सिर की चौड़ाई रेखा की लंबाई में से घटती है, इसलिए समान `label_position` पर लेबल रेखा संस्करण की तुलना में थोड़ा आगे दिखता है; सटीक नियंत्रण के लिए, `label_position` को "अनुपात" के रूप में पढ़ें, प्रतिशत पैमाने के रूप में नहीं।

### `LabeledPolygram`

```python
def __init__(self, *vertex_groups: Point3DLike_Array, label: str | ManimTextLabel, precision: float = 0.01, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | required | **प्रत्येक शीर्ष समूह शीर्षों की एक पूरी रिंग होनी चाहिए**: `LabeledPolygram([v1, v2, v3], label=...)`. तीन बिंदुओं को तीन स्थितीय पैरामीटर के रूप में पास करने पर (`LabeledPolygram(v1, v2, v3, ...)`) `IndexError: too many indices for array: array is 1-dimensional, but 2 were indexed` उठता है (दोनों इंजनों पर मापा गया समान); एक खुली रिंग को स्वचालित रूप से बंद कर दिया जाता है |
| `label` | `str \| Mobject` | required | बहुभुज के "सबसे भीतरी बिंदु" (pole of inaccessibility) पर रखा गया लेबल |
| `precision` | `float` | `0.01` | PolyLabel एल्गोरिद्म की सटीकता, और यह **आकृति के पैमाने से मेल खानी चाहिए**: जब आकृति कुछ इकाइयों में फैली हो तो डिफ़ॉल्ट पर्याप्त है, लेकिन दसियों हजारों इकाइयों में फैली आकृति के लिए 1 से 10 चाहिए (उदाहरण 0.5 से तुलना करता है) |
| `label_config` | `dict \| None` | `None` | लेबल config |
| `box_config` | `dict \| None` | `None` | बैकग्राउंड-बॉक्स config |
| `frame_config` | `dict \| None` | `None` | फ़्रेम config |

यह केवल **एक** लेबल रखता है: जब कई शीर्ष समूह साथ में पास किए जाते हैं, तो PolyLabel उन सभी में से क्षेत्रफल के अनुसार सबसे बड़ी रिंग ढूँढता है और लेबल वहाँ रखता है, प्रत्येक रिंग के लिए एक लेबल नहीं।

#### उदाहरण: एकल रिंग / `precision` / दो रिंग / config त्रयी

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledPolygramDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("04b-LabeledPolygram", font_size=30, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=0.5)   # write the title

        # —— one vertex group (one closed ring): the label lands automatically at the "roomiest" spot inside the polygon ——
        ring = [[-5.4, -0.4, 0], [-3.4, -0.4, 0], [-4.4, 1.6, 0]]   # the "*vertex_groups" parameter: each group is one ring of vertices
        tri = LabeledPolygram(ring, label="A", color=TEAL)   # the "label" parameter
        win.play(Create(tri), FadeIn(Text("one ring, label=\"A\"", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— precision: the search precision of the PolyLabel algorithm, which must match the figure's scale ——
        square = [[-1.8, -0.6, 0], [1.4, -0.6, 0], [1.4, 1.6, 0], [-1.8, 1.6, 0]]
        big = LabeledPolygram(square, label="B", precision=0.5, color=GREEN)   # the "precision=0.5" parameter
        win.play(Create(big), FadeIn(Text("precision=0.5", font_size=18, color=GREY_B).next_to(big, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— several vertex groups: each ring closes on its own and the label lands in the largest one ——
        two = LabeledPolygram([[3.2, 0.2, 0], [5.6, 0.2, 0], [4.4, 1.8, 0]],   # first ring: the large triangle
                              [[6.0, 0.2, 0], [6.8, 0.2, 0], [6.4, 0.8, 0]],   # second ring: the small triangle
                              label="2x", color=ORANGE)   # the "*vertex_groups" parameter: two rings
        win.play(Create(two), FadeIn(Text("two rings, label=\"2x\"", font_size=18, color=GREY_B).next_to(two, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— the label config trio: label_config / box_config / frame_config ——
        poly = LabeledPolygram([[-5.4, -2.6, 0], [-3.4, -2.6, 0], [-4.4, -1.0, 0]],
                               label="C",
                               label_config={"color": RED, "font_size": 60},
                               box_config={"color": TEAL, "fill_opacity": 0.8},
                               frame_config={"color": ORANGE, "stroke_width": 5})
        win.play(Create(poly), FadeIn(Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(poly, DOWN, buff=0.35)),
                 run_time=0.6)
        win.play(Wait(0.5))   # hold to see the result
        win.close()   # close the RTM window
```

यह कोड क्या करता है: चार ब्लॉकों की तुलना की जाती है।

- बाईं ओर, एक त्रिभुज को केवल शीर्षों की एक रिंग दी जाती है (लेबल स्वचालित रूप से सबसे खुले आंतरिक स्थान पर पहुँच जाता है)।
- ऊपर केंद्र में वर्ग `precision` को 0.5 पर सेट करता है।
- ऊपर दाईं ओर शीर्षों की **दो पूरी रिंगें** साथ में पास की जाती हैं (एक बड़ा त्रिभुज + एक छोटा त्रिभुज) और लेबल बड़े वाले में पहुँच जाता है।
- नीचे बाईं ओर का चौथा त्रिभुज पूरी config त्रयी देता है — लाल टेक्स्ट, टील बैकड्रॉप, नारंगी फ़्रेम।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledpoly.mp4" controls width="560"></video>

> नोट: प्रत्येक शीर्ष समूह को "एक रिंग" के रूप में दें और एक ही सूची में विभिन्न रिंगों के निर्देशांक न मिलाएँ; जब `precision` आकृति के पैमाने से बड़ी हो जाती है तो खोज मोटी हो जाती है और लेबल की स्थिति खिसक सकती है, इसलिए "precision पैमाने से मेल खाती है" वाला संकेत सबसे सुरक्षित विकल्प है।

---

इन्हें भी देखें: [कोण और कॉलआउट बॉक्स](04-Angles-and-Callout-Boxes.md) · [बहुभुज और तारे](03-Polygons-and-Stars.md) · [VMobject शैलियाँ](07-VMobject-Styles.md)