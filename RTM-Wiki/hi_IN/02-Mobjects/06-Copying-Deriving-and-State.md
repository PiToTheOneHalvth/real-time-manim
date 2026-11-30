# कॉपी करना, व्युत्पन्न करना और स्थिति

यह अनुभाग ऑब्जेक्ट की कॉपी बनाना, एक ऑब्जेक्ट को दूसरे में बदलना, स्थिति सहेजना और पुनर्स्थापित करना, तथा `Transform` के पीछे के इंटरपोलेशन और संरेखण इंटरफ़ेस को कवर करता है।

इनमें से, `copy` (जो नया ऑब्जेक्ट लौटाता है) और `generate_target` (जो `self.target` लौटाता है) को छोड़कर, सभी self लौटाते हैं और श्रृंखलाबद्ध किए जा सकते हैं।

## पैरामीटर

### copy

```python
def copy() -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| (कोई पैरामीटर नहीं) | — | — | गहरी कॉपी (सभी submobjects और शैलियों सहित) |

> **लौटाता है**: एक नया, स्वतंत्र ऑब्जेक्ट। नई कॉपी **स्वतः दृश्य में नहीं आती** — इसे मैन्युअल रूप से `self.add(...)` करें या किसी एनिमेशन को दें; मूल में बाद के बदलाव कॉपी को प्रभावित नहीं करते।

#### उदाहरण: गहरी कॉपी दोनों को स्वतंत्र छोड़ती है

एक नीला वर्ग लाल जुड़वाँ में कॉपी किया जाता है और मूल फिर हरा हो जाता है — जुड़वाँ लाल रहता है, जो सिद्ध करता है कि दोनों पूरी तरह स्वतंत्र हैं।

```python
from real_time_manim import Scene, Square, \
    BLUE, RED, GREEN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CopyDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6).shift(LEFT * 3.5)   #मूल
        self.add(sq)   #दृश्य में जोड़ें
        twin = sq.copy()   #गहरी कॉपी: एक स्वतंत्र कॉपी जो स्वतः दृश्य में प्रवेश नहीं करती
        twin.set_color(RED).shift(RIGHT * 2.0)   #कॉपी का रंग बदलें और उसे दूर ले जाएँ: मूल से स्वतंत्र
        self.add(twin)   #कॉपी को दृश्य में जोड़ें
        win.play(FadeIn(twin), run_time=0.5)   #कॉपी को फ़ेड इन करें
        win.play(sq.animate.set_color(GREEN), run_time=0.5)   #मूल का रंग बदलें: कॉपी बिल्कुल नहीं हिलती
        win.play(Wait(0.4))   #0.4 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: बाईं ओर का नीला वर्ग पहले एक जुड़वाँ `copy()` करता है, जिसे तुरंत लाल रंग दिया जाता है और दृश्य में प्रवेश करने से पहले दाईं ओर ले जाया जाता है (`copy` स्वयं दृश्य में प्रवेश नहीं करता)।

फिर **मूल** हरा होने का एनिमेशन चलाता है — दाईं ओर की कॉपी बिल्कुल नहीं हिलती और लाल रहती है। "गहरी कॉपी" का यही अर्थ है: vertices, रंग और submobjects सभी स्वतंत्र हैं, इसलिए एक को बदलने से दूसरा कभी प्रभावित नहीं होता।

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-copy.mp4" controls width="560"></video>

> नोट: `copy` एक **गहरी** कॉपी है, इसलिए कॉपी किसी भी updater को भी क्लोन करती है, अतः उपयोग से पहले `clear_updaters` करना याद रखें।
>
> "एक साथ बदलने वाली दो समान कॉपियों" के लिए reference / `VGroup` का उपयोग करें; `copy` का उपयोग केवल तब करें जब आपको स्वतंत्र बदलाव चाहिए।

### become

