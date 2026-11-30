# निर्माण, कंटेनर, और जोड़ें/हटाएँ (उन्नत)

वंश-वृक्ष पारगमन, थोक विशेषता सेटिंग और निर्माण हुक — ऐसे API जिन्हें आप केवल तभी उठाते हैं जब कस्टम सबक्लास या उपयोगिता फ़ंक्शन लिख रहे हों; सामान्य एनीमेशन स्क्रिप्ट को बस इतना जानना होता है कि ये मौजूद हैं।

## पैरामीटर

### get_family / family_members_with_points / split

```python
def get_family(recurse: bool = True) -> list[Mobject]
def family_members_with_points() -> list[Mobject]
def split() -> list[Mobject]
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `recurse` | `bool` | `True` | केवल OpenGL संस्करण के साथ हस्ताक्षर-समरूपता के लिए रखा गया है; कोई भी मान वैसा ही व्यवहार करता है |
| (अन्य दो कोई आर्ग्युमेंट नहीं लेते) | — | — | — |

> **रिटर्न**: `get_family` **self + सभी वंशजों** की एक सपाट सूची देता है (depth-first, डी-डुप्लिकेटेड); `family_members_with_points` केवल ऐसे ऑब्जेक्ट रखता है जो **वास्तव में वर्टिसेस के स्वामी** हैं (कंटेनर स्वयं और खाली ग्रुप हटा दिए जाते हैं); `split` "self (यदि उसमें पॉइंट हैं) + **सीधे** चिल्ड्रन" देता है, जो इंडेक्सिंग और इटरेशन का आधार है।

#### उदाहरण: तीन वंश-वृक्ष पारगमन

एक बाहरी `Group` में दो-वर्गों वाला `VGroup`, एक खाली `Group` और एक अलग वर्ग रखा है: तीनों पारगमन क्या लौटाते हैं यह स्पष्ट दिखता है, और अंत में `family_members_with_points` के प्रत्येक ऑब्जेक्ट को रंगा जाता है — केवल तीन वास्तविक वर्ग ही रंगे जाते हैं।

```python
from real_time_manim import Scene, Group, VGroup, Square, \
    RED, BLUE, GREEN, ORANGE, YELLOW, PURPLE, RIGHT, UP, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FamilyDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        inner = VGroup(Square(color=RED, side_length=1.0), Square(color=BLUE, side_length=1.0))   # आंतरिक परत: दो वर्ग
        inner.arrange(RIGHT, buff=0.4)   # आंतरिक परत को पंक्तिबद्ध करें
        empty = Group()   # खाली कंटेनर: एक भी वर्टेक्स नहीं
        solo = Square(color=GREEN, side_length=1.0)   # अलग वर्ग
        outer = Group(inner, empty, solo)   # बाहरी परत: आंतरिक ग्रुप, खाली ग्रुप, एक वर्ग
        inner.shift(LEFT * 2.2)   # आंतरिक ग्रुप को बाईं ओर रखें (arrange का उपयोग न करें: खाली ग्रुप की चौड़ाई शून्य है और वे सिकुड़ जाएँगे)
        solo.shift(RIGHT * 2.2)   # अलग वर्ग को दाईं ओर रखें
        outer.shift(UP * 1.0)   # पूरे वृक्ष को थोड़ा ऊपर उठाएँ
        self.add(outer)   # पूरे वृक्ष को दृश्य में जोड़ें
        print("get_family =", len(outer.get_family()), [type(m).__name__ for m in outer.get_family()])   # self + सभी वंशज
        print("family_members_with_points =", [type(m).__name__ for m in outer.family_members_with_points()])   # केवल वे जो वर्टिसेस के स्वामी हैं
        print("split =", [type(m).__name__ for m in outer.split()])   # self (यदि उसमें पॉइंट हैं) + सीधे चिल्ड्रन
        for i, m in enumerate(outer.family_members_with_points()):   # वे ऑब्जेक्ट जिन पर shift/scale वास्तव में काम करते हैं
            m.set_color([ORANGE, YELLOW, PURPLE][i])   # उन्हें एक-एक करके रंगें: केवल तीन वर्ग रंगे जाते हैं
        win.play(Wait(0.6))   # 0.6s रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह तीन-स्तरीय ऑब्जेक्ट वृक्ष बनाता है (बाहरी `Group` → दो वर्गों का आंतरिक `VGroup` + खाली `Group` + अलग वर्ग), फिर स्क्रीन पर आने के बाद तीनों पारगमनों का परिणाम एक बार प्रिंट करता है:

- `get_family` पूरे वृक्ष को समतल कर देता है (प्रत्येक कंटेनर सहित)।
- `family_members_with_points` केवल तीन वर्ग छोड़ता है जो वर्टिसेस के स्वामी हैं।
- `split` केवल एक स्तर देखता है।

अंत में तीनों वर्ग `family_members_with_points` के क्रम में नारंगी, पीले और बैंगनी रंगे जाते हैं — स्क्रीन पर रंग बदलने वाले ठीक वही तीन हैं जो "वास्तव में ज्यामितीय डेटा के स्वामी" हैं।

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-family.mp4" controls width="560"></video>

> नोट: `shift` / `scale` / `rotate` जैसे ज्यामितीय रूपांतरण जिन ऑब्जेक्ट पर वास्तव में काम करते हैं वह समुच्चय `family_members_with_points()` है, इसलिए खाली कंटेनर खिंचते नहीं, और टेक्स्ट पूरा एक साथ चलता है जबकि उसका glyph पॉइंट समुच्चय पीछे-पीछे आता है। `get_family` का `recurse` आर्ग्युमेंट केवल दिखावटी है (केवल OpenGL संस्करण इसका उपयोग करता है); यह उम्मीद न रखें कि `False` पास करने से आपको केवल एक स्तर मिलेगा।

### has_points / has_no_points / get_num_points

```python
def has_points() -> bool
def has_no_points() -> bool
def get_num_points() -> int
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| (सभी कोई आर्ग्युमेंट नहीं लेते) | — | — | एक खाली कंटेनर (नया बनाया गया `Group`) में 0 पॉइंट होते हैं; `Square` जैसे ज्यामितीय ऑब्जेक्ट वर्टिसेस के स्वामी हैं; `Text` स्वयं में 0 पॉइंट होते हैं — वे सभी उसके glyph चिल्ड्रन में रहते हैं |

> **रिटर्न**: `has_points` / `has_no_points` `bool` लौटाते हैं, `get_num_points` `int` लौटाता है।

#### उदाहरण: खाली कंटेनर / वर्ग / टेक्स्ट के पॉइंट गणनाएँ

तीन ऑब्जेक्ट में से प्रत्येक का पॉइंट गणना पूछी जाती है: खाली `Group` पूरी तरह "खाली" है, `Square` 16 वर्टिसेस का स्वामी है, और `Text` स्वयं में 0 पॉइंट हैं जबकि पॉइंट उसके glyph चिल्ड्रन में फैले हैं।

```python
from real_time_manim import Scene, Group, Square, Text, \
    BLUE, YELLOW, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        g = Group()   # खाली कंटेनर
        sq = Square(color=BLUE, side_length=1.6)   # वर्टिसेस वाला एक वर्ग
        txt = Text("points", font_size=36, color=YELLOW)   # टेक्स्ट: पॉइंट उसके glyph चिल्ड्रन में रहते हैं
        sq.shift(LEFT * 3.2)   # वर्ग को बाईं ओर रखें
        txt.shift(RIGHT * 2.4)   # टेक्स्ट को दाईं ओर रखें
        self.add(sq, txt)   # दोनों ऑब्जेक्ट दृश्य में जोड़ें
        print("empty Group: has_points =", g.has_points(), "has_no_points =", g.has_no_points(), "get_num_points =", g.get_num_points())   # सभी "खाली"
        print("Square: has_points =", sq.has_points(), "get_num_points =", sq.get_num_points())   # वर्ग वर्टिसेस का स्वामी है
        print("Text itself get_num_points =", txt.get_num_points(), "| glyphs =", [m.get_num_points() for m in txt.submobjects])   # पॉइंट glyphs में हैं
        win.play(FadeIn(sq), FadeIn(txt), run_time=0.5)   # दोनों ऑब्जेक्ट फ़ेड इन करें
        win.play(Wait(0.5))   # 0.5s रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह खाली `Group`, `Square` और `Text("points")` की पॉइंट गणनाएँ पूछता है और उन्हें कंसोल पर प्रिंट करता है — खाली ग्रुप `has_points=False` / `has_no_points=True` / गणना 0 है; वर्ग की गणना 16 है (आकार के नमूना पॉइंट); टेक्स्ट **स्वयं** में 0 पॉइंट हैं, और केवल प्रत्येक अक्षर का glyph चिल्ड्रन वर्टिसेस का स्वामी है। स्क्रीन पर वर्ग और टेक्स्ट फ़ेड इन होते हैं ताकि आप कंसोल के आँकड़ों को ऑब्जेक्ट से मिला सकें।

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-points.mp4" controls width="560"></video>

