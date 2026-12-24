# शैली और रंग (Mobject स्तर)

`Mobject` स्वयं जो शैली प्रवेश-बिंदु प्रदान करता है; `set_fill` / `set_stroke` / `set_opacity` `VMobject` पर परिभाषित हैं, देखें [04 आकृतियाँ और टेक्स्ट](../04-आकार-और-पाठ/07-VMobject-शैलियाँ-1-फ़िल-स्ट्रोक-और-पूर्ण-ऑब्जेक्ट-शैली.md)। नीचे दी गई सभी विधियाँ `self` लौटाती हैं।

## पैरामीटर

### set_color

```python
def set_color(color: ParsableManimColor = PURE_YELLOW, alpha: Any = None,
              family: bool = True) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `color` | color string / `ManimColor` | `PURE_YELLOW` | **आप पास कर सकते हैं** `"red"`, `"#ff0000"`, `RED`, `ManimColor("#83c167")` |
| `alpha` | any | `None` | केवल `Mobject` बेस-क्लास सिग्नेचर में मौजूद है; `VMobject.set_color` **में ऐसा कोई पैरामीटर नहीं है**, इसलिए इसे किसी वेक्टर ऑब्जेक्ट में पास करने पर सीधे `TypeError` उठता है |
| `family` | `bool` | `True` | `False` केवल इसके स्वयं के गुण बदलता है और सबमब्जेक्ट्स में **पुनरावर्तन नहीं करता** |

> **लौटाता है**: self. डिफ़ॉल्ट रूप से यह सभी सबमब्जेक्ट्स में पुनरावर्तन करता है; `color=` `self.color` को भी अपडेट करता है (जिसका उपयोग बाद में `to_original_color` रीसेट करने के लिए करता है)।

#### उदाहरण: `set_color` का `family`

एक बड़े नीले वर्ग के अंदर नेस्टेड एक छोटा पीला वर्ग (एक सबमब्जेक्ट): `set_color(ORANGE)` डिफ़ॉल्ट रूप से सबमब्जेक्ट्स सहित पूरे समूह को बदलता है; `set_color(GREEN, family=False)` केवल समूह के स्वयं के गुण बदलता है — सबमब्जेक्ट नारंगी रहता है (समूह स्वयं नहीं बनाया जाता, इसलिए चित्र नहीं बदलता)।

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetColorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #मैनिम विंडो जिसका नाम "self" है को RTM विंडो जिसका नाम "win" है से बाँधें
        sq = Square(color=BLUE, side_length=2.2, fill_opacity=0.7)   #नीला वर्ग
        kid = Square(color=YELLOW, side_length=0.8, fill_opacity=0.9)   #छोटा पीला वर्ग
        g = Group(sq, kid)   #छोटे वर्ग को सबमब्जेक्ट के रूप में समूह में डालें
        self.add(g)   #दृश्य में जोड़ें
        win.play(g.animate.set_color(ORANGE), run_time=1.2)   #डिफ़ॉल्ट family=True: सबमब्जेक्ट्स सहित पूरा समूह बदलें
        win.play(g.animate.set_color(GREEN, family=False), run_time=1.2)   #family=False: केवल समूह के स्वयं के गुण बदलें
        print("sq =", sq.get_color(), "| kid =", kid.get_color())   #सबमब्जेक्ट नारंगी रहता है: family=False नीचे तक प्रसारित नहीं होता
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: "छोटे वर्ग के चारों ओर बड़ा वर्ग" के साथ, पहला `set_color(ORANGE)` डिफ़ॉल्ट `family=True` का उपयोग करता है और पूरा समूह नीले से नारंगी हो जाता है (छोटा वर्ग भी); दूसरा `set_color(GREEN, family=False)` केवल `Group` के स्वयं के रंग गुण को हरा करता है — लेकिन कंटेनर स्वयं नहीं बनाया जाता, इसलिए स्क्रीन पर कोई भी वर्ग नहीं हिलता, और कंसोल `sq = #FF862F | kid = #FF862F` प्रिंट करता है, जो सिद्ध करता है कि सबमब्जेक्ट नारंगी रहा और `family=False` परिवर्तन नीचे तक प्रसारित नहीं हुआ।

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-set_color.mp4" controls width="560"></video>