```python
def become(mobject: Mobject, match_height: bool = False, match_width: bool = False,
           match_depth: bool = False, match_center: bool = False,
           stretch: bool = False) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | लक्ष्य आकार |
| `match_height` / `match_width` / `match_depth` | `bool` | `False` | **अपनी** ऊँचाई/चौड़ाई/गहराई बनाए रखें (लक्ष्य को समानुपात में स्केल करते हुए) |
| `match_center` | `bool` | `False` | अपनी केंद्र स्थिति बनाए रखें (अन्यथा यह लक्ष्य की स्थिति भी ले लेता है) |
| `stretch` | `bool` | `False` | तीनों `match_*` को अनदेखा करता है और **लक्ष्य को तीनों आयामों में** अपनी ऊँचाई/चौड़ाई/गहराई तक खींचता है (विकृत करता है) |

> **लौटाता है**: self। `become` आकार को **तुरंत** बदलता है — इसे सीधे कॉल करने पर कोई ट्रांज़िशन नहीं मिलता; केवल `.animate` के साथ ही आपको एनिमेशन मिलता है।

#### उदाहरण: `become` की स्थिति और `stretch`

एक वृत्त पहले सीधे दाईं ओर के आयत में `become` करता है (आकार और स्थिति दोनों स्थानांतरित हो जाते हैं); फिर यह बाईं ओर के छोटे वृत्त में `match_center=True, stretch=True` के साथ `become` करता है — छोटा वृत्त 3.0×1.4 दीर्घवृत्त में खिंच जाता है जबकि स्थिति यथावत रहती है।

```python
from real_time_manim import Scene, Circle, Rectangle, \
    ORANGE, PURPLE, TEAL, RIGHT, LEFT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BecomeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        circ = Circle(radius=0.9, color=ORANGE, fill_opacity=0.7)   #वृत्त
        self.add(circ)   #दृश्य में जोड़ें
        rect = Rectangle(width=3.0, height=1.4, color=PURPLE, fill_opacity=0.7).shift(RIGHT * 3.2)   #लक्ष्य आयत दाईं ओर है
        win.play(circ.animate.become(rect), run_time=0.6)   #आकार और स्थिति दोनों लक्ष्य के अनुसार बदल जाते हैं
        print("after become: width =", round(circ.width, 2), "position =", circ.get_center().round(2))   #3.0, यह दाईं ओर चला गया है
        dot = Circle(radius=0.3, color=TEAL).shift(LEFT * 3.2)   #लक्ष्य छोटा वृत्त बाईं ओर है
        win.play(circ.animate.become(dot, match_center=True, stretch=True),
                 run_time=0.5)   #stretch लक्ष्य को अपने 3.0×1.4 तक खींचता है (छोटा वृत्त → दीर्घवृत्त), match_center स्थिति को यथावत रखता है
        print("after stretch+center:", round(circ.width, 2), round(circ.height, 2), circ.get_center().round(2))   #3.0 1.4, स्थिति अपरिवर्तित
        win.play(Wait(0.4))   #0.4 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: नारंगी वृत्त का पहला `become(rect)` — vertices और रंग सभी दाईं ओर के बैंगनी आयत से बदल जाते हैं, और यहाँ तक कि **स्थिति** भी स्थानांतरित हो जाती है (कंसोल `width=3.0`, केंद्र दाईं ओर चला गया है)।

दूसरी कॉल `match_center=True, stretch=True` को संयोजित करती है: `stretch` लक्ष्य छोटे वृत्त को **अपने वर्तमान 3.0×1.4** के अनुसार दीर्घवृत्त में खींचता है, जबकि `match_center` स्थिति को स्थिर रखता है — इसलिए बाईं ओर का छोटा वृत्त लक्ष्य ऊपर-दाईं ओर स्थित एक टील दीर्घवृत्त बन जाता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-become.mp4" controls width="560"></video>

