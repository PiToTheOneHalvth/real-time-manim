# निर्देशांक रूपांतरण (c2p / p2c / @ / add_coordinates)

निर्देशांक तंत्र में **सबसे अधिक त्रुटि-प्रवण** विषय: डेटा निर्देशांक ⇄ स्क्रीन निर्देशांक। किसी भी एलिमेंट (`Dot`, `Text`, `next_to`, `move_to`) को रखना इसी रूपांतरण-समुच्चय पर निर्भर करता है, और स्केल को हाथ से गणना करना त्रुटियों का स्रोत है।

## x_range और x_length का अर्थ

| रूप | अर्थ |
| --- | --- |
| `x_range=[a, b, s]` | **डेटा रेंज** `[x_min, x_max]` और **टिक चरण** `s`; चरण केवल यह तय करता है कि कितने टिक/लेबल बनाए जाएँ, यह स्केल नहीं बदलता |
| `x_length=L` | स्क्रीन पर अक्ष की **भौतिक लंबाई** (Manim इकाइयाँ) |
| स्केल | `x_length / (b - a)`, प्रति 1 डेटा इकाई Manim इकाइयों की संख्या |
| डिफ़ॉल्ट | `Axes()` → `x_range=[-7,7,1]`, `x_length≈12`, `y_range=[-4,4,1]`, `y_length≈6`; `NumberPlane()` → `x_length=None` (1 डेटा इकाई = 1 Manim इकाई) |
| दो-एलिमेंट टपल | `x_range=[0, 5]`, `[0, 5, 1]` के बराबर है |
| 0 के बिना रेंज | 0 (या निकटतम एंडपॉइंट) को स्वचालित रूप से केंद्र में ले जाती है, और `c2p` फिर भी डेटा निर्देशांक से गणना करता है |

## coords_to_point / c2p (डेटा → स्क्रीन)

```python
def coords_to_point(self, *coords: float | Sequence[float] | np.ndarray) -> np.ndarray
```

एलियस `c2p(*coords)`, और इसे `ax @ (x, y)` के रूप में भी लिखा जा सकता है। किसी भी एलिमेंट को रखने का एकमात्र सही तरीका।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*coords` | `float \| Sequence[float] \| np.ndarray` | आवश्यक | एकल बिंदु `ax.c2p(1, 2)` / `ax.c2p([1, 2])`; बैच `ax.c2p([x0,x1,...], [y0,y1,...])`; 3D के लिए तीसरा आर्ग्युमेंट जोड़ें |

> **लौटाता है**: एक `np.ndarray` जिसका आकार इनपुट से मेल खाता है (एकल बिंदु एक `(3,)` दृश्य निर्देशांक है)।

## point_to_coords / p2c (स्क्रीन → डेटा)

```python
def point_to_coords(self, point: Point3DLike) -> np.ndarray
```

`c2p` का व्युत्क्रम, अक्सर "यह बिंदु ग्राफ़ पर कहाँ है" यह पता लगाने के लिए उपयोग किया जाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | आवश्यक | एक दृश्य बिंदु; आप बिंदुओं की सूची `[RIGHT, [0,1,0]]` भी पास कर सकते हैं |

> **लौटाता है**: एक `np.ndarray` (जैसे `[4.0, 7.0]`); बिंदुओं की सूची पास करने पर 2D ऐरे लौटाता है।

## त्वरित सिंटैक्स संदर्भ (@ ऑपरेटर, केवल तालिका)

```python
ax.c2p(2, 1.5)          # अनुशंसित
ax @ (2, 1.5)           # वही बात (__matmul__)
ax.p2c(point)           # व्युत्क्रम, अनुशंसित
[1.0, 0.5, 0.0] @ ax    # व्युत्क्रम; केवल एक सादा list/tuple ही मान्य है,
                        # np.ndarray पहले numpy द्वारा पकड़ लिया जाता है और त्रुटि देता है -- p2c का उपयोग करें
NumberLine() @ 3        # संख्या-रेखा संस्करण: मान -> बिंदु (अर्थात् n2p)
```

ध्रुवीय संस्करण: `CoordinateSystem.polar_to_point(radius, azimuth)` (एलियस `pr2pt`), `point_to_polar(point)` (एलियस `pt2pr`); आंतरिक रूप से ये `c2p`/`p2c` का त्रिकोणमितीय रूपांतरण हैं, विवरण के लिए [ध्रुवीय और 3D निर्देशांक](07-Polar-and-3D-Coordinates.md) देखें।

#### उदाहरण: `c2p`/`p2c`/`@`/बैच रूपांतरण

यह उदाहरण तीन उपयोग-समुच्चय प्रदर्शित करता है:

- हरा बिंदु `c2p` के माध्यम से बैठता है, और `p2c` से पढ़ा गया परिणाम उसके बगल में दिखाया जाता है।
- पीला बिंदु `@` रूप प्रदर्शित करता है और राउंड-ट्रिप स्व-जाँच के लिए `assert` का उपयोग करता है।
- तीन नीले बिंदु "एक साथ बैच बदलने के लिए दो ऐरे पास करें" प्रदर्शित करते हैं।

```python
import numpy as np

