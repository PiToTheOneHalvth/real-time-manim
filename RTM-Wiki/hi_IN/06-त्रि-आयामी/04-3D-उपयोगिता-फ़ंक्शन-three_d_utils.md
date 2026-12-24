# 3D उपयोगिता फ़ंक्शन (three_d_utils)

`mobject/three_d/three_d_utils.py` मॉड्यूल-स्तरीय उपयोगिता फ़ंक्शन का एक समूह है जो किसी `VMobject` के प्रारंभ/अंत कोने के निर्देशांक, उसके ग्रेडिएंट प्रारंभ/अंत बिंदु, और किसी भी एंकर पर इकाई अभिलंब निकालते हैं; ये सभी सीधे `from manim import ...` के माध्यम से आयात किए जा सकते हैं।

ये फ़ंक्शन केवल **एकल 3D फलक** (एक `VMobject`) के लिए सार्थक हैं: `Cube` या `Sphere` जैसे `VGroup` शेल को पास करने पर परिणाम अपभ्रष्ट हो जाता है (कोने `ORIGIN` पर और अभिलंब `UP` पर गिर जाते हैं), इसलिए पहले `cube[i]` जैसा उप-फलक लें और फिर उसे क्वेरी करें।

## प्रारंभ/अंत कोने और ग्रेडिएंट प्रारंभ/अंत बिंदु

```python
get_3d_vmob_start_corner(vmob: VMobject) -> Point3D
get_3d_vmob_end_corner(vmob: VMobject) -> Point3D
get_3d_vmob_gradient_start_and_end_points(vmob: VMobject) -> tuple[Point3D, Point3D]
get_3d_vmob_end_corner_index(vmob: VMobject) -> int
```

चार कोने/अंतिम-बिंदु क्वेरी फ़ंक्शन: प्रारंभ कोने के निर्देशांक (`points` सूचकांक सदैव 0) और अंत कोने के निर्देशांक (सूचकांक `((len(points)-1)//6)*3`), वह सूचकांक स्वयं, और ग्रेडिएंट प्रारंभ/अंत बिंदु (जो प्रारंभ/अंत कोनों के बराबर होते हैं, `set_stroke`/`set_fill` ग्रेडिएंट के लिए)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | required | क्वेरी करने के लिए 3D सदिश फलक (एकल फलक, `VGroup` शेल नहीं) |

> **लौटाता है**: निर्देशांक लौटाने वाले फ़ंक्शन `Point3D` (`np.ndarray`) लौटाते हैं; `get_3d_vmob_end_corner_index` एक `int` सूचकांक लौटाता है; रिक्त `vmob` के लिए कोने वाले फ़ंक्शन `ORIGIN` लौटाते हैं। `get_3d_vmob_start_corner_index(vmob) -> Literal[0]` भी है, जो सदैव 0 लौटाता है — पृष्ठ के अंत में "प्रदर्शित नहीं" देखें।

#### उदाहरण: प्रारंभ/अंत कोने और अभिलंब मार्कर

