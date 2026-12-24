# शेष API: कम-प्रयोग होने वाली लेकिन सार्वजनिक

समापन हिस्सा: बिटमैप निर्यात, सबमॉब्जेक्ट का पुनःक्रमण, परिवार-व्यापी संक्रियाएँ और किसी पथ पर बिंदु लेना। तीनों रेंडर-योग्य समूहों में से प्रत्येक के उदाहरण वीडियो हैं; जो दो **रेंडर नहीं हो सकते** उनका कारण संबंधित अनुभाग में लिखा गया है, खाली वीडियो स्लॉट के बिना।

## पैरामीटर

### get_image / show / save_image — रेंडर नहीं हो सकते

```python
def get_image(camera: Camera | None = None) -> Image.Image
def show(camera: Camera | None = None) -> None
def save_image(name: str | None = None) -> None
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `camera` | `Camera` या `None` | `None` | कस्टम कैमरा |
| `name` | `str` या `None` | `None` | फ़ाइल का नाम (बिना एक्सटेंशन); डिफ़ॉल्ट रूप से ऑब्जेक्ट का नाम |

> **रिटर्न**: `get_image` एक PIL `Image` लौटाता है; `show` एक इमेज व्यूअर पॉप अप करता है; `save_image(name)` वर्तमान `video_dir` के अंतर्गत `name.png` में सहेजता है। जैसा कि दस्तावेज़ में डिज़ाइन किया गया है, ये "यह चीज़ वास्तव में कैसी दिखती है" को डिबग करने के लिए उपयुक्त हैं।

**वीडियो क्यों नहीं है**: manim 0.21 के कार्यान्वयन में ये तीनों मेथड आंतरिक रूप से `Camera` का संदर्भ देते हैं **बिना उसे आयात किए** (एक अपस्ट्रीम बग), इसलिए उन्हें सीधे कॉल करने पर `NameError: name 'Camera' is not defined` उठता है — परीक्षण में RTM और स्टॉक इंजन **एक जैसा क्रैश** होते हैं, रेंडर करने के लिए कोई चित्र नहीं है, इसलिए इस अनुभाग में कोई वीडियो नहीं है।

वर्कअराउंड: बिटमैप के लिए, सीधे रेंडर पाइपलाइन के आउटपुट का उपयोग करें (एक RTM रिकॉर्ड किया गया फ़्रेम / `manim` का `-s` सहेजा गया फ़्रेम), या स्वयं बिंदु सरणी से चित्र बनाएँ।

```python
from real_time_manim import Square
Square().get_image()   #NameError: name 'Camera' is not defined (identical on both engines)
```

### sort / shuffle / invert

```python
def sort(point_to_num_func: Callable[[Point3DLike], float] = lambda p: p[0],
         submob_func: Callable[[Mobject], Any] | None = None) -> Self
def shuffle(recursive: bool = False) -> Self
def invert(recursive: bool = False) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `point_to_num_func` | callable | `lambda p: p[0]` | किसी बिंदु से सॉर्ट कुंजी की गणना करें (`sort`) |
| `submob_func` | callable या `None` | `None` | सीधे किसी सबमॉब्जेक्ट से सॉर्ट कुंजी की गणना करें, **प्राथमिकता लेता है** |
| `recursive` | `bool` | `False` | क्या सबमॉब्जेक्ट में पुनरावृत्ति करनी है |

> **रिटर्न**: ऑब्जेक्ट स्वयं। यह `submobjects` सूची को पुनःक्रमित करता है, जो सीधे ड्रॉ क्रम और `arrange` द्वारा उपयोग किए जाने वाले क्रम को प्रभावित करता है: `sort` डिफ़ॉल्ट रूप से केंद्र x के अनुसार सॉर्ट करता है, `shuffle` यादृच्छिक करता है, `invert` उलट देता है।

#### उदाहरण: एक पंक्ति में चार पुनःक्रमण

