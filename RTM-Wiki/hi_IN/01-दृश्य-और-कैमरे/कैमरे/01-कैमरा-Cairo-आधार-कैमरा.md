# कैमरा (Cairo आधार कैमरा)

यह आधार कैमरा है जो हर दृश्य के पीछे चुपचाप काम करता है: RTM इसे विंडो से आपके लिए बनाता है, और आप इसे लगभग कभी हाथ से नहीं बनाएँगे। रोज़मर्रा के उपयोग में केवल तीन चीज़ें ही वास्तव में उपयोगी हैं: बैकग्राउंड रंग, `is_in_frame` परीक्षण, और `use_z_index` आरेखण क्रम।

शेष कंस्ट्रक्टर पैरामीटर, और API का "पिक्सेल पढ़ें / फ़्रेम हाथ से कैप्चर करें" वाला आधा हिस्सा, Cairo पिक्सेल पाइपलाइन के अंतर्गत आते हैं — RTM Vulkan से रेंडर करता है और उनके लिए इसका कोई वायरिंग नहीं है (नीचे चिह्नित)।

## पैरामीटर

### class Camera (कंस्ट्रक्टर पैरामीटर)

```python
def __init__(self, background_image: str | None = None, frame_center: Point3D = ORIGIN, image_mode: str = "RGBA", n_channels: int = 4, pixel_array_dtype: str = "uint8", cairo_line_width_multiple: float = 0.01, use_z_index: bool = True, background: PixelArray | None = None, pixel_height: int | None = None, pixel_width: int | None = None, frame_height: float | None = None, frame_width: float | None = None, frame_rate: float | None = None, background_color: ParsableManimColor | None = None, background_opacity: float | None = None, **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `background_image` | `str \| None` | `None` | बैकग्राउंड छवि का पथ; **वायर नहीं है**: बैकग्राउंड छवियाँ Cairo पिक्सेल कंपोज़िटिंग का हिस्सा हैं, जिन्हें RTM का वेक्टर रेंडरिंग नहीं पहचानता |
| `frame_center` | `Point3D` | `ORIGIN` | चित्र का केंद्र; **बदलना अनुशंसित नहीं**: CE इससे चित्र को खिसकाता है, जबकि RTM का चित्र केंद्र में स्थिर रहता है (यह केवल `is_in_frame` परीक्षण में प्रयुक्त केंद्र को बदलता है), इसलिए दोनों इंजन भिन्न हैं |
| `image_mode` | `str` | `"RGBA"` | पिक्सेल मोड; **वायर नहीं है** (केवल पिक्सेल-ऐरे; RTM में कोई `pixel_array` नहीं है) |
| `n_channels` | `int` | `4` | पिक्सेल चैनलों की संख्या; **वायर नहीं है**, ऊपर के अनुसार |
| `pixel_array_dtype` | `str` | `"uint8"` | पिक्सेल-ऐरे dtype; **वायर नहीं है**, ऊपर के अनुसार |
| `cairo_line_width_multiple` | `float` | `0.01` | Cairo लाइन-चौड़ाई गुणक; **वायर नहीं है**: RTM स्ट्रोक स्वयं रास्टराइज़ करता है और यह गुणक उपयोग नहीं करता |
| `use_z_index` | `bool` | `True` | क्या `z_index` के अनुसार क्रमबद्ध करके आरेखित करना है; `True`/`False` **स्वीकार करता है**, दोनों इंजनों में प्रभावी (रनटाइम पर विशेषता बदलना भी काम करता है, उदाहरण 3 देखें) |
| `background` | `PixelArray \| None` | `None` | प्रारंभिक बैकग्राउंड पिक्सेल ऐरे; **वायर नहीं है**, केवल पिक्सेल-ऐरे |
| `pixel_height` | `int \| None` | `None` → `config` से लेता है | Cairo कैमरा जिस पिक्सेल ऊँचाई को दर्ज करता है; **RTM का आउटपुट तय नहीं करती**: आउटपुट ऊँचाई `MLWindow(w, h)` / रिकॉर्डर के `width=`/`height=` (डिफ़ॉल्ट 1080) से आती है, इसलिए इसे बदलने से चित्र नहीं बदलता |
| `pixel_width` | `int \| None` | `None` → `config` से लेता है | Cairo कैमरा द्वारा दर्ज पिक्सेल चौड़ाई; इसी तरह आउटपुट चौड़ाई `MLWindow(w, h)` (डिफ़ॉल्ट 1920) से आती है |
| `frame_height` | `float \| None` | `None` → `config` से लेता है | तार्किक फ़्रेम ऊँचाई (डिफ़ॉल्ट 8.0); **बदलना अनुशंसित नहीं**: निर्देशांक `config` फ़्रेम का पालन करते हैं, और कंस्ट्रक्टर पैरामीटर वैसे भी कैमरे तक नहीं पहुँचते |
| `frame_width` | `float \| None` | `None` → `config` से लेता है | तार्किक फ़्रेम चौड़ाई (डिफ़ॉल्ट 14.222, `MLWindow` के पिक्सेल पक्षानुपात से अपडेट होती है); ऊपर के अनुसार |
| `frame_rate` | `float \| None` | `None` → `config` से लेता है | Cairo कैमरा द्वारा दर्ज फ़्रेम दर; **RTM का आउटपुट तय नहीं करती**: फ़्रेम दर `MLWindow(..., fps=)` / रिकॉर्डर के `fps=` (डिफ़ॉल्ट 60) से आती है |
| `background_color` | `ParsableManimColor \| None` | `None` → `config.background_color` | बैकग्राउंड रंग; कोई भी रंग स्वीकार्य है, लेकिन कंस्ट्रक्टर पैरामीटर काम नहीं कर पाता (नीचे देखें), इसलिए प्रॉपर्टी अधिक सीधी है (उदाहरण 1) |
| `background_opacity` | `float \| None` | `None` → `config.background_opacity` | बैकग्राउंड अपारदर्शिता 0–1; पढ़ा और लिखा जा सकता है, पर आउटपुट नहीं बदलता (उदाहरण 1) |
| `**kwargs` | `Any` | — | अतिरिक्त कीवर्ड पैरामीटर (सिग्नेचर में सूचीबद्ध) |

**लौटाता है**: कुछ नहीं (एक इंस्टेंस बनाता है)। जो भी पैरामीटर `None` है, वह स्वतः `config` से उसी नाम का मान ले लेता है।

इस खंड में वीडियो क्यों नहीं है: `Scene` केवल **क्लास** `camera_class` संग्रहीत करता है, और रेंडरर कैमरा को बिना-आर्ग्युमेंट के `camera_class()` कॉल से बनाता है — कंस्ट्रक्टर पैरामीटर बस काम नहीं कर पाते (उन्हें पास करने के लिए आपको `functools.partial(Camera, ...)` या डिफ़ॉल्ट को ओवरराइड करने वाली सबक्लास उपयोग करनी होगी)।

और इनमें से कोई भी पैरामीटर प्रयास के योग्य नहीं है:

- पिक्सेल-पाइपलाइन पैरामीटर, जिन्हें RTM बिल्कुल उपयोग नहीं करता;
- बैकग्राउंड से संबंधित दो — सीधे प्रॉपर्टी बदलें (उदाहरण 1);
- `use_z_index` — रनटाइम पर विशेषता बदलना भी उतना ही अच्छा काम करता है (उदाहरण 3)।

### Camera.background_color / Camera.background_opacity (प्रॉपर्टी)

```python
def background_color(self) -> ManimColor:
def background_color(self, color: ManimColor) -> None:
def background_opacity(self) -> float:
def background_opacity(self, alpha: float) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `color` | `ManimColor` | — | असाइन करने पर बैकग्राउंड तुरंत पुनर्निर्मित होता है; कोई भी रंग स्ट्रिंग या स्थिरांक **स्वीकार करता है** (`"#1E3A5F"`, `BLUE`, …) |
| `alpha` | `float` | — | 0–1; **पढ़ा और लिखा जा सकता है, पर आउटपुट चित्र नहीं बदलता** — वीडियो केवल RGB संग्रहीत करता है, कोई अल्फा चैनल नहीं |

