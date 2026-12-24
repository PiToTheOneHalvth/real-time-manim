# ग्राफ़ सिद्धांत: Graph और DiGraph

`Graph` (अदिश) और `DiGraph` (दिश) दोनों "शीर्ष + किनारा" ग्राफ़ ऑब्जेक्ट हैं: आंतरिक रूप से networkx टोपोलॉजी को संग्रहीत करता है, और प्रत्येक किनारे का अपना updater होता है ताकि वह अपने शीर्षों का अनुसरण करे — जिसका अर्थ है कि आप चित्र बनाने के बाद भी शीर्षों को स्थानांतरित कर सकते हैं। RTM में कोई समर्पित ग्राफ़ रेंडरर नहीं है; यह सामान्य सदिश फ़ॉलबैक के माध्यम से जाता है। परीक्षण में, प्रति-स्ट्रोक चित्रण के लिए `Create`, लेबल, तीर के सिरे और लेआउट एनिमेशन सभी काम करते हैं (नीचे दिए गए उदाहरण देखें)।

## Graph — अदिश

### class Graph (RTM सामान्य सदिश फ़ॉलबैक रेंडरिंग)

```python
Graph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

शीर्ष कोई भी हैशेबल ऑब्जेक्ट हैं और किनारे `(u, v)` ट्यूपल हैं (अदिश ग्राफ़ में क्रम महत्वपूर्ण नहीं है); प्रत्येक किनारे का updater होता है, इसलिए जब शीर्ष स्थानांतरित होते हैं तो किनारे स्वचालित रूप से अनुसरण करते हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vertices` | `Sequence[Hashable]` | आवश्यक | शीर्ष नाम सूची; **कोई भी** हैशेबल मान रख सकती है (संख्याएँ, स्ट्रिंग दोनों ठीक हैं); एक डुप्लिकेट शीर्ष नाम `ValueError` उठाता है |
| `edges` | `Sequence[tuple]` | आवश्यक | किनारा सूची, प्रत्येक आइटम `(u, v)`; क्रम अप्रासंगिक |
| `labels` | `bool \| dict` | `False` | `True` `MathTex(vertex name)` के साथ लेबल करता है (**LaTeX/Typst आवश्यक**); आप `{vertex: label_mobject}` भी पास कर सकते हैं, जो **प्रत्येक शीर्ष को कवर करना चाहिए** — एक भी छूटें तो `LabeledDot` अनुपलब्ध लेबल पर क्रैश होता है (अपस्ट्रीम व्यवहार) |
| `label_fill_color` | `str` | `BLACK` | लेबल रंग, केवल जब `labels=True`; डिफ़ॉल्ट सफ़ेद `Dot` शीर्षों के साथ, `BLACK` सबसे स्पष्ट रहता है |
| `layout` | `str \| dict \| LayoutFunction` | `"spring"` | लेआउट नाम / हस्तलिखित निर्देशांक dict / कस्टम लेआउट फ़ंक्शन; नीचे चीट शीट देखें |
| `layout_scale` | `float \| tuple` | `2` | स्वचालित लेआउट निर्देशांक `[-scale, scale]` में आते हैं; ट्यूपल रूप `(sx, sy)` प्रति अक्ष स्केल करता है |
| `layout_config` | `dict \| None` | `None` | लेआउट एल्गोरिथ्म को अग्रेषित कीवर्ड तर्क; **कुंजियाँ उस लेआउट फ़ंक्शन द्वारा स्वीकार की जानी चाहिए** (`{"seed": ...}` केवल `spring`/`random` जैसे यादृच्छिक लेआउट द्वारा ग्रहण किया जाता है; इसे `circular`/`kamada_kawai` को पास करने से `TypeError` उठता है) |
| `vertex_type` | `type[Mobject]` | `Dot` | शीर्ष mobject क्लास; जब लेबल मौजूद हों तो स्वचालित रूप से `LabeledDot` में बदल जाता है |
| `vertex_config` | `dict \| None` | `None` | दोहरा-उपयोग: एक **सामान्य पैरामीटर** dict (जैसे `{"radius": 0.16, "color": YELLOW}`), या प्रति-शीर्ष ओवरराइड के लिए `{vertex: kwargs}`; दोनों को मिश्रित किया जा सकता है (जो कुंजियाँ शीर्ष नाम हैं वे प्रति-शीर्ष ओवरराइड के रूप में कार्य करती हैं) |
| `vertex_mobjects` | `dict \| None` | `None` | सीधे निर्दिष्ट करें कि प्रत्येक शीर्ष किस मौजूदा mobject का उपयोग करता है (उच्चतम प्राथमिकता) |
| `edge_type` | `type[Mobject]` | `Line` | किनारा क्लास; **`Line` उपवर्ग होना चाहिए** (अन्यथा updater टूट जाता है); `DoubleArrow` परीक्षण में काम करता है, `CurvedArrow` `Line` उपवर्ग नहीं है और `TypeError` उठाता है |
| `partitions` | `Sequence[Sequence] \| None` | `None` | `layout="partite"` के लिए स्तंभ शीर्ष; किसी भी स्तंभ में सूचीबद्ध नहीं किए गए शीर्षों को अपना स्वयं का सबसे दायाँ स्तंभ मिलता है |
| `root_vertex` | `Hashable \| None` | `None` | `layout="tree"` के लिए मूल शीर्ष |
| `edge_config` | `dict \| None` | `None` | `vertex_config` के समान दोहरा-उपयोग: सामान्य किनारा पैरामीटर / प्रति-किनारा ओवरराइड के लिए `{(u,v): kwargs}` (अदिश ग्राफ़ पर कुंजी की दोनों दिशाएँ स्वीकार की जाती हैं) |

