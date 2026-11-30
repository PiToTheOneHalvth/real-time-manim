# संख्या रेखा के मेथड (रूपांतरण, लेबल और टिक्स)

`NumberLine` पर आमतौर पर उपयोग किए जाने वाले हर मेथड, उसके constructor पैरामीटर के अलावा, यहाँ मौजूद हैं:

- दो-तरफ़ा मान ⇄ दृश्य-बिंदु रूपांतरण: `n2p` / `p2n`
- बाद में संख्याएँ और मनचाहे लेबल लगाना: `add_numbers` / `add_labels`
- टिक्स जोड़ना और उन्हें एक साथ रंगना: `add_ticks` / `get_tick_marks`
- किसी मान के चारों ओर घुमाना: `rotate_about_number`

## मेथड

### n2p / p2n (मान ⇄ दृश्य बिंदु)

```python
def number_to_point(number: float | np.ndarray) -> np.ndarray:   # उपनाम n2p
def point_to_number(point: Point3DLike) -> float:                # उपनाम p2n
```

संख्या रेखा पर दो-तरफ़ा "मान ↔ दृश्य निर्देशांक" रूपांतरण, और किसी भी एलिमेंट (`Dot`, `Text`, `next_to`) को रखने का एकमात्र सही तरीका; स्केल की गई संख्या रेखा (`LogBase`) पहले `scaling.inverse_function` से होकर गुज़रती है। `number_line @ value` रूप भी समर्थित है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `number` | `float \| np.ndarray` | आवश्यक | संख्या रेखा पर मान; कई मान एक साथ बदलने के लिए array पास कर सकते हैं |
| `point` | `Point3DLike` | आवश्यक | दृश्य निर्देशांक बिंदु `[x, y, z]`; बिंदुओं का array भी पास कर सकते हैं |

> **रिटर्न**: `n2p` → एक `np.ndarray` दृश्य बिंदु; `p2n` → `float` (array इनपुट पर `np.ndarray` लौटाता है)।

#### उदाहरण: `n2p`/`p2n`/`@` के साथ दो-तरफ़ा रूपांतरण

लाल बिंदु पहले `n2p(1.5)` से जगह पाता है और फिर अक्ष के साथ चलता है; पहुँचने पर `p2n` दृश्य निर्देशांक को वापस संख्यात्मक टेक्स्ट में पढ़ता है। पीला बिंदु `number_line @ value` के `@` रूप को दर्शाता है।

```python
from real_time_manim import Scene, NumberLine, Dot, Text, \
    YELLOW, RED, GREEN, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class N2PP2NDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("01b-n2p-p2n", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # आधा-इकाई-चरण वाली संख्या रेखा
        line.add_numbers(x_values=[-2, 0, 2])   # केवल -2/0/2 लेबल करें
        lab = Text("n2p/p2n  value <-> point", font_size=28,
                   color=GREY_B).next_to(line, DOWN, buff=0.6)   # मेथड विवरण लेबल
        win.play(Create(line), run_time=0.8)   # संख्या रेखा बनाएँ
        win.play(FadeIn(lab), run_time=0.3)   # लेबल फ़ेड इन होता है

        red = Dot(line.n2p(1.5), color=RED)   # "n2p": मान 1.5 -> दृश्य बिंदु
        readout = Text("p2n=0.00", font_size=28, color=GREEN).next_to(lab, DOWN, buff=0.35)
        win.play(FadeIn(red), FadeIn(readout), run_time=0.4)   # लाल बिंदु और रीडआउट लेबल फ़ेड इन होते हैं
        win.play(red.animate.move_to(line.n2p(-1.5)), run_time=1.0)   # लाल बिंदु को मान -1.5 पर ले जाएँ
        point = red.get_center()   # लाल बिंदु का वर्तमान दृश्य निर्देशांक लें
        readout.become(Text("p2n=%.2f" % line.p2n(point),   # "p2n": दृश्य बिंदु -> मान, टेक्स्ट के रूप में वापस पढ़ें
                            font_size=28, color=GREEN).next_to(lab, DOWN, buff=0.35))
        win.play(Wait(0.6))   # वापस पढ़े गए परिणाम को देखने के लिए 0.6s रुकें

        yel = Dot(line @ 3, color=YELLOW)   # "@" रूप: n2p(3) के बराबर
        tag = Text("line @ 3", font_size=28, color=YELLOW).next_to(yel, UP, buff=0.3)
        win.play(FadeIn(yel), FadeIn(tag), run_time=0.4)   # पीला बिंदु और लेबल फ़ेड इन होते हैं
        win.play(Wait(0.6))   # 0.6 s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: लाल बिंदु `n2p(1.5)` पर जन्म लेता है (मान 1.5 के लिए दृश्य बिंदु); -1.5 पर पहुँचने के बाद, `p2n(red.get_center())` उसके दृश्य निर्देशांक को वापस एक मान में बदल देता है, और `-1.50` सीधे स्क्रीन के निचले भाग में दिखाया जाता है — दोनों मेथड एक-दूसरे के प्रतिलोम हैं। पीला बिंदु मान 3 पर बैठने के लिए `line @ 3` का उपयोग करता है, जिसका प्रभाव `n2p(3)` के बिल्कुल बराबर है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-n2p_p2n.mp4" controls width="560"></video>

> नोट: `number_line @ value` केवल scalar मान स्वीकार करता है; दूसरी ओर, `point @ number_line` केवल सादा `list`/`tuple` ले सकता है — `np.ndarray` को numpy पकड़ लेता है और उसे मैट्रिक्स गुणन के रूप में समझकर त्रुटि देता है; सुरक्षित रहने के लिए `p2c`/`p2n` का उपयोग करें।

### add_numbers / add_labels

```python
def add_numbers(self, x_values: Iterable[float] | None = None, excluding: Iterable[float] | None = None,
                font_size: float | None = None, label_constructor: type | None = None,
                **kwargs) -> Self