**लौटाता है**: getter `ManimColor` / `float` लौटाता है; setter कुछ नहीं लौटाता, और असाइनमेंट तुरंत प्रभावी होता है (अगले फ़्रेम के एनीमेशन की प्रतीक्षा करने की आवश्यकता नहीं)।

#### उदाहरण: background_color / background_opacity

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        sq = Square(color=BLUE).set_fill(BLUE, 0.8)   #a blue square as a reference
        cap = Text("default background", font_size=32, color=YELLOW).to_edge(UP)   #caption at the top
        self.add(sq, cap)   #add the square and the caption to the scene
        win.play(FadeIn(sq), run_time=1.0)   #the square fades in: at this point still the default black background
        win.play(Wait(0.9))   #hold 0.9s
        self.camera.background_color = "#1E3A5F"   #change the background color: the assignment takes effect immediately
        cap.become(Text("background_color = '#1E3A5F'", font_size=32, color=YELLOW).to_edge(UP))   #swap the caption text for the background color
        win.play(Wait(1.5))   #hold 1.5s to see the navy background
        self.camera.background_opacity = 0.6   #change the background opacity: readable and writable
        info = Text("background_opacity = 0.6 (video unchanged)", font_size=26, color=WHITE).next_to(cap, DOWN)   #read the opacity back: the output is an opaque MP4
        self.add(info)   #add the reading to the scene
        win.play(Wait(1.6))   #hold 1.6s: the picture does not fade
        win.close()   #close the RTM window