एक पारभासी क्यूब का एक फलक लेता है, उसके प्रारंभ कोने (लाल गोला) और अंत कोने (पीला गोला) को चिह्नित करता है, और ग्रेडिएंट अंतिम-बिंदु तथा प्रारंभ/अंत अभिलंब कंसोल पर प्रिंट करता है।

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CornersDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # move_camera आंतरिक रूप से self.play कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        title = Text("04-corners", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        cube = Cube(side_length=2, fill_opacity=0.35, stroke_width=3)   # पारभासी क्यूब
        face = cube[0]   # एक फलक लें (एकल VMobject; ये फ़ंक्शन केवल इसके लिए सार्थक हैं)
        p0 = get_3d_vmob_start_corner(face)   # प्रारंभ-कोने के निर्देशांक (सूचकांक सदैव 0)
        p1 = get_3d_vmob_end_corner(face)   # अंत-कोने के निर्देशांक
        g0, g1 = get_3d_vmob_gradient_start_and_end_points(face)   # ग्रेडिएंट प्रारंभ/अंत बिंदु = प्रारंभ/अंत कोने
        n0 = get_3d_vmob_start_corner_unit_normal(face)   # प्रारंभ कोने पर इकाई अभिलंब
        n1 = get_3d_vmob_end_corner_unit_normal(face)   # अंत कोने पर इकाई अभिलंब
        print("start:", p0, " end idx:", get_3d_vmob_end_corner_index(face), "->", p1)   # क्वेरी परिणाम कंसोल पर प्रिंट करें
        print("gradient:", g0, g1)   # ग्रेडिएंट प्रारंभ/अंत बिंदु केवल प्रारंभ/अंत कोने हैं
        print("normals:", n0, n1)   # प्रारंभ/अंत कोनों पर इकाई अभिलंब
        d0 = Dot3D(p0, radius=0.09, color=RED)   # लाल गोला प्रारंभ कोने को चिह्नित करता है
        d1 = Dot3D(p1, radius=0.09, color=YELLOW)   # पीला गोला अंत कोने को चिह्नित करता है
        a0 = Arrow3D(p0, p0 + 0.8 * n0, color=GREEN, thickness=0.05)   # प्रारंभ कोने पर अभिलंब तीर
        a1 = Arrow3D(p1, p1 + 0.8 * n1, color=GREEN, thickness=0.05)   # अंत कोने पर अभिलंब तीर
        tag = Text("corners(red/yellow) normals(green)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(cube, d0, d1, a0, a1)   #add the cube, corner markers and normal arrows
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # तिरछा दृश्य सेट करें
        win.play(Wait(1.5))   # मार्कर देखने के लिए 1.5s रोकें
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # 90° की परिक्रमा एनिमेट करें
        win.play(Wait(1.6))   # 1.6s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह एक पारभासी क्यूब बनाता है, `cube[0]` से उसका पहला फलक (एकल `VMobject`) लेता है, प्रारंभ कोना `p0`, अंत कोना `p1`, ग्रेडिएंट प्रारंभ/अंत बिंदु और प्रारंभ/अंत इकाई अभिलंब खोजता है, और उन्हें कंसोल पर प्रिंट करता है।

स्क्रीन पर एक लाल गोला प्रारंभ कोने को और एक पीला गोला अंत कोने को चिह्नित करता है, तथा प्रत्येक कोने से उसके अभिलंब के अनुदिश एक हरा तीर खींचा जाता है। 90° परिक्रमा करने पर दिखता है कि दोनों अभिलंब तीर सदैव फलक से लंबवत बाहर की ओर इंगित करते हैं — "फलक-स्थानीय अभिलंब" का सहज अर्थ।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-corners.mp4" controls width="560"></video>

> नोट:
>
> - कंसोल आउटपुट में `end idx: 6` — अंत-कोने का सूचकांक `points` सरणी (`((len-1)//6)*3`) के सापेक्ष गणना किया जाता है, यह फलक/शीर्ष संख्या नहीं है, इसलिए इसे `faces[6]` के रूप में उपयोग न करें।
> - ग्रेडिएंट प्रारंभ/अंत बिंदुओं द्वारा लौटाए गए दो निर्देशांक ठीक प्रारंभ/अंत कोने हैं (`g0 == p0`); यह "प्रारंभ→अंत दिशा के अनुदिश ग्रेडिएंट शेडिंग" जैसे इंटरफ़ेस के लिए तैयार किया गया सुविधा प्रवेश बिंदु है।

## इकाई-अभिलंब क्वेरी

```python
get_3d_vmob_unit_normal(vmob: VMobject, point_index: int) -> Vector3D
get_3d_vmob_start_corner_unit_normal(vmob: VMobject) -> Vector3D
get_3d_vmob_end_corner_unit_normal(vmob: VMobject) -> Vector3D
```

एंकर सूचकांक द्वारा किसी भी स्थिति पर इकाई अभिलंब खोजता है; प्रारंभ/अंत के दो रैपर सदैव 0 / अंत-कोने का सूचकांक पास करने के समतुल्य हैं। अभिलंब उस बिंदु पर फलक के 3D शेडिंग अभिलंब से आता है, और जब `vmob` रिक्त हो तो `UP` पर वापस गिर जाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | required | क्वेरी करने के लिए एकल 3D फलक |
| `point_index` | `int` | required (केवल `get_3d_vmob_unit_normal`) | `points` सरणी में एंकर का सूचकांक |

> **लौटाता है**: `Vector3D` (एक इकाई दिशा सदिश, `np.ndarray`)।

#### उदाहरण: एंकर सूचकांक पर `get_3d_vmob_unit_normal`

क्यूब के पार्श्व फलक के प्रारंभ/मध्य/अंत एंकर लेता है और प्रत्येक पर फलक के लंबवत एक हरा अभिलंब तीर खींचता है।

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FaceNormalsDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # move_camera आंतरिक रूप से self.play कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        title = Text("04-face_normals", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        face = Cube(side_length=2)[1]   # कई एंकर के नमूने के लिए भिन्न फलक (एक पार्श्व) का उपयोग करें
        end_idx = get_3d_vmob_end_corner_index(face)   # points में अंत कोने का सूचकांक
        idxs = [0, end_idx // 2, end_idx]   # तीन एंकर: प्रारंभ / मध्य / अंत
        arrows = VGroup()
        for i in idxs:   # प्रत्येक एंकर पर अभिलंब तीर खींचें
            p = face.points[i]   # एंकर निर्देशांक
            n = get_3d_vmob_unit_normal(face, i)   # एंकर सूचकांक द्वारा इकाई अभिलंब खोजें
            arrows.add(Arrow3D(p, p + 0.7 * n, color=GREEN, thickness=0.05))
        tag = Text("normals at idx 0 / %d / %d" % (end_idx // 2, end_idx),   # तीनों सूचकांक लेबल में डालें
                   font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(face, arrows)   #add this face and three arrows (do not need the whole cube)
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # तिरछा दृश्य सेट करें
        win.play(Wait(1.5))   # तीन अभिलंब तीर देखने के लिए 1.5s रोकें
        self.move_camera(theta=-120 * DEGREES, run_time=2.0)   # 90° की परिक्रमा एनिमेट करें
        win.play(Wait(1.6))   # 1.6s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह क्यूब का केवल एक पार्श्व फलक लेता है (पूरे क्यूब के बिना), अंत-कोने के सूचकांक की गणना के लिए `get_3d_vmob_end_corner_index` का उपयोग करता है, फिर प्रारंभ/मध्य/अंत एंकर लेता है, प्रत्येक पर इकाई अभिलंब खोजता है और एक हरा तीर खींचता है, तथा तीनों सूचकांक लेबल में प्रिंट होते हैं। तीनों तीर एक ही तल के लंबवत हैं और एक ही दिशा में इंगित करते हैं; 90° पार्श्व में परिक्रमा करने पर पुष्टि होती है कि वे वास्तव में "फलक से जुड़े" हैं और उसके साथ घूमते हैं।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-face_normals.mp4" controls width="560"></video>

> नोट:
>
> - `face.points[i]` का सूचकांक और `get_3d_vmob_unit_normal` का `point_index` वही `points`-सरणी सूचकांक हैं; सीमा से बाहर या विषम सूचकांक (Bézier नियंत्रण बिंदु) ज्यामितीय रूप से अर्थहीन अभिलंब दे सकते हैं।
> - एक समतल फलक पर प्रारंभ/मध्य/अंत अभिलंब लगभग समान होते हैं (समतल का अभिलंब स्थिर होता है); अभिलंब को बदलते देखने के लिए आपको वक्र सतह वाला फलक चाहिए।

प्रदर्शित नहीं:

- `get_3d_vmob_start_corner_index(vmob) -> Literal[0]` — यह सदैव `0` लौटाता है, इसमें बदलने के लिए कोई पैरामीटर नहीं और कोई ऐसा फ़्रेम नहीं जो बदले; कंसोल पर भी यह केवल एकल 0 है, इसलिए वीडियो बनाना उचित नहीं है।
- यह फ़ंक्शन समूह शुद्ध गणना है (एक `VMobject` इनपुट लें, एक `ndarray` लौटाएँ); फ़्रेम में लाल/पीले गोले और हरे तीर उनके वापसी मानों का चित्रित परिणाम हैं — फ़ंक्शन स्वयं रेंडरिंग में कोई भाग नहीं लेते।
- पूरे `Cube` या `Sphere` जैसे `VGroup` शेल पर उन्हें सीधे कॉल करने पर परिणाम अपभ्रष्ट हो जाता है: `VGroup` का अपना कोई `points` नहीं होता, इसलिए कोने `ORIGIN` पर और अभिलंब `UP` पर गिर जाते हैं — आपको पहले `cube[i]` जैसा एकल फलक लेना होगा, जैसा उदाहरण करते हैं।

---

इन्हें भी देखें: [बहुफलक](03-बहुफलक-Polyhedron-परिवार-और-उत्तल-हल.md) · [सतहें](02-3D-सतहें-Surface-Sphere-Torus.md)
