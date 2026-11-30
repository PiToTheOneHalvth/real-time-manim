# ग्राफ़ संपादन और लेआउट रूपांतरण

`GenericGraph` इंडेक्स एक्सेस के साथ-साथ `.animate` के लिए तैयार add/remove/layout विधियों का एक समूह प्रदान करता है, जिन सभी का उपयोग सहज एनिमेशन के लिए `win.play(g.animate.xxx(...))` के साथ किया जा सकता है। RTM में कोई समर्पित ग्राफ़ रेंडरर नहीं है; यह जेनेरिक वेक्टर फ़ॉलबैक से होकर जाता है। परीक्षण में, शीर्षों और किनारों को इंडेक्स करना, शीर्ष/किनारे जोड़ना, शीर्ष/किनारे हटाना और बार-बार लेआउट बदलना — सभी काम करते हैं (नीचे दिए गए उदाहरण देखें)।

## g[k] — किसी शीर्ष/किनारे को इंडेक्स करना

### GenericGraph.__getitem__ (RTM जेनेरिक वेक्टर फ़ॉलबैक रेंडरिंग)

```python
GenericGraph.__getitem__(k: Hashable | tuple[Hashable, Hashable]) -> Mobject
```

`g[vertex name]` शीर्ष का mobject प्राप्त करता है और `g[(u, v)]` किनारे का mobject प्राप्त करता है; यह उन्हें एक्सेस करने का सबसे सामान्य तरीका है (एकल-शीर्ष/एकल-किनारे एनिमेशन के लिए `.animate` के साथ जोड़ा जाता है); अज्ञात कुंजी `ValueError` उठाती है।

| पैरामीटर | प्रकार | विवरण |
| --- | --- | --- |
| `k` | `Hashable` | शीर्ष का नाम; शीर्ष का mobject प्राप्त करता है |
| `k` | `tuple[Hashable, Hashable]` | `(u, v)` किनारा टपल; किनारे का mobject प्राप्त करता है |

#### उदाहरण: getitem से एक शीर्ष और एक किनारा प्राप्त करना

एक रिंग पर चार शीर्ष: पहले `g[2].animate.shift(...)` शीर्ष 2 को स्थानांतरित करता है (उसके किनारे स्वतः साथ चलते हैं), फिर `g[(1, 2)].animate.set_stroke(...)` (1,2) किनारे को मोटा करता है और उसे नारंगी कर देता है।