> नोट: `stretch=True` के साथ **तीनों आयाम** अपने अनुसार खींचे जाते हैं, और तीनों `match_*` अब प्रभावी नहीं होते (स्रोत में `stretch` शाखा उन्हें सीधे ओवरराइट कर देती है); `stretch` के बिना, `match_*` लक्ष्य को **समानुपात में** स्केल करता है।
>
> सीधे `become` कॉल करना तात्कालिक छलांग है; ट्रांज़िशन के लिए `animate.become(...)` या `Transform` लिखें।

### save_state / restore

```python
def save_state() -> Self
def restore() -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| (दोनों में से कोई पैरामीटर नहीं लेता) | — | — | पहला स्थिति/आकार/रंग/संरचना को `self.saved_state` में सहेजता है; दूसरा `become(saved_state)` के साथ पुनर्स्थापित करता है |

> **लौटाता है**: self। पहले सहेजे बिना `restore` कॉल करने पर त्रुटि उठती है; स्नैपशॉट को ओवरराइट करने के लिए आप बार-बार `save_state` कर सकते हैं।

#### उदाहरण: सहेजना और पुनर्स्थापित करना

ऊपर-बाईं ओर का वर्ग पहले `save_state` करता है, फिर उसे बड़ा किया जाता है, हरा किया जाता है और दाईं ओर ले जाया जाता है, और `animate.restore()` उसे पूरी तरह सहेजी गई स्थिति में वापस ले आता है।

```python
from real_time_manim import Scene, Square, \
    BLUE, GREEN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class SaveRestoreDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.7).shift(LEFT * 3.0)   #नीला वर्ग
        self.add(sq)   #दृश्य में जोड़ें
        sq.save_state()   #स्थिति/आकार/रंग/संरचना को saved_state में सहेजें
        win.play(sq.animate.scale(1.8).set_color(GREEN).shift(RIGHT * 3.0), run_time=0.7)   #बड़ा करें, हरा करें, दाईं ओर ले जाएँ
        win.play(sq.animate.restore(), run_time=0.6)   #सहेजने के समय की स्थिति में पुनर्स्थापित करें
        win.play(Wait(0.4))   #0.4 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: बाईं ओर का नीला वर्ग पहले पूरा सेट — "स्थिति, आकार, रंग, vertex संरचना" — `save_state()` करता है; फिर एक ही बार में इसे 1.8× स्केल किया जाता है, हरा किया जाता है और 3 से दाईं ओर ले जाया जाता है (तीन बदलाव एक ही `animate` श्रृंखला पर); अंत में `sq.animate.restore()` पुनर्स्थापन एनिमेशन चलाता है — आकार, रंग और स्थिति सभी उस क्षण पर लौट आते हैं जब इसे सहेजा गया था। यह मानक "बाहर खेलने जाओ, फिर एक क्लिक में घर आ जाओ" पैटर्न है।

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-save_restore.mp4" controls width="560"></video>

> नोट: `save_state` एक **रेफ़रेंस-शैली स्नैपशॉट** है (`become` अर्थशास्त्र), इसलिए संरचनात्मक बदलाव भी पुनर्स्थापित होते हैं; स्नैपशॉट के बिना `restore()` सीधे त्रुटि उठाता है, इसलिए किसी शर्त-शाखा के अंदर इस पर जोखिम न लें। कई `save_state` कॉल पुराने स्नैपशॉट को ओवरराइट करते हैं; कई स्लॉट के लिए, स्वयं कई कॉपियाँ रखें।

### generate_target

```python
def generate_target(use_deepcopy: bool = False) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `use_deepcopy` | `bool` | `False` | `True` `deepcopy` का उपयोग करता है; डिफ़ॉल्ट `copy()` का उपयोग करता है |

> **लौटाता है**: स्वयं `self.target` स्नैपशॉट (self नहीं!) इसे `MoveToTarget` एनिमेशन के साथ जोड़कर "ऑब्जेक्ट को उसमें बदलें" — लक्ष्य स्थिति कुछ भी बदल सकती है: स्थिति, आकार, रंग, submobjects।

#### उदाहरण: `generate_target` + `MoveToTarget`

एक पीला वर्ग लक्ष्य स्नैपशॉट जनरेट करता है; स्नैपशॉट को दाईं ओर ले जाया जाता है, बड़ा किया जाता है और रंगा जाता है, और `MoveToTarget` ऑब्जेक्ट के उसमें बदलने का एनिमेशन चलाता है।

```python
from real_time_manim import Scene, Square, \
    YELLOW, TEAL, LEFT, RIGHT, MoveToTarget
