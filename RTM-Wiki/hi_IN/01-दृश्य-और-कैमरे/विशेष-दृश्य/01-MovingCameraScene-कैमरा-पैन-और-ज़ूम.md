# MovingCameraScene (कैमरा पैन और ज़ूम)

एक ऐसा दृश्य जिसका कैमरा घूम सकता है: व्यू फ़्रेम `self.camera.frame` एक `ScreenRectangle` है, और उसे एनिमेट करने से शॉट पैन और ज़ूम होता है। जब तक `frame` गति करता है, पूरा दृश्य "गतिमान" माना जाता है और फ़्रेम-दर-फ़्रेम फिर से बनाया जाता है।

## पैरामीटर

### class MovingCameraScene

```python
def __init__(self, camera_class: type[Camera] = MovingCamera, **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MovingCamera` | कैमरा क्लास। **आप पास कर सकते हैं**: `MovingCamera` (डिफ़ॉल्ट), `MultiCamera` (इसमें भी एक `frame` होता है, साथ में एक अतिरिक्त ज़ूम कैमरा), कोई भी अन्य `Camera` सबक्लास; **अनुशंसित नहीं**: `Camera` — इसमें `frame` नहीं होता, और पूरा पैन और ज़ूम काम करना बंद कर देता है |
| `**kwargs` | `Any` | — | `Scene.__init__` को आगे भेजा जाता है; **केवल नीचे दिए चार कीवर्ड** ही पास किए जा सकते हैं (`camera_class` पहले से ऊपर की पंक्ति में उसी नाम के पैरामीटर द्वारा लिया गया है), इसके अलावा कुछ भी `TypeError` उठाता है |

> **रिटर्न**: कुछ नहीं (एक इंस्टेंस बनाता है)।

`**kwargs` द्वारा स्वीकार किए जाने वाले चार कीवर्ड:

