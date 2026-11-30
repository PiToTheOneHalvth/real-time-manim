# स्केलिंग, रोटेशन और स्ट्रेचिंग

किसी ऑब्जेक्ट को समान रूप से स्केल करें, उसे घुमाएँ, उसका दर्पण बनाएँ और उसे एक आयाम के साथ स्ट्रेच करें। नीचे दी गई सभी विधियाँ `self` लौटाती हैं और इन्हें चेन किया जा सकता है।

## पैरामीटर

### scale

```python
def scale(scale_factor: float, *, about_point: Point3DLike | None = None,
          about_edge: Vector3DLike | None = None) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `scale_factor` | `float` | — | स्केलिंग फ़ैक्टर। छोटा करने के लिए `0<\|a\|<1` **स्वीकार करता है**, बड़ा करने के लिए `>1`, और **ऋणात्मक मान फ्लिप करता है** |
| `about_point` | बिंदु या `None` (कीवर्ड) | `None` | किस बिंदु के चारों ओर स्केल करना है; `None` स्वयं के केंद्र का उपयोग करता है |
| `about_edge` | सदिश या `None` (कीवर्ड) | `None` | किस किनारे के चारों ओर स्केल करना है (उदा. `DOWN` निचले किनारे को स्थिर रखता है) |

> **रिटर्न**: `self`. `about_point` / `about_edge` **कीवर्ड द्वारा ही पास करना होगा**; जब दोनों दिए जाएँ, तो `about_point` प्राथमिकता लेता है।

#### उदाहरण: `scale` के लिए तीन पिवट

नीला वर्ग पहले अपने ही केंद्र के चारों ओर 1.6× बड़ा किया जाता है, फिर एक लाल बिंदु के चारों ओर छोटा किया जाता है (बिंदु अपनी जगह रहता है), और अंत में निचले किनारे के चारों ओर बड़ा किया जाता है (निचला किनारा स्थिर रहता है)।

```python
from real_time_manim import Scene, Square, Dot, \
    BLUE, RED, UP, DOWN, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScaleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        sq = Square(color=BLUE, side_length=1.6, fill_opacity=0.5)   # नीला वर्ग
        anchor = Dot(color=RED, radius=0.08).move_to(RIGHT * 2.5)   # स्केलिंग पिवट के लिए मार्कर
        self.add(sq, anchor)   # उन्हें दृश्य में जोड़ें
        win.play(sq.animate.scale(1.6), run_time=0.6)   # डिफ़ॉल्ट रूप से अपने केंद्र के चारों ओर बड़ा करता है
        win.play(sq.animate.scale(0.6, about_point=RIGHT * 2.5), run_time=0.6)   # लाल बिंदु के चारों ओर स्केल करें: बिंदु की स्थिति अपरिवर्तित रहती है
        win.play(sq.animate.scale(1.8, about_edge=DOWN), run_time=0.6)   # निचले किनारे के चारों ओर स्केल करें: निचला किनारा स्थिर रहता है
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: नीला वर्ग तीन चरणों में स्केल किया जाता है, और लाल बिंदु "पिवट" के लिए दृश्य मार्कर है।

- पहला चरण कोई आर्ग्युमेंट नहीं जोड़ता और **अपने ही केंद्र** के चारों ओर 1.6× बड़ा करता है।
- दूसरा, `about_point=RIGHT * 2.5`, लाल बिंदु के चारों ओर 0.6× छोटा करता है — बिंदु कभी नहीं हिलता और वर्ग उसकी ओर सिकुड़ता है।
- तीसरा, `about_edge=DOWN`, निचले किनारे के चारों ओर 1.8× बड़ा करता है, इसलिए निचला किनारा स्थिर रहता है और वर्ग ऊपर की ओर बढ़ता है।

तीनों पिवट के बीच का अंतर स्क्रीन पर स्पष्ट है।

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-scale.mp4" controls width="560"></video>

> नोट: ऋणात्मक `scale_factor` "स्केल + फ्लिप" करता है, प्रभावी रूप से ऋणात्मक दिशा में स्केल करता है; सामान्यतः यदि आप फ्लिप चाहते हैं तो `flip` अधिक सीधा है। `scale` एक शुद्ध ज्यामितीय ट्रांसफ़ॉर्म है, इसलिए स्ट्रोक की चौड़ाई इसके साथ **मोटी नहीं** होती (लाइन की चौड़ाई भी स्केल करनी हो तो `scale_stroke` जैसा कुछ उपयोग करें या बाद में `stroke_width` समायोजित करें)।

### rotate / rotate_about_origin

