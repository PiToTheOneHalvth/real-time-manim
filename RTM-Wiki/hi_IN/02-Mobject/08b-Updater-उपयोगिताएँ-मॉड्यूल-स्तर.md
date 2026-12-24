# Updater उपयोगिताएँ (मॉड्यूल स्तर)

`manim.animation.updaters` द्वारा उपलब्ध कराए गए मॉड्यूल-स्तरीय सुविधाजनक फ़ंक्शन: एक पंक्ति में पुनः आरेखण, स्थिर अनुवाद/घूर्णन, और किसी एनिमेशन को updater में बदलना।

## पैरामीटर

### always_redraw

```python
def always_redraw(func: Callable[[], M]) -> M
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `func` | बिना पैरामीटर वाला callable | — | एक फ़ैक्टरी फ़ंक्शन जो नया `Mobject` लौटाता है |

> **रिटर्न**: वह `Mobject` जिस पर updater पहले से जुड़ा हुआ है (अर्थात् `func()` का पहला परिणाम); बस उसे `self.add(...)` कर दें। `ValueTracker` से "वर्तमान मान पर निर्भर एक आकृति" चलाने का मानक तरीक़ा — हर फ़्रेम पर फ़ैक्टरी फिर से चलाई जाती है और उसका परिणाम `become` किया जाता है।

#### उदाहरण: पटरी पर एक बिंदु

एक `ValueTracker` पटरी पर आगे बढ़ता है और `always_redraw` हर फ़्रेम पर वर्तमान मान से एक बिंदु पुनः आरेखित करता है — बिंदु की स्थिति वास्तविक समय में संख्या का अनुसरण करती है।

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysRedrawDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाँधें
        alpha = ValueTracker(0.0)   #मान ट्रैकर
        track = Line(LEFT * 3.0, RIGHT * 3.0, color=GREY)   #पटरी का एक टुकड़ा
        self.add(track)   #दृश्य में जोड़ें
        bead = always_redraw(lambda: Dot(color=RED, radius=0.12).move_to(LEFT * 3.0 + alpha.get_value() * RIGHT))   #हर फ़्रेम पर वर्तमान मान से बिंदु पुनः आरेखित करें
        self.add(bead)   #दृश्य में जोड़ें (लौटाया गया मान updater जुड़ा हुआ वस्तु है)
        win.play(alpha.animate.set_value(6.0), run_time=1.7)   #ट्रैकर चलाएँ: बिंदु पटरी पर स्थिर गति से चलता है
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: ग्रे पटरी `x=-3` से `x=+3` तक चलती है; जब `ValueTracker` 0 से 6 तक एनिमेट होता है, `always_redraw(lambda: Dot(...))` **हर फ़्रेम** पर बिल्कुल नया बिंदु बनाता है — उसकी स्थिति `alpha.get_value()` से गणना की जाती है और पुराने बिंदु पर `become` की जाती है।

परिणाम है एक लाल बिंदु जो पटरी पर स्थिर गति से सरकता है: संख्या बदलती है और आकृति हर बार उसी क्षण गणना करके खींची जाती है। यह "किसी बदलते मान पर निर्भर आकृति" के लिए मानक तरीक़ा है।

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_redraw.mp4" controls width="560"></video>

> नोट: फ़ैक्टरी फ़ंक्शन को **नई वस्तु** लौटानी चाहिए और यह हर फ़्रेम पर चलता है — इसलिए इसमें भारी काम न रखें (जैसे हर बार कोई `Text` बनाना)।
>
> `always_redraw` से मिली वस्तु को सीधे किसी `play` एनिमेशन में भी दिया जा सकता है (जैसे `TransformFromCopy`); अंदर से यह बस `add_updater` + `become` है।

### always / f_always (मॉड्यूल-स्तरीय फ़ंक्शन)

```python
def always(method: Callable, *args, **kwargs) -> Mobject
def f_always(method: Callable[[M], None], *arg_generators, **kwargs) -> M
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `method` | bound method | — | यह किसी `Mobject` इंस्टेंस की विधि होनी चाहिए, अन्यथा assertion विफल हो जाती है |
| `*args` | any | — | स्थिर पैरामीटर, जो जोड़ते समय एक बार मूल्यांकित होते हैं (केवल `always`) |
| `*arg_generators` | बिना पैरामीटर वाले callable | — | आर्ग्युमेंट जेनरेटर जो हर फ़्रेम पर एक बार बुलाए जाते हैं और फिर लक्ष्य विधि को दिए जाते हैं (केवल `f_always`) |