def add_labels(self, dict_values: dict[float, str | float | VMobject], direction: Point3DLike | None = None,
               buff: float | None = None, font_size: float | None = None,
               label_constructor: type | None = None) -> Self
```

`add_numbers` दिए गए मानों पर `DecimalNumber` लेबल लगाता है; `x_values=None` के साथ यह `get_tick_range()` के हर टिक मान का उपयोग करता है, और बनने के बाद वे `self.numbers` के माध्यम से पहुँच योग्य होते हैं। `add_labels` `{value: label}` dict का उपयोग करके दी गई स्थितियों पर मनचाहे लेबल रखता है (`Axes.add_coordinates(dict)` इसे आंतरिक रूप से कॉल करता है), और लेबल समूह `self.labels` में संग्रहीत होता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float] \| None` | `None` | लेबल करने के लिए मान; डिफ़ॉल्ट रूप से सभी टिक्स |
| `excluding` | `Iterable[float] \| None` | `numbers_to_exclude` | बाहर रखने के लिए मान |
| `dict_values` | `dict[float, str \| float \| VMobject]` | आवश्यक | जैसे `{1: "Monday"}`; एक `str` को `label_constructor` को सौंपा जाता है |
| `direction` | `Point3DLike \| None` | `label_direction` | संख्या रेखा के सापेक्ष लेबल की स्थिति की दिशा |
| `buff` | `float \| None` | `line_to_number_buff` | संख्या रेखा से दूरी |
| `font_size` | `float \| None` | `font_size` | फ़ॉन्ट आकार (लेबल में `font_size` विशेषता होनी चाहिए, अन्यथा `AttributeError` उठता है) |
| `label_constructor` | `type \| None` | संख्या रेखा का `label_constructor` | `str` लेबल रेंडर करने के लिए उपयोग होने वाला class |
| `**kwargs` | — | — | `add_numbers` इन्हें `get_number_mobject` को अग्रेषित करता है (जैसे `num_decimal_places`) |

> **रिटर्न**: `Self` (चेन करने योग्य)।

#### उदाहरण: स्पष्ट मानों के साथ `add_numbers` + मनचाहा `add_labels`

उसी आधा-इकाई-चरण वाली संख्या रेखा पर: `add_numbers([-2,0,2], num_decimal_places=1)` एक दशमलव स्थान के साथ केवल तीन मानों को लेबल करता है, और `add_labels({0:"start", 3:"end"}, direction=UP)` अक्ष के ऊपर दो टेक्स्ट लेबल रखता है।

