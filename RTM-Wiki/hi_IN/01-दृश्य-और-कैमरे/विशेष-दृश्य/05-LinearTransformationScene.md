# LinearTransformationScene

अपने स्वयं के ग्रिडों वाला एक शिक्षण दृश्य (एक ग्रे बैकग्राउंड ग्रिड और एक टील फ़ोरग्राउंड ग्रिड जो रूपांतरित होती है), आधार सदिश `î`/`ĵ` और एक लेबल प्रणाली, जो मैट्रिक्स/फ़ंक्शन रूपांतरण एनिमेशन चलाने के लिए `apply_*` पद्धतियों के परिवार का उपयोग करता है; यदि आप केवल सदिश बनाना चाहते हैं और ग्रिड को रूपांतरित नहीं करना चाहते, तो [VectorScene](04-VectorScene.md) का उपयोग करें।

RTM के अंतर्गत इसका सब कुछ काम करता हुआ सत्यापित है (कंस्ट्रक्टर स्विच, चारों प्रकार के `apply_*`, और स्वतः-पुनर्लेखन वाले रूपांतरण लेबल)।

## पैरामीटर

### class LinearTransformationScene

```python
def __init__(self, include_background_plane: bool = True, include_foreground_plane: bool = True, background_plane_kwargs: dict[str, Any] | None = None, foreground_plane_kwargs: dict[str, Any] | None = None, show_coordinates: bool = False, show_basis_vectors: bool = True, basis_vector_stroke_width: float = 6, i_hat_color: ParsableManimColor = X_COLOR, j_hat_color: ParsableManimColor = Y_COLOR, leave_ghost_vectors: bool = False, **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `include_background_plane` | `bool` | `True` | ग्रे बैकग्राउंड ग्रिड जोड़ना है या नहीं; केवल इसे बंद करने पर भी **फ़्रेम में एक ग्रिड रहती है** (फ़ोरग्राउंड तल की अपनी अलग ग्रिड होती है), और इसे पूरी तरह हटाने के लिए अगली पंक्ति भी बंद करनी होगी (उदाहरण 1, तीसरा क्लिप) |
| `include_foreground_plane` | `bool` | `True` | टील फ़ोरग्राउंड ग्रिड जोड़ना है या नहीं जो रूपांतरित होती है; इसे बंद करने पर `self.plane` `None` हो जाता है, इसलिए `apply_*` केवल आधार सदिशों को रूपांतरित करता है |
| `background_plane_kwargs` | `dict \| None` | `None` (अंतर्निहित ग्रे पतली-रेखा शैली) | बैकग्राउंड `NumberPlane` पैरामीटर ओवरराइड करें; सामान्यतः खाली छोड़ें |
| `foreground_plane_kwargs` | `dict \| None` | `None` (अंतर्निहित `x/y_range=±frame_width`, `faded_line_ratio=1`) | फ़ोरग्राउंड `NumberPlane` पैरामीटर ओवरराइड करें; सामान्यतः खाली छोड़ें |
| `show_coordinates` | `bool` | `False` | बैकग्राउंड ग्रिड टिक संख्याएँ दिखाती है; `True` **स्वीकार करता है** (उदाहरण 1, दूसरा क्लिप) |
| `show_basis_vectors` | `bool` | `True` | `î`/`ĵ` दिखाना है या नहीं; आधार सदिशों को छिपाने के लिए `False` **स्वीकार करता है** |
| `basis_vector_stroke_width` | `float` | `6` | आधार-सदिश स्ट्रोक चौड़ाई, [VectorScene](04-VectorScene.md) जैसा ही पैरामीटर |
| `i_hat_color` | `ParsableManimColor` | `X_COLOR` (`GREEN_C`) | `î` का रंग; कोई भी रंग **स्वीकार करता है** |
| `j_hat_color` | `ParsableManimColor` | `Y_COLOR` (`RED_C`) | `ĵ` का रंग; कोई भी रंग **स्वीकार करता है** |
| `leave_ghost_vectors` | `bool` | `False` | रूपांतरण के बाद आधार सदिशों की पुरानी स्थिति का "घोस्ट" रखें; `True` **स्वीकार करता है** (उदाहरण 1, चौथा क्लिप) |
| `**kwargs` | `Any` | — | `VectorScene.__init__` → `Scene.__init__` को अग्रेषित (देखें [दृश्य मूल बातें](../दृश्य/01-दृश्य-की-मूल-बातें.md)) |

> **रिटर्न**: कोई नहीं (एक इंस्टेंस बनाता है)। ग्रिड और आधार सदिश दृश्य शुरू होने पर `setup()` द्वारा स्वतः जोड़ दिए जाते हैं और `construct` में उपयोग के लिए तैयार रहते हैं।

#### उदाहरण: कंस्ट्रक्टर पैरामीटर बदलना

चार क्लिप, प्रत्येक कंस्ट्रक्टर पैरामीटर का एक चरण बदलती है: डिफ़ॉल्ट स्टेजिंग, `show_coordinates=True`, दोनों तल बंद (केवल आधार सदिश शेष), और `leave_ghost_vectors=True` (घोस्ट देखने के लिए एक शियर के साथ)।

```python
from real_time_manim import LinearTransformationScene, Text, \
    Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorBase(LinearTransformationScene):
    KW = {}            # सबक्लास यहाँ LinearTransformationScene.__init__ को पास करने के लिए कंस्ट्रक्टर पैरामीटर भरते हैं
    LABEL = ""         # सबक्लास यहाँ इस क्लिप का शीर्षक टेक्स्ट भरते हैं
    NOTE = ""          #subclasses fill in what to look at
    TRANSFORM = False  # True वाले सबक्लास अंत में एक शियर चलाते हैं

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # "KW" में मौजूद कुंजियाँ LinearTransformationScene.__init__ को पास करें

    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        self.play = win.play   # apply_* आंतरिक रूप से self.play कॉल करते हैं, इसलिए पहले इसे विंडो से जोड़ें
        cap = Text(self.LABEL, font_size=26, color=YELLOW)   # शीर्ष शीर्षक वर्तमान कंस्ट्रक्टर पैरामीटर दिखाता है
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के ऊपर ले जाएँ
        cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
        cap.set_z_index(10, family=True)
        self.add(cap)   # इसे दृश्य में जोड़ें (setup ग्रिड और आधार सदिश स्वतः जोड़ता है)
        if self.NOTE:
            note = Text(self.NOTE, font_size=22, color=GREY_B).next_to(cap, DOWN, buff=0.25)   #second line: what this option changes
            note.add_background_rectangle(color="#000000", opacity=1.0, buff=0.1)
            note.set_z_index(10, family=True)
            self.add(note)
        win.play(Wait(2.1))   #hold 2.1s to see the default stage
        if self.TRANSFORM:
            self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # एक क्षैतिज शियर: तभी घोस्ट स्विच दिखता है
            win.play(Wait(1.6))   # घोस्ट देखने के लिए 1.6s रोकें
        win.close()   # RTM विंडो बंद करें