> नोट: `alpha` पैरामीटर केवल `Mobject` बेस-क्लास सिग्नेचर में मौजूद है, `VMobject.set_color` **में कोई नहीं है** — किसी वर्ग में `set_color(RED, alpha=0.5)` पास करने पर सीधे `TypeError` उठता है (0.21 पर परीक्षण किया गया)। अपारदर्शिता बदलने के लिए, `set_fill(opacity=...)` / `fade_to` का उपयोग करें। किसी कंटेनर (`Group`) पर `family=False` का उपयोग करना मूल रूप से कोई बदलाव नहीं है — जो आपने बदला वह ड्राइंग का हिस्सा नहीं है।

### set_color_by_gradient / set_submobject_colors_by_gradient / रेडियल ग्रेडिएंट

```python
def set_color_by_gradient(*colors: ParsableManimColor) -> Self
def set_submobject_colors_by_gradient(*colors: ParsableManimColor) -> Self
def set_colors_by_radial_gradient(center: Point3DLike | None = None, radius: float = 1,
                                  inner_color: ParsableManimColor = WHITE,
                                  outer_color: ParsableManimColor = BLACK) -> Self
def set_submobject_colors_by_radial_gradient(center=None, radius=1,
                                             inner_color=WHITE, outer_color=BLACK) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*colors` | colors | — | रैखिक ग्रेडिएंट के अंतिम रंग, कम से कम 1, सामान्यतः 2–3 |
| `center` | point or `None` | `None` | ग्रेडिएंट का केंद्र; `None` इसके अपने केंद्र का उपयोग करता है (केवल रेडियल) |
| `radius` | `float` | `1` | वह दूरी जिस पर बाहरी रंग पहुँचता है (केवल रेडियल) |
| `inner_color` / `outer_color` | colors | `WHITE` / `BLACK` | रेडियल ग्रेडिएंट का आंतरिक / बाहरी रंग |

> **लौटाता है**: self. दोनों `set_*` संस्करण **वर्टिसेस वाले वंशजों** के बीच ठोस रंग वितरित करते हैं, क्रम से या दूरी से — रंग **प्रति-ऑब्जेक्ट** है, किसी एकल आकृति के अंदर वास्तविक ग्रेडिएंट नहीं। `set_color_by_gradient` आंतरिक रूप से `set_submobject_colors_by_gradient` को कॉल करता है; दोनों रेडियल विधियों के लिए भी वही।

#### उदाहरण: रैखिक और रेडियल ग्रेडिएंट

छोटी आकृतियों की चार पंक्तियाँ, प्रत्येक में एक विधि: रैखिक ग्रेडिएंट (नीला→लाल, हरा→बैंगनी) और रेडियल ग्रेडिएंट (अंदर सफ़ेद / बाहर नीला, अंदर पीला / बाहर लाल) — प्रत्येक पंक्ति अपने रंग सबमब्जेक्ट्स के क्रम या केंद्र से दूरी से लेती है।

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #मैनिम विंडो जिसका नाम "self" है को RTM विंडो जिसका नाम "win" है से बाँधें
        r1 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   #चार वर्गों की एक पंक्ति
        r1.arrange(RIGHT, buff=0.25).shift(UP * 2.2)
        self.add(r1)   #दृश्य में जोड़ें
        win.play(r1.animate.set_color_by_gradient(BLUE, RED), run_time=1.0)   #समूह में ग्रेडिएंट: चारों वर्ग बारी-बारी से बीच के रंग लेते हैं
        r2 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   #दूसरी पंक्ति
        r2.arrange(RIGHT, buff=0.25).shift(UP * 0.7)
        self.add(r2)   #दृश्य में जोड़ें
        win.play(r2.animate.set_submobject_colors_by_gradient(GREEN, PURPLE), run_time=1.0)   #सबमब्जेक्ट्स को सीधे एक-एक करके रंगें (एक समतुल्य कार्यान्वयन)
        r3 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   #तीसरी पंक्ति: अलग-अलग आकार के वृत्त
        r3.arrange(RIGHT, buff=0.35).shift(DOWN * 1.0)
        self.add(r3)   #दृश्य में जोड़ें
        win.play(r3.animate.set_colors_by_radial_gradient(radius=1.6, inner_color=WHITE, outer_color=BLUE), run_time=1.0)   #रेडियल: केंद्र से दूरी से रंग लिए जाते हैं
        r4 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   #चौथी पंक्ति
        r4.arrange(RIGHT, buff=0.35).shift(DOWN * 2.4)
        self.add(r4)   #दृश्य में जोड़ें
        win.play(r4.animate.set_submobject_colors_by_radial_gradient(radius=1.6, inner_color=YELLOW, outer_color=RED), run_time=1.0)   #ऊपर जैसा ही
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: छोटी आकृतियों की चार पंक्तियाँ ग्रेडिएंट चौकड़ी प्रदर्शित करती हैं। पहली पंक्ति के चार वर्ग `set_color_by_gradient(BLUE, RED)` बाएँ से दाएँ नीले से लाल तक के बीच के रंग लेते हैं (मापा गया `#58C4DD → #8EA3AF → #C58282 → #FC6255`); दूसरी पंक्ति बिल्कुल वही परिणाम पाने के लिए `set_submobject_colors_by_gradient` का उपयोग करती है — पूर्व आंतरिक रूप से बाद वाले को कॉल करता है। तीसरी पंक्ति के अलग-अलग आकार के तीन वृत्त `set_colors_by_radial_gradient` का उपयोग करते हैं, प्रत्येक सबमब्जेक्ट की **केंद्र से दूरी** के अनुसार अंदर सफ़ेद और बाहर नीले के बीच रंग लेते हैं (बीच का वृत्त सबसे सफ़ेद है); चौथी पंक्ति मेल खाता `set_submobject_colors_by_radial_gradient` संस्करण है, अंदर पीला और बाहर लाल।

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-gradient.mp4" controls width="560"></video>