from real_time_manim import Scene, Axes, Dot, Text, VGroup, \
    YELLOW, GREEN, BLUE, GREY_B, UP, DOWN, UR, DL, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class C2PDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("03-c2p-p2c", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखकर दिखाएँ

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=8, y_length=5, tips=False)   # बिना तीरों वाला निर्देशांक तंत्र
        ax.add_coordinates()   # टिक संख्याएँ
        labels = ax.get_axis_labels("x", "y")   # अक्ष के नाम
        lab = Text("p = ax.c2p(2, 1.5)   coords = ax.p2c(p)",
                   font_size=26, color=GREY_B).to_edge(DOWN)   # विधि विवरण लेबल
        win.play(Create(ax), FadeIn(labels), FadeIn(lab), run_time=0.8)   # निर्देशांक तंत्र और लेबल साथ में प्रकट होते हैं

        p = ax.c2p(2, 1.5)   # "c2p": डेटा निर्देशांक -> स्क्रीन निर्देशांक, एलिमेंट रखने का एकमात्र सही तरीका
        dot = Dot(p, color=GREEN)   # c2p परिणाम पर एक हरा बिंदु
        coords = ax.p2c(p)   # "p2c": स्क्रीन निर्देशांक -> डेटा निर्देशांक (c2p का व्युत्क्रम)
        readout = Text("p2c=(%.1f, %.1f)" % (coords[0], coords[1]),   # पढ़ा गया परिणाम स्क्रीन पर दिखाएँ
                       font_size=28, color=GREEN).next_to(dot, UR, buff=0.2)
        win.play(FadeIn(dot), FadeIn(readout), run_time=0.5)   # हरा बिंदु और पढ़ा गया टेक्स्ट फ़ेड इन होते हैं
        win.play(Wait(0.6))   # पढ़ा गया परिणाम देखने के लिए 0.6s रुकें

        q = ax @ (1, -2)   # "@" रूप: ax.c2p(1, -2) के बराबर
        assert np.allclose(ax.p2c(q), [1, -2], atol=1e-6)   # राउंड-ट्रिप स्व-जाँच: p2c(c2p(x)) == x
        dot2 = Dot(q, color=YELLOW)   # @ परिणाम पर एक पीला बिंदु
        tag2 = Text("ax @ (1,-2)", font_size=26, color=YELLOW).next_to(dot2, DL, buff=0.2)
        win.play(FadeIn(dot2), FadeIn(tag2), run_time=0.5)   # पीला बिंदु और लेबल फ़ेड इन होते हैं

        batch = ax.c2p([-3, 0, 3], [-2, 0, 2])   # बैच रूपांतरण: एक साथ 3 बिंदु गणना करने के लिए दो समान-लंबाई ऐरे पास करें
        dots3 = VGroup(*[Dot(pt, color=BLUE) for pt in batch])   # विकर्ण पर रखे गए तीन नीले बिंदु
        win.play(FadeIn(dots3), run_time=0.4)   # तीन नीले बिंदु फ़ेड इन होते हैं
        win.play(Wait(0.6))   # 0.6 s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: हरा बिंदु `ax.c2p(2, 1.5)` द्वारा स्थित किया गया है — निर्देशांक तंत्र का स्केल जो भी हो, `c2p` सही स्क्रीन निर्देशांक देता है। फिर `ax.p2c(p)` स्क्रीन निर्देशांक को वापस `(2.0, 1.5)` में उलट देता है और प्रदर्शित करता है, यह सिद्ध करते हुए कि दोनों व्युत्क्रम हैं। पीला बिंदु `ax @ (1, -2)` से रखा गया है, और `assert np.allclose(ax.p2c(q), [1, -2])` एक राउंड-ट्रिप स्व-जाँच करता है। अंत में `ax.c2p([-3, 0, 3], [-2, 0, 2])` दो समान-लंबाई ऐरे पास करता है और विकर्ण के तीन बिंदुओं को एक साथ बदल देता है — बिंदुओं का बैच रखते समय लूप की तुलना में बहुत तेज़।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/03-Coordinate-Conversion-c2p_p2c.mp4" controls width="560"></video>

> नोट:
>
> - व्युत्क्रम `@` (`point @ ax`) केवल एक सादा `list`/`tuple` लेता है — `np.ndarray` को numpy पकड़ लेता है और मैट्रिक्स गुणन के रूप में व्याख्यायित करता है, जिससे त्रुटि उठती है; व्युत्क्रम दिशा के लिए सदैव `p2c` का उपयोग करें।
> - `c2p` का वापसी मान एक `np.ndarray` है; यह न अपेक्षित करें कि यह `Point` mobject है।

## add_coordinates का विस्तार (केवल तालिका)

`CoordinateSystem.add_coordinates(*axes_numbers, **kwargs)` के लिए त्वरित सिंटैक्स संदर्भ (पूर्ण पैरामीटर विवरण और उदाहरणों के लिए [02-Axes](02-Axes.md) देखें):

| रूप | प्रभाव |
| --- | --- |
| `ax.add_coordinates()` | प्रत्येक अक्ष डिफ़ॉल्ट टिक संख्याओं का उपयोग करता है |
| `ax.add_coordinates(None, [0, 0.5, 1])` | x अक्ष अपना डिफ़ॉल्ट रखता है, y अक्ष केवल दिए गए मान दिखाता है |
| `ax.add_coordinates(range(0, 9, 2), None)` | केवल x अक्ष बदलता है, y अक्ष अछूता रहता है |
| `ax.add_coordinates({1: "Mon", 2: "Tue"}, None)` | dict मैपिंग: मान → मनमाना लेबल (एक `str` स्वचालित रूप से `MathTex` बन जाता है) |
| `ax.add_coordinates(..., font_size=24)` | `**kwargs` को `add_numbers`/`add_labels` को अग्रेषित किया जाता है |

तीन-अक्ष (`ThreeDAxes`) रूप: `ax.add_coordinates(x_labels, None, z_labels)`; लेबल `ax.coordinate_labels` से प्राप्त करें।

---

इन्हें भी देखें: [द्वि-आयामी निर्देशांक तंत्र](02-Axes.md) · [संख्या रेखा विधियाँ](01b-NumberLine-Methods.md) · [ध्रुवीय और 3D निर्देशांक](07-Polar-and-3D-Coordinates.md)