**रिटर्न**: एक `Graph` इंस्टेंस (एक `VMobject`, सीधे `Create`/`add`-योग्य)।

#### उदाहरण: प्रति आइटम vertex_config / edge_config को अनुकूलित करना

`vertex_config` / `edge_config` दोनों "सामान्य पैरामीटर + प्रति-आइटम ओवरराइड" के दोहरे-उपयोग dict हैं: सामान्य कुंजियाँ प्रत्येक शीर्ष/किनारे पर लागू होती हैं, जबकि शीर्ष नाम या `(u, v)` किनारा ट्यूपल द्वारा कुंजीबद्ध प्रविष्टियाँ केवल उसी को ओवरराइड करती हैं।

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphConfigDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("01-Graph-config", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें
        lab = VGroup(
            Text("vertex_config={radius:0.16, color:YELLOW, 3:{color:RED}}",
                 font_size=26, color=GREY_B),
            Text("edge_config={stroke_width:5, color:BLUE, (1,3):{...:10}}",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # दो-पंक्ति पैरामीटर सारांश
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # लेबल नीचे से फ़ेड इन होता है
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4, 5]}
        g = Graph(
            [1, 2, 3, 4, 5],                                   # पाँच शीर्ष
            [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5), (1, 3)],  # छह किनारे
            layout="circular", layout_scale=2.4,               # वृत्ताकार लेआउट, थोड़ा बढ़ाया गया
            labels=labels,                                     # parameter "labels"
            vertex_config={"radius": 0.16, "color": YELLOW,    # सामान्य शीर्ष शैली
                           3: {"color": RED, "radius": 0.26}}, # शीर्ष 3 व्यक्तिगत रूप से ओवरराइड
            edge_config={"stroke_width": 5, "color": BLUE,     # सामान्य किनारा शैली
                         (1, 3): {"stroke_width": 10,          # यह किनारा व्यक्तिगत रूप से ओवरराइड
                                  "color": ORANGE}},
        )
        g.move_to(DOWN * 0.75)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.7)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पाँच-शीर्ष, छह-किनारे वाला रिंग ग्राफ़ बनाता है — प्रत्येक शीर्ष 0.16 त्रिज्या का पीला बिंदु है (शीर्ष 3 एक बड़े लाल बिंदु में ओवरराइड है), प्रत्येक किनारा चौड़ाई 5 की नीली रेखा है (`(1, 3)` किनारा चौड़ाई 10 की नारंगी रेखा में ओवरराइड है)। `labels` को छोटे कस्टम काले संख्यात्मक लेबल के लिए `{vertex: MathTex(..., font_size=20)}` दिया जाता है, ताकि अंक शीर्षों के किनारों को धुँधला किए बिना उनके अंदर साफ़ बैठें; `g.move_to(DOWN * 0.75)` पूरे ग्राफ़ को नीचे खिसकाकर दो हेडर पंक्तियों से अलग करता है। `Create` पूरे ग्राफ़ को स्ट्रोक-दर-स्ट्रोक बनाता है।

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-config.mp4" controls width="560"></video>