```python
def rotate(angle: float, axis: Vector3DLike = OUT, *,
           about_point: Point3DLike | None = None,
           about_edge: Vector3DLike | None = None,
           **kwargs: Any) -> Self
def rotate_about_origin(angle: float, axis: Vector3DLike = OUT) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `angle` | `float` | — | रेडियन। **स्वीकार करता है** `PI / 2`, `90 * DEGREES` (दोनों समतुल्य हैं) |
| `axis` | सदिश | `OUT` | रोटेशन-अक्ष की दिशा; समतल में 2D रोटेशन डिफ़ॉल्ट `OUT` का उपयोग करता है, और **3D रोटेशन** के लिए ही अक्ष बदलते हैं |
| `about_point` | बिंदु या `None` (कीवर्ड) | `None` | किस बिंदु के चारों ओर घुमाना है; `None` स्वयं के केंद्र का उपयोग करता है |
| `about_edge` | सदिश या `None` (कीवर्ड) | `None` | किस किनारे के चारों ओर घुमाना है |
| `**kwargs` | `Any` | — | बेस `Mobject.rotate` इन कीवर्ड्स को अनदेखा करता है; लेकिन `Square`/`Circle` जैसी वास्तविक क्लासें `VMobject.rotate` से गुज़रती हैं, जिसमें **`**kwargs` पैरामीटर नहीं है**, इसलिए एक अतिरिक्त kwarg तुरंत `TypeError` उठाता है |

> **रिटर्न**: `self`. `rotate_about_origin(angle, axis)` `rotate(angle, axis, about_point=ORIGIN)` के समतुल्य है — स्वयं के केंद्र के बजाय **दृश्य के मूल बिंदु** के चारों ओर घुमाता है।

#### उदाहरण: `rotate` और `Rotate` एनिमेशन के बीच अंतर

आयत पहले `animate.rotate` के साथ 90° घूमता है (ध्यान दें यह इंटरपोलेशन है, सतत घुमाव नहीं), फिर दिए गए बिंदु के चारों ओर 60° घूमता है, फिर `Rotate` एनिमेशन के साथ 180° लगातार घूमता है, और अंत में `rotate_about_origin` के साथ मूल बिंदु के चारों ओर 90° घूमता है।

```python
from real_time_manim import Scene, Rectangle, \
    GREEN, UP, LEFT, DEGREES, FadeIn, Rotate
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        rect = Rectangle(width=2.4, height=1.0, color=GREEN, fill_opacity=0.5)   # एक आयत: घूमते समय देखना आसान है
        self.add(rect)   # इसे दृश्य में जोड़ें
        win.play(rect.animate.rotate(90 * DEGREES), run_time=0.6)   # अपने केंद्र के चारों ओर 90° घुमाएँ (रेडियन = 90*DEGREES)
        win.play(rect.animate.rotate(60 * DEGREES, about_point=LEFT * 2), run_time=0.6)   # दिए गए बिंदु के चारों ओर घुमाएँ
        win.play(Rotate(rect, angle=180 * DEGREES), run_time=0.8)   # "animate.rotate" केवल इंटरपोलेट करता है; सतत घुमाव के लिए Rotate एनिमेशन उपयोग करें
        win.play(rect.animate.rotate_about_origin(90 * DEGREES), run_time=0.6)   # दृश्य के मूल बिंदु (0, 0, 0) के चारों ओर घुमाएँ
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: हरा आयत चार चरणों से गुज़रता है।

- `animate.rotate(90°)` अपने केंद्र के चारों ओर घुमाता है (स्क्रीन पर जो दिखता है वह "फ़ेड-अक्रॉस" इंटरपोलेशन है, जिसमें मध्यवर्ती फ़्रेम दबे हुए होते हैं, गति के माध्यम से घुमाव नहीं!)।
- `about_point=LEFT * 2` इसे बाईं ओर के बिंदु के चारों ओर 60° घुमाता है, जिससे एक पंखा जैसा क्षेत्र बनता है।
- `Rotate(rect, angle=180°)` एक **एनिमेशन क्लास** है, और यह स्क्रीन पर आधे वृत्त तक लगातार घूमता है।
- अंत में `rotate_about_origin(90°)` इसे फ़्रेम के मध्य में मूल बिंदु के चारों ओर 90° घुमाता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-rotate.mp4" controls width="560"></video>

