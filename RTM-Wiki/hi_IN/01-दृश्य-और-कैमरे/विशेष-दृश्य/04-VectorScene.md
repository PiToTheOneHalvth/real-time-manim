# VectorScene

यह रैखिक-बीजगणित सिखाने वाला दृश्य है, जो संख्या-रेखा तल पर सदिश खींचने, निर्देशांक लिखने और आधार सदिशों को लेबल करने के लिए है; ग्रिड-रूपांतरण वाले play के लिए [LinearTransformationScene](05-LinearTransformationScene.md) देखें। RTM में परीक्षण करते समय ऐसी हर विधि काम करती है जिसमें play हो सकने वाला एनिमेशन है।

पहले एक सामान्य पूर्व-शर्त: `add_plane()` से लौटाया गया plane स्वतः `self.plane` पर **नहीं** टाँगा जाता, जबकि `get_vector` / `add_vector` को `self.plane` पढ़ना होता है।

इसलिए उदाहरणों में हर `add_plane` के तुरंत बाद `self.plane = plane` लिखा गया है ताकि उसे हाथ से टाँगा जाए, और आपके अपने कोड में भी ऐसा ही करना चाहिए।

## पैरामीटर

### class VectorScene

```python
def __init__(self, basis_vector_stroke_width: float = 6.0, **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `basis_vector_stroke_width` | `float` | `6.0` | आधार सदिशों की स्ट्रोक चौड़ाई (`get_basis_vectors` द्वारा बनाए गए `i_hat` / `j_hat`); धनात्मक संख्याएँ **स्वीकार करता है**, उदाहरणों में `6.0` और `2.0` का अंतर है, छोटा मान पतला होता है |
| `**kwargs` | `Any` | — | `Scene.__init__` को आगे भेजा जाता है (`random_seed` इत्यादि, देखें [Scene Basics](../दृश्य/01-दृश्य-की-मूल-बातें.md)) |

> **रिटर्न**: कुछ नहीं (एक instance बनाता है)।

### add_plane / add_axes

```python
def add_plane(self, animate: bool = False, **kwargs: Any) -> NumberPlane:
def add_axes(self, animate: bool = False, color: ParsableManimColor | Iterable[ParsableManimColor] = WHITE) -> Axes:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | `True` होने पर यह `Create` के साथ ग्रिड खींचने / अक्ष खींचने वाला प्रवेश play करता है (अंदर ही `self.play`, इसलिए RTM में पहले `self.play = win.play` सेट करें) |
| `color` | `ParsableManimColor \| Iterable[...]` | `WHITE` | केवल `add_axes`: अक्ष का रंग, कोई भी रंग **स्वीकार करता है** |
| `**kwargs` | `Any` | — | केवल `add_plane`: `NumberPlane` को आगे भेजा जाता है (जैसे `x_range`, `y_range`) |

> **रिटर्न**: `add_plane` एक `NumberPlane` लौटाता है (हाथ से `self.plane = ...` करना याद रखें), `add_axes` `Axes` लौटाता है।

#### उदाहरण: कंस्ट्रक्टर पैरामीटर और `add_plane` बदलना