> नोट:
>
> - `vertex_config`/`edge_config` की "प्रति-आइटम ओवरराइड" प्रविष्टियाँ **पूर्ण प्रतिस्थापन हैं, विलय नहीं** — किसी शीर्ष के लिए `{color: RED}` लिखने का अर्थ है कि सामान्य `radius` अब इस पर लागू नहीं होता।
> - `labels=True` का डिफ़ॉल्ट बड़े `MathTex` अंक हैं, जो छोटे शीर्षों पर किनारों को ढक सकते हैं या कैप्शन से टकरा सकते हैं; छोटे लेबल के लिए उदाहरण की तरह `labels={vertex: MathTex(..., font_size=20)}` पास करें, हल्के बिंदुओं पर काला पाठ रखें, और लेबल का रंग शीर्ष के रंग के बराबर न सेट करें।

### layout — लेआउट (12 मानों की चीट शीट)

`layout` तय करता है कि शीर्षों को कैसे रखा जाए; अधिकांश मान networkx के समान-नामित लेआउट एल्गोरिथ्म हैं, और `layout_config` उस एल्गोरिथ्म के कीवर्ड तर्कों को अग्रेषित करता है।

| layout मान | रूप | विशिष्ट `layout_config` | परीक्षण किया गया |
| --- | --- | --- | --- |
| `"spring"` (डिफ़ॉल्ट) | Fruchterman-Reingold बल-निर्देशित, संतुलित प्रसार | `{"k":..., "seed":...}` (`seed` स्वीकार करता है) | एक उदाहरण में परीक्षण किया गया |
| `"circular"` | शीर्ष एक वृत्त पर समान रूप से रखे गए | - (`seed` स्वीकार नहीं करता) | एक उदाहरण में परीक्षण किया गया |
| `"partite"` | `partitions` के अनुसार लंबवत स्तंभों में विभाजित (न्यूरल-नेट परतों के लिए सामान्य) | कंस्ट्रक्टर के `partitions` की आवश्यकता है | एक उदाहरण में परीक्षण किया गया |
| `"kamada_kawai"` | दिए गए ग्राफ़ दूरियों को अधिकतम संभव सीमा तक संरक्षित करता है | `{"dist": {u:{v:d}}}` | निर्माण का परीक्षण ठीक, कोई अलग क्लिप नहीं |
| `"planar"` | समतल लेआउट, न्यूनतम किनारा क्रॉसिंग (गैर-समतल ग्राफ़ पर उठाता है) | - | ऊपर के समान |
| `"random"` | यादृच्छिक बिखराव | `{"seed": 0}` (`seed` स्वीकार करता है) | ऊपर के समान |
| `"shell"` | संकेंद्रीय परतें | `{"nlist": [[...], [...]]}` | ऊपर के समान |
| `"spectral"` | ग्राफ़-लाप्लासियन आइगेनवेक्टर प्रक्षेपण | - | ऊपर के समान |
| `"spiral"` | सर्पिल | - | ऊपर के समान |
| `"tree"` | स्तरित वृक्ष | `root_vertex`, वैकल्पिक `{"vertex_spacing", "orientation": "down"}` की आवश्यकता है | ऊपर के समान |
| `{vertex: [x,y,z]}` | हस्तलिखित निर्देशांक dict | - | ऊपर के समान |
| `callable` | कस्टम लेआउट फ़ंक्शन, सिग्नेचर `(nx_graph, scale=2, **kwargs) -> dict` | `layout_config` के माध्यम से कस्टम पैरामीटर पास करें | ऊपर के समान |

