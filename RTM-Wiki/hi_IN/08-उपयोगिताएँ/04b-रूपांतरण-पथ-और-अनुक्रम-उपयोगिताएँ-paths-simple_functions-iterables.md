# रूपांतरण पथ और अनुक्रम उपयोगिताएँ: paths, simple_functions, iterables

तीन छोटे उपयोगिता मॉड्यूल: रूपांतरण प्रक्षेपपथ, छोटे गणितीय फ़ंक्शन और अनुक्रम प्रबंधन; जब तक अन्यथा चिह्नित न हो, सभी `from manim import ...` से उपलब्ध हैं। RTM सीधे manim कार्यान्वयन का पुनःउपयोग करता है — `Transform` का `path_func` हुक और numpy अनुक्रम संक्रियाएँ बिट-स्तर पर समान हैं। इस पृष्ठ के दो उदाहरण `path_along_arc` के तीन प्रक्षेपपथ और `adjacent_pairs` के बंद किनारों + तीन छोटे-गणितीय-फ़ंक्शन मानों को प्रदर्शित करते हैं; सभी RTM में रेंडर किए गए हैं।

## `path_along_arc` — चाप के अनुदिश रूपांतरण (`utils/paths.py`)

```python
path_along_arc(arc_angle: float, axis: Vector3DLike = OUT) -> PathFuncType
```

`Transform(m1, m2, path_func=...)` के लिए: प्रत्येक बिंदु को चाप के अनुदिश चलाता है, अंत तक पहुँचने के लिए `arc_angle` रेडियन घुमाते हुए (`axis` के परितः)। `arc_angle=TAU/2` आधा चक्कर है, `-TAU/2` उल्टा; `|arc_angle| < 0.01` स्वतः सीधे पथ में क्षयित हो जाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `arc_angle` | `float` | आवश्यक | प्रत्येक बिंदु द्वारा घूमा गया कोण (रेडियन, ऋणात्मक हो सकता है) |
| `axis` | `Vector3DLike` | `OUT` | घूर्णन अक्ष |

> **लौटाता है**: `PathFuncType`, सिग्नेचर `(start_points, end_points, alpha) -> points` के साथ; इसे सीधे `Transform(..., path_func=...)` में दें।

#### उदाहरण: एक ही जीवा के तीन रूपांतरण प्रक्षेपपथ

तीन लेनों के प्रारंभ और अंत बिंदु समान हैं (वही जीवा) और वे साथ चलती हैं: ऊपरी लेन `path_along_arc(-TAU / 2)` जीवा के ऊपर उभरती है, मध्य लेन डिफ़ॉल्ट सीधी है, और निचली लेन `path_along_arc(TAU / 2)` जीवा के नीचे उभरती है — आधा-चक्कर चाप ठीक उस अर्धवृत्त के बराबर है जिसका व्यास जीवा है।

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathArcDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("04b-path_along_arc", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        xs0, xs1 = -1.8, 1.8   # तीन लेनों का साझा प्रारंभ और अंत x (समान जीवा लंबाई)
        lanes = [
            (1.1, GREEN, "path_along_arc(-TAU/2)", -TAU / 2),   # ऊपर: उल्टा आधा चक्कर (चाप ऊपर की ओर उभरता है)
            (-0.2, BLUE, "straight (default)", None),   # मध्य: डिफ़ॉल्ट सीधा पथ
            (-1.4, RED, "path_along_arc(TAU/2)", TAU / 2),   # नीचे: आगे आधा चक्कर (चाप नीचे की ओर उभरता है)
        ]
        movers = []
        for y, c, nm, arc in lanes:
            track = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            track.set_stroke(opacity=0.3)   # जीवा (संदर्भ सीधी रेखा, पारदर्शी)
            lab = Text(nm, font_size=16, color=c).next_to(track, UP, buff=0.15)   # ट्रैक के ऊपर लेन का नाम
            s0 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs0, y, 0])   # प्रारंभ वलय
            s1 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs1, y, 0])   # अंत वलय
            dot = Dot([xs0, y, 0], radius=0.14, color=c)   # प्रस्थान करने वाला बिंदु
            target = Dot([xs1, y, 0], radius=0.14, color=c)   # अंत में लक्ष्य बिंदु
            win.play(FadeIn(VGroup(track, lab, s0, s1)), run_time=0.9)   # पहले लेन की स्थितियाँ
            movers.append((dot, target, arc))
        win.play(FadeIn(VGroup(*[m for m, _, _ in movers])), run_time=0.8)   # तीनों बिंदु स्थान लेते हैं
        win.play(*[Transform(m, t, path_func=path_along_arc(a) if a else None,
                             run_time=2.5)
                   for m, t, a in movers])   # एक जीवा × तीन path_funcs साथ शुरू
        note = Text("Transform(..., path_func=path_along_arc(arc))",
                    font_size=18, color=YELLOW).to_edge(DOWN)   # निचला नोट
        win.play(FadeIn(note), run_time=0.8)   # नोट फ़ेड इन होता है
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: प्रत्येक लेन में धूसर पारदर्शी जीवा "सीधी-रेखा दूरी" का संदर्भ है, और तीन रंगीन बिंदु एक साथ उसी अंत बिंदु तक `Transform` करते हैं — केवल `path_func` भिन्न है। हरे और लाल बिंदु जीवा के विपरीत पक्षों पर अर्धवृत्त के रूप में उभरते हैं (`±TAU/2` ठीक उन अर्धवृत्तों के बराबर हैं जिनका व्यास जीवा के बराबर है), जबकि नीला बिंदु डिफ़ॉल्ट रूप से सीधा जाता है। बीच में कोई भी फ़्रेम पकड़ें और आप तीनों बिंदुओं को पूरी तरह अलग प्रक्षेपपथों पर देखेंगे।

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-paths.mp4" controls width="560"></video>