पाँच बिखरे हुए रंगीन वर्ग: `sort` (स्थिति के अनुसार) → `invert` (उलटना) → सीड-युक्त `shuffle` (यादृच्छिक) → `sort(submob_func=...)` (रंग के नाम के अनुसार), प्रत्येक चरण के बाद `arrange` नया क्रम दिखाता है।

```python
import random
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SortShuffleInvertDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # five colours
        spots = (LEFT * 3.5 + UP * 1.4, RIGHT * 2.0 + UP * 0.6, LEFT * 1.0 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.6, LEFT * 2.4)   # five distinct scattered positions
        v = VGroup(*[Square(color=c, side_length=0.8).shift(p) for c, p in zip(colors, spots)])   # scatter them first
        self.add(v)   # add to the scene
        win.play(Wait(0.9))   # pause to see the initial scattered positions
        v.sort()   #sort: reorder the list left-to-right by current centre x
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # line them up in list order: colours ordered by position
        v.invert(recursive=False)   #invert: reverse the list order
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # the order is entirely reversed
        random.seed(7)   # fix the random seed for reproducibility
        v.shuffle(recursive=False)   #shuffle: randomise
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # random order
        v.sort(submob_func=lambda m: str(m.color))   #submob_func takes priority: sort by colour name
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # colour names A to Z
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

यह कोड क्या करता है: पाँच रंगीन वर्ग पहले ग्रिड पर बिखेरे जाते हैं, फिर सूची का क्रम लगातार चार बार बदलता है।

- `sort()` सूची को वर्तमान **केंद्र x** के अनुसार पुनःक्रमित करता है, इसलिए `arrange` के बाद बाएँ-से-दाएँ रंग बाएँ-से-दाएँ स्थितियों से मेल खाते हैं।
- `invert()` पूरी सूची को उलट देता है; पुनः पंक्तिबद्ध करने के बाद क्रम दर्पण-रूप में होता है।
- `shuffle()` यादृच्छिक करता है (उदाहरण पहले `random.seed(7)` से यादृच्छिक अनुक्रम नियत करता है, ताकि दो इंजन / दो रन एक समान परिणाम दें)।
- अंत में `sort(submob_func=lambda m: str(m.color))` **उच्च-प्राथमिकता वाली** सबमॉब्जेक्ट कुंजी का उपयोग करता है — रंग के नाम के अनुसार वर्णानुक्रम में BLUE→GREEN→PURPLE→RED→YELLOW में सॉर्ट करता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-sort_shuffle_invert.mp4" controls width="560"></video>

> नोट: तीनों मेथड **सूची का क्रम** बदलते हैं (जो ड्रॉ क्रम और `arrange` दोनों को प्रभावित करता है) और निर्देशांकों को कभी नहीं छूते; बिना सीड के `shuffle` हर बार अलग परिणाम देता है।
>
> `recursive=True` सबमॉब्जेक्ट के अंदर की सूचियों को भी पुनःक्रमित करता है।

### apply_to_family

```python
def apply_to_family(func: Callable[[Mobject], None]) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `func` | `Callable[[Mobject], None]` | — | प्रत्येक **बिंदुओं वाले** वंशज के लिए एक बार कॉल किया जाता है |

> **रिटर्न**: ऑब्जेक्ट स्वयं। यह स्वयं पर और प्रत्येक बिंदुओं वाले वंशज पर `func` कॉल करता है, जो लूप लिखने से अधिक सुविधाजनक है।

#### उदाहरण: थोक में पुनःस्टाइल करना