वही दृश्य दो बार चलाया गया है, बस कंस्ट्रक्टर पैरामीटर `basis_vector_stroke_width` बदला गया है: पहले ग्रिड को `Create` किया जाता है, फिर अक्ष खींचने पर जाया जाता है, और अंत में आधार सदिशों को स्क्रीन पर रखकर स्ट्रोक-चौड़ाई का अंतर देखा जाता है।

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # एनिमेशन का समय खर्च किए बिना शीर्ष कैप्शन टेक्स्ट को तुरंत बदल देता है
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class PlaneAxesBase(VectorScene):
    STROKE = 6.0   # उपवर्ग इसे घटाते हैं ताकि आधार सदिश पतले होते दिखें
    TAG = ""       # उपवर्ग शीर्षक के लिए स्ट्रोक-चौड़ाई की संख्या भरते हैं

    def __init__(self, **kwargs):
        super().__init__(basis_vector_stroke_width=self.STROKE, **kwargs)   # "basis_vector_stroke_width" को VectorScene.__init__ को भेजता है

    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाता है
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाँधता है
        self.play = win.play   # add_plane / add_axes अंदर ही self.play कॉल करते हैं, इसलिए पहले इसे विंडो से जोड़ें
        cap = Text("", font_size=28, color=YELLOW)   # शीर्ष कैप्शन टेक्स्ट (सामग्री बाद में बदली जाती है)
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के ऊपर ले जाता है
        self.add(cap)   # इसे दृश्य में जोड़ता है

        say(cap, "add_plane(animate=True)")
        plane = self.add_plane(animate=True)   # Create के साथ ग्रिड तल खींचता है
        self.plane = plane   # get_vector / add_vector दोनों self.plane पढ़ते हैं, इसलिए इसे हाथ से टाँगें
        win.play(Wait(1.2))   # 1.2s के लिए रोकें

        say(cap, "add_axes(animate=True, color=WHITE)")
        self.remove(plane)   # ग्रिड को हटा देता है
        self.add_axes(animate=True, color=WHITE)   # Create के साथ अक्ष खींचता है
        win.play(Wait(0.9))   # 0.9s के लिए रोकें

        say(cap, "get_basis_vectors() stroke=%.1f" % self.STROKE)
        self.add(self.get_basis_vectors())   # i_hat / j_hat को स्क्रीन पर रखता है, कंस्ट्रक्टर की स्ट्रोक चौड़ाई पर
        win.play(Wait(1.6))   # 1.6s के लिए रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें




```

यह कोड क्या करता है: पहली क्लिप (स्ट्रोक चौड़ाई 6.0) `add_plane(animate=True)` से ग्रिड को `Create` करती है और उसे हाथ से `self.plane` पर टाँगती है, फिर ग्रिड हटाने के बाद `add_axes(animate=True, color=WHITE)` से अक्ष खींचती है, और अंत में डिफ़ॉल्ट `i_hat`/`j_hat` को स्क्रीन पर रखती है — आधार सदिशों की मोटाई कंस्ट्रक्टर पैरामीटर है। दूसरी क्लिप शब्दशः वही है, बस स्ट्रोक चौड़ाई `2.0` है, और तुलना के लिए दोनों क्लिप एक ही वीडियो में जोड़ दी गई हैं।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-plane.mp4" controls width="560"></video>

> नोट: `self.plane = plane` करना न भूलें (`get_vector` / `add_vector` / `label_vector` सभी इसे पढ़ते हैं)। अक्ष खींचने के मामले में, उदाहरण जान-बूझकर अक्ष खींचने से पहले `self.remove(plane)` करता है, ताकि दोनों चरण फ़्रेम में एक-दूसरे पर न चढ़ें। `basis_vector_stroke_width` केवल `get_basis_vectors()` (और दृश्य शुरू होते ही स्वतः स्क्रीन पर आने वाले आधार सदिशों) को प्रभावित करता है, अक्ष की स्ट्रोक चौड़ाई को नहीं।

### add_vector / get_vector

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = True, **kwargs: Any) -> Arrow:
def get_vector(self, numerical_vector: Vector3DLike, **kwargs: Any) -> Arrow:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | सदिश: निर्देशांकों की सूची `[2, 1]` या पहले से तैयार `Arrow` ऑब्जेक्ट |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | सदिश का रंग, कोई भी रंग **स्वीकार करता है** |
| `animate` | `bool` | `True` | क्या यह `GrowArrow` के साथ प्रवेश करता है (अंदर ही `self.play`, इसलिए RTM में पहले `self.play = win.play` सेट करें) |
| `numerical_vector` | `Vector3DLike` | — | केवल `get_vector`: निर्देशांकों से एक `Arrow` बनाता है |
| `**kwargs` | `Any` | — | `Arrow` / एनिमेशन को आगे भेजा जाता है |

> **रिटर्न**: दोनों एक `Arrow` लौटाते हैं; `add_vector` उसे दृश्य में जोड़ता है और `moving_vectors` में पंजीकृत करता है, जबकि `get_vector` **केवल उसे बनाता है और नहीं जोड़ता** — कब `self.add` करना है, यह आप पर है।

#### उदाहरण: `add_vector` / `get_vector` बदलना

एक ही ग्रिड पर: `add_vector` एक पीला सदिश जोड़ता है जो स्वतः प्रवेश करता है, जबकि `get_vector` एक और सदिश बनाता है जिसे आप हाथ से `self.add` करते हैं।

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # एनिमेशन का समय खर्च किए बिना शीर्ष कैप्शन टेक्स्ट को तुरंत बदल देता है
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorAddDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाता है
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाँधता है
        self.play = win.play   # add_vector अंदर ही self.play कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        cap = Text("", font_size=28, color=YELLOW)   # शीर्ष कैप्शन टेक्स्ट (सामग्री बाद में बदली जाती है)
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के ऊपर ले जाता है
        self.add(cap)   # इसे दृश्य में जोड़ता है
        plane = self.add_plane(animate=False)   # ग्रिड को सीधे स्क्रीन पर रखता है
        self.plane = plane   # get_vector / add_vector दोनों self.plane पढ़ते हैं, इसलिए इसे हाथ से टाँगें

        say(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        self.add_vector([2, 1], color=YELLOW, animate=True)   # निर्देशांकों से सदिश बनाता है, जो GrowArrow के साथ प्रवेश करता है
        win.play(Wait(1.5))   # 1.5s के लिए रोकें

        say(cap, "get_vector([-2, 1]) -> self.add(arrow)")
        arrow = self.get_vector([-2, 1])   # केवल Arrow बनाता है: दृश्य में नहीं जोड़ा जाता, पंजीकृत नहीं होता
        self.add(arrow)   # कब जोड़ना है, यह स्वयं तय करें
        win.play(Wait(1.6))   # 1.6s के लिए रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: ग्रिड को स्क्रीन पर रखकर उसे `self.plane` पर टाँगने के बाद, यह पहले `add_vector([2, 1], animate=True)` कॉल करता है — निर्देशांकों से एक पीला तीर बनाकर उसे `GrowArrow` से बढ़ाकर बाहर निकालता है; फिर `get_vector([-2, 1])` केवल एक सफ़ेद तीर ऑब्जेक्ट बनाता है, और जब तक हाथ से `self.add(arrow)` नहीं किया जाता, दृश्य में कुछ नहीं बदलता, तब वह दिखाई देता है। अंत में एक ही फ़्रेम में दो सदिश साथ-साथ होते हैं, जो सीधे दोनों विधियों का "जोड़ता है या नहीं, play करता है या नहीं" वाला अंतर दिखाते हैं।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-addvec.mp4" controls width="560"></video>

> नोट: `add_vector` का `animate` डिफ़ॉल्ट रूप से `True` है (`get_vector` कोई एनिमेशन ही नहीं play करता); "पहले बनाओ, बाद में स्क्रीन पर रखो" के लिए `get_vector` + अपना `self.add` इस्तेमाल करें। `color` तभी असर करता है जब आप निर्देशांक भेजते हैं (पहले से तैयार `Arrow` नहीं)। दोनों विधियाँ `self.plane` पढ़ती हैं, इसलिए इसे हाथ से टाँगना न भूलें।

### write_vector_coordinates, label_vector, get_vector_label

```python
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def label_vector(self, vector: Vector, label: ManimTextLabel | str, animate: bool = True, **kwargs: Any) -> ManimTextLabel:
def get_vector_label(self, vector: Vector, label: ManimTextLabel | str, at_tip: bool = False, direction: str = "left", rotate: bool = False, color: ParsableManimColor | None = None, label_scale_factor: float = LARGE_BUFF - 0.2) -> ManimTextLabel:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vector` | `Vector` | — | जिस सदिश को लेबल करना है / जिसके निर्देशांक लिखने हैं (दृश्य में पहले से मौजूद `Arrow`) |
| `label` | `ManimTextLabel \| str` | — | लेबल की सामग्री; **एक अक्षर को तीर वाले अक्षर के रूप में टाइपसेट किया जाता है** (उदाहरण में `v`), कई अक्षर सामान्य रूप से क्षैतिज रूप में रखे जाते हैं |
| `animate` | `bool` | `True` | केवल `label_vector`: क्या यह `Write` के साथ प्रवेश करता है (अंदर ही `self.play`, इसलिए RTM में पहले `self.play = win.play` सेट करें) |
| `at_tip` | `bool` | `False` | केवल `get_vector_label`: लेबल को तीर की नोक पर रखता है |
| `direction` | `str` | `"left"` | केवल `get_vector_label`: सदिश की किस ओर रखना है, `"left"` / `"right"` |
| `rotate` | `bool` | `False` | केवल `get_vector_label`: क्या इसे सदिश की दिशा में झुकाना है |
| `color` | `ParsableManimColor \| None` | `None` (सदिश के अनुसार) | केवल `get_vector_label`: लेबल का रंग |
| `label_scale_factor` | `float` | `LARGE_BUFF - 0.2` | केवल `get_vector_label`: लेबल का स्केल, उदाहरण में `1.0` इस्तेमाल होता है |
| `**kwargs` | `Any` | — | `Matrix` / लेबल निर्माण / एनिमेशन को आगे भेजा जाता है |

> **रिटर्न**: `write_vector_coordinates` एक `Matrix` लौटाता है (एक स्तंभ मैट्रिक्स, जो foreground layer में भी जोड़ा जाता है); `label_vector` / `get_vector_label` एक लेबल mobject लौटाते हैं — पहला एनिमेशन play करता है और उसे पंजीकृत करता है, दूसरा **केवल उसे बनाता है**, इसलिए उसे स्वयं `self.add` करें।

#### उदाहरण: `write_vector_coordinates` / `label_vector` बदलना

एक सदिश बारी-बारी से तीन काम करता है: स्तंभ मैट्रिक्स `[2, 1]` लिखना, `label_vector` से एक लेबल लगाना (एक अक्षर तीर वाले अक्षर के रूप में टाइपसेट होता है), और `get_vector_label` से नोक पर एक और लेबल बनाकर उसे हाथ से जोड़ना।

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # एनिमेशन का समय खर्च किए बिना शीर्ष कैप्शन टेक्स्ट को तुरंत बदल देता है
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorLabelDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाता है
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाँधता है
        self.play = win.play   # नीचे कई विधियाँ अंदर ही self.play कॉल करती हैं, इसलिए पहले इसे विंडो से जोड़ें
        cap = Text("", font_size=28, color=YELLOW)   # शीर्ष कैप्शन टेक्स्ट (सामग्री बाद में बदली जाती है)
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के ऊपर ले जाता है
        self.add(cap)   # इसे दृश्य में जोड़ता है
        plane = self.add_plane(animate=False)   # ग्रिड को सीधे स्क्रीन पर रखता है
        self.plane = plane   # add_vector self.plane पढ़ता है, इसलिए इसे हाथ से टाँगें
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # पहले एक सदिश ऑब्जेक्ट चाहिए

        say(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # स्तंभ मैट्रिक्स [2, 1] लिखता है और उसे foreground layer में पंजीकृत करता है
        win.play(Wait(1.5))   # 1.5s के लिए रोकें

        say(cap, "label_vector(v, 'v')")
        self.label_vector(v, "v")   # सदिश के पास एक लेबल Write करता है; एक अक्षर तीर वाले अक्षर v के रूप में टाइपसेट होता है
        win.play(Wait(1.5))   # 1.5s के लिए रोकें

        say(cap, "get_vector_label(v, 'w', at_tip=True, ...)")
        lab = self.get_vector_label(   # केवल लेबल बनाता है, कोई एनिमेशन नहीं play करता; सारे पैरामीटर यहीं हैं
            v, "w", at_tip=True, direction="right",
            rotate=False, color=GREEN, label_scale_factor=1.0)
        self.add(lab)   # इसे स्वयं दृश्य में जोड़ें
        win.play(Wait(1.6))   # 1.6s के लिए रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले एक `[2, 1]` पीला सदिश जोड़ता है, फिर बारी-बारी से तीन एनोटेशन सामने लाता है।

- (1) `write_vector_coordinates(v)` सदिश के पास स्तंभ मैट्रिक्स `★[2, 1]` लिखता है
- (2) `label_vector(v, "v")` `Write` से सदिश के पास एक लेबल लिखता है, और एक अक्षर `v` तीर वाले अक्षर के रूप में टाइपसेट होता है
- (3) `get_vector_label(v, "w", at_tip=True, ...)` केवल तीर की नोक पर एक हरा `w` बनाता है, जो हाथ से `self.add` करने पर दिखाई देता है

तीनों एनोटेशन अंत में एक ही स्क्रीन साझा करते हैं।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-labels.mp4" controls width="560"></video>

> नोट: `label_vector` एनिमेशन play करता है (डिफ़ॉल्ट रूप से `animate=True`), इसलिए RTM में पहले `self.play = win.play` लिखें; `get_vector_label` कोई एनिमेशन नहीं play करता और एक "बिल्डर" है, इसलिए `self.add` न भूलें। एक अक्षर वाले `label` का तीर-अक्षर टाइपसेटिंग अपस्ट्रीम टाइपसेटिंग नियम है, रेंडरिंग की समस्या नहीं।
>
> `at_tip=True` लेबल को तीर की नोक पर रखता है — अगर पास में कोई मैट्रिक्स भी हो तो दोनों काफ़ी करीब आ जाते हैं, इसलिए उन्हें अलग रखने के लिए डिफ़ॉल्ट `at_tip=False` + `direction="left"` इस्तेमाल करें।

### get_basis_vectors / get_basis_vector_labels

```python
def get_basis_vectors(self, i_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = X_COLOR, j_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = Y_COLOR) -> VGroup:
def get_basis_vector_labels(self, **kwargs: Any) -> VGroup:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `i_hat_color` | `ParsableManimColor \| Iterable[...]` | `X_COLOR` (यानी `GREEN_C`) | `î` का रंग; कोई भी रंग **स्वीकार करता है**, उदाहरण मानक `GREEN` ले आता है (बस एक शेड गहरा, फ़्रेम में बारीक अंतर) |
| `j_hat_color` | `ParsableManimColor \| Iterable[...]` | `Y_COLOR` (यानी `RED_C`) | `ĵ` का रंग; उदाहरण `RED` ले आता है |
| `**kwargs` | `Any` | — | केवल `get_basis_vector_labels`: लेबल निर्माण को आगे भेजा जाता है |

