# ZoomedScene (पिक्चर-इन-पिक्चर ज़ूम दृश्य)

एक पिक्चर-इन-पिक्चर ज़ूम दृश्य: यह `MovingCameraScene` का उपवर्ग है जिसमें एक अंतर्निहित "ज़ूम कैमरा" (`self.zoomed_camera`, स्वयं एक `MovingCamera`) और एक छोटी विंडो होती है जो ज़ूम किया गया परिणाम दिखाती है (`self.zoomed_display`); `setup()` दोनों ऑब्जेक्ट स्वतः बनाता है।

एक बार ज़ूमिंग चालू होने पर, छोटी विंडो वही दिखाती रहती है जो ज़ूम कैमरा कैप्चर करता है — व्यू फ़्रेम को किसी छोटे लक्ष्य पर रखिए और वह लक्ष्य विंडो में बड़ा हो जाता है। RTM परीक्षण में पूरी पिक्चर-इन-पिक्चर श्रृंखला काम करती है (`animate=True` वाला प्रवेश एनिमेशन और मैन्युअल सीक्वेंसिंग सहित)।

## पैरामीटर

### class ZoomedScene

```python
def __init__(self, camera_class: type[Camera] = MultiCamera, zoomed_display_height: float = 3, zoomed_display_width: float = 3, zoomed_display_center: Point3DLike | None = None, zoomed_display_corner: Vector3D = UP + RIGHT, zoomed_display_corner_buff: float = DEFAULT_MOBJECT_TO_EDGE_BUFFER, zoomed_camera_config: dict[str, Any] = {"default_frame_stroke_width": 2, "background_opacity": 1}, zoomed_camera_image_mobject_config: dict[str, Any] = {}, zoomed_camera_frame_starting_position: Point3DLike = ORIGIN, zoom_factor: float = 0.15, image_frame_stroke_width: float = 3, zoom_activated: bool = False, **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MultiCamera` | मुख्य कैमरा क्लास। बदलना **अनुशंसित नहीं** है: छोटी विंडो को मुख्य कैमरे में पंजीकृत करना `MultiCamera` के `add_image_mobject_from_camera` पर निर्भर करता है |
| `zoomed_display_height` | `float` | `3` | ज़ूम विंडो की ऊँचाई (स्क्रीन स्पेस, मुख्य फ़्रेम से कोई आनुपातिक संबंध नहीं); कोई भी धनात्मक संख्या **स्वीकार करता है** |
| `zoomed_display_width` | `float` | `3` | ज़ूम विंडो की चौड़ाई; कोई भी धनात्मक संख्या **स्वीकार करता है**, उदाहरण 2 में `4` प्रयोग होता है |
| `zoomed_display_center` | `Point3DLike \| None` | `None` | छोटी विंडो का केंद्र निर्देशांक; जब `None` (डिफ़ॉल्ट) हो तो इसे `corner` द्वारा स्थित किया जाता है, सामान्यतः खाली छोड़ें |
| `zoomed_display_corner` | `Vector3D` | `UP + RIGHT` | छोटी विंडो किस कोने में बैठेगी; `UP + RIGHT` (ऊपर दाएँ, डिफ़ॉल्ट), `DOWN + LEFT` (नीचे बाएँ) और अन्य दिशा-संयोजन **स्वीकार करता है** |
| `zoomed_display_corner_buff` | `float` | `DEFAULT_MOBJECT_TO_EDGE_BUFFER` (`0.4`) | छोटी विंडो और कोने के बीच का अंतराल; धनात्मक संख्याएँ **स्वीकार करता है**, उदाहरण 2 में `0.3` प्रयोग होता है |
| `zoomed_camera_config` | `dict` | `{"default_frame_stroke_width": 2, "background_opacity": 1}` | ज़ूम कैमरा (व्यू फ़्रेम) का config, सामान्यतः इसे वैसे ही छोड़ें |
| `zoomed_camera_image_mobject_config` | `dict` | `{}` | छोटी विंडो के इमेज `ImageMobject` का config, सामान्यतः खाली छोड़ें |
| `zoomed_camera_frame_starting_position` | `Point3DLike` | `ORIGIN` | ज़ूम व्यू फ़्रेम की प्रारंभिक स्थिति (तय करती है कि चालू होते ही क्या ज़ूम होगा); आप इसे बदल सकते हैं, लेकिन उदाहरण इसे `frame.move_to()` से उसी स्थान पर ले जाते हैं |
| `zoom_factor` | `float` | `0.15` | ज़ूम कारक का व्युत्क्रम: व्यू-फ़्रेम का आकार = छोटी विंडो × `zoom_factor`, इसलिए **जितना छोटा, उतना बड़ा ज़ूम**; `0.05` ~ `0.5` **स्वीकार करता है**, उदाहरण `0.15` और `0.08` की तुलना करते हैं |
| `image_frame_stroke_width` | `float` | `3` | छोटी विंडो की सफ़ेद सीमा की स्ट्रोक चौड़ाई; `0` (कोई सीमा नहीं) ~ `6` **स्वीकार करता है** |
| `zoom_activated` | `bool` | `False` | **हाथ से सेट करना अनुशंसित नहीं**: इसे `activate_zooming()` प्रबंधित करता है; इसे मैन्युअल रूप से `True` करने से केवल पंजीकरण चरण छूट जाता है और सीधे विफल हो जाता है |
| `**kwargs` | `Any` | — | `MovingCameraScene.__init__` को अग्रेषित (व्यू फ़्रेम इत्यादि, देखें [MovingCameraScene](01-MovingCameraScene-कैमरा-पैन-और-ज़ूम.md)) |

