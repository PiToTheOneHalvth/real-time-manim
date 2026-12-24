# 3D सतहें: Surface, Sphere, Torus

`Surface` पैरामीट्रिक सतहों के लिए सामान्य प्रवेश-बिंदु है; `Sphere` / `Torus` (और [Cone / Cylinder](01b-बुनियादी-3D-ऑब्जेक्ट-2-रेखा-खंड-तीर-और-परिक्रमण-ठोस.md)) सभी इसके उपवर्ग हैं। इस पृष्ठ पर हर `Surface` उपवर्ग का रंग बदलने के लिए **निर्माण के बाद `.set_color(...)` कॉल करना** आवश्यक है — `color=` कंस्ट्रक्टर पैरामीटर अपस्ट्रीम में निगल लिया जाता है और कोई प्रभाव नहीं डालता (प्रत्येक अनुभाग में नोट देखें)।

## Surface

```python
Surface(func: Callable[[float, float], np.ndarray], u_range: tuple[float, float] = (0, 1), v_range: tuple[float, float] = (0, 1), resolution: int | Sequence[int] = 32, surface_piece_config: dict = {}, fill_color: ParsableManimColor = BLUE_D, fill_opacity: float = 1.0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = [BLUE_D, BLUE_E], stroke_color: ParsableManimColor = LIGHT_GREY, stroke_width: float = 0.5, should_make_jagged: bool = False, pre_function_handle_to_anchor_scale_factor: float = 0.00001, **kwargs)
```

`func(u, v) -> (x, y, z)` से एक सतह परिभाषित करें; इसे `resolution` चेकरबोर्ड सेलों में काटा जाता है। अक्षों के साथ आप आमतौर पर `lambda u, v: axes.c2p(...)` लिखते हैं।

रंग भरने के लिए दो विधियाँ सामान्यतः उपयोग होती हैं: `set_fill_by_checkerboard(*colors, opacity=None)` रंगों को `(u_index + v_index) % n` के अनुसार चक्रित करती है, और `set_fill_by_value` निर्देशांक मान के अनुसार ग्रेडिएंट लागू करती है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `func` | `Callable[[float,float], np.ndarray]` | required | 3D निर्देशांक लौटाने वाला पैरामीट्रिक समीकरण |
| `u_range` | `tuple[float,float]` | `(0, 1)` | u के लिए अंतराल |
| `v_range` | `tuple[float,float]` | `(0, 1)` | v के लिए अंतराल |
| `resolution` | `int \| Sequence[int]` | `32` | int दोनों u और v सेट करता है; `(u_res, v_res)` पास करने पर उन्हें अलग-अलग सेट किया जाता है; बड़ा सेट करना **अनुशंसित नहीं** — फ़ेस संख्या `u_res × v_res` के रूप में बढ़ती है और रेंडरिंग समय भी |
| `surface_piece_config` | `dict` | `{}` | प्रत्येक फ़ेस के लिए अतिरिक्त config |
| `fill_color` | `ParsableManimColor` | `BLUE_D` | फ़ेस फ़िल रंग (`checkerboard_colors` द्वारा ओवरराइड; इसका उपयोग करने के लिए पहले चेकरबोर्ड बंद करें) |
| `fill_opacity` | `float` | `1.0` | अपारदर्शिता |
| `checkerboard_colors` | `Iterable[...] \| False` | `[BLUE_D, BLUE_E]` | वैकल्पिक चेकरबोर्ड रंग; चेकरबोर्ड अक्षम करने के लिए `False` पास करें |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | प्रत्येक फ़ेस का स्ट्रोक रंग |
| `stroke_width` | `float` | `0.5` | स्ट्रोक चौड़ाई |
| `should_make_jagged` | `bool` | `False` | Bézier एंकरों को चिकने से पॉलीलाइन (दाँतेदार रूप) में बदलें |
| `pre_function_handle_to_anchor_scale_factor` | `float` | `0.00001` | नमूना-एंकर स्केल फ़ैक्टर (इसे छोड़ दें) |
| `**kwargs` | `Any` | — | `VGroup` को अग्रेषित; `color=` यहाँ निगल लिया जाता है (नोट देखें) |

#### उदाहरण: `Surface` भिन्नताएँ