> **रिटर्न**: दोनों एक `VGroup` लौटाते हैं (वे केवल उसे बनाते हैं और दृश्य में नहीं जोड़ते, इसलिए उसे स्वयं `self.add` करें); स्ट्रोक चौड़ाई कंस्ट्रक्टर पैरामीटर `basis_vector_stroke_width` से तय होती है।

#### उदाहरण: `get_basis_vectors` बदलना

एक ही स्क्रीन पर, पहले डिफ़ॉल्ट रंगों (`X_COLOR` / `Y_COLOR`) में आधार सदिश + लेबल, फिर तुलना के लिए `GREEN` / `RED` पर बदले गए।

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # एनिमेशन का समय खर्च किए बिना शीर्ष कैप्शन टेक्स्ट को तुरंत बदल देता है
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class BasisDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाता है
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाँधता है
        cap = Text("", font_size=28, color=YELLOW)   # शीर्ष कैप्शन टेक्स्ट (सामग्री बाद में बदली जाती है)
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के ऊपर ले जाता है
        self.add(cap)   # इसे दृश्य में जोड़ता है
        plane = self.add_plane(animate=False)   # ग्रिड को सीधे स्क्रीन पर रखता है
        self.plane = plane   # सदिशों से कोई लेना-देना नहीं, बस पृष्ठभूमि

        say(cap, "get_basis_vectors() default X_COLOR / Y_COLOR")
        basis = self.get_basis_vectors()   # डिफ़ॉल्ट: i_hat हरा (X_COLOR), j_hat लाल (Y_COLOR)
        labels = self.get_basis_vector_labels()   # i_hat / j_hat के लिए MathTex लेबल
        self.add(basis, labels)   # इन्हें एक साथ दृश्य में जोड़ता है
        win.play(Wait(1.6))   # 1.6s के लिए रोकें

        self.remove(basis, labels)   # डिफ़ॉल्ट रंग वाले आधार सदिशों को हटा देता है
        say(cap, "get_basis_vectors(i_hat_color=GREEN, j_hat_color=RED)")
        basis2 = self.get_basis_vectors(   # manim के मानक GREEN / RED ले आता है (डिफ़ॉल्ट से अलग)
            i_hat_color=GREEN, j_hat_color=RED)
        self.add(basis2, labels)   # लेबल दोबारा इस्तेमाल होते हैं, केवल रंग बदले हैं
        win.play(Wait(1.6))   # 1.6s के लिए रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले डिफ़ॉल्ट रंग वाले `î`/`ĵ` (क्रमशः `GREEN_C`/`RED_C`) के लिए `get_basis_vectors()` कॉल करता है और उन्हें `get_basis_vector_labels()` से मिले `MathTex` लेबल के साथ स्क्रीन पर रखता है; 0.9 सेकंड बाद उन्हें हटाकर स्पष्ट रूप से `GREEN`/`RED` भेजे गए संस्करण को ले आता है (लेबल दोबारा इस्तेमाल करते हुए), फिर 0.9 सेकंड और देखता है।

