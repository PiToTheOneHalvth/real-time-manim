# बुनियादी 3D ऑब्जेक्ट (2): रेखा खंड, तीर और परिक्रमण ठोस

पिछले पृष्ठ से आगे बढ़ते हुए, यह पृष्ठ मोटे 3D रेखा खंड `Line3D`, 3D तीर `Arrow3D`, और घुमाई गई सतह से बने दो परिक्रमण ठोस `Cone` / `Cylinder` को कवर करता है।

## Line3D

```python
Line3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, color: ParsableManimColor | None = None, resolution: int | tuple[int, int] = 24, **kwargs)
```

मोटाई वाला एक बेलन, जिसे 3D अंतरिक्ष में "रेखा" के रूप में उपयोग किया जाता है; `Arrow3D` इसका उपवर्ग है। क्लासमेथड `Line3D.parallel_to(line, point=ORIGIN, length=5)` / `Line3D.perpendicular_to(line, point=ORIGIN, length=5)` समानांतर/लंब खंड बनाते हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `start` | `Point3DLike` या `Mobject` | `LEFT` | प्रारंभ बिंदु; `[x, y, z]` या किसी अन्य mobject को **स्वीकार करता है** (उसका केंद्र स्वतः लिया जाता है) |
| `end` | `Point3DLike` या `Mobject` | `RIGHT` | अंत बिंदु |
| `thickness` | `float` | `0.02` | बेलन की त्रिज्या (रेखा की मोटाई); **कोई भी धनात्मक संख्या स्वीकार करता है**, उदाहरण में `0.06` है ताकि देखना आसान हो |
| `color` | `ParsableManimColor \| None` | `None` | रंग; `None` डिफ़ॉल्ट सफ़ेद रखता है |
| `resolution` | `int \| tuple[int,int]` | `24` | int = नमूना बिंदुओं की संख्या; `(u, v)` पास करने पर चेकरबोर्ड गिनती भी नियंत्रित होती है |
| `**kwargs` | `Any` | — | `Cylinder` को अग्रेषित किया जाता है (`stroke_width`, `fill_opacity`, …) |

#### उदाहरण: `Line3D` विविधताएँ

`Create` से टुकड़ों में खींचा गया एक मोटा पीला मुख्य खंड, साथ में `parallel_to` / `perpendicular_to` क्लासमेथड से बने दो संदर्भ खंड, और स्थानिक संबंध दिखाने के लिए 90° का परिक्रमण।