from real_time_manim.vulkan_bind import MLWindow, Wait

class TargetDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        sq = Square(color=YELLOW, side_length=1.2).shift(LEFT * 3.5)   #पीला वर्ग
        self.add(sq)   #दृश्य में जोड़ें
        sq.generate_target(use_deepcopy=False)   #self.target स्नैपशॉट जनरेट करें (ऑब्जेक्ट स्वयं गायब नहीं होता)
        sq.target.shift(RIGHT * 3.0).scale(1.6).set_color(TEAL)   #स्नैपशॉट पर लक्ष्य आकार व्यवस्थित करें
        win.play(MoveToTarget(sq), run_time=0.7)   #ऑब्जेक्ट को लक्ष्य आकार तक एनिमेट करें
        win.play(Wait(0.4))   #0.4 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: `generate_target()` के बाद पीले वर्ग के पास एक अतिरिक्त `self.target` स्नैपशॉट होता है (ऑब्जेक्ट स्वयं अभी भी स्क्रीन पर है); जो चाहें बदलाव सीधे **स्नैपशॉट** पर करें — इसे 3 से दाईं ओर ले जाएँ, 1.6× स्केल करें, टील रंग दें; अंत में `MoveToTarget(sq)` ऑब्जेक्ट के "लक्ष्य स्थिति की ओर संक्रमण" का एनिमेशन चलाता है। यह `Transform(object, copy)` से अधिक सहज है: लक्ष्य स्थिति बस एक स्नैपशॉट है जिसे आप स्वतंत्र रूप से संपादित करते हैं।

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-target.mp4" controls width="560"></video>

> नोट: `generate_target` `self.target` लौटाता है, self नहीं (इसे सीधे असाइन करने से आपका ऑब्जेक्ट बदल जाएगा), इसलिए श्रृंखलाबद्ध लेखन में सावधान रहें। `use_deepcopy=True` और आगे जाता है (अपरिवर्तनीय विशेषताओं सहित); डिफ़ॉल्ट `copy()` सामान्यतः पर्याप्त है।

### interpolate