```python
from real_time_manim import Scene, Graph, Text, \
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetItemDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("01b-Graph-getitem", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखकर दिखाएँ
        lab = Text("g[2].animate.shift(...)   g[(1,2)].animate.set_stroke(...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # सिग्नेचर लेबल
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # लेबल नीचे से फ़ेड इन होता है
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1)],   # रिंग पर चार शीर्ष
            layout="circular", layout_scale=2.2,             # वृत्तीय लेआउट
            labels=True, label_fill_color=BLACK,             # संख्यात्मक शीर्ष लेबल
        )
        win.play(Create(g), run_time=0.8)   # पूरे ग्राफ़ को स्ट्रोक-दर-स्ट्रोक बनाएँ
        win.play(g[2].animate.shift(UP + LEFT), run_time=0.8)   # पैरामीटर "k": शीर्ष 2 को स्थानांतरित करें; उसके किनारे स्वतः साथ चलते हैं
        win.play(g[(1, 2)].animate.set_stroke(ORANGE, width=8), run_time=0.5)   # पैरामीटर "k": (1,2) किनारे को मोटा करें और रंग बदलें
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले चार-शीर्ष वाले रिंग ग्राफ़ को स्ट्रोक-दर-स्ट्रोक बनाता है, फिर शीर्ष 2 को एक कदम ऊपर-बाएँ स्थानांतरित करता है — चारों किनारे, जिनमें से प्रत्येक एक updater रखता है, अपने सिरों के साथ स्वतः चलते हैं।

फिर यह `(1, 2)` किनारे को चौड़ाई 8 तक मोटा करता है और उसे नारंगी कर देता है, जिससे दिखता है कि किनारों को सटीक रूप से इंडेक्स किया जा सकता है और व्यक्तिगत रूप से एनिमेट किया जा सकता है।

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-getitem.mp4" controls width="560"></video>

> नोट: इंडेक्सिंग **वही mobject ही** लौटाती है (प्रतिलिपि नहीं), इसलिए आप उस पर जो भी `.animate` लागू करते हैं वह सीधे ग्राफ़ पर काम करता है; बदलाव के बाद उसे वापस पाने के लिए स्वयं `set_stroke` करके पुनःस्थापित करें।

## add_vertices / add_edges — शीर्ष और किनारे जोड़ना

### GenericGraph.add_vertices / add_edges

```python
GenericGraph.add_vertices(*vertices: Hashable, positions: dict | None = None, labels: bool | dict = False, label_fill_color: str = BLACK, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None)
GenericGraph.add_edges(*edges: tuple[Hashable, Hashable], edge_type: type[Mobject] = Line, edge_config: dict | None = None, **kwargs)
```

`g.animate.add_vertices(...)` नए शीर्षों को सहजता से "उगाता" है (`positions=None` उन्हें ग्राफ़ के केंद्र पर रखता है, और **व्यवहार में आप लगभग हमेशा `positions` देना चाहेंगे**); `add_edges` में दिखने वाले कोई भी नए शीर्ष स्वतः बन जाते हैं। दोनों जोड़े गए शीर्षों और किनारों का एक `Group` **लौटाते** हैं।

### जोड़ने/हटाने के पैरामीटर

| विधि | पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- | --- |
| add_vertices | *vertices | `Hashable` | आवश्यक | नए शीर्षों के नाम |
| add_vertices | positions | `dict \| None` | `None` | `{vertex: [x,y,z]}`; डिफ़ॉल्ट रूप से ग्राफ़ का केंद्र |
| add_vertices | labels | `bool \| dict` | `False` | कंस्ट्रक्टर पैरामीटर के समान |
| add_vertices | label_fill_color | `str` | `BLACK` | लेबल का रंग |
| add_vertices | vertex_type | `type[Mobject]` | `Dot` | शीर्ष क्लास |
| add_vertices | vertex_config | `dict \| None` | `None` | शीर्ष पैरामीटर (ग्राफ़ के डिफ़ॉल्ट के साथ मिलाए गए) |
| add_vertices | vertex_mobjects | `dict \| None` | `None` | शीर्षों के लिए सीधे mobject |
| add_edges | *edges | `tuple` | आवश्यक | किनारे `(u, v)` |
| add_edges | edge_type | `type[Mobject]` | `Line` | किनारा क्लास |
| add_edges | edge_config | `dict \| None` | `None` | सामान्य किनारा पैरामीटर, या `{(u,v): kwargs}` |
| add_edges | **kwargs | - | - | `add_vertices` को अग्रेषित (`positions`, `labels`, `vertex_config`, …) |

#### उदाहरण: add — शीर्ष और किनारे जोड़ना

तीन-शीर्ष, दो-किनारे वाला रिंग ग्राफ़ पहले नए शीर्ष 4 से जुड़ा एक किनारा उगाता है, फिर एक अलग शीर्ष 5 जोड़ता है, और अंत में 4 और 5 को जोड़ता है।

```python
from real_time_manim import Scene, Graph, Text, \
    BLACK, YELLOW, GREY_B, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphAddDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # ग्राफ़ की डायनामिक विधियाँ आंतरिक रूप से एनिमेशन रीप्ले करती हैं: पहले "self.play" को win.play से वायर करें
        title = Text("01b-Graph-add", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखकर दिखाएँ
        lab = Text("g.animate.add_edges((1,4), positions=..., labels=True)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # सिग्नेचर लेबल
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # लेबल नीचे से फ़ेड इन होता है
        g = Graph(
            [1, 2, 3], [(1, 2), (2, 3)],   # तीन शीर्षों और दो किनारों से शुरू करें
            layout="circular", layout_scale=2.0,   # वृत्तीय लेआउट
            labels=True, label_fill_color=BLACK,   # संख्यात्मक शीर्ष लेबल
        )
        win.play(Create(g), run_time=0.6)   # प्रारंभिक ग्राफ़ को स्ट्रोक-दर-स्ट्रोक बनाएँ
        win.play(g.animate.add_edges((1, 4), positions={4: [3.2, 1.2, 0]},   # पैरामीटर "*edges" / "positions"
                                     labels=True), run_time=0.8)   # नया किनारा नए शीर्ष 4 के साथ मिलकर उगता है
        win.play(g.animate.add_vertices(5, positions={5: [3.2, -1.4, 0]},   # पैरामीटर "*vertices"
                                         labels=True), run_time=0.6)   # केवल एक अलग शीर्ष 5 जोड़ें
        win.play(g.animate.add_edges((4, 5)), run_time=0.5)   # फिर दोनों नए शीर्षों 4 और 5 को जोड़ें
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है:

- `add_edges((1, 4), positions=..., labels=True)` में शीर्ष 4 शामिल है, जो अभी ग्राफ़ में नहीं है; upstream इसे `positions` के अनुसार बनाता है, इसलिए किनारा और शीर्ष साथ में सहजता से उगते हैं।
- `add_vertices(5, ...)` केवल एक लेबल वाला अलग शीर्ष जोड़ता है।
- अंत में `add_edges((4, 5))` दोनों नए शीर्षों को जोड़ता है (`positions` के बिना कोई नया शीर्ष ग्राफ़ के केंद्र पर पहुँचता, पर यहाँ दोनों शीर्ष पहले से मौजूद हैं, इसलिए यह केवल रेखा खींचता है)।

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-add.mp4" controls width="560"></video>

> नोट:
>
> - `add_edges` के सभी `**kwargs` `add_vertices` को अग्रेषित होते हैं — इसलिए `add_edges(...)` के अंदर `positions`, `labels`, `label_fill_color` लिखना भी उतना ही अच्छा काम करता है।
> - **2026-10-17 को मापा गया**: `.animate` के अंतर्गत ग्राफ़ की डायनामिक विधियाँ (add/remove/change_layout) `override_animate` से गुज़रती हैं, जो एक `AnimationGroup`/`Uncreate`/`_MethodAnimation` लौटाता है, जिसे **सीधे `win.play` द्वारा** चलाया जाता है, और वे `self.play` को **कॉल नहीं** करतीं — उदाहरण की पहली पंक्ति में `self.play = win.play` अतिरिक्त सुरक्षा के लिए वायरिंग है (वास्तव में जिसे वायर करना ज़रूरी है वह `move_camera` जैसी दृश्य विधि है)।

## remove_vertices / remove_edges — शीर्ष और किनारे हटाना

### GenericGraph.remove_vertices / remove_edges

```python
GenericGraph.remove_vertices(*vertices: Hashable)
GenericGraph.remove_edges(*edges: tuple[Hashable, Hashable])
```

किसी शीर्ष को हटाने से उससे जुड़ा हर किनारा भी हट जाता है; किनारा हटाने पर शीर्ष बने रहते हैं। `g.animate.remove_vertices(...)` / `g.animate.remove_edges(...)` `Uncreate` एनिमेशन बनाते हैं और हटाए गए mobject का एक `Group` **लौटाते** हैं।

| विधि | पैरामीटर | प्रकार | विवरण |
| --- | --- | --- | --- |
| remove_vertices | *vertices | `Hashable` | हटाने के लिए शीर्ष; उनसे जुड़े किनारे भी हट जाते हैं |
| remove_edges | *edges | `tuple[Hashable, Hashable]` | हटाने के लिए किनारे; दोनों सिरों के शीर्ष बने रहते हैं |

#### उदाहरण: remove — किनारे और शीर्ष हटाना

रिंग पर चार शीर्ष और एक जीवा `(1, 3)`: पहले `remove_edges((1, 3))` केवल जीवा को हटाता है (वह पूरी तरह फ़ेड आउट होती है), फिर `remove_vertices(4)` शीर्ष 4 को हटाता है (उसके दोनों किनारे उसके साथ गायब हो जाते हैं)।

```python
from real_time_manim import Scene, Graph, Text, \
    BLACK, YELLOW, GREY_B, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # ग्राफ़ की डायनामिक विधियाँ आंतरिक रूप से एनिमेशन रीप्ले करती हैं: पहले "self.play" को win.play से वायर करें
        title = Text("01b-Graph-remove", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखकर दिखाएँ
        lab = Text("g.animate.remove_edges((1,3))  then  g.animate.remove_vertices(4)",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # सिग्नेचर लेबल
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # लेबल नीचे से फ़ेड इन होता है
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3)],   # रिंग पर चार शीर्ष और एक जीवा
            layout="circular", layout_scale=2.2,   # वृत्तीय लेआउट
            labels=True, label_fill_color=BLACK,   # संख्यात्मक शीर्ष लेबल
        )
        win.play(Create(g), run_time=0.8)   # पूरे ग्राफ़ को स्ट्रोक-दर-स्ट्रोक बनाएँ
        win.play(g.animate.remove_edges((1, 3)), run_time=0.5)   # पैरामीटर "*edges": केवल किनारे हटाएँ, शीर्ष रखें
        win.play(g.animate.remove_vertices(4), run_time=0.5)   # पैरामीटर "*vertices": शीर्ष और उससे जुड़े किनारे हटाएँ
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पाँच-किनारे वाला ग्राफ़ पहले क्रॉस करने वाली जीवा `(1, 3)` खोता है, जिससे चारों शीर्ष अक्षुण्ण रहते हैं; फिर यह शीर्ष 4 को हटाता है, और उससे जुड़े `(3, 4)` और `(4, 1)` किनारे भी फ़ेड आउट हो जाते हैं — जिससे "शीर्ष हटाने का प्रभाव उसके किनारों तक फैलता है" और "किनारा हटाने से शीर्ष अछूते रहते हैं" के बीच का अंतर दिखता है।

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-remove.mp4" controls width="560"></video>

> नोट: हटाने के बाद **लेआउट स्वतः पुनर्गणना नहीं होता** — शेष शीर्ष जहाँ हैं वहीं रहते हैं; उन्हें फिर से फैलाने के लिए `change_layout` दोबारा कॉल करें।

## change_layout — पुनः लेआउट

### GenericGraph.change_layout

```python
GenericGraph.change_layout(layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict[str, Any] | None = None, partitions: list[list[Hashable]] | None = None, root_vertex: Hashable | None = None) -> Graph
```

हर शीर्ष को नए लेआउट के अंतर्गत उसकी नई स्थिति पर `move_to` करता है; अक्सर "लेआउट रूपांतरण" ट्रांज़िशन के रूप में `.animate` के साथ जोड़ा जाता है; `self` **लौटाता** है (चेन करने योग्य)।

### पैरामीटर

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| layout | कंस्ट्रक्टर के समान | `"spring"` | नया लेआउट |
| layout_scale | `float \| tuple` | `2` | नया स्केल |
| layout_config | `dict \| None` | `None` | लेआउट एल्गोरिथ्म पैरामीटर |
| partitions | `list[list] \| None` | `None` | `layout_config["partitions"]` में मिलाया जाता है |
| root_vertex | `Hashable \| None` | `None` | `layout_config["root_vertex"]` में मिलाया जाता है |

#### उदाहरण: change_layout से बार-बार लेआउट रूपांतरित करना

पाँच-शीर्ष वाला रिंग ग्राफ़ लगातार दो लेआउट रूपांतरणों से गुज़रता है: `"spring"` फ़ोर्स-डायरेक्टेड फैलाव (seed 7 नियत), फिर हाथ से लिखा निर्देशांक dict `{1: [-3.2, 0, 0], ...}` जो उन्हें क्षैतिज रूप से एक पंक्ति में लाता है।

```python
from real_time_manim import Scene, Graph, Text, VGroup, \
    BLACK, YELLOW, GREY_B, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphChangeLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   # ग्राफ़ की डायनामिक विधियाँ आंतरिक रूप से एनिमेशन रीप्ले करती हैं: पहले "self.play" को win.play से वायर करें
        title = Text("01b-Graph-change_layout", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखकर दिखाएँ
        lab = VGroup(
            Text('g.animate.change_layout("spring", layout_config={"seed":7})',
                 font_size=26, color=GREY_B),
            Text("g.animate.change_layout({1:[-3.2,0,0], ...})  # manual",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # दो-पंक्ति वाला सिग्नेचर लेबल
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # लेबल नीचे से फ़ेड इन होता है
        g = Graph(
            [1, 2, 3, 4, 5], [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)],   # रिंग पर पाँच शीर्ष
            layout="circular", layout_scale=2.2,   # प्रारंभिक वृत्तीय लेआउट
            labels=True, label_fill_color=BLACK,   # संख्यात्मक शीर्ष लेबल
        )
        win.play(Create(g), run_time=0.6)   # पूरे ग्राफ़ को स्ट्रोक-दर-स्ट्रोक बनाएँ
        win.play(g.animate.change_layout("spring", layout_config={"seed": 7}),   # पैरामीटर "layout"
                 run_time=1.0)   # हर शीर्ष नए लेआउट पर चला जाता है, किनारे साथ चलते हैं
        win.play(g.animate.change_layout(
            {1: [-3.2, 0, 0], 2: [-1.6, 0, 0], 3: [0, 0, 0],   # हाथ से लिखा निर्देशांक dict भी एक मान्य लेआउट है
             4: [1.6, 0, 0], 5: [3.2, 0, 0]}), run_time=1.0)   # इस बार पाँचों शीर्षों को क्षैतिज रूप से एक पंक्ति में लाएँ
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पाँच-शीर्ष वाला रिंग ग्राफ़ पहले seeded spring फ़ोर्स-डायरेक्टेड लेआउट में बदलता है — शीर्ष अपनी नई स्थितियों पर अनुवादित होते हैं और edge updater हर खंड को उसके सिरों से जुड़ा रखते हैं।

फिर यह हाथ से लिखे निर्देशांक dict में बदलता है, जो पाँच बिंदुओं को एक क्षैतिज रेखा में खींच देता है, यह दर्शाता है कि `layout` एल्गोरिथ्म नाम और तैयार निर्देशांक — दोनों स्वीकार करता है।

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-change_layout.mp4" controls width="560"></video>

> नोट:
>
> - `change_layout` बिल्कुल वही `layout`/`layout_config` नियम स्वीकार करता है जो कंस्ट्रक्टर करता है — `"spring"`/`"random"` में `seed` नियत करना ज़रूरी है, `"circular"` जैसे नियतात्मक लेआउट `seed` देने पर `TypeError` उठाते हैं; और हाथ से लिखे निर्देशांक dict की कुंजियाँ **ग्राफ़ के हर शीर्ष को कवर** करनी चाहिए।
> - दोनों इंजनों के निर्देशांक फ़्रेम-दर-फ़्रेम मेल खाएँ, इसके लिए रैंडम-लेआउट का एक भी seed छोड़ा नहीं जा सकता।

## ग्राफ़ थ्योरी के अन्य विवरण

| मद | विवरण |
| --- | --- |
| `Graph.update_edges(graph)` | updater का मुख्य भाग: हर किनारे के सिरों को उसके दोनों शीर्षों की वर्तमान स्थितियों पर पुनः सेट करता है; `add_updater` द्वारा स्वतः जोड़ा जाता है, **मैन्युअल रूप से कॉल न करें** |
| `Graph.vertices` / `.edges` / `._layout` | सार्वजनिक attributes: शीर्ष dict, किनारा dict `{(u,v): mobject}`, वर्तमान लेआउट निर्देशांक |
| शीर्ष को मैन्युअल रूप से पुनःस्थापित करना | `g[v].move_to(...)` उसे सीधे स्थानांतरित करता है और किनारे साथ चलते हैं; पर `_layout` सिंक में नहीं रहता (केवल `change_layout` ही इसे पूरी तरह पुनर्गणना करता है) |
| `LayoutFunction` (Protocol) | कस्टम लेआउट फ़ंक्शन शुद्ध `(graph, scale=2, **kwargs) -> dict[node, np.ndarray(3)]` होना चाहिए और पास किए गए ग्राफ़ को परिवर्तित (mutate) नहीं करना चाहिए |
| ग्राफ़ की डायनामिक विधियाँ और RTM | `add_vertices`/`remove_vertices`/`change_layout` के `.animate` संस्करण `_AnimationBuilder` द्वारा बनाए जाते हैं और **सीधे `win.play` द्वारा** चलाए जाते हैं; मापा गया है कि वे `self.play` को वापस कॉल **नहीं** करते; उदाहरण की पहली पंक्ति में `self.play = win.play` अतिरिक्त सुरक्षा के लिए वायरिंग है (वास्तव में केवल `move_camera` जैसी दृश्य विधियों को इसकी ज़रूरत होती है — add/remove उदाहरणों की पहली पंक्ति देखें) |

---

इन्हें भी देखें: [Graph और DiGraph](01-Graph-and-DiGraph.md) · [सदिश क्षेत्र और धारारेखाएँ](02-Vector-Fields-and-Streamlines.md) · [StreamLines](02b-StreamLines.md)