```python
from real_time_manim import ThreeDScene, Line3D, Text, \
    GREY_B, YELLOW, UP, DOWN, DEGREES, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class Line3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # move_camera आंतरिक रूप से self.play को कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें (इस उदाहरण का Create win.play से होकर जाता है और उसे वायरिंग की आवश्यकता नहीं है)
        title = Text("01b-line3d", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        line = Line3D(start=[-2, -1, 0], end=[2, 1, 1.5], thickness=0.06, color=YELLOW)   # मोटा पीला मुख्य खंड
        para = Line3D.parallel_to(line, point=[-1, -2.5, 0], length=4)   # दिए गए बिंदु से गुजरने वाला, मुख्य खंड के समानांतर खंड
        perp = Line3D.perpendicular_to(line, point=[2, -2, 0.75], length=3)   # दिए गए बिंदु से गुजरने वाला, मुख्य खंड के लंब खंड
        self.add(para, perp)   # पहले दोनों संदर्भ खंडों को दृश्य में जोड़ें
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # तिरछा दृश्य सेट करें
        win.play(Create(line), run_time=0.8)   # मुख्य खंड को टुकड़ों में खींचें
        win.play(Wait(0.5))   # समानांतर/लंब संबंध देखने के लिए 0.5s रोकें
        self.move_camera(theta=-135 * DEGREES, run_time=1.2)   # 90° परिक्रमण का एनिमेशन करें
        win.play(Wait(0.4))   # 0.4s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले दो संदर्भ खंड रखता है।

- एक `Line3D.parallel_to(main segment, point=..., length=4)` से बनाया गया है, जो दिए गए बिंदु से गुजरता है और मुख्य खंड के समानांतर है।
- दूसरा `perpendicular_to` से बनाया गया है और मुख्य खंड के लंब है।

फिर `Create` पीले मुख्य खंड को आरंभ से अंत तक टुकड़ों में खींचता है; 0.5s के विराम के बाद यह 90° परिक्रमण करता है, जिससे किनारे से पुष्टि होती है कि तीनों खंडों का समानांतर/लंब संबंध 3D अंतरिक्ष में कायम है।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-line3d.mp4" controls width="560"></video>

> नोट:
>
> - `Create` RTM में काम करता है (`Line3D` टुकड़ों में खींचना सपोर्ट करता है)।
> - **2026-10-17 को परीक्षित**: इस उदाहरण में वास्तव में केवल `move_camera` को ही `self.play = win.play` वायरिंग की आवश्यकता है (यह आंतरिक रूप से `self.play` को कॉल करता है, इसलिए वायरिंग के बिना परिक्रमण नहीं होगा); `Create` सीधे `win.play(Create(...))` के रूप में चलाया जाता है, जो `Scene.play` को बायपास करता है, इसलिए यह वायरिंग के बिना भी खींचता है।
> - डिफ़ॉल्ट `thickness=0.02` बहुत पतला है; क्लिप में इसे 0.06 तक बढ़ाया गया है ताकि यह दिखाई दे।

## Arrow3D

```python
Arrow3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, height: float = 0.3, base_radius: float = 0.08, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] = 24, **kwargs)
```

बेलनाकार शाफ्ट + शंक्वाकार टिप से बना 3D तीर (`Line3D` का उपवर्ग), जिसका उपयोग अक्ष सदिशों, बल/वेग की दिशाओं के लिए किया जाता है; `get_end()` टिप के निर्देशांक लौटाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `start` | `Point3DLike` | `LEFT` | प्रारंभ बिंदु |
| `end` | `Point3DLike` | `RIGHT` | अंत बिंदु (तीर-टिप का स्थान) |
| `thickness` | `float` | `0.02` | शाफ्ट त्रिज्या |
| `height` | `float` | `0.3` | शंकु की ऊँचाई; **कोई भी धनात्मक संख्या स्वीकार करता है** |
| `base_radius` | `float` | `0.08` | शंकु के आधार की त्रिज्या |
| `color` | `ParsableManimColor` | `WHITE` | पूरे तीर का रंग |
| `resolution` | `int \| tuple[int,int]` | `24` | शाफ्ट नमूना गिनती |
| `**kwargs` | `Any` | — | `Line3D`/`Cone` को अग्रेषित किया जाता है |

#### उदाहरण: `Arrow3D` विविधताएँ

डिफ़ॉल्ट सफ़ेद तीर की तुलना लाल "बड़े-शंकु" तीर (`height=0.6`, `base_radius=0.18`) से, साथ में `get_end()` से पढ़े गए टिप निर्देशांकों से बना फ़ॉलो लेबल।

```python
from real_time_manim import ThreeDScene, Arrow3D, Text, \
    GREY_B, RED, YELLOW, UP, UR, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class Arrow3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # move_camera आंतरिक रूप से self.play को कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        title = Text("01b-arrow3d", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        a = Arrow3D(start=[-2, -1, 0], end=[1.5, 0.5, 1.5])   # डिफ़ॉल्ट सफ़ेद 3D तीर
        b = Arrow3D(start=[0, -2.5, 0], end=[-1.5, -2.5, 2], color=RED,   # लाल तीर: बड़ा शंकु
                    thickness=0.08, height=0.6, base_radius=0.18)
        tip = Text("tip=(%.1f, %.1f, %.1f)" % tuple(a.get_end()),   # तीर-टिप के निर्देशांकों को लेबल में फ़ॉर्मेट करें
                   font_size=24, color=GREY_B).next_to(a.get_end(), UR, buff=0.2)   # इसे तीर की टिप के पास रखें
        self.add_fixed_orientation_mobjects(tip)   # केवल ओरिएंटेशन लॉक करें: टेक्स्ट कैमरे की ओर रहता है लेकिन 3D अंतरिक्ष में ही रहता है
        self.add(a, b, tip)   # दोनों तीर और लेबल को दृश्य में जोड़ें
        print("arrow tip:", a.get_end())   # कंसोल पर भी एक प्रति प्रिंट करें
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # तिरछा दृश्य सेट करें
        win.play(Wait(0.8))   # दोनों तीर देखने के लिए 0.8s रोकें
        self.move_camera(theta=-150 * DEGREES, run_time=1.2)   # 90° परिक्रमण का एनिमेशन करें
        win.play(Wait(0.4))   # 0.4s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह दो 3D तीर रखता है।