> नोट: किसी जटिल ऑब्जेक्ट के कुल वर्टिसेस गिनने के लिए `get_all_points().shape[0]` का उपयोग करें ([03-Measurement](03-Measurement.md) देखें) न कि सीधे `Text` पर `get_num_points` कॉल करें — वह केवल 0 बताता है। ये तीन मेथड पूरी तरह क्वेरी हैं और कोई स्थिति नहीं बदलतीं।

### set

```python
def set(**kwargs: Any) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `**kwargs` | any | — | "विशेषता-नाम=मान" युग्म, `mob.foo = v` एक-एक करके लिखने के समतुल्य; ऑब्जेक्ट पर **वास्तव में मौजूद** विशेषताएँ स्वीकार करता है, जैसे `width=`, `color=`, `fill_opacity=` |

> **रिटर्न**: `self`, चेन करने योग्य। मुख्यतः `.animate` के साथ उपयोग होता है ([07-animate-Syntax](07-animate-Syntax.md) देखें): `win.play(rect.animate.set(width=7))`. लीगेसी `mob.get_foo()` / `mob.set_foo(v)` अभी भी काम करते हैं परंतु `DeprecationWarning` देते हैं; विशेषता एक्सेस या `set` को प्राथमिकता दें।

#### उदाहरण: `.animate` के साथ `set`

`rect.animate.set(width=..., color=...)` एक साथ कई विशेषताएँ बदलता है और एक ट्रांज़िशन चलाता है; `animate` के बिना `set` तुरंत बदलता है; फिर लीगेसी `set_width` `DeprecationWarning` दिखाता है।

```python
import warnings

from real_time_manim import Scene, Rectangle, \
    BLUE, ORANGE
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        rect = Rectangle(width=3.0, height=1.4, color=BLUE, fill_opacity=0.6)   # एक आयत
        self.add(rect)   # इसे दृश्य में जोड़ें
        win.play(rect.animate.set(width=5.0, color=ORANGE), run_time=0.7)   # animate के साथ "set": एक साथ कई विशेषताएँ बदलें
        rect.set(fill_opacity=1.0)   # "animate" के बिना परिवर्तन तुरंत होता है
        print("rect.width =", rect.width, "| rect.color =", rect.color)   # विशेषताएँ वापस पढ़कर सत्यापित करें
        with warnings.catch_warnings(record=True) as w:   # लीगेसी get_foo / set_foo चेतावनी देता है
            warnings.simplefilter("always")
            rect.set_width(4.0)   # लीगेसी शैली: काम करता है परंतु DeprecationWarning देता है
            print("legacy warning =", [str(x.message)[:24] for x in w])   # चेतावनी पाठ की झलक देखें
        win.play(Wait(0.5))   # 0.5s रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: स्क्रीन पर एक पारभासी नीला आयत आता है। `rect.animate.set(width=5.0, color=ORANGE)` "चौड़ा होना" और "नारंगी होना" को **एक** ट्रांज़िशन एनीमेशन में जोड़ देता है; फिर `animate` के बिना `rect.set(fill_opacity=1.0)` सीधा असाइनमेंट है जो तुरंत प्रभावी होता है। कंसोल परिवर्तन सत्यापित करने के लिए वापस पढ़े गए `width` / `color` प्रिंट करता है। अंत में लीगेसी `rect.set_width(4.0)` चौड़ाई एक बार बदलता है, और उससे निकलने वाला `DeprecationWarning` पाठ कैप्चर करके प्रिंट किया जाता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set.mp4" controls width="560"></video>

> नोट: `.animate.set(...)` में विशेषताएँ प्रारंभ और अंत अवस्था के बीच इंटरपोलेबल होनी चाहिए (संख्या और रंग ठीक हैं); एक स्ट्रिंग विशेषता केवल तुरंत कूद सकती है। `set` कोई वैधता जाँच नहीं करता, इसलिए गलत लिखा गया विशेषता नाम बस एक सामान्य डायनामिक असाइनमेंट है — स्क्रीन पर कोई प्रतिक्रिया नहीं और ट्रेस करने के लिए कोई त्रुटि नहीं। यदि अनिश्चित हों कि कोई विशेषता मौजूद है या नहीं, तो `dir(mob)` चलाकर देखें।

### set_default (classmethod)

