# स्केलिंग, घूर्णन और स्ट्रेचिंग (उन्नत)

किसी लक्ष्य आकार में फ़िट करना और प्रति-बिंदु कस्टम रूपांतरण — किसी mobject को "width = 7" जैसे मीट्रिक से आकार दें, या हर वर्टेक्स पर अपनी मैपिंग लागू करें। नीचे दिए गए सभी मेथड `self` लौटाते हैं।

## पैरामीटर

### rescale_to_fit

```python
def rescale_to_fit(length: float, dim: int, stretch: bool = False, **kwargs: Any) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `length` | `float` | — | लक्ष्य लंबाई |
| `dim` | `int` | — | **केवल** `0`=चौड़ाई, `1`=ऊँचाई, `2`=गहराई |
| `stretch` | `bool` | `False` | `False` उस लंबाई के आनुपातिक रूप से स्केल करता है; `True` केवल इस आयाम को उस लंबाई तक खींचता है (विकृत करता है) |
| `**kwargs` | `Any` | — | अंतर्निहित `scale` / `stretch` को पास किया जाता है (जैसे `about_point=`) |

> **लौटाता है**: self. यह "**किसी एक आयाम की लंबाई**" के लिए सामान्य प्रवेश-बिंदु है — छह `scale_to_fit_*` / `stretch_to_fit_*` मेथड सभी इसके लिए सिंटैक्टिक शुगर हैं।

#### उदाहरण: `rescale_to_fit` आनुपातिक बनाम खींचा गया

एक 1×1 वर्ग की चौड़ाई पहले 4 पर सेट की जाती है (`stretch=False`, आनुपातिक, इसलिए ऊँचाई भी 4 हो जाती है), फिर उसकी ऊँचाई 1 पर बाध्य की जाती है (`stretch=True`, चौड़ाई 4 रहती है)।

```python
from real_time_manim import Scene, Square, \
    BLUE
from real_time_manim.vulkan_bind import MLWindow, Wait

class RescaleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM विंडो बनाएँ
        win.scene = self   #manim विंडो "self" को RTM विंडो "win" से बाइंड करें
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.5)   #एक 1×1 वर्ग
        self.add(sq)   #दृश्य में जोड़ें
        win.play(sq.animate.rescale_to_fit(4.0, 0), run_time=0.6)   #चौड़ाई 4.0 पर सेट करें: stretch=False, आनुपातिक
        print("after proportional: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 4.0
        win.play(sq.animate.rescale_to_fit(1.0, 1, stretch=True), run_time=0.6)   #ऊँचाई को 1.0 पर बाध्य करें: केवल इस आयाम को दबाएँ
        print("after stretch: width =", round(sq.width, 2), "height =", round(sq.height, 2))   #4.0 1.0
        win.play(Wait(0.4))   #0.4 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: एक 1×1 वर्ग पहले `rescale_to_fit(4.0, 0)` कॉल करता है — `dim=0` का अर्थ लक्ष्य चौड़ाई 4 है, और `stretch=False` होने से यह आनुपातिक रूप से स्केल करता है, जिससे वर्ग एक बड़ा 4×4 वर्ग बन जाता है (कंसोल `4.0 4.0`); फिर `rescale_to_fit(1.0, 1, stretch=True)` — `dim=1` ऊँचाई 1 को लक्षित करता है, `stretch=True` केवल उसी आयाम को दबाता है, जिससे एक सपाट 4×1 पट्टी मिलती है (कंसोल `4.0 1.0`)।

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-rescale.mp4" controls width="560"></video>

> नोट: `stretch=False` (डिफ़ॉल्ट) के साथ स्केलिंग उस आयाम के साथ आनुपातिक होती है और बाकी दो भी साथ बदलते हैं; `dim=2` (गहराई) का सपाट वस्तुओं पर कोई प्रभाव नहीं होता और यह केवल 3D में उपयोग होता है। रोज़मर्रा के "चौड़ाई 5 बनाओ" के लिए, सीधे `stretch_to_fit_width(5)` या `scale_to_fit_width(5)` लिखना ज़्यादा सुविधाजनक है — अगला सेक्शन देखें।

### scale_to_fit_* / stretch_to_fit_* (इनमें से छह)

```python
def scale_to_fit_width(width: float, **kwargs: Any) -> Self    # stretch_to_fit_width(width, ...)
def scale_to_fit_height(height: float, ...) -> Self            # stretch_to_fit_height(height, ...)
def scale_to_fit_depth(depth: float, ...) -> Self              # stretch_to_fit_depth(depth, ...)
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `width` / `height` / `depth` | `float` | — | लक्ष्य आकार |
| `**kwargs` | `Any` | — | पास किया जाता है (जैसे `about_point=`) |

> **लौटाता है**: self. **`scale_*` पहलू अनुपात बनाए रखता है** (`rescale_to_fit(..., stretch=False)` के बराबर), जबकि **`stretch_*` विकृत करता है** (केवल उस आयाम को समायोजित करता है, `stretch=True` के बराबर)। 2D वस्तुओं के लिए `*_depth` एक सुरक्षित नो-ऑप है।

#### उदाहरण: `scale_to_fit` बनाम `stretch_to_fit`

दो 1×1 आयत: बायाँ वाला `scale_to_fit_*` का उपयोग करता है (आनुपातिक; दूसरी कॉल पहली को रद्द करके 1×1 पर लौटा देती है), दायाँ वाला `stretch_to_fit_*` का उपयोग करता है (विकृत करने वाला; 3×1 पर समाप्त होता है)।

```python
from real_time_manim import Scene, Rectangle, \
    BLUE, RED, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class FitDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM विंडो बनाएँ
        win.scene = self   #manim विंडो "self" को RTM विंडो "win" से बाइंड करें
        a = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   #बाएँ: वह जोड़ी जो पहलू अनुपात बनाए रखती है
        a.shift(LEFT * 4.0 + UP * 1.4)
        b = Rectangle(width=1.0, height=1.0, color=RED, fill_opacity=0.4)   #दाएँ: वह जोड़ी जो विकृत करती है
        b.shift(RIGHT * 4.0 + UP * 1.4)
        self.add(a, b)   #दृश्य में जोड़ें
        win.play(a.animate.scale_to_fit_width(3.0), run_time=0.6)   #आनुपातिक: चौड़ाई 3 तो ऊँचाई भी 3 हो जाती है
        a.scale_to_fit_height(1.0)   #आनुपातिक: ऊँचाई 1 करें, चौड़ाई भी 1 पर लौट आती है
        print("after scale_to_fit:", round(a.width, 2), round(a.height, 2))   #1.0 1.0
        win.play(b.animate.stretch_to_fit_width(3.0), run_time=0.6)   #केवल चौड़ाई खींचें, ऊँचाई अपरिवर्तित
        b.stretch_to_fit_height(1.0)   #केवल ऊँचाई को दबाएँ
        print("after stretch_to_fit:", round(b.width, 2), round(b.height, 2))   #3.0 1.0
        win.play(Wait(0.4))   #0.4 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: साथ-साथ रखे दो 1×1 आयत तुलना के लिए वही दो "size-to-fit" कॉल से गुज़रते हैं। बाईं ओर का नीला आयत `scale_to_fit_*` का उपयोग करता है: चौड़ाई 3 पर सेट करने से यह 3×3 हो जाता है क्योंकि **पहलू अनुपात बना रहता है**, और फिर ऊँचाई 1 पर सेट करने से पूरी वस्तु वापस 1×1 पर सिकुड़ जाती है; दाईं ओर का लाल आयत `stretch_to_fit_*` का उपयोग करता है: चौड़ाई 3 पर सेट करने से केवल चौड़ाई खिंचती है (एक सपाट 3×1 पट्टी), और ऊँचाई 1 पर सेट करने से यह जैसा पहले से था वैसा ही रहता है। कंसोल `1.0 1.0` और `3.0 1.0` प्रिंट करता है — एक अनुपात बनाए रखता है, दूसरा एकल आयाम बनाए रखता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-fit.mp4" controls width="560"></video>

> नोट: दोनों परिवारों के **नामों में एक ही अक्षर का अंतर है**, और एक टाइपो आपकी वस्तु को विकृत कर देता है: आकार बनाए रखने के लिए `scale_to_fit_*` और एक आयाम को सटीक रूप से नियंत्रित करने के लिए `stretch_to_fit_*` का उपयोग करें। 2D वस्तुओं के लिए `*_depth` सुरक्षित है (`length_over_dim(2)` 0 है, इसलिए शून्य से विभाजन नहीं — एक परीक्षित नो-ऑप)।

### pose_at_angle

```python
def pose_at_angle(**kwargs: Any) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | `rotate` को पास किया जाता है (जैसे `about_point=`) |

> **लौटाता है**: self. `rotate(TAU / 14, RIGHT + UP, **kwargs)` के बराबर — विकर्ण अक्ष के चारों ओर 360°/14 ≈ 25.7° का घूर्णन, जो 3D वस्तुओं के लिए "स्वाभाविक प्रदर्शन कोण" है।

#### उदाहरण: `pose_at_angle` से पोज़ देना

विकर्ण अक्ष के चारों ओर 25.7° पर पोज़ किया गया एक त्रिभुज (तिर्यक प्रक्षेपण के बाद इसका बाउंडिंग बॉक्स छोटा हो जाता है); दाईं ओर का धूसर त्रिभुज संदर्भ के रूप में अपनी जगह रहता है।

```python
from real_time_manim import Scene, Triangle, \
    YELLOW, GREY, RIGHT, UP
from real_time_manim.vulkan_bind import MLWindow, Wait

class PoseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM विंडो बनाएँ
        win.scene = self   #manim विंडो "self" को RTM विंडो "win" से बाइंड करें
        tri = Triangle(color=YELLOW, fill_opacity=0.4).scale(1.2)   #वह त्रिभुज जिसे पोज़ दिया जा रहा है
        flat = Triangle(color=GREY, fill_opacity=0.3).shift(RIGHT * 3.2)   #पोज़ न दिया गया संदर्भ
        self.add(tri, flat)   #दृश्य में जोड़ें
        print("before pose: width =", round(tri.width, 2))   #पोज़ से पहले चौड़ाई
        win.play(tri.animate.pose_at_angle(), run_time=0.7)   #rotate(TAU/14, RIGHT + UP) के बराबर
        print("after pose: width =", round(tri.width, 2), "height =", round(tri.height, 2))   #तिर्यक प्रक्षेपण के बाद छोटी
        win.play(Wait(0.4))   #0.4 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: पीला त्रिभुज `pose_at_angle()` चलाता है — `RIGHT + UP` विकर्ण अक्ष के चारों ओर 25.7° का घूर्णन, जो वस्तु को झुका देता है और 2D कैनवास पर तिर्यक स्क्वैश के रूप में दिखता है; कंसोल चौड़ाई 2.08 से घटकर 1.98 होना प्रिंट करता है। दाईं ओर का धूसर त्रिभुज तुलना के लिए जैसा है वैसा ही रहता है, और स्क्रीन पर दोनों रूपरेखाओं के बीच का अंतर ठीक यही कोण है।

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-pose.mp4" controls width="560"></video>

> नोट: नाम थोड़ा भ्रामक है — यह केवल "3D दृष्टिकोण के अंतर्गत अच्छा दिखता है"। 2D कैनवास पर यह वस्तु को बस तिर्यक रूप से दबा देता है; इसका असली उद्देश्य घन और गोले जैसी 3D वस्तुओं को डिफ़ॉल्ट कोण देना है। अक्ष `RIGHT + UP` (ऊपरी-दायाँ विकर्ण) है और कोण `TAU / 14` पर निश्चित है; कोण बदलने के लिए सीधे `rotate` का उपयोग करें।

### apply_function / apply_matrix / apply_complex_function (और दो पोज़िशन वेरिएंट्स)

```python
def apply_function(function: MappingFunction, *, about_point: Point3DLike | None = None,
                   about_edge: Vector3DLike | None = None) -> Self
def apply_matrix(matrix: MatrixMN, *, about_point=None, about_edge=None) -> Self
def apply_complex_function(function: Callable[[complex], complex], *,
                           about_point=None, about_edge=None) -> Self
def apply_function_to_position(function: MappingFunction) -> Self
def apply_function_to_submobject_positions(function: MappingFunction) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `function` | callable | — | एक बिंदु-से-बिंदु मैपिंग `f(point) -> point` (`apply_matrix` एक मैट्रिक्स लेता है; `apply_complex_function` `(x, y)` को सम्मिश्र संख्या मानता है) |
| `about_point` | point या `None` (कीवर्ड) | `None` | रूपांतरण का संदर्भ बिंदु; छोड़ने पर यह **मूल बिंदु** पर डिफ़ॉल्ट होता है। सादे ManimCE 0.21 का `VMobject.apply_function` / `apply_complex_function` इसे **चुपचाप अनदेखा करता है** (एक अपस्ट्रीम बग); RTM प्रक्रिया के अंदर इसका **पालन होता है** (एम्बेडेड प्रति इसे फ़ॉरवर्ड करती है और `homotopy.py` में एक रनटाइम पैच भी — नोट देखें)। सभी उदाहरण मूल बिंदु के चारों ओर विकृत करते हैं ताकि वे अनपैच्ड CE के साथ फ़्रेम-दर-फ़्रेम तुलना कर सकें |
| `about_edge` | vector या `None` (कीवर्ड) | `None` | रूपांतरण का संदर्भ किनारा |

> **लौटाता है**: self. पहले तीन **हर वर्टेक्स** पर काम करते हैं (एक वास्तविक विकृति); अंतिम दो केवल **केंद्र** हिलाते हैं (`apply_function_to_position` mobject का अपना केंद्र हिलाता है, `apply_function_to_submobject_positions` प्रत्येक submobject का केंद्र हिलाता है) और आकार नहीं बदलते।

#### उदाहरण: पाँच प्रति-बिंदु / पोज़िशन रूपांतरण

तीन वृत्त क्रम से प्रति-बिंदु शियर (`apply_function`), मैट्रिक्स शियर (`apply_matrix`) और सम्मिश्र मैपिंग (`apply_complex_function`) प्रदर्शित करते हैं — **सभी मूल बिंदु के चारों ओर विकृत करते हैं** और फिर दूर ले जाए जाते हैं; नीचे के दो बिंदु दो पोज़िशन वेरिएंट्स प्रदर्शित करते हैं जो केवल केंद्र हिलाते हैं।

```python
import numpy as np

from real_time_manim import Scene, Circle, Dot, VGroup, \
    BLUE, RED, GREEN, YELLOW, TEAL, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM विंडो बनाएँ
        win.scene = self   #manim विंडो "self" को RTM विंडो "win" से बाइंड करें
        c1 = Circle(radius=0.8, color=BLUE, fill_opacity=0.4)   #पहला वृत्त: पहले मूल बिंदु पर विकृत करें
        self.add(c1)   #दृश्य में जोड़ें
        win.play(c1.animate.apply_function(
            lambda p: np.array([p[0], p[1] + 0.55 * p[0], p[2]])), run_time=0.6)   #प्रति-बिंदु मैपिंग: y, x के साथ बढ़ता है = एक शियर
        win.play(c1.animate.move_to(LEFT * 4.2 + UP * 1.4), run_time=0.4)   #विकृत करने के बाद इसे ऊपर-बाएँ ले जाएँ
        c2 = Circle(radius=0.8, color=RED, fill_opacity=0.4)   #दूसरा वृत्त: पहले मूल बिंदु पर ही
        self.add(c2)   #दृश्य में जोड़ें
        win.play(c2.animate.apply_matrix(
            np.array([[1.0, 0.45, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])), run_time=0.6)   #रैखिक रूपांतरण: शियर
        win.play(c2.animate.move_to(UP * 1.4), run_time=0.4)   #विकृत करने के बाद इसे ऊपर-केंद्र में ले जाएँ
        c3 = Circle(radius=0.8, color=GREEN, fill_opacity=0.4)   #तीसरा वृत्त: पहले मूल बिंदु पर ही
        self.add(c3)   #दृश्य में जोड़ें
        win.play(c3.animate.apply_complex_function(
            lambda z: np.exp(z) * 0.5), run_time=0.6)   #सम्मिश्र मैपिंग: वृत्त फली जैसा आकार बन जाता है
        win.play(c3.animate.move_to(RIGHT * 4.2 + UP * 1.4), run_time=0.4)   #विकृत करने के बाद इसे ऊपर-दाएँ ले जाएँ
        d1 = Dot(color=YELLOW, radius=0.13).shift(LEFT * 3.0 + DOWN * 1.6)   #ऐसा बिंदु जिसका केवल केंद्र चलता है
        self.add(d1)   #दृश्य में जोड़ें
        win.play(d1.animate.apply_function_to_position(lambda p: p + RIGHT * 1.6), run_time=0.5)   #केवल इसका अपना केंद्र ले जाएँ
        pair = VGroup(Dot(color=TEAL, radius=0.13), Dot(color=TEAL, radius=0.13))   #दो सबमॉब्जेक्ट
        pair.arrange(RIGHT, buff=0.4).shift(RIGHT * 1.2 + DOWN * 1.6)
        self.add(pair)   #दृश्य में जोड़ें
        win.play(pair.animate.apply_function_to_submobject_positions(lambda p: p + UP * 0.8), run_time=0.5)   #प्रत्येक सबमॉब्जेक्ट के केंद्र को उसकी अपनी मात्रा से खिसकाएँ
        win.play(Wait(0.4))   #0.4 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: तीनों वृत्त **पहले मूल बिंदु पर विकृत होते हैं, फिर दूर ले जाए जाते हैं** — नीले वृत्त का `apply_function` हर बिंदु के y को उसके x से बढ़ाता है (वृत्त शियर में तिरछा हो जाता है), लाल वृत्त का `apply_matrix` 3×3 मैट्रिक्स से शियर करता है (वही तिरछापन, अधिक गणितीय रूप में लिखा गया), और हरे वृत्त का `apply_complex_function` `(x, y)` को सम्मिश्र संख्या मानकर मैपिंग `0.5·e^{z}` लागू करता है (वृत्त फली जैसा आकार बन जाता है); फिर हर एक को एक ही `move_to` से ऊपर-बाएँ / ऊपर-केंद्र / ऊपर-दाएँ रखा जाता है। निचली पंक्ति में पीले बिंदु का `apply_function_to_position` केवल उसका अपना केंद्र अनुवादित करता है (बिंदु के पास विकृत करने के लिए कोई आकार नहीं है), और टील जोड़ी `apply_function_to_submobject_positions` का उपयोग करके प्रत्येक सबमॉब्जेक्ट के केंद्र को 0.8 ऊपर ले जाती है जबकि अंतराल बना रहता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-apply.mp4" controls width="560"></video>

> नोट: **सादे ManimCE 0.21 में एक अपस्ट्रीम बग; RTM पक्ष में ठीक किया गया**।
>
> `VMobject.apply_function` का कार्यान्वयन `about_point` / `about_edge` को गिरा देता है (यह आंतरिक रूप से केवल `super.apply_function(function)` कॉल करता है), इसलिए **सादे CE में** `Circle` / `Square` / `Text` जैसी वेक्टर वस्तुओं पर `apply_function` और `apply_complex_function` **`about_point` पास करने पर भी प्रभावी नहीं होते** — वे हमेशा मूल बिंदु का उपयोग करते हैं (परीक्षणों में वस्तु पूरी तरह उड़ जाती है); `apply_matrix` और `apply_points_function_about_point` प्रभावित नहीं होते और संदर्भ बिंदु का सामान्य रूप से पालन करते हैं।
>
> **RTM प्रक्रिया में यह लागू नहीं होता**: एम्बेडेड प्रति `real_time_manim/manim/mobject/types/vectorized_mobject.py` पहले से संदर्भ बिंदु को `super` को फ़ॉरवर्ड करती है, और `animations/homotopy.py` में इडेम्पोटेंट रनटाइम पैच उस स्थिति को भी ठीक करता है जहाँ **बाहरी manim पहले इम्पोर्ट किया गया हो**, इसलिए RTM के अंतर्गत `apply_function(about_point=)` का पालन होता है। उदाहरण "**वस्तु को मूल बिंदु पर ले जाओ, फिर विकृत करो**" वाला वर्कअराउंड केवल इसलिए बनाए रखते हैं ताकि वे अनपैच्ड CE के साथ फ़्रेम-दर-फ़्रेम तुलना कर सकें।
>
> दोनों "position" फ़ंक्शन केंद्र को **तुरंत** बदलते हैं; ट्रांज़िशन केवल `.animate` के साथ मिलकर मिलता है। वे आकार नहीं बदलते — आकार बदलने के लिए पहले तीन का उपयोग करें।

### apply_points_function_about_point

```python
def apply_points_function_about_point(func: MultiMappingFunction,
                                      about_point: Point3DLike | None = None,
                                      about_edge: Vector3DLike | None = None) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `func` | callable | — | एक ऐसा फ़ंक्शन जो **बिंदु सरणी** को एक साथ प्रोसेस करता है: `f(points) -> points`, जहाँ `points` का आकार `(N, 3)` है |
| `about_point` | point या `None` | `None` | रूपांतरण का संदर्भ बिंदु |
| `about_edge` | vector या `None` | `None` | रूपांतरण का संदर्भ किनारा |

> **लौटाता है**: self. आंतरिक रूप से यह तीन चरण लेता है — "संदर्भ बिंदु पर अनुवाद करें → `func` लागू करें → वापस अनुवाद करें" — और `scale` / `rotate` / `stretch` जैसे लगभग हर ज्यामितीय रूपांतरण का **साझा आधार** है। रोज़मर्रा में `scale` / `rotate` पर्याप्त हैं; इसे सीधे तभी छुएँ जब आपको बिंदुओं का पूरा ब्लॉक एक साथ बदलना हो।

#### उदाहरण: बिंदु सरणी को एक साथ प्रोसेस करना

एक क्षैतिज रेखा पहले अपने ही केंद्र के चारों ओर अपनी बिंदु सरणी को 1.6 से गुणा करती है (पूरी वस्तु को बड़ा करना), फिर पूरी वस्तु को 1.4 नीचे अनुवादित करती है।

```python
import numpy as np

from real_time_manim import Scene, Line, \
    BLUE, UP, ORIGIN
from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsFuncDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM विंडो बनाएँ
        win.scene = self   #manim विंडो "self" को RTM विंडो "win" से बाइंड करें
        ln = Line(LEFT * 1.5, RIGHT * 1.5, color=BLUE)   #एक क्षैतिज खंड
        ln.shift(UP * 1.5)
        self.add(ln)   #दृश्य में जोड़ें
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts * 1.6, about_point=ln.get_center()), run_time=0.6)   #बिंदुओं को एक साथ प्रोसेस करें: केंद्र के चारों ओर 1.6 का स्केल
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts + np.array([0.0, -1.4, 0.0]), about_point=ORIGIN), run_time=0.6)   #एक साथ अनुवाद: पूरी वस्तु को नीचे खिसकाएँ
        win.play(Wait(0.4))   #0.4 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: एक क्षैतिज रेखा पहले `apply_points_function_about_point(lambda pts: pts * 1.6, about_point=center)` कॉल करती है — **पूरी बिंदु सरणी** (आकार `(N, 3)`) को 1.6 से गुणा करती है; चूँकि संदर्भ बिंदु रेखा का अपना केंद्र है, प्रभाव उस केंद्र के चारों ओर आनुपातिक स्केल है। दूसरी कॉल `lambda pts: pts + [0, -1.4, 0]` पास करके बिंदुओं के पूरे ब्लॉक को 1.4 नीचे खिसकाती है (अनुवाद संदर्भ बिंदु के प्रति संवेदनशील नहीं है)। `func` पूरी सरणी एक साथ प्राप्त करता है, सभी बिंदुओं को एक ही बार में गणना करता है — `f(point)` पर प्रति-बिंदु लूप से तेज़।

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-points_func.mp4" controls width="560"></video>