> नोट: यह **प्रति सबमब्जेक्ट** ठोस रंग वितरित करता है, किसी एकल आकृति के अंदर वास्तविक ग्रेडिएंट नहीं — समूह में केवल एक सबमब्जेक्ट होने पर आप एक ही ठोस रंग देखते हैं। **एक आकृति के अंदर** ग्रेडिएंट बनाने के लिए, `set_fill(color1, opacity).set_style(...)` से आगे कुछ उपयोग करें (एक `VMobject` के प्रति-वर्टेक्स रंग) या टेक्सचर/पैटर्न फ़िल पर स्विच करें; `Mobject` परत इनमें से कुछ भी प्रदान नहीं करती। `radius` / `center` केवल रेडियल संस्करणों के लिए मायने रखते हैं।

### fade_to / fade

```python
def fade_to(color: ParsableManimColor, alpha: float, family: bool = True) -> Self
def fade(darkness: float = 0.5, family: bool = True) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `color` | color | — | लक्ष्य रंग (केवल `fade_to`) |
| `alpha` | `float` | — | मिश्रण अनुपात 0–1 (केवल `fade_to`) |
| `darkness` | `float` | `0.5` | कितना गहरा / फीका (केवल `fade`) |
| `family` | `bool` | `True` | सबमब्जेक्ट्स में पुनरावर्तन करना है या नहीं |

> **लौटाता है**: self. `fade_to` रंग को `alpha` अनुपात से लक्ष्य की ओर मिलाता है (`alpha=0.7` = सात दसवाँ नया रंग); `fade` का वास्तविक तर्क `VMobject.fade` में है — **यह रंग नहीं, अपारदर्शिता बदलता है** — और वेक्टर ऑब्जेक्ट्स पर काम करता है लेकिन साधारण `Mobject` पर नहीं।

#### उदाहरण: `fade_to` मिश्रण और `fade` फीका करना

दो नीले वर्ग: बाएँ वाले का `fade_to(RED, 0.7)` इसे लाल की ओर मिलाता है; दाएँ वाले का `fade(darkness=0.6)` इसे फीका करता है (`get_color` अभी भी नीला है)।

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #मैनिम विंडो जिसका नाम "self" है को RTM विंडो जिसका नाम "win" है से बाँधें
        f1 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(LEFT * 2.5)   #बायाँ: रंग मिलाएँ
        f2 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(RIGHT * 2.5)   #दायाँ: फीका करें
        self.add(f1, f2)   #दृश्य में जोड़ें
        win.play(f1.animate.fade_to(RED, 0.7), run_time=1.2)   #70% लाल की ओर मिलाएँ
        win.play(f2.animate.fade(darkness=0.6), run_time=1.2)   #वेक्टर ऑब्जेक्ट को 60% फीका करें
        print("f1 =", f1.get_color(), "| f2 =", f2.get_color())   #रंग पढ़कर सत्यापित करें
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: दो समान नीले वर्ग, प्रत्येक में एक विधि। बाएँ वाले का `fade_to(RED, 0.7)` रंग को 70% लाल की ओर मिलाता है, `#CA7F7D` प्रिंट करता है (लगभग सात भाग लाल, तीन भाग नीला); दाएँ वाले का `fade(darkness=0.6)` वर्ग को स्पष्ट रूप से फीका करता है, लेकिन `get_color` अभी भी **नीला** `#58C4DD` पढ़ता है — क्योंकि `VMobject.fade` अपारदर्शिता चैनल समायोजित करता है और रंग गुण को अकेला छोड़ देता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-fade.mp4" controls width="560"></video>

