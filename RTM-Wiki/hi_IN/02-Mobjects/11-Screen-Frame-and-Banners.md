# स्क्रीन फ़्रेम और ब्रांडेड बैनर

लेआउट मॉक-अप आयतें और आधिकारिक Manim लोगो बैनर — `frame.py` / `logo.py` में मौजूद कम-आवृत्ति वाले दृश्य ऑब्जेक्ट।

## पैरामीटर

### ScreenRectangle

```python
def ScreenRectangle(aspect_ratio: float = 16.0 / 9.0, height: float = 4,
                    **kwargs: Any) -> None
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `aspect_ratio` | `float` | `16/9` | पहलू अनुपात |
| `height` | `float` | `4` | ऊँचाई |
| `**kwargs` | `Any` | — | `Rectangle` को पास किया जाता है (`color=`, `fill_opacity=`, …) |

> **लौटाता है**: एक नया `ScreenRectangle` (`Rectangle` के सभी मेथड विरासत में मिलते हैं)। यह "स्क्रीन अनुपात" पर बनी एक आयत है, जो सामान्यतः "एक स्क्रीन / एक लेआउट क्षेत्र" को दर्शाती है, और इसे `arrange`, `to_edge` से व्यवस्थित किया जाता है। **अतिरिक्त पठन/लेखन प्रॉपर्टी `aspect_ratio`**: इसे असाइन करने पर स्वतः `stretch_to_fit_width` कॉल होता है, जिससे ऊँचाई बदले बिना अनुपात बदल जाता है।

#### उदाहरण: एक 16:9 मॉक स्क्रीन और `aspect_ratio`

साथ-साथ दो 16:9 स्क्रीन आयतें; दाईं वाली की `aspect_ratio` को 1.0 करने पर ऊँचाई वही रहती है और चौड़ाई घटकर ऊँचाई के बराबर हो जाती है।

```python
from real_time_manim import Scene, ScreenRectangle, \
    BLUE, GREEN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScreenRectDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        s1 = ScreenRectangle(height=2.6, color=BLUE)   # 16:9 पर बनी एक मॉक स्क्रीन
        s1.shift(LEFT * 3.4)   # इसे बाईं ओर रखें
        s2 = ScreenRectangle(height=2.6, color=GREEN).next_to(s1, RIGHT, buff=0.5)   # दाईं ओर तुलना के लिए
        self.add(s1, s2)   # दृश्य में जोड़ें
        print("s1 width, height =", round(s1.width, 2), round(s1.height, 2))   #16:9
        win.play(FadeIn(s1), FadeIn(s2), run_time=0.5)   # फ़ेड इन
        s2.aspect_ratio = 1.0   # अतिरिक्त पठन/लेखन प्रॉपर्टी: वर्ग बन जाती है, ऊँचाई अपरिवर्तित (तुरंत प्रभावी)
        print("s2 after =", round(s2.aspect_ratio, 2), round(s2.width, 2), round(s2.height, 2))   #1.0 2.6 2.6
        win.play(Wait(0.5))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: 2.6 ऊँचाई वाली दो स्क्रीन आयतें साथ-साथ फ़ेड इन होती हैं — `s1` की चौड़ाई-से-ऊँचाई 4.62 : 2.6 = 16 : 9 है (कंसोल में सत्यापित की जा सकती है)।

फिर `s2.aspect_ratio = 1.0` सीधे असाइन करने पर सेटर `stretch_to_fit_width` चौड़ाई को घटाकर 2.6 कर देता है जबकि **ऊँचाई वही रहती है**, इसलिए हरी स्क्रीन स्क्रीन पर एक वर्ग बन जाती है। यह "स्क्रीन अनुपात के अनुसार लेआउट करने" की मूल निर्माण-इकाई है।

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-screen_rect.mp4" controls width="560"></video>

> नोट: `aspect_ratio` असाइन करना **तत्काल** है (ट्रांज़िशन के लिए `animate.set(aspect_ratio=...)` लिखें); यह केवल चौड़ाई बदलता है और `height` को कभी नहीं छूता।
>
> मॉक-अप आयत **विश्व निर्देशांक** में एक क्षेत्र है; यह न मानें कि यह कैमरा ज़ूमिंग का स्वतः अनुसरण करेगी ([02 पोज़िशनिंग](02-Positioning.md) में एज-स्नैपिंग नोट देखें)।

### FullScreenRectangle