एक सर्पिल-रैंप पैरामीट्रिक सतह, डिफ़ॉल्ट रूप से नीला चेकरबोर्ड; बीच में `set_fill_by_checkerboard` इसे उसी स्थान पर हरा/पीला योजना में रंग बदलता है, फिर यह 90° परिक्रमा करती है।

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        self.play = win.play   # move_camera आंतरिक रूप से self.play कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        title = Text("02-surface", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        surf = Surface(lambda u, v: [v * np.cos(u), v * np.sin(u), u * 0.5],   # सर्पिल रैंप का पैरामीट्रिक समीकरण
                       u_range=(0, TAU), v_range=(0.3, 1.8),   # u एक पूरा चक्कर लगाता है, v भीतरी/बाहरी त्रिज्या को फैलाता है
                       resolution=(16, 8))   # कम रिज़ॉल्यूशन: फ़ेस पठनीय रहते हुए रेंडरिंग समय कम रखता है
        self.add(surf)   # सतह को दृश्य में जोड़ें
        self.set_camera_orientation(phi=60 * DEGREES, theta=-60 * DEGREES)   # तिरछा दृश्य सेट करें
        win.play(Wait(1.5))   # डिफ़ॉल्ट नीला चेकरबोर्ड देखने के लिए 1.5s रोकें
        surf.set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)   # विधि: चेकरबोर्ड का रंग उसी स्थान पर बदलें
        win.play(Wait(1.2))   # नए रंग देखने के लिए 1.2s रोकें
        self.move_camera(theta=-150 * DEGREES, run_time=2.0)   # 90° परिक्रमा एनिमेट करें
        win.play(Wait(1.6))   # 1.6s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह `lambda u, v` के साथ एक सर्पिल रैंप परिभाषित करता है — `u` अज़ीमुथ सेट करते हुए एक पूरा चक्कर लगाता है जबकि ऊँचाई `u * 0.5` के रूप में बढ़ती है, और `v` भीतरी त्रिज्या 0.3 से बाहरी त्रिज्या 1.8 तक "स्पोक" की लंबाई सेट करता है। `resolution=(16, 8)` के साथ इसे कम-रिज़ॉल्यूशन सेलों में काटा जाता है, इसलिए सेल स्पष्ट दिखते हैं और रेंडर तेज़ रहता है।

यह डिफ़ॉल्ट नीला चेकरबोर्ड दिखाने के लिए 1.5s रोकता है, फिर `set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)` इसे उसी स्थान पर हरा/पीला वैकल्पिक योजना में रंग बदलता है (1.2s तक बनाए रखता है), और अंत में रैंप का 3D आकार दिखाने के लिए 90° परिक्रमा करता है।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-surface.mp4" controls width="560"></video>

> नोट:
>
> - `resolution` रेंडरिंग समय पर पहला लीवर है: फ़ेस संख्या = `u_res × v_res`, प्रत्येक सेल एक स्वतंत्र बहुभुज। `(16, 8)` (128 सेल) पर एक उदाहरणात्मक सतह संरचना पढ़ने के लिए पर्याप्त है; डिफ़ॉल्ट `32` (1024 सेल) स्पष्ट रूप से धीमा है।
> - रंग बदलने के लिए `Surface(..., color=...)` पर **निर्भर न करें**: `Mobject.__init__` पहले `color=` लागू करता है और चेकरबोर्ड फ़ेस बाद में बनते हैं, इसलिए रंग ओवरराइट हो जाता है (अपस्ट्रीम व्यवहार, दोनों इंजनों में समान); `set_fill_by_checkerboard(...)` या `.set_fill(...)` से रंग बदलें।

### set_fill_by_value के पैरामीटर

निर्देशांक मान के अनुसार सतह को रंगता है (एक ग्रेडिएंट); उदाहरणों में प्रदर्शित नहीं (इसे डेटा निर्देशांकों में वापस उलटने के लिए `ThreeDAxes` चाहिए — उन्नत उपयोग):

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `axes` | `ThreeDAxes` | required | बिंदु निर्देशांकों को डेटा निर्देशांकों में वापस मैप करने के लिए उपयोग |
| `colorscale` | `Iterable[color] \| Iterable[(color, pivot value)] \| None` | `None` | रंग योजना; ट्यूपल रूप आपको पिवट अनुकूलित करने देता है |
| `axis` | `int` | `2` | किस अक्ष का मान सतह को रंगता है: 0=x, 1=y, 2=z |
| `colors` | (`**kwargs` alias) | - | `colorscale` के समतुल्य; दोनों में से केवल एक पास कर सकते हैं |