> नोट: `fade_to` रंग बदलता है जबकि `fade` अपारदर्शिता बदलता है — वे सममित नहीं हैं, इसलिए उन्हें मिलाएँ नहीं; फ़ेड-आउट एनीमेशन के लिए सीधे `FadeOut` का उपयोग करें। `darkness` जितना बड़ा होगा, उतना फीका (`1.0` = पूरी तरह गायब); स्ट्रोक/फ़िल रंग की धारणा न रखने वाले साधारण `Mobject` के लिए, `fade` एक नो-ऑप है।

### get_color / match_color / to_original_color

```python
def get_color() -> ManimColor
def match_color(mobject: Mobject) -> Self
def to_original_color() -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | संदर्भ ऑब्जेक्ट (केवल `match_color`) |

> **लौटाता है**: `get_color` एक `ManimColor` लौटाता है, अन्य दो self लौटाते हैं। `match_color` `self.color` और रंग दोनों को संदर्भ ऑब्जेक्ट के रंग पर सेट करता है (**पुराना `self.color` भी अधिलेखित हो जाता है**); `to_original_color` `self.color` को पूरे परिवार पर वापस नीचे धकेलता है — इसका वास्तविक उपयोग `Text` जैसे ऑब्जेक्ट्स के **प्रति-सबमब्जेक्ट** रंगों को साफ़ करना है।

#### उदाहरण: सबमब्जेक्ट रंगों को पढ़ना, कॉपी करना और साफ़ करना

एक लाल वर्ग हरे वर्ग के रंग को `match_color` करता है; एक सफ़ेद टेक्स्ट के केवल पहले दो अक्षर लाल रंगे हैं, और `to_original_color()` ग्लिफ़्स के व्यक्तिगत रंगों को एक बार में साफ़ कर देता है।

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #मैनिम विंडो जिसका नाम "self" है को RTM विंडो जिसका नाम "win" है से बाँधें
        a = Square(color=RED, side_length=1.4).shift(LEFT * 3.0 + UP * 1.2)   #लाल वर्ग
        b = Square(color=GREEN, side_length=1.4).shift(RIGHT * 3.0 + UP * 1.2)   #हरा वर्ग
        self.add(a, b)   #दृश्य में जोड़ें
        print("a =", a.get_color())   #वर्तमान रंग पढ़ें
        win.play(a.animate.match_color(b), run_time=1.2)   #a का रंग b के रंग पर सेट करें
        print("after match: a =", a.get_color(), "b =", b.get_color())
        w = Text("color", font_size=38, color=WHITE).shift(DOWN * 1.6)   #सफ़ेद टेक्स्ट: ग्लिफ़्स को अलग-अलग रंगा जा सकता है
        w[0:2].set_color(RED)   #केवल पहले दो अक्षर लाल रंगें
        self.add(w)   #दृश्य में जोड़ें
        win.play(FadeIn(w), run_time=0.9)   #टेक्स्ट को फ़ेड इन करें
        win.play(Wait(1.0))   #देखें कि पहले दो अक्षर लाल हैं
        w.to_original_color()   #सभी जगह self.color पर रीसेट करें: ग्लिफ़्स के व्यक्तिगत रंग साफ़ हो जाते हैं
        print("after reset w =", w.get_color())   #गुण काला प्रिंट करता है (Text का रंग डिफ़ॉल्ट रूप से काला है)
        win.play(Wait(1.6))   #देखें कि सभी ग्लिफ़ बहाल हैं
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: ऊपरी पंक्ति में लाल वर्ग पहले `get_color()` से अपना रंग लाल (`#FC6255`) पढ़ता है, और `match_color(b)` के बाद यह हरे वर्ग (`#83C167`) से मेल खाता है। ध्यान दें कि यह चरण `a` के `self.color` को भी अधिलेखित करता है, इसलिए बाद में `to_original_color()` इसे फिर लाल नहीं बनाएगा।

