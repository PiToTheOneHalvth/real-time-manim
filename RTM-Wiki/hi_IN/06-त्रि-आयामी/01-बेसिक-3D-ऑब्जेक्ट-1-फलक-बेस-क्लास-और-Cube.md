# बेसिक 3D ऑब्जेक्ट (1): फलक बेस क्लास और Cube

किसी 3D ऑब्जेक्ट का ठोस रूप दिखने से पहले उसे `ThreeDScene` में रखना और कैमरा दृश्य सेट करना (`set_camera_orientation(phi=..., theta=...)`) ज़रूरी है।

यह पृष्ठ 3D सदिश-फलक बेस क्लास `ThreeDVMobject` के साथ-साथ तीन सामान्य प्रिमिटिव `Cube` / `Prism` / `Dot3D` को कवर करता है।

## ThreeDVMobject

```python
ThreeDVMobject(shade_in_3d: bool = True, **kwargs: Any)
```

`VMobject` का 3D रूपांतर और हर 3D सदिश फलक का बेस क्लास; इसे 3D लाइटिंग द्वारा शेड किया जाता है ("चमकीला सामने / गहरा किनारा" वाला 3D रूप इसी से आता है)। रोज़मर्रा के उपयोग में आप सीधे इसकी उपक्लासों (`Cube` के फलक, 3D में बदला गया `Polygon`, आदि) पर जाते हैं और इसे अकेले शायद ही बनाते हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `shade_in_3d` | `bool` | `True` | यह 3D लाइटिंग शेडिंग में भाग लेता है या नहीं; `False` के साथ यह साधारण सपाट ऑब्जेक्ट की तरह शेड होता है (सभी छह फलक समान रूप से चमकीले, 3D रूप गायब हो जाता है) |
| `**kwargs` | `Any` | — | `VMobject.__init__` को अग्रेषित (`stroke_width`, `fill_color`, …) |

> **लौटाता है**: कुछ नहीं (एक इंस्टेंस बनाता है)। बेस क्लास का अपना कोई उदाहरण वीडियो नहीं है; लाइटिंग प्रभाव नीचे `Cube` उदाहरण में सीधे दिखता है (दोनों क्यूब के फलक अलग-अलग चमक पर प्रकाशित होते हैं)।

## Cube

```python
Cube(side_length: float = 2, fill_opacity: float = 0.75, fill_color: ParsableManimColor = BLUE, stroke_width: float = 0, **kwargs)
```

6 `Square` फलकों से बना एक क्यूब (`VGroup` की उपक्लास), डिफ़ॉल्ट रूप से पारदर्शी नीला और बिना स्ट्रोक के।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `side_length` | `float` | `2` | कोर लंबाई; कोई भी धनात्मक संख्या **स्वीकार करता है** |
| `fill_opacity` | `float` | `0.75` | फ़िल अपारदर्शिता (0–1); इसे कम करें तो पिछले फलक दिखाई देने लगते हैं |
| `fill_color` | `ParsableManimColor` | `BLUE` | फ़िल रंग; कोई भी रंग स्थिरांक या हेक्स **स्वीकार करता है** |
| `stroke_width` | `float` | `0` | फलक स्ट्रोक चौड़ाई; कोई भी अऋणात्मक संख्या **स्वीकार करता है**, डिफ़ॉल्ट रूप से कोई स्ट्रोक नहीं |
| `**kwargs` | `Any` | — | `VGroup`/`Mobject` को अग्रेषित |

#### उदाहरण: `Cube` की विविधताएँ