```

यह कोड क्या करता है: बेस क्लास कंस्ट्रक्टर पैरामीटर को एक `KW` dict में एकत्र करके `LinearTransformationScene.__init__` को पास करती है, और चारों सबक्लास प्रत्येक एक चरण बदलते हैं।

- पहला कुछ भी पास नहीं करता, डिफ़ॉल्ट स्टेजिंग दिखाता है (ग्रे बैकग्राउंड ग्रिड + टील फ़ोरग्राउंड ग्रिड + हरा `î`/लाल `ĵ`)
- दूसरा `show_coordinates=True` है, और बैकग्राउंड ग्रिड टिक संख्याएँ पा लेती है
- तीसरा दोनों तल बंद कर देता है, फ़्रेम में केवल दो आधार सदिश बचते हैं (सबसे स्पष्ट अंतर)
- चौथा `leave_ghost_vectors=True` है: अंत में एक क्षैतिज शियर के बाद, आधार सदिश अपनी पुरानी स्थिति पर घोस्ट छोड़ देते हैं

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-ctor.mp4" controls width="560"></video>

> नोट: **केवल बैकग्राउंड तल बंद करने पर भी फ़्रेम में एक ग्रिड रहती है** (टील फ़ोरग्राउंड तल की अपनी ग्रिड रेखाएँ होती हैं), और इसे पूरी तरह हटाने के लिए दोनों पैरामीटर बंद करने होंगे — इसीलिए तीसरा क्लिप मौजूद है। घोस्ट केवल **आधार सदिशों** पर लागू होता है (ग्रिड कोई घोस्ट नहीं छोड़ती), और यह केवल तब दिखता है जब "कोई रूपांतरण होता है", इसलिए स्थिर सेटअप में कुछ नहीं दिखता। `show_coordinates` की संख्याएँ बैकग्राउंड तल पर खींची जाती हैं, इसलिए उस तल को बंद करने पर वे भी स्वतः हट जाती हैं।

### apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose

चार रैखिक-रूपांतरण प्रवेश बिंदु, जो सभी फ़ोरग्राउंड ग्रिड, आधार सदिशों और `moving_vectors` (इकाई वर्ग सहित) पर कार्य करते हैं:

- `apply_matrix` मैट्रिक्स M लागू करता है
- `apply_inverse` M का व्युत्क्रम लागू करता है (इसे पूर्ववत करता है)
- `apply_transposed_matrix` M लेता है और वास्तव में इसका परिवर्त लागू करता है
- `apply_inverse_transpose` परिवर्त का व्युत्क्रम लागू करता है

```python
def apply_matrix(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_transposed_matrix(self, transposed_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse_transpose(self, t_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list \| tuple` | — | एक 2×2 मैट्रिक्स (सूची भी चलेगी); कोई भी व्युत्क्रमणीय मैट्रिक्स **स्वीकार करता है**; `apply_inverse` के लिए मैट्रिक्स का व्युत्क्रमणीय होना आवश्यक है (सिंगुलर मैट्रिक्स त्रुटि देता है) |
| `transposed_matrix` / `t_matrix` | `np.ndarray \| list \| tuple` | — | ऊपर जैसा ही; आप जो पास करते हैं वह "परिवर्त-पूर्व" मूल मैट्रिक्स है — वास्तव में उसका परिवर्त लागू होता है (उदाहरण में, `[[1,1],[0,1]]` पास करना वास्तव में एक ऊर्ध्वाधर शियर है) |
| `**kwargs` | `Any` | — | `self.play` को अग्रेषित: `run_time` (उदाहरण `1.2` का उपयोग करता है), `path_arc` इत्यादि। `path_arc` **play-स्तर** प्रसार के माध्यम से जाता है (manim के `apply_transposed_matrix` ऐसे ही लिखा गया है); 2026-10-17 से पहले RTM का `win.play()` केवल `run_time`/`rate_func` अग्रेषित करता था और इसे निगल जाता था, जो अब ठीक कर दिया गया है (`Transform.path_arc` का सेटर `path_func` पुनर्निर्मित करता है) |

> **रिटर्न**: कोई नहीं (यह आंतरिक रूप से `self.play` के माध्यम से एनिमेशन चलाता है, इसलिए RTM के अंतर्गत आपको पहले `self.play = win.play` सेट करना होगा)।

#### उदाहरण: apply परिवार बदलना

एक शियर मैट्रिक्स चार चरणों से गुजरता है: apply (क्षैतिज शियर) → पूर्ववत करने के लिए invert → transpose (ऊर्ध्वाधर शियर बनते हुए) → पूर्ववत करने के लिए inverse transpose। लगातार चार play, और ग्रिड जिस दिशा में बदलती है वह आँख से दिखती है।

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # एनिमेशन समय खर्च किए बिना शीर्ष कैप्शन टेक्स्ट तुरंत बदलें
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ApplyDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        self.play = win.play   # हर apply_* आंतरिक रूप से self.play कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        cap = Text("", font_size=26, color=YELLOW)   # शीर्ष कैप्शन टेक्स्ट (सामग्री बाद में बदली जाएगी)
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के ऊपर ले जाएँ
        self.add(cap)   # इसे दृश्य में जोड़ें

        say(cap, "apply_matrix([[1, 1], [0, 1]])")
        self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # क्षैतिज शियर: पूरी ग्रिड ऊपर और दाएँ झुकती है
        win.play(Wait(1.0))   # 1.7s रोकें

        say(cap, "apply_inverse([[1, 1], [0, 1]])")
        self.apply_inverse([[1, 1], [0, 1]], run_time=2.0)   # M का व्युत्क्रम लागू करें, पिछला चरण पूर्ववत होता है
        win.play(Wait(1.0))   # 1.7s रोकें

        say(cap, "apply_transposed_matrix([[1, 1], [0, 1]])")
        self.apply_transposed_matrix([[1, 1], [0, 1]], run_time=2.0)   # M पास करें, इसका परिवर्त लागू होता है (ऊर्ध्वाधर शियर)
        win.play(Wait(1.0))   # 1.7s रोकें

        say(cap, "apply_inverse_transpose([[1, 1], [0, 1]])")
        self.apply_inverse_transpose([[1, 1], [0, 1]], run_time=2.0)   # inverse transpose लागू करें, मूल ग्रिड पर वापस
        win.play(Wait(1.6))   # 1.6s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह एक ही मैट्रिक्स, `[[1, 1], [0, 1]]`, के साथ पूरा चक्र चलाता है।

- (1) `apply_matrix` ग्रिड को क्षैतिज रूप से शियर करता है (x दिशा को झुकाता है)
- (2) `apply_inverse` इसे वापस लंबकोणीय ग्रिड में बदल देता है
- (3) `apply_transposed_matrix` परिवर्त लागू करता है, ग्रिड ऊर्ध्वाधर शियर बन जाती है ((1) से स्पष्ट रूप से भिन्न)
- (4) `apply_inverse_transpose` inverse transpose लागू करता है और एक बार फिर मूल ग्रिड पर लौट आता है

चारों पद्धतियों की "क्रिया की दिशा" एक ही स्क्रीन पर एक के बाद एक तुलना की जा सकती है।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-apply.mp4" controls width="560"></video>

> नोट: `apply_transposed_matrix` / `apply_inverse_transpose` के पैरामीटर **मूल मैट्रिक्स** हैं (पद्धति आंतरिक रूप से इसे परिवर्तित करती है), इसलिए पहले से परिवर्तित मैट्रिक्स पास न करें। `apply_inverse` सिंगुलर मैट्रिक्स (निर्धारक 0) के लिए सीधे `LinAlgError` उठाता है। `run_time` `self.play` को अग्रेषित होता है और चारों पद्धतियों को पास किया जा सकता है।

### apply_nonlinear_transformation / apply_function

दो अरैखिक प्रवेश बिंदु: पहला पहले फ़ोरग्राउंड ग्रिड को उपविभाजित करता है (`prepare_for_nonlinear_transform`) और फिर फ़ंक्शन लागू करता है (जहाँ मुड़ता है वहाँ चिकनी रेखाएँ), दूसरा फ़ंक्शन को बिंदु-दर-बिंदु लागू करता है (सरल खिंचाव के लिए अच्छा)।

```python
def apply_nonlinear_transformation(self, function: Callable[[np.ndarray], np.ndarray], **kwargs: Any) -> None:
def apply_function(self, function: MappingFunction, added_anims: list[Animation] = [], **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | बिंदु रूपांतरण फ़ंक्शन: यह `[x, y, z]` लेता है और **तीन घटक लौटाना चाहिए** `np.array([x', y', z'])` (`p[2]` न छोड़ें); कोई भी बिंदु-दर-बिंदु फ़ंक्शन **स्वीकार करता है** |
| `added_anims` | `list[Animation]` | `[]` | केवल `apply_function`: रूपांतरण के साथ-साथ चलाए जाने वाले अन्य एनिमेशन |
| `**kwargs` | `Any` | — | `self.play` को अग्रेषित: `run_time` (उदाहरण `1.6` का उपयोग करता है) इत्यादि |

> **रिटर्न**: कोई नहीं (यह आंतरिक रूप से `self.play` के माध्यम से एनिमेशन चलाता है)।

#### उदाहरण: अरैखिक रूपांतरण बदलना

लगातार दो बिंदु-दर-बिंदु फ़ंक्शन: `swirl` (मूल बिंदु से जितना दूर, उतना अधिक मुड़ता है) और `squash` (`tanh` के साथ ऊर्ध्वाधर रूप से चपटा करना, जो इसे सीमित रखता है)।

```python
import math
import numpy as np

from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # एनिमेशन समय खर्च किए बिना शीर्ष कैप्शन टेक्स्ट तुरंत बदलें
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class NonlinearDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        self.play = win.play   # हर apply_* आंतरिक रूप से self.play कॉल करता है, इसलिए पहले इसे विंडो से जोड़ें
        cap = Text("", font_size=26, color=YELLOW)   # शीर्ष कैप्शन टेक्स्ट (सामग्री बाद में बदली जाएगी)
        cap.to_edge(UP)   # शीर्षक को फ़्रेम के ऊपर ले जाएँ
        self.add(cap)   # इसे दृश्य में जोड़ें
        self.add_unit_square(animate=False)   # मोड़ को और स्पष्ट करने के लिए एक इकाई वर्ग जोड़ें

        def swirl(p):   # मूल बिंदु से दूरी के अनुसार घुमाएँ: जितना दूर, उतना अधिक मुड़ता है
            x, y = p[0], p[1]
            a = 0.5 * math.hypot(x, y)   # त्रिज्या की प्रति इकाई 0.5 रेडियन अधिक घुमाएँ
            c, s = math.cos(a), math.sin(a)
            return np.array([x * c - y * s, x * s + y * c, p[2]])

        def squash(p):   # ऊर्ध्वाधर रूप से चपटा करें: x अक्ष से जितना दूर, उतना ज़ोर से दबाव
            return np.array([p[0], 3.0 * math.tanh(p[1] / 3.0), p[2]])   # tanh इसे सीमित रखता है

        say(cap, "apply_nonlinear_transformation(swirl)")
        self.apply_nonlinear_transformation(swirl, run_time=2.5)   # पहले तल को उपविभाजित करें, फिर फ़ंक्शन लागू करें
        win.play(Wait(1.2))   # 2.0s रोकें

        say(cap, "apply_function(squash)")
        self.apply_function(squash, run_time=2.5)   # फ़ंक्शन को सीधे हर बिंदु पर लागू करें
        win.play(Wait(1.6))   # 1.6s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले संदर्भ के रूप में स्क्रीन पर एक इकाई वर्ग रखता है, फिर (1) `apply_nonlinear_transformation(swirl)` — प्रत्येक बिंदु मूल बिंदु के चारों ओर `0.5 × radius` रेडियन घूमता है, इसलिए पूरी ग्रिड एक भँवर में घूम जाती है और वर्ग मुड़कर घुमावदार किनारों वाला बन जाता है; (2) `apply_function(squash)` — y निर्देशांक `3·tanh(y/3)` से गुजरता है, इसलिए x अक्ष से जितना दूर, उतना ज़ोर से दबाव (दूर की ग्रिड रेखाएँ घनी पट्टियों में सिमट जाती हैं जबकि केंद्र जैसा था वैसा रहता है), और वर्ग बगल से चपटा हो जाता है।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-nonlinear.mp4" controls width="560"></video>

> नोट: फ़ंक्शन सिग्नेचर `p -> np.array([x', y', z'])` है, और लौटाए गए मान में **तीन घटक होने चाहिए** (`p[2]` z घटक है; बस इसे ज्यों का त्यों कॉपी करें), दो लौटाने पर shape त्रुटि होती है।
>
> `apply_nonlinear_transformation` पहले ग्रिड को उपविभाजित करता है (अधिक चिकनी रेखाएँ, भारी फ़्रेम), जबकि `apply_function` बिंदु-दर-बिंदु जाता है (`squash` जैसे सौम्य रूपांतरणों के लिए अच्छा)। दोनों एक साथ फ़ोरग्राउंड ग्रिड, आधार सदिशों, इकाई वर्ग और `moving_vectors` पर कार्य करते हैं।

### add_title / get_unit_square / add_unit_square

```python
def add_title(self, title: str | MathTex | Tex, scale_factor: float = 1.5, animate: bool = False) -> Self:
def get_unit_square(self, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, opacity: float = 0.3, stroke_width: float = 3) -> Rectangle:
def add_unit_square(self, animate: bool = False, **kwargs: Any) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `title` | `str \| MathTex \| Tex` | — | शीर्षक सामग्री; एक `str` `Tex` टाइपसेटिंग से गुजरता है और स्वतः बैकग्राउंड बार पाता है तथा फ़ोरग्राउंड लेयर में शामिल होता है |
| `scale_factor` | `float` | `1.5` | केवल `str` शीर्षक के लिए स्केल (यदि यह पहले से `Mobject` है तो अनदेखा); शीर्षक `to_edge(UP)` के साथ **फ़्रेम के शीर्ष** पर स्थिर होता है और ऊपरी सामग्री पर दबाव डालता है (इसीलिए उदाहरण 4 में कैप्शन टेक्स्ट नीचे जाता है) |
| `animate` | `bool` | `False` | `True` के साथ यह आंतरिक रूप से `Write` चलाता है (RTM के अंतर्गत पहले `self.play = win.play` सेट करें) |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | केवल `get_unit_square`: वर्ग का रंग |
| `opacity` | `float` | `0.3` | केवल `get_unit_square`: फ़िल अपारदर्शिता |
| `stroke_width` | `float` | `3` | केवल `get_unit_square`: स्ट्रोक चौड़ाई |
| `**kwargs` | `Any` | — | केवल `add_unit_square`: एनिमेशन को अग्रेषित (`run_time` इत्यादि) |

> **रिटर्न**: `add_title` / `add_unit_square` `Self` लौटाते हैं (पहले से दृश्य में और रूपांतरण-योग्य के रूप में पंजीकृत); `get_unit_square` केवल एक `Rectangle` बनाता है।

### add_vector / write_vector_coordinates / add_transformable_label

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = False, **kwargs: Any) -> Arrow:
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def add_transformable_label(self, vector: Vector, label: MathTex | str, transformation_name: str | MathTex = "L", new_label: str | MathTex | None = None, **kwargs: Any) -> MathTex:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | एक निर्देशांक सूची (जैसे `[2, 1]`) या तैयार `Arrow`; `moving_vectors` में पंजीकृत होता है ताकि `apply_*` इसे साथ में रूपांतरित करे |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | केवल `add_vector`: सदिश का रंग |
| `animate` | `bool` | `False` | केवल `add_vector`: `VectorScene` के विपरीत, **डिफ़ॉल्ट रूप से कोई एनिमेशन नहीं चलता**; `GrowArrow` प्रवेश के लिए `True` पास करें (उदाहरण 4) |
| `label` | `MathTex \| str` | — | केवल `add_transformable_label`: रूपांतरण पर स्वतः पुनर्लिखित होने वाला लेबल (उदाहरण में `w`) |
| `transformation_name` | `str \| MathTex` | `"L"` | केवल `add_transformable_label`: पुनर्लेखन के बाद उपसर्ग, `w` → `L(w)` |
| `new_label` | `str \| MathTex \| None` | `None` (स्वतः `L(...)` बनाता है) | केवल `add_transformable_label`: पूरी तरह कस्टम पुनर्लिखित लेबल |
| `label_scale_factor` | `float` | `0.8` | केवल `add_transformable_label`: लेबल स्केल |
| `**kwargs` | `Any` | — | `Arrow` / एनिमेशन / लेबल निर्माण को अग्रेषित |

> **रिटर्न**: `add_vector` एक `Arrow` लौटाता है; `write_vector_coordinates` एक `Matrix` लौटाता है (एक कॉलम मैट्रिक्स, जो फ़ोरग्राउंड लेयर में भी जोड़ा जाता है); `add_transformable_label` एक `MathTex` लौटाता है।

#### उदाहरण: संयोजन बदलना

ऊपर की पद्धतियाँ एक पूरी "रैखिक बीजगणित कक्षा" में शृंखलाबद्ध हैं: शीर्षक → इकाई वर्ग → सदिश → निर्देशांक मैट्रिक्स → पुनर्लेखनी-योग्य लेबल → 90° घुमाएँ, सब एक-दूसरे से जुड़े हुए।

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, DOWN, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # एनिमेशन समय खर्च किए बिना शीर्ष कैप्शन टेक्स्ट तुरंत बदलें
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

def say_low(cap, text):   # केवल ComposeDemo के लिए: add_title के लिए ऊपर जगह बनाने हेतु कैप्शन नीचे रखें
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(DOWN))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ComposeDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        self.play = win.play   # add_title / add_unit_square / add_vector आंतरिक रूप से self.play कॉल करते हैं, इसलिए पहले इसे विंडो से जोड़ें
        cap = Text("", font_size=26, color=YELLOW)   # ऊपर शीर्षक के लिए जगह बनाने हेतु कैप्शन नीचे रखें
        cap.to_edge(DOWN)   # शीर्षक को फ़्रेम के नीचे ले जाएँ
        self.add(cap)   # इसे दृश्य में जोड़ें

        say_low(cap, "add_title('Linear Transformation', animate=True)")
        self.add_title("Linear Transformation",   # बड़ा शीर्ष शीर्षक (स्वतः बैकग्राउंड बार पाता है और फ़ोरग्राउंड लेयर में शामिल होता है)
                       scale_factor=0.9, animate=True)   # animate=True के साथ यह आंतरिक रूप से Write चलाता है
        self.title.background_rectangle.set_fill(opacity=1.0)
        win.play(Wait(1.3))   # 2.1s रोकें

        say_low(cap, "add_unit_square(animate=True)")
        self.add_unit_square(animate=True)   # इकाई वर्ग बनाएँ (DrawBorderThenFill)
        win.play(Wait(1.0))   # 1.7s रोकें

        say_low(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # एक सदिश जोड़ें और इसे moving_vectors में पंजीकृत करें
        win.play(Wait(1.2))   # 2.0s रोकें

        say_low(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # कॉलम-मैट्रिक्स निर्देशांक लिखें
        win.play(Wait(1.2))   # 2.0s रोकें

        say_low(cap, "add_transformable_label(v, 'w', ...)")
        self.add_transformable_label(v, "w",   # रूपांतरण पर स्वतः पुनर्लिखित होने वाला लेबल
                                     transformation_name="L",
                                     label_scale_factor=0.8)
        win.play(Wait(1.2))   # 2.0s रोकें

        say_low(cap, "apply_matrix([[0, -1], [1, 0]])  rotate 90°")
        self.apply_matrix([[0, -1], [1, 0]], run_time=2.3)   # 90° घुमाएँ: वर्ग ऊर्ध्वाधर हो जाता है, लेबल मैट्रिक्स के साथ पुनर्लिखित होता है
        win.play(Wait(1.6))   # 1.6s रोकें और समाप्त करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पूरा क्लिप दर्शाता है कि "शिक्षण तत्वों का एक समूह कैसे एक-दूसरे से जुड़ता है"।

- (1) `add_title(..., animate=True)` ऊपर बड़ा शीर्षक `Write` करता है (स्वतः बैकग्राउंड बार के साथ)
- (2) `add_unit_square(animate=True)` इकाई वर्ग बनाता है
- (3) `add_vector([2, 1], animate=True)` पीले सदिश को `GrowArrow` के साथ बढ़ाता है और इसे `moving_vectors` में पंजीकृत करता है
- (4) `write_vector_coordinates(v)` उसके बगल में कॉलम मैट्रिक्स `★[2, 1]` लिखता है
- (5) `add_transformable_label(v, "w", ...)` एक ऐसा लेबल जोड़ता है जो रूपांतरण के साथ पुनर्लिखित होता है
- (6) `apply_matrix` 90° घुमाता है — वर्ग ऊर्ध्वाधर हो जाता है, सदिश ऊपर-बाएँ इंगित करता है, `w` लेबल `L(w)` में पुनर्लिखित हो जाता है, और निर्देशांक मैट्रिक्स जहाँ था वहीं रहता है (फ़ोरग्राउंड लेयर रूपांतरण में भाग नहीं लेती)

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-compose.mp4" controls width="560"></video>

> नोट: `add_title` फ़्रेम के **शीर्ष** पर स्थिर होता है, इसलिए यह उदाहरण अपना कैप्शन टेक्स्ट नीचे रखता है (`say_low`) — अपने स्वयं के दृश्यों में भी इसी तरह शीर्षक के लिए जगह बनाएँ।
>
> `LinearTransformationScene` में, `add_vector` **डिफ़ॉल्ट रूप से `animate=False`** है (`VectorScene` के `True` के विपरीत), इसलिए प्रवेश एनिमेशन के लिए इसे स्पष्ट रूप से पास करें।
>
> लेबल पुनर्लेखन `apply_*` चलते समय होता है (वीडियो के अंत में `w` → `L(w)`); कॉलम मैट्रिक्स फ़ोरग्राउंड लेयर पर है और **रूपांतरण के साथ नहीं हिलता**, जो जानबूझकर है (निर्देशांक मान रूपांतरण-पूर्व के हैं)।

---

इन्हें भी देखें: [VectorScene](04-VectorScene.md), [ThreeDScene](02-ThreeDScene-3D-दृश्य.md), [दृश्य मूल बातें](../दृश्य/01-दृश्य-की-मूल-बातें.md)