#### उदाहरण: तीन लेआउट की तुलना

समान ग्राफ़ केवल `layout` बदलकर: `"circular"` एक रिंग, `"spring"` बल-निर्देशित (`layout_config={"seed": 7}` के साथ यादृच्छिक परिणाम पिन करके ताकि दोनों इंजन फ़्रेम-दर-फ़्रेम मेल खाएँ), `"partite"` `partitions` के अनुसार दो स्तंभों में विभाजित।

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphLayoutDemo(Scene):
    LAYOUT = "circular"   # लेआउट नाम: बल-निर्देशित प्रसार के लिए "spring" पर स्विच करें, "partite" नीचे के वैरिएंट में दिखाया गया है
    PARTITIONS = None     # "partite" लेआउट के लिए स्तंभ; अन्य लेआउट के लिए None छोड़ें
    CONFIG = {}           # "layout_config": लेआउट एल्गोरिथ्म kwargs (जैसे spring का यादृच्छिक बीज)

    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("01-Graph-layout", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें
        lab = Text('layout="%s"' % self.LAYOUT, font_size=30, color=GREY_B)   # वर्तमान लेआउट नाम
        lab.next_to(title, DOWN, buff=0.35)   # लेबल को शीर्षक के ठीक नीचे रखें
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # लेबल नीचे से फ़ेड इन होता है
        g = Graph(
            [1, 2, 3, 4, 5, 6],                                        # शीर्ष: कोई भी हैशेबल मान
            [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1), (1, 4)],  # किनारे: (u, v) ट्यूपल
            layout=self.LAYOUT,                                        # पैरामीटर "layout"
            layout_config=self.CONFIG,                                 # पैरामीटर "layout_config"
            partitions=self.PARTITIONS,                                # पैरामीटर "partitions"
            labels=True,                                               # पैरामीटर "labels"
            label_fill_color=BLACK,                                    # पैरामीटर "label_fill_color"
        )
        g.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: समान छह-शीर्ष, सात-किनारे वाला ग्राफ़, केवल `layout` पैरामीटर बदलकर तीन बार बनाया गया:

- `"circular"`: शीर्ष एक वृत्त पर समान रूप से बैठते हैं (1→4 जीवा केंद्र को पार करती है)।
- `"spring"`: बल-निर्देशित यादृच्छिक प्रसार (पुनरुत्पाद्यता के लिए बीज 7 पिन किया गया)।
- `"partite"`: `[[1,2,3],[4,5,6]]` को बाएँ और दाएँ स्तंभों के रूप में बिछाता है, उनके बीच किनारों के साथ।

तीनों क्लिप एक वीडियो में संयोजित हैं।

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-layout.mp4" controls width="560"></video>

> नोट: `"spring"` / `"random"` जैसे यादृच्छिक लेआउट में **`layout_config` में `seed` पिन करना अनिवार्य है**, अन्यथा प्रत्येक रन में निर्देशांक भिन्न होते हैं; `"circular"` / `"kamada_kawai"` जैसे नियतात्मक लेआउट `seed` स्वीकार नहीं करते, और इसे पास करने से `TypeError` उठता है।

## DiGraph — दिश

### class DiGraph (RTM सामान्य सदिश फ़ॉलबैक रेंडरिंग, तीर-सिरा updater काम करता है)

