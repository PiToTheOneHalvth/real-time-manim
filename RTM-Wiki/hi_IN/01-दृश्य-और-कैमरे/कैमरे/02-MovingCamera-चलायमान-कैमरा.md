# MovingCamera (चलायमान कैमरा)

एक कैमरा जो व्यूफ़ाइंडर `frame` का अनुसरण करता है: `frame` जहाँ भी हो और कितना भी बड़ा हो, चित्र अंतरिक्ष का वही टुकड़ा दिखाता है। यह पेज कैमरा के **अपने** कंस्ट्रक्टर पैरामीटर, विशेषताओं और `auto_zoom` को कवर करता है; पैन/ज़ूम/टिल्ट के लिए व्यूफ़ाइंडर को एनिमेट करना (`frame.animate`, `Restore`) [MovingCameraScene](../विशेष-दृश्य/01-MovingCameraScene-कैमरा-पैन-और-ज़ूम.md) पेज पर कवर किया गया है।

## पैरामीटर

### class MovingCamera (कंस्ट्रक्टर पैरामीटर)

```python
def __init__(self, frame: Mobject | None = None, fixed_dimension: int = 0, default_frame_stroke_color: ManimColor = WHITE, default_frame_stroke_width: int = 0, **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `frame` | `Mobject \| None` | `None` → `ScreenRectangle(height=config.frame_height)` | व्यूफ़ाइंडर mobject; **पास न करें**: भले ही आप करें, `Camera.__init__` इसे डिफ़ॉल्ट पर रीसेट कर देता है — निर्माण के अंत में यह बारी-बारी से `frame_height`/`frame_width`/`frame_center` लिखता है, जिससे कस्टम व्यूफ़ाइंडर वापस 8.0×14.222 पर खिंच जाता है और मूल बिंदु पर लौट आता है; मापा गया है कि इसे पास करना न पास करने के बराबर है (दोनों इंजनों में बाइट-समान चित्र) |
| `fixed_dimension` | `int` | `0` | फ़्रेम समायोजित करते समय कौन-सी भुजा स्थिर रहेगी (0 = चौड़ाई से ऊँचाई निकालें); **पास न करें**: 0.21 में यह संग्रहीत होता है पर उपयोग नहीं होता (इसे पढ़ने वाला कोड कमेंट आउट है), इसलिए आप जो भी पास करें, चित्र नहीं बदलता |
| `default_frame_stroke_color` | `ManimColor` | `WHITE` | व्यूफ़ाइंडर स्ट्रोक रंग; व्यूफ़ाइंडर के अपने स्ट्रोक को प्रभावित करता है: डिफ़ॉल्ट रूप से फ़्रेम दृश्य में नहीं होता और न ही खींचा जाता है; जब आप स्पष्ट रूप से `self.add(self.camera.frame)` करते हैं और स्ट्रोक दृश्यमान होता है, तो **RTM अब इसे भी खींचता है** |
| `default_frame_stroke_width` | `int` | `0` | व्यूफ़ाइंडर स्ट्रोक चौड़ाई; ऊपर जैसा (डिफ़ॉल्ट `0` = कोई पिक्सेल आउटपुट नहीं, मौजूदा रेंडर में शून्य बदलाव) |
| `**kwargs` | `Any` | — | `Camera.__init__` को अग्रेषित (जैसे `background_color`, देखें [Camera](01-कैमरा-Cairo-आधार-कैमरा.md)) |

**रिटर्न**: कुछ नहीं (एक इंस्टेंस बनाता है)। सामान्य विशेषताएँ (सभी पठनीय/लेखनीय, अगला खंड देखें): `frame_height`, `frame_width`, `frame_center`; `frame` स्वयं व्यूफ़ाइंडर mobject है (इसे बदलकर पैन/ज़ूम/टिल्ट करें, MovingCameraScene पेज देखें)।

इस खंड में वीडियो क्यों नहीं है: `frame` को `Camera.__init__` द्वारा डिफ़ॉल्ट पर वापस खींच लिया जाता है और `fixed_dimension` संग्रहीत होता है पर उपयोग नहीं होता (दोनों इंजनों में एक जैसा); दोनों स्ट्रोक पैरामीटर केवल तब व्यूफ़ाइंडर खींचते हैं जब आप स्पष्ट रूप से `self.camera.frame` को दृश्य में `add` करते हैं, और डिफ़ॉल्ट स्ट्रोक चौड़ाई 0 और फ़िल 0 वाला फ़्रेम किसी भी इंजन में कोई पिक्सेल आउटपुट नहीं देता, इसलिए डिफ़ॉल्ट मानों के साथ सेगमेंट रेंडर करने पर कोई अंतर नहीं दिखता।

वैसे, `Scene` का `camera_class` केवल एक **क्लास** लेता है, और रेंडरर कैमरा को बिना तर्क वाली `camera_class()` कॉल से बनाता है। कंस्ट्रक्टर पैरामीटर वास्तव में पास करने के लिए आपको `functools.partial(MovingCamera, ...)` या डिफ़ॉल्ट ओवरराइड करने वाला सबक्लास उपयोग करना होगा — इन पैरामीटर के लिए इतनी मेहनत के लायक नहीं है।

### MovingCamera.frame_height / frame_width / frame_center (प्रॉपर्टीज़)

```python
def frame_height(self) -> float:
def frame_height(self, frame_height: float) -> None:
def frame_width(self) -> float:
def frame_width(self, frame_width: float) -> None:
def frame_center(self) -> Point3D:
def frame_center(self, frame_center: Point3DLike | Mobject) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | वर्तमान चित्र की ऊँचाई (manim इकाइयाँ); **स्वीकार करता है** कोई भी धनात्मक संख्या; इसे **के साथ** 16:9 जोड़ी में `frame_width` असाइन करना ही आनुपातिक ज़ूम देता है |
| `frame_width` | `float` | `14.222` | वर्तमान चित्र की चौड़ाई; **स्वीकार करता है** कोई भी धनात्मक संख्या; इसे / `frame_height` को अकेले बदलने से चित्र विकृत हो जाता है (नोट देखें) |
| `frame_center` | `Point3DLike` or `Mobject` | `[0, 0, 0]` (चित्र केंद्र) | व्यूफ़ाइंडर केंद्र; **स्वीकार करता है** कोई भी निर्देशांक, या आप सीधे mobject पास कर सकते हैं (कैमरा उस पर पैन करता है) |

