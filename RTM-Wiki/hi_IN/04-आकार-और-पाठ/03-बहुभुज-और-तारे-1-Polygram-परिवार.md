# बहुभुज और तारे (1): Polygram परिवार

इस अनुभाग की कक्षाएँ `mobject/geometry/polygram.py` में परिभाषित हैं और सभी `Polygram` → `VMobject` से विरासत में मिलती हैं: हाथ से बनाए गए बहुभुज, सम बहुभुज, तारे, और सर्व-उपयोगी कोना-गोलाई विधि।

`Polygram` / `Polygon` / `Triangle` मूल पथ का उपयोग करते हैं। `Star(Polygon)` (`polygram.py:465`) भी एक बहुभुज है और **मूल** `_send_polygon` (`paint.py:1036`) का उपयोग करता है, जिसमें `tests/test_polygram_groups.py:195` में एक समर्पित एसर्शन है ("एक `Star` 10 शीर्षों का एक समूह है"), अब कोई "सामान्य बेज़ियर फ़ॉलबैक" नहीं; `RegularPolygram` / `RegularPolygon` / `round_corners` इस पृष्ठ के उदाहरणों के साथ रेंडर होते हैं।

इस पृष्ठ के दोनों उदाहरण (`polygons` / `stars_round`) 2026-10-17 को रेंडर हुए और (`frames>4.0` सभी 0)।

## पैरामीटर

### Polygram, Polygon, RegularPolygon (इस पृष्ठ के उदाहरणों में), Triangle