- सफ़ेद वाला सभी डिफ़ॉल्ट का उपयोग करता है।
- लाल वाला शाफ्ट को मोटा करता है (`thickness=0.08`) और शंकु को बड़ा करता है (`height=0.6`, `base_radius=0.18`), जिससे एक नज़र में दिखता है कि शंकु अलग से ट्यून करने योग्य है।

फिर `a.get_end()` सफ़ेद तीर के टिप निर्देशांक पढ़ता है और उन्हें टिप के पास पिन किए गए टेक्स्ट लेबल में फ़ॉर्मेट करता है (`add_fixed_orientation_mobjects` केवल ओरिएंटेशन लॉक करता है, इसलिए टेक्स्ट हमेशा कैमरे की ओर रहता है)। 90° परिक्रमण के दौरान लेबल फ़्रेम में टिप का अनुसरण करता है।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-arrow3d.mp4" controls width="560"></video>

> नोट: `end` **तीर की टिप** का स्थान है, शाफ्ट का अंत नहीं — इसलिए शंकु `end` से थोड़ा आगे निकलता है (शंकु की ऊँचाई `height` तक)। "A से B तक" इंगित करने के लिए, B के निर्देशांक सीधे `end` के रूप में पास करें।

## Cone

```python
Cone(base_radius: float = 1, height: float = 1, direction: Vector3DLike = Z_AXIS, show_base: bool = False, v_range: tuple[float, float] = (0, TAU), u_min: float = 0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = False, **kwargs)
```

आधार त्रिज्या और ऊँचाई से परिभाषित शंकु (`Surface` का उपवर्ग), जिसका शीर्ष `direction` के अनुदिश होता है; `set_direction()` ओरिएंटेशन बदलता है और `get_start()/get_end()` आधार केंद्र / शीर्ष लौटाते हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `base_radius` | `float` | `1` | आधार त्रिज्या; **कोई भी धनात्मक संख्या स्वीकार करता है** |
| `height` | `float` | `1` | आधार से शीर्ष तक की ऊँचाई |
| `direction` | `Vector3DLike` | `Z_AXIS` | शीर्ष की दिशा (शंकु को उस पर घुमाया जाता है) |
| `show_base` | `bool` | `False` | आधार डिस्क खींचनी है या नहीं; **`True` / `False` स्वीकार करता है** |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | दिगंश श्रेणी; आप पंखे के आकार का शंकु काट सकते हैं (जैसे आधे घुमाव के लिए `(0, PI)`) |
| `u_min` | `float` | `0` | शीर्ष पर त्रिज्या (>0 "कटा हुआ" शंकु-छिन्नक देता है) |
| `checkerboard_colors` | `Iterable[...] \| False` | `False` | चेकरबोर्ड रंग; `False` का अर्थ एक सपाट रंग |
| `**kwargs` | `Any` | — | `Surface` को अग्रेषित किया जाता है (`fill_color`, `resolution`, …) |

#### उदाहरण: `Cone` विविधताएँ

बाईं ओर आधार डिस्क सहित मानक शंकु (`show_base=True`); दाईं ओर `u_min=0.5` (कटा हुआ शीर्ष) + `v_range=(0, PI)` (केवल आधा घुमाव) से काटा गया पंखे के आकार का शंकु।

