# सदिश और ज्यामिति उपयोगिताएँ (1): space_ops

`utils/space_ops.py` सदिश घूर्णन, कोण, सामान्यीकरण, केन्द्रक, सम्मिश्र-संख्या अदला-बदली और अन्य के लिए ज्यामिति उपयोगिताएँ प्रदान करता है; ये सभी `from manim import ...` के माध्यम से उपलब्ध हैं। RTM सीधे manim कार्यान्वयन का पुन: उपयोग करता है, बिट-समान numpy गणना के साथ।

इस पृष्ठ के तीन उदाहरण किसी अक्ष के चारों ओर सदिश घुमाना, कोण और केन्द्रक, तथा सम-बहुभुज शीर्षों के साथ शूलेस क्षेत्रफल दर्शाते हैं; सभी RTM में रेंडर किए गए हैं। शेष फ़ंक्शन पृष्ठ के उत्तरार्ध में त्वरित तालिका में हैं।

## नामकरण संबंधी सावधानियाँ (पहले यह पढ़ें)

स्रोत में निम्नलिखित नाम **नहीं** हैं, जो अन्य Manim फ़ोर्क/ट्यूटोरियल में आम हैं — इन्हें सीधे न कॉल करें:

| ट्यूटोरियल में दिख सकता है | इस संस्करण (0.21.0) में सही रूप |
| --- | --- |
| `rotation_between_vectors(v1, v2)` | इसे स्वयं संयोजित करें: `rotation_matrix(angle_between_vectors(v1, v2), np.cross(v1, v2))` |
| `angle_between(v1, v2)` | **`angle_between_vectors(v1, v2)`** |
| `get_unit_vector(v)` | `normalize(v)` (`space_ops.normalize`); `Line.get_unit_vector()` एक 2D `Line` मेथड है |
| `complex_to_vec3(z)` | **`complex_to_R3(z)`** |

## `rotate_vector` — किसी अक्ष के चारों ओर सदिश घुमाएँ

```python
rotate_vector(vector: Vector3DLike, angle: float, axis: Vector3DLike = OUT) -> Vector3D
```

