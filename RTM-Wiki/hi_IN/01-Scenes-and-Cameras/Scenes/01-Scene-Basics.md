# दृश्य की मूल बातें

एक RTM स्क्रिप्ट = एक क्लास जो `Scene` की सबक्लास है + एक ओवरराइड किया गया `construct()`। `setup()` पहले चलता है, साझा ऑब्जेक्ट तैयार करने के लिए; `construct()` उसके बाद चलता है, और आपका सारा एनिमेशन यहीं आता है।

RTM इस प्रक्रिया को सीधे record मॉड्यूल से चलाता है — यह न `manim` कमांड लाइन से जाता है, और न `Scene.render` से।

## पैरामीटर

### class Scene (`__init__`)

```python
def __init__(self, renderer: CairoRenderer | OpenGLRenderer | None = None, camera_class: type[Camera] = Camera, always_update_mobjects: bool = False, random_seed: int | None = None, skip_animations: bool = False) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` | `None` | **पास न करें**: RTM विंडो और रिकॉर्डिंग स्वयं संभालता है, इसलिए कस्टम renderer का कोई अर्थ नहीं |
| `camera_class` | `type[Camera]` | `Camera` | इस दृश्य द्वारा उपयोग की जाने वाली कैमरा क्लास। किसी भी `Camera` सबक्लास को **स्वीकार करता है**; विशेष दृश्य इसे स्वतः बदल देते हैं (जैसे [MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md) `MovingCamera` का उपयोग करता है); सामान्यतः आप इसे हाथ से पास नहीं करते |
| `always_update_mobjects` | `bool` | `False` | **बदलना अनुशंसित नहीं**: यह केवल "स्थिर Wait" (फ़्रीज़ करना या फ़्रेम गिनती आगे बढ़ाना) पर RTM के निर्णय को प्रभावित करता है; मापा गया आउटपुट कोई अंतर नहीं दिखाता |
| `random_seed` | `int \| None` | `None` (`config.seed` लेता है) | रैंडम सीड; पुनरुत्पादन के लिए एक संख्या हार्ड-कोड करें। कोई भी पूर्णांक **स्वीकार करता है**; चित्र सीड के साथ बदलता है (उदाहरण देखें) |
| `skip_animations` | `bool` | `False` | **बदलना अनुशंसित नहीं**: RTM manim के skip पथ का उपयोग नहीं करता, `animate` सामान्य रूप से चलता है; मापा गया आउटपुट कोई अंतर नहीं दिखाता |

> **रिटर्न**: कोई नहीं (एक इंस्टेंस बनाता है)। अपने दृश्य में `__init__` को लापरवाही से **ओवरराइड न करें**: इसे केवल तभी ओवरराइड करें जब आपको कंस्ट्रक्टर पैरामीटर (जैसे `random_seed`) पास करने हों, और `super().__init__(...)` को आगे भेजें; अन्य कोई भी सेटअप `setup()` में रखें।

#### उदाहरण: `Scene.__init__` कंस्ट्रक्टर पैरामीटर

पाँच पैरामीटर में से केवल `random_seed` सीधे दिखाई देता है: उसी दृश्य में बस उस एक संख्या को बदलें और पाँच वर्गों की रंग व्यवस्था बदल जाती है। `camera_class` / `always_update_mobjects` / `skip_animations` के वर्तमान मान भी स्क्रीन पर मुद्रित होते हैं।