| कीवर्ड | प्रकार / डिफ़ॉल्ट | स्वीकृत मान | बदलने लायक? |
| --- | --- | --- | --- |
| `random_seed` | `int \| None` / `None` (`config.seed` लेता है) | कोई भी पूर्णांक | इसे बदल सकते हैं; पुनरुत्पादनीयता के लिए एक संख्या हार्ड-कोड करें; फ़्रेम अंतर नीचे के उदाहरण में हैं |
| `always_update_mobjects` | `bool` / `False` | `True`, `False` | **बदलने लायक नहीं**: RTM हर फ़्रेम में updaters चलाता है, और परीक्षण में दोनों मान समान रूप से रेंडर होते हैं |
| `skip_animations` | `bool` / `False` | `True`, `False` | **बदलने लायक नहीं**: RTM manim का skip पाथ नहीं लेता, `animate` सामान्य रूप से चलता है, और परीक्षण में फ़्रेम समान हैं |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` / `None` | सामान्यतः खाली छोड़ें | **बदलने लायक नहीं**: RTM विंडो और रिकॉर्डिंग स्वयं संभालता है; कस्टम renderer आज़माया नहीं गया है, इसलिए उस जोखिम में न पड़ें |

#### उदाहरण: `camera_class` बदलना

व्यू फ़्रेम `self.camera.frame` केवल तब मौजूद होता है जब `camera_class` `MovingCamera` (डिफ़ॉल्ट) हो; सादे `Camera` पर स्विच करें तो `frame` गायब हो जाता है, इसलिए पूरा पैन और ज़ूम काम करना बंद कर देता है।

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CameraClassDemo(MovingCameraScene):
    CAM = MovingCamera   # कैमरा क्लास: इसे "Camera" में बदलें और फिर चलाएँ, व्यू फ़्रेम गायब हो जाता है

    def __init__(self, **kwargs):
        super().__init__(camera_class=self.CAM, **kwargs)   # "camera_class" को Scene.__init__ में पास करें

    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        left = Square(color=BLUE, side_length=2).shift(LEFT * 4)   # फ़्रेम के बाईं ओर नीला वर्ग
        right = Square(color=RED, side_length=2).shift(RIGHT * 4)   # फ़्रेम के दाईं ओर लाल वर्ग
        head = VGroup(
            Text(type(self.camera).__name__, font_size=16, color=YELLOW),   # पंक्ति 1: वर्तमान कैमरा क्लास का नाम
            Text("frame=%s" % hasattr(self.camera, "frame"), font_size=12, color=GREEN),   # पंक्ति 2: क्या व्यू फ़्रेम है
        ).arrange(DOWN, buff=0.08)   # दोनों पंक्तियों को लंबवत रूप से स्टैक करें
        head.move_to(left)   # दोनों पंक्तियों को बाएँ वर्ग के अंदर रखें; कैमरा ज़ूम इन होने पर ये भी बड़ी होती हैं
        self.add(left, right, head)   # तीनों ऑब्जेक्ट दृश्य में जोड़ें
        win.play(FadeIn(left), run_time=0.9)   # बाएँ वर्ग को फ़ेड इन करें
        if hasattr(self.camera, "frame"):   # केवल "MovingCamera" में "frame" होता है; सादा "Camera" इस शाखा में कभी नहीं आता
            win.play(self.camera.frame.animate.set(width=5.5).move_to(left), run_time=1.5)   # फ़्रेम को 4 तक छोटा करें और बाएँ ले जाएँ = ज़ूम इन
            win.play(self.camera.frame.animate.set(width=14.0).move_to(ORIGIN), run_time=1.5)   # फ़्रेम को 14 तक बढ़ाएँ और फिर से केंद्रित करें = वापस ज़ूम आउट
        win.play(Wait(1.6))   # 1.6s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले एक RTM विंडो खोलता है और वर्तमान दृश्य को उससे बाइंड करता है, फिर फ़्रेम के प्रत्येक ओर एक वर्ग रखता है और बाएँ वर्ग के अंदर दो पंक्तियाँ टेक्स्ट रखता है — "कौन-सा कैमरा उपयोग में है" और "क्या इस कैमरे में व्यू फ़्रेम है"।

प्लेबैक के दौरान यह बाएँ वर्ग को फ़ेड इन करता है, फिर जाँचता है कि `self.camera` में `frame` है या नहीं: अगर है, तो फ़्रेम को 4 तक छोटा करके बाएँ वर्ग पर ले जाता है (ज़ूम इन), फिर उसे 14 तक बढ़ाकर फिर से केंद्रित करता है (वापस ज़ूम आउट); अगर नहीं, तो यह कुछ नहीं करता और केवल 0.5s प्रतीक्षा करता है। इसलिए `CAM` को `Camera` में बदलें, फिर चलाएँ, और पैन और ज़ूम कभी नहीं होता, जबकि दोनों पंक्तियाँ `frame=True` से `frame=False` हो जाती हैं।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_class.mp4" controls width="560"></video>

> **नोट**: `MLWindow(w, h)` ठीक उतने ही आकार में रेंडर करता है जितना माँगा गया हो; वैध पर अपरीक्षित संयोजन एक पंक्ति का संकेत प्रिंट करता है, सीमा से बाहर के आकार पर `OutputFormatError` उठता है।
>
> दोनों लेबल वर्ग के **अंदर** (विश्व निर्देशांक) बैठे हैं, इसलिए कैमरा ज़ूम इन होने पर वे उसके साथ बड़े होते हैं — यही इस बात का प्रमाण है कि "कैमरा वाकई गति कर रहा है"।
>
> साथ ही, `Camera` में बदलने के बाद `self.camera.frame` मौजूद नहीं होता, और उदाहरण `hasattr` शाखा पर वापस चला जाता है — अगर आपका अपना कोड सीधे `self.camera.frame` लिखता है, तो यह `AttributeError` उठाता है।

#### उदाहरण: `**kwargs` बदलना

`**kwargs` जैसा है वैसा ही `Scene.__init__` को सौंपा जाता है। `random_seed` रैंडम अनुक्रम बदलता है, जो सीधे दिखता है; परीक्षण में `always_update_mobjects` / `skip_animations` RTM के फ़्रेम नहीं बदलते (इस अनुभाग के आरंभ में `**kwargs` तालिका देखें)।

```python
import random
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class RandomSeedDemo(MovingCameraScene):
    SEED = 1   # रैंडम सीड: इसे 7 में बदलें और फिर चलाएँ, वर्गों की पंक्ति का रंग क्रम बदल जाता है

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   # "random_seed" को Scene.__init__ में आगे भेजें

    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        tag = Text("random_seed=%d" % self.SEED, font_size=40, color=YELLOW).to_edge(UP)   # स्क्रीन के शीर्ष पर वर्तमान सीड दिखाएँ
        order = [0, 1, 2, 3, 4]   # 0~4 की इंडेक्स सूची तैयार करें
        random.shuffle(order)   # शफ़ल करें; परिणाम कंस्ट्रक्टर पैरामीटर "random_seed" से तय होता है
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   # पाँच रंग
        g = VGroup(*[Square(color=colors[i], side_length=1.1) for i in order])   #create squares in shuffled order
        g.arrange(RIGHT, buff=0.3).next_to(tag, DOWN, buff=1.0)   #lay out left to right; colour order = shuffled order
        order_txt = Text("shuffle order = %s" % " ".join(str(i) for i in order),
                         font_size=24, color=WHITE).next_to(g, DOWN, buff=0.7)   #print the order too, so it is easy to compare
        self.add(tag, g, order_txt)   #add the label, the row of squares and the order note
        print("random_seed=%d shuffled order =" % self.SEED, order)   # तुलना के लिए क्रम को कंसोल पर प्रिंट करें
        win.play(FadeIn(g), run_time=1.0)   # पूरी पंक्ति को फ़ेड इन करें
        win.play(Wait(1.6))   # 1.6s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह `random_seed` से तय रैंडम अनुक्रम के साथ `[0, 1, 2, 3, 4]` को शफ़ल करता है, फिर शफ़ल क्रम में बाएँ से दाएँ व्यवस्थित पाँच रंगीन वर्गों को फ़ेड इन करता है, जबकि वर्तमान सीड स्क्रीन के शीर्ष पर दिखता है और शफ़ल परिणाम कंसोल पर भी प्रिंट होता है।