**रिटर्न**: गेटर `float` / `Point3D` लौटाता है; सेटर कुछ नहीं लौटाता (तुरंत प्रभावी होता है)।

#### उदाहरण: frame_height / frame_width / frame_center

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameScaleDemo(MovingCameraScene):
    HEIGHT = 4.0   #वह चित्र ऊँचाई जो आप देखना चाहते हैं: इसे 2.0 करके फिर चलाएँ तो 4× ज़ूम इन होगा

    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #manim विंडो "self" को RTM विंडो "win" से बाँधें
        cam = self.camera   #MovingCameraScene का अंतर्निहित चलायमान कैमरा
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5)   #बाईं ओर का लक्ष्य
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #दाईं ओर का लक्ष्य
        info = Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6)   #व्यूफ़ाइंडर की ऊँचाई और चौड़ाई (चित्र के अंदर रखा गया: ज़ूम इन करने पर किनारे से चिपका लेबल स्क्रीन से बाहर चला जाता है)
        self.add(a, b, info)   #दोनों वर्ग और रीडिंग दृश्य में जोड़ें
        win.play(FadeIn(a, b), run_time=0.5)   #दोनों वर्ग फ़ेड इन होते हैं: इस समय अभी भी डिफ़ॉल्ट फ़्रेम
        win.play(Wait(0.4))   #0.4s रोकें
        cam.frame_height = self.HEIGHT   #ऊँचाई बदलें
        cam.frame_width = self.HEIGHT * 16 / 9   #चौड़ाई को 16:9 पर मिलाने के लिए बदलें: केवल जोड़ी में असाइन करने से आनुपातिक ज़ूम मिलता है
        info.become(Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6))   #रीडिंग रीफ़्रेश करें
        win.play(Wait(1.0))   #ज़ूम-इन चित्र देखने के लिए 1.0s रोकें
        win.close()   #RTM विंडो बंद करें


class FrameCenterDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #manim विंडो "self" को RTM विंडो "win" से बाँधें
        cam = self.camera   #MovingCameraScene का अंतर्निहित चलायमान कैमरा
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 4)   #बाईं ओर का लक्ष्य
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 4)   #दाईं ओर का लक्ष्य
        info = Text("frame_center = ORIGIN", font_size=28, color=WHITE).to_edge(UP)   #व्यूफ़ाइंडर केंद्र
        self.add(a, b, info)   #दोनों वर्ग और रीडिंग दृश्य में जोड़ें
        win.play(FadeIn(a, b), run_time=0.5)   #दोनों वर्ग फ़ेड इन होते हैं
        win.play(Wait(0.4))   #0.4s रोकें
        cam.frame_center = b   #व्यूफ़ाइंडर केंद्र को लाल वर्ग पर ले जाएँ (निर्देशांक सरणी भी स्वीकार होती है)
        info.become(Text("frame_center = red square", font_size=28, color=WHITE).to_edge(UP))   #रीडिंग रीफ़्रेश करें
        win.play(Wait(1.0))   #1.0s रोकें: कैमरा दाईं ओर पैन करता है
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: पहला सेगमेंट पहले डिफ़ॉल्ट फ़्रेम (`8.00 × 14.22`) पर 5 इकाई की दूरी पर दो वर्ग दिखाता है, फिर `frame_height` को 4.0 और `frame_width` को 16:9 पर 7.11 सेट करता है — दोनों असाइन करने से ही एक साफ़ आनुपातिक ज़ूम मिलता है, चित्र तुरंत 2× क्लोज़-अप बन जाता है, और रीडिंग साथ-साथ रीफ़्रेश हो जाती है।

दूसरा सेगमेंट पैनिंग दिखाता है: `cam.frame_center = b` पूरे व्यूफ़ाइंडर केंद्र को लाल वर्ग पर ले जाता है (यह पंक्ति निर्देशांक सरणी भी स्वीकार करती है, जैसे `cam.frame_center = [4, 0, 0]`), चित्र दाईं ओर पैन करता है, लाल वर्ग केंद्र में आ जाता है और नीला वर्ग दृश्य से बाहर हो जाता है।

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-frame_props.mp4" controls width="560"></video>

> नोट:
>
> - `frame_height`/`frame_width` दो **स्वतंत्र** सेटर हैं — **एक** को अकेले बदलने से व्यूफ़ाइंडर 16:9 से खिंच जाता है: CE दोनों अक्षों में से प्रत्येक को अलग-अलग स्केल करता है (चित्र को विकृत करते हुए), जबकि RTM ऊँचाई के अनुपात में स्केल करता है और चौड़ाई को पूरी तरह अनदेखा करता है, इसलिए दोनों इंजन अलग व्यवहार करते हैं।
> - सुरक्षित आनुपातिक ज़ूम के लिए: जोड़ी को 16:9 पर असाइन करें (जैसे उदाहरण में), या `frame.animate.set(width=...)` का उपयोग करें (यह स्वतः 16:9 पर लॉक हो जाता है, MovingCameraScene पेज देखें)।
> - रीडिंग टेक्स्ट को चित्र के अंदर रखना (`move_to(UP * 1.6)`) भी एक छोटी सी गॉचा है: ज़ूम इन करने के बाद किनारे से चिपका `to_edge(UP)` टेक्स्ट सीधे स्क्रीन से बाहर चला जाता है।