> नोट:
>
> - `path_along_arc` का चाप **प्रारंभ—अंत के मध्यबिंदु के परितः घुमाया गया चाप** है; `±π` पर यह उस अर्धवृत्त के बराबर है जिसका व्यास जीवा है, और चाप की "उभार ऊँचाई" जीवा की आधी लंबाई के बराबर होती है — बहुत लंबी जीवा चाप को स्क्रीन से बाहर भेज देती है, इसलिए फ़्रेमिंग करते समय पर्याप्त जगह छोड़ें।
> - छोटे कोणों (`< 0.01`) पर यह स्वतः सीधी रेखा में क्षयित हो जाता है और संख्यात्मक समस्याओं से कंपन नहीं करेगा।

## अन्य पथ फ़ंक्शन (`utils/paths.py`)

| सिग्नेचर | अर्थ |
| --- | --- |
| `straight_path() -> PathFuncType` | सीधा पथ (`Transform` का डिफ़ॉल्ट व्यवहार) |
| `clockwise_path() -> PathFuncType` | दक्षिणावर्त अर्धवृत्त (= `path_along_arc(-π)`) |
| `counterclockwise_path() -> PathFuncType` | वामावर्त अर्धवृत्त (= `path_along_arc(π)`) |
| `path_along_circles(arc_angle, circles_centers, axis=OUT)` | प्रत्येक बिंदु अपने **स्वयं के** केंद्र के चारों ओर घूमता है (टॉप-लेवल नहीं; `real_time_manim.manim.utils.paths.path_along_circles` चाहिए) |
| `spiral_path(angle, axis=OUT)` | सर्पिल पथ जो अंत बिंदु की ओर अभिसरित होते हुए घूमता है (टॉप-लेवल नहीं; `real_time_manim.manim.utils.paths.spiral_path` चाहिए) |
| `STRAIGHT_PATH_THRESHOLD = 0.01` | इससे कम कोण स्वतः सीधे पथ में क्षयित होते हैं (टॉप-लेवल नहीं) |

## `iterables` — अनुक्रम सहायक

> ⚙ चिह्नित प्रविष्टियों के लिए `from real_time_manim.manim.utils.iterables import ...` चाहिए (गहरा पथ; RTM के उपनाम उसी बंडल किए गए मॉड्यूल पर हल होते हैं); शेष `from real_time_manim import ...` से उपलब्ध हैं।