```python
def __init__(self, *vertex_groups: ArrayLike, color: ManimColor = BLUE,
             **kwargs: Any) -> None:  # Polygram

def __init__(self, *vertices: ArrayLike, **kwargs: Any) -> None:  # Polygon

def __init__(self, n: int = 6, **kwargs: Any) -> None:  # RegularPolygon

def __init__(self, **kwargs: Any) -> None:  # Triangle
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | आवश्यक | (`Polygram`) **प्रत्येक स्थितीय आर्ग्युमेंट = शीर्षों का एक समूह**, और प्रत्येक समूह स्वयं बिंदुओं की सूची है: `Polygram([p1, p2, p3, p4])` लिखें; सीधे एकल बिंदु पास करने पर (`Polygram(p1, p2, ...)`) `IndexError` आता है (सत्यापित) |
| `color` | `ManimColor` | `BLUE` | रंग (डिफ़ॉल्ट रूप से नीला; सभी उदाहरण इसे स्पष्ट रूप से बदलते हैं) |
| `*vertices` | `array-like...` | आवश्यक | (`Polygon`) शीर्ष निर्देशांक; उन्हें क्रम से जोड़ने के बाद यह **स्वतः बंद हो जाता है**; `[x, y]` में z छोड़ा जाता है, जिसे 0 के रूप में भरा जाता है |
| `n` | `int` | `6` | (`RegularPolygon`) भुजाओं की संख्या; ≥3 पूर्णांक **स्वीकार करता है** |
| `radius` | `float` | `1` | (विरासत में प्राप्त) परित्रिज्या, `RegularPolygon` / `Triangle` में साझा |
| `start_angle` | `float \| None` | `None` | (विरासत में प्राप्त) प्रारंभ कोण; `None` इसे प्रत्येक आकार के अनुसार स्वतः चुनता है |

> **रिटर्न**: एक बंद बहुभुज ऑब्जेक्ट। सामान्य विधियाँ: `get_vertices()` सभी शीर्षों की सरणी लौटाता है (उदाहरण 2 इसे शीर्ष बिंदु रखने के लिए उपयोग करता है); `round_corners(...)` के लिए दूसरा उपखंड देखें। `Triangle` ≡ `RegularPolygon(n=3)` का विशेष रूप है जो केवल `n` लिखने से बचाता है।

#### उदाहरण: उलझी हुई बो टाई, एक अनियमित चतुर्भुज, एक समबाहु त्रिभुज, और n बदलना

ऊपरी पंक्ति में तीन आकार हैं: `Polygram` अपने चार शीर्षों को जानबूझकर "ऊपर-बाएँ → नीचे-दाएँ → ऊपर-दाएँ → नीचे-बाएँ" के रूप में इंटरलीव करता है और इसके किनारे **स्वयं को काटते हुए** बो टाई बनाते हैं (क्रम ही आकार तय करता है); `Polygon` भरे हुए चतुर्भुज के लिए चार शीर्षों को सामान्य क्रम में लेता है; `Triangle()` एक समबाहु त्रिभुज देता है। निचली पंक्ति `RegularPolygon` पर केवल `n` बदलती है, जिससे n=4 / 6 / 8 का समूह बनता है।

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("03-Polygram / Polygon / RegularPolygon / Triangle", font_size=26, color=YELLOW)
        title.to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        # —— Polygram: शीर्षों का एक समूह = एक स्थितीय आर्ग्युमेंट, उलझा क्रम स्वयं को काट सकता है ——
        pb = Polygram([[-5.6, 2.0, 0], [-2.6, 0.8, 0], [-3.6, 2.0, 0], [-4.6, 0.8, 0]],
                      color=TEAL, stroke_width=5)   # शीर्ष "ऊपर-बाएँ → नीचे-दाएँ → ऊपर-दाएँ → नीचे-बाएँ" क्रम में इंटरलीव्ड
        cap1 = Text("Polygram (crossed order)", font_size=20, color=GREY_B).move_to([-4.6, 0.4, 0])
        win.play(Create(pb), FadeIn(cap1), run_time=1.3)   # बो टाई + कैप्शन बनाएँ

        # —— Polygon: शीर्ष क्रम में जोड़ता है, बंद करता है, और भरा जा सकता है ——
        pg = Polygon([-1.6, 2.0, 0], [1.6, 2.0, 0], [0.9, 0.7, 0], [-0.7, 0.7, 0],
                     color=GREEN, fill_opacity=0.55, stroke_width=5)   # चार शीर्षों वाला अनियमित चतुर्भुज
        cap2 = Text("Polygon(*vertices)", font_size=20, color=GREY_B).move_to([0, 0.4, 0])
        win.play(Create(pg), FadeIn(cap2), run_time=1.3)   # चतुर्भुज + कैप्शन बनाएँ

        # —— Triangle: एक समबाहु त्रिभुज (n=3 का विशेष रूप) ——
        tri = Triangle(radius=1.2, color=BLUE, fill_opacity=0.55).shift([4.6, 1.5, 0])   # समबाहु त्रिभुज
        cap3 = Text("Triangle()", font_size=20, color=GREY_B).move_to([4.6, 0.4, 0])
        win.play(Create(tri), FadeIn(cap3), run_time=1.2)   # त्रिभुज + कैप्शन बनाएँ

        # —— RegularPolygon: n बदलते ही आकार बदल जाता है ——
        r4 = RegularPolygon(n=4, radius=1.1, color=PURPLE, fill_opacity=0.55).shift([-4.6, -1.5, 0])   # n=4
        r6 = RegularPolygon(n=6, radius=1.1, color=ORANGE, fill_opacity=0.55).shift([0, -1.5, 0])   # n=6
        r8 = RegularPolygon(n=8, radius=1.1, color=BLUE, fill_opacity=0.55).shift([4.6, -1.5, 0])   # n=8
        cap4 = Text("RegularPolygon(n=4 / 6 / 8)", font_size=22, color=GREY_B).move_to([0, -2.8, 0])
        win.play(Create(r4), run_time=1.0)   # n=4 बनाएँ
        win.play(Create(r6), run_time=1.0)   # n=6 बनाएँ
        win.play(Create(r8), FadeIn(cap4), run_time=1.0)   # n=8 + कैप्शन बनाएँ
        win.play(Wait(1.6))   # 1.6 सेकंड रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: ऊपरी पंक्ति में तीन आकार अगल-बगल हैं।

- ऊपर बाएँ एक बो-टाई `Polygram` है — "वही चार बिंदु, जैसे ही आप उन्हें लिखने का क्रम बदलते हैं, स्वयं को काटने लगते हैं"।
- बीच में हरा `Polygon` चार बिंदुओं को क्रम से जोड़ता है, बंद करता है, और भरता है।
- ऊपर दाएँ `Triangle()` सीधे एक समबाहु त्रिभुज देता है।

निचली पंक्ति के तीन सम बहुभुज **केवल `n` में भिन्न हैं** (4 बैंगनी / 6 नारंगी / 8 नीला), जो सीधे दर्शाता है कि "भुजाओं की संख्या बदलते ही आकार बदल जाता है"।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-polygons.mp4" controls width="560"></video>

> नोट:
>
> - `Polygram` का शीर्ष समूह **पूरे रूप में एक स्थितीय आर्ग्युमेंट में डालना होता है** (बिंदु सूचियों की सूची); सीधे एकल बिंदु पास करने पर `IndexError` आता है — `Polygon` वह है जो प्रति शीर्ष एक स्थितीय आर्ग्युमेंट लेता है।
> - शीर्षों का क्रम तय करता है कि किनारे कैसे जुड़ेंगे, इसलिए बिंदुओं को उसी क्रम में दें जो आपके इच्छित किनारे बनाए।
> - `radius` का डिफ़ॉल्ट 1 है, जो बहुत छोटा है; संयोजन करते समय आवश्यकतानुसार इसे बड़ा करना याद रखें।

### RegularPolygram (इस पृष्ठ के उदाहरणों में), Star (मूल `_send_polygon`), Polygram.round_corners (इस पृष्ठ के उदाहरणों में)

```python
def __init__(self, num_vertices: int, *, density: int = 2, radius: float = 1,
             start_angle: float | None = None, **kwargs: Any) -> None:  # RegularPolygram