```python
import random

from real_time_manim import (
    Scene,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    SEED = 1   #रैंडम सीड: इसे 7 में बदलें और फिर चलाएँ; पाँच वर्गों का रंग क्रम बदल जाता है

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   #"random_seed" को Scene.__init__ में पास करें

    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        info = VGroup(
            Text("random_seed=%d" % self.SEED, font_size=36, color=YELLOW),
            Text("camera_class=%s" % type(self.camera).__name__, font_size=28, color=WHITE),
            Text("always_update_mobjects=%s  skip_animations=%s" % (
                self.always_update_mobjects, self.skip_animations), font_size=22, color=GREEN),
        ).arrange(DOWN, buff=0.15).to_edge(UP)   #तीन लेबल पंक्तियाँ: वर्तमान कंस्ट्रक्टर पैरामीटर मान स्क्रीन पर मुद्रित करें
        order = [0, 1, 2, 3, 4]   #0..4 की एक इंडेक्स सूची तैयार करें
        random.shuffle(order)   #शफ़ल करें; परिणाम केवल "random_seed" से निर्धारित होता है
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   #पाँच रंग
        row = VGroup(*[Square(color=colors[i], side_length=0.9) for i in order])   #शफ़ल किए गए इंडेक्स क्रम में वर्ग बनाएँ
        row.arrange(RIGHT, buff=0.3).to_edge(DOWN)   #बाएँ से दाएँ एक पंक्ति में व्यवस्थित करें; रंग क्रम = शफ़ल क्रम
        self.add(info, row)   #लेबल और वर्गों की इस पंक्ति को दृश्य में जोड़ें
        win.play(FadeIn(row), run_time=0.5)   #पूरी पंक्ति को फ़ेड इन करें
        win.play(Wait(0.5))   #0.5 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: यह `SEED` को `Scene.__init__` के `random_seed` में पास करने के लिए `__init__` को ओवरराइड करता है; फिर `construct` में यह उस सीड से निर्धारित रैंडम अनुक्रम का उपयोग `[0, 1, 2, 3, 4]` को शफ़ल करने के लिए करता है और शफ़ल क्रम में पाँच रंगीन वर्गों की एक पंक्ति को फ़ेड इन करता है। स्क्रीन के ऊपर वर्तमान `random_seed`, `camera_class` और अन्य दो बूलियन पैरामीटर दिखाए जाते हैं।

पूरे दृश्य में यादृच्छिकता का कोई अन्य स्रोत नहीं है, इसलिए इस पंक्ति का रंग क्रम पूरी तरह से एक संख्या `random_seed` से तय होता है — वीडियो का पहला भाग `SEED = 1` है (हरा, पीला, सफ़ेद, नीला, लाल) और दूसरा भाग `SEED = 7` है (सफ़ेद, नीला, पीला, लाल, हरा)।

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-ctor.mp4" controls width="560"></video>

> नोट: `random.seed` / `np.random.seed` पहले से ही `Scene.__init__` के अंदर सीड किए जाते हैं, और आपके कोड में इसके बाद कोई भी रैंडम कॉल उसी सीड का उपभोग करता है; हर रन में बिल्कुल वही परिणाम पाने के लिए `SEED` को हार्ड-कोड करें।
>
> डिफ़ॉल्ट `camera_class=Camera` है, जो स्क्रीन पर दिखाया गया `Camera` है; `MovingCamera` जैसे विशेष कैमरा के लिए [MovingCamera](../Cameras/02-MovingCamera.md) देखें।

### दृश्य जीवनचक्र: `Scene.setup` / `Scene.construct` / `Scene.tear_down`

```python
def setup(self) -> None:
def construct(self) -> None:
def tear_down(self) -> None:
```

| विधि | कब चलती है | क्या RTM इसे कॉल करता है? | विवरण |
| --- | --- | --- | --- |
| `setup()` | `construct()` से पहले | हाँ | कोई पैरामीटर नहीं, कोई रिटर्न मान नहीं। साझा-ऑब्जेक्ट तैयारी यहाँ रखें (वर्ग, प्लॉट, कैमरा सेटअप); यही `MovingCameraScene` और `ZoomedScene` जैसी सबक्लासों को भी इनिशियलाइज़ करता है |
| `construct()` | `setup()` के बाद | हाँ | कोई पैरामीटर नहीं, कोई रिटर्न मान नहीं। आपका सारा एनिमेशन कोड यहाँ आता है: चीज़ों को `add(...)` से स्क्रीन पर रखें, `win.play(...)` से एनिमेशन चलाएँ, `remove(...)` से हटाएँ |
| `tear_down()` | जब दृश्य समाप्त होता है | हाँ | कोई पैरामीटर नहीं, कोई रिटर्न मान नहीं। manim इसे `Scene.render()` के अंत में कॉल करता है; RTM इसे record जीवनचक्र (`real_time_manim/record.py` में `scene_lifecycle`) से try/finally के अंदर कॉल करता है, जिससे सामान्य और अपवाद दोनों पथों पर इसका **एक बार** चलना सुनिश्चित होता है, और यह केवल आपका हुक चलाता है, फ़ाइल लेखक की दूसरी सफ़ाई को ट्रिगर नहीं करता (pytest `tests/test_gap_wait_timeline.py` द्वारा सत्यापित)। आप समापन सफ़ाई `construct()` के अंत में भी रख सकते हैं (`win.close()` के बाद भी) |

#### उदाहरण: स्क्रिप्ट का ढाँचा (setup → construct)

`setup` में तैयार किया गया वर्ग `construct` में बनाया जाता है, जो सिद्ध करता है कि `setup` वास्तव में पहले चलता है; `tear_down` में प्रिंट तब दिखता है जब दृश्य समाप्त होता है।

```python
from real_time_manim import Scene, Square, Text, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class LifeDemo(Scene):
    def setup(self):
        self.square = Square(color=BLUE)   #setup construct से पहले चलता है; साझा ऑब्जेक्ट तैयार करने के लिए इसका उपयोग करें

    def tear_down(self):
        print("tear_down ran")   #(RTM 2026-10-16 से इसे भी कॉल करता है: record जीवनचक्र का try/finally एक बार चलना सुनिश्चित करता है)

    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("setup -> construct", font_size=40, color=YELLOW).to_edge(UP)   #स्क्रीन पर शीर्षक
        self.add(title)   #शीर्षक को दृश्य में जोड़ें
        win.play(Create(self.square), run_time=0.8)   #setup() में तैयार किए गए वर्ग को बनाएँ
        win.play(Wait(0.5))   #0.5 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: `setup()` एक नीला वर्ग बनाता है और उसे `self.square` पर रखता है; `construct()` एक RTM विंडो खोलता है, ऊपर एक शीर्षक पंक्ति रखता है, फिर उस वर्ग को `Create` से बनाता है और अंत में 0.5 सेकंड प्रतीक्षा करके समाप्त करता है।