> **लौटाता है**: कुछ नहीं (एक इंस्टेंस बनाता है)।

#### उदाहरण: कंस्ट्रक्टर पैरामीटर बदलना

वही दृश्य और वही एनिमेशन-समूह, केवल चार कंस्ट्रक्टर पैरामीटर बदले हुए: डिफ़ॉल्ट चरण (`0.15`, `3×3`, ऊपर-दाएँ) और एक अधिक कठोर चरण (`0.08`, `4×2.5`, नीचे-बाएँ)।

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # a "small and dense" target: small text and dots, unreadable without zooming
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # very small title text
        Dot(radius=0.04, color=GREEN),              # two small dots
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # place it lower-left of centre in the frame

class ZoomBase(ZoomedScene):
    LABEL = ""   # subclasses fill in this clip's title text
    KW = {}      # subclasses fill in the constructor parameters to pass to ZoomedScene.__init__

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # pass the keys in "KW" to ZoomedScene.__init__

    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        target = make_target()   # the small target to zoom in on
        self.add(target)   # add it to the scene (it is too small to read here)
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # top title shows the current constructor parameters
        self.add(cap)   # add it to the scene (in a 2D scene text is pinned to the screen by default)
        self.activate_zooming(animate=False)   # switch zooming on: the small window appears instantly, no animation
        self.zoomed_camera.frame.move_to(target)   # put the magnifier's view frame over the target
        win.play(Wait(0.8))   # pause 0.8s to see the zoomed result
        win.play(target.animate.shift(RIGHT * 1.2), run_time=1.2)   # move the target right, out of the view frame
        win.play(self.zoomed_camera.frame.animate.move_to(target), run_time=0.8)   # the view frame follows it
        win.play(Wait(0.4))   # pause 0.4s and finish
        win.close()   # close the RTM window


class ZoomA(ZoomBase):
    LABEL = "zoom_factor=0.15 display 3x3 corner=UP+RIGHT"   # the default step: frame at 15%
    KW = {"zoom_factor": 0.15,
          "zoomed_display_height": 3, "zoomed_display_width": 3,
          "zoomed_display_corner": UP + RIGHT}


class ZoomB(ZoomBase):
    LABEL = "zoom_factor=0.08 display 4x2.5 corner=DOWN+LEFT"   # the harsher step: frame at 8% = about 12x zoom
    KW = {"zoom_factor": 0.08,
          "zoomed_display_height": 2.5, "zoomed_display_width": 4,
          "zoomed_display_corner": DOWN + LEFT, "zoomed_display_corner_buff": 0.3}
