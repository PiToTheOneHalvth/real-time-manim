# मापन: आकार और स्थितियाँ पढ़ना

बाउंडिंग-बॉक्स के आकार और विभिन्न महत्वपूर्ण बिंदुओं के निर्देशांक पढ़ना — स्थान-निर्धारण, संरेखण और updater लिखने का आधार। ये सभी केवल-पढ़ने वाली क्वेरी हैं (जैसे `width` जैसी तीन प्रॉपर्टी को छोड़कर), और किसी भी ऑब्जेक्ट की स्थिति नहीं बदलतीं।

## पैरामीटर

### width / height / depth (प्रॉपर्टी, पढ़ें/लिखें)

```python
mob.width / mob.height / mob.depth -> float
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| (पढ़ें) | `float` | — | बाउंडिंग बॉक्स की चौड़ाई / ऊँचाई / गहराई लौटाता है; एक सपाट ऑब्जेक्ट के लिए `depth` `0` होता है |
| (असाइन करें) | `float` | — | असाइनमेंट `scale_to_fit_width(...)` आदि के बराबर है — लक्ष्य आकार तक **समान** स्केल; कथन कुछ भी नहीं लौटाता |

> **रिटर्न**: पढ़ने पर एक `float` मिलता है। "चौड़ाई बिना विकृति के x हो जाए" के लिए `stretch_to_fit_width` का उपयोग करें (देखें [04b-Scaling-Rotation-and-Stretching-Advanced](04b-Scaling-Rotation-and-Stretching-Advanced.md))।

#### उदाहरण: पढ़ना और असाइन करना

एक 4×2 आयत: पहले तीनों आकार प्रिंट होते हैं, फिर `width` को 2.0 असाइन किया जाता है (ऊँचाई समान रूप से 1.0 तक स्केल होती है), फिर `height` को 3.0 असाइन किया जाता है (चौड़ाई समान रूप से 6.0 तक स्केल होती है)।

```python
from real_time_manim import Scene, Rectangle, \
    BLUE
from real_time_manim.vulkan_bind import MLWindow, Wait

class SizeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        rect = Rectangle(width=4.0, height=2.0, color=BLUE, fill_opacity=0.4)   # एक 4×2 आयत
        self.add(rect)   # इसे दृश्य में जोड़ें
        print("initial: width =", rect.width, "height =", rect.height, "depth =", rect.depth)   # 4.0 2.0 0.0
        win.play(rect.animate.set(width=2.0), run_time=0.6)   # "width" असाइन करना = एक समान स्केल
        print("after width=2.0: width =", rect.width, "height =", rect.height)   # 2.0 1.0: ऊँचाई भी समान रूप से स्केल होती है
        win.play(rect.animate.set(height=3.0), run_time=0.6)   # "height" असाइन करना: समान रूप से बड़ा करें
        print("after height=3.0: width =", rect.width, "height =", rect.height)   # 6.0 3.0
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: स्क्रीन पर एक 4×2 आयत आता है, पहले `width=4.0 height=2.0 depth=0.0` प्रिंट करता है; `set(width=2.0)` चलाने से चौड़ाई 2 हो जाती है — ध्यान दें कि ऊँचाई **समान रूप से** 1.0 तक स्केल होती है, इसलिए पहलू अनुपात अपरिवर्तित रहता है; फिर `set(height=3.0)` चलाने से चौड़ाई भी साथ में 6.0 तक बढ़ जाती है। कंसोल की दो पंक्तियाँ इस बात का प्रमाण हैं कि "असाइनमेंट एक समान स्केल है"।

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-size.mp4" controls width="560"></video>

> नोट: प्रॉपर्टी असाइन करना एक **समान** स्केल है (यह अंदर से `scale_to_fit_*` से होकर जाता है); केवल चौड़ाई बढ़ाने के लिए, ऊँचाई बदले बिना, `stretch_to_fit_width` या `stretch` का उपयोग करें। पढ़ने पर हमेशा बाउंडिंग-बॉक्स का आकार मिलता है — `Text` में लाइन-गैप की जगह भी मापी जाती है, इसलिए सटीक लेआउट करते समय सावधान रहें।

### get_center / get_top / get_bottom / get_left / get_right