> नोट: `.animate.rotate(...)` केवल **घुमाए गए स्थिति तक इंटरपोलेट करता है** (बिंदु-से-बिंदु रैखिक संक्रमण, जिसमें मध्यवर्ती फ़्रेम समाहित होते हैं), यह कोण के अनुसार लगातार नहीं घुमाता; वास्तविक घुमाव के लिए `Rotate` / `Rotating` एनिमेशन क्लासें उपयोग करें। `axis` एक 3D पैरामीटर है, और 2D में इसे बदलने का आमतौर पर कोई दृश्य प्रभाव नहीं होता (एक अपवाद `RIGHT` अक्ष के चारों ओर 180° है, जो ऊपर-नीचे दर्पण के बराबर है, `flip` देखें)।

### flip

```python
def flip(axis: Vector3DLike = UP, *, about_point: Point3DLike | None = None,
         about_edge: Vector3DLike | None = None) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `axis` | सदिश | `UP` | दर्पण अक्ष (इसके चारों ओर 180° घुमाएँ)। `UP` (ऊर्ध्वाधर अक्ष) = **बाएँ-दाएँ** दर्पण, `RIGHT` (क्षैतिज अक्ष) = **ऊपर-नीचे** दर्पण — उलटा लग सकता है |
| `about_point` | बिंदु या `None` (कीवर्ड) | `None` | दर्पण पिवट; `None` स्वयं के केंद्र का उपयोग करता है |
| `about_edge` | सदिश या `None` (कीवर्ड) | `None` | दर्पण पिवट किनारा |

> **रिटर्न**: `self`. कार्यान्वयन बस `rotate(PI, axis, ...)` है — `axis` के चारों ओर 180° घुमाएँ, इसलिए `axis` **रोटेशन अक्ष** है, "फ्लिप करने वाला किनारा" नहीं।

#### उदाहरण: `flip` के दो अक्षों की दिशा

दाईं ओर ऊँची और बाईं ओर नीची एक रेखा: `axis=UP` इसे बाएँ-ऊँचा/दाएँ-नीचा (बाएँ-दाएँ दर्पण) बना देता है, फिर `axis=RIGHT, about_point=RIGHT * 2` इसे वापस दाएँ-ऊँचा/बाएँ-नीचा (दाईं ओर के पिवट के चारों ओर ऊपर-नीचे दर्पण) कर देता है।

```python
from real_time_manim import Scene, Line, \
    YELLOW, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlipDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        s = Line(LEFT * 2, RIGHT * 2 + UP * 1.2, color=YELLOW)   # दाईं ओर ऊँची और बाईं ओर नीची रेखा: दर्पण देखना आसान है
        self.add(s)   # इसे दृश्य में जोड़ें
        win.play(s.animate.flip(axis=UP), run_time=0.6)   # ऊर्ध्वाधर अक्ष के चारों ओर 180° घुमाएँ = बाएँ-दाएँ दर्पण
        win.play(s.animate.flip(axis=RIGHT, about_point=RIGHT * 2), run_time=0.6)   # क्षैतिज अक्ष के चारों ओर 180° घुमाएँ = ऊपर-नीचे दर्पण, पिवट दाईं ओर
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: दाईं ओर ऊँची और बाईं ओर नीची एक पीली रेखा "तीर" की तरह काम करती है — `flip(axis=UP)` इसे ऊर्ध्वाधर अक्ष के चारों ओर 180° फ्लिप करता है और रेखा बाएँ-ऊँची/दाएँ-नीची हो जाती है (**बाएँ-दाएँ** की अदला-बदली); फिर `flip(axis=RIGHT, about_point=RIGHT * 2)` इसे क्षैतिज अक्ष के चारों ओर 180° फ्लिप करता है, पिवट दाईं ओर है, इसलिए रेखा वापस दाएँ-ऊँची/बाएँ-नीची हो जाती है, लेकिन पूरी रेखा दाईं ओर खिसक जाती है क्योंकि पिवट दाईं ओर है। दोनों चरण "अक्ष ही रोटेशन अक्ष है" को स्पष्ट कर देते हैं।

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-flip.mp4" controls width="560"></video>

> नोट: `axis=UP` **बाएँ-दाएँ** दर्पण है और `axis=RIGHT` **ऊपर-नीचे** दर्पण है — इसे ऐसे न पढ़ें कि "`axis` जिस किनारे की ओर इंगित करता है वही फ्लिप होता है"; यह रोटेशन अक्ष है (ऊर्ध्वाधर अक्ष के चारों ओर आधा चक्कर स्वाभाविक रूप से बाएँ और दाएँ की अदला-बदली करता है)। टेक्स्ट को प्रतिबिंब देना है (उसे लंबवत फ्लिप करना है) तो `flip(axis=RIGHT)` उपयोग करें।