निचली पंक्ति `to_original_color` का वास्तविक उपयोग दिखाती है: एक सफ़ेद टेक्स्ट के केवल पहले दो अक्षर लाल रंगे हैं (ग्लिफ़्स अपने स्वयं के रंगों वाले सबमब्जेक्ट्स हैं), और `to_original_color()` सभी ग्लिफ़्स को एक बार में समग्र रंग पर रीसेट कर देता है — स्क्रीन पर लाल "co" फिर सफ़ेद हो जाता है और पूरा शब्द फिर से सुसंगत हो जाता है। कंसोल पर प्रिंट हुआ `self.color` `#000000` है (`Text` का `color` गुण डिफ़ॉल्ट रूप से काला है, जो ग्लिफ़्स के सफ़ेद बनाए जाने से अलग बात है; ग्लिफ़्स का वास्तविक रंग `Text` के अपने `font_color` द्वारा प्रबंधित होता है)।

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-get_match.mp4" controls width="560"></video>

> नोट: `match_color` के बाद, `to_original_color` द्वारा पुराने रंग को बहाल करने पर भरोसा न करें — मूल अधिलेखित हो गया था; इसे बहाल करने के लिए, पहले `save_state()` करें (देखें [कॉपी करना, व्युत्पन्न करना और स्थिति](06-कॉपी-करना-व्युत्पन्न-करना-और-स्थिति.md))। `to_original_color` ऐसे मामलों के लिए है जैसे "मैंने `Text` / `MathTex` के कुछ ग्लिफ़्स को रंगा और उन्हें एक क्लिक में वापस लाना चाहता हूँ"।

### set_z_index / set_z_index_by_z_Point3D

