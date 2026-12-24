# StreamLines

एक ग्रिड पर "test particles" बिखेरता है, यूलर की विधि से क्षेत्र के अनुदिश उनके प्रक्षेपवक्र का समाकलन करता है और उन्हें चिकने वक्रों के रूप में खींचता है जो एक नज़र में प्रवाह की दिशा दिखा देते हैं; रंग डिफ़ॉल्ट रूप से क्षेत्र की तीव्रता के अनुसार ग्रेडिएंट से लिए जाते हैं। **निर्माण के समय प्रत्येक पूर्ण ट्रेस का सिमुलेशन होता है**, इसलिए बड़ा `virtual_time` निर्माण को धीमा कर देता है। RTM में समर्पित स्ट्रीम-लाइन रेंडरर नहीं है; यह सामान्य वेक्टर फ़ॉलबैक से होकर जाता है। परीक्षण में, पंक्ति-दर-पंक्ति निर्माण, सतत प्रवाह और सहज विंड-डाउन — सभी काम करते हैं (नीचे उदाहरण देखें)।

## class StreamLines (RTM generic vector fallback rendering)

```python
StreamLines(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, noise_factor: float | None = None, n_repeats = 1, dt = 0.05, virtual_time = 3, max_anchors_per_line = 100, padding = 3, stroke_width = 1, opacity = 1, **kwargs)
```

### पैरामीटर

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `func` | `Callable` | required | क्षेत्र फ़ंक्शन |
| `color` / `color_scheme` / `min_color_scheme_value` / `max_color_scheme_value` / `colors` | `ArrowVectorField` के समान | ऊपर के समान | रंग-संबंधी |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | कणों का **स्पॉन क्षेत्र** (`[min, max, step]`) |
| `three_dimensions` | `bool` | `False` | 3D स्ट्रीम लाइनें |
| `noise_factor` | `float \| None` | `None` → `step_y / 2` | प्रति स्पॉन बिंदु यादृच्छिक जिटर आयाम (पूर्णतः नियमित रूप से बचने के लिए) |
| `n_repeats` | `int` | `1` | प्रति स्पॉन बिंदु कितने कण पैदा करने हैं |
| `dt` | `float` | `0.05` | समाकलन चरण; छोटा = अधिक सटीक प्रक्षेपवक्र |
| `virtual_time` | `float` | `3` | प्रत्येक स्ट्रीम लाइन की सिम्युलेटेड "अवधि"; बड़ा = लंबी लाइनें और धीमा निर्माण |
| `max_anchors_per_line` | `int` | `100` | प्रति पंक्ति अधिकतम एंकर; अतिरिक्त को डेसिमेट किया जाता है (जटिलता घटती है, लंबाई नहीं) |
| `padding` | `float` | `3` | समाप्ति से पहले कोई कण स्पॉन बॉक्स से कितनी दूर जा सकता है |
| `stroke_width` | `float` | `1` | रेखा की चौड़ाई |
| `opacity` | `float` | `1` | अपारदर्शिता |
| `**kwargs` | - | - | `VectorField` को अग्रेषित किए जाते हैं |

**लौटाता है** एक `StreamLines`; प्रत्येक स्ट्रीम लाइन `stream_lines` एट्रिब्यूट में संग्रहीत होती है।

### एनिमेशन विधियाँ

| सिग्नेचर | आवृत्ति | प्रभाव |
| --- | --- | --- |
| `create(lag_ratio=None, run_time=None, **kwargs) -> AnimationGroup` | 🔴 | स्ट्रीम लाइनों को **यादृच्छिक क्रम** में एक-एक करके खींचता है; `run_time` डिफ़ॉल्ट रूप से `virtual_time` होता है, `lag_ratio` डिफ़ॉल्ट रूप से `run_time/2/line count` |
| `start_animation(warm_up=True, flow_speed=1, time_width=0.3, rate_func=linear, line_animation_class=ShowPassingFlash, **kwargs) -> None` | 🔴 | **सतत-प्रवाह** एनिमेशन शुरू करता है (एक updater जोड़ता है, कोई रिटर्न मान नहीं); `warm_up=True` पहले पंक्तियों को एक-एक करके जलाता है, और `time_width` प्रत्येक पंक्ति का वह अनुपात है जो एक बार में दिखाई देता है |
| `end_animation() -> AnimationGroup` | 🔴 | सतत एनिमेशन को सहजता से विंड डाउन करता है (`ValueError` उठाता है यदि `start_animation` कॉल नहीं किया गया हो); एक playable एनिमेशन लौटाता है |

#### उदाहरण: create पंक्तियों को यादृच्छिक क्रम में एक-एक करके खींचता है

