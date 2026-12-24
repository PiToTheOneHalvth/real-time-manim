# play और wait: play / wait परिवार

एनिमेशन चलाने का मूल। RTM में आप हमेशा प्लेबैक `win.play(...)` के रूप में लिखते हैं, और प्रतीक्षा (wait) को `win.play(Wait(...))` के रूप में लिखना सबसे अच्छा है। manim के रूप `self.wait` / `self.pause` / `self.wait_until` भी काम करते हैं, लेकिन पहले आपको `self.play` को `win.play` से जोड़ना होगा।

## पैरामीटर

### `Scene.play` (RTM रूप: `win.play(...)`)

```python
def play(self, *args: Animation | Mobject | _AnimationBuilder, subcaption: str | None = None, subcaption_duration: float | None = None, subcaption_offset: float = 0, **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*args` | `Animation \| Mobject \| _AnimationBuilder` | — | चलाने के लिए एनिमेशन; कई की अनुमति है (**समानांतर में चलाए जाते हैं**, कुल अवधि सबसे बड़ा `run_time` होती है); `.animate...` बिल्डर स्वतः हल हो जाते हैं |
| `subcaption` | `str \| None` | `None` | सबकैप्शन टेक्स्ट: इस play का सबकैप्शन "play प्रारंभ घड़ी + `subcaption_offset`" से रिकॉर्ड किया जाता है; रिकॉर्डिंग समाप्त होने पर आउटपुट mp4 के बगल में इसी नाम की एक `.srt` फ़ाइल स्वतः लिखी जाती है (देखें [सबकैप्शन और ध्वनि](04-अनुभाग-उपकैप्शन-और-ध्वनि.md)) |
| `subcaption_duration` | `float \| None` | `None` | सबकैप्शन कितनी देर दिखे (सेकंड); छोड़ने पर = इस play की वास्तविक अवधि |
| `subcaption_offset` | `float` | `0` | प्रारंभ ऑफ़सेट (सेकंड): सबकैप्शन घड़ी = play प्रारंभ समय + यह ऑफ़सेट |
| `**kwargs` | `Any` | — | केवल दो पहचाने जाते हैं: `run_time=seconds` (इस play में प्रत्येक एनिमेशन की अवधि बदलता है), `rate_func=function` (रेट कर्व बदलता है); अन्य कीवर्ड चुपचाप निगले जाने के बजाय चेतावनी प्रिंट करते हैं |

> **लौटाता है**: कुछ नहीं। RTM में विंडो मेथड `win.play(...)` है; अगर आपका scene मेथड आंतरिक रूप से `self.play` कॉल करता है (जैसे `move_camera`, `Write` का आंतरिक प्लेबैक), तो पहले `self.play = win.play` लिखकर इसे जोड़ें।

#### उदाहरण: `win.play` समानांतरता / run_time / rate_func / `.animate`

एक `play` में दो एनिमेशन रखना समानांतर है; `rate_func=linear` स्थिर गति है, और छोड़ने पर डिफ़ॉल्ट स्मूद है (दोनों सिरों पर धीमा, बीच में तेज़)।

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlayDemo(Scene):
    RUN_TIME = 0.6   #एनिमेशन अवधि: आधी गति वाला संस्करण देखने के लिए इसे 1.2 करें

    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim scene को "win" नामक RTM विंडो से बाँधें
        a = Circle(color=RED).shift(LEFT * 2.5)   #बाईं ओर का वृत्त
        b = Square(color=GREEN).shift(RIGHT * 2.5)   #दाईं ओर का वर्ग
        self.add(a, b)   #दोनों ऑब्जेक्ट स्क्रीन पर रखें
        win.play(FadeIn(a), FadeIn(b), run_time=self.RUN_TIME)   #एक play में कई एनिमेशन = समानांतर में चलाए जाते हैं
        win.play(a.animate.shift(RIGHT * 1.2), run_time=self.RUN_TIME, rate_func=linear)   #".animate" बिल्डर + linear रेट
        win.play(a.animate.shift(LEFT * 1.2), run_time=self.RUN_TIME)   #डिफ़ॉल्ट स्मूद रेट: दोनों सिरों पर धीमा, बीच में तेज़
        win.play(Write(Text("win.play", font_size=42, color=YELLOW).to_edge(DOWN)), run_time=self.RUN_TIME)   #Write लेखन एनिमेशन
        win.play(Wait(0.4))   #0.4 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले वृत्त और वर्ग को एक साथ `FadeIn` करता है (एक `play` में दो एनिमेशन = समानांतर, कुल अवधि `RUN_TIME`); फिर `.animate` का उपयोग करके वृत्त को स्थिर गति से दाईं ओर और डिफ़ॉल्ट स्मूद रेट से वापस ले जाता है — समान विस्थापन, भिन्न रेट कर्व; अंत में `Write` एक पंक्ति टेक्स्ट लिखता है और समाप्त होने के लिए 0.4 सेकंड प्रतीक्षा करता है।