```python
def get_center() -> Point3D
def get_top() -> Point3D   # get_bottom / get_left / get_right same shape
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| (सभी बिना आर्ग्युमेंट के) | — | — | — |

> **रिटर्न**: `np.ndarray`, आकार `(3,)`। क्रमशः बाउंडिंग-बॉक्स केंद्र और चार किनारे-मध्यबिंदुओं के निर्देशांक; बिना अंतराल के फिट के लिए `next_to(..., UP, buff=0)` के साथ उपयोग करें।

#### उदाहरण: केंद्र और चार किनारे-मध्यबिंदुओं को चिह्नित करना

एक 2.4-by-2.4 वर्ग; पाँच लाल बिंदु `get_center` / `get_top` / `get_bottom` / `get_left` / `get_right` को चिह्नित करते हैं, और निर्देशांक भी प्रिंट होते हैं।

```python
from real_time_manim import Scene, VGroup, Square, Dot, \
    BLUE, RED, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        sq = Square(color=BLUE, side_length=2.4, fill_opacity=0.4)   # एक 2.4-by-2.4 वर्ग
        self.add(sq)   # इसे दृश्य में जोड़ें
        marks = VGroup()   # महत्वपूर्ण-बिंदु चिह्नक
        for name, p in (
            ("center", sq.get_center()),
            ("top", sq.get_top()),
            ("bottom", sq.get_bottom()),
            ("left", sq.get_left()),
            ("right", sq.get_right()),
        ):   # केंद्र और चार किनारे-मध्यबिंदु
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # महत्वपूर्ण बिंदु पर एक लाल बिंदु रखें
            print(name, "=", p.round(2))   # सत्यापन के लिए निर्देशांक प्रिंट करें
        self.add(marks)   # चिह्नकों को दृश्य में जोड़ें
        win.play(FadeIn(marks), run_time=0.5)   # पाँच लाल बिंदुओं को फ़ेड इन करें
        win.play(Wait(0.5))   # 0.5s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: 2.4-by-2.4 वर्ग के पाँचों महत्वपूर्ण बिंदुओं पर — मध्य, ऊपरी-किनारे का मध्यबिंदु, निचले-किनारे का मध्यबिंदु, बाएँ-किनारे का मध्यबिंदु और दाएँ-किनारे का मध्यबिंदु — एक-एक लाल बिंदु रखा जाता है, जिससे एक नज़र में स्पष्ट हो जाता है कि प्रत्येक मेथड कौन-सी स्थिति लौटाती है; कंसोल निर्देशांक भी प्रिंट करता है (जैसे `top = [0. 1.2 0.]`), जो फ़्रेम की पुष्टि करता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-edges.mp4" controls width="560"></video>

> नोट: ये **बाउंडिंग बॉक्स** के किनारे-मध्यबिंदु हैं, आकृति के समोच्च पर स्थित बिंदु नहीं — एक वृत्त के लिए `get_top()` सबसे ऊपर का स्पर्श-बिंदु है, जो ठीक है, लेकिन एक तिरछी रेखा के लिए `get_left()` बॉक्स का बायाँ मध्यबिंदु है, रेखा का बायाँ अंत-बिंदु नहीं (अंत-बिंदुओं के लिए `get_start` / `get_end` का उपयोग करें, देखें [11b-Misc-APIs](11b-Misc-APIs.md))।

### get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point

