# बहुफलक: Polyhedron परिवार और उत्तल हल

सभी बहुफलक `Polyhedron` (`VGroup`) के उपवर्ग हैं: आंतरिक रूप से `.faces` फलक बहुभुज हैं, साथ ही एक `.graph` है जिसके शीर्ष `Dot3D` हैं; दोनों एक updater से जुड़े हैं — `polyhedron.graph[v]` को खींचें और पूरा ठोस उसके साथ विकृत हो जाता है।

यह पृष्ठ कस्टम बहुफलक `Polyhedron`, चार प्लेटोनिक ठोस `Tetrahedron` / `Octahedron` / `Icosahedron` / `Dodecahedron`, और स्वचालित उत्तल हल `ConvexHull3D` को कवर करता है।

## Polyhedron

```python
Polyhedron(vertex_coords: Point3DLike_Array, faces_list: list[list[int]], faces_config: dict[str, str | int | float | bool] = {}, graph_config: dict[str, Any] = {})
```

एक उत्तल बहुफलक जो "शीर्ष-निर्देशांक तालिका + फलक-सूचकांक तालिका" से परिभाषित होता है (OFF फ़ाइलों के पीछे का विचार): प्रत्येक फलक के शीर्ष सूची क्रम में पहले से अंतिम तक स्वचालित रूप से बंद हो जाते हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vertex_coords` | `Point3DLike_Array` | आवश्यक | शीर्ष निर्देशांकों की सूची; सूचकांक शीर्ष संख्या है |
| `faces_list` | `list[list[int]]` | आवश्यक | कौन-से शीर्ष सूचकांक प्रत्येक फलक बनाते हैं |
| `faces_config` | `dict` | `{}` | फलक `Polygon`s के लिए निर्माण पैरामीटर; डिफ़ॉल्ट रूप से `{"fill_opacity": 0.5, "shade_in_3d": True}` इंजेक्ट किया जाता है |
| `graph_config` | `dict` | `{}` | शीर्ष `Graph` के लिए निर्माण पैरामीटर; डिफ़ॉल्ट रूप से `{"vertex_type": Dot3D, "edge_config": {"stroke_opacity": 0}}` इंजेक्ट किया जाता है |

> **रिटर्न**: कोई नहीं (एक इंस्टेंस बनाता है)। आप `.faces` (फलकों का `VGroup`) और `.graph` (एक `Graph`) को सीधे एक्सेस कर सकते हैं, साथ ही `.layout` और `.edges` भी।

#### उदाहरण: `Polyhedron` विविधताएँ

हाथ से लिखा गया 5-शीर्ष वाला वर्ग पिरामिड (4 पार्श्व फलक + 1 आधार); तीसरा पार्श्व फलक पीला और शिखर लाल रंगा जाता है, फिर `graph[4].animate` शिखर को खींचता है — updater पूरे ठोस का विरूपण उठाता है।

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolyhedronDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # सुरक्षा वायरिंग: animate सीधे win.play से चलाया जाता है (केवल move_camera जैसे दृश्य मेथड ही वास्तव में self.play कॉल करते हैं)
        title = Text("03-polyhedron", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        pyramid = Polyhedron(
            vertex_coords=[[1, 1, 0], [1, -1, 0], [-1, -1, 0], [-1, 1, 0], [0, 0, 2]],   # 4 आधार शीर्ष + 1 शिखर
            faces_list=[[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 1, 2, 3]],   # 4 पार्श्व फलक + 1 आधार
            faces_config={"fill_opacity": 0.6, "fill_color": BLUE},   # फलक config: पारदर्शी नीला
        )
        pyramid.shift(LEFT * 2)   # विरूपण के लिए जगह छोड़ने हेतु पूरे को बाएँ शिफ्ट करें
        pyramid.faces[2].set_color(YELLOW)   # तीसरे फलक (एक पार्श्व फलक) को पुनः रंगें
        pyramid.graph[4].set_color(RED)   # शिखर शीर्ष को रंगें
        print("faces:", len(pyramid.faces), "vertices:", len(pyramid.graph))   # कंसोल पर संरचना की पुष्टि करें
        tag = Text("faces[2] / graph[4]", font_size=24, color=GREY_B).next_to(pyramid, DOWN, buff=1.0)
        self.add(pyramid)
        self.add_fixed_in_frame_mobjects(tag)
        tag.move_to([0, -3.1, 0])
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # तिरछा दृश्य सेट करें
        win.play(Wait(1.5))   # रंगे हुए फलक और शीर्ष को देखने के लिए 1.5s रोकें
        win.play(pyramid.graph[4].animate.shift(DOWN + RIGHT * 0.5), run_time=1.7)   # शिखर को खींचें: updater पूरे ठोस को विकृत करता है
        win.play(Wait(1.6))   # 1.6s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले शीर्ष और फलक तालिकाओं से एक पारदर्शी नीला वर्ग पिरामिड बनाता है और विरूपण के लिए जगह छोड़ने हेतु उसे बाएँ शिफ्ट करता है; यह `faces[2]` को पीला और `graph[4]` (शिखर) को लाल रंगता है और संरचना की पुष्टि के लिए फलक/शीर्ष गणनाएँ प्रिंट करता है। तिरछा दृश्य 1.5s रुकने के बाद, `graph[4].animate.shift(...)` शिखर को 1.7s तक नीचे-दाएँ खींचता है — क्योंकि फलक updater के माध्यम से शीर्षों का अनुसरण करते हैं, पूरा पिरामिड वास्तविक समय में एक तिरछे शंकु में धँस जाता है।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-polyhedron.mp4" controls width="560"></video>

> नोट:
>
> - **2026-10-17 को परीक्षण किया गया**: `graph[4].animate.shift(...)` जैसा `.animate` एनिमेशन `_AnimationBuilder` द्वारा बनाया जाता है और सीधे `win.play(builder)` से चलाया जाता है; यह **`self.play` में कॉलबैक नहीं करता** — पहली पंक्ति में `self.play = win.play` सुरक्षा वायरिंग है (वास्तव में `self.play` को `move_camera` जैसा दृश्य मेथड कॉल करता है, जिसका इस उदाहरण में उपयोग नहीं हुआ है)।
> - `faces_list` में सूचकांक `vertex_coords` के क्रम को संदर्भित करते हैं; उन्हें गलत करें तो आपको स्व-प्रतिच्छेदी टूटे फलक मिलेंगे।
> - `fill_color` `faces_config` (एक `Polygon` पैरामीटर) से होकर जाता है, Surface के `set_color` वाले जाल से नहीं।

## Tetrahedron / Octahedron / Icosahedron / Dodecahedron

```python
Tetrahedron(edge_length: float = 1, **kwargs)
Octahedron(edge_length: float = 1, **kwargs)
Icosahedron(edge_length: float = 1, **kwargs)
Dodecahedron(edge_length: float = 1, **kwargs)
```

चार प्लेटोनिक ठोस (4 / 8 / 20 / 12 फलक), सभी `Polyhedron` प्रीसेट; वे इसी तरह `.graph` / `.faces` एक्सेस और शीर्ष विरूपण का समर्थन करते हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `edge_length` | `float` | `1` | किनारे की लंबाई |
| `**kwargs` | `Any` | — | `Polyhedron` को आगे भेजे जाते हैं (`faces_config`, `graph_config`, …) |

#### उदाहरण: चार प्लेटोनिक ठोस

Tetrahedron / Octahedron / Icosahedron / Dodecahedron एक पंक्ति में, ऑक्टाहेड्रोन का एक शीर्ष लाल और एक फलक पीला रंगा हुआ, चारों आकृतियाँ दिखाने के लिए 90° परिक्रमा।

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlatonicDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # move_camera आंतरिक रूप से self.play कॉल करता है, इसलिए पहले इसे विंडो से वायर करें
        title = Text("03-platonic", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        solids = VGroup(
            Tetrahedron(edge_length=1),      # 4-फलक टेट्राहेड्रोन
            Octahedron(edge_length=1),       # 8-फलक ऑक्टाहेड्रोन
            Icosahedron(edge_length=0.9),    # 20-फलक आइकोसाहेड्रोन
            Dodecahedron(edge_length=0.7),   # 12-फलक डोडेकाहेड्रोन
        ).arrange(RIGHT, buff=1.2)   # एक पंक्ति में बाएँ से दाएँ व्यवस्थित करें
        solids.to_edge(DOWN, buff=1.4)   # शीर्षक के लिए जगह छोड़ने हेतु इसे थोड़ा नीचे करें
        octa = solids[1]   # एट्रिब्यूट एक्सेस दिखाने के लिए ऑक्टाहेड्रोन लें
        octa.graph[0].set_color(RED)   # एक शीर्ष रंगें (graph शीर्ष Graph है)
        octa.faces[2].set_color(YELLOW)   # एक फलक रंगें (faces फलक VGroup है)
        tag = Text("tetra / octa / icosa / dodeca", font_size=24, color=GREY_B).next_to(solids, DOWN, buff=1.0)
        self.add(solids)   #add the four solids to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # तिरछा दृश्य सेट करें
        win.play(Wait(1.5))   # चारों ठोस देखने के लिए 1.5s रोकें
        self.move_camera(theta=-120 * DEGREES, run_time=2.3)   # 90° परिक्रमा एनिमेट करें
        win.play(Wait(1.6))   # 1.6s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह चारों प्लेटोनिक ठोसों को घटती किनारे-लंबाई के साथ फ़्रेम के निचले भाग में एक पंक्ति में बिछाता है और एक ज़मीनी लेबल जोड़ता है; फिर संरचना एक्सेस दिखाने के लिए दूसरे (ऑक्टाहेड्रोन) को लेता है — `graph[0]` लाल और `faces[2]` पीला रंगा जाता है। तिरछा दृश्य 1.5s रुकने के बाद यह 90° परिक्रमा करता है, जिससे आइकोसाहेड्रोन का लगभग-गोलाकार रूप और मुड़ते समय डोडेकाहेड्रोन के बड़े पंचकोणीय फलकों का शेडिंग बदलाव दिखता है।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-platonic.mp4" controls width="560"></video>

> नोट: समान `edge_length` पर चारों ठोस दृश्य आकार में बहुत भिन्न होते हैं (अलग शीर्ष गणनाएँ), इसलिए उदाहरण उन्हें संतुलित रखने के लिए इसे घटाता है। `graph` एक `Graph` है और `faces` एक `VGroup`, जिन्हें पूर्णांक सूचकांक से एक्सेस किया जाता है; शीर्ष डिफ़ॉल्ट रूप से `Dot3D` हैं और किनारों पर डिफ़ॉल्ट रूप से कोई स्ट्रोक नहीं होता (`stroke_opacity: 0`), इसलिए रंग केवल बिंदुओं और फलकों पर दिखता है।

## ConvexHull3D

```python
ConvexHull3D(*points: Point3D, tolerance: float = 1e-5, **kwargs)
```

3D बिंदुओं के एक सेट को देखते हुए, स्वचालित रूप से उत्तल हल को `Polyhedron` के रूप में गणना करता है (शीर्ष + फलक + किनारे सभी निकाले गए), "बिखरे बिंदुओं से घिरी आकृति" को विज़ुअलाइज़ करने के लिए।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*points` | `Point3D` | आवश्यक | हल में भाग लेने वाले बिंदु (पोज़िशनल आर्ग्युमेंट, सूची नहीं) |
| `tolerance` | `float` | `1e-5` | quickhull संख्यात्मक सहनशीलता |
| `**kwargs` | `Any` | — | `Polyhedron` को आगे भेजे जाते हैं (`faces_config`, `graph_config`, …) |