`RUN_TIME` बढ़ाएँ और चारों एनिमेशन खंड एक साथ धीमे हो जाते हैं।

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-play.mp4" controls width="560"></video>

> नोट: `run_time` / `rate_func` इस play के सामान्य पैरामीटर हैं और **प्रत्येक** एनिमेशन की अपनी सेटिंग को बदल देते हैं; दो एनिमेशन को अलग-अलग अवधि देने के लिए उन्हें दो `win.play` कॉल में बाँटें। उपलब्ध `rate_func` कर्व के लिए देखें [रेट फ़ंक्शन](../../08-उपयोगिताएँ/02-रेट-फ़ंक्शन.md)।

### प्रतीक्षा: `Wait` / `Scene.wait` / `Scene.pause` / `Scene.wait_until`

```python
# RTM का Wait (real_time_manim.vulkan_bind से आयातित), manim के Wait के समान पैरामीटर
class Wait(Animation):
    def __init__(self, run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs):
        ...

# manim प्रतीक्षा रूप (आंतरिक रूप से सभी एक प्लेबैक बन जाते हैं, इसलिए पहले self.play = win.play जोड़ें)
def wait(self, duration: float = DEFAULT_WAIT_TIME, stop_condition: Callable[[], bool] | None = None, frozen_frame: bool | None = None) -> None:
    ...
def pause(self, duration: float = DEFAULT_WAIT_TIME) -> None:
    ...
def wait_until(self, stop_condition: Callable[[], bool], max_time: float = 60) -> None:
    ...
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | प्रतीक्षा अवधि (सेकंड); > 0 होना चाहिए, 0 या ऋणात्मक लिखने पर manim की तरह सीधे `ValueError` उठता है (देखें `validate_run_time`)। `win.play(Wait(0.5))` (RTM का `Wait`) को प्राथमिकता दें; `self.wait(0.5)` समतुल्य है |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | प्रत्येक फ़्रेम पर मूल्यांकन: प्रत्येक फ़्रेम खींचे जाने के बाद कंडीशन फ़ंक्शन एक बार कॉल होता है, और यदि सत्य हो तो प्रतीक्षा जल्दी समाप्त हो जाती है (manim के समान जाँच समय)। नोट: यह केवल फ़ॉरवर्ड प्लेबैक (`play` / `wait`) के दौरान प्रभावी होता है; रैंडम-एक्सेस फ़्रेम निष्कर्षण (`FrameServer`) अभी भी पूरी अवधि रेंडर करता है। जब कंडीशन फ़ंक्शन त्रुटि उठाता है, तो पूरा play क्रैश होने के बजाय प्रतीक्षा शालीनता से समाप्त हो जाती है। यह `frozen_frame=True` के साथ परस्पर अनन्य है; दोनों देने पर `ValueError` उठता है (manim के समान त्रुटि) |
| `frozen_frame` | `bool \| None` | `None` | नियंत्रित करता है कि प्रतीक्षा के दौरान चित्र "स्थिर" रहे या "स्टेप" हो: `True` = पूरी प्रतीक्षा में कोई updater नहीं चलाया जाता और चित्र स्थिर रहता है (`self.pause` ठीक यही है); `False` = scene में updater अभी भी फ़्रेम-दर-फ़्रेम चलाए जाते हैं; `None` (डिफ़ॉल्ट) स्वतः तय करता है — जब कोई updater, scene-स्तरीय अपडेट फ़ंक्शन या `stop_condition` न हो तो स्थिर, अन्यथा स्टेप। manim के समान नियम |
| `max_time` | `float` | `60` | केवल `wait_until`: प्रतीक्षा अवधि की ऊपरी सीमा; यदि `stop_condition` जल्दी सत्य हो जाता है, तो यह इससे कम पर रुक जाता है |

#### उदाहरण: प्रतीक्षा के चार तरीके

`win.play(Wait(...))`, `self.wait` और `self.pause` समान रूप से व्यवहार करते हैं (स्थिर चित्र, सही अवधि)। `self.wait_until` की कंडीशन प्रत्येक फ़्रेम पर मूल्यांकित होती है और सत्य होते ही जल्दी समाप्त हो जाती है — `lambda: True` पहले फ़्रेम के बाद सत्य है, इसलिए प्रतीक्षा केवल एक अतिरिक्त फ़्रेम रेंडर करती है।

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    FLAVOR = "play_wait"   #प्रतीक्षा रूप: चार प्रकार, नीचे उपवर्ग देखें

    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim scene को "win" नामक RTM विंडो से बाँधें
        self.play = win.play   #self.wait / self.pause / self.wait_until आंतरिक रूप से self.play कॉल करते हैं, इसलिए पहले इसे जोड़ें
        tag = Text(self.FLAVOR, font_size=40, color=YELLOW).to_edge(UP)   #स्क्रीन के शीर्ष पर वर्तमान रूप दिखाएँ
        sq = Square(color=BLUE).shift(DOWN)   #एक स्थिर वर्ग, ताकि स्पष्ट हो कि प्रतीक्षा के दौरान चित्र वास्तव में नहीं हिलता
        self.add(tag, sq)   #लेबल और वर्ग को scene में जोड़ें
        win.play(FadeIn(sq), run_time=0.3)   #पहले 0.3 सेकंड के लिए फ़ेड इन
        if self.FLAVOR == "play_wait":
            win.play(Wait(0.5))   #RTM रूप: win.play(Wait(seconds))
        elif self.FLAVOR == "self_wait":
            self.wait(0.5)   #manim रूप: self.play के माध्यम से अग्रेषित, 0.5 सेकंड प्रतीक्षा
        elif self.FLAVOR == "self_pause":
            self.pause(0.3)   #चित्र को स्थिर करने वाला pause, 0.3 सेकंड प्रतीक्षा
        else:
            self.wait_until(lambda: True, max_time=0.3)   #सशर्त प्रतीक्षा; पहले फ़्रेम के बाद कंडीशन सत्य है, इसलिए प्रतीक्षा तुरंत समाप्त हो जाती है
        win.close()   #RTM विंडो बंद करें






```