```python
def get_x(direction: Vector3DLike = ORIGIN) -> float   # get_y / get_z same shape
def get_coord(dim: int, direction: Vector3DLike = ORIGIN) -> float
def get_corner(direction: Vector3DLike) -> Point3D
def get_edge_center(direction: Vector3DLike) -> Point3D
def get_critical_point(direction: Vector3DLike) -> Point3D
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `direction` | vector | `ORIGIN` (`get_corner` आदि के लिए आवश्यक) | घटक के **चिह्न** महत्वपूर्ण बिंदु चुनते हैं (शून्य घटक मध्य मान लेता है), जैसे `UR`=ऊपरी-दाएँ कोना, `DOWN`=निचले-किनारे का मध्यबिंदु |
| `dim` | `int` | — | **केवल** `0`=x, `1`=y, `2`=z (केवल `get_coord`) |

> **रिटर्न**: `get_x` / `get_y` / `get_z` / `get_coord` `float` लौटाते हैं; अंतिम तीन `np.ndarray` लौटाते हैं। `get_corner` / `get_edge_center` `get_critical_point` के अर्थपूर्ण उपनाम हैं (समान कार्यान्वयन); `get_coord` `get_x` / `get_y` / `get_z` का सामान्य संस्करण है। updater लिखते समय `get_x()` जैसी एकल-घटक पढ़त सबसे आम है।

#### उदाहरण: एकल निर्देशांक और कोना-बिंदु पढ़ना

1.5 से दाएँ सरकाया गया एक वर्ग: यह `get_x` / `get_x(LEFT)` / `get_y` / `get_z` / `get_coord` प्रिंट करता है, फिर `get_corner(UR)` / `get_edge_center(DOWN)` / `get_critical_point(LEFT)` पर लाल बिंदु रखता है।

```python
from real_time_manim import Scene, VGroup, Square, Dot, \
    GREEN, RED, UR, DOWN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsGetDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        sq = Square(color=GREEN, side_length=2.0).shift(RIGHT * 1.5)   # 1.5 से दाएँ सरकाया गया एक वर्ग
        self.add(sq)   # इसे दृश्य में जोड़ें
        print("get_x =", sq.get_x(), "| get_x(LEFT) =", sq.get_x(direction=LEFT))   # 1.5 0.5
        print("get_y =", sq.get_y(), "| get_z =", sq.get_z())   # 0.0 0.0
        print("get_coord(0, UR) =", sq.get_coord(0, UR))   # UR कोने का x
        marks = VGroup()   # महत्वपूर्ण-बिंदु चिह्नक
        for name, p in (
            ("corner(UR)", sq.get_corner(UR)),
            ("edge_center(DOWN)", sq.get_edge_center(DOWN)),
            ("critical_point(LEFT)", sq.get_critical_point(LEFT)),
        ):   # कोना / किनारे का मध्यबिंदु / सामान्य महत्वपूर्ण बिंदु
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # महत्वपूर्ण बिंदु पर एक लाल बिंदु रखें
            print(name, "=", p.round(2))   # सत्यापन के लिए निर्देशांक प्रिंट करें
        self.add(marks)   # चिह्नकों को दृश्य में जोड़ें
        win.play(FadeIn(marks), run_time=0.5)   # लाल बिंदुओं को फ़ेड इन करें
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: भुजा 2 के एक वर्ग को 1.5 से दाएँ सरकाया जाता है, इसलिए उसका केंद्र x=1.5 पर और उसका बायाँ किनारा x=0.5 पर है — बिना आर्ग्युमेंट के `get_x()` केंद्र पढ़ता है, `get_x(direction=LEFT)` बायाँ किनारा पढ़ता है, जो बिल्कुल `set_x(..., direction=...)` का रीड-बैक संस्करण है। फिर तीन लाल बिंदु ऊपरी-दाएँ कोने, निचले-किनारे के मध्यबिंदु और बाएँ-किनारे के मध्यबिंदु पर पड़ते हैं, जिसमें `get_corner` / `get_edge_center` / `get_critical_point` क्रमशः अपने स्थान पर हैं; `get_coord(0, UR)` `get_x(UR)` के बराबर है, सत्यापन के लिए प्रिंट किया गया है।

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-coords.mp4" controls width="560"></video>

> नोट: `direction` केवल चिह्न देखता है, परिमाण नहीं; `UR` और `UP + RIGHT` एक ही चीज़ हैं; `get_critical_point` अंतर्निहित सामान्य संस्करण है, और `get_corner` / `get_edge_center` बस याद रखने योग्य उपनाम हैं जिनमें कोई प्रदर्शन अंतर नहीं है। सपाट ऑब्जेक्ट के लिए `get_z` हमेशा 0 होता है और केवल 3D दृश्य में उपयोगी है।

### length_over_dim / get_all_points