```python
def FullScreenRectangle(**kwargs: Any) -> None
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | `ScreenRectangle` को पास किया जाता है (जैसे `fill_opacity=`, `color=`) |

> **लौटाता है**: एक नया `FullScreenRectangle`। पूरी स्क्रीन को ढकने वाली आयत (इसकी ऊँचाई `config.frame_height` से आती है), जिसका उपयोग सामान्यतः मास्क या मंदित पृष्ठभूमि के रूप में होता है: `FullScreenRectangle(fill_opacity=0.7, color=BLACK)`।

#### उदाहरण: एक पूर्ण-स्क्रीन डिमिंग मास्क

सफ़ेद टेक्स्ट और एक वर्ग वाले दृश्य के ऊपर एक अर्ध-पारदर्शी काला मास्क रखा जाता है, जो सब कुछ मंद कर देता है; `remove` मास्क को हटाकर दृश्य को बहाल कर देता है।

```python
from real_time_manim import Scene, Square, Text, FullScreenRectangle, \
    BLUE, WHITE, BLACK, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FullScreenDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        txt = Text("SCENE", font_size=48, color=WHITE)   # सफ़ेद टेक्स्ट
        sq = Square(color=BLUE, side_length=1.5).shift(DOWN * 1.5)   # नीला वर्ग
        self.add(txt, sq)   # दृश्य में जोड़ें
        win.play(FadeIn(txt), FadeIn(sq), run_time=0.4)   # सामग्री को फ़ेड इन करें
        mask = FullScreenRectangle(fill_opacity=0.7, color=BLACK)   # पूरी स्क्रीन को ढकने वाला डिमिंग मास्क
        self.add(mask)   # दृश्य में जोड़ें
        win.play(FadeIn(mask), run_time=0.5)   # मास्क फ़ेड इन होता है: पूरी स्क्रीन मंद हो जाती है
        win.play(Wait(0.4))   # मास्क का प्रभाव देखने के लिए रुकें
        self.remove(mask)   # मास्क हटाएँ
        win.play(Wait(0.3))   # 0.3s रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: सफ़ेद टेक्स्ट और नीला वर्ग पहले फ़ेड इन होते हैं, फिर `FullScreenRectangle(fill_opacity=0.7, color=BLACK)` फ़ेड इन होता है — यह स्वतः पूरी स्क्रीन को ढक लेता है (कोई आकार गणना आवश्यक नहीं), और सब कुछ 30% चमक तक मंद कर देता है।

प्रभाव देखने के लिए 0.4 सेकंड रुकने के बाद, `self.remove(mask)` मास्क हटाकर मूल दृश्य बहाल कर देता है। "ट्रांज़िशन के लिए मंद करने" का यही मानक तरीका है।

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-fullscreen.mp4" controls width="560"></video>

> नोट: मास्क **फ़्रेम आकार** (`frame_height`/`frame_width`) पर बनाया जाता है, `ScreenRectangle` के विपरीत; `remove` इसे तुरंत हटा देता है, इसलिए इसे फ़ेड आउट करने के लिए इसकी `fill_opacity` को एनिमेट करें।
>
> यदि आप एक के ऊपर एक कई मास्क `add` करते हैं, तो सबसे बाद में जोड़ा गया सबसे ऊपर बनता है।

### ManimBanner