> नोट: `func` एक `(N, 3)` सरणी लेता है और लौटाता है और **उसी आकार को लौटाना चाहिए**; बिंदुओं की संख्या बदलने से रेंडरिंग बिगड़ जाती है। `apply_function` से इसका अंतर "पूरा बिंदु ब्लॉक एक साथ" बनाम "प्रति-बिंदु कॉलबैक" है — पूरी वस्तु के स्केलिंग/अनुवाद के लिए पूर्व अधिक सहज है, और हर बिंदु की स्थिति से गणना के लिए उत्तरार्ध। "कस्टम रूपांतरण" के लिए पहले तैयार मेथड `scale` / `stretch` को प्राथमिकता दें।

### repeat / reverse_points

```python
def repeat(count: int) -> Self
def reverse_points() -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `count` | `int` | — | वर्टेक्स अनुक्रम कितनी बार दोहराया जाता है (केवल `repeat`) |

> **लौटाता है**: self. `repeat(n)` वर्टेक्स अनुक्रम को जैसा है वैसा n बार कॉपी करता है — **रूप अपरिवर्तित रहता है** जबकि बिंदु संख्या दोगुनी हो जाती है, जिससे कुछ ट्रांज़िशन एनिमेशन अधिक सहज हो सकते हैं; `reverse_points()` पथ के आरंभ और अंत की अदला-बदली करता है (आमतौर पर रूप भी अपरिवर्तित रहता है, लेकिन `get_start` / `point_from_proportion` सब उलट जाते हैं)। दोनों पूरे फ़ैमिली ट्री पर काम करते हैं।

#### उदाहरण: `reverse_points` दिशा पलटता है, `repeat` बिंदु संख्या दोगुनी करता है

एक खुला चाप: एक लाल बिंदु पथ के 25% बिंदु को चिह्नित करता है, और `reverse_points()` के बाद दिशा पलटने से यह चाप के दूसरे सिरे पर कूद जाता है; फिर `repeat(2)` बिंदु संख्या 32 से 64 कर देता है।

```python
from real_time_manim import Scene, Arc, Dot, \
    YELLOW, RED, TAU
