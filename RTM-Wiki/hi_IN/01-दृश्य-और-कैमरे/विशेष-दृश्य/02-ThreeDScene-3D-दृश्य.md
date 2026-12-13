# ThreeDScene (3D दृश्य)

एक 3D दृश्य-नियंत्रण दृश्य: यह `Scene` को `ThreeDCamera` पर बदल देता है, और आपको किसी भी समय दृश्य (`phi` / `theta` / `gamma`), ज़ूम (`zoom`) और फ़्रेम केंद्र बदलने देता है, साथ ही परिवेशीय घूर्णन, 3D-भ्रम वाला हल्का कंपन, वह fixed परिवार जो वस्तुओं को स्क्रीन पर पिन करता है, और उन्नत उपवर्ग `SpecialThreeDScene`। कोण हमेशा **रेडियन** में होते हैं (`70 * DEGREES` = 70°)।

RTM के अंतर्गत यह सब रेंडर होता है और काम करता हुआ सत्यापित है; ध्यान दें कि दोनों "view" कंस्ट्रक्टर पैरामीटर केवल संग्रहीत होते हैं और अपने आप प्रभावी नहीं होते (उदाहरण 1 देखें)।

## पैरामीटर

### class ThreeDScene

```python
def __init__(self, camera_class: type[ThreeDCamera] = ThreeDCamera, ambient_camera_rotation: dict | None = None, default_angled_camera_orientation_kwargs: dict | None = None, **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `camera_class` | `type[ThreeDCamera]` | `ThreeDCamera` | कैमरा क्लास। **आप पास कर सकते हैं**: `ThreeDCamera` (डिफ़ॉल्ट); इसे बदलना **अनुशंसित नहीं** है — नीचे दिए गए सभी `phi`/`theta`/`gamma`/`zoom` `ThreeDCamera` के गुणों पर काम करते हैं |
| `ambient_camera_rotation` | `dict \| None` | `None` | **संग्रहीत लेकिन अप्रयुक्त**: इसका रूप `{"theta": 0.15}` जैसा होता है; upstream इसे केवल `self.ambient_camera_rotation` पर लटका देता है, पूरी लाइब्रेरी में कोई इसे पढ़ता नहीं, और परीक्षण में फ़्रेम हिलता तक नहीं; घुमाने के लिए `construct` में `begin_ambient_camera_rotation()` कॉल करें (उदाहरण 3) |
| `default_angled_camera_orientation_kwargs` | `dict \| None` | `{"phi": 70*DEGREES, "theta": -135*DEGREES}` | **संग्रहीत, बाद में ही उपयोग होता है**: यह भी पहले संग्रहीत ही होता है, और केवल तब पढ़ा व लागू किया जाता है जब `set_to_default_angled_camera_orientation()` कॉल होता है (उदाहरण 1); कोण सीधे सेट करने के लिए `set_camera_orientation` का उपयोग करें |
| `**kwargs` | `Any` | — | `Scene.__init__` को अग्रेषित (`random_seed` आदि, देखें [Scene Basics](../दृश्य/01-दृश्य-की-मूल-बातें.md)) |

> **रिटर्न**: कुछ नहीं (एक इंस्टेंस बनाता है)।

सहयोगी विधि (एकमात्र स्थान जो `default_angled_camera_orientation_kwargs` पढ़ता है):

```python
def set_to_default_angled_camera_orientation(self, **kwargs: Any) -> None:
```

यह संग्रहीत तिरछे-दृश्य वाला dict (`kwargs` मौके पर ही ओवरराइड कर सकता है, जैसे `set_to_default_angled_camera_orientation(phi=60 * DEGREES)`) `set_camera_orientation` को सौंप देता है; **रिटर्न**: कुछ नहीं।

#### उदाहरण: कंस्ट्रक्टर पैरामीटर बदलना

कुछ भी पास न करने पर, प्रारंभिक दृश्य वास्तव में **सीधा सामने** होता है (`phi=0°`, `theta=0°`; पारंपरिक तिरछा कोण अपने आप नहीं आता)। दोनों view कंस्ट्रक्टर पैरामीटर संग्रहीत होते हैं पर अप्रयुक्त — `default_angled_camera_orientation_kwargs` लागू होने से पहले `set_to_default_angled_camera_orientation()` की प्रतीक्षा करता है, और upstream में `ambient_camera_rotation` को कोई पढ़ता ही नहीं।

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, FadeIn, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # शीर्ष कैप्शन टेक्स्ट को बिना एनिमेशन समय खर्च किए तुरंत बदल दें
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class CtorDefault(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # दृश्य विधियाँ अंदर से self.play कॉल करती हैं, इसलिए पहले इसे विंडो से जोड़ें
        axes = ThreeDAxes()   # डिफ़ॉल्ट 3D अक्ष
        cube = Cube(side_length=1.5).set_color(BLUE)   # संदर्भ के लिए एक नीला घन
        cap = Text("", font_size=30, color=YELLOW)   # शीर्ष कैप्शन टेक्स्ट (सामग्री बाद में बदली जाएगी)
        self.add_fixed_in_frame_mobjects(cap)   # शीर्षक को स्क्रीन पर पिन करें ताकि दृश्य कैसे भी घूमे, यह दर्शक की ओर रहे
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के शीर्ष पर ले जाएँ
        self.add(axes, cube, cap)   # अक्ष, घन और शीर्षक को दृश्य में जोड़ें
        say(cap, "default phi=0° theta=0°")   # कुछ पास नहीं किया: प्रारंभ सीधा सामने वाला दृश्य है
        win.play(FadeIn(cube), run_time=0.5)   # घन को फ़ेड इन करें
        win.play(Wait(1.4))   # डिफ़ॉल्ट दृश्य देखने के लिए 1.4s रुकें
        self.set_to_default_angled_camera_orientation()   # संग्रहीत डिफ़ॉल्ट तिरछा दृश्य {phi:70°, theta:-135°} लागू करें
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # manim के पारंपरिक तिरछे दृश्य पर जाएँ
        win.close()   # RTM विंडो बंद करें


class CtorAngled(ThreeDScene):
    def __init__(self, **kwargs):
        # कंस्ट्रक्टर पैरामीटर केवल self.default_angled_camera_orientation_kwargs में संग्रहीत होता है; कोई इसे अपने आप उपयोग नहीं करता
        super().__init__(
            default_angled_camera_orientation_kwargs=
            {"phi": 60 * DEGREES, "theta": -45 * DEGREES}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # दृश्य विधियाँ अंदर से self.play कॉल करती हैं, इसलिए पहले इसे विंडो से जोड़ें
        axes = ThreeDAxes()   # डिफ़ॉल्ट 3D अक्ष
        cube = Cube(side_length=1.5).set_color(BLUE)   # संदर्भ के लिए एक नीला घन
        cap = Text("", font_size=30, color=YELLOW)   # शीर्ष कैप्शन टेक्स्ट (सामग्री बाद में बदली जाएगी)
        self.add_fixed_in_frame_mobjects(cap)   # शीर्षक को स्क्रीन पर पिन करें
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के शीर्ष पर ले जाएँ
        self.add(axes, cube, cap)   # अक्ष, घन और शीर्षक को दृश्य में जोड़ें
        say(cap, "ctor kwarg stored ... view unchanged")   # कंस्ट्रक्टर पैरामीटर पास किया गया, पर कोई इसे पढ़ता नहीं
        win.play(FadeIn(cube), run_time=0.5)   # घन को फ़ेड इन करें
        win.play(Wait(1.4))   # अभी भी सीधा सामने वाला दृश्य: अकेले पैरामीटर पास करने का कोई प्रभाव नहीं
        self.set_to_default_angled_camera_orientation()   # केवल इस विधि को कॉल करने पर ही यह पढ़ा और लागू किया जाता है
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # इस बार यह कस्टम phi=60° theta=-45° पर जाता है
        win.close()   # RTM विंडो बंद करें


class CtorAmbient(ThreeDScene):
    def __init__(self, **kwargs):
        # यह कंस्ट्रक्टर पैरामीटर भी केवल self.ambient_camera_rotation में संग्रहीत होता है; लाइब्रेरी में कोई इसे नहीं पढ़ता (upstream ऐसा ही है)
        super().__init__(ambient_camera_rotation={"theta": 0.15}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # दृश्य विधियाँ अंदर से self.play कॉल करती हैं, इसलिए पहले इसे विंडो से जोड़ें
        axes = ThreeDAxes()   # डिफ़ॉल्ट 3D अक्ष
        cube = Cube(side_length=1.5).set_color(BLUE)   # संदर्भ के लिए एक नीला घन
        cap = Text("", font_size=30, color=YELLOW)   # शीर्ष कैप्शन टेक्स्ट (सामग्री बाद में बदली जाएगी)
        self.add_fixed_in_frame_mobjects(cap)   # शीर्षक को स्क्रीन पर पिन करें
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के शीर्ष पर ले जाएँ
        self.add(axes, cube, cap)   # अक्ष, घन और शीर्षक को दृश्य में जोड़ें
        self.set_camera_orientation(phi=65 * DEGREES, theta=-90 * DEGREES)   # पहले एक तिरछा दृश्य सेट करें ताकि पता चले कि यह घूमता है या नहीं
        say(cap, "ambient_camera_rotation ... no effect")
        win.play(FadeIn(cube), run_time=0.5)   # घन को फ़ेड इन करें
        win.play(Wait(1.5))   # फ़्रेम हिलता नहीं: इस पैरामीटर को कोई पढ़ता नहीं
        self.begin_ambient_camera_rotation(rate=0.15)   # परिवेशीय घूर्णन केवल विधि के माध्यम से काम करता है
        say(cap, "begin_ambient_camera_rotation(rate=0.15)")
        win.play(Wait(1.5))   # अब यह घूमना शुरू करता है
        self.stop_ambient_camera_rotation()   # रोकें
        win.play(Wait(0.3))   # 0.3s रुकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: लगातार तीन क्लिप, सभी कंस्ट्रक्टर पैरामीटर के बारे में।

- पहला कुछ नहीं पास करता, सीधा सामने शुरू होता है, फिर संग्रहीत पारंपरिक तिरछे दृश्य (70° / -135°) पर जाने के लिए `set_to_default_angled_camera_orientation()` कॉल करता है।
- दूसरा निर्माण के समय एक कस्टम `{phi: 60°, theta: -45°}` पास करता है, और फ़्रेम **तब भी नहीं हिलता** (अकेला पैरामीटर अप्रयुक्त है) जब तक वही विधि कॉल नहीं होती, जो कस्टम कोण पर जाती है।
- तीसरा `ambient_camera_rotation={"theta": 0.15}` पास करता है और फ़्रेम हिलता नहीं, फिर `begin_ambient_camera_rotation()` कॉल करने पर स्विच होता है और यह घूमने लगता है — एक नियंत्रण जो सिद्ध करता है कि दोनों पैरामीटर "संग्रहीत लेकिन अप्रयुक्त" हैं।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-ctor.mp4" controls width="560"></video>

> नोट: कंस्ट्रक्टर पैरामीटर प्रभावी न होना upstream `manim` 0.21 का मौजूदा व्यवहार है; कमांड-लाइन रेंडरिंग और RTM बिल्कुल समान हैं, इसलिए यह RTM की समस्या नहीं है।
>
> रोज़मर्रा के उपयोग में, तिरछा दृश्य सेट करने का सबसे सीधा तरीका `construct` में `set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES)` है; `default_angled_camera_orientation_kwargs` का उद्देश्य है "एक बार प्रीसेट करना और कभी भी उस पर वापस जाना"।
>
> `ambient_camera_rotation` पैरामीटर को पूरी तरह अनदेखा किया जा सकता है; परिवेशीय घूर्णन का उचित मार्ग उदाहरण 3 वाला `begin_ambient_camera_rotation()` है।

### set_camera_orientation / move_camera

`set_camera_orientation` दृश्य को **तुरंत** सेट करता है (कोई एनिमेशन नहीं, एक फ़्रेम की छलांग); `move_camera` **एनिमेशन के साथ** चलता है (यह अंदर से `self.play(...)` कॉल करता है, इसलिए RTM के अंतर्गत पहले `self.play = win.play` सेट करना होगा)। दोनों में पैरामीटर का अर्थ समान है, और `None` के रूप में पास किया गया कोई भी पैरामीटर अपरिवर्तित रहता है।

```python
def set_camera_orientation(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, **kwargs: Any) -> None:
def move_camera(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, added_anims: Iterable[Animation] = [], **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `phi` | `float \| None` | `None` (अपरिवर्तित) | ध्रुवीय कोण (रेडियन): `0` = सामने से सीधे नीचे, `70 * DEGREES` ≈ पारंपरिक तिरछा दृश्य; कोई भी रेडियन मान **स्वीकार करता है** |
| `theta` | `float \| None` | `None` (अपरिवर्तित) | अज़ीमुथ (रेडियन): ऊर्ध्वाधर अक्ष के चारों ओर कितना घूमना है, पारंपरिक मान `-135 * DEGREES` है |
| `gamma` | `float \| None` | `None` (अपरिवर्तित) | रोल कोण (रेडियन): फ़्रेम दृश्य अक्ष के चारों ओर "सिर टेढ़ा करता है"; इसे बड़ा करना **अनुशंसित नहीं**, वरना टेक्स्ट उल्टा हो जाता है |
| `zoom` | `float \| None` | `None` (अपरिवर्तित, अर्थात् `1.0`) | ज़ूम गुणक: `>1` ज़ूम इन, `<1` ज़ूम आउट; सामान्यतः `0.5` ~ `3` **स्वीकार करता है**, बहुत बड़ा होने पर केवल काला ही दिखता है |
| `focal_distance` | `float \| None` | `None` (अपरिवर्तित) | फ़ोकल लंबाई (परिप्रेक्ष्य शक्ति), सामान्यतः खाली छोड़ें, इसे केवल `zoom` के साथ मिलाकर समायोजित करें |
| `frame_center` | `Mobject \| Sequence[float] \| None` | `None` (फ़्रेम केंद्र) | फ़्रेम केंद्र को किसी वस्तु या निर्देशांक पर ले जाएँ; एक mobject या `[x, y, z]` **स्वीकार करता है** |
| `added_anims` | `Iterable[Animation]` | `[]` | केवल `move_camera`: कैमरा गति के **साथ-साथ** चलाए जाने वाले अन्य एनिमेशन |
| `**kwargs` | `Any` | — | केवल `move_camera`: `self.play` को अग्रेषित (जैसे `run_time=1.2`); `set_camera_orientation` में कोई एनिमेशन नहीं, इसलिए इसे पास करने से कुछ नहीं होता |

> **रिटर्न**: कुछ नहीं।

#### उदाहरण: `set_camera_orientation` / `move_camera` बदलना

`set_camera_orientation` एक ही कदम में पहुँच जाता है और `move_camera` सरककर जाता है; एक उदाहरण पाँच प्रवेश बिंदुओं से गुज़रता है — `phi`/`theta` → `gamma` → `zoom` → `frame_center` — और अंत में सब कुछ रीसेट कर देता है।

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, ORIGIN, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # शीर्ष कैप्शन टेक्स्ट को बिना एनिमेशन समय खर्च किए तुरंत बदल दें
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class OrientationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # move_camera अंदर से self.play कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        axes = ThreeDAxes()   # डिफ़ॉल्ट 3D अक्ष
        cube = Cube(side_length=1.5).set_color(BLUE)   # संदर्भ के लिए एक नीला घन
        cap = Text("", font_size=30, color=YELLOW)   # शीर्ष कैप्शन टेक्स्ट (सामग्री बाद में बदली जाएगी)
        self.add_fixed_in_frame_mobjects(cap)   # शीर्षक को स्क्रीन पर पिन करें
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के शीर्ष पर ले जाएँ
        self.add(axes, cube, cap)   # तीनों वस्तुओं को दृश्य में जोड़ें

        say(cap, "set_camera_orientation phi=30° theta=-60°")
        self.set_camera_orientation(phi=30 * DEGREES, theta=-60 * DEGREES)   # तुरंत नए दृश्य पर जाएँ, कोई एनिमेशन नहीं
        win.play(Wait(0.8))   # परिणाम देखने के लिए 0.8s रुकें

        say(cap, "move_camera phi=70° theta=-45°")
        self.move_camera(phi=70 * DEGREES, theta=-45 * DEGREES, run_time=1.2)   # नए phi/theta तक कक्षा को एनिमेट करें
        win.play(Wait(0.3))   # 0.3s रुकें

        say(cap, "move_camera gamma=25°")
        self.move_camera(gamma=25 * DEGREES, run_time=0.8)   # फ़्रेम को दृश्य अक्ष के चारों ओर 25° रोल करें
        win.play(Wait(0.3))   # 0.3s रुकें

        say(cap, "move_camera zoom=1.8")
        self.move_camera(zoom=1.8, run_time=0.8)   # 1.8x तक ज़ूम इन करें
        win.play(Wait(0.3))   # 0.3s रुकें

        say(cap, "move_camera frame_center=cube")
        self.move_camera(frame_center=cube, run_time=0.8)   # फ़्रेम केंद्र को घन पर ले जाएँ
        win.play(Wait(0.6))   # 0.6s रुकें

        say(cap, "set_camera_orientation reset all")
        self.set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES,   # एक ही कदम में phi/theta/gamma/zoom रीसेट करें
                                    gamma=0, zoom=1, frame_center=ORIGIN)
        win.play(Wait(0.5))   # 0.5s रुकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले `set_camera_orientation` से एक फ़्रेम में `phi=30°` के टॉप-डाउन दृश्य पर जाता है, फिर `move_camera` से `70°/-45°` तक सरकता है, और फिर वही `move_camera` बारी-बारी तीन "स्थानीय" पैरामीटर दिखाता है: `gamma` फ़्रेम को 25° रोल करता है, `zoom=1.8` ज़ूम इन करता है, और `frame_center=cube` फ़्रेम केंद्र को घन पर ले जाता है (पहले दो केंद्र नहीं हिलाते, यह वाला ज़ूम नहीं बदलता)।