यह कोड क्या करता है: स्क्रीन के शीर्ष पर दिखता है कि कौन-सा प्रतीक्षा रूप उपयोग में है, वर्ग 0.3 सेकंड के लिए फ़ेड इन होता है, फिर `FLAVOR` द्वारा चार प्रतीक्षाओं में से एक चुनी जाती है, जिसके दौरान चित्र पूरी तरह स्थिर रहता है।

चार वीडियो खंड क्रम में हैं:

- `win.play(Wait(0.5))` (48 फ़्रेम = 18 फ़्रेम फ़ेड-इन + 30 फ़्रेम प्रतीक्षा)
- `self.wait(0.5)` (48 फ़्रेम)
- `self.pause(0.3)` (36 फ़्रेम)
- `self.wait_until(lambda: True, max_time=0.3)` (19 फ़्रेम = 18 फ़्रेम फ़ेड-इन + 1 फ़्रेम प्रतीक्षा)

अंतिम खंड की कंडीशन प्रत्येक फ़्रेम पर मूल्यांकित होती है और पहले फ़्रेम के बाद सत्य है, इसलिए `max_time` का बड़ा हिस्सा शेष रहते हुए ही प्रतीक्षा समाप्त हो जाती है — यही "किसी कंडीशन तक प्रतीक्षा करें" का उपयोग है।

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-wait.mp4" controls width="560"></video>