```python
def interpolate(self, starting_mobject: Mobject, target_mobject: Mobject,
                alpha: float, *args, **kwargs) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `starting_mobject` / `target_mobject` | `Mobject` | — | प्रारंभ स्थिति / अंत स्थिति |
| `alpha` | `float` | — | 0 = प्रारंभ, 1 = अंत |
| `*args` / `**kwargs` | `Any` | — | आंतरिक manim मूल को अग्रेषित; `path_func` (`straight_path()`, `arc_path` परिवार) अभी भी काम करता है |

> **लौटाता है**: self। `Transform` के नीचे की परत: यह ऑब्जेक्ट को **तुरंत** `alpha` पर दो स्थितियों की इंटरपोलेटेड स्थिति में बदल देता है। RTM मूल विधि का नाम `compat.py` में `original_interpolate` कर देता है और उसे रैप करता है: बेमेल point counts अब **स्वतः** `align_points` करते हैं (मूल का `path_func` arc व्यवहार अपरिवर्तित है)।

#### उदाहरण: इंटरपोलेटेड स्थिति को हाथ से लेना

एक हरा वर्ग अपनी प्रारंभ और अंत स्थितियों की-की एक कॉपी रखता है; `interpolate(s1, s2, 0.5)` तुरंत मध्य स्थिति लेता है, फिर `become(s2)` अंत से तुलना करता है।

```python
from real_time_manim import Scene, Square, \
    GREEN, RIGHT, PI, straight_path
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        sq = Square(color=GREEN, side_length=1.2)   #हरा वर्ग
        self.add(sq)   #दृश्य में जोड़ें
        win.play(Wait(0.4))   #प्रारंभ स्थिति देखें
        s1 = sq.copy()   #प्रारंभ स्थिति
        s2 = sq.copy().shift(RIGHT * 2.5).scale(1.5).rotate(PI / 4)   #अंत स्थिति
        sq.interpolate(s1, s2, 0.5, path_func=straight_path())   #alpha=0.5 पर इंटरपोलेटेड स्थिति सीधे लें (तुरंत)
        win.play(Wait(0.5))   #मध्य स्थिति देखें
        win.play(sq.animate.become(s2), run_time=0.4)   #फिर तुलना के लिए अंत स्थिति तक एनिमेट करें
        win.play(Wait(0.3))   #0.3 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: कैनवास के बीच का हरा वर्ग पहले 0.4 सेकंड रुकता है (प्रारंभ), फिर दो `copy` प्रारंभ और अंत स्थितियाँ परिभाषित करते हैं (2.5 दाईं ओर, 1.5× स्केल, 45° घुमाया); `interpolate(s1, s2, 0.5, straight_path())` इसे **तुरंत** ठीक आधे रास्ते पर रखता है — स्थिति/आकार/कोण सभी मध्यबिंदु पर; अंत में `animate.become(s2)` इसे अंत तक एनिमेट करता है, जिससे "मध्य स्थिति" और "अंत स्थिति" के बीच स्थितीय अंतर की तुलना करना आसान हो जाता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-interpolate.mp4" controls width="560"></video>

> नोट:
>
> - `interpolate` एक **तात्कालिक** फ़ंक्शन है (यह एक ही फ़्रेम में पहुँचता है); निरंतर ट्रांज़िशन के लिए इसे `Transform` / `MoveToTarget` को दें, जो इसे प्रति फ़्रेम एक बार कॉल करते हैं।
> - तीनों के बीच point-count बेमेल होने पर त्रुटि उठती है — आकृतियों के पार इंटरपोलेट करने से पहले `align_points` कॉल करें (नीचे देखें)।
> - `alpha` 0–1 से आगे जा सकता है (एक्सट्रापोलेशन), लेकिन यह सामान्यतः अनुशंसित नहीं है।

### match_dim_size / match_width / match_height / match_depth

```python
def match_dim_size(mobject: Mobject, dim: int, **kwargs: Any) -> Self
def match_width(mobject: Mobject, **kwargs: Any) -> Self
def match_height(mobject: Mobject, **kwargs: Any) -> Self
def match_depth(mobject: Mobject, **kwargs: Any) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | संदर्भ ऑब्जेक्ट |
| `dim` | `int` | — | केवल `match_dim_size`: `0` चौड़ाई, `1` ऊँचाई, `2` गहराई |
| `**kwargs` | `Any` | — | `rescale_to_fit` को पास किया जाता है, जैसे `stretch=True` |

> **लौटाता है**: self। डिफ़ॉल्ट रूप से यह संदर्भ के समान आकार तक **समानुपात में** स्केल करता है (`match_width` चौड़ाई और ऊँचाई दोनों बदलता है); `stretch=True` केवल उसी आयाम को समायोजित करता है।

#### उदाहरण: समानुपातिक बनाम खींचा हुआ मिलान

एक ग्रे आयत पैमाने का काम करता है: नीले वर्ग का `match_width` समान चौड़ाई तक समानुपात में स्केल होता है (ऊँचाई भी 2.6 तक चली जाती है); लाल वर्ग का `match_dim_size(ref, 1, stretch=True)` मिलान के लिए केवल ऊँचाई को दबाता है।

```python
from real_time_manim import Scene, Rectangle, Square, \
    BLUE, RED, GREY, UP, LEFT
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchSizeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        ref = Rectangle(width=2.6, height=1.0, color=GREY, fill_opacity=0.5).shift(UP * 1.6)   #संदर्भ आयत
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.0)   #समानुपातिक तुलना
        m2 = Square(color=RED, side_length=1.8).shift(LEFT * 1.0)   #खींची हुई तुलना
        self.add(ref, m1, m2)   #दृश्य में जोड़ें
        win.play(m1.animate.match_width(ref), run_time=0.5)   #संदर्भ की चौड़ाई तक समानुपात में स्केल करें
        print("after match_width:", round(m1.width, 2), round(m1.height, 2))   #2.6 2.6
        win.play(m2.animate.match_dim_size(ref, 1, stretch=True), run_time=0.5)   #match_dim_size: dim=1, केवल इस आयाम को दबाएँ
        print("after match_dim_size:", round(m2.width, 2), round(m2.height, 2))   #1.8 1.0
        m2.match_depth(ref)   #match_depth: सपाट ऑब्जेक्ट्स के लिए सुरक्षित नो-ऑप (सभी आयाम लंबाई 0 हैं)
        print("after match_depth:", round(m2.width, 2), round(m2.height, 2))   #अपरिवर्तित
        win.play(Wait(0.4))   #0.4 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: एक ग्रे आयत (2.6×1.0) पैमाने का काम करता है।