```

यह कोड क्या करता है: प्रत्येक क्लिप एक ऐसा लक्ष्य रखती है जो पढ़ने के लिए बहुत छोटा है (छोटा टेक्स्ट + दो छोटे बिंदु), `activate_zooming(animate=False)` छोटी विंडो को तुरंत प्रकट करता है, और फिर ज़ूम व्यू फ़्रेम लक्ष्य पर `move_to` करता है — छोटी विंडो तुरंत ज़ूम किया गया चित्र दिखाने लगती है। इसके बाद लक्ष्य व्यू फ़्रेम से बाहर दाईं ओर चला जाता है (विंडो खाली हो जाती है), और व्यू फ़्रेम फिर से संरेखित होने के लिए उसके पीछे `animate.move_to` करता है।

दोनों क्लिप में एकमात्र अंतर कंस्ट्रक्टर पैरामीटर हैं: पहली डिफ़ॉल्ट चरण `0.15` / `3×3` / ऊपर-दाएँ है, दूसरी `0.08` / `4×2.5` / नीचे-बाएँ `0.3` पर सटी हुई, लगभग 12x ज़ूम।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-zoom.mp4" controls width="560"></video>

> नोट: `zoom_factor` "छोटी विंडो के सापेक्ष व्यू फ़्रेम" है, इसलिए **जितना छोटा, उतना बड़ा ज़ूम** (`0.15` ≈ 6.7x, `0.08` ≈ 12.5x), "ज़ूम 0.15x" नहीं।
>
> व्यू फ़्रेम `self.zoomed_camera.frame` केवल `MovingCamera` का व्यू फ़्रेम है; उस पर `.animate.move_to(...)` करने से आवर्धक लक्ष्य का पीछा करता है (पहले लक्ष्य को खिसकने देना और फिर फ़्रेम का उसे पकड़ना ही इस बात का प्रमाण है कि व्यू फ़्रेम गतिमान है)।
>
> छोटी विंडो की चौड़ाई और ऊँचाई का मुख्य फ़्रेम से कोई आनुपातिक संबंध नहीं है, इसलिए जो चाहें डालिए; कोना बदलने से केवल `zoomed_display_corner` बदलता है।

### ZoomedScene.activate_zooming

```python
def activate_zooming(self, animate: bool = False) -> None:
```

ज़ूमिंग सक्षम करता है: यह छोटी विंडो को मुख्य कैमरे में पंजीकृत करता है, उसे अग्रभूमि परत पर रखता है, और `zoom_activated` को `True` करता है। इसके बाद ही `self.zoomed_camera.frame` "आवर्धक का व्यू फ़्रेम" होता है, और उस पर `animate` करने से चुना जाता है कि कहाँ ज़ूम करना है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | `False`: छोटी विंडो एक ही फ़्रेम में प्रकट होती है; `True`: यह पहले "कैमरा अंदर धकेलता है" और फिर "छोटी विंडो बाहर निकलती है" को दो प्रवेश एनिमेशन के रूप में चलाता है (आंतरिक रूप से `self.play`, इसलिए RTM में पहले `self.play = win.play` सेट करें) |

> **लौटाता है**: कुछ नहीं।

#### उदाहरण: `activate_zooming(animate)` बदलना

वही दृश्य, केवल `animate` पैरामीटर बदला हुआ, दो क्लिप के रूप में चलाया गया: तत्काल प्रकट होना बनाम प्रवेश एनिमेशन के साथ।

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # a "small and dense" target: small text and dots, unreadable without zooming
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # very small title text
        Dot(radius=0.04, color=GREEN),              # two small dots
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # place it lower-left of centre in the frame

class ZoomActivateBase(ZoomedScene):
    ANIMATE = False   # subclasses change it to True to see the small window's entrance animation
    LABEL = ""        # subclasses fill in this clip's title text

    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # both classes share the same zoom_factor and compare only animate

    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        self.play = win.play   # with animate=True, activate_zooming calls self.play internally, so wire it to the window first
        target = make_target()   # the small target to zoom in on
        self.add(target)   # add it to the scene
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # top title shows the value of animate
        self.add(cap)   # add it to the scene
        self.activate_zooming(animate=self.ANIMATE)   # False = the small window appears instantly; True = push the camera in first, then pop the window out
        self.zoomed_camera.frame.move_to(target)   # put the magnifier's view frame over the target
        win.play(Wait(0.8))   # pause 0.8s to see the zoomed result
        win.close()   # close the RTM window


class ZoomNoAnim(ZoomActivateBase):
    ANIMATE = False   # the small window appears directly
    LABEL = "activate_zooming(animate=False)"


class ZoomAnim(ZoomActivateBase):
    ANIMATE = True   # play the entrance animations
    LABEL = "activate_zooming(animate=True)"
```