from real_time_manim.vulkan_bind import MLWindow, Wait

class RepeatRevDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM विंडो बनाएँ
        win.scene = self   #manim विंडो "self" को RTM विंडो "win" से बाइंड करें
        arc = Arc(radius=1.5, start_angle=0, angle=TAU * 0.7, color=YELLOW)   #एक खुला चाप: आरंभ और अंत स्पष्ट रूप से अलग
        mark = Dot(color=RED, radius=0.09).move_to(arc.point_from_proportion(0.25))   #पथ के 25% पर एक मार्कर
        self.add(arc, mark)   #दृश्य में जोड़ें
        arc.reverse_points()   #पथ की दिशा उलटें: आरंभ और अंत बदल जाते हैं (चाप का रूप अपरिवर्तित रहता है)
        win.play(mark.animate.move_to(arc.point_from_proportion(0.25)), run_time=0.5)   #दिशा बदलने के साथ 25% बिंदु दूसरे सिरे पर कूद जाता है
        print("points before repeat =", len(arc.points))   #उलटने के बाद बिंदु संख्या
        arc.repeat(2)   #वर्टेक्स अनुक्रम दो बार दोहराएँ: रूप अपरिवर्तित रहता है
        print("points after repeat =", len(arc.points))   #दोगुना
        win.play(Wait(0.5))   #0.5 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: 252° के पीले चाप पर, लाल बिंदु "आरंभ से 25% दूर" वाली स्थिति को चिह्नित करता है (चाप का ऊपरी-दायाँ भाग)। `reverse_points()` पथ के आरंभ और अंत की अदला-बदली करता है — चाप का आकार बिल्कुल नहीं बदलता, लेकिन "25%" अब **नए आरंभ** (पुराने अंत) से गिना जाता है, इसलिए लाल बिंदु चाप के निचले-बाएँ भाग पर कूद जाता है: दिशा परिवर्तन का दृश्य प्रमाण। फिर `repeat(2)` वर्टेक्स अनुक्रम को जैसा है वैसा फिर से चिपका देता है, चाप समान दिखता है, और कंसोल बिंदु संख्या 32 से 64 होना प्रिंट करता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-repeat_rev.mp4" controls width="560"></video>

> नोट: `repeat` / `reverse_points` **बिंदु अनुक्रम** बदलते हैं, रूप नहीं, इसलिए चित्र बदलने की अपेक्षा न करें (उदाहरण इसे बिंदु संख्या और बिंदु की स्थिति प्रिंट करके सत्यापित करते हैं)। उलटने के बाद `get_start()` / `get_end()` की अदला-बदली हो जाती है, और पथ की दिशा पर निर्भर `point_from_proportion` / `proportion_from_point` सभी नई दिशा के साथ गणना करते हैं; `repeat` के बाद `point_from_proportion` को दिए जाने वाले अनुपात का अर्थ भी बदल जाता है (पथ अब दोगुना है), इसलिए पुराने अनुपातों को एंकर के रूप में उपयोग न करते रहने का ध्यान रखें।

---

इन्हें भी देखें: [स्केलिंग, घूर्णन और स्ट्रेचिंग](04-Scaling-Rotation-and-Stretching.md) | [मापन](03-Measurement.md)