एक `sx*sin + sy*cos` क्षेत्र, स्पॉन ग्रिड `x∈[-5.4,5.4]`, `y∈[-2.7,0.9]`, चरण 0.9, हेडर से साफ़ दूर रहने के लिए पूरा नीचे खिसकाया गया। एक समान टील रंग, रेखा चौड़ाई 4, `padding=0.45`, एंकर सीमा 50 और `virtual_time=3.0` लंबी, चिकनी सतत धारारेखाएँ देते हैं; `sl.create(run_time=2.3)` पंक्तियों को यादृच्छिक क्रम में एक-एक करके खींचता है।

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesCreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("02b-StreamLines-create", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ
        lab = Text("sl.create(run_time=..., lag_ratio=...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # सिग्नेचर लेबल
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # लेबल नीचे से फेड-इन होता है
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # क्षेत्र फ़ंक्शन
        sl = StreamLines(
            func,                                   # पैरामीटर "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width": thicker lines
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time": longer continuous streamlines
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=2.3), run_time=2.3)   # पंक्तियों को यादृच्छिक क्रम में एक-एक करके खींचें
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: निर्माण के समय प्रत्येक स्ट्रीम लाइन का पूरा प्रक्षेपवक्र पहले ही समाकलित हो चुका होता है। `virtual_time=3.0` लंबे प्रक्षेपवक्र के लिए 3 वर्चुअल सेकंड सिम्युलेट करता है, और `max_anchors_per_line=50` चापों को चिकना रखता है (ज़्यादा एंकर निर्माण को धीमा करते हैं); `padding=0.45` पंक्तियों को स्पॉन बॉक्स के किनारे पर कटने के बजाय थोड़ा बाहर बढ़ने देता है।

फिर `sl.create(run_time=2.3)` इन वक्रों को **यादृच्छिक क्रम** में एक-एक करके खींचता है — डिफ़ॉल्ट `lag_ratio` उन्हें स्वतः `run_time/2/line count` के रूप में फैला देता है, जिससे पूरे खंड को एक स्तरित वृद्धि लय मिलती है।

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-create.mp4" controls width="560"></video>

> नोट:
>
> - `create()` का `run_time` **डिफ़ॉल्ट रूप से `virtual_time`** होता है — इसे छोड़ दें तो ड्रॉ 3-सेकंड प्रतीक्षा जैसा दिखेगा।
> - बड़ा `virtual_time` निर्माण को धीमा कर देता है (निर्माण के समय पूरा ट्रेस समाकलित होता है); बड़े क्षेत्रों के लिए पहले इसे घटाएँ, या `max_anchors_per_line` घटाएँ।

#### उदाहरण: start_animation / end_animation सतत प्रवाह

वही स्ट्रीम लाइनें पहले `create` से खींची जाती हैं, फिर `start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)` सतत प्रवाह जोड़ता है, और 3.2 सेकंड बाद `win.play(sl.end_animation(), ...)` इसे सहजता से विंड डाउन करता है।

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("02b-StreamLines-flow", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ
        lab = Text("start_animation(flow_speed=1.5, time_width=0.5) ... end_animation()",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # सिग्नेचर लेबल
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # लेबल नीचे से फेड-इन होता है
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # क्षेत्र फ़ंक्शन
        sl = StreamLines(
            func,                                   # पैरामीटर "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width"
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time"
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=1.5), run_time=1.5)   # पहले स्ट्रीम लाइनें खींचें
        self.add(sl)   # "sl" को स्वयं दृश्य में डालें: updater इसी पर रहता है, और add के बिना पूरा क्षेत्र काला रहता है
        sl.start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)   # पैरामीटर "flow_speed" / "time_width"
        win.play(Wait(3.2))   # प्रकाश बिंदु 3.2 सेकंड तक पंक्तियों के साथ बहता रहता है
        win.play(sl.end_animation(), run_time=1.2)   # सतत एनिमेशन को सहजता से विंड डाउन करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `start_animation` **सीधे एक updater जोड़ता है** (इसका कोई रिटर्न मान नहीं है और इसे अपने आप `play` नहीं किया जा सकता), इसलिए इसे `win.play(Wait(3.2))` से पहले बस कॉल कर दें।

तीनों पैरामीटर में से प्रत्येक एक काम संभालता है:

- `flow_speed=1.5` तय करता है कि प्रकाश बिंदु कितनी तेज़ी से चलता है;
- `time_width=0.5` तय करता है कि प्रत्येक पंक्ति का कितना अंश एक बार में प्रकाशित होता है;
- `warm_up=False` "पंक्ति-दर-पंक्ति वार्म-अप" छोड़ देता है और तुरंत प्रवाह शुरू हो जाता है।

अंत में `end_animation()` एक playable एनिमेशन लौटाता है जो सतत प्रभाव को सहजता से बाहर निकालता है।

बीच की `self.add(sl)` पंक्ति छोड़ी नहीं जा सकती: `create` केवल **प्रत्येक अलग पंक्ति** को दृश्य में डालता है; `sl` समूह स्वयं दृश्य में नहीं होता, फिर भी updater `sl` पर रहता है। इसे जोड़े बिना, `begin()` पहले ही पंक्तियों को खाली तक ट्रिम कर चुका होता है और updater कभी नहीं चलता, इसलिए फ़्रेम पूरा काला रहता है (दोनों इंजनों पर समान मापा गया)।

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-flow.mp4" controls width="560"></video>

> नोट:
>
> - `end_animation()` तब `ValueError` उठाता है जब `start_animation` **कभी कॉल ही नहीं किया गया** हो; इसके विपरीत, केवल `start_animation` बिना विंड-डाउन के भी ठीक रेंडर होता है (फ़्रेम बस प्रवाहशील अवस्था में रहता है), परंतु इस API युग्म को ठीक से समझाने के लिए दोनों साथ आने चाहिए।
> - सतत एनिमेशन के दौरान प्रकाश बिंदु `Wait` के माध्यम से चलते रहते हैं, इसलिए फ़्रेम की सामग्री फ़्रेम-दर-फ़्रेम भिन्न होती है; दोनों इंजनों के बीच प्रकाश-बिंदु का फ़ेज़ थोड़ा भिन्न हो सकता है — यह सामान्य है।
> - **सबसे घातक खतरा `self.add(sl)` भूलना है** — लक्षण यह है कि प्रवाह शुरू होते ही पूरा स्ट्रीम-लाइन क्षेत्र गायब हो जाता है, बिना किसी त्रुटि के।

---

इन्हें भी देखें: [Vector Fields and Streamlines](02-सदिश-क्षेत्र-ArrowVectorField-और-VectorField.md) · [Graph and DiGraph](01-ग्राफ़-सिद्धांत-Graph-और-DiGraph.md) · [Graph Editing and Layout](01b-ग्राफ़-संपादन-और-लेआउट-रूपांतरण.md)