यह कोड क्या करता है: आधार क्लास `zoom_factor` को `0.15` पर स्थिर रखती है और केवल उपवर्गों को `ANIMATE` बदलने देती है। पहली क्लिप में `animate=False`: छोटी विंडो एक ही फ़्रेम में प्रकट होती है और व्यू फ़्रेम सीधे लक्ष्य पर जाकर ज़ूम करना शुरू कर देता है; दूसरी में `animate=True`: यह पहले "कैमरा अंदर धकेलता है" (व्यू फ़्रेम पूरी स्क्रीन से ज़ूम आकार तक सिकुड़ता है), फिर "छोटी विंडो बाहर निकलती है" (विंडो कोने से खुलती है) चलाता है, और एनिमेशन पूरे होने के बाद ही लक्ष्य पर संरेखित होता है।

दोनों क्लिप एक जैसे फ़्रेम पर समाप्त होती हैं; एकमात्र अंतर यह है कि छोटी विंडो कैसे प्रवेश करती है।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-activate.mp4" controls width="560"></video>

> नोट: `animate=True` के साथ, `activate_zooming` लगातार दो एनिमेशन चलाता है, इसलिए RTM में आपको पहले `self.play = win.play` लिखना ही होगा, वरना एनिमेशन नहीं चलेंगे।
>
> `activate_zooming` से पहले छोटी विंडो अभी मुख्य कैमरे में पंजीकृत नहीं होती और फ़्रेम में बिल्कुल नहीं दिखती, इसलिए `frame.move_to(target)` इसके **बाद** आना चाहिए। दोनों उपवर्ग केवल एक बूलियन से भिन्न हैं, इसलिए आप `ANIMATE` बदलकर उन्हें साथ-साथ दोबारा चला सकते हैं।

### get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor

ये क्रमशः "कैमरा अंदर धकेलता है" एनिमेशन, "छोटी विंडो बाहर निकलती है" एनिमेशन, और वर्तमान ज़ूम अनुपात लौटाते हैं; जब आप प्रवेश को स्वयं क्रमबद्ध करना चाहें, तो `activate_zooming(animate=True)` के बजाय इस तिकड़ी का उपयोग करें।