- नीले वर्ग का `match_width(ref)` चौड़ाई 2.6 तक **समानुपात में** स्केल होता है, इसलिए ऊँचाई भी 2.6 हो जाती है (कंसोल `2.6 2.6`)।
- लाल वर्ग का `match_dim_size(ref, 1, stretch=True)` — `dim=1` का अर्थ ऊँचाई है और `stretch=True` केवल उसी आयाम को दबाता है, जिससे 1.8 का वर्ग सपाट 1.8×1.0 पट्टी बन जाता है।
- अंत में `match_depth` सपाट ऑब्जेक्ट्स के लिए सुरक्षित नो-ऑप है (चौड़ाई अपरिवर्तित है)।

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_size.mp4" controls width="560"></video>

> नोट: यह परिवार `rescale_to_fit` का "किसी और को पैमाने के रूप में उपयोग करें" संस्करण है — `match_width`, `rescale_to_fit(reference.width, 0)` के समतुल्य है। `match_width` / `match_height` डिफ़ॉल्ट रूप से समानुपातिक हैं; किसी एकल आयाम को बाध्य करने के लिए आपको स्पष्ट रूप से `stretch=True` पास करना होगा।

### match_coord / match_x / match_y / match_z / match_points / align_points

```python
def match_coord(mobject: Mobject, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def match_x(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_y(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_z(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_points(mobject: Mobject, copy_submobjects: bool = True) -> Self
def align_points(mobject: Mobject) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | संदर्भ ऑब्जेक्ट |
| `dim` | `int` | — | केवल `match_coord`: `0`/`1`/`2` |
| `direction` | vector | `ORIGIN` | अपने किस की-पॉइंट से संरेखित करना है (`DOWN` = निचला किनारा संरेखित करें) |
| `copy_submobjects` | `bool` | `True` | हस्ताक्षर संगतता के लिए रखा गया पैरामीटर |

> **लौटाता है**: self। `match_coord` एक आयाम के अनुदिश अपने की-पॉइंट निर्देशांक को संदर्भ के अनुसार सेट करता है (`match_x` और इसके साथी इसके लिए शुगर हैं); `match_points` **vertices को सीधे कॉपी करता है** (आकृति और आकार दोनों संदर्भ के अनुसार हो जाते हैं); `align_points` केवल **vertex count** संरेखित करता है (`Transform` इंटरपोलेशन की पूर्वापेक्षा) दृश्य रूप बदले बिना।

#### उदाहरण: निर्देशांक मिलान, vertex कॉपी करना और point-count संरेखण

एक ग्रे वृत्त संदर्भ का काम करता है: नीले वर्ग का `match_x` (x संरेखित करें), लाल वर्ग का `match_coord(ref, 1, direction=DOWN)` (निचला किनारा संरेखित करें); छोटे वृत्त का `match_points(ref)` उसे संदर्भ के समान वृत्त बना देता है, फिर `align_points` दोनों point counts प्रिंट करता है।

```python
from real_time_manim import Scene, Circle, Square, \
    BLUE, RED, TEAL, GREY, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchPosDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        ref = Circle(radius=0.8, color=GREY, fill_opacity=0.5).shift(UP * 1.5 + RIGHT * 2.0)   #संदर्भ वृत्त
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + DOWN * 1.5)   #x-संरेखण तुलना
        m2 = Square(color=RED, side_length=1.0).shift(LEFT * 1.5 + DOWN * 1.5)   #y-किनारा-संरेखण तुलना
        self.add(ref, m1, m2)   #दृश्य में जोड़ें
        win.play(m1.animate.match_x(ref), run_time=0.5)   #match_x: x को संदर्भ के केंद्र से संरेखित करें
        win.play(m2.animate.match_coord(ref, 1, direction=DOWN), run_time=0.5)   #match_coord: dim=1, निचले किनारे से संरेखित करें
        print("ref centre =", ref.get_center().round(2), "| m1 centre =", m1.get_center().round(2))   #x समान है
        mp = Circle(color=TEAL, radius=0.4).shift(LEFT * 3.5 + UP * 1.5)   #आकार बदलने वाला वृत्त
        self.add(mp)   #दृश्य में जोड़ें
        win.play(mp.animate.match_points(ref), run_time=0.5)   #match_points: संदर्भ के vertices सीधे कॉपी करें (आकृति और आकार दोनों बदलते हैं)
        print("after match_points width =", round(mp.width, 2))   #1.6, संदर्भ से मेल खाता है
        mp.align_points(ref)   #align_points: vertex counts संरेखित करें (इंटरपोलेशन की पूर्वापेक्षा)
        print("points after align_points =", mp.get_num_points(), ref.get_num_points())   #दोनों समान
        win.play(Wait(0.4))   #0.4 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: ऊपर-दाईं ओर का ग्रे वृत्त संदर्भ का काम करता है।