| सिग्नेचर | आवृत्ति | अर्थ |
| --- | --- | --- |
| `listify(obj) -> list` | 🟡 | स्मार्ट सूची-रूपांतरण: स्ट्रिंग `[str]` बन जाती है, iterable `list(...)` बन जाता है, बाकी कुछ भी `[obj]` बन जाता है |
| `tuplify(obj) -> tuple` | ⚪ | वही, ट्यूपल में |
| `adjacent_pairs(objects)` | 🟡 | चक्रीय सन्निकट जोड़े: `[1,2,3,4] → (1,2),(2,3),(3,4),(4,1)` (बहुभुज किनारे खींचने के लिए सामान्य) |
| `adjacent_n_tuples(objects, n)` | ⚪ | चक्रीय `n`-लंबाई के ट्यूपल (`adjacent_pairs` का सामान्यीकरण) |
| `remove_nones(sequence) -> list` | 🟡 | सभी "falsy" तत्व हटाएँ (`None`, `""`, `0`, `False`, …) |
| `list_update(l1, l2) -> list` | 🟡 | डिडुप-मर्ज, **l2 क्रम सुरक्षित रखते हुए** |
| `list_difference_update(l1, l2) -> list` | 🟡 | `l1` के वे तत्व जो `l2` में नहीं हैं |
| `concatenate_lists(*list_of_lists) -> list` | 🟡 | कई सूचियों को एक में समतल करें |
| `remove_list_redundancies(lst) -> list` | 🟡 | डिडुप, **अंतिम** बार आने वाले तत्व को रखते हुए (अंतिम स्थिति के अनुसार क्रमित); `list(set(...))` को प्रतिस्थापित करता है |
| `make_even(i1, i2) -> tuple[list, list]` | ⚪ | छोटी सूची को **पहले के तत्वों को दोहराकर** समान लंबाई तक पैड करें |
| `make_even_by_cycling(i1, i2) -> tuple[list, list]` | ⚪ | वही, पर **साइकलिंग** द्वारा पैड करें |
| `all_elements_are_instances(iterable, Class) -> bool` | ⚪ | क्या सभी तत्व किसी प्रकार के हैं |
| `stretch_array_to_length(nparray, length)` | ⚪ | किसी सरणी को लक्ष्य लंबाई तक इंडेक्स-रीसैंपल करें |
| ⚙ `batch_by_property(items, property_func)` | ⚪ | किसी अनुक्रम को सन्निहित समान-प्रॉपर्टी बैचों में विभाजित करें |
| ⚙ `resize_array(nparray, length)` | ⚪ | किसी लंबाई तक चक्रीय पैड/ट्रंकेंट करें |
| ⚙ `resize_preserving_order(nparray, length)` | ⚪ | तत्वों को डुप्लिकेट करके आकार बदलें (क्रम-संरक्षी) |
| ⚙ `resize_with_interpolation(nparray, length)` | ⚪ | रैखिक इंटरपोलेशन द्वारा आकार बदलें |
| ⚙ `uniq_chain(*args)` | ⚪ | जनरेटर: दिए गए क्रम में सभी डिडुप किए गए तत्व उत्पन्न करें |
| ⚙ `hash_obj(obj) -> int` | ⚪ | परिवर्तनीय कंटेनरों (dict/set/list) के लिए हैश |

#### उदाहरण: `adjacent_pairs` के बंद किनारे और तीन छोटे गणितीय फ़ंक्शन