एक डिफ़ॉल्ट पारदर्शी नीला क्यूब, जिसकी तुलना एक छोटे ठोस हरे क्यूब से की गई है जिसका स्ट्रोक मोटा है; `move_camera` दूसरा पक्ष दिखाने के लिए 90° परिक्रमा करता है।

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CubeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        self.play = win.play   # move_camera अंदर ही self.play को कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        title = Text("01-cube", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें ताकि यह हमेशा दर्शक की ओर रहे
        a = Cube(side_length=2, fill_opacity=0.75, fill_color=BLUE)   # डिफ़ॉल्ट: भुजा लंबाई 2, पारदर्शी नीला, कोई स्ट्रोक नहीं
        b = Cube(side_length=1.2, fill_color=GREEN, fill_opacity=1.0, stroke_width=6)   # ठोस हरा, मोटा स्ट्रोक
        b.next_to(a, RIGHT, buff=1.2)   # इसे डिफ़ॉल्ट क्यूब के दाईं ओर रखें
        tag1 = Text("default", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("solid + stroke", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cubes to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # तिर्यक दृश्य सेट करें
        win.play(Wait(1.5))   # 3D प्रभाव देखने के लिए 1.5s रुकें
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # दूसरा पक्ष देखने के लिए 90° परिक्रमा का एनिमेशन
        win.play(Wait(1.6))   # 1.6s रुकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले एक RTM विंडो खोलता है, दृश्य को उससे बाँधता है, और उदाहरण शीर्षक को स्क्रीन पर पिन करता है।

फिर यह दो क्यूब रखता है: बाईं ओर डिफ़ॉल्ट (भुजा लंबाई 2, पारदर्शी नीला, कोई स्ट्रोक नहीं), दाईं ओर बदला हुआ (भुजा लंबाई 1.2, ठोस हरा, स्ट्रोक 6), हर एक के नीचे एक लेबल।

`set_camera_orientation` एक ही फ़्रेम में तिर्यक दृश्य पर स्नैप करता है और 1.5s रुकता है; फिर `move_camera` 90° परिक्रमा का एनिमेशन करता है, और आप देख सकते हैं कि मुड़ते समय क्यूब के किनारे के फलकों की चमक बदलती है — यही 3D लाइटिंग शेडिंग है।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-cube.mp4" controls width="560"></video>

> नोट:
>
> - `move_camera` अंदर ही `self.play` को कॉल करता है; RTM में आपको पहले `self.play = win.play` लिखना होगा, वरना कैमरा नहीं हिलेगा।
> - `Cube` का डिफ़ॉल्ट `fill_opacity=0.75` (पारदर्शी) है, इसलिए पिछले फलक हल्के से दिखाई देते हैं; ठोस क्यूब के लिए `1.0` पास करें।
> - लेबल साधारण 3D टेक्स्ट हैं (ज़मीन पर पड़े) और दृश्य के साथ झुकते हैं — यही इस बात का प्रमाण है कि वे 3D स्थान में हैं।

## Prism

```python
Prism(dimensions: Vector3DLike = [3, 2, 1], **kwargs)
```

`Cube` का सामान्यीकरण: तीन भुजा लंबाइयों `[x, y, z]` तक खींचा गया एक घनाभ।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `dimensions` | `Vector3DLike` | `[3, 2, 1]` | तीन भुजा लंबाइयाँ `[x, y, z]`; कोई भी तीन धनात्मक संख्याएँ **स्वीकार करता है** |
| `**kwargs` | `Any` | — | `Cube` के समान (`fill_color`, `fill_opacity`, `stroke_width`, …) |

#### उदाहरण: `Prism` की विविधताएँ

डिफ़ॉल्ट चपटा `[3, 2, 1]` घनाभ, जिसकी तुलना एक लंबे पतले लाल `[1, 1, 3]` प्रिज़्म से की गई है, तीनों भुजा अनुपात दिखाने के लिए 90° परिक्रमा।

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PrismDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        self.play = win.play   # move_camera अंदर ही self.play को कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        title = Text("01-prism", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        a = Prism(dimensions=[3, 2, 1])   # डिफ़ॉल्ट भुजा लंबाइयाँ [x, y, z] = [3, 2, 1]
        b = Prism(dimensions=[1, 1, 3], fill_color=RED, fill_opacity=0.6)   # लंबा पतला लाल प्रिज़्म
        b.next_to(a, RIGHT, buff=1.2)   # इसे डिफ़ॉल्ट प्रिज़्म के दाईं ओर रखें
        tag1 = Text("[3, 2, 1]", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("[1, 1, 3]", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two prisms to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # तिर्यक दृश्य सेट करें
        win.play(Wait(1.5))   # भुजा लंबाई का अंतर देखने के लिए 1.5s रुकें
        self.move_camera(theta=-150 * DEGREES, run_time=2.3)   # 90° परिक्रमा का एनिमेशन
        win.play(Wait(1.6))   # 1.6s रुकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह दो प्रिज़्म रखता है — बाईं ओर डिफ़ॉल्ट `[3, 2, 1]` (चौड़ा और चपटा), और दाईं ओर `[1, 1, 3]` जिसे पारदर्शी लाल रंग दिया गया है (पतला और लंबा) — हर एक के नीचे उसकी भुजा लंबाइयाँ दर्शाने वाला लेबल। तिर्यक दृश्य 1.5s रुकने के बाद यह 90° परिक्रमा करता है, और जब यह किनारे पर पहुँचता है तो आप स्पष्ट रूप से देख सकते हैं कि `[1, 1, 3]` "लंबा स्तंभ" सीधा खड़ा है।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-prism.mp4" controls width="560"></video>

> नोट: `Prism` बस तीन भुजाओं के अनुदिश पुनःमापित `Cube` है; `dimensions` का क्रम `[x, y, z]` है (z ऊर्ध्वाधर है), इसलिए इन्हें आपस में न बदलें। `[1, 1, 1]` पास करने पर भुजा लंबाई 1 वाला `Cube` मिलता है।

## Dot3D

```python
Dot3D(point: Point3D = ORIGIN, radius: float = DEFAULT_DOT_RADIUS, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] | None = (8, 8), **kwargs)
```

`Sphere` का एक विशेष रूप: एक कम-रेज़ोल्यूशन वाला छोटा गोला जो 3D स्थान में किसी बिंदु को चिह्नित करने के लिए उपयोग होता है (2D `Dot` का 3D समरूप)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `point` | `Point3D` | `ORIGIN` | गोले का केंद्र; `[x, y, z]` या `UR` जैसा दिशा सदिश **स्वीकार करता है** |
| `radius` | `float` | `DEFAULT_DOT_RADIUS` (0.08) | त्रिज्या; कोई भी धनात्मक संख्या **स्वीकार करता है**, उदाहरण में इसे देखना आसान बनाने के लिए `0.4` / `0.5` उपयोग किया गया है |
| `color` | `ParsableManimColor` | `WHITE` | रंग |
| `resolution` | `int \| tuple[int,int] \| None` | `(8, 8)` | u/v सैंपल संख्याएँ; जितनी बड़ी उतना चिकना और धीमा; उदाहरण में बहुभुजीय रूप की तुलना के लिए `(4, 2)` उपयोग किया गया है |
| `**kwargs` | `Any` | — | `Sphere` को अग्रेषित |

#### उदाहरण: `Dot3D` की विविधताएँ

तीन बड़े किए गए गोले: एक बड़ा लाल गोला एक बिंदु चिह्नित करता है, और दो हरे गोले अत्यंत कम रेज़ोल्यूशन `(4, 2)` की चिकनाई की तुलना डिफ़ॉल्ट `(8, 8)` से करते हैं।

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Dot3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        self.play = win.play   # move_camera अंदर ही self.play को कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        title = Text("01-dot3d", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        big = Dot3D(2 * UR, radius=0.5, color=RED)   # 3D बिंदु चिह्नित करने वाला बड़ा लाल गोला
        rough = Dot3D(LEFT * 2.5 + DOWN, radius=0.4, color=GREEN, resolution=(4, 2))   # अत्यंत कम रेज़ोल्यूशन: तीखे फलक
        smooth = Dot3D(RIGHT * 2.5 + DOWN, radius=0.4, color=GREEN)   # डिफ़ॉल्ट (8, 8): थोड़ा अधिक चिकना
        tag1 = Text("res=(4,2)", font_size=26, color=GREY_B).next_to(rough, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("default (8,8)", font_size=26, color=GREY_B).next_to(smooth, DOWN, buff=1.0)   #bottom-right label
        self.add(big, rough, smooth)   #add the three dots to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # तिर्यक दृश्य सेट करें
        win.play(Wait(1.5))   #hold 1.5s to compare resolutions
        win.play(rough.animate.scale(2.2).shift(UP * 0.35),   #zoom (4,2): the facets show clearly
                 smooth.animate.scale(2.2).shift(UP * 0.35),   #same zoom for (8,8): smooth edges
                 run_time=2.0)
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह 3D स्थान में तीन बड़े किए गए गोले रखता है।

- ऊपर-दाईं ओर एक बड़ा लाल गोला (`radius=0.5`) जो दर्शाता है कि निर्देशांकों से बिंदु कैसे चिह्नित किया जाए।
- नीचे-बाईं ओर एक हरा गोला, `resolution=(4, 2)` के साथ, बहुत कम फलकों और तीखे कोनों वाला।
- नीचे-दाईं ओर एक हरा गोला, डिफ़ॉल्ट `(8, 8)` के साथ, स्पष्ट रूप से अधिक चिकना।

90° परिक्रमा करने पर कम-रेज़ोल्यूशन वाले गोले के "बहुभुजीय किनारे" उच्च-रेज़ोल्यूशन वाले की चिकनी सतह के बगल में दिखाई देते हैं।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-dot3d.mp4" controls width="560"></video>

> नोट:
>
> - `Dot3D` का डिफ़ॉल्ट `radius=0.08` बहुत छोटा है; क्लिप में इसे केवल देख पाने के लिए 0.4–0.5 तक बड़ा किया गया है। वास्तविक बिंदु चिह्नित करते समय दृश्य के पैमाने के अनुसार त्रिज्या चुनें।
> - `resolution` जितना कम, रेंडरिंग समय उतना कम; चिह्नित करने के उद्देश्य से यह जैसा है वैसा ही पर्याप्त है।

---

इन्हें भी देखें: [बेसिक 3D ऑब्जेक्ट (2)](01b-बुनियादी-3D-ऑब्जेक्ट-2-रेखा-खंड-तीर-और-परिक्रमण-ठोस.md) · [सतहें](02-3D-सतहें-Surface-Sphere-Torus.md)