```python
def length_over_dim(dim: int) -> float
def get_all_points() -> Point3D_Array
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `dim` | `int` | — | **केवल** `0` चौड़ाई, `1` ऊँचाई, `2` गहराई |

> **रिटर्न**: `length_over_dim` उस आयाम के अनुदिश लंबाई लौटाता है (`width` / `height` का अंतर्निहित कार्यान्वयन), और खाली ऑब्जेक्ट के लिए `0`; `get_all_points` आकार `(N, 3)` का एक ऐरे लौटाता है — self और **सभी वंशजों** के शीर्षों को गहराई-प्रथम क्रम में जोड़कर, संभवतः दोहराव के साथ।

#### उदाहरण: आयामी लंबाइयाँ और बिंदु-बादल

त्रिज्या 1.2 का एक वृत्त: यह तीनों आयामी लंबाइयाँ (2.4 / 2.4 / 0.0) प्रिंट करता है, फिर `get_all_points()` के 32 शीर्षों में से प्रत्येक पर एक छोटा लाल बिंदु रखता है — Bézier नियंत्रण-बिंदुओं का वितरण स्पष्ट रूप से दिखाई देता है।

```python
from real_time_manim import Scene, VGroup, Circle, Dot, \
    YELLOW, RED, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeasurePointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        circ = Circle(radius=1.2, color=YELLOW)   # त्रिज्या 1.2 का एक वृत्त
        self.add(circ)   # इसे दृश्य में जोड़ें
        print("length_over_dim(0/1/2) =", [float(circ.length_over_dim(i)) for i in range(3)])   # 2.4 2.4 0.0
        pts = circ.get_all_points()   # self और प्रत्येक वंशज के सभी शीर्ष
        print("get_all_points =", pts.shape)   # (32, 3)
        cloud = VGroup(*[Dot(color=RED, radius=0.03).move_to(p) for p in pts])   # प्रत्येक शीर्ष पर एक छोटा लाल बिंदु
        self.add(cloud)   # बिंदु-बादल को दृश्य में जोड़ें
        win.play(FadeIn(cloud), run_time=0.6)   # बिंदु-बादल को फ़ेड इन करें: Bézier नियंत्रण-बिंदु
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: त्रिज्या 1.2 के वृत्त के लिए, तीनों आयामों पर `length_over_dim` है चौड़ाई 2.4, ऊँचाई 2.4, गहराई 0.0 (एक सपाट ऑब्जेक्ट); `get_all_points()` वृत्त के सभी 32 Bézier नियंत्रण-बिंदु निकालता है (आकार `(32, 3)`), और प्रत्येक पर एक छोटा लाल बिंदु रखा जाता है — स्क्रीन पर आप देख सकते हैं कि एंकर वृत्त पर पड़ते हैं जबकि हैंडल उसके थोड़ा बाहर रहते हैं, यही "शीर्ष" का वास्तविक अर्थ है।

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-points.mp4" controls width="560"></video>

> नोट: `get_all_points` **पूरे वंश-वृक्ष** (बच्चों सहित) के शीर्षों को जोड़ता है, इसलिए गहराई से नेस्टेड ऑब्जेक्ट होने पर N बड़ा हो जाता है; यदि आप केवल आकार मापना चाहते हैं, तो ऐरे से बाउंडिंग बॉक्स गणना करने के बजाय `width` / `length_over_dim` का उपयोग करें। नियंत्रण-बिंदु ≠ स्ट्रोक पर स्थित बिंदु; वक्र पर स्थिति पाने के लिए `point_from_proportion` का उपयोग करें (देखें [11b-Misc-APIs](11b-Misc-APIs.md))।

### द्रव्यमान केंद्र, सीमा-बिंदु परिवार, और निम्न-स्तरीय आँकड़े