## Sphere

```python
Sphere(center: Point3DLike = ORIGIN, radius: float = 1, resolution: int | Sequence[int] | None = None, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, PI), **kwargs)
```

एक मानक गोला; गोलाकार टोपी, अर्धगोला आदि काटने के लिए `u_range` (अज़ीमुथ) / `v_range` (ध्रुवीय कोण) बदलें।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `center` | `Point3DLike` | `ORIGIN` | केंद्र |
| `radius` | `float` | `1` | त्रिज्या |
| `resolution` | `int \| Sequence[int] \| None` | `None` → cairo `(24, 12)` | नमूना रिज़ॉल्यूशन; `Surface` जैसा, बड़ा सेट करना **अनुशंसित नहीं** |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | अज़ीमुथ सीमा |
| `v_range` | `tuple[float,float]` | `(0, PI)` | ध्रुवीय-कोण सीमा (0 = उत्तरी-ध्रुव दिशा); `v_range=(0, PI/2)` ऊपरी अर्धगोला काटता है |
| `**kwargs` | `Any` | — | `Surface` को अग्रेषित; `color=` का कोई प्रभाव नहीं, `.set_color(...)` से रंग बदलें (`Dot3D` आंतरिक रूप से ठीक यही करता है) |

#### उदाहरण: `Sphere` भिन्नताएँ

एक पूरा गोला बनाम `v_range=(0, PI/2)` द्वारा काटा गया ऊपरी अर्धगोला (गोलाकार टोपी), कट सीमा दिखाने के लिए 90° परिक्रमा।

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SphereDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        self.play = win.play   # move_camera आंतरिक रूप से self.play कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        title = Text("02-sphere", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        full = Sphere(radius=1, resolution=(24, 12))   # पूरा गोला: u एक पूरा चक्कर, v उत्तरी से दक्षिणी ध्रुव तक
        full.shift(LEFT * 2.5)   # इसे बाईं ओर रखें
        half = Sphere(radius=1, resolution=(24, 12), v_range=(0, PI / 2))   # v_range ऊपरी अर्धगोला काटता है
        half.set_color(RED)   # रंग बदलें: Surface उपवर्ग के "color=" पैरामीटर का कोई प्रभाव नहीं; निर्माण के बाद set_color कॉल करें
        half.shift(RIGHT * 2.5)   # इसे दाईं ओर रखें
        tag1 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI/2)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two spheres to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # तिरछा दृश्य सेट करें
        win.play(Wait(1.5))   # गोलाकार-टोपी आकार देखने के लिए 1.5s रोकें
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # 90° परिक्रमा एनिमेट करें
        win.play(Wait(1.6))   # 1.6s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: बाईं ओर एक पूरा गोला (`v_range` डिफ़ॉल्ट रूप से `(0, PI)`, उत्तरी ध्रुव से दक्षिणी ध्रुव तक एक ही स्वीप में); दाईं ओर वाला `v_range` को `(0, PI/2)` तक सीमित करता है — ध्रुवीय कोण केवल भूमध्य रेखा तक पहुँचता है, जिससे लाल ऊपरी अर्धगोला (गोलाकार टोपी) बनता है जिसका खुला तल फीके रूप से आंतरिक भाग दिखाता है। जैसे ही यह 90° परिक्रमा करता है, कट सीमा (भूमध्य रेखा वृत्त) स्पष्ट रूप से दिखती है।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-sphere.mp4" controls width="560"></video>

> नोट: `v_range` का 0 **उत्तरी-ध्रुव** दिशा है; `(0, PI/2)` ऊपरी अर्धगोला है और `(PI/2, PI)` निचला। `Sphere(..., color=RED)` का कोई प्रभाव नहीं (`color=` अपस्ट्रीम में निगल लिया जाता है, दोनों इंजनों में समान) — निर्माण के बाद `.set_color(RED)` कॉल करें, जो `Dot3D` आंतरिक रूप से ठीक करता है।

## Torus

```python
Torus(major_radius: float = 3, minor_radius: float = 1, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, TAU), resolution: int | tuple[int, int] | None = None, **kwargs)
```

