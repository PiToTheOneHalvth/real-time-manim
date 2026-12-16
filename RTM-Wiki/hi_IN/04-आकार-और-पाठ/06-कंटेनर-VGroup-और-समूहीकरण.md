# कंटेनर: VGroup और समूहीकरण

ये सभी क्लासें `mobject/types/vectorized_mobject.py` में परिभाषित हैं। पाँचों क्लासों में से प्रत्येक के लिए एक उदाहरण है, और प्रत्येक उदाहरण उस क्लास के सभी **भरने योग्य पैरामीटर** एक बार बदलता है।

इनमें से `VDict` / `DashedVMobject` / `VectorizedPoint` / `CurvesAsSubmobjects` का पहले "अपना अलग क्लिप" नहीं था, और इस बार उन्हें भी शामिल किया गया है।

> **`VGroup` केवल वेक्टर ऑब्जेक्ट रखता है**: `VGroup(Circle, ImageMobject("x.png"))` `TypeError: Only values of type VMobject can be added as submobjects of ...` उत्पन्न करता है। छवियों जैसे गैर-वेक्टर ऑब्जेक्ट को आकृतियों के साथ रखने के लिए सामान्य-उद्देश्य वाला कंटेनर `Group` इस्तेमाल करें (यह प्रकार को सीमित नहीं करता; नीचे उदाहरण तुलना देखें)।
> **`VDict` में इंडेक्स key से होता है, स्थान से नहीं**: `vd["c"]` काम करता है, जबकि `vd[2]` `KeyError: 2` उत्पन्न करता है — यह एक डिक्शनरी है, सूची नहीं।

## पैरामीटर

### `VGroup`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | खाली हो सकता है | पैक करने के लिए वेक्टर ऑब्जेक्ट (खाली हो सकता है, और बाद में `add` कर सकते हैं); गैर-`VMobject` (जैसे `ImageMobject`) `TypeError` उत्पन्न करता है, ऐसी स्थिति में `Group` इस्तेमाल करें |

अक्सर इस्तेमाल होने वाले मेथड्स: `add(*vmobjects)`, `remove(*vmobjects)`, `arrange(direction, buff)`, `shift(...)`, स्थिति-आधारित इंडेक्सिंग `vg[i]` (`-1` अंतिम है), और पूरे समूह की स्टाइलिंग (`set_color_by_gradient` और इसी तरह के सभी सबमॉब्जेक्ट पर लागू होते हैं)।

