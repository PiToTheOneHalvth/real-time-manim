# `.animate` सिंटैक्स

"किसी ऑब्जेक्ट पर आप जो भी मेथड कॉल करते हैं" को ट्रांज़िशन एनिमेशन में बदलना लाइव प्रीव्यू में सबसे आम पैटर्न है।

## पैरामीटर

### `.animate` (प्रॉपर्टी)

```python
def animate(**play_kwargs) -> _AnimationBuilder
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `**play_kwargs` | `Any` | — | `.animate(...)` के ठीक बाद दिए गए कीवर्ड **`Scene.play` के पैरामीटर नहीं हैं**; एनिमेशन ऑब्जेक्ट बनने के बाद उन्हें उस पर `setattr` किया जाता है (`run_time=`, `rate_func=`, `lag_ratio=`…); उन्हें **`.animate` के ठीक बाद, मेथड कॉल से पहले** आना चाहिए |

> **रिटर्न**: एक `_AnimationBuilder`, जिसे अंत में `Scene.play` एनिमेशन में बदलता है। `mob.set_fill(RED)` तुरंत बदलता है, `mob.animate.set_fill(RED)` एक ट्रांज़िशन एनिमेशन चलाता है; कई मेथड्स को **एक** एनिमेशन में चेन किया जा सकता है।

**तीन सामान्य गलतियाँ**

1. एक ही ऑब्जेक्ट एक `play` में केवल एक बार आ सकता है: `m.animate.shift(RIGHT).rotate(PI)` लिखें, न कि इसे दो एनिमेशन में बाँटें।
2. `.animate` **बिंदुओं के बीच रैखिक इंटरपोलेशन** है, पाथ एनिमेशन नहीं; किसी पाथ पर चलने या कोण से लगातार घूमने के लिए `MoveAlongPath` / `Rotate` / `Rotating` का उपयोग करें।
3. किसी `ValueTracker` के लगातार बदलावों का पालन करने के लिए updater का उपयोग करें, `.animate` का नहीं।

#### उदाहरण: शिफ़्ट करना, चेन करना, play पैरामीटर और `set`

एक लाल वर्ग सादा शिफ़्ट करता है, "स्केल + रोटेट" को एक दो-चरणीय एनिमेशन में चेन करता है, और फिर `animate(run_time=..., rate_func=there_and_back)` के माध्यम से play पैरामीटर पास करता है।

एक नारंगी आयत `animate` के साथ `set` प्रदर्शित करता है।

```python
from real_time_manim import Scene, Square, Rectangle, \
    RED, ORANGE, DOWN, LEFT, RIGHT, PI, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimateBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        s = Square(color=RED, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   #लाल वर्ग
        self.add(s)   #दृश्य में जोड़ें
        win.play(s.animate.shift(RIGHT * 1.6), run_time=0.5)   #सबसे सादा ".animate": एक शिफ़्ट
        win.play(s.animate.scale(1.5).rotate(PI / 6), run_time=0.6)   #चेन किया गया: दो चरणों में एक एनिमेशन
        win.play(s.animate(run_time=0.8, rate_func=there_and_back).shift(DOWN), run_time=0.8)   #play पैरामीटर ".animate" के ठीक बाद
        rect = Rectangle(width=2.0, height=1.0, color=ORANGE, fill_opacity=0.6).shift(RIGHT * 3.5)   #नारंगी आयत
        self.add(rect)   #दृश्य में जोड़ें
        win.play(rect.animate.set(width=5.0), run_time=0.5)   #animate के साथ set: लक्ष्य आयामों तक आकार
        win.play(Wait(0.4))   #0.4s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: लाल वर्ग तीन चरण लेता है।

- `animate.shift`: सबसे सादा उपयोग, एक शिफ़्ट।
- `animate.scale(1.5).rotate(PI / 6)`: स्केलिंग और रोटेशन को **साथ में** चेन करता है ताकि एक ही एनिमेशन दोनों को सहज रूप से करे (इसे दो play में बाँटने पर पहले रोटेशन होगा और फिर स्केलिंग — बिल्कुल अलग रूप)।
- `animate(run_time=0.8, rate_func=there_and_back).shift(DOWN)`: play पैरामीटर `.animate` के ठीक बाद, इसलिए वर्ग नीचे जाता है और वापस आता है।

दाईं ओर का नारंगी आयत `rect.animate.set(width=5.0)` प्रदर्शित करता है: एक ट्रांज़िशन एनिमेशन जो **लक्ष्य आयामों** तक आकार बदलता है (किसी गुणक से नहीं)।

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-animate.mp4" controls width="560"></video>

> नोट:
>
> - `.animate(...)` के कोष्ठक वाले पैरामीटर **केवल** उन्हीं एट्रिब्यूट्स को स्वीकार करते हैं जो एनिमेशन ऑब्जेक्ट पर `setattr` के लिए वैध हैं (`run_time` / `rate_func` / `lag_ratio` / `reverse_rate_function`…); यदि उन्हें मेथड के आर्ग्युमेंट की जगह पर रख दें तो वे मेथड आर्ग्युमेंट बन जाते हैं — `animate.shift(2)` और `animate(run_time=2)` दो पूरी तरह अलग चीज़ें हैं।
> - चेन किए गए मेथड्स क्रम से निष्पादित होते हैं, और `run_time` **पूरी चेन** की कुल अवधि है।
> - `lag_ratio=0.3` का **कोई सबऑब्जेक्ट न रखने वाले** ऑब्जेक्ट पर कोई प्रभाव नहीं पड़ता; RTM अब चुप रहने के बजाय इसे स्पष्ट रूप से बताने के लिए एक `UserWarning` देता है।

### override_animate (मॉड्यूल-स्तरीय डेकोरेटर)

```python
def override_animate(method: types.MethodType) -> Callable[[types.MethodType], types.MethodType]
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `method` | unbound method | — | जिस मेथड को ओवरराइड किया जा रहा है (`Mobject` सबक्लास पर परिभाषित) |

> **रिटर्न**: एक डेकोरेटर। यह किसी कस्टम मेथड के लिए निर्धारित करता है कि "`.animate` के माध्यम से कॉल किए जाने पर कौन-सा एनिमेशन चलना चाहिए": डेकोरेट किया गया मेथड एक `Animation` लौटाता है, और `.animate.method(...)` "सीधे निष्पादित करो, फिर इंटरपोलेट करो" के बजाय उसे चलाता है। **सीमा**: ओवरराइड किया गया मेथड उसी `.animate` में अन्य मेथड्स के साथ चेन नहीं किया जा सकता।

#### उदाहरण: सादा कॉल बनाम `.animate` कॉल

`PulseSquare` एक सादा मेथड `pulse` (सीधे, तुरंत स्केल करता है) परिभाषित करता है और `@override_animate(pulse)` के माध्यम से उसे एक `Transform` एनिमेशन के साथ जोड़ता है।

बायाँ ब्लॉक सीधे कॉल होता है और तुरंत बड़ा होता है; दायाँ ब्लॉक `.animate` के माध्यम से कॉल होता है और सहज रूप से बड़ा होता है।

```python
from real_time_manim import Scene, Square, \
    PURPLE, LEFT, RIGHT, Transform, override_animate
from real_time_manim.vulkan_bind import MLWindow, Wait

class PulseSquare(Square):   #एक कस्टम सबक्लास: सादे मेथड को समर्पित एनिमेशन के साथ जोड़ें
    def pulse(self, scale_factor):   #सादा कॉल: सीधे स्केल करें (तुरंत)
        self.scale(scale_factor)

    @override_animate(pulse)   #"pulse" को बताएँ कि ".animate" कॉल पर कौन-सा एनिमेशन चलाना है
    def _pulse_animation(self, scale_factor, anim_args=None):   #पैरामीटर मूल मेथड से मेल खाते हैं, साथ में anim_args
        if anim_args is None:
            anim_args = {}
        target = self.copy().scale(scale_factor)   #लक्ष्य आकार
        return Transform(self, target, **anim_args)   #एनिमेशन लौटाएँ: सहज रूप से रूपांतरित करें


class OverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        ds = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   #बायाँ: सीधे कॉल किया गया
        ds2 = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(RIGHT * 3.5)   #दायाँ: animate के माध्यम से कॉल किया गया
        self.add(ds, ds2)   #दृश्य में जोड़ें
        ds.pulse(1.4)   #सीधा कॉल → सादे मेथड से गुज़रता है (तुरंत बड़ा होता है)
        win.play(Wait(0.5))   #तुरंत हुआ बदलाव देखें
        win.play(ds2.animate.pulse(1.4), run_time=0.6)   #".animate" कॉल → लौटाए गए एनिमेशन से बदल जाता है (सहज)
        win.play(Wait(0.4))   #0.4s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: `PulseSquare.pulse(1.4)` सामान्य रूप से बस "सीधा `scale`" है — बायाँ ब्लॉक सीधे कॉल होता है और एक ही फ़्रेम में बड़ा हो जाता है।

उसी क्लास पर, `@override_animate(pulse)` से डेकोरेट किया गया मेथड परिभाषित करता है कि "`.animate` कॉल पर क्या चलाना है": दाएँ ब्लॉक का `ds2.animate.pulse(1.4)` उसे ट्रिगर करता है, वह एक `Transform` (स्केल करने के बाद का स्नैपशॉट) लौटाता है, और दायाँ ब्लॉक **सहज रूप से** बड़ा होता है। एक मेथड, दो कॉल शैलियाँ, दो व्यवहार — यही override का उद्देश्य है।

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-override.mp4" controls width="560"></video>

> नोट:
>
> - डेकोरेटर मेथड (अंडरस्कोर से शुरू होने वाला `_xxx_animation`) का सिग्नेचर मूल मेथड के पैरामीटर के साथ `anim_args` (`.animate(...)` के अंदर के play पैरामीटर) होता है; उसका रिटर्न मान एक `Animation` होना चाहिए।
> - ओवरराइड किया गया मेथड उसी `.animate` चेन पर अन्य मेथड्स के साथ मिलाया नहीं जा सकता (यह एरर देता है या override को बायपास कर देता है)।
> - सीधा कॉल हमेशा मूल इम्प्लीमेंटेशन से गुज़रता है; इस डेकोरेटर से उन्हें अलग पहचान कर दोनों व्यवहार बनाए रखें।

### add_animation_override / animation_override_for (क्लास मेथड्स)

```python
def add_animation_override(animation_class: type[Animation],
                           override_func: FunctionOverride) -> None
def animation_override_for(animation_class: type[Animation]) -> FunctionOverride | None
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | जिस एनिमेशन क्लास को बदला जा रहा है, जैसे `FadeIn` |
| `override_func` | callable | — | नया एनिमेशन लौटाने वाला फ़ंक्शन, जो कंस्ट्रक्टर के पैरामीटर लेता है |

> **रिटर्न**: पहले के लिए `None`; दूसरे के लिए रजिस्टर्ड फ़ंक्शन या `None`। प्रोग्रामेटिक रूप से "इस सबक्लास के लिए किसी एनिमेशन क्लास का प्रतिस्थापन इम्प्लीमेंटेशन" रजिस्टर/क्वेरी करें — यह `@override_animate` के नीचे की परत है। यह **केवल वर्तमान क्लास पर लागू होता है** (सबक्लास पर नहीं); एक ही एनिमेशन क्लास को दो बार रजिस्टर करने पर `MultiAnimationOverrideException` उठता है।

#### उदाहरण: FadeIn → FadeOut रजिस्टर करना

`FlashSquare` के लिए "`FadeIn` बन जाए `FadeOut`" रजिस्टर करें: रजिस्ट्री लुकअप प्रिंट करें, और `FadeIn(sq)` चलाने पर वास्तव में फ़ेड-आउट होता है — दिखने वाला वर्ग उसी स्थान पर गायब हो जाता है।

```python
from real_time_manim import Scene, Square, \
    TEAL, FadeIn, FadeOut, Transform
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlashSquare(Square):   #रजिस्ट्री के लिए बस एक कैरियर क्लास
    pass


class AddOverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        FlashSquare.add_animation_override(FadeIn, lambda mobject, **kwargs: FadeOut(mobject))   #रजिस्टर करें: FadeIn बन जाए FadeOut
        print("override_for(FadeIn) =", FlashSquare.animation_override_for(FadeIn))   #लुकअप: रजिस्टर्ड फ़ंक्शन प्राप्त करें
        print("override_for(Transform) =", FlashSquare.animation_override_for(Transform))   #कभी रजिस्टर नहीं हुआ: None
        sq = FlashSquare(color=TEAL, side_length=1.4, fill_opacity=0.7)   #टील वर्ग
        self.add(sq)   #दृश्य में जोड़ें
        win.play(FadeIn(sq), run_time=0.6)   #कोड FadeIn कहता है; रजिस्ट्री FadeOut बदल देती है (दिखने वाली वस्तु उसी स्थान पर फ़ेड आउट होती है)
        win.play(Wait(0.4))   #0.4s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: कुल तीन चरण।

- पहले `FlashSquare` क्लास पर एक नियम रजिस्टर करें — "जब यह क्लास `FadeIn` से मिले, तो ऐसा फ़ंक्शन लगाएँ जो `FadeOut` लौटाए"।
- `animation_override_for(FadeIn)` अभी रजिस्टर किए गए फ़ंक्शन को खोजता है, जबकि `animation_override_for(Transform)` को कुछ नहीं मिलता और `None` लौटाता है।
- फिर **पहले से स्क्रीन पर मौजूद** एक टील वर्ग को `win.play(FadeIn(sq))` से चलाया जाता है — रजिस्ट्री प्रभावी होती है, वास्तव में `FadeOut` चलता है, और वर्ग फ़ेड आउट होकर उसी स्थान पर गायब हो जाता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-add_override.mp4" controls width="560"></video>

> नोट: रजिस्ट्रेशन **क्लास-स्तरीय** है और **सबक्लास पर विरासत में नहीं जाता**; एक ही एनिमेशन क्लास को दो बार रजिस्टर करने पर `MultiAnimationOverrideException` उठता है (बदलने से पहले पुराना हटाएँ)।
>
> यह API `@override_animate` से निचले स्तर की है — यह **एनिमेशन क्लास के आधार पर** प्रतिस्थापित करता है, जबकि `@override_animate` **मेथड के आधार पर** प्रतिस्थापित करता है; रोज़मर्रा के कस्टम एनिमेशन के लिए बाद वाला बेहतर है।

---

इन्हें भी देखें: [कॉपी करना, व्युत्पन्न करना और स्थिति](06-कॉपी-करना-व्युत्पन्न-करना-और-स्थिति.md) | [Updater एनिमेशन](09-अपडेटर-एनिमेशन-क्लासेस-Scene.play-द्वारा-सीधे-चलाए-जाने-वाले.md)