अंत में एक `set_camera_orientation` `phi`/`theta`/`gamma`/`zoom`/`frame_center` सब एक साथ रीसेट करता है, और कैमरा पारंपरिक तिरछे पूर्ण दृश्य पर लौट आता है।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-camera.mp4" controls width="560"></video>

> नोट: `set_camera_orientation` में कोई एनिमेशन नहीं (एक फ़्रेम की छलांग); सहज संक्रमण के लिए `move_camera` का उपयोग करें। `move_camera` अंदर से `self.play` कॉल करता है, इसलिए RTM के अंतर्गत पहले `self.play = win.play` लिखना होगा, वरना कैमरा नहीं हिलेगा। सभी कोण रेडियन में हैं, इसलिए `25 * DEGREES` = 25° है।
>
> रीसेट करते समय `frame_center=ORIGIN` न भूलें — केवल `phi/theta` से, पहले हिलाया गया फ़्रेम केंद्र जहाँ था वहीं रह जाता है।
>
> साथ ही: `zoom` **कंस्ट्रक्टर पैरामीटर** हमेशा से काम करता रहा है, लेकिन रनटाइम `move_camera(zoom=…)` / `set_zoom` ने RTM में वास्तव में 2026-10-17 को ही असर दिखाया (उससे पहले `camera_state` `camera.zoom` पढ़ता था, जो `ThreeDCamera` की एक बार लिखी जाने वाली मृत विशेषता है, जबकि एनिमेशन `zoom_tracker` / `get_zoom` चलाता था), इसलिए इस क्लिप के `zoom=1.8` ज़ूम-इन का उस समय कोई प्रभाव नहीं था; यह प्रविष्टि सुधार के बाद की है।

### begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation

परिवेशीय घूर्णन किसी अक्ष के चारों ओर लगातार घूमता है (ऋणात्मक मान इसे उलट देता है), और घूर्णन केवल "प्लेबैक के दौरान" आगे बढ़ता है, इसलिए इसे `Wait` के साथ जोड़ने पर परिचित परिक्रमा संक्रमण मिलता है; 3D-भ्रम वाला घूर्णन गहराई का आभास देने के लिए वर्तमान दृश्य के चारों ओर हल्का-सा डगमगाता है।

```python
def begin_ambient_camera_rotation(self, rate: float = 0.02, about: str = "theta") -> None:
def stop_ambient_camera_rotation(self, about: str = "theta") -> None:
def begin_3dillusion_camera_rotation(self, rate: float = 1, origin_phi: float | None = None, origin_theta: float | None = None) -> None:
def stop_3dillusion_camera_rotation(self) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `rate` | `float` | `0.02` (भ्रम घूर्णन `1`) | प्रति सेकंड घूमे गए रेडियन / डगमगाहट की गति; कोई भी वास्तविक संख्या **स्वीकार करता है**, उदाहरण में `0.15`, `0.2` हैं; ऋणात्मक मान इसे उलट देता है |
| `about` | `str` | `"theta"` | किस अक्ष के चारों ओर घूमना है: `"theta"` (ऊर्ध्वाधर अक्ष के चारों ओर परिक्रमा), `"phi"` (पिच), `"gamma"` (रोल) में से एक |
| `origin_phi` | `float \| None` | `None` (वर्तमान मान लेता है) | वह ध्रुवीय कोण जिसके चारों ओर भ्रम डगमगाता है, सामान्यतः खाली छोड़ें |
| `origin_theta` | `float \| None` | `None` (वर्तमान मान लेता है) | वह अज़ीमुथ जिसके चारों ओर भ्रम डगमगाता है, सामान्यतः खाली छोड़ें |

> **रिटर्न**: कुछ नहीं (`stop_*` और `begin_*` का `about` जोड़े में मिलना चाहिए)।

#### उदाहरण: परिवेशीय घूर्णन / 3D भ्रम बदलना

परिवेशीय घूर्णन किसी अक्ष के चारों ओर लगातार घूमता है, और जब तक यह घूमता है फ़्रेम को "प्लेबैक में" होना चाहिए (RTM के अंतर्गत इसका अर्थ `win.play(Wait(...))` के दौरान); 3D भ्रम वर्तमान दृश्य के चारों ओर हल्का-सा डगमगाता है।

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # शीर्ष कैप्शन टेक्स्ट को बिना एनिमेशन समय खर्च किए तुरंत बदल दें
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class RotationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # दृश्य विधियाँ अंदर से self.play कॉल करती हैं, इसलिए पहले इसे विंडो से जोड़ें
        axes = ThreeDAxes()   # डिफ़ॉल्ट 3D अक्ष
        cube = Cube(side_length=1.5).set_color(BLUE)   # संदर्भ के लिए एक नीला घन
        cap = Text("", font_size=30, color=YELLOW)   # शीर्ष कैप्शन टेक्स्ट (सामग्री बाद में बदली जाएगी)
        self.add_fixed_in_frame_mobjects(cap)   # शीर्षक को स्क्रीन पर पिन करें
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के शीर्ष पर ले जाएँ
        self.add(axes, cube, cap)   # तीनों वस्तुओं को दृश्य में जोड़ें
        self.set_camera_orientation(phi=60 * DEGREES, theta=-90 * DEGREES)   # पहले एक तिरछा दृश्य सेट करें

        say(cap, "ambient rate=0.15 about=theta")
        self.begin_ambient_camera_rotation(rate=0.15, about="theta")   # ऊर्ध्वाधर अक्ष के चारों ओर लगातार परिक्रमा, 0.15 रेडियन प्रति सेकंड
        win.play(Wait(1.6))   # जब तक यह घूमता है प्रतीक्षा करते रहें, ताकि फ़्रेम घूमता रहे
        self.stop_ambient_camera_rotation()   # रोकें (about वही होना चाहिए जो begin को पास किया था)

        say(cap, "ambient rate=0.2 about=phi")
        self.begin_ambient_camera_rotation(rate=0.2, about="phi")   # ध्रुवीय-कोण दिशा के चारों ओर घूमने पर स्विच करें
        win.play(Wait(1.6))   # जब तक यह घूमता है प्रतीक्षा करते रहें
        self.stop_ambient_camera_rotation(about="phi")   # रोकें

        say(cap, "3dillusion rate=1")
        self.begin_3dillusion_camera_rotation(rate=1)   # गहराई का आभास देने के लिए वर्तमान दृश्य के चारों ओर हल्का-सा डगमगाएँ
        win.play(Wait(1.6))   # जब तक यह डगमगाता है प्रतीक्षा करते रहें
        self.stop_3dillusion_camera_rotation()   # रोकें
        win.play(Wait(0.3))   # 0.3s रुकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले कैमरा को एक तिरछे दृश्य पर सेट करता है, फिर तीन घूर्णन खंड शुरू करता है: पहला ऊर्ध्वाधर अक्ष (`about="theta"`) के चारों ओर 1.6 सेकंड लगातार परिक्रमा करता है और रुक जाता है; दूसरा `about="phi"` पर स्विच होकर पिच दिशा में और 1.6 सेकंड घूमता है, और `stop` को वही `about` वापस पास किया जाता है; तीसरा 3D-भ्रम वाला घूर्णन (`rate=1`) शुरू करता है, फ़्रेम गहराई का आभास देने के लिए वर्तमान दृश्य के चारों ओर हल्का-सा डगमगाता है, और अंत में रुककर समाप्त होता है।

पूरे समय शीर्षक दर्शक की ओर बना रहता है क्योंकि यह स्क्रीन पर पिन किया गया है।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-rotation.mp4" controls width="560"></video>

> नोट: `stop_*` का `about` वही होना चाहिए जो `begin_*` को पास किया गया हो (`theta` और `phi` अपना-अपना रोकते हैं; गलत पास करने पर यह नहीं रुकेगा)।
>
> घूर्णन केवल "प्लेबैक के दौरान" आगे बढ़ता है, जिसका RTM में अर्थ है कि यह `win.play(Wait(1.6))` जैसी प्रतीक्षाओं के दौरान घूमता है — ऐसे रूप पर न जाएँ जो प्लेबैक लूप में प्रवेश न करे। कंस्ट्रक्टर पैरामीटर `ambient_camera_rotation` का यह प्रभाव नहीं है (उदाहरण 1 देखें); घुमाने के लिए विधि कॉल करनी ही होगी।

### add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects

`add_fixed_in_frame_mobjects` किसी वस्तु को स्क्रीन पर "पिन" कर देता है (स्थिति और अभिविन्यास दोनों लॉक हो जाते हैं, इसलिए कैमरा कैसे भी घूमे यह नहीं हिलती — 3D दृश्य में शीर्षकों और सूत्रों के लिए अच्छा); `add_fixed_orientation_mobjects` केवल **अभिविन्यास** लॉक करता है (टेक्स्ट हमेशा कैमरे की ओर रहता है, पर उसकी स्थिति अब भी 3D आकाश में है और कैमरे के परिप्रेक्ष्य के साथ खिसकती है); `remove_*` संबंधित लॉक छोड़ देता है।

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, **kwargs: Any) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | पिन (या छोड़ने) के लिए वस्तुएँ; एक साथ कई पास की जा सकती हैं |
| `**kwargs` | `Any` | — | केवल `add_fixed_orientation_mobjects`: `use_static_center_func: bool`, `center_func: Callable`, जो अभिविन्यास लॉक के केंद्र-बिंदु एल्गोरिथ्म को नियंत्रित करते हैं, सामान्यतः खाली छोड़ें |

> **रिटर्न**: कुछ नहीं।

#### उदाहरण: `add_fixed_in_frame_mobjects` बदलना

एक ही दृश्य में दो वस्तुएँ: शीर्षक `fixed_in_frame` का उपयोग करता है (स्थिति और अभिविन्यास दोनों लॉक) और लेबल `fixed_orientation` का (केवल अभिविन्यास); एक बार परिक्रमा के बाद उन्हें छोड़ दिया जाता है और दोनों तुरंत साधारण 3D वस्तुओं में बदल जाती हैं।

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, GREEN, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # move_camera अंदर से self.play कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        axes = ThreeDAxes()   # डिफ़ॉल्ट 3D अक्ष
        cube = Cube(side_length=1.2).set_color(BLUE)   # संदर्भ के लिए एक नीला घन
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   # स्क्रीन पिनिंग दिखाने वाला शीर्षक
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   # अभिविन्यास लॉक दिखाने वाला लेबल
        tag.next_to(cube, UP)   # लेबल को 3D आकाश में घन के ऊपर रखें
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक: स्थिति और अभिविन्यास दोनों स्क्रीन से लॉक
        title.to_edge(UP)   # शीर्षक को फ़्रेम के शीर्ष पर ले जाएँ
        self.add_fixed_orientation_mobjects(tag)   # लेबल: केवल अभिविन्यास लॉक, स्थिति अब भी 3D आकाश में
        self.add(axes, cube, tag)   # अक्ष, घन और लेबल को दृश्य में जोड़ें (शीर्षक पहले से पिन है)
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   # एक तिरछा दृश्य सेट करें
        win.play(Wait(0.8))   # दोनों वस्तुओं की स्थिति देखने के लिए 0.8s रुकें

        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   # 90° परिक्रमा: शीर्षक नहीं हिलता, लेबल फ़्रेम में घन के साथ चलता है
        win.play(Wait(0.4))   # 0.4s रुकें

        self.remove_fixed_in_frame_mobjects(title)   # स्क्रीन पिन छोड़ें
        self.remove_fixed_orientation_mobjects(tag)   # अभिविन्यास लॉक छोड़ें
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   # एक बार और परिक्रमा: दोनों वस्तुएँ साधारण 3D वस्तुएँ बन जाती हैं और दृश्य के साथ झुकती हैं
        win.play(Wait(0.4))   # 0.4s रुकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले एक तिरछा दृश्य सेट करता है ताकि दोनों वस्तुओं की प्रारंभिक स्थिति दिखे — पीला शीर्षक स्क्रीन के शीर्ष पर चिपका हुआ, हरा लेबल 3D आकाश में घन के ऊपर लटका हुआ।

पहला `move_camera` 90° परिक्रमा करता है: शीर्षक नहीं हिलता (वह पिन है), जबकि लेबल फ़्रेम में घन के साथ स्थिति बदलता है (क्योंकि उसकी स्थिति अब भी 3D आकाश में है)। फिर दोनों लॉक छोड़ दिए जाते हैं, और दूसरी परिक्रमा पर दोनों साधारण 3D वस्तुएँ बनकर दृश्य के साथ झुकती हैं, साथ में पीछे की ओर मुड़ जाती हैं।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-fixed.mp4" controls width="560"></video>

> नोट: `add_fixed_in_frame_mobjects` वस्तु को **सीधे दृश्य में** जोड़ देता है, इसलिए दोबारा `self.add(...)` की आवश्यकता नहीं (इसीलिए उदाहरण में शीर्षक `self.add` के आर्ग्युमेंट में नहीं दिखता); `remove_*` केवल लॉक छोड़ता है, और वस्तु दृश्य में बनी रहती है।
>
> जिस टेक्स्ट को "हमेशा कैमरे की ओर रहना है पर फिर भी परिप्रेक्ष्य के साथ धकेला जाना है" (जैसे किसी वस्तु से चिपका लेबल) उसके लिए `fixed_orientation` का उपयोग करें; पूरी तरह स्थिर चीज़ (शीर्षक, कैप्शन) के लिए `fixed_in_frame`।

### class SpecialThreeDScene

एक उन्नत `ThreeDScene`: शेडिंग और एक्सपोनेंशियल प्रोजेक्शन डिफ़ॉल्ट रूप से चालू हैं, और यह 3D अक्षों के एक सेट और एक गोले के लिए अपने स्वयं के डिफ़ॉल्ट पैरामीटर लेकर आता है।

सहयोगी विधियाँ: `get_axes()` 3D अक्ष बनाता है, `get_sphere(**kwargs)` एक गोला बनाता है, `get_default_camera_position()` डिफ़ॉल्ट दृश्य dict लौटाता है, और `set_camera_to_default_position()` कैमरा को वापस डिफ़ॉल्ट तिरछे दृश्य पर सेट करता है।

> Upstream `manim` 0.21 में इस उपवर्ग में **तीन बग** हैं (यह निर्माण के दौरान `self.renderer` पढ़ता है, डिफ़ॉल्ट `three_d_axes_config` में हटाया गया `tick_frequency` है, और `get_axes` हटाए गए `axis.tick_marks` का उपयोग करता है); इसे जैसा है वैसा इनहेरिट करने पर कमांड-लाइन रेंडरिंग में भी क्रैश होता है।
>
> उदाहरण तीन वर्कअराउंड देता है; उन्हें कॉपी करें और रेंडरिंग काम करने लगती है।

```python
def __init__(self, cut_axes_at_radius: bool = True, camera_config: dict = {"should_apply_shading": True, "exponential_projection": True}, three_d_axes_config: dict = {...}, sphere_config: dict = {"radius": 2, "resolution": (24, 48)}, default_angled_camera_position: dict = {"phi": 70 * DEGREES, "theta": -110 * DEGREES}, low_quality_config: dict = {...}, **kwargs: Any) -> None:
def get_axes(self) -> ThreeDAxes:
def get_sphere(self, **kwargs: Any) -> Surface:
def get_default_camera_position(self) -> dict:
def set_camera_to_default_position(self) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `cut_axes_at_radius` | `bool` | `True` | अक्षों को गोले की त्रिज्या पर काट दें (अनंत तक फैलने के बजाय); अक्षों को गोले के पार जाने देने के लिए `False` **स्वीकार करता है** |
| `camera_config` | `dict` | `{"should_apply_shading": True, "exponential_projection": True}` | शेडिंग + एक्सपोनेंशियल प्रोजेक्शन; सामान्यतः इसे छेड़ें नहीं |
| `three_d_axes_config` | `dict` | स्रोत देखें | `get_axes()` के पैरामीटर; upstream डिफ़ॉल्ट में अब अमान्य `tick_frequency` है, इसलिए उदाहरण अपना `AXIS_CFG` लगा देता है |
| `sphere_config` | `dict` | `{"radius": 2, "resolution": (24, 48)}` | `get_sphere()` के डिफ़ॉल्ट पैरामीटर, जिन्हें `get_sphere(**kwargs)` मौके पर ही ओवरराइड कर सकता है |
| `default_angled_camera_position` | `dict` | `{"phi": 70*DEGREES, "theta": -110*DEGREES}` | उपवर्ग का अपना डिफ़ॉल्ट तिरछा दृश्य (ध्यान दें यह `-110°` है, `ThreeDScene` द्वारा संग्रहीत `-135°` नहीं) |
| `low_quality_config` | `dict` | स्रोत देखें | **इससे परेशान होने लायक नहीं**: RTM हमेशा 1080p60 है, इसलिए यह लो-क्वालिटी ओवरराइड कभी सक्रिय नहीं होता |
| `**kwargs` | `Any` | — | `ThreeDScene.__init__` को अग्रेषित |