तीन वर्ग और दो वृत्त प्रत्येक अपने स्ट्रोक को एक `apply_to_family` पंक्ति से थोक में पुनःस्टाइल करते हैं — `for m in ...` लूप से तीन पंक्तियाँ कम।

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyFamilyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        v = VGroup(*[Square(color=BLUE, side_length=0.9) for _ in range(3)])   # three squares
        v.arrange(RIGHT, buff=0.3).shift(UP * 1.5)
        self.add(v)   # add to the scene
        v.apply_to_family(lambda m: m.set_stroke(width=6))   # called once for every member with points
        win.play(FadeIn(v), run_time=0.9)   # squares with thick strokes fade in
        g = Group(Circle(radius=0.45), Circle(radius=0.45)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.5)   # two circles
        self.add(g)   # add to the scene
        g.apply_to_family(lambda m: m.set_stroke(color=RED, width=6))   # works for the circles too
        win.play(FadeIn(g), run_time=0.9)   # circles with red thick strokes fade in
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

यह कोड क्या करता है: तीन वर्गों की एक पंक्ति को `apply_to_family(lambda m: m.set_stroke(width=6))` से एक बार में मोटे स्ट्रोक मिल जाते हैं; नीचे के दो वृत्त भी एक ही पंक्ति से लाल मोटे स्ट्रोक प्राप्त करते हैं। कॉलबैक **केवल बिंदुओं वाले सदस्यों को भेजा जाता है** (कंटेनर स्वयं इसे प्राप्त नहीं करते), जो हस्तलिखित लूप `for m in v.family_members_with_points(): f(m)` के समतुल्य है।

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-apply_family.mp4" controls width="560"></video>

> नोट: कॉलबैक को परिवार का **प्रत्येक बिंदुओं वाला सदस्य** प्राप्त होता है — स्वयं सहित (जब उसके बिंदु हों)। यह नया ऑब्जेक्ट नहीं लौटाता; यह स्थिति को उसी स्थान पर संशोधित करता है।
>
> "हर फ़्रेम में थोक परिवर्तन" के लिए इसके बजाय एक updater का उपयोग करें।

### get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point