def __init__(self, n: int = 5, *, outer_radius: float = 1,
             inner_radius: float | None = None, density: int = 2,
             start_angle: float = TAU / 4, **kwargs: Any) -> None:  # Star

def round_corners(self, radius: float = 0.5,
                  evenly_distribute_anchors: bool = False,
                  components_per_rounded_corner: int = 2) -> Self:  # Polygram.round_corners
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `num_vertices` / `n` | `int` | आवश्यक / `5` | कुल शीर्षों (कोनों) की संख्या; ≥3 पूर्णांक **स्वीकार करता है** |
| `density` | `int` | `2` | कनेक्शन घनत्व — हर इतने बिंदुओं पर एक रेखा जोड़ें: `1` = सम बहुभुज, `2` = दो-नोकीय तारा / पेंटाग्राम वायरफ़्रेम; `Star` पर यह केवल तब लागू होता है जब `inner_radius=None` हो |
| `radius` | `float` | `1` | (`RegularPolygram`) परित्रिज्या |
| `outer_radius` | `float` | `1` | (`Star`) बाहरी शीर्ष त्रिज्या |
| `inner_radius` | `float \| None` | `None` | (`Star`) भीतरी शीर्ष त्रिज्या; `None` इसे `density` से व्युत्पन्न करता है (मानक अनुपात के लिए इसे `None` ही रहने दें) |
| `start_angle` | `float \| None` | `None` / `TAU/4` | प्रारंभ कोण / घूर्णन; `Star` का डिफ़ॉल्ट `TAU/4` है ताकि एक नोक ऊपर की ओर रहे |
| `radius` | `float` | `0.5` | (`round_corners`) कोने की त्रिज्या; 0 ~ सबसे छोटी भुजा के आधे तक **स्वीकार करता है** |
| `evenly_distribute_anchors` | `bool` | `False` | एंकरों को समान रूप से वितरित करें; **इसे न बदलें** |
| `components_per_rounded_corner` | `int` | `2` | प्रति गोल कोने में खंडों की संख्या; **इसे न बदलें** |