#### उदाहरण: `ConvexHull3D` उत्तल हल की गणना करता है

6 बिखरे बिंदु (छोटे लाल गोलों से चिह्नित), स्वचालित रूप से पारदर्शी हरे उत्तल हल में घिरे हुए, लिफ़ाफ़े को दिखाने के लिए 90° परिक्रमा।

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HullDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # move_camera आंतरिक रूप से self.play कॉल करता है, इसलिए पहले इसे विंडो से वायर करें
        title = Text("03-hull", font_size=34, color=YELLOW).to_edge(UP)   # उदाहरण शीर्षक
        self.add_fixed_in_frame_mobjects(title)   # शीर्षक को स्क्रीन पर पिन करें
        pts = [[1.9, 0.4, -1.5], [-0.9, 1.2, 0.6], [0.4, 0.4, -1.8],   # 6 3D बिंदु
               [-1.5, -0.8, -0.5], [0.8, -1.4, 0.9], [-0.2, 0.1, 2.0]]
        hull = ConvexHull3D(*pts, faces_config={"fill_opacity": 0.4, "fill_color": GREEN})   # स्वचालित रूप से बहुफलक के रूप में उत्तल हल की गणना करें
        dots = VGroup(*[Dot3D(p, radius=0.08, color=RED) for p in pts])   # मूल बिंदुओं को छोटे लाल गोलों से चिह्नित करें
        tag = Text("ConvexHull3D(*points)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(hull, dots)   #add the hull and its points to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # तिरछा दृश्य सेट करें
        win.play(Wait(1.5))   # हल लिफ़ाफ़ा देखने के लिए 1.5s रोकें
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # 90° परिक्रमा एनिमेट करें
        win.play(Wait(1.6))   # 1.6s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह अंतरिक्ष में 6 बिंदु बिखेरता है और उन्हें छोटे लाल गोलों से चिह्नित करता है; `ConvexHull3D(*pts)` एक ही चरण में उन सभी को घेरने वाले हल की गणना करता है (पारदर्शी हरा, भीतरी लाल बिंदु दिखाई देते हैं), साथ में एक ज़मीनी लेबल। तिरछा दृश्य 1.5s रुकने के बाद यह 90° परिक्रमा करता है, और किनारे से आप देख सकते हैं कि हल सबसे बाहरी बिंदुओं को "कसकर पकड़ता" है और बाहर उभरता है, जबकि भीतर के बिंदु पारदर्शी फलकों के पीछे लिपटे रहते हैं।

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-hull.mp4" controls width="560"></video>

> नोट:
>
> - `ConvexHull3D` पोज़िशनल आर्ग्युमेंट लेता है (`ConvexHull3D(*pts)`); एकल सूची न पास करें।
> - 4 से कम बिंदुओं के साथ, या सभी बिंदु सह-तलीय होने पर, कोई ठोस हल नहीं निकाला जा सकता और यह अपभ्रष्ट हो जाता है; जब तक बिंदु सेट संख्यात्मक रूप से दुर्बल-स्थिति में न हो, `tolerance` को उसके डिफ़ॉल्ट पर रहने दें।

---

इन्हें भी देखें: [सतहें](02-3D-सतहें-Surface-Sphere-Torus.md) · [3D उपयोगिताएँ](04-3D-उपयोगिता-फ़ंक्शन-three_d_utils.md)