दृश्य में रैंडमनेस का कोई अन्य स्रोत नहीं है, इसलिए पंक्ति का रंग क्रम पूरी तरह से एकमात्र संख्या `random_seed` से तय होता है।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-random_seed.mp4" controls width="560"></video>

> **नोट**: `random_seed` केवल रैंडम संख्याओं को प्रभावित करता है, एनिमेशन को नहीं; अगर हर रन बिल्कुल समान चाहिए तो `SEED` हार्ड-कोड करें, और कोई दूसरा पूर्णांक दूसरी व्यवस्था देता है। साथ ही, `Square` डिफ़ॉल्ट रूप से केवल स्ट्रोक वाला होता है, उसमें फ़िल नहीं होता; ठोस बनाने के लिए स्वयं `.set_fill(color, 0.6)` जोड़ें।

एक ही दृश्य में केवल यह एक संख्या बदलने पर दोनों वीडियो पिक्सेल-दर-पिक्सेल अलग होते हैं — जबकि केवल अन्य पैरामीटर (जैसे `always_update_mobjects`, `skip_animations`) बदलने पर RTM दो बाइट-समान फ़्रेम आउटपुट करता है:

| `**kwargs` | RTM मापन |
| --- | --- |
| `random_seed` | फ़्रेम सीड के साथ बदलते हैं (ऊपर की तालिका) |
| `always_update_mobjects` | कोई अंतर नहीं: RTM हर फ़्रेम में updaters चलाता है, manim के "स्थिर Wait सब कुछ फ़्रीज़ कर देता है" के विपरीत |
| `skip_animations` | कोई अंतर नहीं: RTM manim का skip पाथ नहीं लेता, `animate` सामान्य रूप से चलता है |