```python
DiGraph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

दिश ग्राफ़: `(u, v)` का अर्थ `u` से `v` तक एक तीर है, और निर्माण के समय किनारों को स्वचालित रूप से `add_tip()` मिलता है। कंस्ट्रक्टर पैरामीटर `Graph` के समान हैं, केवल दो अंतर हैं: किनारों के अपने सिरे होते हैं (शीर्ष क्रम महत्वपूर्ण है) और किनारा updater विरूपण को रोकने के लिए प्रत्येक फ़्रेम में सिरे को पुनः स्थापित करता है।

**रिटर्न**: एक `DiGraph` इंस्टेंस।

`DiGraph` के लिए केवल एक चीज़ अद्वितीय है — `edge_config` के अंदर `tip_config`:

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `edge_config["tip_config"]` | `dict` | `{}` (डिफ़ॉल्ट सिरा) | सिरा कॉन्फ़िगरेशन; कुंजियों में `tip_shape` (सिरा आकार क्लास), `tip_length` (लंबाई), `tip_width` (चौड़ाई) शामिल हैं; सामान्य स्तर पर सेट किया जा सकता है, या प्रति किनारा ओवरराइड करने के लिए किसी विशिष्ट किनारे के dict में लिखा जा सकता है |

#### उदाहरण: tip_config सिरा आकार

समान दिश ग्राफ़ दो बार रेंडर किया गया: डिफ़ॉल्ट सिरा बनाम `tip_config={"tip_length": 0.3, "tip_width": 0.26}` के साथ एक स्तर बड़ा किया गया सिरा।

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DiGraphTipDemo(Scene):
    TIP = None   # सिरा कॉन्फ़िग: None डिफ़ॉल्ट आकार का उपयोग करता है, {...} सिरे को एक स्तर बड़ा करता है

    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("01-DiGraph-tip", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें
        lab = Text(
            "tip_config=%s" % ("{tip_length:0.3, tip_width:0.26}"
                               if self.TIP else "{}"),
            font_size=28, color=GREY_B,
        ).next_to(title, DOWN, buff=0.35)   # वर्तमान सिरा कॉन्फ़िग दिखाएँ
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # लेबल नीचे से फ़ेड इन होता है
        d = DiGraph(
            [1, 2, 3, 4],                               # शीर्ष
            [(1, 2), (2, 3), (1, 3), (3, 4), (4, 1)],   # दिश किनारे: u, v की ओर इंगित करता है
            layout="circular", layout_scale=2.2,        # वृत्ताकार लेआउट
            labels=True,                                # पैरामीटर "labels"
            label_fill_color=BLACK,                     # पैरामीटर "label_fill_color"
            edge_config={"color": BLUE_E, "stroke_width": 5,   # सामान्य किनारा शैली
                         "tip_config": self.TIP or {}},        # पैरामीटर "tip_config"
        )
        d.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(d), run_time=1.7)   #draw the whole graph (arrows relocate via updater)
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: चार-शीर्ष रिंग दिश ग्राफ़; इसके पाँच दिश किनारे (जिनमें `3→4→1` और क्रॉसिंग `1→3` शामिल हैं) सभी चौड़ाई 5 की गहरे-नीली रेखाएँ हैं, सिरे `tip_config` द्वारा नियंत्रित होते हैं। तुलना के लिए दो खंड: पहला डिफ़ॉल्ट सिरे का उपयोग करता है, दूसरा `tip_length`/`tip_width` को 0.3/0.26 तक बढ़ाता है ताकि सिरे स्पष्ट रूप से अधिक मोटे हों।

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-digraph.mp4" controls width="560"></video>

> नोट:
>
> - DiGraph का किनारा updater प्रत्येक फ़्रेम में सिरों को पुनः स्थापित करने के लिए `pop_tips()` फिर `add_tip()` करता है — इसलिए जब आप शीर्षों को स्थानांतरित करते हैं या लेआउट बदलते हैं तो सिरे विकृत नहीं होते, यही कारण है कि यह Graph की तुलना में एक परत अधिक खर्च करता है।
> - "दोहरे तीरों के साथ अदिश ग्राफ़" बनाने के लिए, बस `Graph(..., edge_type=DoubleArrow)` का उपयोग करें (`CurvedArrow` `Line` उपवर्ग नहीं है और `TypeError` उठाता है)।

## from_networkx — networkx ग्राफ़ से निर्माण

### GenericGraph.from_networkx

```python
GenericGraph.from_networkx(nxgraph: nx.Graph | nx.DiGraph, **kwargs)  # classmethod
```

किसी मौजूदा networkx ग्राफ़ को सीधे `Graph`/`DiGraph` में बदलता है (`Graph.from_networkx` अदिश ग्राफ़ देता है, `DiGraph.from_networkx` दिश देता है); `**kwargs` (`layout`, `labels`, `vertex_config`, …) बिल्कुल कंस्ट्रक्टर के समान हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `nxgraph` | `nx.Graph \| nx.DiGraph` | आवश्यक | एक मौजूदा networkx ग्राफ़ ऑब्जेक्ट |
| `**kwargs` | — | — | `Graph`/`DiGraph` कंस्ट्रक्टर को अग्रेषित; स्वीकृत कुंजियाँ कंस्ट्रक्टर पैरामीटर तालिका से मेल खाती हैं |

**रिटर्न**: उस क्लास द्वारा निर्धारित जिस पर इसे कॉल किया गया (`Graph.from_networkx` → `Graph`)।

#### उदाहरण: from_networkx के साथ व्हील ग्राफ़ आयात करना

`nx.wheel_graph(7)` networkx का अंतर्निहित व्हील ग्राफ़ है (केंद्र 0 बाहरी रिंग 1–6 से जुड़ा हुआ); इसे सीधे manim ग्राफ़ में परिवर्तित किया जाता है और बीजयुक्त स्प्रिंग लेआउट के साथ फैलाया जाता है।

```python
import networkx as nx
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class FromNetworkxDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("01-Graph-from_networkx", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें
        lab = Text('Graph.from_networkx(nx.wheel_graph(7), layout="spring")',
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.35)   # पैरामीटर सारांश
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # लेबल नीचे से फ़ेड इन होता है
        nxg = nx.wheel_graph(7)   # networkx व्हील ग्राफ़: केंद्र 0 सहित बाहरी रिंग 1..6
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in range(7)}
        g = Graph.from_networkx(
            nxg,                                                 # मौजूदा networkx ग्राफ़
            layout="spring", layout_config={"seed": 5},          # लेआउट नाम और यादृच्छिक बीज
            labels=labels,                                       # parameter "labels"
            vertex_config={"color": GREEN, "radius": 0.15},      # सामान्य शीर्ष शैली
        )
        g.move_to(DOWN * 0.65)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पहले networkx के साथ 7-शीर्ष, 12-किनारे वाला व्हील ग्राफ़ बनाता है (एक केंद्र बिंदु सहित छह बिंदुओं की बाहरी रिंग), फिर `Graph.from_networkx(...)` के साथ एक ही चरण में इसे manim ग्राफ़ में परिवर्तित करता है: स्प्रिंग लेआउट (बीज 5 के साथ परिणाम पिन किया गया), छोटे हरे शीर्ष, 0–6 के छोटे काले संख्यात्मक लेबल; `g.move_to(DOWN * 0.65)` पूरे ग्राफ़ को नीचे खिसकाता है ताकि अंक न पड़ोसी शीर्षों में भीड़ें न हेडर को छुएँ। `Create` इसे स्ट्रोक-दर-स्ट्रोक बनाता है।

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-from_networkx.mp4" controls width="560"></video>

> नोट: `from_networkx` केवल सिंटैक्स शुगर है; यह अंततः `Graph(...)`/`DiGraph(...)` कंस्ट्रक्टर के माध्यम से जाता है — कंस्ट्रक्टर पैरामीटर तालिका में प्रत्येक नुकसान (लेआउट बीज, लेबल dict को पूर्ण कवरेज की आवश्यकता, आदि) इस पर भी उसी तरह लागू होता है।

---

इन्हें भी देखें: [ग्राफ़ संपादन और लेआउट](01b-ग्राफ़-संपादन-और-लेआउट-रूपांतरण.md) · [सदिश क्षेत्र और धारारेखाएँ](02-सदिश-क्षेत्र-ArrowVectorField-और-VectorField.md) · [StreamLines](02b-StreamLines.md)