> **रिटर्न**: एक तारा / गोल कोनों वाला बहुभुज ऑब्जेक्ट (`round_corners` **स्वयं को** लौटाता है और चेन करने योग्य है — उदाहरण इसे निर्माण श्रृंखला के बिल्कुल अंत में कॉल करता है)। `RegularPolygram` `RegularPolygon` और `Star` के पीछे साझा जनरेटर है; `get_vertices()` इन पर भी काम करता है।

#### उदाहरण: तीन तारे, दो कोना-त्रिज्याओं वाला वही समलंब, और शीर्ष बिंदु

ऊपरी पंक्ति में तीन तारे हैं: हाथ से दी गई भीतरी त्रिज्या वाला सुनहरा पेंटाग्राम, `RegularPolygram(density=2)` से **वायरफ़्रेम** पेंटाग्राम (जिसकी अपनी क्रॉसिंग रेखाएँ अंतर्निहित हैं), और सात-नोकीय तारा जिसका `inner_radius=None` व्युत्पन्न करने के लिए `density=3` पर छोड़ा गया है। निचली पंक्ति में समान समलंबों का एक जोड़ा है जो केवल `round_corners` त्रिज्या बदलता है (0.15 बनाम 0.55), और सुदूर दाएँ षट्भुज `get_vertices()` का उपयोग करके प्रत्येक शीर्ष पर एक पीला बिंदु रखता है।

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StarsRoundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("03-Star / RegularPolygram / round_corners / get_vertices",
                     font_size=22, color=YELLOW).to_edge(UP, buff=0.2)   # page title
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        # —— पहली पंक्ति: तीन तारे ——
        s5 = Star(n=5, outer_radius=1.1, inner_radius=0.45, color=GOLD, fill_opacity=0.9)
        s5.shift([-4.7, 1.3, 0])   # हाथ से दी गई भीतरी त्रिज्या वाला पेंटाग्राम
        cap1 = Text("Star(inner_radius=0.6)", font_size=19, color=GREY_B).move_to([-4.7, -0.05, 0])
        win.play(Create(s5), FadeIn(cap1), run_time=1.2)   # सुनहरा पेंटाग्राम + कैप्शन बनाएँ

        rp = RegularPolygram(5, density=2, radius=1.1, color=TEAL, stroke_width=5)
        rp.shift([-0.6, 1.3, 0])   # पेंटाग्राम आधार कक्षा: हर दूसरे बिंदु को जोड़ें (क्रॉसिंग रेखाएँ अंतर्निहित)
        cap2 = Text("RegularPolygram(density=2)", font_size=19, color=GREY_B).move_to([-0.6, -0.05, 0])
        win.play(Create(rp), FadeIn(cap2), run_time=1.2)   # पेंटाग्राम वायरफ़्रेम + कैप्शन बनाएँ

        s7 = Star(n=7, outer_radius=1.1, density=3, color=BLUE, fill_opacity=0.6)
        s7.shift([4.6, 1.3, 0])   # सात-नोकीय तारा: inner_radius को density पर व्युत्पन्न करने के लिए छोड़ा गया
        cap3 = Text("Star(n=7, density=3)", font_size=19, color=GREY_B).move_to([4.6, -0.05, 0])
        win.play(Create(s7), FadeIn(cap3), run_time=1.2)   # सात-नोकीय तारा + कैप्शन बनाएँ

        # —— दूसरी पंक्ति: समान समलंब, केवल कोने की त्रिज्या में भिन्न ——
        t1 = Polygon([-5.9, -0.7, 0], [-3.3, -0.7, 0], [-3.7, -2.5, 0], [-5.5, -2.5, 0],
                     color=ORANGE, fill_opacity=0.55).round_corners(0.15)   # हल्की गोलाई
        cap4 = Text("round_corners(0.15)", font_size=19, color=GREY_B).move_to([-4.6, -2.85, 0])
        win.play(Create(t1), FadeIn(cap4), run_time=1.2)   # हल्के गोल समलंब + कैप्शन बनाएँ

        t2 = Polygon([-2.7, -0.7, 0], [-0.1, -0.7, 0], [-0.5, -2.5, 0], [-2.3, -2.5, 0],
                     color=PURPLE, fill_opacity=0.55).round_corners(0.55)   # भारी गोलाई
        cap5 = Text("round_corners(0.55)", font_size=19, color=GREY_B).move_to([-1.4, -2.85, 0])
        win.play(Create(t2), FadeIn(cap5), run_time=1.2)   # भारी गोल समलंब + कैप्शन बनाएँ

        # —— get_vertices(): प्रत्येक शीर्ष को चिह्नित करें ——
        hexa = RegularPolygon(n=6, radius=1.1, color=BLUE, fill_opacity=0.3).shift([4.6, -1.6, 0])   # एक खाली षट्भुज
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in hexa.get_vertices()])   # शीर्षों पर पीले बिंदु रखें
        cap6 = Text("get_vertices() -> dots", font_size=19, color=GREY_B).move_to([4.6, -2.85, 0])
        win.play(Create(hexa), run_time=1.0)   # पहले षट्भुज बनाएँ
        win.play(FadeIn(dots), FadeIn(cap6), run_time=1.0)   # पीले शीर्ष बिंदु + कैप्शन
        win.play(Wait(1.6))   # 1.6 सेकंड रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: ऊपरी पंक्ति के तीन तारे आकार निर्धारित करने का एक-एक तरीका दर्शाते हैं।