#### उदाहरण: निर्माण / पूरे समूह का ट्रांसफ़ॉर्म / `add`+`remove` / इंडेक्स से रंग भरना / पूरे समूह का ग्रेडिएंट

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("06-VGroup", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— निर्माण: तीन आकृतियों को एक साथ पैक करें ——
        vg = VGroup(Circle(radius=0.5, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.5))   # "*vmobjects" पैरामीटर
        vg.arrange(RIGHT, buff=0.4).move_to([-3.4, 1.2, 0])   # "arrange(direction, buff)" मेथड
        cap = Text("VGroup(circle, square, triangle)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35)
        win.play(Create(vg), FadeIn(cap), run_time=1.2)

        # —— पूरे समूह का ट्रांसफ़ॉर्म: पूरा सेट एक साथ चलता है ——
        win.play(vg.animate.shift(RIGHT * 1.2).scale(1.15), run_time=1.3)   # पूरे समूह को दाएँ शिफ़्ट करें और बड़ा करें

        # —— add / remove: कभी भी सबमॉब्जेक्ट जोड़ें और हटाएँ (कैप्शन उसी स्थान पर अपडेट होता है, टेक्स्ट ओवरलैप नहीं होता) ——
        vg.add(Dot([1.6, 0, 0], color=RED, radius=0.14))   # "add(*vmobjects)" मेथड
        cap.become(Text("add(Dot)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeIn(vg[-1]), run_time=1.0)
        vg.remove(vg[1])   # "remove(*vmobjects)" मेथड: वर्ग को बाहर निकालें
        cap.become(Text("remove(square)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeOut(vg[1].copy().move_to(vg[1])), run_time=1.0)

        # —— एक-एक करके इंडेक्सिंग और रंग भरना: vg[i] एक सबमॉब्जेक्ट है ——
        vg2 = VGroup(*[Dot(point=[-4.0 + i * 0.9, -1.4, 0], radius=0.16) for i in range(7)])
        vg2[0].set_color(RED)   # स्थिति-आधारित इंडेक्सिंग
        vg2[3].set_color(TEAL)
        vg2[-1].set_color(GOLD)
        cap2 = Text("vg2[0] / vg2[3] / vg2[-1] coloured individually", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4)
        win.play(FadeIn(vg2), FadeIn(cap2), run_time=1.2)

        # —— पूरे समूह की स्टाइल: सभी सबमॉब्जेक्ट पर एक साथ लागू होती है ——
        win.play(vg2.animate.set_color_by_gradient(BLUE, PURPLE), run_time=1.3)
        cap2.become(Text("set_color_by_gradient applies to all", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4))
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: VDict —— नामों वाला कंटेनर ==========================
```

यह कोड क्या करता है: पहले वृत्त, वर्ग और त्रिभुज को एक `VGroup` में पैक किया जाता है और `arrange(RIGHT)` से क्षैतिज रूप से पंक्तिबद्ध किया जाता है।

- फिर पूरे समूह को एक साथ `shift`+`scale` किया जाता है, जो दिखाता है कि "समूह एक इकाई की तरह व्यवहार करता है"।
- फिर `add(Dot)` एक बिंदु जोड़ता है और `remove(vg[1])` वर्ग को बाहर निकालता है, इसलिए कंटेनर की सामग्री कभी भी बदल सकती है।
- दूसरा समूह सात बिंदुओं का है, जिन्हें क्रमशः `vg2[0]`, `vg2[3]` और `vg2[-1]` के ज़रिए लाल/टील/गोल्ड रंगा गया है, और अंत में पूरे समूह पर `set_color_by_gradient` लगाया जाता है ताकि समग्र प्रभाव दिखे।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vgroup.mp4" controls width="560"></video>

> नोट: `arrange` पूरे समूह को **फिर से लेआउट** करता है, केवल उसी को नहीं जिसे आपने जोड़ा है, इसलिए `add` के बाद आमतौर पर फिर से एक बार `arrange` करना पड़ता है। पूरे समूह की स्टाइल केवल स्टाइल बदलती है, सापेक्ष स्थितियाँ नहीं।

### `VDict`

```python
def __init__(self, mapping_or_iterable: Mapping[Hashable, VMobject] | Iterable[tuple[Hashable, VMobject]] = {}, show_keys: bool = False, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mapping_or_iterable` | `dict \| iterable` | `{}` | प्रारंभिक key-value जोड़े: एक डिक्शनरी या `[("key", mob), ...]` सूची (उदाहरण दोनों का उपयोग करता है) |
| `show_keys` | `bool` | `False` | प्रत्येक key को उसके सबमॉब्जेक्ट के बगल में टेक्स्ट के रूप में दिखाना है या नहीं; उदाहरण `True`/`False` की तुलना करता है |

अक्सर इस्तेमाल होने वाले मेथड्स: `add(mapping)`, `remove(key)`, `add_key_value_pair(key, value)`, `get_all_submobjects`; सबमॉब्जेक्ट को **key** से प्राप्त करें (`vd["c"]`) — स्थिति-आधारित इंडेक्स इस्तेमाल करने पर `KeyError: 2` उत्पन्न होता है।

#### उदाहरण: डिक्शनरी रूप / सूची रूप / key से प्राप्त करना / तीन जोड़ने-हटाने वाले मेथड्स

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VDictDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("06-VDict", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— डिक्शनरी रूप + show_keys=True: key प्रत्येक सबमॉब्जेक्ट के बगल में दिखाई जाती है ——
        vd = VDict({"c": Circle(radius=0.55, color=BLUE),
                    "s": Square(side_length=0.9, color=GREEN)},
                   show_keys=True)   # "mapping_or_iterable / show_keys" पैरामीटर
        vd.arrange(RIGHT, buff=1.1).move_to([-3.2, 1.2, 0])
        cap = Text('VDict({"c":…, "s":…}, show_keys=True)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4)
        win.play(FadeIn(vd), FadeIn(cap), run_time=1.2)

        # —— key-value सूची रूप + show_keys=False ——
        vd2 = VDict([("tri", Triangle(color=ORANGE).scale(0.55)),
                     ("dot", Dot([0.5, 0, 0], color=RED, radius=0.16))],
                    show_keys=False)   # "mapping_or_iterable" पैरामीटर को iterable दिया गया
        vd2.arrange(RIGHT, buff=1.0).move_to([1.6, 1.2, 0])
        win.play(FadeIn(vd2), FadeIn(Text('[("tri",…), ("dot",…)] show_keys=False', font_size=18, color=GREY_B).next_to(vd2, DOWN, buff=0.4)), run_time=1.2)

        # —— key से प्राप्त करना: vd["c"] उस सबमॉब्जेक्ट को प्राप्त करता है ——
        vd["c"].set_color(YELLOW)   # इंडेक्स/key से सबमॉब्जेक्ट प्राप्त करें
        cap.become(Text('vd["c"].set_color(YELLOW)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4))
        win.play(Wait(0.9), run_time=0.9)

        # —— add / add_key_value_pair / remove: कभी भी जोड़ें और हटाएँ (ध्यान दें, यह key से होता है, इंडेक्स से नहीं) ——
        vd3 = VDict({"t": Triangle(color=TEAL).scale(0.5),
                     "d": Dot([0.6, 0, 0], color=PURPLE, radius=0.14)})
        vd3.arrange(RIGHT, buff=0.9).move_to([-3.2, -1.6, 0])
        win.play(FadeIn(vd3), run_time=1.0)
        vd3.add({"s2": Square(side_length=0.6, color=GREEN)})   # "add(mapping)" मेथड
        vd3.add_key_value_pair("c2", Circle(radius=0.32, color=BLUE))   # "add_key_value_pair(key, value)" मेथड
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])
        cap3 = Text('add + add_key_value_pair + remove("t")', font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4)
        win.play(FadeIn(vd3["s2"]), FadeIn(vd3["c2"]), FadeIn(cap3), run_time=1.0)   # key से प्राप्त करना: vd3["s2"]
        vd3.remove("t")   # "remove(key)" मेथड
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])

        # —— get_all_submobjects: सबमॉब्जेक्ट की सूची बनाएँ और उन्हें एक साथ ले जाएँ ——
        subs = vd3.get_all_submobjects()   # "get_all_submobjects()" मेथड
        win.play(vd3.animate.shift(RIGHT * 0.8), run_time=1.2)
        cap3.become(Text("get_all_submobjects() -> %d items" % len(subs), font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4))
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: DashedVMobject —— डैशिंग =================================
```

यह कोड क्या करता है: उदाहरणों का यह समूह `VDict` के उपयोग के कई तरीके दिखाता है।

- पहला उदाहरण डिक्शनरी `{"c": circle, "s": square}` को `show_keys=True` के साथ उपयोग करता है, और स्क्रीन पर प्रत्येक आकृति की key उसके बगल में दिखाई देती है।
- दूसरा `[("tri", …), ("dot", …)]` को `show_keys=False` के साथ उपयोग करता है।
- फिर `vd["c"].set_color(YELLOW)` उस सबमॉब्जेक्ट को key से प्राप्त करके उसका रंग बदलता है।
- अंत में `add({"s2": …})`, `add_key_value_pair("c2", …)` और `remove("t")` जोड़ना और हटाना दर्शाते हैं, और `get_all_submobjects()` से मिली संख्या एक रीडआउट के रूप में प्रिंट होती है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vdict.mp4" controls width="560"></video>

> नोट: `show_keys=True` से जोड़ा गया key-नाम वाला टेक्स्ट भी एक सबमॉब्जेक्ट है और बाकी के साथ `arrange` / `shift` होता है, इसलिए एनिमेट करते समय याद रखें कि वे भी समूह में हैं। `get_all_submobjects()` key-नाम वाले टेक्स्ट को भी गिनता है, इसलिए संख्या "आकृतियों की संख्या" से बड़ी हो सकती है।

### `DashedVMobject`

```python
def __init__(self, vmobject: VMobject, num_dashes: int = 15, dashed_ratio: float = 0.5, dash_offset: float = 0, color: ManimColor = WHITE, equal_lengths: bool = True, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | आवश्यक | डैश करने वाला ऑब्जेक्ट (केवल सीधी रेखाओं तक सीमित नहीं; वृत्त, आयत और वक्र सभी काम करते हैं) |
| `num_dashes` | `int` | `15` | डैश खंडों की संख्या; उदाहरण 10 / 40 की तुलना करता है |
| `dashed_ratio` | `float` | `0.5` | ठोस भाग द्वारा लिया गया अनुपात; `0.1` इसे बिंदुदार रेखा बना देता है |
| `dash_offset` | `float` | `0` | प्रारंभ ऑफ़सेट (पथ पर डैश कहाँ से शुरू होते हैं) |
| `color` | `ManimColor` | `WHITE` | रंग |
| `equal_lengths` | `bool` | `True` | क्या खंड लंबाई में समान हैं; `False` चाप-लंबाई अनुपात से विभाजित करता है (लंबे खंड और लंबे होते हैं) |

#### उदाहरण: `num_dashes` / `dashed_ratio` / `dash_offset` / `equal_lengths` / एक अलग आकृति

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DashedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("06-DashedVMobject", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— num_dashes: डैश खंडों की संख्या (10 बनाम 40) ——
        base = Circle(radius=0.85, color=BLUE)
        d10 = DashedVMobject(base, num_dashes=10, color=BLUE).move_to([-4.6, 1.3, 0])   # "vmobject / num_dashes" पैरामीटर
        d40 = DashedVMobject(base, num_dashes=40, color=TEAL).move_to([-1.8, 1.3, 0])
        win.play(FadeIn(d10), FadeIn(Text("num_dashes=10", font_size=18, color=GREY_B).next_to(d10, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(d40), FadeIn(Text("num_dashes=40", font_size=18, color=GREY_B).next_to(d40, DOWN, buff=0.25)), run_time=1.0)

        # —— dashed_ratio: ठोस अनुपात (0.5 बनाम 0.1) ——
        d50 = DashedVMobject(base, num_dashes=20, dashed_ratio=0.5, color=ORANGE).move_to([1.2, 1.3, 0])   # "dashed_ratio" पैरामीटर
        ddot = DashedVMobject(base, num_dashes=20, dashed_ratio=0.1, color=YELLOW).move_to([4.0, 1.3, 0])
        win.play(FadeIn(d50), FadeIn(Text("dashed_ratio=0.5", font_size=18, color=GREY_B).next_to(d50, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(ddot), FadeIn(Text("dashed_ratio=0.1 (dotted)", font_size=18, color=GREY_B).next_to(ddot, DOWN, buff=0.25)), run_time=0.5)

        # —— dash_offset: प्रारंभ ऑफ़सेट (पथ पर डैश कहाँ से शुरू होते हैं) ——
        off0 = DashedVMobject(base, num_dashes=12, color=GREEN).move_to([-4.6, -1.6, 0])   # "dash_offset" पैरामीटर, डिफ़ॉल्ट रूप से 0
        off5 = DashedVMobject(base, num_dashes=12, dash_offset=0.5, color=PURPLE).move_to([-1.8, -1.6, 0])
        win.play(FadeIn(off0), FadeIn(Text("dash_offset=0", font_size=18, color=GREY_B).next_to(off0, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(off5), FadeIn(Text("dash_offset=0.5", font_size=18, color=GREY_B).next_to(off5, DOWN, buff=0.25)), run_time=1.0)

        # —— equal_lengths=False: खंड असमान हैं (लंबे खंड अभी भी चाप-लंबाई अनुपात का पालन करते हैं) ——
        circle = Circle(radius=0.85, color=BLUE).move_to([1.2, -1.6, 0])
        eq = DashedVMobject(circle, num_dashes=12, equal_lengths=False, color=GOLD).move_to([1.2, -1.6, 0])   # "equal_lengths" पैरामीटर
        win.play(FadeIn(eq), FadeIn(Text("equal_lengths=False", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.25)), run_time=1.0)

        # —— केवल वृत्तों तक सीमित नहीं: कोई भी वेक्टर ऑब्जेक्ट डैश किया जा सकता है ——
        rr = DashedVMobject(Rectangle(width=2.4, height=1.2, color=RED), num_dashes=24,
                            dashed_ratio=0.6, color=RED).move_to([4.0, -1.6, 0])
        win.play(FadeIn(rr), FadeIn(Text("a rectangle can be dashed too", font_size=18, color=GREY_B).next_to(rr, DOWN, buff=0.25)), run_time=0.5)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 4: VectorizedPoint —— अदृश्य एंकर ====================
```

यह कोड क्या करता है: एक ही चाप का उपयोग करके लगातार कई पैरामीटर तुलनाएँ दिखाई गई हैं।

- `num_dashes` 10 और 40 है, जो डैश खंडों की संख्या दिखाता है।
- `dashed_ratio` 0.5 और 0.1 है, और बाद वाला बिंदुदार रेखा है।
- `dash_offset` 0 और 0.5 है, जो डैश को पथ के साथ समग्र रूप से खिसकाता है।
- `equal_lengths=False` चाप-लंबाई अनुपात से विभाजित करता है, इसलिए लंबे खंड और लंबे हो जाते हैं।
- अंत में एक आयत को भी डैश किया जाता है, जो सिद्ध करता है कि यह आकृति के प्रकार पर निर्भर नहीं है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-dashed.mp4" controls width="560"></video>

> नोट: `dashed_ratio` "एक खंड का वह भाग जो ठोस है" है, इसलिए `num_dashes=20, dashed_ratio=0.5` अधिक घना दिखता है। `equal_lengths=False` वृत्त जैसे समान चाप-लंबाई वाले ऑब्जेक्ट पर कोई अंतर नहीं दिखाता, और केवल दीर्घवृत्त या वक्र पथ पर दिखाई देता है।

### `VectorizedPoint`

```python
def __init__(self, location: Point3DLike = ORIGIN, color: ManimColor = BLACK, fill_opacity: float = 0, stroke_width: float = 0, artificial_width: float = 0.01, artificial_height: float = 0.01, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `location` | `array-like` | `ORIGIN` | बिंदु की स्थिति |
| `color` | `ManimColor` | `BLACK` | रंग (डिफ़ॉल्ट रूप से काला, इसलिए लगभग अदृश्य) |
| `fill_opacity` | `float` | `0` | फ़िल ओपेसिटी; उदाहरण इसे एक छोटा दृश्य बिंदु बनाने के लिए `1.0` देता है |
| `stroke_width` | `float` | `0` | स्ट्रोक चौड़ाई; उदाहरण `0` देता है (केवल फ़िल) |
| `artificial_width` | `float` | `0.01` | **रिपोर्ट की गई चौड़ाई** (यह `p.width` और संरेखण गणित को प्रभावित करती है, वास्तव में खींचे गए आकार को नहीं); उदाहरण `0.8` का उपयोग करता है |
| `artificial_height` | `float` | `0.01` | रिपोर्ट की गई ऊँचाई; उदाहरण `0.5` का उपयोग करता है |

मेथड्स: `get_location()`, `set_location(new_loc)`। इसका उपयोग अक्सर स्थिति निर्धारण एंकर या संरेखण संदर्भ के रूप में होता है।

#### उदाहरण: डिफ़ॉल्ट रूप से अदृश्य / रिपोर्ट किए गए आकार को बढ़ाना / दृश्य बिंदु बनना / इसे एंकर के रूप में खिसकाना

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VectorizedPointDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("06-VectorizedPoint", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: पूरी तरह अदृश्य, लेकिन यह बहुत छोटा "रिपोर्ट किया गया आकार" रखता है ——
        p = VectorizedPoint(location=[-4.6, 1.5, 0])   # "location" पैरामीटर
        box = Rectangle(width=p.width + 0.4, height=p.height + 0.4,
                        color=GREY_B).move_to(p.get_location())
        cap = Text("default 0.01 x 0.01", font_size=16, color=GREY_B).next_to(box, DOWN, buff=0.3)
        win.play(Create(box), FadeIn(cap), run_time=1.2)

        # —— artificial_width / artificial_height: "रिपोर्ट किए गए आकार" को बढ़ाएँ ——
        p2 = VectorizedPoint(location=[-1.6, 1.5, 0], artificial_width=0.8,
                             artificial_height=0.5)   # "artificial_width / artificial_height" पैरामीटर
        box2 = Rectangle(width=p2.width + 0.2, height=p2.height + 0.2,
                         color=GREY_B).move_to(p2.get_location())
        cap2 = Text("artificial 0.8 x 0.5", font_size=16, color=GREY_B).next_to(box2, DOWN, buff=0.3)
        win.play(Create(box2), FadeIn(cap2), run_time=1.2)

        # —— color / fill_opacity / stroke_width: इसे एक छोटा दृश्य बिंदु के रूप में भी खींचा जा सकता है ——
        p3 = VectorizedPoint(location=[1.6, 1.5, 0], color=RED, fill_opacity=1.0,
                             stroke_width=0, artificial_width=0.06,
                             artificial_height=0.06)   # "color / fill_opacity / stroke_width" पैरामीटर
        dot = Dot(p3.get_location(), color=YELLOW, radius=0.05)
        cap3 = Text("visible (fill_opacity=1)", font_size=16, color=GREY_B).next_to(p3.get_location(), DOWN, buff=0.35)
        win.play(FadeIn(dot), FadeIn(cap3), run_time=1.2)

        # —— get_location / set_location: इसे एंकर के रूप में इधर-उधर ले जाएँ ——
        target = Dot([-3.0, -1.9, 0], color=TEAL, radius=0.1)
        p.set_location([-3.0, -1.9, 0])   # "set_location(new_loc)" मेथड
        win.play(FadeIn(target), run_time=0.9)

        # —— एंकर का उपयोग करके दूसरे ऑब्जेक्ट को स्थिति दें: बॉक्स को वहाँ ले जाएँ जहाँ अब यह है ——
        win.play(box.animate.move_to(p.get_location()), run_time=1.5)   # "get_location()" मेथड
        cap.become(Text("set_location + get_location: the box follows the anchor", font_size=16, color=GREY_B).next_to(target, DOWN, buff=0.4))
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 5: CurvesAsSubmobjects —— खंडों में विभाजित करना ============
```

यह कोड क्या करता है:

- पहला बिंदु डिफ़ॉल्ट पैरामीटर उपयोग करता है और स्क्रीन पर कुछ नहीं दिखता, लेकिन इसके `p.width`/`p.height` से खींचा गया ग्रे बॉक्स इसका "रिपोर्ट किया गया आकार" (0.01×0.01) दर्शाता है।
- दूसरा बिंदु `artificial_width`/`artificial_height` को 0.8×0.5 तक बढ़ाता है और ग्रे बॉक्स स्पष्ट रूप से बड़ा होता है — यह दिखाते हुए कि ये दो पैरामीटर केवल **रिपोर्ट किए गए आकार** को बदलते हैं, दृश्य को नहीं।
- केवल जब तीसरा बिंदु `color=RED, fill_opacity=1` चालू करता है, तब यह एक छोटा दृश्य बिंदु के रूप में खींचा जाता है।
- अंत में `p.set_location(...)` पहले बिंदु को नीचे बाईं ओर ले जाता है, और `box.animate.move_to(p.get_location())` ग्रे बॉक्स को उसका पीछा करने देता है, जो "एंकर + `get_location()` स्थिति निर्धारण" दर्शाता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vpoint.mp4" controls width="560"></video>

> नोट: डिफ़ॉल्ट रूप से यह अदृश्य भी है और आकार में केवल 0.01 है, इसलिए जब आप इसे `VGroup` में जोड़कर `arrange` करते हैं, तो यह कोई अंतराल नहीं खोलेगा — अंतराल पाने के लिए `artificial_width/height` बढ़ाएँ।

### `CurvesAsSubmobjects`

```python
def __init__(self, vmobject: VMobject, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | आवश्यक | विभाजित करने वाला ऑब्जेक्ट; परिणामी सबमॉब्जेक्ट की संख्या = इसके उप-वक्र खंडों की संख्या (उदाहरण खंडों की संख्या प्रिंट करता है) |

किसी संयुक्त पथ ऑब्जेक्ट के प्रत्येक उप-वक्र खंड को अलग सबमॉब्जेक्ट में विभाजित करता है, जो प्रति-खंड हैंडलिंग (प्रति-खंड एनिमेशन, प्रति-खंड रंग भरना) के लिए सुविधाजनक है।

#### उदाहरण: एक वृत्त को विभाजित करना + प्रति खंड रंग भरना + प्रति खंड खिसकाना + `Star` पर प्रति-खंड रंग

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CurvesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("06-CurvesAsSubmobjects", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— एक वृत्त कई Bézier वक्र खंडों से बना है: विभाजित होने पर आप उन्हें एक-एक करके गिन सकते हैं ——
        cs = CurvesAsSubmobjects(Circle(radius=1.1, color=BLUE))   # "vmobject" पैरामीटर
        cs.move_to([-3.4, 0.4, 0])
        cap = Text("circle -> %d segments" % len(cs), font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8)
        win.play(Create(cs), FadeIn(cap), run_time=1.3)

        # —— प्रति खंड रंग भरना: प्रत्येक खंड एक अलग सबमॉब्जेक्ट है ——
        colors = [RED, ORANGE, YELLOW, GREEN, TEAL, BLUE, PURPLE, GOLD]
        cap.become(Text("set_color per segment: each is its own submobject", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))
        for i, part in enumerate(cs):
            win.play(part.animate.set_color(colors[i % len(colors)]), run_time=0.5)
        win.play(*[part.animate.shift(DR * 0.22 * (i % 3)) for i, part in enumerate(cs)],
                 run_time=1.2)
        cap.become(Text("per-segment set_color", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))

        # —— प्रति-खंड एनिमेशन: प्रत्येक खंड को थोड़ा अलग खिसकाएँ, जो सिद्ध करता है कि वे स्वतंत्र हैं ——

        # —— अधिक जटिल ऑब्जेक्ट विभाजित करें: `Star` की बहु-खंड सीधी रेखाओं को भी प्रति खंड रंगा जा सकता है ——
        star = Star(outer_radius=1.2, color=TEAL)
        cs2 = CurvesAsSubmobjects(star)   # "vmobject" पैरामीटर
        cs2.scale(0.85).move_to([2.6, 0.4, 0])
        cap2 = Text("Star -> %d segments" % len(cs2), font_size=18, color=GREY_B).next_to(cs2, DOWN, buff=0.4)
        win.play(Create(cs2), FadeIn(cap2), run_time=1.5)

        # —— विभाजित खंडों पर ग्रेडिएंट: प्रति खंड रंग भरना अधिक सुविधाजनक है ——
        win.play(cs2.animate.set_color_by_gradient(ORANGE, PURPLE), run_time=1.5)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है:

- एक वृत्त `CurvesAsSubmobjects` को दिया जाता है और कैप्शन खंडों की संख्या प्रिंट करता है (एक वृत्त के 8 Bézier वक्र खंड)।
- फिर `cs[i].set_color(...)` प्रत्येक खंड को अलग रंग देता है और `cs[i].shift(...)` प्रत्येक को थोड़ा अलग खिसकाता है, जो सिद्ध करता है कि वे स्वतंत्र हैं।
- दूसरा समूह एक `Star` (10 सीधे खंड) को विभाजित करता है, कैप्शन उसी तरह खंडों की संख्या प्रिंट करता है, और अंत में विभाजित खंडों पर पूरे समूह का ग्रेडिएंट लगाया जाता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-curves.mp4" controls width="560"></video>

> नोट: विभाजित सबमॉब्जेक्ट **अभी भी मूल वक्र खंड ही हैं** (बस अलग ऑब्जेक्ट के रूप में), इसलिए उन्हें समग्र रूप से `shift` करने पर वे बिखर जाते हैं — जो इसका सबसे सामान्य उपयोग भी है ("खंडों का उड़ना / प्रति-खंड हाइलाइटिंग")।

---

इन्हें भी देखें: [मूल आकार](01-आधारभूत-आकृतियाँ-1-चाप-वृत्त-और-बिंदु.md) · [बहुभुज और तारे](03-बहुभुज-और-तारे-1-Polygram-परिवार.md) · [VMobject स्टाइल](07-VMobject-शैलियाँ-1-फ़िल-स्ट्रोक-और-पूर्ण-ऑब्जेक्ट-शैली.md)
