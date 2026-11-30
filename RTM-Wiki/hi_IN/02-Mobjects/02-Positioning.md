# स्थिति-निर्धारण

किसी ऑब्जेक्ट को फ़्रेम में जहाँ चाहें वहाँ रखें: स्थानांतरित करें, संरेखित करें, किनारे पर स्नैप करें, कोने पर स्नैप करें। नीचे दी गई सभी विधियाँ `self` लौटाती हैं और श्रृंखलाबद्ध की जा सकती हैं।

## पैरामीटर

### shift

```python
def shift(*vectors: Vector3DLike) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*vectors` | `np.ndarray` / निर्देशांक टपल | — | विस्थापन सदिश। **स्वीकार करता है** `RIGHT * 2`, `UP + LEFT` जैसे सदिश स्थिरांकों के संयोजन; **कई लेता है**, जिन्हें आंतरिक रूप से जोड़कर एक गति बनती है |

> **लौटाता है**: `self`। स्वयं और सभी चाइल्ड पर लागू होता है (वास्तव में जो चलता है वह `family_members_with_points()` में मौजूद शीर्षों का समूह है)। यह सबसे बुनियादी स्थान-निर्धारण विधि है; `next_to` / `to_edge` और बाकी अंततः इसी पर आकर टिकते हैं।

#### उदाहरण: एक सदिश और कई सदिशों के साथ `shift`

वर्ग पहले एक सदिश के अनुदिश दाईं ओर चलता है, फिर उसे एक साथ दो सदिश दिए जाते हैं (आंतरिक रूप से जोड़कर बाईं ओर 4 और ऊपर 1.2 चलता है), और अंत में `animate` के बिना एक चरण में तुरंत स्थानांतरित किया जाता है।