```python
def set_z_index(z_index_value: float, family: bool = True) -> Self
def set_z_index_by_z_Point3D() -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `z_index_value` | `float` | — | कोई भी संख्या; बड़ा ऊपर होता है |
| `family` | `bool` | `True` | क्या सभी सबमब्जेक्ट्स को एक ही समय पर सेट करना है |

> **लौटाता है**: self. **रेंडर क्रम `z_index` द्वारा तय होता है, `add` के क्रम की परवाह किए बिना** (केवल समान `z_index` मान डालने के क्रम पर वापस जाते हैं); बाद वाला `z_index` को **केंद्र के z निर्देशांक** पर सेट करता है, 3D दृश्यों में दूर/पास की ऑक्लूजन के लिए।

#### उदाहरण: `set_z_index` स्टैकिंग को उलटता है

दो अतिव्यापी लाल और नीले वर्ग: डिफ़ॉल्ट रूप से बाद में जोड़ा गया नीला ऊपर होता है; `zA.set_z_index(2)` के बाद लाल उसे पीछे छोड़ देता है; फिर नीले पर `set_z(3.0)` और उसके बाद `set_z_index_by_z_Point3D()` उसके z निर्देशांक से उसका स्तर 3 पर सेट करता है, और यह फिर से लाल को ढक देता है।

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #मैनिम विंडो जिसका नाम "self" है को RTM विंडो जिसका नाम "win" है से बाँधें
        zA = Square(color=RED, side_length=2.2, fill_opacity=0.85).shift(LEFT * 2.2)   #लाल वर्ग
        zB = Square(color=BLUE, side_length=2.2, fill_opacity=0.85).shift(LEFT * 1.3)   #नीला वर्ग
        self.add(zA, zB)   #बाद में जोड़ा गया नीला ऊपर है (समान स्तर डालने के क्रम पर वापस जाते हैं)
        win.play(Wait(1.0))   #पहले डिफ़ॉल्ट स्टैकिंग देखें
        zA.set_z_index(2)   #लाल का स्तर 2 पर सेट करें: यह तुरंत ऊपरी परत पर पहुँच जाता है
        win.play(Wait(1.0))   #लाल को नीले को ढकते देखने के लिए रुकें
        zB.set_z(3.0)   #नीले को z निर्देशांक दें (2D कैनवास पर कोई दृश्य स्थिति परिवर्तन नहीं)
        zB.set_z_index_by_z_Point3D()   #नीला स्तर = केंद्र z निर्देशांक = 3: यह फिर से ढक देता है
        print("z_index:", zA.z_index, zB.z_index)   #2 3
        win.play(Wait(1.6))   #नीले को लाल को ढकते देखने के लिए रुकें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: दो अर्ध-पारदर्शी वर्ग एक ऑफ़सेट के साथ अतिव्यापी हैं; पहला `Wait` डिफ़ॉल्ट नियम दिखाता है — दोनों `z_index` 0 हैं, और **बाद में जोड़ा गया नीला ऊपर है**; फिर `zA.set_z_index(2)` लाल का स्तर तुरंत 2 पर उठा देता है, और चित्र के अगले हिस्से में लाल नीले को पीछे छोड़कर ढक देता है; अंत में नीले को z निर्देशांक के लिए `set_z(3.0)` मिलता है (2D कैनवास पर कोई दृश्य स्थिति परिवर्तन नहीं), और `set_z_index_by_z_Point3D()` इसका `z_index` केंद्र z=3 पर सेट करता है, इसलिए नीला इसे फिर से ढक देता है। कंसोल `z_index: 2 3.0` प्रिंट करता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-z_index.mp4" controls width="560"></video>

> नोट:
>
> - `set_z_index` स्तर को **तुरंत** बदलता है, बिना किसी ट्रांज़िशन के; क्रमिक स्तर परिवर्तन के लिए अपना खुद का updater लिखें।
> - केवल जब दो ऑब्जेक्ट्स का `z_index` समान होता है तब `add` का क्रम मायने रखता है, इसलिए "बाद वाला ऊपर है" समान डिफ़ॉल्ट का महज़ एक संयोग है।
> - `set_z_index_by_z_Point3D` केवल 3D दृश्य में अर्थपूर्ण है (2D में हर z 0 है)।

### add_background_rectangle (और दो पुनरावर्ती संस्करण)

```python
def add_background_rectangle(color: ParsableManimColor | None = None,
                             opacity: float = 0.75, **kwargs: Any) -> Self
def add_background_rectangle_to_submobjects(**kwargs: Any) -> Self
def add_background_rectangle_to_family_members_with_points(**kwargs: Any) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `color` | color or `None` | `None` | पृष्ठभूमि रंग |
| `opacity` | `float` | `0.75` | पृष्ठभूमि अपारदर्शिता |
| `**kwargs` | `Any` | — | `BackgroundRectangle` को पास किया जाता है (बाद वाले दो संस्करण सीधे यह सेट लेते हैं) |

> **लौटाता है**: self. बैकिंग आयत सबमब्जेक्ट सूची में जोड़ा जाता है (नीचे बनाया जाता है), जिससे व्यस्त पृष्ठभूमि पर टेक्स्ट/आकृतियाँ पढ़ना आसान हो जाता है। तीन संस्करण हैं: स्वयं को एक से बैक करें / प्रत्येक प्रत्यक्ष सबमब्जेक्ट को उसके अपने से बैक करें / परिवार के प्रत्येक सदस्य जिसमें वर्टिसेस हैं, को उसके अपने से बैक करें।

#### उदाहरण: टेक्स्ट और आकृतियों के लिए बैकड्रॉप