### self.camera.frame (व्यू फ़्रेम)

**यह क्या करता है**: कैमरा का व्यू-फ़्रेम mobject (`ScreenRectangle`)। इस पर `save_state()` / `animate.set(width=...)` / `Restore(...)` कॉल करने से शॉट पैन और ज़ूम होता है; यह `MovingCamera` द्वारा प्रदान किया जाता है और इसका अपना कोई कंस्ट्रक्टर पैरामीटर नहीं है।

नीचे वे प्रॉपर्टीज़ हैं जिन्हें आप सीधे पढ़ और लिख सकते हैं (उन्हें `.animate` से बदलने पर कैमरा गति उत्पन्न होती है):

| पैरामीटर | प्रकार | डिफ़ॉल्ट | स्वीकृत मान | बदलने लायक? |
| --- | --- | --- | --- | --- |
| `width` | `float` | `14.222` | कोई भी धनात्मक संख्या, सामान्यतः `2` ~ `14` | इसे बदल सकते हैं (ज़ूमिंग ठीक यही है); इसे इतना छोटा न करें कि एक भी ऑब्जेक्ट फ़िट न हो, वरना पूरी स्क्रीन काली हो जाएगी |
| `height` | `float` | `8.0` | कोई भी धनात्मक संख्या | **सीधे सेट करने लायक नहीं**: `width` / `height` 16:9 पर लॉक हैं, एक बदलें और दूसरा अपने आप बदल जाता है (`width=4` → `height=2.25`) |
| स्थिति (`move_to()` / `shift()`) | `Point3DLike` | `[0, 0, 0]` (फ़्रेम केंद्र) | कोई भी निर्देशांक | इसे बदल सकते हैं (पैनिंग ठीक यही है); ध्यान दें कि `center()` एक मेथड है और इसे असाइन नहीं किया जा सकता |

**रिटर्न**: प्रॉपर्टी स्वयं एक `ScreenRectangle` है; आप इसकी स्थिति और आकार पढ़ और लिख सकते हैं (डिफ़ॉल्ट `height=8.0`, `width=14.222`)।

#### उदाहरण: `self.camera.frame`