```python
from real_time_manim import Scene, Square, \
    BLUE, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShiftDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6)   # नीला वर्ग
        self.add(sq)   # इसे दृश्य में जोड़ें
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=0.5)   # एक सदिश के अनुदिश स्थानांतरित करें: दाईं ओर 2
        win.play(sq.animate.shift(UP * 1.2, LEFT * 4.0), run_time=0.6)   # कई सदिश: आंतरिक रूप से जोड़े जाते हैं, बाईं ओर 4 और ऊपर 1.2 चलता है
        sq.shift(DOWN * 2.4, RIGHT * 1.2)   # "animate" के बिना गति तुरंत होती है: नीचे 2.4 + दाईं ओर 1.2
        win.play(Wait(0.5))   # 0.5 सेकंड रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: एक नीला वर्ग पहले `RIGHT * 2` के अनुदिश चिकनी गति से दाईं ओर सरकता है; फिर `shift(UP * 1.2, LEFT * 4.0)` एक साथ दो सदिश पास करता है और चलने से पहले उन्हें आंतरिक रूप से जोड़ता है (`LEFT * 4 + UP * 1.2` के बराबर); अंतिम चरण में `.animate` नहीं है, यह तुरंत सीधा स्थानांतरण है। हर चरण वहीं से शुरू होता है जहाँ पिछला खत्म हुआ था — `shift` सापेक्ष गति है, इसलिए बार-बार कॉल करने पर जुड़ती जाती है।

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-shift.mp4" controls width="560"></video>

> नोट: `shift` एक **सापेक्ष** मात्रा है: `shift(RIGHT * 2)` का अर्थ है "दाईं ओर 2 और", न कि "x=2 पर"; निरपेक्ष निर्देशांकों के लिए `move_to` या `set_x` / `set_y` का उपयोग करें। कई सदिश आर्ग्युमेंट एक सदिश `a + b` के बराबर हैं; जो अधिक पठनीय लगे उसे चुनें।

### move_to

```python
def move_to(point_or_mobject: Point3DLike | Mobject,
            aligned_edge: Vector3DLike = ORIGIN,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `point_or_mobject` | बिंदु निर्देशांक / `Mobject` | — | लक्ष्य बिंदु। **स्वीकार करता है** `[2, 1, 0]`, `RIGHT * 2` जैसे निर्देशांक, या कोई अन्य ऑब्जेक्ट (उसके क्रिटिकल पॉइंट का उपयोग करता है) |
| `aligned_edge` | सदिश | `ORIGIN` | कौन-सा **स्वयं का** क्रिटिकल पॉइंट संरेखित होगा: `ORIGIN`=केंद्र, `UR`=ऊपर-दायाँ कोना, `UP`=ऊपरी किनारे का मध्यबिंदु, … |
| `coor_mask` | सदिश | `[1, 1, 1]` | केवल वे अक्ष प्रभावी होते हैं जिनका मास्क 1 है। **स्वीकार करता है** `np.array([1, 0, 0])` जैसी चीज़ें (केवल x संरेखित करें) |

> **लौटाता है**: `self`। "किसी चीज़ के साथ संरेखित करें" का सामान्य प्रवेश-बिंदु: स्वयं के `aligned_edge` वाले क्रिटिकल पॉइंट को लक्ष्य बिंदु पर ले जाएँ, फिर `coor_mask` से उन अक्षों को छान दें जिन्हें आप नहीं हिलाना चाहते।

#### उदाहरण: `move_to` से संरेखित करने के तीन तरीके

वर्ग ऊपर-बाएँ स्थित एक लक्ष्य बिंदु की ओर लक्षित करता है: पहले डिफ़ॉल्ट केंद्र-से-केंद्र, फिर अपने ऊपर-दाएँ कोने को ऊपर-दाएँ लक्ष्य बिंदु से संरेखित करना, और अंत में `coor_mask` से केवल x संरेखित करना जबकि y जहाँ है वहीं रहता है।

```python
import numpy as np

from real_time_manim import Scene, Square, Dot, \
    RED, YELLOW, UP, DOWN, LEFT, RIGHT, UR
from real_time_manim.vulkan_bind import MLWindow, Wait

class MoveToDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        dot = Dot(color=YELLOW, radius=0.12)   # लक्ष्य बिंदु
        dot.move_to(LEFT * 3.0 + UP * 1.6)   # लक्ष्य बिंदु को ऊपर-बाएँ रखें
        sq = Square(color=RED, side_length=1.2, fill_opacity=0.6)   # जिस वर्ग को हिलाना है
        self.add(dot, sq)   # दोनों को दृश्य में जोड़ें
        win.play(sq.animate.move_to(dot), run_time=0.6)   # डिफ़ॉल्ट केंद्र-से-केंद्र
        win.play(sq.animate.move_to(RIGHT * 3.0 + UP * 1.6, aligned_edge=UR), run_time=0.6)   # इसके स्वयं के ऊपर-दाएँ कोने को लक्ष्य बिंदु से संरेखित करें
        win.play(sq.animate.move_to(RIGHT * 3.0 + DOWN * 1.8, coor_mask=np.array([1, 0, 0])), run_time=0.6)   # केवल x संरेखित करें, y जहाँ है वहीं रहे
        win.play(Wait(0.5))   # 0.5 सेकंड रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: फ़्रेम के ऊपर-बाएँ एक छोटा पीला बिंदु लक्ष्य के रूप में रखा जाता है, और लाल वर्ग तीन चरणों में चलता है। पहला, `move_to(dot)`, कुछ नहीं जोड़ता, इसलिए वर्ग का **केंद्र** लक्ष्य बिंदु पर जाता है; दूसरा, `aligned_edge=UR`, वर्ग के **ऊपर-दाएँ कोने** को ऊपर-दाएँ लक्ष्य बिंदु से संरेखित करता है, इसलिए वर्ग लक्ष्य बिंदु के नीचे-बाएँ बैठता है; तीसरा, `coor_mask=np.array([1, 0, 0])`, y अक्ष को मास्क करता है, इसलिए लक्ष्य बिंदु नीचे होने के बावजूद वर्ग केवल x में चलता है और अपनी ऊँचाई बनाए रखता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-move_to.mp4" controls width="560"></video>

> नोट: `aligned_edge` **स्वयं के** क्रिटिकल पॉइंट का उपयोग करता है (`UR` = इसके स्वयं के ऊपर-दाएँ कोने को लक्ष्य पर रखें), और अन्य ऑब्जेक्ट का क्रिटिकल पॉइंट केवल तब उपयोग होता है जब कोई `Mobject` पास किया जाए। `coor_mask` प्रति-अक्ष गुणक मास्क है; `[1, 0, 0]` का अर्थ है "केवल x", जो "x पीछा करे, y जहाँ है वहीं रहे" जैसे प्रभावों के लिए उपयोगी है।

### next_to

```python
def next_to(mobject_or_point: Mobject | Point3DLike,
            direction: Vector3DLike = RIGHT, buff: float = 0.25,
            aligned_edge: Vector3DLike = ORIGIN,
            submobject_to_align: Mobject | None = None,
            index_of_submobject_to_align: int | None = None,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject_or_point` | `Mobject` / बिंदु निर्देशांक | — | संदर्भ। **स्वीकार करता है** कोई अन्य ऑब्जेक्ट या कोई बिंदु |
| `direction` | सदिश | `RIGHT` | संदर्भ के किस ओर बैठना है। **स्वीकार करता है** `UP` / `DOWN` / `LEFT` / `RIGHT` और विकर्ण दिशाएँ |
| `buff` | `float` | `0.25` | दोनों के बीच का अंतराल |
| `aligned_edge` | सदिश | `ORIGIN` | किस स्वयं के क्रिटिकल पॉइंट से जुड़ना है। जो बिंदु मिलाए जाते हैं वे हैं "संदर्भ का `aligned_edge+direction` क्रिटिकल पॉइंट" बनाम "स्वयं का `aligned_edge-direction` क्रिटिकल पॉइंट" — उदाहरण के लिए `aligned_edge=DOWN` + `direction=RIGHT` स्वयं के नीचे-बाएँ कोने को संदर्भ के नीचे-दाएँ कोने के सामने रखता है (निचले किनारे संरेखित) |
| `submobject_to_align` | `Mobject` या `None` | `None` | **स्वयं के** किसी एक चाइल्ड को संरेखित करने के लिए नाम दें; पैरेंट पूरी तरह स्थानांतरित होता है |
| `index_of_submobject_to_align` | `int` या `None` | `None` | "स्वयं के i-वें चाइल्ड" से इंडेक्स द्वारा संरेखित करें; जब संदर्भ एक `Mobject` हो, तो उसका i-वाँ चाइल्ड **भी** लक्ष्य के रूप में लिया जाता है |
| `coor_mask` | सदिश | `[1, 1, 1]` | केवल वे अक्ष प्रभावी होते हैं जिनका मास्क 1 है |

> **लौटाता है**: `self`। लेबल और लेआउट के लिए सबसे सामान्य विधि: आंतरिक रूप से यह विस्थापन को "संदर्भ क्रिटिकल पॉइंट - स्वयं का क्रिटिकल पॉइंट + buff×direction" के रूप में गणना करके `shift` को सौंपती है।

#### उदाहरण: `next_to` के साथ दिशा, अंतराल और संरेखण

बीच में एक नीला वर्ग बैठा है, और हर ओर संरेखण का एक प्रकार प्रदर्शित करता है: दायाँ पड़ोसी `buff=0.3` लेता है (लंबवत केंद्रित), ऊपरी पड़ोसी `direction=UP` (क्षैतिज केंद्रित), और दूसरा दायाँ पड़ोसी निचले-किनारे का संरेखण दिखाने के लिए `aligned_edge=DOWN` का उपयोग करता है। बाईं ओर का समूह अपने दूसरे चाइल्ड से जुड़ने के लिए `submobject_to_align` का उपयोग करता है; नीचे का भाग `index_of_submobject_to_align` प्रदर्शित करता है, जो दोनों ओर से एक ही इंडेक्स वाला चाइल्ड लेता है।

```python
from real_time_manim import Scene, Square, VGroup, \
    BLUE, RED, GREEN, PURPLE, ORANGE, TEAL, YELLOW, WHITE, \
    UP, DOWN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class NextToDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        box = Square(color=BLUE, side_length=1.6, fill_opacity=0.6)   # संदर्भ
        self.add(box)   # इसे दृश्य में जोड़ें
        right = Square(color=RED, side_length=0.8).next_to(box, RIGHT, buff=0.3)   # direction / buff: दाईं ओर लंबवत केंद्रित
        up = Square(color=GREEN, side_length=0.8).next_to(box, UP, buff=0.2)   # direction=UP: ऊपर क्षैतिज केंद्रित
        low = Square(color=ORANGE, side_length=0.8).next_to(box, RIGHT, buff=1.2, aligned_edge=DOWN)   # aligned_edge=DOWN: निचले किनारे संरेखित, लंबवत केंद्रित नहीं
        duo = VGroup(Square(color=PURPLE, side_length=0.5), Square(color=TEAL, side_length=0.5))   # दो छोटे वर्ग एक समूह के रूप में
        duo.arrange(DOWN, buff=0.2)   # उन्हें लंबवत ढेर करें
        duo.next_to(box, LEFT, buff=0.3, submobject_to_align=duo[1])   # इसके स्वयं के दूसरे चाइल्ड से जोड़ें
        self.add(right, up, low, duo)   # चारों पड़ोसियों को दृश्य में जोड़ें
        win.play(FadeIn(right), FadeIn(up), run_time=0.5)   # दाएँ और ऊपरी पड़ोसियों को फ़ेड इन करें
        win.play(FadeIn(low), FadeIn(duo), run_time=0.5)   # निचले-संरेखित वाले और बाएँ समूह को फ़ेड इन करें
        ref = VGroup(Square(color=TEAL, side_length=0.6), Square(color=TEAL, side_length=0.6))   # संदर्भ समूह: दो चाइल्ड
        ref.arrange(RIGHT, buff=0.2).shift(DOWN * 2.3)   # इसे नीचे रखें
        self.add(ref)   # इसे दृश्य में जोड़ें
        tag = VGroup(Square(color=YELLOW, side_length=0.3), Square(color=WHITE, side_length=0.3))   # दो-भाग वाला मार्कर
        tag.arrange(RIGHT, buff=0.1)   # उन्हें एक पंक्ति में सजाएँ
        tag.next_to(ref, UP, buff=0.25, index_of_submobject_to_align=1)   # स्वयं और संदर्भ दोनों अपने दूसरे चाइल्ड से संरेखित होते हैं
        self.add(tag)   # इसे दृश्य में जोड़ें
        win.play(FadeIn(ref), FadeIn(tag), run_time=0.5)   # संदर्भ समूह और मार्कर को फ़ेड इन करें
        win.play(Wait(0.5))   # 0.5 सेकंड रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: एक नीला वर्ग संदर्भ के रूप में बीच में जाता है, और उसके चारों ओर `next_to` के पैरामीटर प्रदर्शित किए जाते हैं।

- दाईं ओर के लाल वर्ग को केवल `direction` और `buff` दिया जाता है, और वह संदर्भ के साथ लंबवत केंद्रित होता है।
- ऊपर का हरा वर्ग `direction=UP` रखता है और क्षैतिज रूप से केंद्रित होता है।
- नारंगी वर्ग भी दाईं ओर स्नैप करता है लेकिन उसे `aligned_edge=DOWN` दिया जाता है, इसलिए उसका **निचला किनारा** लंबवत केंद्रित होने के बजाय संदर्भ के साथ संरेखित होता है।
- बाईं ओर का दो छोटे वर्गों वाला समूह `submobject_to_align=duo[1]` का उपयोग करता है, अपने **दूसरे चाइल्ड** से जुड़ता है, और पूरा समूह उसके साथ बाईं ओर खिसक जाता है।

नीचे का संदर्भ समूह दो चाइल्ड रखता है, और `index_of_submobject_to_align=1` मार्कर समूह और संदर्भ दोनों को मिलान के लिए उनका दूसरा चाइल्ड लेने पर मजबूर करता है, इसलिए पीला-सफ़ेद मार्कर संदर्भ समूह के दाएँ आधे हिस्से के ठीक ऊपर बैठता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-next_to.mp4" controls width="560"></video>

> नोट:
>
> - `aligned_edge` इतना सरल नहीं है कि "स्वयं का कौन-सा कोना जुड़ता है" — वास्तव में जो बिंदु मिलाए जाते हैं वे संदर्भ का `aligned_edge+direction` और स्वयं का `aligned_edge-direction` हैं, इसलिए दिशा भी भाग लेती है; लिखने से पहले उस सूत्र से गुजरें वरना परिणाम गलत होगा।
> - `submobject_to_align` को `index_of_submobject_to_align` पर प्राथमिकता है।
> - `index_of_submobject_to_align` स्वयं और संदर्भ दोनों पर **समान इंडेक्स** का उपयोग करता है, इसलिए चाइल्ड संख्याएँ मेल न खाने पर आसानी से गलत स्लॉट चुन लिया जाता है।
> - `buff` `direction` के अनुदिश अंतराल है; जब दिशा विकर्ण हो, तो अंतराल भी विकर्ण के अनुदिश मापा जाता है।

### to_edge / to_corner

```python
def to_edge(edge: Vector3DLike = LEFT, buff: float = 0.5) -> Self
def to_corner(corner: Vector3DLike = DL, buff: float = 0.5) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `edge` | सदिश | `LEFT` | **केवल** `UP` / `DOWN` / `LEFT` / `RIGHT` स्वीकार किए जाते हैं |
| `corner` | सदिश | `DL` | **केवल** `UL` / `UR` / `DL` / `DR` स्वीकार किए जाते हैं |
| `buff` | `float` | `0.5` | किनारे/कोने से मार्जिन |

> **लौटाता है**: `self`। `to_edge` केवल किनारे के अक्ष का निर्देशांक बदलता है, दूसरे अक्ष को अछूता छोड़ता है (आंतरिक रूप से यह `align_on_border` है, देखें [02b-स्थिति-उन्नत](02b-Positioning-Advanced.md))।

#### उदाहरण: `to_edge` / `to_corner` के साथ किनारों और कोनों पर स्नैप करना

चार छोटे वर्ग ऊपरी, निचले और बाएँ किनारों तथा ऊपर-दाएँ कोने पर स्नैप करते हैं; बाईं ओर स्नैप करने वाले को पहले 1.2 ऊपर उठाया जाता है, ताकि सत्यापित हो सके कि उसका y निर्देशांक नहीं बदलता।

```python
from real_time_manim import Scene, Square, ScreenRectangle, \
    RED, BLUE, GREEN, YELLOW, GREY, UP, LEFT, DOWN, UR, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgeCornerDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        frame = ScreenRectangle(height=6.8, color=GREY)   # फ़्रेम की सीमा का संकेत
        self.add(frame)   # इसे दृश्य में जोड़ें
        top = Square(color=RED, side_length=0.9)   # ऊपरी किनारे पर वर्ग
        bottom = Square(color=BLUE, side_length=0.9)   # निचले किनारे पर वर्ग
        side = Square(color=GREEN, side_length=0.9)   # बाएँ किनारे पर वर्ग
        corner = Square(color=YELLOW, side_length=0.9)   # ऊपर-दाएँ कोने पर वर्ग
        top.to_edge(UP, buff=0.3)   # ऊपरी किनारे पर स्नैप करें, मार्जिन 0.3
        bottom.to_edge(DOWN, buff=0.3)   # निचले किनारे पर स्नैप करें
        side.shift(UP * 1.2)   # पहले इसे थोड़ा ऊपर उठाएँ
        side.to_edge(LEFT, buff=0.3)   # बाएँ किनारे पर स्नैप करें: y निर्देशांक प्रभावित नहीं होता
        corner.to_corner(UR, buff=0.5)   # ऊपर-दाएँ कोने पर स्नैप करें, मार्जिन 0.5
        self.add(top, bottom, side, corner)   # उन सभी को दृश्य में जोड़ें
        win.play(FadeIn(top), FadeIn(bottom), FadeIn(side), FadeIn(corner), run_time=0.6)   # चारों वर्गों को फ़ेड इन करें
        win.play(Wait(0.5))   # 0.5 सेकंड रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: फ़्रेम की सीमा का संकेत देने के लिए एक धूसर `ScreenRectangle` खींचा जाता है (वर्ग वास्तव में पूरे फ़्रेम के किनारे पर स्नैप करते हैं, इस बॉक्स पर नहीं), फिर चार छोटे वर्ग अपनी जगह लेते हैं — लाल ऊपरी किनारे पर, नीला निचले किनारे पर, पीला ऊपर-दाएँ कोने पर, प्रत्येक मार्जिन के अनुसार खिसका हुआ; हरे को **पहले 1.2 ऊपर उठाया जाता है** और फिर `to_edge(LEFT)` किया जाता है, और आप देख सकते हैं कि बाईं ओर स्नैप करने के बाद भी वह अपनी उठी हुई ऊँचाई बनाए रखता है, जो सिद्ध करता है कि `to_edge` केवल किनारे का अक्ष हिलाता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-edge_corner.mp4" controls width="560"></video>

> नोट: किनारे पर स्नैप करना **फ़्रेम** को संदर्भित करता है (`config` की फ़्रेम चौड़ाई/ऊँचाई), न कि `self.camera.frame` जैसे किसी व्यूफ़ाइंडर को — जब MovingCamera शॉट को धकेलता है, तो किनारे पर स्नैप किए गए ऑब्जेक्ट विश्व-निर्देशांक स्क्रीन पर पिन हो जाते हैं और कैमरा हिलने पर फ़्रेम से बाहर निकल सकते हैं। "स्क्रीन पर पिन" प्रभाव के लिए आपको उन्हें कैमरा फ़्रेम से जोड़ना होगा (देखें [01-MovingCameraScene](../01-Scenes-and-Cameras/Special-Scenes/01-MovingCameraScene.md))।

### center / align_to

```python
def center() -> Self
def align_to(mobject_or_point: Mobject | Point3DLike,
             direction: Vector3DLike = ORIGIN) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| (`center` कोई आर्ग्युमेंट नहीं लेता) | — | — | केंद्र को मूल बिंदु `(0, 0, 0)` पर ले जाता है |
| `mobject_or_point` | `Mobject` / बिंदु निर्देशांक | — | संरेखण लक्ष्य |
| `direction` | सदिश | `ORIGIN` | इस दिशा के **गैर-शून्य घटकों** वाले अक्ष ही समायोजित होते हैं: `UP`/`DOWN` y संरेखित करते हैं, `LEFT`/`RIGHT` x संरेखित करते हैं, `ORIGIN` पूरी तरह संपाती होता है |

> **लौटाता है**: `self`। `align_to` "दी गई दिशा के अनुदिश समतल करना" है: `mob1.align_to(mob2, UP)` उनके ऊपरी किनारों को समतल करता है, केवल y अक्ष हिलाते हुए।

#### उदाहरण: `center` से पुनः केंद्रित करना और `align_to` से समतल करना

नीला वर्ग ऊपर-बाएँ से मूल बिंदु पर लौटता है; पीला वर्ग `align_to(big, UP)` के माध्यम से बड़े लाल वर्ग के ऊपरी किनारे के साथ समतल हो जाता है, अपना x निर्देशांक अपरिवर्तित रखते हुए।

```python
from real_time_manim import Scene, Square, \
    BLUE, RED, YELLOW, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class CenterAlignDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # नीला वर्ग
        sq.shift(LEFT * 3.2 + UP * 1.4)   # पहले इसे ऊपर-बाएँ ले जाएँ
        self.add(sq)   # इसे दृश्य में जोड़ें
        win.play(sq.animate.center(), run_time=0.6)   # center: मूल बिंदु (0, 0, 0) पर वापस
        big = Square(color=RED, side_length=2.0, fill_opacity=0.4)   # बड़ा संदर्भ वर्ग
        big.shift(RIGHT * 3.2)   # इसे दाईं ओर रखें
        small = Square(color=YELLOW, side_length=1.0)   # संरेखित करने वाला छोटा वर्ग
        small.shift(RIGHT * 3.2 + UP * 1.8)   # पहले इसे थोड़ा ऊपर रखें
        self.add(big, small)   # उन्हें दृश्य में जोड़ें
        win.play(small.animate.align_to(big, UP), run_time=0.6)   # align_to: ऊपरी किनारे समतल, x अपरिवर्तित
        win.play(Wait(0.5))   # 0.5 सेकंड रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले नीले वर्ग को ऊपर-बाएँ ले जाता है, फिर उसे फ़्रेम के बीच में वापस भेजने के लिए `center()` चलाता है — जहाँ भी था, `center` उसे एक चरण में शून्य पर ले आता है। दाईं ओर का बड़ा लाल वर्ग और छोटा पीला वर्ग अलग-अलग ऊँचाइयों से शुरू करते हैं, और `align_to(big, UP)` केवल छोटे वर्ग का y समायोजित करता है ताकि वह बड़े वर्ग के ऊपरी किनारे के साथ समतल हो जाए, x को पूरी तरह अछूता छोड़ते हुए; यही `align_to` और `move_to` के बीच अंतर है: यह केवल उन अक्षों को हिलाता है जो `direction` में गैर-शून्य हैं।

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-center_align.mp4" controls width="560"></video>

> नोट: `center()` का अर्थ है **फ़्रेम का मध्य**, न कि "इसका अपना केंद्र" — किसी ऑब्जेक्ट का अपना केंद्र हमेशा उसका अपना केंद्र होता है और उसे हिलाने की ज़रूरत नहीं। `align_to` से कई अक्ष संरेखित करने के लिए विकर्ण दिशा पास करें, उदाहरण के लिए `align_to(other, UR)` ऊपर-दाएँ कोने पर x और y दोनों को समतल करता है।

---

इन्हें भी देखें: [स्थिति-निर्धारण (उन्नत)](02b-Positioning-Advanced.md) · [मापन](03-Measurement.md)