### MovingCamera.auto_zoom(mobjects, margin, only_mobjects_in_frame, animate)

```python
def auto_zoom(self, mobjects: Iterable[Mobject], margin: float = 0, only_mobjects_in_frame: bool = False, animate: bool = True) -> _AnimationBuilder | Mobject:
```

कैमरे को स्वचालित रूप से ऑब्जेक्ट के समूह पर लक्षित करता है और उन्हें ठीक से फ़्रेम करने के लिए ज़ूम करता है। केवल XY तल में 2D सामग्री के लिए मान्य (यदि कैमरा घुमाया गया है तो यह गलत होता है)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | ध्यान केंद्रित करने के लिए ऑब्जेक्ट; एक एकल mobject या सूची दोनों काम करते हैं |
| `margin` | `float` | `0` | अतिरिक्त व्यूफ़ाइंडर पैडिंग (manim इकाइयाँ); कोई भी गैर-ऋणात्मक संख्या; **केवल "अधिक टाइट" वाली भुजा पर जोड़ा जाता है** (आकार चौड़ाई/ऊँचाई में से जिसका अनुपात बड़ा हो उससे तय होता है) |
| `only_mobjects_in_frame` | `bool` | `False` | `True`: केवल **वर्तमान में स्क्रीन पर मौजूद** ऑब्जेक्ट पर विचार करें, और ऑफ़-स्क्रीन वालों को अनदेखा करें |
| `animate` | `bool` | `True` | `True` एक चलाने योग्य एनीमेशन बिल्डर लौटाता है (जिसे `win.play` को दिया जा सके); `False` तुरंत प्रभावी होता है, चित्र सीधे वहाँ पहुँच जाता है |

**रिटर्न**: जब `animate=True`, एक चलाने योग्य एनीमेशन बिल्डर; अन्यथा अद्यतन व्यूफ़ाइंडर।

#### उदाहरण: auto_zoom

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AutoZoomAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #manim विंडो "self" को RTM विंडो "win" से बाँधें
        cam = self.camera   #MovingCameraScene का अंतर्निहित चलायमान कैमरा
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #बाईं ओर का वर्ग
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #दाईं ओर का वृत्त
            Dot(color=YELLOW).shift(DOWN * 2),   #नीचे का छोटा बिंदु
        )   #तीनों ऑब्जेक्ट एक समूह के रूप में
        self.add(group)   #तीनों ऑब्जेक्ट दृश्य में जोड़ें
        win.play(cam.auto_zoom(group, margin=0.5), run_time=1.0)   #एनीमेशन के साथ ज़ूम इन करें ताकि तीनों ऑब्जेक्ट ठीक से फ़्रेम हों
        win.play(Wait(0.6))   #0.6s रोकें
        win.close()   #RTM विंडो बंद करें


class AutoZoomNoAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #manim विंडो "self" को RTM विंडो "win" से बाँधें
        cam = self.camera   #MovingCameraScene का अंतर्निहित चलायमान कैमरा
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #बाईं ओर का वर्ग
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #दाईं ओर का वृत्त
            Dot(color=YELLOW).shift(DOWN * 2),   #नीचे का छोटा बिंदु
        )   #तीनों ऑब्जेक्ट एक समूह के रूप में
        self.add(group)   #तीनों ऑब्जेक्ट दृश्य में जोड़ें
        cam.auto_zoom(group, margin=0.5, animate=False)   #animate=False: तुरंत प्रभावी होता है, चित्र सीधे वहाँ पहुँच जाता है
        win.play(Wait(1.0))   #1.0s रोकें
        win.close()   #RTM विंडो बंद करें


class AutoZoomOnlyDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #manim विंडो "self" को RTM विंडो "win" से बाँधें
        cam = self.camera   #MovingCameraScene का अंतर्निहित चलायमान कैमरा
        sq = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 5)   #बहुत बाईं ओर का एक वर्ग
        circ = Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #दाईं ओर का वृत्त
        self.add(sq, circ)   #वर्ग और वृत्त को दृश्य में जोड़ें
        win.play(cam.auto_zoom(circ, margin=0.4), run_time=0.8)   #पहले वृत्त पर ज़ूम इन करें: वर्ग फ़्रेम से बाहर चला जाता है
        win.play(cam.auto_zoom([circ, sq], margin=0.4, only_mobjects_in_frame=True), run_time=0.8)   #वर्ग स्क्रीन से बाहर है और अनदेखा किया जाता है: कैमरा हिलता नहीं
        win.play(Wait(0.5))   #0.5s रोकें
        win.play(cam.auto_zoom([circ, sq], margin=0.4), run_time=0.8)   #बिना किसी प्रतिबंध के: वर्ग भी गिना जाता है, इसलिए कैमरा ज़ूम आउट करता है
        win.play(Wait(0.5))   #0.5s रोकें और समाप्त करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: वीडियो में क्रम से तीन खंड हैं।

- पहला खंड तीन ऑब्जेक्ट (वर्ग, वृत्त, छोटा बिंदु) को एक समूह में पैक करता है; `cam.auto_zoom(group, margin=0.5)` एक ऐसा एनीमेशन लौटाता है जो "व्यूफ़ाइंडर को उनके चारों ओर फ़िट करता है", और `win.play` से इसे चलाने पर एक सहज ज़ूम-इन और आधी इकाई की पैडिंग मिलती है।
- दूसरा खंड वही समूह और वही मार्जिन उपयोग करता है पर `animate=False` के साथ — कोई एनीमेशन नहीं लौटाया जाता, और कॉल होते ही चित्र सीधे लक्ष्य दृश्य पर पहुँच जाता है।
- तीसरा खंड `only_mobjects_in_frame` को कवर करता है: यह पहले दाईं ओर के वृत्त पर ज़ूम इन करता है (बाईं ओर के वर्ग को फ़्रेम से बाहर धकेलते हुए), फिर `only_mobjects_in_frame=True` के साथ `[circle, square]` कॉल करता है — वर्ग स्क्रीन से बाहर है और अनदेखा किया जाता है, इसलिए कैमरा हिलता नहीं; अंत में बिना प्रतिबंध वाली वही कॉल वर्ग को भी गिनती है, इसलिए कैमरा दोनों को फ़िट करने के लिए ज़ूम आउट करता है।

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-auto_zoom.mp4" controls width="560"></video>

> नोट:
>
> - `auto_zoom` एक `frame.animate` एनीमेशन बिल्डर लौटाता है, और हिलने के लिए इसे **अवश्य** `win.play` को सौंपा जाना चाहिए (`animate=False` के साथ यह बस व्यूफ़ाइंडर ठीक करता है और लौट आता है, इसलिए इसे `play` में लपेटें नहीं)।
> - `margin` चारों भुजाओं में से प्रत्येक पर आधा नहीं जोड़ा जाता — यह पूरी तरह उस भुजा के आकार में जोड़ा जाता है जो आनुपातिक रूप से अधिक टाइट है।
> - `only_mobjects_in_frame=True` का सामान्य उपयोग है "जो पहले से वर्तमान शॉट में है उसी पर ध्यान दें, ऑफ़-स्क्रीन ऑब्जेक्ट तक पहुँचने के लिए कैमरे को इधर-उधर न खींचें"।

---

इन्हें भी देखें: [Camera](01-कैमरा-Cairo-आधार-कैमरा.md), [MovingCameraScene](../विशेष-दृश्य/01-MovingCameraScene-कैमरा-पैन-और-ज़ूम.md), [ZoomedScene](../विशेष-दृश्य/03-ZoomedScene-पिक्चर-इन-पिक्चर-ज़ूम-दृश्य.md), [दृश्य मूल बातें](../दृश्य/01-दृश्य-की-मूल-बातें.md)