```python
def get_center_of_mass() -> Point3D   # vertex mean
def get_midpoint() -> Point3D          # point at path 50%
def get_boundary_point(direction: Vector3DLike) -> Point3D
def get_zenith() / get_nadir() -> Point3D   # OUT / IN face center in 3D
def get_z_index_reference_point() -> Point3D
def get_points_defining_boundary() -> Point3D_Array
def get_merged_array(array_attr: str) -> np.ndarray
def get_extremum_along_dim(points=None, dim=0, key=0) -> float
def reduce_across_dimension(reduce_func, dim) -> float | None
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `direction` | vector | — | केवल `get_boundary_point`: दिशा के अनुदिश सबसे दूर का शीर्ष |
| `array_attr` | `str` | — | एट्रिब्यूट-नाम स्ट्रिंग, जैसे `"points"`, वंश-वृक्ष पर उस ऐरे को जोड़ता है |
| `points` | point array या `None` | `None` | उपयोग करने का बिंदु-सेट; `None` स्वयं के बिंदुओं का उपयोग करता है |
| `dim` | `int` | `0` | आयाम |
| `key` | `int` | `0` | `1` अधिकतम, `-1` न्यूनतम, `0` माध्यिका |
| `reduce_func` | callable | — | रिडक्शन फ़ंक्शन, जैसे `max` |

> **रिटर्न**: पहले कुछ `np.ndarray` लौटाते हैं (`get_midpoint` `point_from_proportion(0.5)` के बराबर है); `get_points_defining_boundary` आधार क्लास पर डिफ़ॉल्ट रूप से `get_all_points` के समान है, जबकि `VMobject` परिवार केवल समोच्च नमूना-बिंदु लेता है (एक वृत्त में कुल 16 बनाम 32 मापे जाते हैं); `get_extremum_along_dim` / `reduce_across_dimension` `float` लौटाते हैं (खाली ऑब्जेक्ट के लिए `None`)। **अधिकांश उपयोगकर्ताओं को इन्हें सीधे कभी कॉल करने की आवश्यकता नहीं होती** (`get_top` / `length_over_dim` पहले से ही इन्हें रैप करते हैं)।

#### उदाहरण: द्रव्यमान केंद्र, सीमा-बिंदु और आँकड़े

त्रिज्या 1.4 का एक वृत्त: पाँच लाल बिंदु शीर्ष-माध्य, पथ-मध्यबिंदु, UR दिशा में सबसे दूर का बिंदु, zenith और सॉर्टिंग संदर्भ-बिंदु को चिह्नित करते हैं; फिर `get_extremum_along_dim` / `reduce_across_dimension` / `get_merged_array` / `get_points_defining_boundary` के मान कंसोल पर प्रिंट किए जाते हैं।

```python
from real_time_manim import Scene, VGroup, Circle, Dot, \
    BLUE, RED, UR, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class StatsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        c = Circle(radius=1.4, color=BLUE)   # त्रिज्या 1.4 का एक वृत्त
        self.add(c)   # इसे दृश्य में जोड़ें
        marks = VGroup()   # महत्वपूर्ण-बिंदु चिह्नक
        for name, p in (
            ("center_of_mass", c.get_center_of_mass()),
            ("midpoint", c.get_midpoint()),
            ("boundary_point(UR)", c.get_boundary_point(UR)),
            ("zenith", c.get_zenith()),
            ("z_index_ref", c.get_z_index_reference_point()),
        ):   # द्रव्यमान केंद्र और सीमा-बिंदु परिवार (सपाट ऑब्जेक्ट का zenith केंद्र पर पड़ता है)
            marks.add(Dot(color=RED, radius=0.07).move_to(p))   # महत्वपूर्ण बिंदु पर एक लाल बिंदु रखें
            print(name, "=", p.round(2))   # सत्यापन के लिए निर्देशांक प्रिंट करें
        self.add(marks)   # चिह्नकों को दृश्य में जोड़ें
        print("get_extremum_along_dim(key=1/-1) =", c.get_extremum_along_dim(dim=0, key=1), c.get_extremum_along_dim(dim=0, key=-1))   # सबसे दायाँ / सबसे बायाँ x
        print("reduce_across_dimension(max, 0) =", c.reduce_across_dimension(max, 0))   # x पर max रिड्यूस करें
        print("get_merged_array('points') =", c.get_merged_array("points").shape)   # परिवार के शीर्षों का संयोजन
        print("get_points_defining_boundary =", c.get_points_defining_boundary().shape)   # समोच्च नमूना-बिंदु
        win.play(FadeIn(marks), run_time=0.5)   # लाल बिंदुओं को फ़ेड इन करें
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: त्रिज्या 1.4 के एक वृत्त पर पाँच लाल बिंदु रखे जाते हैं — `get_center_of_mass` (शीर्ष-माध्य, जो वृत्त के केंद्र पर पड़ता है), `get_midpoint` (पथ 50% पर स्थित बिंदु, जो **परिधि** पर पड़ता है, पूर्व से भिन्न!), `get_boundary_point(UR)` (UR दिशा में सबसे दूर का शीर्ष), `get_zenith` (सपाट ऑब्जेक्ट में z-मोटाई नहीं होती, इसलिए यह केंद्र पर पड़ता है) और `get_z_index_reference_point` (सॉर्टिंग संदर्भ-बिंदु, भी केंद्र)। फिर कंसोल चार निम्न-स्तरीय आँकड़े प्रिंट करता है: सबसे दायाँ/सबसे बायाँ x, x पर रिड्यूस किया गया max, `points` ऐरे का परिवार-संयोजन आकार (32, 3), और समोच्च नमूना-बिंदु आकार (16, 3)।

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-stats.mp4" controls width="560"></video>

> नोट:
>
> - `get_center_of_mass` **शीर्ष-माध्य** है और `get_midpoint` **पथ-मध्यबिंदु** है; वृत्त के लिए एक केंद्र पर होता है और दूसरा परिधि पर, इसलिए इन्हें मिलाएँ नहीं।
> - `get_zenith` / `get_nadir` केवल 3D ऑब्जेक्ट के लिए अर्थपूर्ण हैं।
> - `get_extremum_along_dim` / `reduce_across_dimension` वही हैं जो `get_top` जैसी मेथड्स के पीछे हैं; खाली ऑब्जेक्ट के लिए वे 0 के बजाय `None` लौटाते हैं, इसलिए अंकगणित में उपयोग करने से पहले खाली होने से बचाव करें।

---

इन्हें भी देखें: [Positioning](02-Positioning.md) · [Updaters](08-Updaters.md)