> **रिटर्न**: वह `Mobject` जिसकी यह विधि है। नाम `Mobject.always` प्रॉपर्टी जैसा ही है पर यह **भिन्न चीज़** है; `always` के पैरामीटर जोड़ते समय एक बार मूल्यांकित होते हैं जबकि `f_always` के हर फ़्रेम पर — दोनों में यही एकमात्र अंतर है।

#### उदाहरण: प्रत्येक रेखा के लिए एक अनुसरण करता लेबल

`always(tag.next_to, sq, UP, ...)` पीले लेबल को स्थायी रूप से वर्ग के ऊपर रखता है; `f_always(tag2.next_to, lambda: sq, lambda: DOWN, ...)` आर्ग्युमेंट जेनरेटर का उपयोग करके हरे लेबल को नीचे रखता है।

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysFnDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाँधें
        sq = Square(color=BLUE, side_length=1.2).shift(LEFT * 3.0)   #नीला वर्ग
        self.add(sq)   #दृश्य में जोड़ें
        tag = Text("always", font_size=24, color=YELLOW)   #ऊपर वाला लेबल
        always(tag.next_to, sq, UP, buff=0.3)   #always: पैरामीटर जोड़ते समय एक बार मूल्यांकित होते हैं (रेफ़रेंस काम करता रहता है)
        self.add(tag)   #दृश्य में जोड़ें
        tag2 = Text("f_always", font_size=24, color=GREEN)   #नीचे वाला लेबल
        f_always(tag2.next_to, lambda: sq, lambda: DOWN, buff=0.3)   #f_always: आर्ग्युमेंट जेनरेटर हर फ़्रेम पर पुनः मूल्यांकित होते हैं
        self.add(tag2)   #दृश्य में जोड़ें
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   #दोनों लेबल, एक ऊपर एक नीचे, पूरे समय अनुसरण करते हैं
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: नीले वर्ग के ऊपर का पीला लेबल `always(tag.next_to, sq, UP, buff=0.3)` से जोड़ा गया है — पैरामीटर `sq` एक रेफ़रेंस है, इसलिए जोड़ते समय एक बार मूल्यांकित करना पर्याप्त है (उसकी स्थिति हर बार चलने पर नए सिरे से पढ़ी जाती है)।

नीचे का हरा लेबल `f_always` का उपयोग करता है, जिसमें रेफ़रेंस `lambda: sq` के रूप में और दिशा `lambda: DOWN` के रूप में लिखी गई है, और प्रत्येक को पास करने से पहले हर फ़्रेम पर एक बार बुलाया जाता है।

जिन 0.8 सेकंड में वर्ग दाईं ओर चलता है, दोनों लेबल पूरे रास्ते ऊपर और नीचे अनुसरण करते हैं — रोज़मर्रा के उपयोग में दोनों में से कोई भी चलेगा, पर जब आपको "हर फ़्रेम पर भिन्न रेफ़रेंस / दिशा" चाहिए तो केवल `f_always` ही यह कर सकता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_fn.mp4" controls width="560"></video>

> नोट:
>
> - `always` जो लेता है वह **bound method** होना चाहिए (`tag.next_to`, न कि `Tag.next_to`); गलत तरीक़े से पास करने पर `assert_is_mobject_method` `AssertionError` उठाता है।
> - पैरामीटर जोड़ने के क्षण का मान रखते हैं — बदलते मानों के लिए `f_always` उपयोग करें।
> - यह और `Mobject.always` प्रॉपर्टी (देखें [Updaters](08-Updaters-Mobject-पर-मेथड्स.md)) लगभग समान व्यवहार वाले दो अलग कार्यान्वयन हैं।

### always_shift / always_rotate