- नीले वर्ग का `match_x(ref)` केवल x को वृत्त के केंद्र से मिलाने के लिए हिलाता है (y नहीं हिलता)।
- लाल वर्ग का `match_coord(ref, 1, direction=DOWN)` `DOWN` की-पॉइंट का उपयोग करके y संरेखित करता है — इसका **निचला किनारा** वृत्त के निचले किनारे के साथ पंक्तिबद्ध होता है (कंसोल जाँच के लिए दोनों केंद्रों के x/y प्रिंट करता है)।
- ऊपर-बाईं ओर के छोटे वृत्त की त्रिज्या संदर्भ की केवल आधी है, और `match_points(ref)` संदर्भ के **vertex array** को पूरी तरह कॉपी कर देता है, इसलिए छोटा वृत्त तुरंत संदर्भ के समान वृत्त बन जाता है (चौड़ाई 1.6)।
- `align_points(ref)` दोनों ओर vertex counts संरेखित करता है, प्रत्येक 32 points प्रिंट करता है — ठीक वही जो `Transform` आकृतियों के पार इंटरपोलेट करने से पहले करता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_pos.mp4" controls width="560"></video>

> नोट:
>
> - `match_coord` केवल **एक आयाम** के निर्देशांक को संरेखित करता है, पूरी स्थिति को नहीं।
> - `match_points` **सभी vertices** कॉपी करता है (रंग संरचना के बाहर सब कुछ), इसलिए एक वृत्त बिल्कुल दूसरे का वृत्त ले लेता है।
> - `align_points` केवल मिलते-जुलते point counts की गारंटी देता है; बीच में रूप में fill बेमेल की झलक हो सकती है, इसलिए यह सामान्यतः केवल एनिमेशन के लिए पूर्व-चरण के रूप में उपयोग होता है।

---

इन्हें भी देखें: [animate सिंटैक्स](07-animate-Syntax.md) | [Updaters](08-Updaters.md)