> नोट: तीन सावधानियाँ।
>
> - ① `self.wait` / `self.pause` / `self.wait_until` सभी आंतरिक रूप से `self.play` कॉल करते हैं; `self.play = win.play` भूल जाएँ तो वे manim का अपना रेंडर पथ लेते हैं, और चित्र RTM विंडो में नहीं दिखेगा।
> - ② प्रतीक्षा परिवार में केवल `win.play(Wait(...))` RTM का `Wait` उपयोग करता है; `self.wait` और साथी manim का `Wait` उपयोग करते हैं, जो एक खाली `Mobject` लेकर चलता है और प्रत्येक प्रतीक्षा पर `scene.mobjects` में एक खाली ऑब्जेक्ट डालता है (चित्र पर कोई प्रभाव नहीं, लेकिन `len(self.mobjects)` बढ़ जाता है)।
> - ③ `stop_condition` केवल फ़ॉरवर्ड प्लेबैक के दौरान फ़्रेम-दर-फ़्रेम मूल्यांकित होता है: रैंडम-एक्सेस फ़्रेम निष्कर्षण (`FrameServer` / `render_at`) अभी भी पूरी अवधि रेंडर करता है, इसलिए इसे रैंडम-एक्सेस-सुरक्षित इवेंट सिंक्रोनाइज़ेशन के रूप में उपयोग न करें।

### `Scene.add_updater` / `Scene.remove_updater`

```python
def add_updater(self, func: Callable[[float], None]) -> None:
def remove_updater(self, func: Callable[[float], None]) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `func` | `Callable[[float], None]` | — | एक scene-स्तरीय अपडेट फ़ंक्शन जो प्रत्येक फ़्रेम पर फ़्रेम अंतराल `dt` के साथ कॉल होता है; यह सभी mobject-स्तरीय updater चलने के बाद चलता है (manim के समान क्रम)। `remove_updater` इसे सूची से हटा देता है, और यह तुरंत बाद चलना बंद कर देता है |

mobject-स्तरीय updater (`mobject.add_updater`) भी प्रत्येक फ़्रेम पर चलाए जाते हैं, देखें [Updaters](../../02-Mobject/08-Updaters-Mobject-पर-मेथड्स.md); दोनों रूप मिलाए जा सकते हैं।

#### उदाहरण: scene-स्तरीय बनाम mobject-स्तरीय updater

उसी `wait` में, नीला वर्ग (mobject-स्तरीय updater) और लाल वर्ग (scene-स्तरीय updater) अपने लेबल के साथ मिलकर ऊपर चलते हैं; updater हटाने के बाद, दूसरे `wait` में दोनों वर्ग और दोनों लेबल रुक जाते हैं।

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim scene को "win" नामक RTM विंडो से बाँधें
        self.play = win.play   #एक scene मेथड आंतरिक रूप से self.play कॉल करता है, इसलिए पहले इसे जोड़ें
        mob = Square(color=BLUE).shift(LEFT * 3 + DOWN * 2)   #mobject-स्तरीय updater द्वारा चलाया जाने वाला वर्ग
        via_scene = Square(color=RED).shift(RIGHT * 3 + DOWN * 2)   #scene-स्तरीय updater द्वारा चलाया जाने वाला वर्ग
        lbl1 = Text("mobject.add_updater", font_size=24, color=BLUE).next_to(mob, UP, buff=0.35)   #put both squares on screen
        lbl2 = Text("scene.add_updater", font_size=24, color=RED).next_to(via_scene, UP, buff=0.35)   #label on the left
        self.add(mob, via_scene, lbl1, lbl2)   #label on the right
        mob.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #mobject level: moves up 1.8 units per second by time (frame-rate independent)
        lbl1.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #caption follows the square so it isn't covered

        def scene_updater(dt):   #scene स्तर: RTM इसे प्रत्येक फ़्रेम पर चलाता है
            via_scene.shift(UP * 1.8 * dt)
            lbl2.shift(UP * 1.8 * dt)   #caption moves with the square

        self.add_updater(scene_updater)   #फ़ंक्शन को scene पर पंजीकृत करें
        win.play(Wait(0.5))   #0.5 सेकंड प्रतीक्षा: नीला वर्ग और उसका लेबल ऊपर चलते हैं, लाल वर्ग और उसका लेबल भी
        self.remove_updater(scene_updater)   #remove the scene-level updater (the red square and right caption stop together)
        mob.clear_updaters()   #remove the mobject-level updater, the blue square stops
        lbl1.clear_updaters()   #also remove the left caption's updater so it does not keep drifting after its square stops
        win.play(Wait(0.5))   #wait another 0.5s: neither square nor caption moves
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: यह प्रत्येक ओर एक वर्ग रखता है; बाएँ वाले में mobject-स्तरीय updater है (`shift(UP * 1.8 * dt)`, प्रति सेकंड 1.8 इकाई), और दायाँ वाला वही तर्क `self.add_updater` से scene पर पंजीकृत करता है।

पहली 0.5-सेकंड प्रतीक्षा के दौरान दोनों वर्ग और उनके लेबल समकालिक रूप से 0.9 इकाई ऊपर चलते हैं — गति `dt` से गुणा है, इसलिए फ़्रेम-दर से स्वतंत्र है; दोनों प्रकार के updater RTM द्वारा प्रत्येक फ़्रेम पर चलाए जाते हैं, और scene-स्तरीय वाला mobject-स्तरीय के बाद चलता है (manim के अनुरूप)। scene-स्तरीय updater, वर्ग updater और बाएँ लेबल updater को हटाने के बाद, दूसरी प्रतीक्षा में दोनों वर्ग और दोनों लेबल स्थिर रहते हैं — अपने वर्ग के रुकने के बाद बायाँ लेबल अब आगे नहीं खिसकता।

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-updater.mp4" controls width="560"></video>

> नोट: mobject-स्तरीय updater का फ़ंक्शन सिग्नेचर आपकी इच्छा पर है: `func()`, `func(m)`, `func(m, dt)` सभी काम करते हैं (पैरामीटर की संख्या से निर्धारित); `VGroup` में निहित बच्चे भी एक-एक करके चलाए जाते हैं।
>
> scene-स्तरीय updater हमेशा एक `dt` पैरामीटर लेता है, और updater के अंदर अन्य ऑब्जेक्ट बदलना भी ठीक काम करता है।

### `Scene.validate_run_time`

```python
@classmethod
def validate_run_time(cls, run_time: float, method: Callable[[Any], Any], parameter_name: str = "run_time") -> float:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `run_time` | `float` | — | सत्यापित करने की अवधि (सेकंड); धनात्मक होनी चाहिए, अन्यथा `ValueError` उठता है |
| `method` | `Callable` | — | त्रुटि संदेश में दिखाया जाने वाला मेथड (जैसे `self.play`) |
| `parameter_name` | `str` | `"run_time"` | त्रुटि संदेश में दिखाया जाने वाला पैरामीटर नाम |