```python
def set_default(**kwargs: Any) -> None
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `**kwargs` | any | — | ओवरराइड करने के लिए `__init__` कीवर्ड आर्ग्युमेंट, जैसे `side_length=1.0` |

> **रिटर्न**: `None`. **उस क्लास** के आगामी निर्माणों के लिए डिफ़ॉल्ट बदलता है; केवल बाद में बने ऑब्जेक्ट पर प्रभाव डालता है, पहले से मौजूद पर कभी नहीं। बिना आर्ग्युमेंट कॉल करने पर **मूल डिफ़ॉल्ट बहाल हो जाते हैं**।

#### उदाहरण: डिफ़ॉल्ट भुजा-लंबाई बदलते हुए `set_default`

एक वर्ग बनाएँ → `Square` की डिफ़ॉल्ट भुजा-लंबाई 1 और रंग पीला करें → दूसरा बनाएँ (नए डिफ़ॉल्ट का उपयोग करते हुए) → बिना आर्ग्युमेंट कॉल करके बहाल करें → एक और बनाएँ; तीनों वर्ग तुलना के लिए एक पंक्ति में पंक्तिबद्ध होते हैं।

```python
from real_time_manim import Scene, VGroup, Square, \
    YELLOW, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        before = Square()   # डिफ़ॉल्ट वर्ग: भुजा-लंबाई 2, सफ़ेद
        Square.set_default(side_length=1.0, color=YELLOW)   # "Square" की डिफ़ॉल्ट भुजा-लंबाई 1 और डिफ़ॉल्ट रंग पीला करें
        after = Square()   # नया ऑब्जेक्ट नए डिफ़ॉल्ट का उपयोग करता है
        Square.set_default()   # बिना आर्ग्युमेंट कॉल: मूल डिफ़ॉल्ट बहाल करें
        back = Square()   # एक और बनाएँ: डिफ़ॉल्ट पर वापस
        trio = VGroup(before, after, back)   # तीनों वर्ग एक ग्रुप के रूप में
        trio.arrange(RIGHT, buff=0.8)   # उन्हें पंक्तिबद्ध करें ताकि आकार का अंतर स्पष्ट दिखे
        self.add(trio)   # उन्हें दृश्य में जोड़ें
        print("side length:", before.width, after.width, back.width)   # 2.0 1.0 2.0
        win.play(FadeIn(trio), run_time=0.6)   # पूरा ग्रुप फ़ेड इन करें
        win.play(Wait(0.5))   # 0.5s रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पहले डिफ़ॉल्ट से एक सफ़ेद वर्ग बनता है (`Square` की डिफ़ॉल्ट भुजा-लंबाई **2** है), फिर `Square.set_default(side_length=1.0, color=YELLOW)` `Square` के निर्माण-डिफ़ॉल्ट बदल देता है, और ठीक बाद बनाया गया वर्ग एक छोटा पीला वर्ग है। बिना आर्ग्युमेंट `Square.set_default()` कॉल करने पर मूल डिफ़ॉल्ट एक झटके में बहाल हो जाते हैं, और तीसरा वर्ग फिर बड़ा सफ़ेद हो जाता है। तीनों वर्ग एक पंक्ति में पंक्तिबद्ध होकर फ़ेड इन होते हैं, और कंसोल भुजा-लंबाइयाँ `2.0 1.0 2.0` प्रिंट करता है — पहले से बने ऑब्जेक्ट अप्रभावित रहते हैं, केवल बाद में बने नए डिफ़ॉल्ट का उपयोग करते हैं।

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set_default.mp4" controls width="560"></video>

> नोट:
>
> - `set_default` एक **क्लास-स्तरीय वैश्विक परिवर्तन** है और आगे के सभी कोड पर प्रभाव डालता रहता है; इसे `set_default()` से बहाल करना याद रखें या पुराने मान स्वयं वापस पास करें।
> - मौजूदा ऑब्जेक्ट पर इसका कोई प्रभाव नहीं; मौजूदा ऑब्जेक्ट को थोक में बदलने के लिए `set` या `set_color` जैसी इंस्टेंस मेथड का उपयोग करें।
> - `Square` की डिफ़ॉल्ट भुजा-लंबाई 2 है, 1 नहीं; मान ली गई आकार के साथ लेआउट न करें।

### reset_points / generate_points / init_colors