```python
def always_shift(mobject: M, direction: Vector3DLike = RIGHT, rate: float = 0.1) -> M
def always_rotate(mobject: M, rate: float = 20 * DEGREES, **kwargs) -> M
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | जिस वस्तु को हिलाया / घुमाया जा रहा है |
| `direction` | vector | `RIGHT` | अनुवाद की दिशा (इसे सामान्यीकृत किया जाता है, इसलिए परिमाण मायने नहीं रखता) |
| `rate` | `float` | `0.1` / `20 * DEGREES` | प्रति सेकंड तय की गई दूरी / प्रति सेकंड घुमाया गया कोण |
| `**kwargs` | `Any` | — | केवल `always_rotate`: `Mobject.rotate` को पास किए जाते हैं (जैसे `about_point=`) |

> **रिटर्न**: वही वस्तु। प्रत्येक एक समय-आधारित updater जोड़ता है — वस्तु **बिना जाने** स्थिर गति से चलती/घूमती है, उसे `play` नहीं किया जाता, और वह दृश्य समय के साथ आगे बढ़ती है; इसे `clear_updaters()` से रोकें। उदाहरण `assert_is_mobject_method` को भी दर्शाता है (एक आर्ग्युमेंट-जाँचने वाला हेल्पर जो पुष्टि करता है कि पास किया गया मान bound `Mobject` विधि है; यह `None` लौटाता है)।

#### उदाहरण: एक साथ चलना और घूमना

एक हरा त्रिभुज `always_shift` (प्रति सेकंड 1 दाईं ओर चलें) और `always_rotate` (प्रति सेकंड 90°) दोनों जोड़ता है, 1.2 सेकंड तक एक साथ चलता और घूमता है, और `clear_updaters()` दोनों को एक साथ रोक देता है।

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysShiftRotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाँधें
        tri = Triangle(color=GREEN).set_fill(GREEN, opacity=1).scale(0.8).shift(DOWN * 1.5 + LEFT * 3.0)   #हरा त्रिभुज
        self.add(tri)   #दृश्य में जोड़ें
        assert_is_mobject_method(tri.shift)   #आर्ग्युमेंट-जाँचने वाला हेल्पर: पुष्टि करें कि यह Mobject पर bound method है (None लौटाता है)
        print("assert_is_mobject_method -> None")
        always_shift(tri, direction=RIGHT, rate=1.0)   #दाईं ओर स्थिर अनुवाद: प्रति सेकंड 1.0 इकाई
        always_rotate(tri, rate=PI / 2)   #स्थिर स्व-घूर्णन: प्रति सेकंड 90°
        win.play(Wait(2.0))   #एक साथ चलना और घूमना
        tri.clear_updaters()   #दोनों updater एक साथ रोकें
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: ठोस हरा त्रिभुज `always_shift(direction=RIGHT, rate=1.0)` और `always_rotate(rate=PI / 2)` जोड़ता है — दो **स्वतंत्र** समय-आधारित updater उसे एक साथ चला रहे हैं, इसलिए 1.2 सेकंड के `Wait` में यह दाईं ओर 1.2 इकाई सरकता है और साथ ही लगभग 108° दक्षिणावर्त घूमता है।

न कोई `play`, न कोई एनिमेशन क्लास — सब कुछ हर फ़्रेम पर रेंडरिंग लूप द्वारा चलाया जाता है; `clear_updaters()` दोनों को रोक देता है। `assert_is_mobject_method(tri.shift)` दर्शाता है कि ये फ़ंक्शन अंदर से कौन-सी आर्ग्युमेंट जाँच उपयोग करते हैं (यह `None` लौटाता है)।

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_shift_rotate.mp4" controls width="560"></video>

> नोट: कई `always_*` कॉल एक साथ जुड़ जाते हैं (प्रत्येक अपना अलग updater है); `always_rotate` डिफ़ॉल्ट रूप से अपने केंद्र के चारों ओर घुमाता है — कहीं और के चारों ओर घुमाने के लिए `about_point=` जोड़ें।
>
> "कुछ देर चले, कुछ देर रुके" के लिए आपको updater स्वयं जोड़ने/हटाने होंगे, या किसी `animate` एनिमेशन पर स्विच करना होगा।

### turn_animation_into_updater / cycle_animation

```python
def turn_animation_into_updater(animation: Animation, cycle: bool = False,
                                delay: float = 0, **kwargs) -> Mobject