दोनों रंग-चरणों में बस एक शेड का अंतर है, इसलिए तुलना आँख से बारीक लगती है — स्पष्ट दिखने वाले अंतर के लिए अपने रंग भेजें (जैसे `BLUE`/`ORANGE`)।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-basis.mp4" controls width="560"></video>

> नोट: डिफ़ॉल्ट `X_COLOR = GREEN_C` और `Y_COLOR = RED_C` हैं, जो `GREEN`/`RED` से बस एक शेड दूर हैं, इसलिए दोनों क्लिप लगभग एक जैसी दिखती हैं — स्पष्ट अंतर के लिए तेज़ विरोधाभासी रंग भेजें। दोनों विधियाँ केवल बनाती हैं और दृश्य में नहीं जोड़तीं। लेबल `MathTex` हैं (RTM के Typst रूपांतरण पथ से रेंडर होते हैं), और स्ट्रोक चौड़ाई पूरी तरह `basis_vector_stroke_width` से नियंत्रित होती है।

### vector_to_coords

```python
def vector_to_coords(self, vector: Vector3DLike, integer_labels: bool = True, clean_up: bool = True) -> tuple[Matrix, Line, Line]:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | — | विघटित करने के लिए निर्देशांक, जैसे `[-1, 2]`, `[1.5, -1]` |
| `integer_labels` | `bool` | `True` | लेबल पूर्णांकों में गोल करके दिखाता है (`-1.0` की जगह `-1`); दशमलव लेबल देखने के लिए `False` **स्वीकार करता है** |
| `clean_up` | `bool` | `True` | बाद में दृश्य को पहले जैसा कर देता है (विघटन रेखाएँ और मैट्रिक्स स्वतः हट जाते हैं) |

> **रिटर्न**: `(matrix, x line, y line)` तीनों (विधि स्वयं एनिमेशन play करती है, इसलिए RTM में पहले `self.play = win.play` सेट करें; यह विधि कोई `run_time` नहीं लेती, इसकी गति प्रति कॉल लगभग 6 सेकंड पर स्थिर है)।

#### उदाहरण: `vector_to_coords` बदलना

एक ही दृश्य में लगातार दो बार विघटन: पूर्णांक सदिश `[-1, 2]` (`integer_labels=True`) और दशमलव सदिश `[1.5, -1]` (`integer_labels=False`)।

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # एनिमेशन का समय खर्च किए बिना शीर्ष कैप्शन टेक्स्ट को तुरंत बदल देता है
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class CoordsDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाता है
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाँधता है
        self.play = win.play   # vector_to_coords अंदर ही self.play कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        cap = Text("", font_size=28, color=YELLOW)   # शीर्ष कैप्शन टेक्स्ट (सामग्री बाद में बदली जाती है)
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के ऊपर ले जाता है
        self.add(cap)   # इसे दृश्य में जोड़ता है
        plane = self.add_plane(animate=False)   # ग्रिड को सीधे स्क्रीन पर रखता है
        self.plane = plane   # सदिशों से कोई लेना-देना नहीं, बस पृष्ठभूमि
        say(cap, "vector_to_coords(Vector([-1, 2]), integer_labels=True)")
        arrow = Vector([-1, 2], stroke_width=3,
                       max_tip_length_to_length_ratio=0.15)   #build a thin arrow: the default head is too wide at an angle
        self.vector_to_coords(arrow, integer_labels=True, clean_up=True)   #vector -> coords decomposition; restores state when done
        win.play(Wait(1.0))   #hold 1.0s


        say(cap, "vector_to_coords([1.5, -1], integer_labels=False)")
        arrow2 = Vector([1.5, -1], stroke_width=3,
                        max_tip_length_to_length_ratio=0.15)
        self.vector_to_coords(arrow2, integer_labels=False, clean_up=True)   #non-integers show decimal labels
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पहली बार यह `[-1, 2]` का विघटन करता है — एक सफ़ेद सदिश बढ़कर बाहर आता है, फिर हरी x-घटक रेखा (लेबल `-1`) और लाल y-घटक रेखा (लेबल `2`) खींची जाती है, फिर स्तंभ मैट्रिक्स `[-1, 2]` लिखा जाता है, और `clean_up=True` से यह सब स्वतः हट जाता है।

दूसरी बार यह दशमलव सदिश `[1.5, -1]` ले आता है और `integer_labels` बंद कर देता है, इसलिए लेबल `1.5` और `-1.0` दिखाते हैं (गोल किए गए `2` और `-1` की जगह)। दोनों रन दो अलग लेबल नियमों के अंतर्गत वही विघटन एनिमेशन दिखाते हैं।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-coords.mp4" controls width="560"></video>

> नोट: `vector_to_coords` क्रम से कई एनिमेशन play करता है (सदिश बाहर बढ़ता है, घटक रेखाएँ और लेबल बनते हैं, फिर कॉलम मैट्रिक्स लिखा जाता है) और **इसमें `run_time` पैरामीटर नहीं है** (सिग्नेचर स्थिर है) — प्रति कॉल लगभग 5–6 सेकंड लगते हैं, इसलिए दो बार कॉल करने वाली क्लिप अंतिम होल्ड के अलावा 10 सेकंड से कुछ ज़्यादा चलती है।
>
> `clean_up=True` अंत में विघटन रेखाओं और मैट्रिक्स को हटा देता है; प्रक्रिया को स्क्रीन पर बनाए रखने के लिए `False` भेजें।
>
> उल्टी दिशा वाली `coords_to_vector` (निर्देशांक मैट्रिक्स → सदिश) में अपस्ट्रीम `manim` 0.21 में एक बग है, देखें अगला खंड।

### lock_in_faded_grid / coords_to_vector / show_ghost_movement

```python
def lock_in_faded_grid(self, dimness: float = 0.7, axes_dimness: float = 0.5) -> None:
def coords_to_vector(self, vector: Vector2DLike, coords_start: Point3DLike = 2 * RIGHT + 2 * UP, clean_up: bool = True) -> None:
def show_ghost_movement(self, vector: Arrow | Vector2DLike | Vector3DLike) -> None:
```

तीनों विधियों में अपस्ट्रीम `manim` 0.21 में अपने-अपने बग हैं, और **सामान्य कमांड-लाइन रेंडरिंग भी ठीक उसी तरह क्रैश होती है**; यह RTM की समस्या नहीं है, इसलिए इनके लिए कोई वीडियो नहीं है:

| विधि | अपस्ट्रीम समस्या | स्थिति |
| --- | --- | --- |
| `lock_in_faded_grid` | अंदर ही `renderer.update_frame()` को `scene` आर्ग्युमेंट के बिना कॉल करता है, स्रोत में वहीं TODO टिप्पणी भी है | अनुपयोगी |
| `coords_to_vector` | `Matrix(vector)` `TypeError: 'numpy.float64' object is not iterable` उठाता है | अनुपयोगी |
| `show_ghost_movement` | `VMobject(*Dots)` बनाने पर `ValueError` उठता है (0.20.1 में यह `Dot object has no attribute 'hex'` था) | अनुपयोगी |

अगर आपको बस "फीका ग्रिड" वाला रूप चाहिए, तो `add_plane(animate=False)` के बाद `plane.set_opacity(0.3)` या ऐसा ही कुछ इस्तेमाल करें; "घूमते भूत" वाले रूप के लिए `apply_*` एनिमेशन के पथ-चाप (path-arc) वाला विचार देखें (देखें [LinearTransformationScene](05-LinearTransformationScene.md))।

---

इन्हें भी देखें: [LinearTransformationScene](05-LinearTransformationScene.md), [ThreeDScene](02-ThreeDScene-3D-दृश्य.md), [Scene Basics](../दृश्य/01-दृश्य-की-मूल-बातें.md)