### stretch / stretch_about_point

```python
def stretch(factor: float, dim: int, *, about_point: Point3DLike | None = None,
            about_edge: Vector3DLike | None = None) -> Self
def stretch_about_point(factor: float, dim: int, point: Point3DLike) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `factor` | `float` | — | उस दिशा में स्ट्रेच फ़ैक्टर (आस्पेक्ट अनुपात नहीं बचाता) |
| `dim` | `int` | — | **केवल** `0`=x, `1`=y, `2`=z |
| `about_point` | बिंदु या `None` (कीवर्ड) | `None` | संदर्भ बिंदु; `None` स्वयं के केंद्र का उपयोग करता है |
| `about_edge` | सदिश या `None` (कीवर्ड) | `None` | संदर्भ किनारा |
| `point` | बिंदु | — | केवल `stretch_about_point`: वह बिंदु जो स्थिर रहता है (स्थितीय-आर्ग्युमेंट रूप) |

> **रिटर्न**: `self`. `stretch_about_point(factor, dim, point)` `stretch(factor, dim, about_point=point)` का स्थितीय-आर्ग्युमेंट रूप है। यही `stretch_to_fit_width` जैसी विधियों के पीछे है।

#### उदाहरण: `stretch` के साथ एक-आयामी स्ट्रेचिंग

बैंगनी वर्ग पहले क्षैतिज रूप से 2.2× स्ट्रेच किया जाता है, फिर मूल बिंदु के चारों ओर लंबवत रूप से आधा दबाया जाता है, और अंत में `stretch_about_point` के साथ दाईं ओर स्ट्रेच किया जाता है, बायाँ सिरा स्थिर रखते हुए।

```python
from real_time_manim import Scene, Square, \
    PURPLE, UP, DOWN, ORIGIN
from real_time_manim.vulkan_bind import MLWindow, Wait

class StretchDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        sq = Square(color=PURPLE, side_length=1.4, fill_opacity=0.5)   # बैंगनी वर्ग
        self.add(sq)   # इसे दृश्य में जोड़ें
        win.play(sq.animate.stretch(2.2, 0), run_time=0.6)   # केवल क्षैतिज रूप से स्ट्रेच करें: dim=0
        win.play(sq.animate.stretch(0.5, 1, about_point=ORIGIN), run_time=0.6)   # dim=1 दबाएँ, मूल बिंदु के चारों ओर
        win.play(sq.animate.stretch_about_point(1.8, 0, sq.get_left()), run_time=0.6)   # दाईं ओर स्ट्रेच करें, बायाँ सिरा स्थिर
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: बैंगनी वर्ग को एक बार में एक आयाम में स्ट्रेच किया जाता है — `stretch(2.2, 0)` केवल x में 2.2× बड़ा करता है (एक सपाट पट्टी बन जाता है); `stretch(0.5, 1, about_point=ORIGIN)` इसे y में आधा दबा देता है, **मूल बिंदु** को पिवट बनाकर (वर्ग का निचला किनारा ऊपर आ जाता है); `stretch_about_point(1.8, 0, sq.get_left())` बाएँ किनारे को स्थिर बिंदु बनाकर दाईं ओर स्ट्रेच करता है, जिससे वर्ग का बायाँ सिरा उसी स्थान पर स्थिर रहता है। पूरे समय केवल एक आयाम हिलता है और दूसरा पूरी तरह स्थिर रहता है — यही `scale` से मूलभूत अंतर है।

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-stretch.mp4" controls width="560"></video>

> नोट: `stretch` **आस्पेक्ट अनुपात नहीं बचाता**, `scale` बचाता है; "चौड़ाई 5 हो जाए" जैसे लक्ष्य-आकार समायोजनों के लिए `stretch_to_fit_width` / `scale_to_fit_width` उपयोग करें (देखें [04b-स्केलिंग, रोटेशन और स्ट्रेचिंग (एडवांस्ड)](04b-Scaling-Rotation-and-Stretching-Advanced.md))। `dim` एक निरपेक्ष अक्ष (`0`/`1`/`2`) है, इसलिए घुमाए गए ऑब्जेक्ट को स्ट्रेच करने पर भी खिंचाव विश्व-निर्देशांक अक्ष के साथ होता है और वह विकृत हो जाता है।

---

इन्हें भी देखें: [स्केलिंग, रोटेशन और स्ट्रेचिंग (एडवांस्ड)](04b-Scaling-Rotation-and-Stretching-Advanced.md) · [पोज़िशनिंग](02-Positioning.md)