`axis` के चारों ओर सदिश को `angle` रेडियन से घुमाता है और नया सदिश लौटाता है (मूल अपरिवर्तित रहता है); "कोण द्वारा नई स्थिति की गणना करने" का सबसे आम साधन, जैसे `rotate_vector(RIGHT, TAU/8)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | आवश्यक | घुमाने के लिए सदिश (2D में z=0 स्वतः जोड़ा जाता है; >3 आयाम होने पर `ValueError` उठता है) |
| `angle` | `float` | आवश्यक | घूर्णन कोण (रेडियन, CCW धनात्मक) |
| `axis` | `Vector3DLike` | `OUT` | घूर्णन अक्ष |

> **लौटाता है**: `Vector3D` (`np.ndarray`).

#### उदाहरण: वही सदिश 45° और 90° घुमाया गया

`RIGHT` से शुरू करके एक धूसर तीर बनाया जाता है; `rotate_vector(RIGHT, PI / 4)` पीला 45° तीर और `rotate_vector(RIGHT, PI / 2)` हरा 90° तीर (ठीक `UP` पर पहुँचता है) देता है, तथा दो चाप घुमाए गए कोणों को चिह्नित करते हैं।

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        title = Text("04-rotate_vector", font_size=34, color=YELLOW).to_edge(UP)   #पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखें

        o = Dot(ORIGIN, radius=0.06, color=WHITE)   #निर्देशांक मूल बिंदु
        v0 = Vector(2.4 * RIGHT, color=GREY_B)   #आधार सदिश: RIGHT स्वयं
        l0 = Text("RIGHT", font_size=18, color=GREY_B).next_to(v0.get_end(), DOWN, buff=0.2)
        win.play(FadeIn(o), Create(v0), FadeIn(l0), run_time=1.3)   #पहले आधार तीर बनाएँ

        v45 = Vector(2.4 * rotate_vector(RIGHT, PI / 4), color=YELLOW)   #डिफ़ॉल्ट अक्ष OUT के चारों ओर 45° CCW घुमाएँ
        a45 = Arc(radius=1.2, start_angle=0, angle=PI / 4, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=5)   #0 → 45° तक चाप
        l45 = Text("rotate(PI/4)", font_size=17, color=YELLOW).next_to(v45.get_end(), UR, buff=0.25)   #45° label (placed outside the arc)
        win.play(Create(a45), Create(v45), FadeIn(l45), run_time=1.3)   #45° घुमाने का परिणाम

        v90 = Vector(2.4 * rotate_vector(RIGHT, PI / 2), color=GREEN)   #90° घुमाएँ: RIGHT ठीक UP बन जाता है
        a90 = Arc(radius=1.7, start_angle=0, angle=PI / 2, arc_center=ORIGIN,
                  color=GREEN, stroke_width=4)   #0 → 90° तक चाप (बड़ा कोणीय विस्तार)
        l90 = Text("rotate(PI/2)", font_size=17, color=GREEN).next_to(v90.get_end(), UP, buff=0.2)   #90° label
        win.play(Create(a90), Create(v90), FadeIn(l90), run_time=1.3)   #90° घुमाने का परिणाम
        note = Text("rotate_vector(v, angle, axis=OUT) returns a new vector",
                    font_size=18, color=YELLOW).to_edge(DOWN)   #नीचे नोट: मूल सदिश अपरिवर्तित रहता है
        win.play(FadeIn(note), run_time=0.8)   #नोट फ़ेड-इन होता है
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: धूसर `RIGHT` तीर बिना घुमाया गया सदिश है, पीला 45° परिणाम है और हरा 90° परिणाम (`RIGHT` को 90° घुमाने पर ठीक `UP` बन जाता है, सीधे ऊपर की ओर)। दोनों चापों की त्रिज्याएँ अलग हैं और वे ओवरलैप नहीं करते, जिससे स्पष्ट होता है कि `angle` स्क्रीन-नॉर्मल `OUT` अक्ष के चारों ओर CCW मापा जाता है; घुमाने के बाद मूल `RIGHT` अछूता रहता है — फ़ंक्शन **नया** सदिश लौटाता है।

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-rotate.mp4" controls width="560"></video>

> नोट:
>
> - `angle` **रेडियन** है, डिग्री नहीं (`45°` का अर्थ `PI / 4` या `45 * DEGREES` है)।
> - "किसी भी अक्ष के चारों ओर" घुमाने के लिए तीसरा आर्ग्युमेंट `axis` दें; 3D में आप अक्सर `X_AXIS` / `Y_AXIS` का उपयोग करेंगे।
> - मैट्रिक्स रूप के लिए `rotation_matrix(angle, axis)` का उपयोग करें।

## कोण, ध्रुवीय कोण और केंद्र: `angle_between_vectors` / `angle_of_vector` / `center_of_mass` / `midpoint`

| सिग्नेचर | अर्थ |
| --- | --- |
| `angle_between_vectors(v1: np.ndarray, v2: np.ndarray) -> float` | दो सदिशों के बीच का कोण, **हमेशा `[0, π]` में** (arctan2 अर्ध-कोण सूत्र, संख्यात्मक रूप से स्थिर) |
| `angle_of_vector(vector) -> float` | xy समतल पर प्रक्षेपित सदिश का ध्रुवीय कोण (`atan2`, `(-π, π]`); `(2, n)` बिंदु-समुच्चय भी स्वीकार करता है और प्रति-बिंदु कोण सरणी लौटाता है |
| `center_of_mass(points: PointNDLike_Array) -> PointND` | बिंदुओं का अंकगणितीय माध्य (समान-भार केन्द्रक) |
| `midpoint(point1, point2)` | दो बिंदुओं का मध्यबिंदु (`center_of_mass([p1, p2])` के लिए शॉर्टकट) |

#### उदाहरण: दो सदिशों के बीच का कोण और एक अनियमित चतुर्भुज का केन्द्रक

दाईं ओर दो लाल और नीले सदिश बनाए जाते हैं और `angle_between_vectors` उनके बीच का कोण मापता है, जिसे एक चाप से चिह्नित किया जाता है (मान उसके पास दिखाया जाता है); निचले बाईं ओर चार बिंदुओं को क्रम से एक अनियमित चतुर्भुज में जोड़ा जाता है, `center_of_mass` एक सुनहरा केन्द्रक बिंदु गिराता है, और निचले किनारे का `midpoint` एक हरा मध्यबिंदु गिराता है।

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AngleCentroidDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        title = Text("04-angle_centroid", font_size=34, color=YELLOW).to_edge(UP)   #पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखें

        a = Vector([2.6, 0.9, 0], color=RED)   #सदिश 1
        b = Vector([1.1, 2.4, 0], color=BLUE)   #सदिश 2
        la = Text("v1", font_size=18, color=RED).next_to(a.get_end(), RIGHT, buff=0.15)
        lb = Text("v2", font_size=18, color=BLUE).next_to(b.get_end(), UP, buff=0.15)
        ang = angle_between_vectors(a.get_end(), b.get_end())   #दोनों सदिशों के बीच का कोण, हमेशा [0, PI] में
        aa, ab = angle_of_vector(a.get_end()), angle_of_vector(b.get_end())   #उनके ध्रुवीय कोण, चाप रखने के लिए उपयोग किए गए
        arc = Arc(radius=1.15, start_angle=aa, angle=ab - aa, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=6)   #दो तीरों के बीच चाप
        lt = Text("%.3f rad" % ang, font_size=17, color=YELLOW).move_to([2.35, 1.55, 0])   #कोण मान
        win.play(Create(a), FadeIn(la), run_time=1.0)   #पहले v1 बनाएँ
        win.play(Create(b), FadeIn(lb), run_time=1.0)   #फिर v2 बनाएँ
        win.play(Create(arc), FadeIn(lt), run_time=1.0)   #कोण मापें

        pts = [np.array([-3.1, -1.0, 0]), np.array([-1.2, -2.0, 0]),   #चार निचले-बाएँ बिंदु (एक अनियमित चतुर्भुज)
               np.array([-0.7, 0.5, 0]), np.array([-2.9, 1.3, 0])]
        quad = Polygon(*pts, color=GREY_B, stroke_width=3)   #बिंदुओं को क्रम से चतुर्भुज में जोड़ें
        pdots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   #चार शीर्ष
        com = center_of_mass(pts)   #केन्द्रक = बिंदुओं का अंकगणितीय माध्य
        star = Dot(com, radius=0.12, color=GOLD)   #केन्द्रक बिंदु
        lc = Text("center_of_mass", font_size=16, color=GOLD).next_to(quad, LEFT, buff=0.3)
        mid = midpoint(pts[0], pts[1])   #निचले किनारे का मध्यबिंदु
        mdot = Dot(mid, radius=0.09, color=GREEN)
        lm = Text("midpoint", font_size=15, color=GREEN).next_to(mdot, DOWN, buff=0.5)
        win.play(Create(quad), FadeIn(pdots), run_time=1.3)   #अनियमित चतुर्भुज
        win.play(FadeIn(star), FadeIn(lc), run_time=0.9)   #केन्द्रक चिह्न
        win.play(FadeIn(mdot), FadeIn(lm), run_time=0.9)   #मध्यबिंदु चिह्न
        note = Text("angle_between_vectors -> [0, PI]", font_size=18, color=YELLOW).to_edge(DOWN)
        win.play(FadeIn(note), run_time=0.8)   #नीचे नोट फ़ेड-इन होता है
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: दाईं ओर दोनों सदिश बनने के बाद, `angle_between_vectors` एक रेडियन मान देता है (स्क्रीन पर `0.808 rad`, लेबल सदिशों के बीच के अंतर में खिसका दिया गया है ताकि वह अब चाप, `v1` सदिश या लेबल को न ढके), और चाप के प्रारंभ और अंत कोण `angle_of_vector` से प्रत्येक सदिश का ध्रुवीय कोण मापकर रखे जाते हैं — कोण अधिकतम `[0, π]` तक हो सकता है, इसलिए क्रम मायने नहीं रखता। निचले बाईं ओर के चार लाल बिंदु एक अनियमित चतुर्भुज में जुड़ते हैं; सुनहरा `center_of_mass` "गुरुत्व-केंद्र" (चार बिंदुओं का अंकगणितीय माध्य, लेबल चतुर्भुज के बाईं ओर अंतर में) पर पड़ता है और हरा `midpoint` ठीक निचले किनारे के मध्य (लेबल आकृति से बाहर, नीचे खिसका हुआ) में बैठता है — केन्द्रक अनियमित आकृतियों के लिए भी काम करता है।

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-angle_centroid.mp4" controls width="560"></video>

> नोट:
>
> - ये फ़ंक्शन सभी **numpy arrays** लेते हैं — `Vector` जैसे mobject के लिए पहले `.get_end()` कॉल करके निर्देशांक प्राप्त करें।
> - `angle_of_vector` केवल xy समतल देखता है (z घटक नज़रअंदाज़ किया जाता है); 3D कोण के लिए हमेशा `angle_between_vectors` का उपयोग करें।

## बहुभुज: `regular_vertices` / `shoelace` / `shoelace_direction`

| सिग्नेचर | अर्थ |
| --- | --- |
| `regular_vertices(n: int, *, radius: float = 1, start_angle: float \| None = None) -> tuple` | `radius` त्रिज्या के वृत्त पर `n` समान दूरी वाले शीर्ष उत्पन्न करता है और `(vertex array, start angle)` लौटाता है; जब `start_angle=None` हो, तो सम `n` 0 से और विषम `n` 90° से शुरू होता है |
| `shoelace(x_y) -> float` | **चिह्नित** क्षेत्रफल के लिए शूलेस सूत्र; इसे `np.array` देना होता है, और कार्यान्वयन `np.trapezoid(y, x)` है — यह **बंद करने वाला किनारा स्वतः नहीं जोड़ता**, इसलिए बंद बहुभुज के लिए पहला बिंदु स्वयं फिर से जोड़ें |
| `shoelace_direction(x_y) -> str` | घुमाव `"CW"` है या `"CCW"` (अपस्ट्रीम परिपाटी: धनात्मक क्षेत्रफल → `"CW"`) |

#### उदाहरण: एक सम पंचभुज और एक दक्षिणावर्त वर्ग का क्षेत्रफल

बाईं ओर, `regular_vertices(5, radius=1.4, start_angle=PI / 2)` पंचभुज के शीर्ष देता है और उन्हें जोड़ा जाता है; लूप को मैन्युअली बंद करने के बाद, `shoelace` चिह्नित क्षेत्रफल देता है (`-4.660` दिखाया गया) और `shoelace_direction` `CCW` देता है। दाईं ओर दक्षिणावर्त क्रम "निचला-बायाँ → ऊपरी-बायाँ → ऊपरी-दायाँ → निचला-दायाँ" वाला वर्ग उसी तरह `4.0` और `CW` देता है — शीर्षों का क्रम बदलें तो क्षेत्रफल का चिह्न भी बदल जाता है।

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        title = Text("04-shoelace_regular_vertices", font_size=34, color=YELLOW).to_edge(UP)   #पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   #शीर्षक लिखें

        verts, sa = regular_vertices(5, radius=1.4, start_angle=PI / 2)   #त्रिज्या-1.4 वाले सम पंचभुज के शीर्ष + प्रारंभ कोण
        poly = Polygon(*verts, color=PURPLE, fill_opacity=0.3, stroke_width=5).shift([-2.3, -0.4, 0])   #बायाँ आधा: सम पंचभुज
        vdots = VGroup(*[Dot(v + np.array([-2.3, -0.4, 0]), radius=0.08, color=GOLD)
                         for v in verts])   #पाँच शीर्षों पर बिंदु
        lv = Text("regular_vertices(n=5, radius=1.4)", font_size=15, color=GREY_B)
        lv.move_to([-2.3, 2.4, 0])   #बाएँ चित्र का शीर्षक
        area = shoelace(np.array(list(verts) + [verts[0]]))   #शूलेस सूत्र: चिह्नित क्षेत्रफल (np.array दें, बंद करने के लिए पहला बिंदु जोड़ें)
        dire = shoelace_direction(np.array(verts))   #घुमाव दिशा: "CW" या "CCW"
        la = Text("shoelace = %.3f" % area, font_size=16, color=PURPLE).move_to([-2.3, -2.35, 0])   #क्षेत्रफल मान
        ld = Text("shoelace_direction = " + dire, font_size=16, color=YELLOW).move_to([-2.3, -2.8, 0])   #दिशा
        win.play(FadeIn(lv), Create(poly), FadeIn(vdots), run_time=1.6)   #पूरा पंचभुज दिखाई देता है
        win.play(FadeIn(la), FadeIn(ld), run_time=1.0)   #क्षेत्रफल और दिशा पंक्तियाँ

        sq = [np.array([1.0, -1.0, 0]), np.array([1.0, 1.0, 0]),   #दायाँ आधा: दक्षिणावर्त क्रम वाला वर्ग
              np.array([3.0, 1.0, 0]), np.array([3.0, -1.0, 0])]   #(निचला-बायाँ → ऊपरी-बायाँ → ऊपरी-दायाँ → निचला-दायाँ)
        sqp = Polygon(*sq, color=TEAL, fill_opacity=0.3, stroke_width=5)
        sqdots = VGroup(*[Dot(p, radius=0.08, color=GREEN) for p in sq])
        ls = Text("clockwise order (4 pts)", font_size=15, color=GREY_B).move_to([2.0, 2.4, 0])   #दाएँ चित्र का शीर्षक
        sarea = shoelace(np.array(sq + [sq[0]]))   #दक्षिणावर्त क्रम + पहला बिंदु बंद → चिह्नित क्षेत्रफल धनात्मक है
        sdir = shoelace_direction(np.array(sq))
        lsa = Text("shoelace = %.1f" % sarea, font_size=16, color=TEAL).move_to([2.0, -2.35, 0])
        lsd = Text("shoelace_direction = " + sdir, font_size=16, color=YELLOW).move_to([2.0, -2.8, 0])
        win.play(Create(sqp), FadeIn(sqdots), FadeIn(ls), run_time=1.3)   #दक्षिणावर्त वर्ग
        win.play(FadeIn(lsa), FadeIn(lsd), run_time=1.0)   #इसका क्षेत्रफल और दिशा
        note = Text("shoelace(np.array) + close the loop", font_size=18, color=YELLOW).to_edge(DOWN, buff=0.35)   #bottom note: must be closed, must be np.array
        win.play(FadeIn(note), run_time=0.8)   #नीचे नोट: बंद होना चाहिए, np.array होना चाहिए
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: बाईं ओर `regular_vertices` पंचभुज के पाँच शीर्ष निकालता है; उन्हें जोड़ने के बाद पहला बिंदु फिर से जोड़ने पर `shoelace` पूरा क्षेत्रफल निकालता है (`-4.660`, ठीक `½·n·r²·sin(2π/n)` का ऋणात्मक)। दाईं ओर वर्ग के शीर्ष जानबूझकर दक्षिणावर्त क्रम में लिए गए हैं, इसलिए क्षेत्रफल धनात्मक `4.0` हो जाता है और `shoelace_direction` `CW` दिखाता है। दोनों उदाहरण मिलकर निष्कर्ष देते हैं: क्षेत्रफल का **निरपेक्ष मान** बहुभुज का आकार है और **चिह्न** घुमाव दिशा से तय होता है। दोनों कॉलमों की क्षेत्रफल/दिशा पंक्तियाँ नीचे के एक साझा आधार-रेखा पर संरेखित हैं और नीचे का नोट सुरक्षित हाशिये में बैठता है, इसलिए दोनों `shoelace_direction` पंक्तियाँ और नोट अब एक-दूसरे को ओवरलैप नहीं करते।

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-polygon.mp4" controls width="560"></video>

> नोट: उदाहरण में दोनों नुकसानदेह बातें दिखाई गई हैं।
>
> - `shoelace` को सादा Python `list` देने पर `TypeError` उठता है (यह `np.array` होना चाहिए), और यह **स्वतः बंद नहीं करता** (पहला बिंदु मैन्युअली अंत में जोड़ना होगा, अन्यथा अंतिम किनारे का योगदान छूट जाता है)।
> - `shoelace_direction` केवल चिह्न देखता है, इसलिए बंद करने वाला बिंदु दिया गया है या नहीं, इससे फ़र्क नहीं पड़ता।

## अन्य `space_ops` फ़ंक्शन (त्वरित तालिका)

जिसमें रोटेशन मैट्रिक्स, Z-अक्ष संरेखण, सम्मिश्र-संख्या अदला-बदली और कम-आवृत्ति वाले टूल शामिल हैं (पैरामीटर और डिफ़ॉल्ट सिग्नेचर और विवरण में समाहित हैं):

| सिग्नेचर | अर्थ |
| --- | --- |
| `rotation_matrix(angle: float, axis: Vector3DLike, homogeneous: bool = False) -> np.ndarray` | किसी भी अक्ष के चारों ओर 3×3 रोटेशन मैट्रिक्स (scipy `Rotation.from_rotvec` का उपयोग करता है); `homogeneous=True` होने पर 4×4 समांग रूप लौटाता है, `axis` पहले सामान्यीकृत किया जाता है |
| `z_to_vector(vector: np.ndarray) -> np.ndarray` | ऐसा SO(3) मैट्रिक्स `M` लौटाता है जिसमें `M @ [0,0,1] = normalize(vector)` होता है; "Z-डिफ़ॉल्ट" फ़ेस/वृत्त/शंकु को कहीं भी उन्मुख करता है, `Cube.generate_points` के भीतर इसके 6 फ़ेस रखने के लिए उपयोग होता है |
| `normalize(vect, fall_back: np.ndarray \| None = None) -> np.ndarray` | इकाई सदिश में सामान्यीकृत करता है; शून्य सदिश के लिए `fall_back` लौटाता है (डिफ़ॉल्ट सभी-शून्य) |
| `compass_directions(n: int = 4, start_vect: np.ndarray = RIGHT) -> np.ndarray` | `start_vect` को हर बार `TAU/n` से घुमाकर `n` समान दूरी वाली दिशाएँ बनाता है (डिफ़ॉल्ट 4 = ऊपर, दाएँ, नीचे, बाएँ) |
| `complex_to_R3(complex_num: complex) -> np.ndarray` | सम्मिश्र → 3D बिंदु: `complex_to_R3(1+1j)` → `[1, 1, 0]` |
| `R3_to_complex(point: Sequence[float]) -> np.ndarray` | 3D बिंदु → सम्मिश्र (केवल पहले दो घटक) |
| `complex_func_to_R3_func(complex_func) -> Callable` | सम्मिश्र फ़ंक्शन को 3D फ़ंक्शन में लपेटता है जिसे सीधे `ParametricFunction`/`Surface` को दिया जा सकता है (`e^z`, `z²` प्लॉट करने के लिए उपयोगी) |
| `norm_squared(v) -> float` | सदिश लंबाई का वर्ग (वर्गमूल नहीं) |
| `cross(v1, v2) -> Vector3D` | 3D क्रॉस गुणनफल (हस्तलिखित `np.cross`) |
| `rotation_about_z(angle) -> np.ndarray` | Z के चारों ओर 3×3 रोटेशन मैट्रिक्स |
| `rotation_matrix_transpose(angle, axis) -> np.ndarray` | रोटेशन मैट्रिक्स का ट्रांसपोज़ (व्युत्क्रम घूर्णन) |
| `rotation_matrix_from_quaternion(quat) -> np.ndarray` | क्वाटरनियन → रोटेशन मैट्रिक्स |
| `rotation_matrix_transpose_from_quaternion(quat) -> list[np.ndarray]` | क्वाटरनियन → ट्रांसपोज़्ड रोटेशन मैट्रिक्स |
| `normalize_along_axis(array, axis) -> np.ndarray` | दिए गए अक्ष के अनुदिश उसी स्थान पर सामान्यीकरण |
| `quaternion_mult(*quats)` | क्वाटरनियन का हैमिल्टन गुणनफल; कोई आर्ग्युमेंट न देने पर तत्समक `[1,0,0,0]` लौटाता है |
| `quaternion_from_angle_axis(angle, axis, axis_normalized=False)` | कोण + अक्ष → क्वाटरनियन |
| `angle_axis_from_quaternion(quaternion)` | क्वाटरनियन → `(angle, axis)` |
| `quaternion_conjugate(quaternion)` | क्वाटरनियन संयुग्मी (काल्पनिक भाग का चिह्न बदलें) |
| `get_unit_normal(v1, v2, tol=1e-6) -> Vector3D` | दो सदिशों के तल का इकाई अभिलंब; डीजनरेट होने पर `DOWN` |
| `line_intersection(line1, line2) -> np.ndarray` | दो **xy-समतल** रेखाओं का प्रतिच्छेदन (प्रत्येक दो बिंदुओं से परिभाषित); समांतर रेखाएँ या z घटक होने पर त्रुटि उठती है |
| `find_intersection(p0s, v0s, p1s, v1s, threshold=1e-5) -> list[Point3D]` | दो अंतरिक्ष रेखाओं (या किरणों) के निकटतम बिंदु; बैच सरणियों का समर्थन करता है |
| `perpendicular_bisector(line, norm_vector=OUT) -> Sequence[np.ndarray]` | दो-बिंदु रेखा के लंब समद्विभाजक के दो अंत बिंदु (अभिलंब निर्दिष्ट किया जा सकता है) |
| `cartesian_to_spherical(vec) -> np.ndarray` | `[x,y,z]` → `[r, theta, phi]` (`theta` दिगंश, `phi` ध्रुवीय) |
| `spherical_to_cartesian(spherical) -> np.ndarray` | `[r, theta, phi]` → `[x,y,z]` |
| `get_winding_number(points) -> float` | मूल बिंदु के चारों ओर बहुभुज की घुमाव संख्या (1 = मूल बिंदु समाहित है) |
| `cross2d(a, b)` | 2D क्रॉस/सारणिक; `(n,2)` बैच का समर्थन करता है |
| `thick_diagonal(dim, thickness=2) -> MatrixMN` | बैंडेड 0/1 मैट्रिक्स उत्पन्न करता है (विकर्ण के पास 1) |
| `earclip_triangulation(verts, ring_ends) -> list` | छिद्रों वाले बहुभुजों के लिए इयर-क्लिप त्रिभुजन सूचकांक (आंतरिक एल्गोरिदम, फ़िल/मेश के लिए) |

प्रदर्शित नहीं: `rotation_matrix` / `rotation_about_z` / `z_to_vector` / क्वाटरनियन परिवार / `normalize` / `norm_squared` / `cross` / `cross2d` और अन्य शुद्ध-numpy मैट्रिक्स फ़ंक्शन — उनका आउटपुट संख्याएँ या सरणियाँ हैं, जो रोटेशन उदाहरण और त्रिकोणमिति तालिका से बिट-दर-बिट मेल खाते हैं, इनका कोई स्वतंत्र दृश्य नहीं है।

`line_intersection` / `find_intersection` / `perpendicular_bisector` — दृश्य रूप से "दो रेखाएँ, एक प्रतिच्छेदन बिंदु" के समान, मान सीधे निर्देशांक से पढ़े जाते हैं।

`complex_to_R3` / `R3_to_complex` / `complex_func_to_R3_func` / `cartesian_to_spherical` / `spherical_to_cartesian` — निर्देशांक तंत्र की अदला-बदली; दृश्य रूप से "बिंदु अपनी जगह पर रहता है" के समतुल्य।

`quaternion_*` / `earclip_triangulation` / `thick_diagonal` — आंतरिक एल्गोरिदम या कम-आवृत्ति वाले टूल, जिनका कोई स्वतंत्र दृश्य अर्थ नहीं है।

---

इन्हें भी देखें: [पथ और अनुक्रम उपयोगिताएँ](04b-रूपांतरण-पथ-और-अनुक्रम-उपयोगिताएँ-paths-simple_functions-iterables.md) | [दिशाएँ और स्थिरांक](03-दिशाएँ-और-गणितीय-स्थिरांक.md)