> **रिटर्न**: कुछ नहीं (एक इंस्टेंस बनाता है)।

#### उदाहरण: `SpecialThreeDScene` बदलना

`SpecialThreeDScene` कटे हुए अक्ष, एक पारभासी गोला और अपना डिफ़ॉल्ट दृश्य लेकर आता है; तीनों वर्कअराउंड तीनों upstream बगों के अनुरूप हैं और टिप्पणियों में लिखे गए हैं।

```python
from types import SimpleNamespace

from real_time_manim import SpecialThreeDScene, ThreeDAxes, VGroup, Line, \
    VectorizedPoint, Text, config, BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

# upstream manim 0.21 बग 2: डिफ़ॉल्ट three_d_axes_config में tick_frequency
# 0.21 के NumberLine में अब मौजूद नहीं है, इसलिए इसे जैसा है पास करने पर TypeError आता है; वह प्रविष्टि हटा दें
AXIS_CFG = {
    "num_axis_pieces": 1,
    "axis_config": {
        "unit_size": 2,
        "numbers_with_elongated_ticks": [0, 1, 2],
        "stroke_width": 2,
    },
}


class SpecialDemo(SpecialThreeDScene):
    def __init__(self, **kwargs):
        # upstream manim 0.21 बग 1: SpecialThreeDScene self.renderer पढ़ता है
        # super().__init__() से पहले, इसलिए एक स्टैंड-इन डालें जो केवल camera_config रखता हो
        self.renderer = SimpleNamespace(
            camera_config={"pixel_width": config.pixel_width})
        super().__init__(three_d_axes_config=AXIS_CFG, **kwargs)   # tick_frequency वाला डिफ़ॉल्ट अक्ष कॉन्फ़िग बदल दें

    def get_axes(self):
        # upstream manim 0.21 बग 3: NumberLine में अब tick_marks विशेषता नहीं है,
        # इसलिए इसके बजाय get_tick_marks() का उपयोग करें; बाकी manim स्रोत से शब्दशः है
        axes = ThreeDAxes(**self.three_d_axes_config)
        for axis in axes:
            if self.cut_axes_at_radius:
                p0 = axis.get_start()
                p1 = axis.number_to_point(-1)
                p2 = axis.number_to_point(1)
                p3 = axis.get_end()
                new_pieces = VGroup(Line(p0, p1), Line(p1, p2), Line(p2, p3))
                for piece in new_pieces:
                    piece.shade_in_3d = True
                new_pieces.match_style(axis.pieces)
                axis.pieces.submobjects = new_pieces.submobjects
            for tick in axis.get_tick_marks():
                tick.add(VectorizedPoint(1.5 * tick.get_center()))
        return axes

    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # move_camera अंदर से self.play कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        axes = self.get_axes()   # three_d_axes_config से बनाए गए; अक्ष गोले की त्रिज्या पर काटे गए हैं
        sphere = self.get_sphere(color=BLUE, fill_opacity=0.55)   # sphere_config डिफ़ॉल्ट radius=2, resolution=(24, 48)
        cap = Text("SpecialThreeDScene", font_size=32, color=YELLOW)   # शीर्ष शीर्षक
        self.add_fixed_in_frame_mobjects(cap)   # शीर्षक को स्क्रीन पर पिन करें
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के शीर्ष पर ले जाएँ
        self.add(axes, sphere, cap)   # अक्ष, गोला और शीर्षक को दृश्य में जोड़ें
        self.set_camera_to_default_position()   # वापस default_angled_camera_position पर (phi=70° theta=-110°)
        print("default view:", self.get_default_camera_position())   # डिफ़ॉल्ट दृश्य कंसोल पर प्रिंट करें
        win.play(Wait(0.8))   # डिफ़ॉल्ट तिरछा दृश्य देखने के लिए 0.8s रुकें
        self.move_camera(phi=50 * DEGREES, theta=-150 * DEGREES, run_time=1.4)   # गहराई का आभास दिखाने के लिए परिक्रमा करें
        win.play(Wait(0.4))   # 0.4s रुकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले तीन वर्कअराउंड (एक `renderer` स्टैंड-इन, `tick_frequency` हटाना, `get_axes` ओवरराइड करना) से upstream बगों को पाटता है, फिर कॉन्फ़िग से "गोले की त्रिज्या पर कटे" अक्ष और पारभासी गोला बनाता है, और शीर्षक पिन करता है।

`set_camera_to_default_position()` इस उपवर्ग के अपने डिफ़ॉल्ट तिरछे दृश्य पर लौट आता है (कंसोल `get_default_camera_position()` की सामग्री भी प्रिंट करता है), और 0.8 सेकंड के विराम के बाद `move_camera` गहराई का आभास दिखाने के लिए एक बार परिक्रमा करता है।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-special.mp4" controls width="560"></video>

> नोट: तीनों वर्कअराउंड आवश्यक हैं (`self.renderer` स्टैंड-इन, `tick_frequency` हटाना, `get_tick_marks()`); इनमें से कोई एक भी छूटा तो क्रैश होगा, इसलिए इन्हें कॉपी कर लें — ये RTM-विशिष्ट पैच नहीं हैं, सादी कमांड-लाइन रेंडरिंग को भी इनकी ज़रूरत होती है।
>
> `SpecialThreeDScene` का डिफ़ॉल्ट दृश्य `phi=70° theta=-110°` है, जो `ThreeDScene` के कंस्ट्रक्टर में संग्रहीत `-135°` के समान नहीं है, इसलिए इन्हें न मिलाएँ।
>
> `low_quality_config` `-ql` लो-क्वालिटी रेंडरिंग के लिए है; RTM हमेशा 1080p60 है, इसलिए यह कभी नहीं पहुँचा जाता।

---

इन्हें भी देखें: [ThreeDCamera](../कैमरे/03-ThreeDCamera-3D-कैमरा.md), [MovingCameraScene](01-MovingCameraScene-कैमरा-पैन-और-ज़ूम.md), [Scene Basics](../दृश्य/01-दृश्य-की-मूल-बातें.md)