```python
from real_time_manim import Scene, NumberLine, Text, \
    YELLOW, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddNumbersLabelsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("01b-add_numbers-labels", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # आधा-इकाई-चरण वाली संख्या रेखा
        line.add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)   # "add_numbers": केवल दिए गए मानों को लेबल करें, एक दशमलव स्थान रखते हुए
        line.add_labels({0: "start", 3: "end"}, direction=UP, font_size=28)   # "add_labels": मानों को मनचाहे टेक्स्ट लेबल से बदलें
        lab = Text("add_numbers([-2,0,2]) + add_labels({0:start,3:end})",
                   font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # मेथड विवरण लेबल
        win.play(Create(line), run_time=0.8)   # संख्या रेखा बनाएँ
        win.play(FadeIn(lab), run_time=0.4)   # लेबल फ़ेड इन होता है
        win.play(Wait(0.6))   # 0.6 s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: संख्या रेखा पर हर 0.5 पर टिक्स हैं, लेकिन `add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)` केवल -2.0, 0.0 और 2.0 पर संख्याएँ लगाता है। संख्या की स्थितियों का टिक्स के साथ एक-से-एक मेल होना ज़रूरी नहीं है; `num_decimal_places` `**kwargs` के माध्यम से संख्या जनरेटर को अग्रेषित किया जाता है।

इसके बाद `add_labels({0: "start", 3: "end"}, direction=UP)` दो कस्टम टेक्स्ट अक्ष के **ऊपर** रखता है, जिसमें dict की keys स्थिति तय करती हैं और उसके values ठीक वही सामग्री होते हैं जो प्रदर्शित होती है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-addnumbers.mp4" controls width="560"></video>

> नोट:
>
> - `add_labels` `str` values को डिफ़ॉल्ट रूप से `MathTex` से रेंडर करता है (गणितीय इटैलिक); सीधा (upright) रूप के लिए, value के रूप में `Text` ऑब्जेक्ट पास करें या `label_constructor=Text` में बदलें।
> - `font_size` के लिए आवश्यक है कि लेबल ऑब्जेक्ट में उसी नाम की विशेषता हो; `Text`/`MathTex`/`DecimalNumber` सभी में होती है, जबकि सादे `VMobject` में नहीं होती और वह `AttributeError` उठाता है।

### टिक्स और घुमाव: get_tick_range / add_ticks / get_tick_marks / rotate_about_number / get_unit_size

```python
def get_tick_range(self) -> np.ndarray                  # x_range से टिक मानों का array परिकलित करें
def add_ticks(self) -> None                             # x_range से टिक्स बनाएँ
def get_tick(self, x: float, size: float | None = None) -> Line
def get_tick_marks(self) -> VGroup                      # पूरा टिक समूह
def rotate_about_number(self, number: float, angle: float, axis: Vector3D = OUT, **kwargs) -> Self
def get_unit_size(self) -> float                        # 1 मान इकाई कितनी Manim इकाई है
def get_unit_vector(self) -> Vector3D                   # प्रति इकाई निर्देशित कदम
```

`get_tick_range()` `exclude_origin_tick` और `scaling` का ध्यान रखता है, और `include_numbers`/`add_ticks` के लिए पर्दे के पीछे की गणना है। `get_tick(x)` एकल टिक बनाता है, और `get_tick_marks()` पूरा टिक समूह प्राप्त करता है ताकि आप उन्हें एक साथ रंग सकें या एनिमेट कर सकें। `rotate_about_number` किसी मान के संगत बिंदु के चारों ओर पूरे अक्ष को घुमाता है (`ThreeDAxes` इसका उपयोग z अक्ष को रखने के लिए भी करता है)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x` / `number` | `float` | आवश्यक | वह मान जिस पर टिक बैठता है / घुमाव केंद्र पर स्थित मान |
| `size` | `float \| None` | `tick_size` | एकल टिक का स्केल गुणक (केवल `get_tick`) |
| `angle` | `float` | आवश्यक | घुमाव कोण (रेडियन) |
| `axis` | `Vector3D` | `OUT` | घुमाव अक्ष |

> **रिटर्न**: हस्ताक्षर देखें; `rotate_about_number` `Self` लौटाता है (चेन करने योग्य)।

#### उदाहरण: टिक्स जोड़ने और रंगने के लिए `add_ticks`/`get_tick_marks`, शून्य के चारों ओर `rotate`