- सुनहरे तारे को हाथ से `inner_radius=0.6` दिया गया है (अधिक नुकीली नोकें)।
- हरा-नीला `RegularPolygram(5, density=2)` स्वयं जनरेटर दिखाता है (एक वायरफ़्रेम जिसके पाँच किनारे एक-दूसरे को काटते हैं)।
- नीले तारे में सात नोकें हैं और यह अपनी भीतरी त्रिज्या को `density=3` पर व्युत्पन्न करने के लिए छोड़ता है।

निचली पंक्ति के दोनों समलंबों के **आकार समान हैं** और केवल `round_corners` त्रिज्या में भिन्न हैं, 0.15 केवल हल्का गोल करता है और 0.55 स्पष्ट रूप से गोल करता है। सुदूर दाएँ षट्भुज पहले खाली आकार बनाता है, फिर `get_vertices()` द्वारा लौटाए गए छह शीर्षों में से प्रत्येक पर एक पीला बिंदु रखता है, जो "शीर्ष संख्या = 6" सत्यापित करता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-stars_round.mp4" controls width="560"></video>

> नोट:
>
> - `density=1` के साथ, `RegularPolygram` एक सम बहुभुज में बदल जाता है (आकार `RegularPolygon` जैसा ही)।
> - `Star` का `density` केवल तब प्रभावी होता है जब `inner_radius=None` हो — जब दोनों दिए जाते हैं, तो `inner_radius` जीतता है।
> - `round_corners` एक **चेन करने योग्य विधि** है (यह स्वयं को लौटाता है); सबसे छोटी भुजा के आधे से बड़ी त्रिज्या भुजा को पूरी तरह खा जाती है और आकार को विकृत कर देती है, और 1.8 ऊँचे उदाहरण समलंब के लिए 0.55 देना पहले से ही सीमा के करीब का प्रदर्शन है।
> - जब `RegularPolygram` / `Star` को `Create` से बनाया जाता है, तो स्ट्रोक शीर्षों के क्रम का पालन करता है, इसलिए क्रॉसिंग तारा एक "थ्रेडिंग" प्रक्रिया दिखाता है — यह सामान्य है।

---

इन्हें भी देखें: [आयत और विशेष बहुभुज](03b-बहुभुज-और-तारे-2-आयत-और-विशेष-बहुभुज.md) · [बूलियन संक्रियाएँ](05-बूलियन-संक्रियाएँ.md) · [VMobject शैलियाँ](07-VMobject-शैलियाँ-1-फ़िल-स्ट्रोक-और-पूर्ण-ऑब्जेक्ट-शैली.md)
