# पथ के अनुदिश गति और होमोटॉपी (MoveAlongPath / Homotopy)

मैनुअल के "7.2 Move along a path" और "7.3 Homotopy (pointwise function driven)" के दो मुख्य क्लास: एक किसी वस्तु को सदिश पथ के अनुदिश आनुपातिक रूप से आगे बढ़ाता है, दूसरा पूरी आकृति को बिंदु-दर-बिंदु `(x, y, z, t) -> (x', y', z')` से पुनःमापित करता है।

दोनों क्लास रेंडर-योग्य सत्यापित हैं (ये RTM-मूल कार्यान्वयन से गुज़रते हैं), और दोनों उदाहरणों का अपना क्लिप है। उसी अनुभाग की अन्य तीन क्लास [More Homotopy Classes](02b-शेष-होमोटॉपी-क्लासें-Smoothed-Complex-PhaseFlow.md) में हैं।

## पैरामीटर

### MoveAlongPath

```python
MoveAlongPath(mobject, path, suspend_mobject_updating=False, **kwargs)
```

`MoveAlongPath(Animation)` को इनहेरिट करता है, `animation/movement.py` से। यह किसी वस्तु को **किसी अन्य VMobject के पथ के अनुदिश आनुपातिक रूप से** आगे बढ़ाता है (हर फ़्रेम में यह `path.point_from_proportion(rate_func(alpha))` लेता है और `move_to` करता है); यह "किसी बिंदु द्वारा प्रक्षेपपथ का अनुसरण" और "किसी वस्तु का वक्र के अनुदिश गमन" का मानक उत्तर है।

नोट: यह केवल स्थिति बदलता है, अभिविन्यास नहीं बदलता।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | वह वस्तु जिसे गति दी जा रही है |
| `path` | `VMobject` | — | पथ। केवल सदिश वस्तुएँ **स्वीकार करता है**: `Line`, `Arc`, `Circle`, कोई कस्टम `VMobject`… |
| `suspend_mobject_updating` | `bool` | `False` | updater को निलंबित करना है या नहीं (जब पथ को updater चाहिए तो `False` रखें; जिस पथ में कोई updater न हो, वहाँ `True`/`False` एक जैसे दिखते हैं) |
| `**kwargs` | `Any` | — | `Animation` के सामान्य पैरामीटर (`run_time`, `rate_func`, `lag_ratio`…) |

> **रिटर्न**: `Animation` (इसे `play` को दें ताकि चले)।

#### उदाहरण: एक नारंगी बिंदु खींचे गए वृत्ताकार पथ की एक परिक्रमा करता है

पहले एक धूसर वृत्ताकार पथ खींचा जाता है (ताकि प्रक्षेपपथ दिखाई दे), और एक नारंगी बिंदु स्थिर दर पर उसके अनुदिश पूरी एक परिक्रमा चलता है।

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait

class MoveAlongPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("02-MoveAlongPath", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        sig = Text("MoveAlongPath(dot, path, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        path = Circle(radius=1.9, color=GREY_B).shift(DOWN * 0.9)   # धूसर वृत्ताकार पथ
        dot = Dot(radius=0.14, color=ORANGE).move_to(path.point_from_proportion(0.0))   # प्रारंभ बिंदु पर नारंगी बिंदु
        win.play(FadeIn(sig, shift=DOWN), FadeIn(dot), run_time=0.9)   # लेबल और बिंदु को फ़ेड इन करें
        win.play(Create(path, run_time=1.5, rate_func=linear))   # पथ खींचें (ताकि प्रक्षेपपथ दिखाई दे)
        win.play(MoveAlongPath(dot, path, run_time=3.2, rate_func=linear))   # पैरामीटर "path / run_time / rate_func"
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले `Create` से धूसर वृत्ताकार पथ को स्वयं खींचता है, फिर `MoveAlongPath(dot, path, run_time=2.0, rate_func=linear)` हर फ़्रेम में `path.point_from_proportion(alpha)` लेकर नारंगी बिंदु को प्रक्षेपपथ पर आगे बढ़ाता है — केवल स्थिति बदलती है, अभिविन्यास नहीं। `rate_func=linear` पूरी परिक्रमा को एक समान बनाता है।

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-movealongpath.mp4" controls width="560"></video>

> नोट:
>
> - `rate_func` सीधे पथ के अनुदिश गति की वक्र निर्धारित करता है: `linear` स्थिर दर है, `smooth` दोनों सिरों पर धीमा और बीच में तेज़ है।
> - पथ की आकृति बदलें तो अगला नमूनाकृत बिंदु भी उसके साथ बदल जाता है, इसीलिए कोई पथ दृश्य प्रक्षेपपथ रेखा के रूप में अर्थपूर्ण होता है।

### Homotopy

```python
Homotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

`Homotopy(Animation)` को इनहेरिट करता है, `animation/movement.py` से। यह आपके दिए फ़ंक्शन `(x, y, z, t) -> (x', y', z')` के माध्यम से पूरी आकृति को **बिंदु-दर-बिंदु पुनःमापित** करता है, जहाँ `t` 0 से 1 तक जाता है।

यह "तरंग में धकेला गया एक खंड" या "बहता हुआ श्लेष" जैसी पूर्ण-शरीर सतत विकृतियाँ उत्पन्न कर सकता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | पुराने निर्देशांक और समय इनपुट लेता है, नए निर्देशांक आउटपुट देता है। कोई भी चार-आर्ग्युमेंट फ़ंक्शन **स्वीकार करता है** (जैसे `lambda x, y, z, t: (x, y + .3*np.sin(x+2*PI*t), z)`) |
| `mobject` | `Mobject` | — | वह वस्तु जिसे विकृत किया जा रहा है (हर फ़्रेम में प्रारंभिक अवस्था की एक प्रति से पुनर्गणना) |
| `run_time` | `float` | `3` | अवधि (सेकंड) |
| `apply_function_kwargs` | `dict \| None` | `None` | `Mobject.apply_function` को अग्रेषित पैरामीटर (जैसे `about_point` / `about_edge`)। पहले से स्वीकार और अग्रेषित (2026-10-16 को पूर्ण, परीक्षण `tests/test_gap_transform_motion.py`): अनैध कुंजी निर्माण के समय `TypeError` उठाती है; न पास करने पर व्यवहार पहले जैसा बिट-दर-बिट समान रहता है |
| `**kwargs` | `Any` | — | `Animation` के सामान्य पैरामीटर (`rate_func`…) |

> **रिटर्न**: `Animation` (इसे `play` को दें ताकि चले)।

#### उदाहरण: एक आयत बिंदु-दर-बिंदु तरंगदार पट्टी में पुनःमापित

एक पीला आयत 2 सेकंड में `wave(x, y, z, t)` द्वारा फ़्रेम-दर-फ़्रेम पुनःमापित होकर उठती-गिरती तरंगदार पट्टी बन जाता है।

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait


class HomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("02-Homotopy", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        sig = Text("Homotopy(wave, rect, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        rect = Rectangle(width=4.4, height=1.6, color=YELLOW).set_fill(YELLOW, 0.35).shift(DOWN * 1.2)   # पीला आयत
        win.play(FadeIn(sig, shift=DOWN), FadeIn(rect), run_time=0.9)   # लेबल और आयत को फ़ेड इन करें

        def wave(x, y, z, t):   # पैरामीटर "homotopy": (x, y, z, t) -> (x', y', z')
            return (x, y + 0.45 * np.sin(2.2 * x + 2.0 * np.pi * t), z)

        win.play(Homotopy(wave, rect, run_time=3.2, rate_func=linear))   # पैरामीटर "homotopy / run_time / rate_func"
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `Homotopy(wave, rect, run_time=2.0, rate_func=linear)` 2 सेकंड में आयत के प्रत्येक शीर्ष को फ़्रेम-दर-फ़्रेम `wave(x, y, z, t)` से पुनःमापित करता है — `x` और समय के अनुसार बदलती एक ज्या (sine) `y` के अनुदिश जोड़ी जाती है, इसलिए आयत आगे-पीछे उठती-गिरती एक तरंगदार पट्टी बन जाता है।

`t` 0 से 1 तक जाता है और फ़ंक्शन कोई अवशिष्ट विस्थापन नहीं छोड़ता, इसलिए अंत में यह अपनी मूल आकृति में लौट आता है।

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-homotopy.mp4" controls width="560"></video>

> नोट: `Homotopy` हर फ़्रेम की **प्रारंभिक अवस्था की प्रति** से पुनर्गणना करता है, इसलिए यह समाप्त होते समय "किसी मध्यवर्ती अवस्था में रुक जाएगा" ऐसी अपेक्षा न रखें; स्मूथ किए गए संस्करण (जो हर फ़्रेम में `make_smooth()` कॉल करता है) के लिए [More Homotopy Classes](02b-शेष-होमोटॉपी-क्लासें-Smoothed-Complex-PhaseFlow.md) में `SmoothedVectorizedHomotopy` देखें।

---

इन्हें भी देखें: [Rotation animations](01-रोटेशन-एनिमेशन-Rotate-और-Rotating.md) · [More Homotopy Classes](02b-शेष-होमोटॉपी-क्लासें-Smoothed-Complex-PhaseFlow.md) · [Updater Animations](../अपडेटर-एनिमेशन/01-Updater-एनिमेशन-और-updater-टूल्स-UpdateFromFunc-और-इसके-साथी.md)