धारीदार पृष्ठभूमि पर सफ़ेद टेक्स्ट: `add_background_rectangle` के माध्यम से पूरे शब्द के पीछे एक ब्लॉक; अक्षर `A B` को संस्करण दो के माध्यम से अपना-अपना मिलता है; दोनों वृत्तों को संस्करण तीन के माध्यम से अपना-अपना मिलता है — व्यस्त पृष्ठभूमि पर सब कुछ पठनीय है।

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BgRectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #मैनिम विंडो जिसका नाम "self" है को RTM विंडो जिसका नाम "win" है से बाँधें
        title = Text("add_background_rectangle variants", font_size=32, color=YELLOW)
        title.to_edge(UP, buff=0.25)
        win.play(Write(title), run_time=1.0)
        bg = VGroup(*[Rectangle(width=2.0, height=6.0, color=c, fill_opacity=1.0) for c in (RED, BLUE, GREEN)])   #तीन रंगीन ऊर्ध्वाधर पट्टियाँ
        bg.arrange(RIGHT, buff=0)
        txt = Text("READABLE", font_size=44, color=WHITE).shift(UP * 1.6)   #सफ़ेद टेक्स्ट
        txt.add_background_rectangle(color=BLACK, opacity=0.95)   #इसके पीछे अर्ध-पारदर्शी काला ब्लॉक रखें
        win.play(FadeIn(bg), FadeIn(txt), run_time=1.2)   #पृष्ठभूमि और टेक्स्ट को साथ में फ़ेड इन करें
        duo = VGroup(Text("A", font_size=36), Text("B", font_size=36)).arrange(RIGHT, buff=0.9)
        duo.shift(UP * 0.1)
        duo.add_background_rectangle_to_submobjects(color=BLACK, opacity=0.95)   #प्रत्येक अक्षर को उसका अपना ब्लॉक दें
        rings = VGroup(Circle(radius=0.35), Circle(radius=0.35)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.8)
        rings.add_background_rectangle_to_family_members_with_points(color=BLACK, opacity=0.95)   #वर्टिसेस वाले प्रत्येक सदस्य को उसका अपना ब्लॉक दें
        win.play(FadeIn(duo), FadeIn(rings), run_time=1.0)   #दोनों समूहों को फ़ेड इन करें
        cap = VGroup(
            Text("1. whole text: add_background_rectangle", font_size=20, color=WHITE),
            Text("2. each letter: add_background_rectangle_to_submobjects", font_size=20, color=WHITE),
            Text("3. each member: add_background_rectangle_to_family_members_with_points", font_size=20, color=WHITE),
        ).arrange(DOWN, buff=0.06, aligned_edge=LEFT).to_edge(DOWN, buff=0.16)
        cap.add_background_rectangle(color=BLACK, opacity=0.85)
        win.play(FadeIn(cap), run_time=0.8)
        win.play(Wait(2.4))
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: सबसे ऊपर का शीर्षक पहले बताता है कि यह अनुभाग तीन `add_background_rectangle` रूपों के बारे में है; फिर तीन लाल, नीले और हरे ऊर्ध्वाधर पट्टियाँ "व्यस्त पृष्ठभूमि" के रूप में बिछाई जाती हैं, और उनके ऊपर सफ़ेद टेक्स्ट `READABLE` आता है — इसके पीछे काला ब्लॉक है (`add_background_rectangle(color=BLACK, opacity=0.95)`), इसलिए चमकीली धारियों को पार करने वाले हिस्से स्पष्ट रूप से पठनीय रहते हैं; बीच में `A B` दूसरा रूप `add_background_rectangle_to_submobjects` इस्तेमाल करता है, **प्रत्येक अक्षर** के पीछे ब्लॉक के साथ; नीचे के दोनों वृत्त तीसरा रूप `add_background_rectangle_to_family_members_with_points` इस्तेमाल करते हैं, परिवार के प्रत्येक सदस्य जिसमें वर्टिसेस हैं, को बैक करते हुए। नीचे की तीन कैप्शन पंक्तियाँ (`1.` / `2.` / `3.`) हर कॉल को उसके ऑब्जेक्ट से जोड़ती हैं, और बैकड्रॉप की भूमिका व्यस्त पृष्ठभूमि पर अग्रभूमि को उभारना है।

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-background.mp4" controls width="560"></video>

> नोट: बैकिंग आयत **ऑब्जेक्ट का एक सबमब्जेक्ट है** और उसके साथ चलता/स्केल होता है; पूरे `Text` को बैक करने से आयत **सभी ग्लिफ़्स** को लपेट लेता है, इसलिए केवल कुछ रंगीन अक्षरों को बैक करने के लिए, ग्लिफ़्स को स्लाइस करें और संस्करण दो का उपयोग करें। `opacity` डिफ़ॉल्ट 0.75 है, जो ठोस पृष्ठभूमि पर बहुत गहरा लग सकता है — आवश्यकतानुसार इसे कम करें।

---

इन्हें भी देखें: [निर्माण और कंटेनर](01-निर्माण-कंटेनर-और-add-remove.md) | [animate सिंटैक्स](07-animate-सिंटैक्स.md)