वर्ग का बनाया जाना सिद्ध करता है कि `setup()` `construct()` से पहले चलता है। `tear_down()` दृश्य समाप्त होने पर चलता है और कंसोल पर `tear_down ran` मुद्रित करता है — एक बार चलाकर सत्यापित करें।

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-life.mp4" controls width="560"></video>

> नोट: `MLWindow(960, 540)` को ज़बरदस्ती 1920×1080 में सुधारा जाता है और एक संकेत पंक्ति मुद्रित करता है; यह कोई त्रुटि नहीं है, और आपको आकार बदलने की आवश्यकता नहीं है।
>
> कई दृश्यों द्वारा साझा की जाने वाली कोई भी तैयारी `setup()` में रखें — RTM ने इसके लिए एक समर्पित जीवनचक्र कॉल जोड़ा है, और `MovingCameraScene` का व्यूफ़ाइंडर `self.camera.frame` `setup()` में बनाया जाता है।

### `Scene.render`

```python
def render(self, preview: bool = False) -> bool:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `preview` | `bool` | `False` | जब `True` हो, रेंडरिंग के बाद फ़ाइल व्यूअर खोलता है |

`bool` लौटाता है (`True` का अर्थ है कि दृश्य को फिर से चलाने की आवश्यकता है)।

**RTM `Scene.render` से नहीं जाता**: record मॉड्यूल (`fast_record_scene` / `record_scene`) दृश्य को सीधे `setup` → `construct` के रूप में चलाता है और रिकॉर्डिंग संभालता है, इसलिए `render` में समापन (फ़ाइल लेखक का `finish`, "फ़ाइल व्यूअर खोलें") कभी नहीं होता — `tear_down` अब समापन पर record जीवनचक्र द्वारा कॉल किया जाता है (पिछला अनुभाग देखें)। कोई वीडियो उत्पन्न नहीं होता; आउटपुट पाने के लिए [Recording methods](../../00-Getting-Started/03-Recording-Methods.md) से `fast_record_scene(...)` का उपयोग करें।

### `Scene.camera` / `Scene.time`

```python
@property
def camera(self) -> Camera | OpenGLCamera: ...
@property
def time(self) -> float: ...
```

| विशेषता | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `self.camera` | `Camera \| OpenGLCamera` | `camera_class` का एक इंस्टेंस | सीधे पढ़ने योग्य विशेषता: वर्तमान दृश्य का कैमरा ऑब्जेक्ट। पैन/ज़ूम/टिल्ट बस इसकी स्थिति बदलना है (जैसे `self.camera.frame`); [Camera](../Cameras/01-Camera.md) देखें |
| `self.time` | `float` | उत्सर्जित फ़्रेमों के साथ जमा होता है | **उपयोग योग्य**: हर खींचा गया फ़्रेम उस फ़्रेम का `dt` जोड़ता है (manim के `add_frame` शब्दार्थ से मेल खाता; न खींचा गया फ़्रेम कुछ नहीं जोड़ता)। "कितने सेकंड बीते हैं" जानने के लिए इसे सीधे पढ़ें, या स्वयं `run_time` जमा करें |

#### उदाहरण: `Scene.time` को फ़्रेम-दर-फ़्रेम पढ़ना

वर्ग चलता है और समय बीतता है जबकि लेबल हर फ़्रेम में ताज़ा होता है — यह सीधा प्रमाण है कि `self.time` उत्सर्जित फ़्रेमों के साथ जमा होता है।

```python
from real_time_manim import Scene, Square, Text, UP, DOWN, RIGHT, linear
from real_time_manim.vulkan_bind import MLWindow, Wait

class TimeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        sq = Square(color=GREEN).shift(DOWN)   #एक वर्ग जो चलता है, सिद्ध करता है कि समय वास्तव में बीतता है
        label = Text("scene.time = 0.00", font_size=40, color=YELLOW).to_edge(UP)   #self.time दिखाने वाला लेबल

        def show_time(m):   #हर फ़्रेम में "self.time" को लेबल में ताज़ा करें
            m.become(Text("scene.time = %.2f" % self.time, font_size=40, color=YELLOW).to_edge(UP))

        label.add_updater(show_time)   #mobject-स्तरीय updater: RTM इसे हर फ़्रेम चलाता है
        self.add(sq, label)   #वर्ग और लेबल को दृश्य में जोड़ें
        win.play(sq.animate.shift(RIGHT * 4), run_time=0.8, rate_func=linear)   #वर्ग स्थिर गति से दाएँ चलता है
        win.play(Wait(0.4))   #0.4 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: यह लेबल पर एक mobject-स्तरीय updater लगाता है जो हर फ़्रेम में `self.time` को पाठ में ताज़ा करता है; इसी बीच वर्ग 0.8 सेकंड तक स्थिर गति से दाएँ चलता है, इसलिए समय चलता है और लेबल उसके साथ आगे बढ़ता है।

`self.time` रेंडरर की जमा होती घड़ी पढ़ता है: Timeline द्वारा खींचा गया प्रत्येक फ़्रेम `renderer.time` में एक फ़्रेम का `dt` जोड़ता है (न खींचे गए फ़्रेम नहीं गिने जाते), जो manim के `add_frame` के समान शब्दार्थ है।

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-time.mp4" controls width="560"></video>

> नोट: जब आपको "अब हम किस सेकंड पर हैं" जानना हो, तो सीधे `self.time` पढ़ें (यह प्रति खींचे गए फ़्रेम में एक बार जमा होता है, और जब फ़्रेम नहीं खींचा जाता तो आगे नहीं बढ़ता); इसे स्क्रीन पर दिखाने के लिए, उदाहरण की तरह किसी updater से `Text` ताज़ा करें, या समय को दृश्यमान मान में बदलने के लिए `ValueTracker` का उपयोग करें।
>
> `self.camera` पूरी तरह उपयोग योग्य है: यह एक सामान्य कैमरा ऑब्जेक्ट है, और `frame` बदलने या `set(width=...)` जैसे ऑपरेशन सभी RTM द्वारा पहचाने जाते हैं।
---

इन्हें भी देखें: [सामग्री प्रदर्शित करना](02-Displaying-Content.md) · [चलाना और प्रतीक्षा](03-Play-and-Wait.md) · [क्विकस्टार्ट](../../00-Getting-Started/02-Quickstart.md) · [रिकॉर्डिंग विधियाँ](../../00-Getting-Started/03-Recording-Methods.md)