बाईं ओर, चार बिंदुओं के किनारे `adjacent_pairs` से एक-एक करके खींचे गए हैं — ध्यान दें कि चौथा किनारा स्वतः अंतिम बिंदु से **पहले बिंदु तक वापस** जाता है, जिससे चतुर्भुज बंद हो जाता है; दाईं ओर, तीन पंक्तियाँ `choose(5, 2)` (`\binom{5}{2} = 10` के रूप में टाइपसेट), `clip(3.7, 0, 1)` और `sigmoid(0)` के वास्तविक मान देती हैं। हेडर, तीनों गणित पंक्तियाँ और निचला नोट सभी `MathTex` (Typst मार्ग) से `\to` तीरों का उपयोग करके टाइपसेट किए गए हैं, सादे ASCII `->` में नहीं।

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SequenceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("04b-iterables_functions", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        pts = [(-3.2, -0.9, 0), (-1.5, -2.0, 0),   # बाईं ओर चार बिंदु (एक अनियमित चतुर्भुज)
               (-0.9, 0.5, 0), (-2.9, 1.4, 0)]
        head = MathTex(r"\text{adjacent_pairs: } 4 \text{ pts} \to 4 \text{ edges}",
                       font_size=24, color=GREY_B)
        head.move_to([-2.1, 2.1, 0])   # बाईं आकृति का शीर्षक
        dots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   # चार शीर्ष
        win.play(FadeIn(head), FadeIn(dots), run_time=1.0)   # पहले शीर्षक और शीर्षों की स्थिति
        edges = [Line(a, b, color=BLUE, stroke_width=4)   # सन्निकट जोड़े: (1,2)(2,3)(3,4)(4,1)
                 for a, b in adjacent_pairs(pts)]   # अंतिम जोड़ा (4,1) स्वतः जुड़ता है, चतुर्भुज बंद करता हुआ
        for e in edges:
            win.play(Create(e), run_time=0.8)   # चारों किनारे एक-एक करके खींचें (चौथा प्रारंभ पर लौटता है)

        vals = VGroup(
            MathTex(r"\binom{5}{2} = %d" % choose(5, 2), font_size=27, color=WHITE),
            MathTex(r"\text{clip}(3.7, 0, 1) = %.1f" % clip(3.7, 0, 1), font_size=27, color=GREEN),
            MathTex(r"\text{sigmoid}(0) = %.3f" % sigmoid(0), font_size=27, color=TEAL),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)   # दाईं ओर तीन मान-पंक्तियाँ
        vals.move_to([1.9, 0.3, 0])
        win.play(FadeIn(vals), run_time=1.2)   # तीन मान-पंक्तियाँ फ़ेड इन होती हैं
        note = MathTex(r"\text{remove_list_redundancies: } [1,2,1,3,2] \to [1,3,2]",
                       font_size=26, color=YELLOW).to_edge(DOWN)   #dedup keeping the last occurrence
        win.play(FadeIn(note), run_time=0.8)   # निचला नोट फ़ेड इन होता है
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `adjacent_pairs` को क्रम से दिए गए चार लाल बिंदु चार जोड़े `(1,2)(2,3)(3,4)(4,1)` उत्पन्न करते हैं। चार नीले किनारे एक-एक करके खींचे जाते हैं और अंतिम किनारा स्वाभाविक रूप से आकृति को **बंद** करता है — यही "चक्रीय सन्निकट जोड़ों" का उद्देश्य है (किसी भी बहुभुज की सीमा एक पंक्ति में खींचना)।

दाईं ओर की तीन पंक्तियाँ तीन छोटे गणितीय फ़ंक्शनों के वास्तविक मान हैं: द्विपद `C(5,2)=10`, क्लैंप `clip(3.7,0,1)=1.0`, `sigmoid(0)=0.500`।

निचली पंक्ति बताती है कि डिडुप फ़ंक्शन "अंतिम बार आने वाले तत्व को रखता है" — अंतिम `2` सबसे अंत में है, इसलिए वह `3` के बाद आता है।

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-iterables.mp4" controls width="560"></video>

> नोट:
>
> - `adjacent_pairs` एक **zip iterator** लौटाता है, सूची नहीं (`list(...)` में लपेटें ताकि दोबारा पुनरावृत्ति कर सकें या `len` ले सकें)।
> - `remove_list_redundancies` **अंतिम** बार आने वाले तत्व को रखता है, इसलिए `[1,2,1,3,2]` से `[1,3,2]` मिलता है, `[1,2,3]` नहीं — पहली बार आने वाले तत्व के क्रम के लिए स्वयं `dict.fromkeys` का उपयोग करें।

## `simple_functions` — छोटे गणितीय सहायक (`utils/simple_functions.py`)

| सिग्नेचर | आवृत्ति | अर्थ |
| --- | --- | --- |
| `sigmoid(x) -> float` | 🟡 | लॉजिस्टिक `1/(1+e^-x)`; संतृप्ति के लिए `ArrowVectorField` के डिफ़ॉल्ट `length_func` द्वारा उपयोग किया जाता है; उदाहरण 2 का दायाँ भाग पहले से `sigmoid(0) = 0.500` दर्शाता है |
| `clip(a, min_a, max_a)` | 🟡 | `a` को `[min_a, max_a]` तक क्लैंप करता है; किसी भी तुलनीय ऑब्जेक्ट पर काम करता है; उदाहरण 2 में `clip(3.7, 0, 1) = 1.0` है |
| `choose(n, k) -> int` | ⚪ | द्विपद `C(n,k)` (`lru_cache` के साथ); उदाहरण 2 में `choose(5, 2) = 10` है |
| `binary_search(function, target, lower_bound, upper_bound, tolerance=1e-4) -> float \| None` | ⚪ | संख्यात्मक द्विभाजन: अंतराल में वह `x` खोजें जिसके लिए `function(x) == target` हो, या न मिलने पर `None` |

प्रदर्शित नहीं: `listify` / `tuplify` / `adjacent_n_tuples` / `remove_nones` / `list_update` / `list_difference_update` / `concatenate_lists` / `make_even` / `resize_*` / `batch_by_property` / `uniq_chain` / `hash_obj` / `binary_search` / `straight_path` / `clockwise_path` / `counterclockwise_path` / `path_along_circles` / `spiral_path` — पहले तीन समूह शुद्ध डेटा फ़ंक्शन हैं जिनके इनपुट/आउटपुट सूची/ट्यूपल/संख्या हैं, इसलिए स्क्रीन उनके परिणामों को केवल टेक्स्ट के रूप में दोहरा सकती है (उदाहरण 2 पहले से इन्हीं परिवारों के प्रतिनिधि देता है)।

`clockwise_path` / `counterclockwise_path` उदाहरण 1 में `path_along_arc(±π)` के बिट-स्तर पर समान हैं, और `straight_path` उदाहरण 1 की मध्य लेन का डिफ़ॉल्ट व्यवहार है।

---

इन्हें भी देखें: [सदिश और ज्यामिति उपयोगिताएँ](04-सदिश-और-ज्यामिति-उपयोगिताएँ-1-space_ops.md) | [दिशाएँ और स्थिरांक](03-दिशाएँ-और-गणितीय-स्थिरांक.md)