```

यह कोड क्या करता है: यह पहले एक नीला वर्ग दिखाता है; इस समय बैकग्राउंड अभी भी manim का डिफ़ॉल्ट काला है।

फिर एक पंक्ति `self.camera.background_color = "#1E3A5F"` बैकग्राउंड को गहरे नीले में बदल देती है — कोई एनीमेशन चलाने की आवश्यकता नहीं; असाइनमेंट होते ही चित्र बदल जाता है, और आप वीडियो में स्पष्ट रूप से बैकग्राउंड का रंग बदलते देख सकते हैं।

फिर यह `background_opacity = 0.6` लिखता है और स्क्रीन पर वर्तमान मान प्रिंट करता है: मान पढ़ा और लिखा जा सकता है, लेकिन आउटपुट एक अपारदर्शी MP4 है (केवल RGB), इसलिए दूसरे भाग में चित्र हिलता नहीं।

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-background.mp4" controls width="560"></video>

> नोट:
>
> - बैकग्राउंड रंग किसी भी समय बदला जा सकता है और तुरंत प्रभावी होता है, इसलिए "रंग-अदला-बदली संक्रमण" के लिए किसी अतिरिक्त एनीमेशन की आवश्यकता नहीं।
> - `background_opacity` केवल कैमरे पर दर्ज एक संख्या है और वीडियो निर्यात करते समय छोड़ दी जाती है — पारदर्शी प्रभाव के लिए mobject पर ही `fill_opacity` सेट करें, और बैकग्राउंड के फीके पड़ने की अपेक्षा न रखें।
> - `MLWindow(w, h)` ठीक उतने ही आकार में रेंडर करता है जितना माँगा गया हो; वैध पर अपरीक्षित संयोजन एक पंक्ति का संकेत प्रिंट करता है, सीमा से बाहर के आकार पर `OutputFormatError` उठता है।

### Camera.is_in_frame(mobject)

```python
def is_in_frame(self, mobject: Mobject) -> bool:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | परीक्षण की जाने वाली वस्तु; कोई भी mobject **स्वीकार करता है** (इसके चिल्ड्रन अलग से नहीं गिने जाते) |

**लौटाता है**: `bool`। व्यूफ़ाइंडर सीमाओं के विरुद्ध एक विशुद्ध गणितीय परीक्षण: यदि पूरी वस्तु स्क्रीन से बाहर है तो `False` लौटाता है, और **थोड़ा-सा दिखना भी `True` माना जाता है** (RTM में व्यूफ़ाइंडर वर्तमान फ़्रेम का पालन करता है: डिफ़ॉल्ट 1920×1080, 14.222×8 के बराबर है, `config.frame_width` `MLWindow(w, h)` के पक्षानुपात के साथ बदलती है, केंद्र `ORIGIN` है; `MovingCamera` के अंतर्गत इसे इसके `frame` से परिकलित किया जाता है)।

#### उदाहरण: is_in_frame

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IsInFrameDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        near = Square(color=BLUE).set_fill(BLUE, 0.8)   #the square in the middle of the screen: inside the viewfinder
        far = Circle(radius=0.8, color=RED).shift(RIGHT * 10)   #the distant circle: outside the viewfinder
        cap = Text("camera.is_in_frame(mobject) -> bool", font_size=30, color=YELLOW).to_edge(UP)   #caption at the top
        info = Text("square=%s  circle=%s" % (self.camera.is_in_frame(near), self.camera.is_in_frame(far)),
                    font_size=28, color=WHITE).next_to(cap, DOWN)   #first set of readings: square True, circle False
        self.add(near, far, cap, info)   #add the four objects to the scene
        win.play(FadeIn(near), run_time=1.0)   #the square fades in
        win.play(Wait(1.0))   #hold 1.0s
        win.play(near.animate.shift(RIGHT * 8.5), run_time=1.5)   #push the square out of the viewfinder
        info.become(Text("after move: square=%s" % self.camera.is_in_frame(near),
                    font_size=28, color=WHITE).next_to(cap, DOWN))   #second set of readings: the square becomes False
        win.play(Wait(1.6))   #hold 1.6s and wrap up
        win.close()   #close the RTM window