```python
def ManimBanner(dark_theme: bool = True)
def create(run_time: float = 2) -> AnimationGroup
def expand(run_time: float = 1.5, direction: str = "center") -> Succession
def scale(scale_factor: float, **kwargs: Any) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `dark_theme` | `bool` | `True` | `True` डार्क थीम (हल्का टेक्स्ट), `False` लाइट थीम (गहरा टेक्स्ट) |
| `run_time` | `float` | `2` / `1.5` | `create` / `expand` की एनिमेशन अवधि |
| `direction` | `str` | `"center"` | वह दिशा जिसकी ओर `expand` आइकन हटता है। **केवल** `"left"` / `"right"` / `"center"` स्वीकार किए जाते हैं; कोई अन्य मान `ValueError` देता है |
| `scale_factor` | `float` | — | स्केल गुणक |

> **लौटाता है**: `create` एक `AnimationGroup` लौटाता है (लोगो आकृति का घूमते हुए अंदर आना और अक्षर `M` का फ़ेड इन होना; यह `Create` का ओवरराइड है, इसलिए `banner.create()` और `Create(banner)` दोनों काम करते हैं); `expand` एक `Succession` लौटाता है (यह केवल-आइकन वाले लोगो को पूरे "manim" बैनर में फैलाता है, और फैलने के बाद ही `anim` अक्षर-समूह `add` होता है); `scale` एक ओवरराइड किया गया संस्करण है: यह अतिरिक्त रूप से `self.scale_factor` दर्ज करता है और अभी तक माउंट न हुए `anim` अक्षर-समूह को उसी अनुपात में स्केल करता है, जिससे `expand()` चलने पर अक्षरों का अंतर सही बना रहता है — **आपको यही संस्करण इस्तेमाल करना चाहिए, इससे बचकर न जाएँ**। सामान्य एट्रिब्यूट: `M`, `circle`, `square`, `triangle`, `shapes`, `anim` (फैलने के बाद ही प्रकट होता है), `font_color`, `scale_factor`.

#### उदाहरण: create → expand → एक अवैध direction

नीचे 0.8 पर स्केल किया गया डार्क-थीम बैनर: `create` लोगो का प्रवेश चलाता है और `expand` इसे पूरे वर्डमार्क में फैला देता है; फिर एक `try` दिखाता है कि अवैध `direction` `ValueError` उत्पन्न करता है, और अंत में `anim` एट्रिब्यूट प्रिंट किया जाता है ताकि पुष्टि हो कि यह फैलने के बाद ही माउंट होता है।

```python
from real_time_manim import Scene, ManimBanner, \
    DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BannerDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        banner = ManimBanner(dark_theme=True)   # डार्क-थीम बैनर
        banner.scale(0.8)   # ओवरराइड किया गया scale ही इस्तेमाल करें: यह अभी तक माउंट न हुए अक्षर-समूह को उसी अनुपात में स्केल करता है
        banner.to_edge(DOWN, buff=0.8)   # इसे नीचे रखें
        print("font_color =", banner.font_color, "| scale_factor =", banner.scale_factor)   # सामान्य एट्रिब्यूट
        self.add(banner)   # दृश्य में जोड़ें
        win.play(banner.create(run_time=1.2))   # लोगो आकृति घूमते हुए अंदर + अक्षर M फ़ेड इन
        win.play(banner.expand(run_time=1.0, direction="center"))   # पूरे "manim" बैनर में फैलाएँ
        try:
            banner.expand(direction="up")   # अवैध direction ValueError उत्पन्न करता है
        except ValueError as exc:
            print("expand illegal direction ->", str(exc)[:50])
        print("anim attribute =", getattr(banner, "anim", None) is not None)   # anim फैलने के बाद ही माउंट होता है
        win.play(Wait(0.4))   # 0.4s रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: डार्क-थीम `ManimBanner` को पहले `scale(0.8)` किया जाता है (ओवरराइड किया गया संस्करण आवश्यक है, अन्यथा `expand` का अंतर गलत हो जाता है) और नीचे रखा जाता है; `banner.create(run_time=1.2)` प्रवेश चलाता है — लोगो आकृति घूमते हुए अंदर आती है और अक्षर `M` फ़ेड इन होता है; फिर `expand(run_time=1.0, direction="center")` आइकन को हटाकर इसे पूरे "manim" वर्डमार्क में फैला देता है।

अंत में एक `try` अवैध `expand(direction="up")` चलाता है और कंसोल `ValueError` संदेश प्रिंट करता है (केवल `left/right/center` स्वीकार किए जाते हैं); `anim` एट्रिब्यूट `True` प्रिंट करता है — अक्षर-समूह फैलने के बाद ही माउंट होता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-banner.mp4" controls width="560"></video>

> नोट: `create` फिर `expand` आधिकारिक रूप से अनुशंसित क्रम है (`expand` मानता है कि लोगो पहले से स्क्रीन पर है); पहले expand करने पर आइकन के अंदर आने से पहले ही हटता दिखेगा।
>
> `banner.scale(...)` में बैनर का अपना ओवरराइड किया गया संस्करण ही इस्तेमाल होना चाहिए (यह अभी तक माउंट न हुए `anim` समूह को उसी अनुपात में स्केल करता है); सीधे `Mobject.scale(banner, ...)` कॉल करने से फैलाव के दौरान अक्षरों का अंतर बिगड़ जाएगा।

---

इन्हें भी देखें: [विविध API](11b-Misc-APIs.md) | [animate सिंटैक्स](07-animate-Syntax.md)