```python
def reset_points() -> Self
def generate_points() -> Self
def init_colors(propagate_colors: bool = True) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `propagate_colors` | `bool` | `True` | केवल `init_colors`: क्या रंग को परिवार में नीचे धकेलना है |

> **रिटर्न**: सभी `self` लौटाते हैं। ये वे तीन हुक हैं जो कंस्ट्रक्टर के अंदर क्रम से कॉल होते हैं: `points` साफ़ करें → आकार उत्पन्न करें → `color` से शैली आरंभ करें। **इन्हें केवल तब ओवरराइड करना होता है जब आप कस्टम `Mobject` सबक्लास लिख रहे हों**; सामान्य स्क्रिप्ट इन्हें कभी कॉल नहीं करती।

#### उदाहरण: एक कस्टम सबक्लास और तीन हुक

एक कस्टम `WideCircle` एक वृत्त को चौड़ा दीर्घवृत्त बनाने के लिए `generate_points` ओवरराइड करता है; तुलना के लिए एक सादा वृत्त मैन्युअल रूप से "साफ़ → पुनः उत्पन्न → पुनः रंग" से गुज़ारा जाता है, उसे मूल बिंदु पर गायब होते और फिर प्रकट होते देखें।

```python
from real_time_manim import Scene, VGroup, Circle, \
    GREEN, BLUE, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class WideCircle(Circle):   # कस्टम सबक्लास: निर्माण हुक में आकार बदलें
    def generate_points(self):   # कंस्ट्रक्टर आकार उत्पन्न करने के लिए इसे कॉल करता है
        super().generate_points()   # पहले "Circle" का डिफ़ॉल्ट आकार उत्पन्न करें
        self.stretch(1.6, 0)   # फिर इसे क्षैतिज रूप से खींचकर "चौड़ा दीर्घवृत्त" बनाएँ


class HooksDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        wc = WideCircle(radius=0.9, color=GREEN)   # कस्टम सबक्लास: उत्पन्न होने के बाद खींचा गया
        c = Circle(radius=0.9, color=BLUE)   # तुलना के लिए एक सादा वृत्त
        duo = VGroup(wc, c)   # दोनों वृत्त एक ग्रुप के रूप में
        duo.arrange(DOWN, buff=0.6)   # उन्हें लंबवत रूप से ढेर करें
        self.add(duo)   # उन्हें दृश्य में जोड़ें
        win.play(FadeIn(duo), run_time=0.5)   # फ़ेड इन: चौड़ा दीर्घवृत्त ऊपर है
        c.reset_points()   # सभी वर्टिसेस साफ़ करें: वृत्त गायब हो जाता है
        win.play(Wait(0.5))   # इसे गायब होते देखने के लिए 0.5s रुकें
        c.generate_points()   # आकार पुनः उत्पन्न करें: डिफ़ॉल्ट वृत्त मूल बिंदु पर फिर प्रकट होता है
        c.init_colors()   # "color" से शैली पुनः आरंभ करें
        win.play(Wait(0.5))   # परिणाम देखने के लिए 0.5s रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: कस्टम `WideCircle` `generate_points` ओवरराइड करता है, पहले डिफ़ॉल्ट वृत्त उत्पन्न करता है और फिर उसे क्षैतिज रूप से 1.6× खींचता है, इसलिए स्क्रीन पर ऊपर वाला चौड़ा दीर्घवृत्त है और नीचे वाला सादा वृत्त तुलना है। फिर सादे वृत्त पर तीनों हुक क्रम से कॉल किए जाते हैं:

- `reset_points()` वर्टिसेस साफ़ करता है (वृत्त वहीं गायब हो जाता है)।
- `generate_points()` आकार पुनः उत्पन्न करता है।
- `init_colors()` इसे `color` से पुनः रंग देता है।

वृत्त **मूल बिंदु** पर फिर प्रकट होता है (`generate_points` मूल बिंदु के चारों ओर आकार उत्पन्न करता है और पुरानी स्थिति याद नहीं रखता)।

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-hooks.mp4" controls width="560"></video>

> नोट: `generate_points` केवल वहीं काम करता है जहाँ सबक्लास **वास्तव में इसे ओवरराइड करता है**: `Circle` / `Arc` अपना आकार एक हुक में उत्पन्न करते हैं, इसलिए ओवरराइड करना और पुनः कॉल करना दोनों काम करते हैं; `Square` / `Triangle` / `Polygon` अपने पॉइंट सीधे `__init__` में सेट करते हैं, और बेस क्लास का `generate_points` एक नो-ऑप है, इसलिए उन पर `reset_points()` और फिर `generate_points()` कॉल करने से आकार **वापस नहीं** आएगा (0.21 पर मापा गया)। साथ ही, पुनः उत्पन्न आकार मूल बिंदु पर बैठता है और उसका वर्टेक्स लेआउट बदल सकता है; स्थिति और शैली बनाए रखने के लिए स्वयं `move_to` / `init_colors` जोड़ें।

---

इन्हें भी देखें: [Construction and Containers](01-Construction-and-Containers.md) · [Style and Color](05-Style-and-Color.md)