पहले बिना टिक्स वाली संख्या रेखा बनाएँ, फिर `add_ticks()` बाद में उन्हें भर देता है, `get_tick_marks()` हर टिक पकड़कर उन सभी को पीला रंग देता है, फिर `get_unit_size()` का मान प्रदर्शित होता है और पूरे अक्ष को मान 0 के चारों ओर 0.5 रेडियन घुमाया जाता है।

```python
from real_time_manim import Scene, NumberLine, Text, VGroup, \
    YELLOW, GREEN, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class TicksRotateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("01b-ticks-rotate", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        line = NumberLine(x_range=[-2, 2, 1], length=6, include_ticks=False)   # शुरू में टिक्स न बनाएँ
        line.add_ticks()   # "add_ticks": बाद में x_range से टिक्स भरें
        line.get_tick_marks().set_color(YELLOW)   # "get_tick_marks": सभी टिक्स पकड़ें और एक साथ रंगें
        lab1 = Text("add_ticks() + get_tick_marks().set_color(YELLOW)",
                    font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # मेथड विवरण लेबल
        lab2 = Text("unit_size=%.2f" % line.get_unit_size(),   # "get_unit_size": 1 मान इकाई की ऑन-स्क्रीन लंबाई
                    font_size=26, color=GREEN).next_to(lab1, DOWN, buff=0.3)
        win.play(Create(line), run_time=0.8)   # संख्या रेखा बनाएँ (जोड़े गए पीले टिक्स सहित)
        win.play(FadeIn(VGroup(lab1, lab2)), run_time=0.4)   # दोनों लेबल पंक्तियाँ फ़ेड इन होती हैं
        win.play(Wait(0.4))   # टिक रंग को देखने के लिए रुकें
        win.play(line.animate(run_time=1.0).rotate(0.5, about_point=line.n2p(0)))   # पूरे अक्ष को मान 0 के बिंदु के चारों ओर घुमाएँ
        win.play(Wait(0.6))   # 0.6 s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `include_ticks=False` एक नंगा अक्ष बनाता है, `add_ticks()` बाद में `x_range` से टिक्स वापस रखता है, और `get_tick_marks()` उन सभी को एक साथ पकड़कर पीला रंग देता है (`get_tick(2.0)` किसी एकल टिक को बना या संपादित भी सकता है)। स्क्रीन के निचले भाग में `get_unit_size()` दिखता है — यहाँ 4 के विस्तार पर `length=6`, इसलिए प्रति मान इकाई ठीक 1.5 Manim इकाई। अंत में `rotate(0.5, about_point=line.n2p(0))` पूरे अक्ष को मान 0 के दृश्य बिंदु के चारों ओर घुमाता है, जिसका प्रभाव `rotate_about_number(0, 0.5)` के बराबर है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-ticks.mp4" controls width="560"></video>

### संख्या mobject: get_number_mobject / get_number_mobjects / get_labels (केवल तालिका)

```python
def get_number_mobject(self, x: float, direction: Vector3D | None = None, buff: float | None = None,
                       font_size: float | None = None, label_constructor: type | None = None,
                       **number_config) -> VMobject
def get_number_mobjects(self, *numbers: float, **kwargs) -> VGroup
def get_labels(self) -> VGroup
```

स्थिति-सहित संख्या mobject उत्पन्न करता है और उसे सीधे संख्या रेखा में **नहीं जोड़ता**, जो किसी एकल संख्या को अलग से एनिमेट करने के लिए सुविधाजनक है; `get_labels()` बिना किसी आर्ग्युमेंट के `get_number_mobjects()` के बराबर है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x` | `float` | आवश्यक | वह मान जिसके लिए लेबल उत्पन्न करना है |
| `direction` | `Vector3D \| None` | `label_direction` | स्थिति की दिशा |
| `buff` | `float \| None` | `line_to_number_buff` | अक्ष से दूरी |
| `font_size` | `float \| None` | `font_size` | फ़ॉन्ट आकार |
| `label_constructor` | `type \| None` | संख्या रेखा की सेटिंग | टेक्स्ट constructor class |
| `**number_config` | — | — | `decimal_number_config` में विलीन, जैसे `num_decimal_places=2` |

---

इन्हें भी देखें: [संख्या रेखा NumberLine](01-NumberLine.md) · [निर्देशांक रूपांतरण](03-Coordinate-Conversion.md) · [टिक्स और स्केलिंग](10-Ticks-and-Scaling.md)