def cycle_animation(animation: Animation, **kwargs) -> Mobject
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `animation` | `Animation` | — | जिस एनिमेशन को updater में बदलना है (**यह `play` से नहीं गुज़रता**) |
| `cycle` | `bool` | `False` | क्या अनंत बार लूप करना है (`cycle_animation` `cycle=True` का संक्षिप्त रूप है) |
| `delay` | `float` | `0` | शुरू होने से पहले देरी के सेकंड |

> **रिटर्न**: वह `Mobject` जिसका यह एनिमेशन है। यह `play` से नहीं गुज़रता और दृश्य समय के साथ स्वतः आगे बढ़ता है, समाप्त होने पर अपना updater हटा देता है (`cycle=True` के साथ यह तब तक अनंत चलता रहता है जब तक आप उसे हाथ से `clear_updaters()` न करें)।

#### उदाहरण: एक पूरा चक्कर बनाम अनंत घूर्णन

बाएँ ब्लॉक का `turn_animation_into_updater(Rotate(..., angle=TAU), cycle=False)` एक पूरे चक्कर के बाद स्वयं रुक जाता है; दाएँ ब्लॉक का `cycle_animation(...)` तब तक घूमता रहता है जब तक उसे हाथ से न रोका जाए।

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाँधें
        sq = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + UP * 1.5)   #बाएँ: एक पूरे चक्कर के बाद समाप्त होता है
        self.add(sq)   #दृश्य में जोड़ें
        turn_animation_into_updater(Rotate(sq, angle=TAU), cycle=False, delay=0)   #एनिमेशन को updater में बदलें: यह दृश्य समय के साथ आगे बढ़ता है
        win.play(Wait(1.6))   #इसे स्वयं एक पूरा चक्कर पूरा करते देखें
        sq2 = Square(color=ORANGE, side_length=1.0).shift(RIGHT * 3.5 + UP * 1.5)   #दाएँ: अनंत लूप करता है
        self.add(sq2)   #दृश्य में जोड़ें
        cycle_animation(Rotate(sq2, angle=TAU))   #cycle=True का संक्षिप्त रूप: यह अनंत घूमता रहता है
        win.play(Wait(1.6))   #इसे घूमते रहते देखें
        sq2.clear_updaters()   #इसे रोकें
        win.play(Wait(1.6))   #1.6 सेकंड प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: दोनों वर्गों को "एक एनिमेशन को updater में बदलने" का एक-एक रूप मिलता है।

बाएँ ब्लॉक का `Rotate` एनिमेशन `play` को **नहीं** दिया जाता; इसके बजाय `turn_animation_into_updater(...)` उसे updater में बदल देता है — वह दृश्य समय के साथ स्वयं घूमता है और एक पूरे चक्कर (`TAU`) के बाद स्वतः समाप्त हो जाता है। दायाँ ब्लॉक `cycle_animation(...)` (अर्थात् `cycle=True`) का उपयोग अनंत लूप के लिए करता है, इसलिए उसी 0.9 सेकंड में वह जितना घूम सकता है घूमता है, और अंत में `clear_updaters()` उसे हाथ से रोक देता है।

"पृष्ठभूमि में घूमते/चमकते रहो" जैसे प्रभावों के लिए अच्छा है, जिन्हें आप `play` पर कब्ज़ा नहीं कराना चाहते।

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-anim_updater.mp4" controls width="560"></video>

> नोट: एनिमेशन ऑब्जेक्ट पास कर देने के बाद, **उसे स्वयं `play` न करें** (वरना वह दो बार चलेगा); `cycle=True` वाला एनिमेशन हाथ से रोकना ही होगा।
>
> `delay=` कई एनिमेशन updater के शुरू होने को क्रमबद्ध रूप से अलग करता है।

---

इन्हें भी देखें: [Updaters](08-Updaters-Mobject-पर-मेथड्स.md) | [Updater Animations](09-अपडेटर-एनिमेशन-क्लासेस-Scene.play-द्वारा-सीधे-चलाए-जाने-वाले.md) | [ValueTracker](10-ValueTracker-एनिमेट-किए-जा-सकने-वाली-संख्याएँ.md)