```python
def get_zoom_in_animation(self, run_time: float = 2, **kwargs: Any) -> ApplyMethod:
def get_zoomed_display_pop_out_animation(self, **kwargs: Any) -> ApplyMethod:
def get_zoom_factor(self) -> float:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `run_time` | `float` | `2` | पुश-इन एनिमेशन की अवधि (केवल `get_zoom_in_animation`, उदाहरण `1.2` प्रयोग करता है) |
| `**kwargs` | `Any` | — | `ApplyMethod` को अग्रेषित (दोनों एनिमेशन विधियाँ इसे स्वीकार करती हैं, जैसे `run_time=0.8`) |

> **लौटाता है**: दोनों एनिमेशन विधियाँ `ApplyMethod` लौटाती हैं (चलाने के लिए इसे `win.play` को दें); `get_zoom_factor` `float` ज़ूम अनुपात लौटाता है (कोई पैरामीटर नहीं), मापा गया `= व्यू-फ़्रेम की ऊँचाई ÷ छोटी-विंडो की ऊँचाई`, जो कंस्ट्रक्टर पैरामीटर `zoom_factor` से मेल खाता है।

#### उदाहरण: `get_zoom_in_animation` को हाथ से चलाना

`activate_zooming(animate=True)` के अंदर के तीन चरण हाथ से करें, गति-नियंत्रण पूरी तरह अपने हाथ में रखें, और अंत में `get_zoom_factor()` प्रिंट करें।

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # a "small and dense" target: small text and dots, unreadable without zooming
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # very small title text
        Dot(radius=0.04, color=GREEN),              # two small dots
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # place it lower-left of centre in the frame

class ManualZoomDemo(ZoomedScene):
    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # the default 0.15 step

    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        self.play = win.play   # all the animations sequenced by hand below go through win.play
        target = make_target()   # the small target to zoom in on
        self.add(target)   # add it to the scene

        # do the three steps of activate_zooming(animate=True) by hand, pacing them yourself:
        self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)   # (1) register the small window into the main camera
        win.play(self.get_zoom_in_animation(run_time=1.2))   # (2) "camera pushes in": the view frame shrinks from full screen to the zoom size
        win.play(self.get_zoomed_display_pop_out_animation(run_time=0.8))   # (3) "small window pops out": it unfolds from the window's position
        self.add_foreground_mobjects(self.zoomed_camera.frame, self.zoomed_display)   # put the view frame and the small window on top

        ratio = self.get_zoom_factor()   # zoom ratio = zoom view-frame height / small-window height
        print("get_zoom_factor() =", ratio)   # print the zoom ratio to the console
        cap = Text("get_zoom_factor() = %.2f" % ratio,   # show a copy at the top as well
                   font_size=28, color=YELLOW).to_edge(UP)
        self.add(cap)   # add it to the scene
        self.zoomed_camera.frame.move_to(target)   # put the magnifier's view frame over the target
        win.play(Wait(0.8))   # pause 0.8s to see the zoomed result
        win.close()   # close the RTM window
```

यह कोड क्या करता है: यह `activate_zooming(animate=True)` को टुकड़ों में खोलकर स्वयं बनाता है — (1) `self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)` छोटी विंडो को मुख्य कैमरे में पंजीकृत करता है (यही पहला काम है जो `activate_zooming` अंदर करता है), (2) यह `get_zoom_in_animation(run_time=1.2)` चलाता है जिससे व्यू फ़्रेम पूरी स्क्रीन से ज़ूम आकार तक सिकुड़ता है, (3) यह `get_zoomed_display_pop_out_animation(run_time=0.8)` चलाता है जिससे छोटी विंडो कोने से बाहर निकलती है, और फिर `add_foreground_mobjects` व्यू फ़्रेम और छोटी विंडो को शीर्ष परत पर रखता है।

इसके बाद `get_zoom_factor()` ज़ूम अनुपात को कंसोल और स्क्रीन के शीर्ष दोनों पर प्रिंट करता है, और अंत में यह ज़ूम किया गया परिणाम दिखाने के लिए लक्ष्य पर संरेखित होता है।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-manual.mp4" controls width="560"></video>

> नोट: तीन चरणों का क्रम बदला नहीं जा सकता — छोटी विंडो को दोनों एनिमेशन चलने से पहले पंजीकृत होना चाहिए, और अंत में `add_foreground_mobjects(...)` व्यू फ़्रेम और छोटी विंडो को शीर्ष परत पर रखता है, वरना दृश्य की सामग्री छोटी विंडो के ऊपर दब जाती है।
>
> `get_zoom_in_animation` का डिफ़ॉल्ट `run_time=2` है; हाथ से क्रमबद्ध करते समय गति से मेल खाने के लिए अपना मान दें।
>
> `get_zoom_factor()` मापने पर `0.15` लौटाता है, ठीक कंस्ट्रक्टर पैरामीटर `zoom_factor` का मान (व्यू-फ़्रेम की ऊँचाई ÷ छोटी-विंडो की ऊँचाई)।

---

इन्हें भी देखें: [MovingCameraScene](01-MovingCameraScene-कैमरा-पैन-और-ज़ूम.md), [MovingCamera](../कैमरे/02-MovingCamera-चलायमान-कैमरा.md), [Scene Basics](../दृश्य/01-दृश्य-की-मूल-बातें.md)