```

यह कोड क्या करता है: यह स्क्रीन के मध्य में एक वर्ग और दाईं ओर बहुत दूर एक वृत्त (अभी तक यह पूरी तरह अदृश्य है) रखता है, और पहले `is_in_frame` के परिणामों का एक सेट स्क्रीन पर पढ़ता है — वर्ग `True`, वृत्त `False`; फिर यह वर्ग को चित्र से बाहर खिसकाता है और एनीमेशन के बाद दोबारा परीक्षण करता है, और पठन `False` में बदल जाता है।

पूरा परीक्षण विशुद्ध ज्यामितीय गणना है जो रेंडरिंग को छूता नहीं, इसलिए किसी भी क्षण इसे कॉल करने पर तुरंत लौटता है; इसका उपयोग अक्सर "जब कोई वस्तु फ़्रेम से बाहर जाए तो शॉट बदलें" जैसे तर्क के लिए किया जाता है।

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-is_in_frame.mp4" controls width="560"></video>

> नोट:
>
> - मानदंड यह है कि "क्या यह व्यूफ़ाइंडर को प्रतिच्छेद करता है", और आधा स्क्रीन से बाहर वाली वस्तु भी `True` लौटाती है; `RIGHT * 10` पर रखा और दृश्य में जोड़ा गया वृत्त पूरी तरह अदृश्य है, जो ठीक `False` का प्रभाव है — आपको अनुमान लगाने की आवश्यकता नहीं कि कोई चीज़ स्क्रीन पर है या नहीं, बस उससे पूछें।
> - साधारण `Camera` का व्यूफ़ाइंडर वर्तमान फ़्रेम का पालन करता है (डिफ़ॉल्ट 14.222×8, `MLWindow` के पक्षानुपात के साथ अपडेट होता है); `frame_center` परीक्षण केंद्र को भी खिसकाता है (पर चित्र नहीं हिलता, ऊपर तालिका देखें), इसलिए यदि अनिश्चित हों तो `frame_center` को अकेला छोड़ दें।

### Camera.use_z_index

**यह क्या करता है**: क्या `z_index` के अनुसार क्रमबद्ध करके आरेखित करना है। विशेषता पढ़ने और लिखने योग्य है (`True`/`False`), और इसे बदलना अगले फ़्रेम पर प्रभावी होता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `use_z_index` | `bool` | `True` | `True` (जिसमें `z_index` के अनुसार क्रमबद्ध, बड़ा `z_index` ऊपर आरेखित) / `False` (add क्रम में आरेखित, बाद में जोड़े गए ऊपर) **स्वीकार करता है** |

**लौटाता है**: कुछ नहीं (एक साधारण विशेषता असाइनमेंट)।

#### उदाहरण: use_z_index

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UseZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        a = Square(color=BLUE).set_fill(BLUE, 0.9).shift(LEFT * 0.4)   #the blue square: added to the scene first
        a.z_index = 1   #high z-order: drawn on top when use_z_index=True
        b = Square(color=RED).set_fill(RED, 0.9).shift(RIGHT * 0.4)   #the red square: added to the scene later
        b.z_index = 0   #low z-order: drawn on top only when drawing purely in add order
        cap = Text("use_z_index=True", font_size=32, color=YELLOW).to_edge(UP)   #caption at the top
        self.add(a, b, cap)   #add a then b to the scene
        win.play(Wait(1.7))   #hold 1.7s: blue on top (drawn sorted by z_index)
        self.camera.use_z_index = False   #turn z-order off: switch to drawing in add order
        cap.become(Text("use_z_index=False", font_size=32, color=YELLOW).to_edge(UP))   #swap the caption text accordingly
        win.play(Wait(1.7))   #hold 1.7s: red on top (later additions drawn on top)
        win.close()   #close the RTM window
```

यह कोड क्या करता है: एक ऑफ़सेट के साथ ढेर किए गए दो अर्धपारदर्शी वर्ग; नीला पहले जोड़ा गया है पर उसका `z_index=1` है, लाल बाद में जोड़ा गया है पर उसका `z_index=0` है।

