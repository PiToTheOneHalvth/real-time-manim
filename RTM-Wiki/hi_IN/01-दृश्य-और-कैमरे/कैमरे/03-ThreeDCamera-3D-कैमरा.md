# ThreeDCamera (3D कैमरा)

3D कैमरा: व्यू पाँच `ValueTracker`s (`phi` / `theta` / `focal_distance` / `gamma` / `zoom`) में संग्रहीत होता है, इसलिए आप पूरी चीज़ को `set`/`get` दोनों कर सकते हैं और trackers को सीधे animate भी कर सकते हैं; लाइटिंग, शेडिंग और प्रोजेक्शन मोड भी इसकी ज़िम्मेदारी हैं।

व्यू सामान्यतः `ThreeDScene` के `set_camera_orientation` / `move_camera` से सेट होता है (देखें [ThreeDScene](../विशेष-दृश्य/02-ThreeDScene-3D-दृश्य.md)), और यह पृष्ठ कैमरे के **अपने** कंस्ट्रक्टर पैरामीटर और विधियाँ बताता है।

## पैरामीटर

### class ThreeDCamera (कंस्ट्रक्टर पैरामीटर)

```python
def __init__(self, focal_distance: float = 20.0, shading_factor: float = 0.2, default_distance: float = 5.0, light_source_start_point: Point3DLike = 9 * DOWN + 7 * LEFT + 10 * OUT, should_apply_shading: bool = True, exponential_projection: bool = False, phi: float = 0, theta: float = -90 * DEGREES, gamma: float = 0, zoom: float = 1, **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `focal_distance` | `float` | `20.0` | फ़ोकल लंबाई; **स्वीकार करता है** कोई भी धनात्मक संख्या, बड़ी संख्या में परिप्रेक्ष्य अधिक सपाट होता है; रनटाइम पर `set_focal_distance` का उपयोग करें |
| `shading_factor` | `float` | `0.2` | हल्की/गहरी शेडिंग की तीव्रता; **पास न करें**: 0.21 में यह संग्रहीत होता है पर उपयोग नहीं होता (कोडबेस में कोई इसे नहीं पढ़ता), इसलिए कोई भी मान चित्र नहीं बदलता |
| `default_distance` | `float` | `5.0` | डिफ़ॉल्ट दूरी; **पास न करें**: ऊपर की तरह, संग्रहीत होता है पर उपयोग नहीं होता |
| `light_source_start_point` | `Point3DLike` | `9*DOWN + 7*LEFT + 10*OUT` | प्रकाश स्रोत की स्थिति; **स्वीकार करता है** कोई भी निर्देशांक — इसे विपरीत दिशा में ले जाएँ तो क्यूब के हल्के/गहरे फलक उलट जाते हैं (उदाहरण खंड 2) |
| `should_apply_shading` | `bool` | `True` | 3D ऑब्जेक्ट्स को शेड करना है या नहीं; **स्वीकार करता है** `True`/`False`, और रनटाइम पर एट्रिब्यूट बदलना भी काम करता है (उदाहरण खंड 3) |
| `exponential_projection` | `bool` | `False` | दूरी पर विकृति कम करने के लिए एक्सपोनेंशियल प्रोजेक्शन का उपयोग करें; **स्वीकार करता है** `True`/`False` (उदाहरण के लिए project अनुभाग देखें) |
| `phi` | `float` | `0` | प्रारंभिक ध्रुवीय कोण (Z अक्ष के साथ कोण, रेडियन); **स्वीकार करता है** रेडियन (कंस्ट्रक्टर में पास किए अनुसार प्रभावी, उदाहरण खंड 1) |
| `theta` | `float` | `-90 * DEGREES` | प्रारंभिक दिगंश (Z अक्ष के चारों ओर, रेडियन); ऊपर की तरह |
| `gamma` | `float` | `0` | प्रारंभिक रोल कोण (रेडियन); ऊपर की तरह |
| `zoom` | `float` | `1` | प्रारंभिक ज़ूम फ़ैक्टर; ऊपर की तरह |
| `**kwargs` | `Any` | — | `Camera.__init__` को फ़ॉरवर्ड किया जाता है (देखें [Camera](01-कैमरा-Cairo-आधार-कैमरा.md)) |

**रिटर्न**: कुछ नहीं (एक इंस्टेंस बनाता है)।

कंस्ट्रक्टर पैरामीटर अंदर कैसे लाएँ: `Scene` का `camera_class` केवल एक **क्लास** लेता है, और रेंडरर बिना आर्ग्युमेंट वाले `camera_class()` कॉल से कैमरा बनाता है — कंस्ट्रक्टर पैरामीटर अंदर लाने के लिए आपको `functools.partial(ThreeDCamera, ...)` या डिफ़ॉल्ट्स को ओवरराइड करने वाली सबक्लास का उपयोग करना होगा (उदाहरण `partial` का उपयोग करते हैं)।

यह अंतर भी ध्यान में रखें: `ThreeDScene` के कंस्ट्रक्टर में "डिफ़ॉल्ट एंगल्ड कैमरा ओरिएंटेशन" पैरामीटर (`default_angled_camera_orientation_kwargs`) **संग्रहीत पर उपयोग नहीं** होता (दोनों इंजन सामने का व्यू रेंडर करते हैं, देखें [ThreeDScene](../विशेष-दृश्य/02-ThreeDScene-3D-दृश्य.md) पृष्ठ), इसलिए इसे `ThreeDCamera` के अपने `phi`/`theta` से न मिलाएँ।

#### उदाहरण: class ThreeDCamera (कंस्ट्रक्टर पैरामीटर)

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorAngleDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #"camera_class" केवल एक क्लास लेता है (रेंडरर इसे बिना आर्ग्युमेंट के कॉल करके कैमरा बनाता है),
        #कंस्ट्रक्टर पैरामीटर अंदर लाने के लिए उन्हें functools.partial में लपेटना होगा
        super().__init__(camera_class=partial(ThreeDCamera, phi=70 * DEGREES, theta=-60 * DEGREES), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        self.play = win.play   #एक scene विधि अंदर से self.play को कॉल करती है, इसलिए पहले इसे विंडो से जोड़ें
        axes = ThreeDAxes()   #डिफ़ॉल्ट 3D अक्ष
        cube = Cube(side_length=1.5).set_color(BLUE)   #संदर्भ के लिए एक नीला क्यूब
        cap = Text("ctor phi=70 theta=-60 (no set_camera_orientation)", font_size=26, color=YELLOW)   #ऊपर कैप्शन
        self.camera.add_fixed_in_frame_mobjects(cap)   #शीर्षक को स्क्रीन पर पिन करें ताकि वह कैमरा के साथ न घूमे
        cap.to_edge(UP)   #शीर्षक को चित्र के ऊपर ले जाएँ
        self.add(axes, cube, cap)   #अक्ष, क्यूब और शीर्षक को दृश्य में जोड़ें
        win.play(FadeIn(cube), run_time=0.5)   #क्यूब फ़ेड-इन होता है: व्यू पहले से तिरछा है
        win.play(Wait(1.2))   #1.2s रोकें: कंस्ट्रक्टर पैरामीटर से प्रारंभिक व्यू सीधे प्रभावी होता है
        win.close()   #RTM विंडो बंद करें


class CtorLightDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #partial के साथ "light_source_start_point" भी कंस्ट्रक्टर में पास करें: प्रकाश ऊपर-दाएँ-सामने की ओर पलट जाता है
        super().__init__(camera_class=partial(
            ThreeDCamera, light_source_start_point=9 * UP + 7 * RIGHT + 10 * OUT), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        self.play = win.play   #एक scene विधि अंदर से self.play को कॉल करती है, इसलिए पहले इसे विंडो से जोड़ें
        axes = ThreeDAxes()   #डिफ़ॉल्ट 3D अक्ष
        cube = Cube(side_length=1.5).set_color(BLUE)   #संदर्भ के लिए एक नीला क्यूब
        cap = Text("ctor light=9U+7R+10O", font_size=30, color=YELLOW)   #ऊपर कैप्शन
        self.camera.add_fixed_in_frame_mobjects(cap)   #शीर्षक को स्क्रीन पर पिन करें
        cap.to_edge(UP)   #शीर्षक को चित्र के ऊपर ले जाएँ
        self.add(axes, cube, cap)   #अक्ष, क्यूब और शीर्षक को दृश्य में जोड़ें
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #केवल लाइटिंग की तुलना करने के लिए व्यू को स्पष्ट रूप से पिछले खंड के कोण पर वापस सेट करें
        win.play(FadeIn(cube), run_time=0.5)   #क्यूब फ़ेड-इन होता है: इसके हल्के/गहरे फलक पिछले खंड के विपरीत हैं
        win.play(Wait(1.0))   #1.0s रोकें
        win.close()   #RTM विंडो बंद करें


class CtorShadingDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        self.play = win.play   #एक scene विधि अंदर से self.play को कॉल करती है, इसलिए पहले इसे विंडो से जोड़ें
        axes = ThreeDAxes()   #डिफ़ॉल्ट 3D अक्ष
        cube = Cube(side_length=1.5).set_color(BLUE)   #संदर्भ के लिए एक नीला क्यूब
        cap = Text("should_apply_shading=True", font_size=30, color=YELLOW)   #ऊपर कैप्शन
        self.camera.add_fixed_in_frame_mobjects(cap)   #शीर्षक को स्क्रीन पर पिन करें
        cap.to_edge(UP)   #शीर्षक को चित्र के ऊपर ले जाएँ
        self.add(axes, cube, cap)   #अक्ष, क्यूब और शीर्षक को दृश्य में जोड़ें
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #व्यू को स्पष्ट रूप से सेट करें
        win.play(FadeIn(cube), run_time=0.5)   #क्यूब फ़ेड-इन होता है: फलकों की चमक अलग-अलग है
        win.play(Wait(0.7))   #0.7s रोकें
        self.camera.should_apply_shading = False   #शेडिंग बंद करें: सभी फलक एक ही रंग के हो जाते हैं
        cap.become(Text("should_apply_shading=False", font_size=30, color=YELLOW).to_edge(UP))   #तदनुसार कैप्शन टेक्स्ट बदलें
        win.play(Wait(1.0))   #सपाट रंग देखने के लिए 1.0s रोकें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: तीन तुलनात्मक खंड।

- खंड 1 केवल कंस्ट्रक्टर पैरामीटर `partial(ThreeDCamera, phi=70°, theta=-60°)` का उपयोग करके तिरछा व्यू सेट करता है — बिल्कुल भी `set_camera_orientation` कॉल किए बिना, चित्र शुरू से ही तिरछा है, जो साबित करता है कि `ThreeDCamera` के व्यू कंस्ट्रक्टर पैरामीटर वास्तव में काम करते हैं।
- खंड 2 प्रकाश स्रोत को डिफ़ॉल्ट "नीचे-बाएँ-पीछे" से "ऊपर-दाएँ-सामने" (`9*UP + 7*RIGHT + 10*OUT`) में पलटता है, स्पष्ट कॉल के साथ व्यू को फिर उसी कोण पर सेट करता है, और केवल लाइटिंग की तुलना करता है: क्यूब के हल्के/गहरे फलक पूरी तरह उलट जाते हैं।
- खंड 3 `should_apply_shading` दिखाता है: पहले आधे में फलकों की चमक अलग-अलग है (शेडिंग चालू), और बीच में इसे बंद करने के बाद सभी फलक एक ही नीले रंग के हो जाते हैं (सपाट रंग)।

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-ctor.mp4" controls width="560"></video>

> नोट:
>
> - फ़्रेम-निष्कर्षण से सत्यापित निष्कर्ष: `ThreeDCamera` के अपने `phi`/`theta`/`gamma`/`zoom` कंस्ट्रक्टर पैरामीटर RTM और ManimCE दोनों में **प्रभावी होते हैं** (खंड 1); वास्तव में "संग्रहीत पर उपयोग नहीं" `ThreeDScene` पक्ष पर `default_angled_camera_orientation_kwargs`/`ambient_camera_rotation` है।
> - फिर भी, रोज़मर्रा के उपयोग में `construct` में स्पष्ट रूप से `self.set_camera_orientation(...)` कॉल करना सबसे अच्छा है — यह कंस्ट्रक्टर चेन पर निर्भर नहीं करता और सबसे सीधा तथा बदलने में सबसे आसान है।
> - `shading_factor`/`default_distance` 0.21 में डेड पैरामीटर हैं, इसलिए उन्हें ट्यून करने की जहमत न उठाएँ।
> - `MLWindow(w, h)` जितना माँगें उतना ही आउटपुट देता है; वैध पर अपरीक्षित संयोजन एक पंक्ति का संकेत प्रिंट करता है।

### ThreeDCamera व्यू पैरामीटर (get_* / set_* / get_value_trackers)

```python
def get_phi(self) -> float:
def get_theta(self) -> float:
def get_gamma(self) -> float:
def get_zoom(self) -> float:
def get_focal_distance(self) -> float:
def set_phi(self, value: float) -> None:
def set_theta(self, value: float) -> None:
def set_gamma(self, value: float) -> None:
def set_zoom(self, value: float) -> None:
def set_focal_distance(self, value: float) -> None:
def get_value_trackers(self) -> list[ValueTracker]:
```

| पैरामीटर / रिटर्न | प्रकार | विवरण |
| --- | --- | --- |
| `value` (पाँच `set_*`) | `float` | **स्वीकार करता है** कोई भी संख्या: `set_phi`/`set_theta`/`set_gamma` रेडियन में (अक्सर `DEGREES` के साथ), `set_zoom` एक गुणक, `set_focal_distance` एक लंबाई इकाई; सभी **तुरंत** प्रभावी होते हैं (कोई एनिमेशन नहीं) |
| पाँच `get_*` | `float` | वर्तमान व्यू पढ़कर लौटाते हैं, एक `float` रिटर्न करता है |
| `get_value_trackers()` | `list[ValueTracker]` | 5 trackers `[phi, theta, focal_distance, gamma, zoom]` रिटर्न करता है; किसी tracker को `animate` करना एक एनिमेटेड व्यू परिवर्तन है |

#### उदाहरण: get_* / set_* / get_value_trackers

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ViewZoomDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        self.play = win.play   #एक scene विधि अंदर से self.play को कॉल करती है, इसलिए पहले इसे विंडो से जोड़ें
        cam = self.camera   #ThreeDScene का अंतर्निहित ThreeDCamera
        axes = ThreeDAxes()   #डिफ़ॉल्ट 3D अक्ष
        cube = Cube(side_length=1.5).set_color(BLUE)   #संदर्भ के लिए एक नीला क्यूब
        cap = Text("get_phi / get_theta / get_gamma / get_zoom / get_focal_distance", font_size=22, color=YELLOW)   #ऊपर कैप्शन
        cam.add_fixed_in_frame_mobjects(cap)   #शीर्षक को स्क्रीन पर पिन करें
        cap.to_edge(UP)   #शीर्षक को चित्र के ऊपर ले जाएँ
        info = Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #पाँच व्यू पैरामीटर की रीडिंग्स
        cam.add_fixed_in_frame_mobjects(info)   #रीडिंग्स को भी स्क्रीन पर पिन करें
        self.add(axes, cube, cap, info)   #अक्ष, क्यूब, शीर्षक और रीडिंग्स को दृश्य में जोड़ें
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #व्यू को स्पष्ट रूप से सेट करें
        win.play(FadeIn(cube), run_time=0.5)   #क्यूब फ़ेड-इन होता है
        cam.set_focal_distance(18.0)   #फ़ोकल लंबाई बदलें: तुरंत प्रभावी होती है
        cam.set_zoom(1.15)   #ज़ूम बदलें: तुरंत प्रभावी होता है
        info.become(Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN))   #रीडिंग्स रीफ़्रेश करें
        win.play(Wait(1.2))   #ज़ूम-इन चित्र देखने के लिए 1.2s रोकें
        win.close()   #RTM विंडो बंद करें


class ViewTrackerDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        self.play = win.play   #एक scene विधि अंदर से self.play को कॉल करती है, इसलिए पहले इसे विंडो से जोड़ें
        cam = self.camera   #ThreeDScene का अंतर्निहित ThreeDCamera
        axes = ThreeDAxes()   #डिफ़ॉल्ट 3D अक्ष
        cube = Cube(side_length=1.5).set_color(BLUE)   #संदर्भ के लिए एक नीला क्यूब
        cap = Text("get_value_trackers()[1].animate.set_value(-1.2)", font_size=26, color=YELLOW)   #ऊपर कैप्शन
        cam.add_fixed_in_frame_mobjects(cap)   #शीर्षक को स्क्रीन पर पिन करें
        cap.to_edge(UP)   #शीर्षक को चित्र के ऊपर ले जाएँ
        self.add(axes, cube, cap)   #अक्ष, क्यूब और शीर्षक को दृश्य में जोड़ें
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #व्यू को स्पष्ट रूप से सेट करें
        trackers = cam.get_value_trackers()   #5 ValueTrackers: phi, theta, focal_distance, gamma, zoom
        win.play(FadeIn(cube), run_time=0.5)   #क्यूब फ़ेड-इन होता है
        win.play(trackers[1].animate.set_value(-1.2), run_time=1.0)   #theta tracker को animate करें: कैमरा चक्कर लगाता है
        win.play(Wait(0.6))   #0.6s रोकें और समाप्त करें
        win.close()   #RTM विंडो बंद करें


class ViewAngleDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        self.play = win.play   #एक scene विधि अंदर से self.play को कॉल करती है, इसलिए पहले इसे विंडो से जोड़ें
        cam = self.camera   #ThreeDScene का अंतर्निहित ThreeDCamera
        axes = ThreeDAxes()   #डिफ़ॉल्ट 3D अक्ष
        cube = Cube(side_length=1.5).set_color(BLUE)   #संदर्भ के लिए एक नीला क्यूब
        cap = Text("set_phi(0.6) / set_gamma(0.25)", font_size=28, color=YELLOW)   #ऊपर कैप्शन
        cam.add_fixed_in_frame_mobjects(cap)   #शीर्षक को स्क्रीन पर पिन करें
        cap.to_edge(UP)   #शीर्षक को चित्र के ऊपर ले जाएँ
        self.add(axes, cube, cap)   #अक्ष, क्यूब और शीर्षक को दृश्य में जोड़ें
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #व्यू को स्पष्ट रूप से सेट करें
        win.play(FadeIn(cube), run_time=0.5)   #क्यूब फ़ेड-इन होता है
        cam.set_phi(0.6)   #ध्रुवीय कोण बदलें: तुरंत प्रभावी होता है, अधिक उथला टॉप-डाउन रूप
        cam.set_gamma(0.25)   #रोल कोण बदलें: तुरंत प्रभावी होता है, चित्र व्यू अक्ष के चारों ओर घूमता है
        win.play(Wait(1.2))   #जंप के बाद का व्यू देखने के लिए 1.2s रोकें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: प्रत्येक खंड एक प्रकार का उपयोग दिखाता है।

- खंड 1 पाँच व्यू पैरामीटर स्क्रीन पर पढ़ता है; दो पंक्तियाँ `set_focal_distance(18.0)` + `set_zoom(1.15)` **तुरंत** चित्र को पास ले जाती हैं — रीडिंग्स तदनुसार `zoom=1.15 focal=18.0` तक रीफ़्रेश हो जाती हैं।
- खंड 2 trackers के साथ खेलता है: `get_value_trackers()` 5 `ValueTracker`s को `[phi, theta, focal_distance, gamma, zoom]` क्रम में लौटाता है; इंडेक्स 1, यानी theta tracker, को animate करने से कैमरा दृश्य के चारों ओर स्मूद रूप से घूमता है।
- खंड 3 तात्कालिक व्यू जंप दिखाता है: `set_phi(0.6)` कैमरे को अधिक उथले ढंग से नीचे देखने पर मजबूर करता है और `set_gamma(0.25)` चित्र को व्यू अक्ष के चारों ओर घुमाता है; दोनों पंक्तियाँ बिना किसी ट्रांज़िशन एनिमेशन के एक ही चरण में प्रभावी होती हैं।

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-view.mp4" controls width="560"></video>

> नोट:
>
> - सभी `set_*` तात्कालिक जंप हैं; स्मूद ट्रांज़िशन के लिए या तो tracker को `animate` करें (खंड 2) या `ThreeDScene` के `move_camera` का उपयोग करें (देखें [ThreeDScene](../विशेष-दृश्य/02-ThreeDScene-3D-दृश्य.md) पृष्ठ)।
> - tracker एक साधारण `ValueTracker` है और इसे `AnimationGroup` में भी डाला जा सकता है तथा अन्य एनिमेशन्स के साथ play किया जा सकता है।
> - कोण हमेशा रेडियन होते हैं — चाहे आप हाथ से `0.6` लिखें या `70 * DEGREES`, दोनों रेडियन मान हैं।

### ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, use_static_center_func: bool = False, center_func: Callable[[], Point3D] | None = None) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | फ़िक्स (या अनफ़िक्स) करने के लिए ऑब्जेक्ट्स |
| `use_static_center_func` | `bool` | `False` | केवल `add_fixed_orientation_mobjects`: रोटेशन केंद्र को कॉल के समय के केंद्र पर पिन करें (प्रति फ़्रेम एक `get_center` गणना बचाता है) |
| `center_func` | `Callable[[], Point3D] \| None` | `None` | केवल `add_fixed_orientation_mobjects`: ओरिएंटेशन लॉक के लिए कस्टम रोटेशन केंद्र |

**रिटर्न**: इनमें से कोई कुछ नहीं लौटाता। `add_fixed_in_frame_mobjects` **ऑब्जेक्ट को स्क्रीन पर पिन करता है** (स्थिति और ओरिएंटेशन दोनों लॉक हो जाते हैं, और कैमरा कैसे भी घूमे यह हिलता नहीं; 3D दृश्य में शीर्षकों और सूत्रों के लिए अच्छा है); `add_fixed_orientation_mobjects` केवल **ओरिएंटेशन** लॉक करता है (ऑब्जेक्ट अभी भी 3D स्पेस में रहता है और परिप्रेक्ष्य का पालन करता है, पर साधारण 3D ऑब्जेक्ट की तरह पूरी तरह उलटता नहीं); `remove_*` इसे पूर्ववत करता है।

#### उदाहरण: add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        self.play = win.play   #move_camera अंदर से self.play को कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        cam = self.camera   #ThreeDScene का अंतर्निहित ThreeDCamera
        axes = ThreeDAxes()   #डिफ़ॉल्ट 3D अक्ष
        cube = Cube(side_length=1.2).set_color(BLUE)   #संदर्भ के लिए एक नीला क्यूब
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   #स्क्रीन पिनिंग दिखाने वाला शीर्षक
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   #ओरिएंटेशन लॉक दिखाने वाला लेबल
        tag.next_to(cube, UP)   #लेबल को क्यूब के ऊपर 3D स्पेस में रखें
        cam.add_fixed_in_frame_mobjects(title)   #शीर्षक: स्थिति और ओरिएंटेशन दोनों स्क्रीन पर लॉक
        title.to_edge(UP)   #शीर्षक को चित्र के ऊपर ले जाएँ
        cam.add_fixed_orientation_mobjects(tag)   #लेबल: केवल ओरिएंटेशन लॉक है, स्थिति 3D स्पेस में रहती है
        self.add(axes, cube, tag, title)   #चारों ऑब्जेक्ट्स को दृश्य में जोड़ें: कैमरे का add_fixed_* केवल ड्रॉ मोड रजिस्टर करता है, आपके लिए जोड़ता नहीं
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   #व्यू को स्पष्ट रूप से सेट करें
        win.play(Wait(0.8))   #दोनों ऑब्जेक्ट्स की स्थिति देखने के लिए 0.8s रोकें
        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   #90° चक्कर: शीर्षक टस से मस नहीं होता, लेबल क्यूब के साथ चित्र में आगे बढ़ता है
        win.play(Wait(0.4))   #0.4s रोकें
        cam.remove_fixed_in_frame_mobjects(title)   #स्क्रीन पिनिंग पूर्ववत करें
        cam.remove_fixed_orientation_mobjects(tag)   #ओरिएंटेशन लॉक पूर्ववत करें
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   #एक बार और परिक्रमा: दोनों ऑब्जेक्ट्स साधारण 3D ऑब्जेक्ट्स बन जाते हैं
        win.play(Wait(0.4))   #0.4s रोकें और समाप्त करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: यह क्यूब के ऊपर 3D स्पेस में एक हरा लेबल रखता है और स्क्रीन के ऊपर एक पीला शीर्षक पिन करता है, फिर `move_camera` 90° परिक्रमा करता है: शीर्षक टस से मस नहीं होता, और लेबल क्यूब के साथ चित्र में आगे बढ़ता है जबकि अपना ओरिएंटेशन बिना पलटे बनाए रखता है।

फिर `remove_fixed_*` दोनों लॉक छोड़ देता है और एक बार और परिक्रमा होती है — इस बार दोनों टेक्स्ट साधारण 3D ऑब्जेक्ट्स बन जाते हैं और व्यू के साथ झुकते हैं। लॉक और बिना लॉक के बीच का अंतर स्पष्ट है।

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-fixed.mp4" controls width="560"></video>

> नोट:
>
> - **कैमरे का `add_fixed_*` केवल ड्रॉ मोड रजिस्टर करता है; यह आपके लिए ऑब्जेक्ट को दृश्य में नहीं जोड़ता** — `self.add` भूल जाएँ तो वह बिल्कुल नहीं दिखेगा (इसीलिए उदाहरण जानबूझकर शीर्षक को `self.add` में भी रखता है); `ThreeDScene` में भी समान नाम वाली scene विधियाँ हैं, और वह संस्करण साथ-साथ आपके लिए जोड़ देता है, इसलिए दो में से एक प्रवेश बिंदु चुनें।
> - ओरिएंटेशन-लॉक किए गए ऑब्जेक्ट की स्थिति अभी भी 3D स्पेस में होती है, और परिप्रेक्ष्य तिरछापन इसे थोड़ा झुका हुआ दिखाता है; यह सामान्य है।

### ThreeDCamera.project_point / project_points

```python
def project_point(self, point: Point3D) -> Point3D:
def project_points(self, points: Point3D_Array) -> Point3D_Array:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `point` / `points` | `Point3D` / `Point3D_Array` | — | प्रोजेक्ट करने के लिए 3D बिंदु (एकल निर्देशांक या निर्देशांकों का ऐरे) |