```python
def get_start() -> Point3D    def get_end() -> Point3D    def get_start_and_end() -> tuple
def get_pieces(n_pieces: float) -> Group
def point_from_proportion(alpha: float) -> Point3D
def proportion_from_point(point: Point3DLike) -> float
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `n_pieces` | `float` | — | जितने खंडों में काटना है उनकी संख्या (केवल `get_pieces`) |
| `alpha` | `float` | — | पथ का अनुपात 0~1 (केवल `point_from_proportion`) |
| `point` | point | — | अनुपात में वापस उलटने के लिए लक्ष्य बिंदु (केवल `proportion_from_point`) |

> **रिटर्न**: `get_start` / `get_end` **पहला / अंतिम शीर्ष** लौटाते हैं; `point_from_proportion` / `proportion_from_point` "किसी वक्र पर बिंदु लेने" के सामान्य प्रवेश बिंदु हैं, और **आधार क्लास `NotImplementedError` उठाती है**, जबकि `Line` / `Arc` / `VMobject` आदि इन्हें लागू करते हैं; `get_pieces(n)` ऑब्जेक्ट को n खंडों के समूह में काटता है। पहले कुछ बिना-आर्ग्युमेंट वाले मेथड `np.ndarray` / `tuple` लौटाते हैं।

#### उदाहरण: रेखा पर बिंदु लेना और खंड काटना

रेखा के पहले और अंतिम शीर्ष, 25% पर एक लाल बिंदु, `get_pieces(4)` चार ग्रेडिएंट-रंगे खंडों में कटी हुई; वृत्त पर 25% बिंदु लें और उसे `proportion_from_point` से वापस अनुपात में उलटें (`0.25`)।

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        line = Line(LEFT * 3.5, RIGHT * 0.5, color=YELLOW).shift(UP * 1.5)   # a line segment
        self.add(line)   # add to the scene
        print("get_start =", line.get_start().round(2))   # first vertex
        print("get_end =", line.get_end().round(2))   # last vertex
        p = line.point_from_proportion(0.25)   # 25% along the path
        self.add(Dot(color=RED, radius=0.09).move_to(p))   # mark it with a dot
        print("point_from_proportion(0.25) =", p.round(2))
        pieces = line.get_pieces(4)   # cut into 4 segments
        pieces.set_color_by_gradient(RED, BLUE)
        self.add(pieces)   # add to the scene
        win.play(FadeIn(pieces), run_time=1.0)   # the four gradient segments appear
        c = Circle(radius=0.9, color=ORANGE).shift(RIGHT * 3.0 + DOWN * 1.2)   # circle: taking a point on a curve is more intuitive
        self.add(c)   # add to the scene
        q = c.point_from_proportion(0.25)
        print("circle 25% =", q.round(2))
        print("proportion_from_point =", round(c.proportion_from_point(q), 4))   # invert back to a proportion
        win.play(FadeIn(c), run_time=0.9)   # the circle fades in
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

यह कोड क्या करता है: पीली रेखा के `get_start` / `get_end` पहले और अंतिम शीर्ष के निर्देशांक प्रिंट करते हैं; `point_from_proportion(0.25)` पथ के 25% पर बिंदु लेता है और उसे एक लाल बिंदु से चिह्नित करता है (रेखा के बाएँ से एक-चौथाई दूरी पर); `get_pieces(4)` रेखा को चार खंडों में काटता है, उन्हें ग्रेडिएंट से रंगता है और फ़ेड-इन करता है — चारों खंड अलग-अलग रंगों के होते हैं।

निचले दाएँ वृत्त वक्र पर बिंदु लेने और उसे **उलटने** का प्रदर्शन करता है: `point_from_proportion(0.25)` एक बिंदु लेता है और `proportion_from_point(q)` अनुपात `0.25` की सटीकता से वापस गणना करता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-path.mp4" controls width="560"></video>

> नोट: बिना बिंदुओं वाले ऑब्जेक्ट (खाली `Group`) पर `get_start` / `get_end` उठते हैं; पहले `has_points()` जाँचें।
>
> `point_from_proportion` बिंदु को **संचयी चाप लंबाई** से लेता है, जो `Line` / `Arc` / `Circle` जैसे एकसमान पथों के लिए अंतर्ज्ञान से मेल खाता है; `proportion_from_point` के लिए आवश्यक है कि बिंदु **वास्तव में पथ पर स्थित हो** (`Circle` पर यह मापे अनुसार 0.25 लौटाता है, लेकिन थोड़ा भी हटा हुआ होने पर `ValueError: does not lie on this curve` उठाता है)।

### mobject/utils.py रेंडरर आधार-क्लास फ़ैक्टरी — कोई दृश्य नहीं

```python
def get_mobject_class() -> type           # the current renderer's Mobject base class
def get_vectorized_mobject_class() -> type  # VMobject
def get_point_mobject_class() -> type     # PMobject
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| (कोई पैरामीटर नहीं) | — | — | वर्तमान रेंडरर के लिए संबंधित आधार क्लास लौटाता है |

**वीडियो क्यों नहीं है**: ये तीनों फ़ंक्शन **क्लास ऑब्जेक्ट** (`Mobject` / `VMobject` / `PMobject`) लौटाते हैं और स्वयं कोई चित्र उत्पन्न नहीं करते; वे केवल प्रिंट करने के लिए उपयोगी हैं। वे Manim के स्वयं के कोड और प्लगइन लेखकों के लिए मौजूद हैं, और **साधारण एनीमेशन स्क्रिप्ट को उन्हें कॉल करने की न आवश्यकता है न ही चाहिए**:

```python
from real_time_manim import get_mobject_class, get_vectorized_mobject_class, get_point_mobject_class
print(get_mobject_class(), get_vectorized_mobject_class(), get_point_mobject_class())
#<class 'manim.mobject.mobject.Mobject'> <class '...VMobject'> <class '...PMobject'>
```

---

इन्हें भी देखें: [Measurement](03-मापन-आकार-और-स्थितियाँ-पढ़ना.md) | [Screen Frame and Banners](11-स्क्रीन-फ़्रेम-और-ब्रांडेड-बैनर.md)