सत्यापित `float` लौटाता है (एक फ़्रेम से कम पर चेतावनी दी जाती है और एक फ़्रेम पर सीमित किया जाता है)।

`win.play` अब **आपके लिए इसे कॉल करता है**: `run_time` को 0 या ऋणात्मक लिखने पर सीधे `ValueError` उठता है (manim की मित्रवत त्रुटि), एक फ़्रेम से कम पर चेतावनी दी जाती है और एक फ़्रेम पर सीमित किया जाता है; `wait` / `wait_until` भी `play` से गुज़रते हैं और इसी तरह सुरक्षित हैं। आप इसे मैन्युअल रूप से भी कॉल कर सकते हैं जब आप अपनी एनिमेशन क्लास लिख रहे हों जिसे अवधि सत्यापित करनी हो; कोई वीडियो नहीं।

---

इन्हें भी देखें: [Scene मूल बातें](01-दृश्य-की-मूल-बातें.md) · [सबकैप्शन और ध्वनि](04-अनुभाग-उपकैप्शन-और-ध्वनि.md) · [play और wait पैरामीटर](../../03-एनिमेशन/सामान्य/02-Scene.play-wait-pause-wait_until-के-पैरामीटर.md) · [Updaters](../../02-Mobject/08-Updaters-Mobject-पर-मेथड्स.md) · [रिकॉर्डिंग विधियाँ](../../00-शुरुआत/03-रिकॉर्डिंग-के-तरीके.md)