```python
from real_time_manim import ThreeDScene, Cone, Text, \
    GREEN, GREY_B, YELLOW, PI, UP, DOWN, LEFT, RIGHT, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class ConeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # move_camera आंतरिक रूप से self.play को कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        title = Text("01b-cone", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        a = Cone(base_radius=1, height=2, show_base=True)   # आधार डिस्क सहित एक मानक शंकु
        a.shift(LEFT * 2.5)   # इसे बाईं ओर रखें
        b = Cone(base_radius=1, height=2, u_min=0.5, v_range=(0, PI))   # कटा हुआ शीर्ष + केवल आधा घुमाव
        b.set_color(GREEN)   # रंग बदलें: Surface उपवर्ग के "color=" पैरामीटर का कोई प्रभाव नहीं होता; निर्माण के बाद set_color कॉल करें
        b.shift(RIGHT * 2.5)   # इसे दाईं ओर रखें
        tag1 = Text("show_base=True", font_size=24, color=GREY_B).next_to(a, DOWN)   # निचला-बायाँ लेबल
        tag2 = Text("u_min=0.5 v_range=(0,PI)", font_size=24, color=GREY_B).next_to(b, DOWN)   # निचला-दायाँ लेबल
        self.add(a, b, tag1, tag2)   # दोनों शंकु और लेबल दृश्य में जोड़ें
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # तिरछा दृश्य सेट करें
        win.play(Wait(0.8))   # आकार का अंतर देखने के लिए 0.8s रोकें
        self.move_camera(theta=-120 * DEGREES, run_time=1.2)   # 90° परिक्रमण का एनिमेशन करें
        win.play(Wait(0.4))   # 0.4s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: बाईं ओर यह `show_base=True` के साथ एक मानक शंकु रखता है, जिसका आधार एक डिस्क से बंद है; दाईं ओर वाला एक साथ तीन चीज़ें बदलता है:

- `u_min=0.5` शीर्ष को छिन्नक में चपटा कर देता है।
- `v_range=(0, PI)` केवल आधे घुमाव का दिगंश उत्पन्न करता है, जिससे "आधा कटा हुआ शंकु" बन जाता है।
- और इसे `.set_color(GREEN)` से हरा रंग दिया गया है (`color=` पैरामीटर का कोई प्रभाव नहीं होता; नीचे नोट देखें)।

90° किनारे की ओर परिक्रमण करने पर कटा हुआ अनुप्रस्थ काट और चपटा शीर्ष दिखाई देता है।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cone.mp4" controls width="560"></video>

> नोट:
>
> - `u_min > 0` शंकु के शीर्ष को छिन्नक में काटता है, जिससे शीर्ष पर `u_min` त्रिज्या का गोलाकार छेद रह जाता है।
> - `v_range` काटे जाने के बाद शंकु "खुला" होता है और आप सीधे अंदर देख सकते हैं।
> - `direction` डिफ़ॉल्ट रूप से `Z_AXIS` (शीर्ष ऊपर) है; `RIGHT` पास करने पर यह बगल में लेट जाता है।
> - रंग बदलने के लिए, `Cone(..., color=GREEN)` **न लिखें** — `Surface` उपवर्ग फलकों के बनने से पहले निर्माण के दौरान `color=` को निगल जाता है, इसलिए रंग का कोई प्रभाव नहीं होता (अपस्ट्रीम व्यवहार, दोनों इंजनों में समान); सही तरीका है निर्माण के बाद `.set_color(...)` कॉल करना (जैसा उदाहरण में है), या `checkerboard_colors=False, fill_color=...` पास करना।

## Cylinder

```python
Cylinder(radius: float = 1, height: float = 2, direction: Vector3DLike = Z_AXIS, v_range: tuple[float, float] = (0, TAU), show_ends: bool = True, resolution: int | tuple[int, int] = (24, 24), **kwargs)
```

`direction` को केंद्रीय अक्ष मानने वाला बेलन (`Surface` का उपवर्ग), डिफ़ॉल्ट रूप से ऊपर और नीचे के कैप सहित; यह `Line3D` का आधार वर्ग है। `set_direction()` और `add_bases()` का सामान्यतः उपयोग किया जाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `radius` | `float` | `1` | त्रिज्या |
| `height` | `float` | `2` | केंद्रीय अक्ष के अनुदिश ऊँचाई |
| `direction` | `Vector3DLike` | `Z_AXIS` | केंद्रीय-अक्ष की दिशा; `Z_AXIS`, `RIGHT` जैसे दिशा सदिश **स्वीकार करता है** |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | दिगंश श्रेणी; आधा बेलन संभव है (जैसे `(0, PI)`) |
| `show_ends` | `bool` | `True` | ऊपर/नीचे के कैप खींचने हैं या नहीं; **`True` / `False` स्वीकार करता है** |
| `resolution` | `int \| tuple[int,int]` | `(24, 24)` | नमूना रिज़ॉल्यूशन |
| `**kwargs` | `Any` | — | `Surface` को अग्रेषित किया जाता है |

#### उदाहरण: `Cylinder` विविधताएँ

बाईं ओर डिफ़ॉल्ट बेलन (ऊपर और नीचे के कैप सहित); दाईं ओर `show_ends=False` + `v_range=(0, PI)` आधा घुमाव दीवार + `direction=RIGHT` क्षैतिज रूप से रखा गया।

```python
from real_time_manim import ThreeDScene, Cylinder, Text, \
    GREY_B, RED, YELLOW, PI, UP, DOWN, LEFT, RIGHT, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class CylinderDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # move_camera आंतरिक रूप से self.play को कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        title = Text("01b-cylinder", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        a = Cylinder(radius=0.8, height=2.5)   # ऊपर और नीचे के कैप सहित एक डिफ़ॉल्ट बेलन
        a.shift(LEFT * 2.5)   # इसे बाईं ओर रखें
        b = Cylinder(radius=0.8, height=2.5, show_ends=False, v_range=(0, PI),   # कैप नहीं + दीवार का आधा घुमाव
                     direction=RIGHT)   # केंद्रीय अक्ष को क्षैतिज बनाएँ
        b.set_color(RED)   # रंग बदलें: Surface उपवर्ग के "color=" पैरामीटर का कोई प्रभाव नहीं होता; निर्माण के बाद set_color कॉल करें
        b.shift(RIGHT * 2.5 + UP * 0.4)   # इसे दाईं ओर, थोड़ा ऊपर रखें
        tag1 = Text("show_ends=True", font_size=24, color=GREY_B).next_to(a, DOWN)   # निचला-बायाँ लेबल
        tag2 = Text("half + no ends + direction", font_size=24, color=GREY_B).next_to(b, DOWN)   # निचला-दायाँ लेबल
        self.add(a, b, tag1, tag2)   # दोनों बेलन और लेबल दृश्य में जोड़ें
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # तिरछा दृश्य सेट करें
        win.play(Wait(0.8))   # आकार का अंतर देखने के लिए 0.8s रोकें
        self.move_camera(theta=-135 * DEGREES, run_time=1.2)   # 90° परिक्रमण का एनिमेशन करें
        win.play(Wait(0.4))   # 0.4s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: बाईं ओर डिफ़ॉल्ट के साथ एक बेलन है (`show_ends=True`, ऊपर और नीचे कैप, एक ठोस नली); दाईं ओर वाला तीन चीज़ें बदलता है:

- `show_ends=False` कैप हटा देता है।
- `v_range=(0, PI)` दीवार का केवल आधा घुमाव रखता है, जिससे नाली के आकार का आधा बेलन बन जाता है।
- `direction=RIGHT` केंद्रीय अक्ष को ऊर्ध्वाधर से क्षैतिज कर देता है।

अंत में `.set_color(RED)` इसे लाल रंग देता है। 90° परिक्रमण करने पर खुली ओर से दीवार के अंदर का भाग दिखाई देता है।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cylinder.mp4" controls width="560"></video>

> नोट:
>
> - `direction` **केंद्रीय-अक्ष की दिशा** बदलता है: `RIGHT` पास करने के बाद, `height` x अक्ष के अनुदिश मापी जाती है, इसलिए इसे ऊर्ध्वाधर ऊँचाई मानना जारी न रखें।
> - `Cylinder` `Line3D` का आधार वर्ग है, इसलिए `Line3D` के सभी पैरामीटर (`thickness` वास्तव में `radius` है) यहीं से विरासत में मिलते हैं।
> - रंग बदलना `Cone` जैसा ही है: `color=` पैरामीटर का कोई प्रभाव नहीं होता (इसे चेकरबोर्ड फलकों द्वारा ओवरराइट कर दिया जाता है, अपस्ट्रीम व्यवहार); निर्माण के बाद `.set_color(...)` कॉल करें।

---

इन्हें भी देखें: [बुनियादी 3D ऑब्जेक्ट (1)](01-Basic-3D-Objects.md) · [सतहें](02-Surfaces.md)