पहले भाग में `use_z_index=True` (डिफ़ॉल्ट) है, आरेखण `z_index` के अनुसार क्रमबद्ध है और ओवरलैप में नीला लाल के ऊपर है; बीच में एक पंक्ति `self.camera.use_z_index = False` z-क्रम बंद कर देती है और तुरंत add क्रम में आरेखण पर स्विच कर देती है, जिससे ओवरलैप लाल के ऊपर नीला हो जाता है।

वही वस्तु-युग्म, वही स्थिति; बस इस एक बूलियन को बदलने से पूरा स्टैकिंग उलट जाता है।

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-use_z_index.mp4" controls width="560"></video>

> नोट: यह एक रनटाइम विशेषता है और कैमरा पुनर्निर्मित करने की आवश्यकता नहीं — कंस्ट्रक्टर पैरामीटर `Camera` में नहीं पहुँच सकते (इस पृष्ठ के शीर्ष देखें), इसलिए बस `self.camera.use_z_index = False` लिखें।
>
> साथ ही, जब दो वस्तुओं का `z_index` समान होता है तो दोनों मोड बिल्कुल एक जैसे दिखते हैं (दोनों add क्रम का पालन करते हैं), इसलिए अंतर देखने के लिए आपको उदाहरण की तरह वस्तुओं को भिन्न `z_index` मान देने ही होंगे।

### पिक्सेल पठन और मैन्युअल कैप्चर (capture_mobjects / capture_mobject / get_image / set_background_from_func)

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
def capture_mobject(self, mobject: Mobject, **kwargs: Any) -> None:
def get_image(self, pixel_array: PixelArray | list | tuple | None = None) -> Image.Image:
def set_background_from_func(self, coords_to_colors_func: Callable[[np.ndarray], np.ndarray]) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | `capture_mobjects`: कैप्चर की जाने वाली वस्तुएँ |
| `mobject` | `Mobject` | — | `capture_mobject`: कैप्चर की जाने वाली वस्तु |
| `**kwargs` | `Any` | — | `get_mobjects_to_display` को अग्रेषित, जैसे `excluded_mobjects=[...]` |
| `pixel_array` | `PixelArray \| list \| tuple \| None` | `None` | `get_image`: जब `None`, तो वर्तमान फ़्रेम लेता है |
| `coords_to_colors_func` | `Callable[[np.ndarray], np.ndarray]` | — | `set_background_from_func`: एक (x,y) निर्देशांक युग्म लेता है और 4-तत्व RGBA float ऐरे आउटपुट करता है |

**लौटाता है**: `capture_mobjects` / `capture_mobject` / `set_background_from_func` कुछ नहीं लौटाते; `get_image` एक `PIL.Image.Image` लौटाता है।

**कोई वीडियो नहीं**: ये चारों Cairo पिक्सेल-ऐरे पाइपलाइन के API हैं — वे चित्र को `camera.pixel_array` में आरेखित करते हैं और वापस पढ़ते हैं। RTM Vulkan वेक्टर रेंडरिंग का उपयोग करता है और आरेखण के बाद सीधे विंडो/एनकोडर पर जाता है, इसलिए पढ़ने योग्य पिक्सेल ऐरे बिल्कुल नहीं है, और ये कॉल वर्तमान फ़्रेम की छवि नहीं प्राप्त कर सकतीं।

"एक फ़्रेम पकड़ने" के लिए, `fast_record_scene` से एक क्लिप बनाएँ और फिर ffmpeg से एक फ़्रेम निकालें।

**एक और भेद**: **कैमरे** का `background_image` (एक कंस्ट्रक्टर पैरामीटर) RTM के अंतर्गत वायर नहीं है (इस पृष्ठ के शीर्ष पर पैरामीटर तालिका देखें); यहाँ जिसका अर्थ है वह **एक mobject** के लिए `Mobject.color_using_background_image` है — RTM केवल उस छवि का औसत रंग वस्तु के स्ट्रोक रंग के रूप में लेता है (`real_time_manim/background_color.py:1-40`), जिसका "फ़्रेम पकड़कर बैकग्राउंड बनाने" से कोई संबंध नहीं है और यह फ़्रेम-पकड़ने की विधि भी नहीं है।

---

इन्हें भी देखें: [MovingCamera](02-MovingCamera-चलायमान-कैमरा.md), [ThreeDCamera](03-ThreeDCamera-3D-कैमरा.md), [MovingCameraScene](../विशेष-दृश्य/01-MovingCameraScene-कैमरा-पैन-और-ज़ूम.md), [Scene मूल बातें](../दृश्य/01-दृश्य-की-मूल-बातें.md)