**रिटर्न**: **वर्तमान व्यू** के अनुसार प्रोजेक्ट किए गए स्क्रीन निर्देशांक (एक `[x, y, z]` ऐरे; `project_points` प्रति बिंदु एक पंक्ति रिटर्न करता है)। अक्सर 3D स्थिति को एनोटेशन के लिए स्क्रीन निर्देशांक में बदलने के लिए उपयोग होता है।

#### उदाहरण: project_point / project_points, exponential_projection

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ProjectDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        self.play = win.play   #एक scene विधि अंदर से self.play को कॉल करती है, इसलिए पहले इसे विंडो से जोड़ें
        cam = self.camera   #ThreeDScene का अंतर्निहित ThreeDCamera
        axes = ThreeDAxes()   #डिफ़ॉल्ट 3D अक्ष
        cap = Text("project_point(ORIGIN) / project_points([ORIGIN, RIGHT, UP])", font_size=22, color=YELLOW)   #ऊपर कैप्शन
        cam.add_fixed_in_frame_mobjects(cap)   #शीर्षक को स्क्रीन पर पिन करें
        cap.to_edge(UP)   #शीर्षक को चित्र के ऊपर ले जाएँ
        self.add(axes, cap)   #अक्ष और शीर्षक को दृश्य में जोड़ें
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #व्यू को स्पष्ट रूप से सेट करें
        p1 = cam.project_point(ORIGIN)   #मूल बिंदु का प्रोजेक्टेड निर्देशांक
        pts = cam.project_points([ORIGIN, RIGHT, UP])   #तीनों बिंदुओं के प्रोजेक्टेड निर्देशांक
        info = Text("origin=(%.2f, %.2f)  right=(%.2f, %.2f)  up=(%.2f, %.2f)" % (
            p1[0], p1[1], pts[1][0], pts[1][1], pts[2][0], pts[2][1]),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #प्रोजेक्शन परिणाम स्क्रीन पर रखें
        cam.add_fixed_in_frame_mobjects(info)   #रीडिंग्स को स्क्रीन पर पिन करें
        self.add(info)   #रीडिंग्स को दृश्य में जोड़ें
        win.play(Wait(1.2))   #प्रोजेक्शन मान देखने के लिए 1.2s रोकें
        win.close()   #RTM विंडो बंद करें


class ExponentialDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        self.play = win.play   #एक scene विधि अंदर से self.play को कॉल करती है, इसलिए पहले इसे विंडो से जोड़ें
        cam = self.camera   #ThreeDScene का अंतर्निहित ThreeDCamera
        axes = ThreeDAxes()   #डिफ़ॉल्ट 3D अक्ष
        near = Cube(side_length=1.2).set_color(BLUE)   #पास वाला क्यूब
        far = Cube(side_length=1.2).set_color(GREEN).shift(DOWN * 2.5 + RIGHT * 2.5)   #दूर वाला क्यूब
        cap = Text("exponential_projection=False", font_size=28, color=YELLOW)   #ऊपर कैप्शन
        cam.add_fixed_in_frame_mobjects(cap)   #शीर्षक को स्क्रीन पर पिन करें
        cap.to_edge(UP)   #शीर्षक को चित्र के ऊपर ले जाएँ
        self.add(axes, near, far, cap)   #अक्ष, दोनों क्यूब और शीर्षक को दृश्य में जोड़ें
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #व्यू को स्पष्ट रूप से सेट करें
        cam.set_focal_distance(6.0)   #फ़ोकल लंबाई पास खींचें: मजबूत परिप्रेक्ष्य, ताकि दोनों प्रोजेक्शन का अंतर दिखे
        win.play(FadeIn(near, far), run_time=0.5)   #दोनों क्यूब फ़ेड-इन होते हैं
        win.play(Wait(0.8))   #साधारण प्रोजेक्शन देखने के लिए 0.8s रोकें
        cam.exponential_projection = True   #एक्सपोनेंशियल प्रोजेक्शन पर स्विच करें: दूर की वस्तुएँ अब अधिक बड़ी नहीं दिखतीं
        cap.become(Text("exponential_projection=True", font_size=28, color=YELLOW).to_edge(UP))   #तदनुसार कैप्शन टेक्स्ट बदलें
        win.play(Wait(1.0))   #तुलना करने के लिए 1.0s रोकें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: खंड 1 मूल बिंदु और दो इकाई सदिशों `RIGHT` तथा `UP` को स्क्रीन निर्देशांकों में प्रोजेक्ट करके प्रिंट करता है — ध्यान दें कि प्रोजेक्शन **वर्तमान व्यू** के लिए गणना किया जाता है, इसलिए तिरछा व्यू सेट होने के बाद ही इसे पूछना अर्थपूर्ण है।

खंड 2 परिप्रेक्ष्य मजबूत करने के लिए फ़ोकल लंबाई 6.0 तक खींचता है; पहला आधा साधारण प्रोजेक्शन है (रैखिक परिप्रेक्ष्य, जिसमें दूर वाला हरा क्यूब अत्यधिक बड़ा दिखता है), और बीच में `exponential_projection` को `True` पर स्विच किया जाता है और दूर की वस्तु तुरंत सामान्य आकार में सिकुड़ जाती है — यही दोनों प्रोजेक्शन सूत्रों का अंतर है।

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-project.mp4" controls width="560"></video>

> नोट:
>
> - `project_*` वर्तमान प्रोजेक्शन मैट्रिक्स के अंतर्गत निर्देशांक रिटर्न करता है, और व्यू मुड़ते ही मान बदल जाते हैं — रीडिंग्स और चित्र हमेशा मेल खाते हैं।
> - `exponential_projection` रनटाइम पर असाइन होते ही प्रभावी हो जाता है, और फ़ोकल लंबाई जितनी छोटी (परिप्रेक्ष्य जितना मजबूत) होती है, दोनों प्रोजेक्शन का अंतर उतना अधिक स्पष्ट होता है; डिफ़ॉल्ट रैखिक प्रोजेक्शन काफ़ी अच्छा है, और एक्सपोनेंशियल प्रोजेक्शन केवल अल्ट्रा-वाइड गहरे दृश्यों के लिए विचार करने योग्य है।

### ThreeDCamera.capture_mobjects

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | कैप्चर करने के लिए ऑब्जेक्ट्स |
| `**kwargs` | `Any` | — | `get_mobjects_to_display` को फ़ॉरवर्ड किया जाता है |

**रिटर्न**: कुछ नहीं। अपस्ट्रीम सेमांटिक्स: पहले वर्तमान व्यू के लिए रोटेशन मैट्रिक्स रीफ़्रेश करें, फिर ऑब्जेक्ट्स को कैमरे के पिक्सेल ऐरे में "शूट" करें।

**कोई वीडियो नहीं**: यह Cairo पिक्सेल-कैप्चर पाइपलाइन का प्रवेश बिंदु है; RTM Vulkan वेक्टर रेंडरिंग का उपयोग करता है और इसमें शूट करने के लिए कोई पिक्सेल ऐरे नहीं है, जैसे [Camera](01-कैमरा-Cairo-आधार-कैमरा.md) पृष्ठ पर `capture_*` परिवार के साथ है।

अन्य कम-उपयोग वाली विधियों में, `get_rotation_matrix` (वर्तमान 3×3 रोटेशन मैट्रिक्स) और ऊपर दिया गया `project_*` शुद्ध गणनाएँ हैं और हमेशा उपलब्ध हैं; `add_fixed_*` के लिए संबंधित अनुभाग देखें।

---

इन्हें भी देखें: [ThreeDScene](../विशेष-दृश्य/02-ThreeDScene-3D-दृश्य.md), [Camera](01-कैमरा-Cairo-आधार-कैमरा.md), [MovingCamera](02-MovingCamera-चलायमान-कैमरा.md), [Scene मूल बातें](../दृश्य/01-दृश्य-की-मूल-बातें.md)