लाइफबॉय जैसी रिंग/टोरस; `major_radius` रिंग त्रिज्या है और `minor_radius` ट्यूब त्रिज्या।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `major_radius` | `float` | `3` | बड़ी त्रिज्या (रिंग त्रिज्या) |
| `minor_radius` | `float` | `1` | छोटी त्रिज्या (ट्यूब त्रिज्या) |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | रिंग के चारों ओर कोण सीमा (एक खंड काटकर "मुड़ी हुई ट्यूब" पाएं) |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | ट्यूब के चारों ओर कोण सीमा (आधा काटकर अर्ध-ट्यूब पाएं) |
| `resolution` | `int \| tuple[int,int] \| None` | `None` → cairo `(24, 24)` | नमूना रिज़ॉल्यूशन; `Surface` जैसा, बड़ा सेट करना **अनुशंसित नहीं** |
| `**kwargs` | `Any` | — | `Surface` को अग्रेषित; `color=` का कोई प्रभाव नहीं, `.set_color(...)` से रंग बदलें |

#### उदाहरण: `Torus` भिन्नताएँ

एक पूरी रिंग बनाम `v_range=(0, PI)` द्वारा काटी गई अर्ध-ट्यूब (ट्यूब क्रॉस-सेक्शन के आर-पार आधी कटी हुई), क्रॉस-सेक्शन दिखाने के लिए 90° परिक्रमा।

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TorusDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        self.play = win.play   # move_camera आंतरिक रूप से self.play कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        title = Text("02-torus", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        full = Torus(major_radius=1.6, minor_radius=0.5)   # डिफ़ॉल्ट पूरी रिंग: रिंग त्रिज्या 1.6, ट्यूब त्रिज्या 0.5
        full.shift(LEFT * 2.5)   # इसे बाईं ओर रखें
        half = Torus(major_radius=1.6, minor_radius=0.5, v_range=(0, PI))   # v_range आधी ट्यूब काटता है
        half.set_color(GREEN)   # रंग बदलें: Surface उपवर्ग के "color=" पैरामीटर का कोई प्रभाव नहीं; निर्माण के बाद set_color कॉल करें
        half.shift(RIGHT * 2.5)   # इसे दाईं ओर रखें
        tag1 = Text("full ring", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two tori to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # तिरछा दृश्य सेट करें
        win.play(Wait(1.5))   # अर्ध-ट्यूब क्रॉस-सेक्शन देखने के लिए 1.5s रोकें
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # 90° परिक्रमा एनिमेट करें
        win.play(Wait(1.6))   # 1.6s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: बाईं ओर एक छोटा किया गया पूरा टोरस (रिंग त्रिज्या 1.6, ट्यूब त्रिज्या 0.5); दाईं ओर वाला `v_range=(0, PI)` का उपयोग करके ट्यूब के चारों ओर कोण को आधा करता है, हरी ट्यूब को उसके अनुदैर्ध्य क्रॉस-सेक्शन के साथ खोलता है ताकि ट्यूब-दीवार का खंड दिखे। 90° किनारे की ओर परिक्रमा करने पर दोनों आकृतियों का अंतर स्पष्ट हो जाता है।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-torus.mp4" controls width="560"></video>

> नोट:
>
> - `Torus` के लिए, `u` रिंग के चारों ओर और `v` ट्यूब के चारों ओर चलता है: `u_range` काटने पर "मुड़ा हुआ ट्यूब खंड" मिलता है, `v_range` काटने पर "खुली हुई ट्यूब" — इन्हें आपस में न बदलें।
> - डिफ़ॉल्ट `major_radius=3` फ़्रेम से चौड़ा है; वास्तविक उपयोग में इसे अपने दृश्य के अनुसार छोटा करें।
> - रंग बदलना `Sphere` जैसा ही है: केवल `.set_color(...)` काम करता है।

## डेप्थ मेश: `MeshBatch` (उन्नत)

`Surface` के फ़ेस डिफ़ॉल्ट रूप से पेंटर क्रम में चित्रित होते हैं। वह क्रम स्वयं को काटती सतह या किसी फ़ेस से गुजरने वाले किनारे को हल नहीं कर सकता। `MeshBatch` इसके बजाय क्वाड्स को GPU डेप्थ बफ़र से भेजता है।

```python
import numpy as np

from real_time_manim import DEGREES, MeshBatch, ThreeDScene
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeshDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो खोलें
        win.scene = self
        self.set_camera_orientation(phi=58 * DEGREES, theta=0)

        quads = np.array([
            [[-1.5, -1.5, -0.6], [1.5, -1.5, -0.6],
             [1.5, 1.5, -0.6], [-1.5, 1.5, -0.6]],
            [[-0.8, -0.8, 0.6], [0.8, -0.8, 0.6],
             [0.8, 0.8, 0.6], [-0.8, 0.8, 0.6]],
        ], dtype=float)                              # (Q, 4, 3), विश्व निर्देशांक
        colors = np.array([
            [[0.2, 0.4, 1.0, 1.0]] * 4,
            [[1.0, 0.5, 0.1, 1.0]] * 4,
        ], dtype=np.float32)                         # (Q, 4, 4), RGBA

        mesh = MeshBatch()
        mesh.append(quads, colors)
        win.set_mesh(mesh)                           # हर फ़्रेम सबमिट किया जाता है
        win.play(Wait(0.8))
        win.close()
```

नारंगी क्वाड `z = 0.6` पर और नीला `z = -0.6` पर है; डेप्थ टेस्टिंग नारंगी को नीले को ढकने देती है। इसे `Surface` के साथ उपयोग करने के लिए, प्रत्येक फ़ेस के चार कोनों को `quads` में डालें।

### `MeshBatch`

| सदस्य | अर्थ |
| --- | --- |
| `MeshBatch()` | खाली बैच |
| `append(quads, colors)` | क्वाड्स जोड़ें; self लौटाता है |
| `quads` | `(Q, 4, 3)` float, विश्व निर्देशांकों में चार कोने |
| `colors` | `(Q, 4, 4)` float, प्रति कोना RGBA 0–1 में |
| `build_vertices(viewport, width, height)` | विंडो द्वारा हर फ़्रेम कॉल किया जाता है; NDC + डेप्थ में प्रोजेक्ट करता है (शायद ही कभी हाथ से कॉल किया जाता है) |

हाथ से क्वाड्स लिखने के बजाय एक सपाट `Surface` बेक करें:

```python
from real_time_manim import MeshBatch

surf = Surface(...)
surf.set_shade_in_3d(False)          # मेश सपाट रंग रखता है
surf.set_stroke(width=0)             # मेश फ़ेस पर स्ट्रोक नहीं करता
mesh = MeshBatch.from_surface(surf)
win.set_mesh(mesh)
```

| सदस्य | अर्थ |
| --- | --- |
| `MeshBatch.from_surface(surface)` | हर फ़ेस को एक इंडेक्स्ड बैच में बेक करें; नया `MeshBatch` लौटाता है |
| `append_indexed(vertices, quads, colors=None)` | अद्वितीय `(N, 3)` वर्टिसेस + `(Q, 4)` इंडिसेस; साझा कोने एक बार प्रोजेक्ट होते हैं |
| `mark_geometry_dirty()` | निजी वर्टेक्स ऐरे संपादित करने के बाद कैश्ड प्रोजेक्शन छोड़ें |
| `len(mesh)` / `mesh.quad_count` | क्वाड्स की संख्या |

`from_surface` सपाट फ़िल और 3–4 कोनों वाले अपारदर्शी फ़ेस स्वीकार करता है। शेडेड फ़ेस (`shade_in_3d=True`), पारभासी फ़िल, या दिखाई देने वाला स्ट्रोक `ValueError` उठाता है और दोषी फ़ेस इंडेक्स बताता है; स्ट्रोक जानबूझकर छोड़ने के लिए `ignore_strokes=True` पास करें (एक चेतावनी)। बेक एक स्नैपशॉट है: यह बाद के `Surface` ट्रांसफ़ॉर्म या रंग परिवर्तनों का अनुसरण नहीं करता — इसे फिर से बनाएँ, या ऐरे संपादित करके `mark_geometry_dirty()` कॉल करें।

मेश उस सतह के लिए पेंटर को बदल देता है, इसलिए `self.add(surf)` भी न करें। ज्यामिति को स्थानांतरित या एनिमेट करने के लिए, नीचे `MeshMobject` का उपयोग करें: यह एक दृश्य mobject है, इसलिए `shift`/`rotate`/`.animate` मेश को संपादित करते हैं। एक डिफ़ॉल्ट शेडेड `Surface` `MeshMobject.from_surface(surf, shade=True)` का उपयोग करता है।

### मेश को एनिमेट करना: `MeshMobject`

एक `MeshBatch` स्नैपशॉट है: बेक किए गए `Surface` पर `shift`/`rotate`/`scale` कभी उस तक नहीं पहुँचते। `MeshMobject` मेश को दृश्य में mobject के रूप में रखता है, इसलिए सामान्य manim ट्रांसफ़ॉर्म (और `.animate`) इसे संपादित करते हैं और विंडो इसे हर फ़्रेम सबमिट करता है:

```python
from real_time_manim import MeshMobject

surf.set_shade_in_3d(False)
surf.set_stroke(width=0)
mesh = MeshMobject.from_surface(surf)
self.add(mesh)                       # win.set_mesh की आवश्यकता नहीं
self.play(mesh.animate.shift(RIGHT * 2))
```

| सदस्य | अर्थ |
| --- | --- |
| `MeshMobject.from_surface(surface)` | सपाट `Surface` को दृश्य mobject में बेक करें |
| `MeshMobject.from_surface(surface, shade=True)` | `shade_in_3d` फ़ेस लाइटिंग भी बेक करें |
| `MeshMobject.from_surface(surface, lit=True)` | आधार रंग रखें और `win.set_mesh_light` के लिए नॉर्मल्स ले जाएँ |
| `MeshMobject(vertices, quads, colors=None)` | स्पष्ट अद्वितीय वर्टिसेस + `(Q, 4)` इंडिसेस + प्रति-कोना RGBA |
| `mesh.quad_count` | क्वाड्स की संख्या |
| `mesh.to_mesh_batch()` | फ़्रेम का `MeshBatch`, ट्रांसफ़ॉर्म के बाद रीफ़्रेश होता है |

- `MeshMobject` को दृश्य में जोड़ें; बेक किए गए `Surface` को भी न जोड़ें।
- दृश्य में प्रत्येक `MeshMobject` (`Group` के अंदर नेस्टेड भी) और एक स्पष्ट `win.set_mesh(...)` बैच फ़्रेम के एकल नेटिव मेश में मर्ज होते हैं। मर्ज किया गया कुल अभी भी `MeshBatch.MAX_QUADS` से सीमित है।
- मेश पेंटर प्रिमिटिव्स से पहले रिकॉर्ड होता है, इसलिए 2D ओवरले ऊपर रहते हैं; अन्य 3D mobjects डेप्थ के बावजूद मेश के बाद चित्रित होते हैं (सीमाएँ देखें)।
- दो `MeshMobject`s के बीच `Transform` जो प्रति-कोना रंग बदलता है, उन्हें रैंप करता है; केवल-ज्यामिति वाला ट्रांसफ़ॉर्म प्रोजेक्शन कैश रखता है।
- `shade=True` डिफ़ॉल्ट `shade_in_3d=True` फ़ेस स्वीकार करता है और manim की दो-स्टॉप फ़ेस लाइटिंग बेक करता है: विश्व प्रकाश पहले फ़्रेम पर 3D कैमरे के साथ पढ़ा जाता है, दोनों शेडेड स्टॉप क्वाड के चार कोनों में फैलाए जाते हैं, और ग्रिड फिर उन्हें पेंटर के प्रति-फ़ेस ग्रेडिएंट की तरह इंटरपोलेट करता है। उस फ़्रेम से पहले लागू ट्रांसफ़ॉर्म (`shift`/`rotate`/`scale`) शामिल हैं — शेडिंग टैंजेंट्स वर्तमान कोनों से फिर बनाए जाते हैं, इसलिए यह ट्रांसफ़ॉर्म की गई सतह को बेक करने से मेल खाता है। लाइटिंग तब रीफ़्रेश होती है जब मेश वर्टिसेस या विश्व प्रकाश बदलता है, इसलिए बाद के ट्रांसफ़ॉर्म और प्रकाश गतियाँ भी अनुसरण करती हैं; केवल-रंग वाला ट्रांसफ़ॉर्म अपने इंटरपोलेटेड रंग रखता है, और केवल कैमरा गति कोई पुनः-शेडिंग नहीं करती (शेडिंग कैमरा-स्वतंत्र है)। 3D कैमरा न होने पर फ़ेस अपना सपाट फ़िल रंग रखता है।

इसे विंडो से अटैच करें:

| विधि | अर्थ |
| --- | --- |
| `win.set_mesh(mesh)` | इस फ़्रेम का मेश सबमिट करें (`MeshBatch`, `MeshGroup`, या बैचों की सूची); `None` `clear_mesh()` के समान है |
| `win.clear_mesh()` | मेश अलग करें और पेंटर पर लौटें |
| `MeshGroup(*batches)` | कई बैच एक मेश के रूप में, सूची क्रम में चित्रित |

एक `MeshGroup` स्वतंत्र भागों को एक-दूसरे के ऐरे में जोड़े बिना अपनी ज्यामिति रखने देता है:

```python
terrain, markers = MeshBatch(), MeshBatch()
win.set_mesh(MeshGroup(terrain, markers))       # या win.set_mesh([terrain, markers])
```

सूची क्रम ड्रॉ क्रम है, जो पारभासी क्वाड्स के लिए मायने रखता है; अपारदर्शी क्वाड्स डेप्थ बफ़र द्वारा प्रति पिक्सेल हल किए जाते हैं।

### लिट मेश (`lit=True`)

ऊपर का `shade=True` पथ manim की लाइटिंग को CPU पर वर्टेक्स रंगों में बेक करता है। नेटिव पथ आधार रंग रखता है और फ़ेस नॉर्मल्स GPU को भेजता है, इसलिए एक मटेरियल कैमरे का अनुसरण करने वाला हाइलाइट जोड़ सकता है:

```python
mesh = MeshBatch.from_surface(surf, lit=True)
win.set_mesh(mesh)
win.set_mesh_light(ambient=0.30, diffuse=0.80, specular=0.25, shininess=24)
```

| पैरामीटर | डिफ़ॉल्ट | अर्थ |
| --- | --- | --- |
| `direction` | `None` | कैमरा-स्पेस में प्रकाश की ओर दिशा; `None` कैमरे के `light_source` का अनुसरण करता है |
| `ambient` | 0.35 | हर जगह सपाट प्रकाश |
| `diffuse` | 0.75 | Lambert पद |
| `specular` | 0.0 | Blinn-Phong हाइलाइट |
| `shininess` | 32 | हाइलाइट एक्सपोनेंट |

हाथ से बनाई ज्यामिति के लिए, `MeshBatch(lit=True)` प्रति क्वाड एक सपाट नॉर्मल गणना करता है; `append(quads, colors, normals=...)` और `append_indexed(vertices, quads, colors, normals=...)` स्पष्ट नॉर्मल्स लेते हैं (`(N, 3)` प्रति अद्वितीय वर्टेक्स स्मूथ शेडिंग के लिए, या `(Q, 4, 3)` प्रति कोना सपाट फ़ेस के लिए)। नॉर्मल्स विश्व-स्पेस में होते हैं और सबमिशन पर कैमरा स्पेस में घुमाए जाते हैं। शेडर नॉर्मल को दर्शक की ओर पलटता है, इसलिए खुली दो-तरफ़ा सतहें दोनों ओर से लिट होती हैं। `ambient=1, diffuse=0, specular=0` अनलिट पथ के साथ पिक्सेल-समान है; `shade=True` और `lit=True` एक ही मेश पर संयोजित नहीं किए जा सकते।

### मेश के सापेक्ष डेप्थ

मेश डेप्थ बफ़र लिखता है; पेंटर प्रिमिटिव्स (वेक्टर, टेक्स्ट, चित्र) इसके सापेक्ष डेप्थ-टेस्ट करते हैं **बिना डेप्थ लिखे**। डिफ़ॉल्ट रूप से टेक्स्ट और 2D ओवरले सामने रहते हैं, ठीक पहले की तरह। एक 3D वेक्टर या चित्र तब भाग लेता है जब आप उसे चिह्नित करते हैं:

```python
label.set_shade_in_3d(True)     # या label.shade_in_3d = True
img.set_shade_in_3d(True)
```

इसकी पेंट-यूनिट डेप्थ (वही कैमरा-स्पेस कुंजी जो manim 3D सामग्री को सॉर्ट करने के लिए उपयोग करता है) मेश की `[0, 1]` सीमा में मैप होती है, इसलिए मेश के पीछे का भाग छिपा रहता है जबकि उसके सिल्हूट के बाहर का भाग अभी भी चित्रित होता है। बिना फ़्लैग वाली यूनिट्स डेप्थ 0 पर मैप होती हैं और ऊपर रहती हैं।

### सीमाएँ

- केवल क्वाड्स; त्रिभुज स्वयं विभाजित करें, या `MeshBatch.from_surface` / `MeshMobject.from_surface` / स्वचालित `Surface` पथ का उपयोग करें।
- प्रति फ़्रेम: `MAX_MESH_VERTS = 524288` वर्टिसेस — इंडेक्स्ड सबमिशन पथ (`MeshBatch.MAX_QUADS`) के माध्यम से अधिकतम 131072 क्वाड्स। इससे अधिक जोड़ने पर नेटिव मेश को क्लिप करने के बजाय `ValueError` उठता है; केवल सीधे बढ़ाए गए ऐरे काटे जाते हैं, एक `RuntimeWarning` के साथ।
- `AddMeshIndexed` के बिना पुराने नेटिव बिल्ड विस्तारित छह-वर्टेक्स फ़ॉलबैक का उपयोग करते हैं: 87381 क्वाड्स।
- कई बैच उस एकल फ़्रेम बजट को साझा करते हैं; `MeshGroup` स्वामित्व और क्रम बदलता है, क्षमता नहीं।
- `append` जोड़ता है; `win.set_mesh` हर फ़्रेम वर्तमान बैच सबमिट करता है और कॉल्स को स्टैक नहीं करता।
- मेश पहले और 2D बाद में चित्रित होता है, इसलिए टेक्स्ट, सूत्र और चित्र हमेशा ऊपर रहते हैं। एक `MeshMobject` स्वयं कुछ नहीं चित्रित करता: पेंटर इसे छोड़ देता है और विंडो उसका बैच योगदान करती है।
- अतिव्यापी पारभासी क्वाड्स अनुमान ही रहते हैं; प्रति-पिक्सेल सॉर्ट नहीं है।
- एक इंडेक्स्ड बैच प्रत्येक अद्वितीय वर्टेक्स को एक बार प्रोजेक्ट करता है, फिर नेटिव पथ के लिए प्रति क्वाड चार कोना वर्टिसेस (छह इंडिसेस) इकट्ठा करता है; प्रोजेक्शन और इंडेक्स बफ़र तब तक पुनः उपयोग होते हैं जब तक दृश्य या ज्यामिति न बदले (18k क्वाड्स: ~4.5 ms प्रति रीबिल्ड, ~0.04 ms कैश्ड)। एक `append` बैच फिर भी हर फ़्रेम पुनः-प्रोजेक्ट होता है। `AddMeshIndexed` के बिना नेटिव बिल्ड पर, इसके बजाय विस्तारित छह-वर्टेक्स फ़ॉलबैक उपयोग होता है।
- पेंटर पर रहने वाला हज़ारों फ़ेस वाला `Surface` एक `RuntimeWarning` उत्सर्जित करता है जो `MeshBatch.from_surface` की ओर इशारा करता है (`RTM_AUTO_DEPTH=1` स्वचालित विकल्प है)।

### स्वचालित डेप्थ (प्रयोगात्मक)

RTM 2.0.3 से एक योग्य `Surface` हाथ से `MeshBatch` लिखे बिना डेप्थ बफ़र का उपयोग कर सकता है:

```bash
export RTM_AUTO_DEPTH=1
```

```powershell
$env:RTM_AUTO_DEPTH = "1"
```

योग्यता: एक 3D कैमरा, शीर्ष-स्तरीय `Surface`, अपारदर्शी फ़ेस, `shade_in_3d=False`, स्ट्रोक रंग फ़िल के बराबर, और फ़्रेम में कोई अन्य लिट 3D ज्यामिति नहीं।

यह ऑक्लूजन ठीक करता है; यह प्रति-फ़ेस `set_fill` / `set_stroke` की Python लागत नहीं हटाता। कई फ़ेस के लिए, इसके बजाय एक ऐरे राइट में रंग अपडेट करें, या `MeshBatch` का उपयोग करें।

---

इन्हें भी देखें: [मूल 3D ऑब्जेक्ट्स (1)](01-बेसिक-3D-ऑब्जेक्ट-1-फलक-बेस-क्लास-और-Cube.md) · [बहुफलक](03-बहुफलक-Polyhedron-परिवार-और-उत्तल-हल.md)