`set(width=...)` केवल ज़ूम बदलता है और `move_to(...)` केवल केंद्र बदलता है — दोनों काम स्पष्ट रूप से अलग हैं; `save_state()` + `Restore(...)` कैमरे को प्रारंभिक पूर्ण व्यू पर वापस लाता है।

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameDemo(MovingCameraScene):
    WIDTH = 4.0   # व्यू-फ़्रेम चौड़ाई: नज़दीकी स्टेप के लिए इसे 2.0 करें, पूर्ण व्यू के लिए 14.0

    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        a = Square(color=BLUE, side_length=0.9).shift(LEFT * 0.55)   # बायाँ लक्ष्य
        b = Square(color=RED, side_length=0.9).shift(RIGHT * 0.55)   # दायाँ लक्ष्य
        t = Text("width=%.1f" % self.WIDTH, font_size=32, color=WHITE)   # वर्तमान व्यू-फ़्रेम चौड़ाई दिखाएँ

        def pin(m):   # लेबल को व्यू फ़्रेम के निचले भाग पर रखें और इसे फ़्रेम चौड़ाई के साथ स्केल करें, ताकि स्क्रीन पर इसका आकार कभी न बदले
            m.width = self.camera.frame.width * 0.28
            m.move_to(self.camera.frame.get_bottom() + UP * (
                m.height * 0.5 + self.camera.frame.height * 0.08))

        t.add_updater(pin)   # चौड़ाई लेबल को व्यू फ़्रेम के निचले भाग पर पिन करें
        self.add(a, b, t)   # तीनों ऑब्जेक्ट दृश्य में जोड़ें
        print("initial frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # डिफ़ॉल्ट height 8.0, width 14.222
        self.camera.frame.save_state()   # वर्तमान (पूर्ण-व्यू) स्थिति याद रखें ताकि Restore बाद में इसे वापस ला सके
        win.play(self.camera.frame.animate.set(width=self.WIDTH), run_time=1.5)   # केवल width बदलें = केवल ज़ूम, फ़्रेम केंद्र नहीं हिलता
        win.play(self.camera.frame.animate.move_to(a), run_time=1.5)   # केवल केंद्र बदलें = केवल पैन, ज़ूम नहीं बदलता
        print("after frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # चौड़ाई अभी भी ऊपर सेट किया गया मान है, केंद्र a पर चला गया है
        win.play(Restore(self.camera.frame), run_time=1.5)   # save_state से पूर्ण व्यू पर वापस
        win.play(Wait(1.6))   # 1.6s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले प्रत्येक ओर एक वर्ग और नीचे कैमरे का अनुसरण करने वाला चौड़ाई लेबल रखता है, और व्यू फ़्रेम का प्रारंभिक आकार (`height=8.0`, `width=14.222`) प्रिंट करता है, फिर `save_state()` पूर्ण व्यू याद रखता है।

उसके बाद यह क्रम से तीन चरण लेता है — केवल `width` बदलें (फ़्रेम केंद्र नहीं हिलता, केवल ज़ूम), केवल `move_to` बदलें (ज़ूम नहीं बदलता, केवल पैन), और `Restore` से एक ही बार में मूल पूर्ण व्यू पर लौटें, फिर 0.5s प्रतीक्षा करके समाप्त करें। कंसोल ज़ूम से पहले और बाद का आकार प्रिंट करता है, जहाँ आप देख सकते हैं कि चौड़ाई `WIDTH` हो जाती है और ऊँचाई 16:9 पर अपने आप बदल जाती है।

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_frame.mp4" controls width="560"></video>

> **नोट**: व्यू फ़्रेम 16:9 है, इसलिए `set(width=...)` आपके लिए `height` की गणना करता है (`width=4` → `height=2.25`); इसलिए `height` स्वयं **न** बदलें, वरना आस्पेक्ट अनुपात टूट जाएगा।
>
> बहुत अधिक ज़ूम इन भी न करें — जब `width` इतना छोटा हो कि एक भी ऑब्जेक्ट फ़िट न हो, तो पूरी स्क्रीन काली हो जाती है; उदाहरण दोनों वर्गों को `±1.5` पर इसलिए रखता है ताकि `width=2.0` पर भी फ़्रेम में कुछ हो।
>
> चौड़ाई लेबल व्यू फ़्रेम के निचले भाग पर पिन होता है और फ़्रेम चौड़ाई के साथ स्केल होता है, इसलिए आप जैसे भी ज़ूम करें, यह स्क्रीन पर हमेशा एक जैसा आकार का दिखता है।

तीनों व्यू-फ़्रेम चौड़ाइयाँ तीन स्पष्ट रूप से अलग फ़्रेम रेंडर करती हैं; प्रत्येक क्लिप में `move_to(a)` केवल केंद्र को हिलाता है और `Restore` ज़ूम और केंद्र दोनों को रीसेट करता है।

---

इन्हें भी देखें: [MovingCamera](../कैमरे/02-MovingCamera-चलायमान-कैमरा.md), [ZoomedScene](03-ZoomedScene-पिक्चर-इन-पिक्चर-ज़ूम-दृश्य.md), [दृश्य मूल बातें](../दृश्य/01-दृश्य-की-मूल-बातें.md)
