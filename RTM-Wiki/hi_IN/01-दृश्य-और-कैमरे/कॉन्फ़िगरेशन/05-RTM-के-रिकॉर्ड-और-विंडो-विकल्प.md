# RTM के रिकॉर्ड और विंडो विकल्प

RTM में कोई `manim` कमांड लाइन नहीं है और यह manim का `config` नहीं पढ़ता: **रिकॉर्डिंग** `real_time_manim.record` के दो फ़ंक्शन से होती है (`fast_record_scene` ऑफ़लाइन पूरी गति पर / `record_scene` लाइव और दृश्यमान), और **विंडो, फ़्रेम और फ़्रेम दर** `MLWindow(w, h, fps=...)` तय करता है: डिफ़ॉल्ट 1920×1080@60, कोई भी सम पक्ष 320–7680 px (क्षेत्रफल ≤ 33.2 Mpx) और कोई भी पूर्णांक 1–240 fps स्वीकार किया जाता है। यह पेज RTM के अपने मुख्य पैरामीटर कवर करता है, प्रत्येक के लिए एक क्लिप के साथ।

## पैरामीटर

### `fast_record_scene(...)` (ऑफ़लाइन तेज़ रिकॉर्डिंग)

```python
def fast_record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                      hidden=True, count_only=False, segment=None, overwrite=True,
                      cleanup=True, verbose=True, jobs=None, encoder=None,
                      crf=None, preset=None, bitrate=None, threads=None,
                      vaapi_device=None, device=None) -> dict:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `scene` | `Scene` क्लास / इंस्टेंस / बिना-आर्ग्युमेंट कॉलेबल | —(required) | चलाने के लिए दृश्य। **भर सकते हैं**: एक दृश्य क्लास (सबसे सामान्य), एक दृश्य इंस्टेंस, कोई भी ऐसा फ़ंक्शन जो कोई आर्ग्युमेंट न ले (उदाहरण देखें) |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | आउटपुट `.mp4` का **फ़ाइल पाथ** (कोई डायरेक्टरी टेम्पलेट नहीं); सबडायरेक्टरियाँ स्वचालित रूप से बनती हैं; जब एक दृश्य कई विंडो खोलता है, तो बाद की विंडो में `_partN` जोड़ा जाता है |
| `fps` | `int \| None` | `None` → 60 | आउटपुट फ़्रेम दर, कोई भी पूर्णांक 1–240। यह एनकोडर के `-framerate` और play के फ़्रेम ग्रिड दोनों को तय करता है; परीक्षित सीमा से बाहर के मान पर एक पंक्ति का संकेत प्रिंट होता है, और गैर-पूर्णांक / <1 / >240 पर `OutputFormatError` उठता है (उदाहरण देखें) |
| `hidden` | `bool` | `True` | **भर सकते हैं** `True` (विंडो कभी नहीं खुलती, पूरी गति पर ऑफ़लाइन) / `False` (रेंडर करते समय विंडो खोलें) |
| `count_only` | `bool` | `False` | प्रोब मोड: केवल फ़्रेम गिनें, कोई कैप्चर नहीं, कोई GPU रेंडरिंग नहीं, कोई फ़ाइल नहीं लिखी जाती |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` फ़्रेम रेंज के अनुसार **BMP निर्देशिका** एक्सपोर्ट करता है (`out_path` एक निर्देशिका बन जाता है), एकल MP4 के बजाय |
| `overwrite` | `bool` | `True` | जब `False` हो, तो पहले से मौजूद लक्ष्य फ़ाइल `FileExistsError` उठाती है |
| `cleanup` | `bool` | `True` | रिकॉर्डिंग के बाद इस रन का अस्थायी आउटपुट हटाएँ; साझा `media/Tex` / `media/texts` कैश बने रहते हैं। `False` इस रन का अस्थायी आउटपुट भी रखता है |
| `verbose` | `bool` | `True` | प्रत्येक विंडो के लिए प्रगति पंक्ति प्रिंट करनी है या नहीं |
| `jobs` | `int \| "auto" \| None` | `None` (`RTM_JOBS` डिफ़ॉल्ट बदल सकता है) | समानांतर worker प्रोसेस की संख्या, नीचे "समानांतर रिकॉर्ड" देखें |
| `encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device` | — | "एनकोडर पैरामीटर" देखें | एनकोडर और क्वालिटी/बिटरेट; डिफ़ॉल्ट x264 `-crf 18 -preset fast` |

**रिटर्न**: `dict` — `{"out_path": ..., "windows": [...], "files": [...], "with_audio": [...]}`; `files` वह आउटपुट है जो वास्तव में डिस्क पर मौजूद है (`count_only` होने पर खाली)।

**समानांतर रिकॉर्डिंग** (`jobs=N`) दृश्य को कई प्रोसेस में बाँटती है। हर वर्कर को अभी भी mobject फिर से बनाने पड़ते हैं (manim दृश्य पिकल नहीं किए जा सकते), लेकिन महँगा शुद्ध डेटा एक बार ही तैयार किया जा सकता है: इसे `@classmethod prepare()` में रखें और `prepared()` से पढ़ें। पैरेंट प्रोसेस एक बार गणना करता है और हर वर्कर सीधे पिकल लोड करता है।

हर कॉल में `jobs=` देने से बचने के लिए एनवायरनमेंट वेरिएबल सेट करें: `export RTM_JOBS=auto` (या `RTM_JOBS=4`). उसके बाद उस शेल में हर `fast_record_scene` इसी का पालन करेगा। स्पष्ट आर्ग्युमेंट प्राथमिकता रखता है, और वेरिएबल सेट होने पर भी `jobs=1` सिंगल प्रोसेस को बाध्य करता है; गलत मान अनदेखा किया जाता है, रेंडर विफल नहीं होता।

सिंगल-प्रोसेस रिकॉर्डिंग एक Python कोर और एनकोडर (16-कोर मशीन पर लगभग 3 कोर) ही उपयोग करती है, इसलिए **कई कोर इस्तेमाल करने का एकमात्र स्विच समानांतर रिकॉर्डिंग है**। 1080-फ़्रेम दृश्य पर मापा गया: सिंगल प्रोसेस 14.0 s / 3.4 कोर, `RTM_JOBS=auto` 8.9 s / 8.5 कोर।

**लेकिन छोटी क्लिप पर `jobs` न चालू करें (मापा गया)**: हर वर्कर को फिर से import करना और दृश्य बनाना पड़ता है (लगभग 2–4 s), और `jobs="auto"` अंत में "विभाजित न करें" तय होने पर भी जाँच की लागत दे चुका होता है (एक बार `FrameServer` बनाना, कुछ फ़्रेम चलाकर समय मापना)। इसलिए 4 s / 240 फ़्रेम की क्लिप उलटे और धीमी हो जाती है:

| कॉन्फ़िगरेशन | vector | heavy | static |
| --- | --- | --- | --- |
| `jobs=None` (डिफ़ॉल्ट) | 13 ms/फ़्रेम | 18 ms/फ़्रेम | 9 ms/फ़्रेम |
| `jobs="auto"` | 14 | 20 | 12 |
| `jobs=4` | 16 | 19 | 15 |

20 s की क्लिप पर ही पलड़ा पलटता है: heavy सिंगल-प्रोसेस 20.9 s → `jobs=4` 17.2 s (1.21×)। अनुभव: **< 8 s पर `jobs=None`; 8 s से ऊपर `auto`; लंबी क्लिप, या जब एक ही दृश्य बार-बार रेंडर करना हो, तो निश्चित `jobs=4`।**

**एनकोडिंग पैरामीटर गति पर लगभग कोई असर नहीं डालते**: `crf` 18 (डिफ़ॉल्ट) और 23 में समय का अंतर शोर के भीतर है (4 s क्लिप: text 3.24 vs 3.07 s, heavy 4.25 vs 4.41 s), `preset` डिफ़ॉल्ट `fast` है। ManimCE से गति की तुलना करते समय `RTM_CRF=23` इस्तेमाल करके CE के निश्चित 23 से मिलाएँ, RTM के 18 की तुलना CE के 23 से न करें।

**ManimCE से गति की तुलना**: `scripts/bench/compare.py` से करें (हर case में RTM→CE बारी-बारी चलाएँ, 3 बार का माध्यिक लें), दो अलग बैच में न चलाएँ — एक ही लैपटॉप पर आगे-पीछे ±15% का उतार-चढ़ाव आ सकता है। CE का `max_inflight_encoders` (एनवायरनमेंट वेरिएबल `CE_INFLIGHT`) यहाँ कोई लीवर नहीं है: 1→4 पर मापा गया कोई बदलाव नहीं (vector 29→30, heavy 105→107, छवि 133→145 ms/फ़्रेम), क्योंकि CE CPU रैस्टराइज़ेशन पर अटकता है, एनकोडिंग पर नहीं। 1080p60, 4 s क्लिप, RTM `crf=23` पर मापा गया: vector 13 vs 29 (2.2×), heavy 18 vs 105 (5.8×), text 13 vs 25 (1.9×), static 9 vs 19 (2.1×), छवि 10 vs 133 (13×), छवि+मास्क 9 vs 236 (26×)।

> `jobs=N` जो **फ़्रेम** रेंडर करता है वे सिंगल प्रोसेस (`jobs=None`) से फ़्रेम-दर-फ़्रेम मेल खाते हैं (240 और 1080 फ़्रेम, updater वाले दृश्यों सहित सत्यापित), लेकिन दोनों `.mp4` फ़ाइलें बाइट-दर-बाइट समान नहीं होतीं: हर वर्कर अपना हिस्सा अलग एनकोड करता है, फिर टुकड़े `-c copy` से जोड़े जाते हैं, हर हिस्सा IDR से शुरू होता है, और x264 इन फ़्रेमों का पुनर्निर्माण थोड़ा अलग करता है। "रेंडरर एक जैसा है या नहीं" जाँचने के लिए लॉसलेस एनकोड (`crf=0`, जहाँ पुनर्निर्माण इनपुट ही है) से फ़्रेम की तुलना करें; कमांड `tests/README.md` में हैं। जिन दृश्यों में हर एनिमेशन के `finish()` साइड इफ़ेक्ट पर निर्भरता है, वहाँ अभी भी `jobs=None` रखें।

```python
from real_time_manim import Scene, prepared, shared_prepare

class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}      # केवल numpy/dict/list आदि

    def construct(self):
        data = prepared()                      # रिकॉर्डिंग प्रवाह के बाहर None लौटाता है
        world = shared_prepare("world-v3", build_world)   # यह भी केवल एक बार गणना
```

`prepared()` तब `None` लौटाता है जब दृश्य सीधे चलाया जाता है (कोई रिकॉर्डर नहीं), इसलिए अगर इसे अलग से भी चलाना हो तो अपना फ़ॉलबैक रखें। `shared_prepare(key, builder, version=...)` एक छोटा क्रॉस-प्रोसेस कैश है, उन जगहों के लिए जहाँ classmethod में बदलना सुविधाजनक नहीं; builder के इनपुट बदलें तो `version` बढ़ाएँ।

#### उदाहरण: `scene` (क्लास / इंस्टेंस / बिना-आर्ग्युमेंट कॉलेबल)

वही दृश्य तीन अलग-अलग पासिंग शैलियों से तीन बार रिकॉर्ड किया गया: क्लास पास करें (RTM स्वयं इंस्टेंस बनाता है और `setup()`+`construct()` चलाता है), इंस्टेंस पास करें, ऐसा फ़ंक्शन पास करें जो कोई आर्ग्युमेंट न ले।

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class SceneFormDemo(Scene):
    TAG = "scene = class"   # पास करने की शैली: क्लास / इंस्टेंस / बिना-आर्ग्युमेंट कॉलेबल

    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        label = Text(self.TAG, font_size=40, color=YELLOW).to_edge(UP)   # स्क्रीन पर वर्तमान पासिंग शैली दिखाएँ
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # नीला वर्ग
        self.add(label)   # लेबल को दृश्य में डालें
        win.play(Create(sq), run_time=0.8)   # वर्ग बनाएँ
        win.play(sq.animate.scale(1.2), run_time=0.6)   # वर्ग को बड़ा करें
        win.play(Wait(0.5))   # 0.5s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें


class SceneFormInstance(SceneFormDemo):
    TAG = "scene = instance"   # वही दृश्य, इंस्टेंस रूप में बदला गया


class SceneFormCallable(SceneFormDemo):
    TAG = "scene = callable"   # वही दृश्य, बिना-आर्ग्युमेंट कॉलेबल रूप में बदला गया


def run_callable():
    SceneFormCallable().construct()   # बिना-आर्ग्युमेंट कॉलेबल रूप: ऐसा फ़ंक्शन जो कोई आर्ग्युमेंट न ले, दृश्य को पूरा चलाता है


if __name__ == "__main__" and ("scene_forms" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(SceneFormDemo, out_path="scene_class.mp4", verbose=True)   # क्लास: सबसे सामान्य रूप
    fast_record_scene(SceneFormInstance(), out_path="scene_instance.mp4", verbose=True)   # इंस्टेंस: इसे स्वयं बनाएँ और पास करें
    fast_record_scene(run_callable, out_path="scene_callable.mp4", verbose=True)   # बिना-आर्ग्युमेंट कॉलेबल: पूरा प्रवाह आप लिखते हैं
```

यह कोड क्या करता है: तीनों सबक्लास केवल लेबल को `scene = class` / `scene = instance` / `scene = callable` में बदलते हैं, और दृश्य की सामग्री बिल्कुल वही रहती है; फिर तीन `fast_record_scene` कॉल इसे **क्लास, इंस्टेंस, बिना-आर्ग्युमेंट कॉलेबल** तीनों रूपों में रिकॉर्ड करते हैं, और बनी तीन क्लिप वीडियो के तीन पैनल से मेल खाती हैं।

जब आप क्लास पास करते हैं तो RTM आपके लिए इंस्टेंस बनाता है और `setup()`+`construct()` चलाता है; जब आप इंस्टेंस पास करते हैं तो वह आपका दिया इंस्टेंस चलाता है; जब आप फ़ंक्शन पास करते हैं तो वह बस उसे कॉल करता है, और वह क्या चलाएगा यह पूरी तरह फ़ंक्शन पर निर्भर है (उदाहरण में यह `SceneFormCallable().construct()` है)।

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-scene_forms.mp4" controls width="560"></video>

> नोट: जब आप बिना-आर्ग्युमेंट कॉलेबल पास करते हैं तो RTM आपके लिए `setup()` **नहीं** कॉल करता — अगर आपका दृश्य `setup()` पर निर्भर है (उदाहरण के लिए `MovingCameraScene` का फ़्रेमिंग बॉक्स `setup()` में बनता है), तो या तो क्लास/इंस्टेंस पास करें या फ़ंक्शन में स्वयं उसे कॉल करें। रोज़मर्रा के उपयोग के लिए बस क्लास पास करें।

#### उदाहरण: `out_path` (आउटपुट पाथ)

`out_path` सीधे "फ़ाइल कहाँ जाती है" है: फ़ाइल पाथ सीधे दें, मौजूद न होने वाली सबडायरेक्टरियाँ स्वचालित रूप से बन जाती हैं, और यह `media_dir` डायरेक्टरी-टेम्पलेट सेट से नहीं गुज़रता।

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class OutPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        label = Text("out_path = clips/demo.mp4", font_size=38,
                     color=YELLOW).to_edge(UP)   # स्क्रीन पर आउटपुट पाथ दिखाएँ
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # नीला वर्ग
        self.add(label)   # लेबल को दृश्य में डालें
        win.play(Create(sq), run_time=0.8)   # वर्ग बनाएँ
        win.play(sq.animate.scale(1.2), run_time=0.6)   # वर्ग को बड़ा करें
        win.play(Wait(0.5))   # 0.5s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें


if __name__ == "__main__" and ("out_path" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(OutPathDemo, out_path="clips/demo.mp4", verbose=True)   # out_path सीधे फ़ाइल पाथ देता है, सबडायरेक्टरियाँ स्वचालित रूप से बनती हैं
```

यह कोड क्या करता है: दृश्य की सामग्री पिछले उदाहरण जैसी ही है, बस कॉल में `out_path="clips/demo.mp4"` है — आउटपुट सीधे `clips/` सबडायरेक्टरी के अंदर `demo.mp4` में जाता है, और `clips/` मौजूद न हो तो स्वचालित रूप से बन जाती है।

पेज में एम्बेड किया गया वीडियो यही फ़ाइल है (अंत में नामकरण परंपरा के अनुसार `../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4` के रूप में प्रकाशित)।

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4" controls width="560"></video>

> नोट:
>
> - जब `out_path` नहीं दिया जाता तो यह डिफ़ॉल्ट रूप से `~/Downloads/output.mp4` में लिखता है, और डेस्कटॉप की Downloads निर्देशिका गलती से भर जाना आसान है — हर बार स्पष्ट रूप से पाथ देना बेहतर है।
> - मल्टी-विंडो दृश्य में दूसरी विंडो `xxx_part2.mp4` लिखती है; इसे आपके द्वारा दिए गए फ़ाइल नाम से टकराने न दें।

#### उदाहरण: `fps` (फ़्रेम दर कॉन्फ़िगर योग्य)

वही दृश्य `fps=30` और `fps=60` का अलग-अलग अनुरोध करके एक-एक क्लिप रिकॉर्ड करता है: **दोनों क्लिप अनुरोध के अनुसार बनती हैं** — 30 fps पर 57 फ़्रेम, 60 fps पर 114 फ़्रेम, दोनों की अवधि 1.90 s है। फ़्रेम ग्रिड (`ce_frame_count`) भी उसी फ़्रेम दर पर बनता है, इसलिए `scene.time` की प्रगति और एनिमेशन की लय फ़्रेम दर के साथ चलती है; यह 60 fps की क्लिप को तेज़/धीमा करना नहीं है।

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class FpsDemo(Scene):
    FPS = 30   # अनुरोधित फ़्रेम दर: 30 का मतलब सचमुच 30 fps (फ़्रेम संख्या 60 fps की आधी)

    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        label = Text("fps = %d" % self.FPS, font_size=40, color=YELLOW).to_edge(UP)   # स्क्रीन पर अनुरोधित फ़्रेम दर दिखाएँ
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # नीला वर्ग
        self.add(label)   # लेबल को दृश्य में डालें
        win.play(Create(sq), run_time=0.8)   # वर्ग बनाएँ
        win.play(sq.animate.scale(1.2), run_time=0.6)   # वर्ग को बड़ा करें
        win.play(Wait(0.5))   # 0.5s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें


class FpsDemo60(FpsDemo):
    FPS = 60   # वही दृश्य, 60 fps का अनुरोध करता है


if __name__ == "__main__" and ("fps" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(FpsDemo, out_path="fps_30.mp4", fps=30, verbose=True)   # fps=30: 30 fps पर आउटपुट (फ़्रेम ग्रिड भी 30 हो जाता है)
    fast_record_scene(FpsDemo60, out_path="fps_60.mp4", fps=60, verbose=True)   # fps=60: वही दृश्य, 114 फ़्रेम
```

यह कोड क्या करता है: दोनों क्लिप में केवल कॉल के `fps=30` / `fps=60` का अंतर है (दृश्य बस संख्या को लेबल पर लिखता है)। पूरा अंतर टाइमलाइन में है: 30 fps वाली 1.90 s क्लिप में केवल 57 फ़्रेम हैं, 60 fps वाली में 114; स्क्रीन पर गति की रफ़्तार एक जैसी है।

30 fps (1920×1080, 57 फ़्रेम):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-30.mp4" controls width="560"></video>

60 fps (1920×1080, 114 फ़्रेम):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-60.mp4" controls width="560"></video>

> नोट: परीक्षित सूची से बाहर का पूर्णांक (जैसे 75) फिर भी रेंडर होता है, बस एक पंक्ति `[rtm] 75 fps is outside the tested rates ...` प्रिंट होती है; गैर-पूर्णांक, <1, >240 पर `OutputFormatError` उठता है, चुपचाप 60 नहीं बनाया जाता।

#### उदाहरण: `count_only` / `segment` / `overwrite` / `cleanup` / `verbose` (कोई क्लिप नहीं)

ये पाँच पैरामीटर "रिकॉर्ड करना है या नहीं, कहाँ रिकॉर्ड करना है, ओवरराइट करना है या नहीं, अस्थायी निर्देशिका रखनी है या नहीं, बोलना है या नहीं" बदलते हैं; चित्र की सामग्री बिल्कुल वही रहती है (वीडियो बनता ही नहीं), इसलिए केवल कोड और मापा गया आउटपुट दिया गया है, कोई वीडियो नहीं। नीचे दिया गया प्रोब डेमो स्क्रिप्ट में है; इसे दोहराने के लिए `python 05-RTM-Record-and-Window-Options.py probes` चलाएँ:

```python
if __name__ == "__main__" and "probes" in sys.argv[1:]:
    result = fast_record_scene(FpsDemo, out_path="probe_count.mp4", count_only=True, verbose=True)   # count_only: केवल फ़्रेम गिनें, कोई कैप्चर और कोई फ़ाइल नहीं
    print("count_only return value: ", result)   # out_path सामान्य रूप से लौटाया जाता है, लेकिन फ़ाइल डिस्क पर नहीं है
    fast_record_scene(FpsDemo, out_path="probe_bmp", segment=(0, 30), verbose=True)   # segment: फ़्रेम रेंज के अनुसार BMP निर्देशिका एक्सपोर्ट करें, MP4 नहीं
    fast_record_scene(FpsDemo, out_path="probe_clean.mp4", cleanup=False, verbose=True)   # cleanup=False: इस रन का अस्थायी आउटपुट रखें
    try:
        fast_record_scene(FpsDemo, out_path="probe_clean.mp4", overwrite=False, verbose=True)   # overwrite=False: लक्ष्य पहले से मौजूद हो तो त्रुटि
    except FileExistsError as exc:
        print("overwrite=False error: ", exc)   # FileExistsError: लक्ष्य पहले से मौजूद है
    fast_record_scene(FpsDemo, out_path="probe_quiet.mp4", verbose=False)   # verbose=False: प्रगति पंक्तियाँ प्रिंट न करें
```

मापा गया आउटपुट (क्रम में):

| पैरामीटर | मापा गया व्यवहार |
| --- | --- |
| `count_only=True` | `[FastRecord] Count: 114 frames` प्रिंट करता है, कोई फ़ाइल नहीं लिखता; रिटर्न मान का `files` खाली सूची है |
| `segment=(0, 30)` | `[FastRecord] BMP mode (0, 30)` और `[FastRecord] BMP: 30 frames in ...` प्रिंट करता है; निर्देशिका में `frame_000000.bmp` ~ `frame_000029.bmp` होते हैं |
| `cleanup=False` | इस रन का अस्थायी आउटपुट उसी स्थान पर रहता है (डिफ़ॉल्ट रूप से केवल वही हटाया जाता है; साझा कैश हमेशा बने रहते हैं) |
| `overwrite=False` | जब लक्ष्य पहले से मौजूद हो तो यह `FileExistsError: target already exists: ... (pass overwrite=True to replace it)` उठाता है |
| `verbose=False` | `[record] window #1 -> ...` / `[FastRecord] ...` जैसी प्रगति पंक्तियाँ प्रिंट नहीं करता |

> नोट:
>
> - `segment` एक **BMP अनुक्रम** एक्सपोर्ट करता है (असंपीड़ित, बहुत डिस्क स्थान लेता है); इसका उपयोग फ़्रेम-दर-फ़्रेम टूलचेन से जोड़ने के लिए करें; अगर आप केवल यह जानना चाहते हैं कि "इस एनिमेशन में कितने फ़्रेम हैं", तो `count_only=True` उपयोग करें, जो सबसे तेज़ है।
> - `overwrite=False` की सुरक्षा केवल यह देखती है कि फ़ाइल मौजूद है या नहीं, सामग्री की तुलना नहीं करती — यह बैच स्क्रिप्ट में ओवरराइट रोकने के लिए बहुत उपयुक्त है।

### `record_scene(...)` (लाइव दृश्यमान-विंडो रिकॉर्डिंग)

```python
def record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                 overwrite=True, cleanup=True, verbose=True, encoder=None,
                 crf=None, preset=None, bitrate=None, threads=None,
                 vaapi_device=None, device=None) -> dict:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `scene` | `Scene` क्लास / इंस्टेंस / बिना-आर्ग्युमेंट कॉलेबल | —(required) | चलाने के लिए दृश्य, तीनों रूप `fast_record_scene` जैसे ही हैं |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | आउटपुट `.mp4` फ़ाइल पाथ, ऊपर जैसा ही |
| `fps` | `int \| None` | `None` → विंडो की अपनी फ़्रेम दर (डिफ़ॉल्ट 60) | कैप्चर फ़्रेम दर, कोई भी पूर्णांक 1–240; अपरीक्षित फ़्रेम दर पर केवल एक चेतावनी दी जाती है |
| `overwrite` | `bool` | `True` | `fast_record_scene` जैसा ही |
| `cleanup` | `bool` | `True` | `fast_record_scene` जैसा ही |
| `verbose` | `bool` | `True` | `fast_record_scene` जैसा ही |
| `encoder` आदि | — | "एनकोडर पैरामीटर" देखें | `fast_record_scene` जैसा ही (लाइव पाइपलाइन भी सीधे ffmpeg को देती है) |

`fast_record_scene` से एकमात्र अंतर यह है: **विंडो दृश्यमान होनी चाहिए**; एनिमेशन वास्तविक समय में चलता है और देखते हुए एक बैकग्राउंड थ्रेड स्क्रीन पकड़ता है (अंदर से यह `win.start_record(...)` ... `win.stop_record()` है)। यह उन स्थितियों के लिए उपयुक्त है जहाँ आप किसी को दिखाते हुए रेंडर करते हैं; बैच क्लिप उत्पादन के लिए `fast_record_scene` बहुत तेज़ है।

#### उदाहरण: `record_scene`

वही एनिमेशन लाइव रिकॉर्डिंग से गुज़रता है: एक दृश्यमान विंडो खुलती है, यह वॉल क्लॉक से पूरा चलता है, और एक बैकग्राउंड थ्रेड स्क्रीन कैप्चर करके mp4 संयोजित करता है।

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class RecordSceneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        label = Text("record_scene = live window", font_size=38,
                     color=YELLOW).to_edge(UP)   # लाइव रिकॉर्डिंग: विंडो दृश्यमान रहती है
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # नीला वर्ग
        self.add(label)   # लेबल को दृश्य में डालें
        win.play(Create(sq), run_time=0.8)   # वर्ग बनाएँ
        win.play(sq.animate.scale(1.2), run_time=0.6)   # वर्ग को बड़ा करें
        win.play(Wait(0.5))   # 0.5s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें


if __name__ == "__main__" and ("record_scene" in sys.argv[1:] or not sys.argv[1:]):
    record_scene(RecordSceneDemo, out_path="record_scene.mp4", fps=60, verbose=True)   # लाइव दृश्यमान-विंडो रिकॉर्डिंग: विंडो खोलें, वास्तविक समय से चलाएँ
```

यह कोड क्या करता है: दृश्य की सामग्री पहले जैसी ही है (लेबल `record_scene = live window` में बदला गया), लेकिन रिकॉर्डिंग `record_scene` से होती है — आप देखेंगे कि विंडो वास्तव में खुलती है और एनिमेशन अंत तक चलता है, कंसोल `[Record] Recording to ... at 60 fps` प्रिंट करता है, और अंत में `Captured N frames in X.Xs (... fps), encoding ...` रिपोर्ट करता है।

आउटपुट वीडियो का समय वास्तविक प्लेबैक से मेल खाता है।

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-record_scene.mp4" controls width="560"></video>

> नोट: लाइव रिकॉर्डिंग का **फ़्रेम काउंट ऑफ़लाइन रेंडरिंग से संरेखित होने की गारंटी नहीं है** — यह वॉल क्लॉक से चलता है (विंडो स्टार्टअप/फ़िनिश-अप समय सहित), और कैप्चर गति भी मशीन के प्रदर्शन से सीमित है (इस मशीन पर, लगभग 6.5 फ़्रेम/सेकंड कैप्चर मापा गया; क्लिप को वास्तविक अवधि से 60fps में पुनर्व्यवस्थित किया जाता है, इसलिए चित्र थोड़ा असमान है लेकिन लय सही है: 130 फ़्रेम / 2.17s, ऑफ़लाइन 114 फ़्रेम / 1.90s की तुलना में)।
>
> फ़्रेम-स्तरीय पुनरुत्पाद्य आउटपुट के लिए `fast_record_scene` उपयोग करें।

### एनकोडर पैरामीटर (`encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`)

दोनों रिकॉर्डिंग फ़ंक्शन एक ही एनकोडर पैरामीटर समूह स्वीकार करते हैं, और डिफ़ॉल्ट मान ही इस दस्तावेज़ के सभी आँकड़ों और सभी क्लिपों का स्रोत है: **x264 `-crf 18 -preset fast`**। कोई भी पैरामीटर न देने पर ffmpeg कमांड पहले जैसा बाइट-दर-बाइट रहता है।

| पैरामीटर | एनवायरनमेंट वेरिएबल | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | कोई भी ffmpeg H.264 एनकोडर: `h264_vaapi` (Linux इंटीग्रेटेड/डिस्क्रीट GPU), `h264_nvenc` (NVIDIA), `h264_qsv` (Intel QSV), `h264_videotoolbox` (macOS) |
| `crf` | `RTM_VIDEO_CRF` | `18` | क्वालिटी 0–51 (जितना छोटा उतना बेहतर): x264 का CRF, NVENC का CQ, VAAPI का QP, QSV का global_quality। हार्डवेयर एनकोडर देते समय इससे बिटरेट की जगह लें |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | x264 / NVENC की गति श्रेणी (`ultrafast` … `veryslow`); जिन एनकोडर में यह विकल्प नहीं है वे इसे अनदेखा करते हैं |
| `bitrate` | `RTM_VIDEO_BITRATE` | हार्डवेयर डिफ़ॉल्ट `12M` | क्वालिटी के बजाय बिटरेट; `-bufsize` बिटरेट का दुगना लिया जाता है |
| `threads` | — | एनकोडर स्वयं चुनता है | एनकोडिंग थ्रेड सीमित करें; `jobs=N` समानांतर में `(cpu - jobs) / jobs` से अपने आप गणना |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | पहला `/dev/dri/renderD*` | `*_vaapi` का रेंडर नोड; मशीन पर न हो तो `ValueError` उठता है और `libx264` पर लौटने का संकेत मिलता है |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   # Linux हार्डवेयर एनकोडिंग
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")   # NVIDIA लाइव
```

मापा गया (Intel Arc इंटीग्रेटेड GPU, 1080p60, हर फ़्रेम बदलता हुआ चित्र): `h264_vaapi` एक फ़्रेम **5.3 ms** में एनकोड करता है, x264 को समान क्वालिटी के लिए **14.2 ms** चाहिए, CPU समय 6 गुना कम (`crf=20` पर स्रोत PSNR 47 dB)। लेकिन RTM का एक दृश्य आमतौर पर पहले रेंडरिंग से सीमित होता है, इसलिए हार्डवेयर एनकोडिंग मुख्य रूप से CPU बचाती है और `jobs=N` के लिए कोर खाली करती है; डिफ़ॉल्ट अभी भी x264 है, और मौजूदा क्लिप तथा बेंचमार्क डेटा नहीं बदलते।

> VAAPI के लिए सिस्टम पर Intel का iHD ड्राइवर (`intel-media-driver`) होना चाहिए, वरना ffmpeg `Failed to initialise VAAPI connection` देता है। एनकोडर उपलब्ध न होने पर ffmpeg की अपनी त्रुटि (`Unknown encoder ...`) आती है, **चुपचाप x264 पर नहीं लौटा जाता**।

### macOS: VideoToolbox (डिफ़ॉल्ट)

macOS पर ऑफ़लाइन रिकॉर्डिंग **अब डिफ़ॉल्ट रूप से ffmpeg पाइपलाइन से नहीं जाती**: फ़्रेम GPU पर सीधे VideoToolbox (AVAssetWriter) को दिए जाते हैं, न 1080p रीडबैक है, न पाइपलाइन; छिपी रिकॉर्डिंग विंडो present को भी छोड़ देती है (`RTM_NO_PRESENT`, macOS पर डिफ़ॉल्ट रूप से चालू)। M4 पर मापा गया (1080p60, 240 फ़्रेम, 5 बार):

| दृश्य | CE 0.21 | RTM डिफ़ॉल्ट (VT) | बाध्य pipe (`RTM_MAC_VT=0`) |
| --- | ---: | ---: | ---: |
| text | 10 ms/फ़्रेम | **10** | 12 |
| static | 8 | **8** | 8 |

- **`RTM_MAC_VT=0`** x264 पाइपलाइन पर लौटाता है; ऊपर के "एनकोडर पैरामीटर" केवल पाइपलाइन पर लागू होते हैं, VT पर नहीं।
- **`RTM_VT_BITRATE`** (डिफ़ॉल्ट `12000000`) मीडिया इंजन का लक्ष्य बिटरेट सेट करता है।
- जब बिल्ड में `Vulkan_VTStart` न हो (पुरानी dylib) या मशीन में हार्डवेयर एनकोडर न हो, तो **अपने आप** पाइपलाइन पर लौट आता है, त्रुटि नहीं देता।
- रिग्रेशन जाँच: `python scripts/bench/mac_vt_verify.py` (frozen hold 240 फ़्रेम, present/no-present का framemd5 एक जैसा, pipe बाइट-दर-बाइट एक जैसा)।

### रन स्विच (डायग्नोस्टिक्स / स्टेटिक लेयर / कंपाइल संकेत)

ये स्विच फ़ंक्शन सिग्नेचर में नहीं हैं; सीधे एनवायरनमेंट वेरिएबल सेट करें, और खाली न होने पर वे लागू होते हैं:

| एनवायरनमेंट वेरिएबल | डिफ़ॉल्ट | काम |
| --- | --- | --- |
| `RTM_DIAGNOSTICS` | सेट नहीं | खाली नहीं: हर `play` के अंत में एक पंक्ति का आँकड़ा प्रिंट करें (नीचे देखें) |
| `RTM_NO_STATIC_LAYER` | सेट नहीं (स्टेटिक लेयर चालू) | खाली नहीं: स्टेटिक लेयर बंद करें, हर फ़्रेम पूरा दोबारा बनाएँ |
| `RTM_NO_PRESENT` | छिपी रिकॉर्डिंग + macOS पर अपने आप चालू | `1` / `0` से ज़बरदस्ती चालू या बंद (X11, Windows पर डिफ़ॉल्ट रूप से ज़बरदस्ती नहीं) |
| `RTM_WAIT_POPUP` | `1` | `0`: फ़ॉर्मूला कंपाइल के प्रतीक्षा पॉपअप बंद करें |
| `RTM_WAIT_POPUP_DELAY` | `0.35` | पॉपअप दिखने से पहले कितनी देर प्रतीक्षा (सेकंड) |
| `RTM_WAIT_ICON` | अंतर्निहित `wait.ico` | पॉपअप का कस्टम आइकन |
| `RTM_LANG` | सिस्टम के अनुसार | पॉपअप की भाषा: `zh` / `en` / `ja` / `ko` |

#### `RTM_DIAGNOSTICS=1`: हर `play` पर एक पंक्ति

```text
[rtm] play 1: 240f 1.79s | static=on mesh=0v tex_uploads=0 post=off
```

| फ़ील्ड | अर्थ |
| --- | --- |
| `240f` / `1.79s` | इस `play` के फ़्रेम और वॉल-क्लॉक समय |
| `static=on` / `off` | इस हिस्से में स्टेटिक लेयर लागू हुई या नहीं |
| `mesh=0v` | इस हिस्से में सबसे बड़े 3D मेश बैच के वर्टिस |
| `tex_uploads` | इस हिस्से में नई अपलोड हुई टेक्सचर संख्या |
| `post=off` | ब्लूम / टोनमैप (`set_post`) चालू है या नहीं |

"कौन-सा हिस्सा धीमा है" पता करने के लिए यह सबसे सीधा है: रेंडरिंग धीमी लगे तो `static` देखें, टेक्सचर बार-बार बदलें तो `tex_uploads`, और 3D दृश्य में `mesh`।

#### स्टेटिक लेयर (डिफ़ॉल्ट चालू, `RTM_NO_STATIC_LAYER` से बंद)

ऑफ़लाइन छिपी रिकॉर्डिंग (`fast_record_scene`, डिफ़ॉल्ट `hidden=True`) में, जब यह साबित हो जाए कि इस `play` का कोई हिस्सा **नहीं बदलेगा** (कोई updater नहीं, कोई 3D मेश नहीं, कोई कस्टम कैमरा / कैमरा छवि नहीं), तो RTM उसे एक छवि में बेक कर देता है और आगे हर फ़्रेम में केवल चलने वाले mobject दोबारा बनाता है। `RTM_DIAGNOSTICS` में `static=on` बताता है कि यह काम कर रहा है।

**बेक हमेशा "पहले चलने वाली जड़ से पहले" वाला हिस्सा होता है**: स्टेटिक लेयर पृष्ठभूमि के रूप में एक बार बनाई जाती है, इसलिए चलने वाले ऑब्जेक्ट के बाद वाले स्टेटिक ऑब्जेक्ट (जैसे एनिमेशन के ऊपर रखा शीर्षक बोर्ड) बेक में नहीं आते और मूल क्रम में बाद में बनते हैं — यह ManimCE के `static_mobjects` प्रत्यय नियम से मेल खाता है। `static=off` केवल इस कारण भी हो सकता है कि ऐसा कोई स्टेटिक उपसर्ग नहीं था।

इस मशीन पर static बेंचमार्क (1200 वर्ग + 8 लेबल + एक घूमता वर्ग, 240 फ़्रेम): **15 ms/फ़्रेम**, `RTM_NO_STATIC_LAYER=1` से बंद करने पर **70 ms/फ़्रेम**।

> चालू और बंद **बाइट-दर-बाइट समान नहीं** हैं: लॉसलेस एनकोड (`encoder="ffv1"`) से फ़्रेम-दर-फ़्रेम तुलना करने पर, इस मशीन पर इस दृश्य के लगभग **0.15%** पिक्सेल अलग होते हैं (सबसे बड़ा अंतर लगभग 20 स्तर), और सभी अंतर वहाँ हैं जहाँ "चलने वाले ऑब्जेक्ट का एंटी-एलियास किनारा स्टेटिक ऑब्जेक्ट के एंटी-एलियास किनारे पर पड़ता है" — स्टेटिक लेयर पहले स्टेटिक सामग्री को resolve करके एक छवि बनाती है और फिर संयोजित करती है, और इन दोनों परतों के AA का क्रम दोबारा नहीं बनाया जा सकता। ManimCE का `static_image` भी यही तरीका अपनाता है, इसलिए यह RTM की अकेली विचलन नहीं है। `mp4` का md5 इस छोटे अवशेष के एनकोडर से आगे जाने के कारण पूरा बदल जाएगा, इसे रेंडरिंग अंतर का माप न बनाएँ। किसी मौजूदा फ़ाइल को कड़ाई से दोबारा बनाना हो तो `RTM_NO_STATIC_LAYER=1` से दोबारा रिकॉर्ड करें।

### `MLWindow(w, h, hidden, device)` (विंडो और फ़्रेम)

```python
def __init__(self, w=None, h=None, hidden=None, *, fps=None, device=None):
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `w` | `int \| None` | `None` → 1920 | आउटपुट चौड़ाई (पिक्सेल)। कोई भी सम 320–7680 स्वीकार है; विषम, <320, >7680, क्षेत्रफल >33.2 Mpx पर `OutputFormatError` उठता है |
| `h` | `int \| None` | `None` → 1080 | आउटपुट ऊँचाई, ऊपर जैसा ही; `w*h` से `config.frame_width = frame_height * w / h` तय होता है |
| `fps` | `int \| None` | `None` → 60 | आउटपुट फ़्रेम दर, पूर्णांक 1–240 (कीवर्ड आर्ग्युमेंट) |
| `hidden` | `bool \| None` | `None` → क्लास विशेषता `_hidden_default` का पालन करता है | **भर सकते हैं** `True` (छिपी विंडो के रूप में बनाएँ) / `False` / `None` (डिफ़ॉल्ट का पालन करें)। सामान्यतः सीधे पास नहीं किया जाता: `fast_record_scene(hidden=...)` इसे आपके लिए पहले ही सेट कर चुका होता है |
| `device` | `int \| str \| None` | `None` → अपने आप | कौन-सा GPU, नीचे "GPU चुनना" देखें |

#### GPU चुनना (`device` / `RTM_VULKAN_DEVICE`)

डिफ़ॉल्ट रूप से **डिस्क्रीट GPU को प्राथमिकता** मिलती है: हाइब्रिड GPU मशीन पर अब चुपचाप गिनती में पहला (आमतौर पर इंटीग्रेटेड) GPU नहीं लिया जाता। विंडो इनिशियलाइज़ होते समय वास्तव में उपयोग हुआ GPU प्रिंट करती है:

```text
[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]
```

| लिखने का तरीका | अर्थ |
| --- | --- |
| न दें / `None` / `"auto"` | पहले `discrete`, न हो तो सबसे बड़ी मेमोरी वाला डिवाइस |
| `0`, `1` … | `vkEnumeratePhysicalDevices` का क्रमांक |
| `"discrete"` / `"integrated"` / `"virtual"` / `"cpu"` | उस प्रकार में सबसे बड़ी मेमोरी वाला डिवाइस |
| `"5080"`, `"nvidia"`, `"radeon"` | डिवाइस नाम का **केस-असंवेदी उपस्ट्रिंग** |

`MLWindow`, `fast_record_scene`, `record_scene`, `FrameServer` सभी `device=` स्वीकार करते हैं, और सीधे एनवायरनमेंट वेरिएबल `RTM_VULKAN_DEVICE` भी सेट किया जा सकता है। **मेल न मिलने पर सभी डिवाइस सूचीबद्ध करके त्रुटि दी जाती है**, चुपचाप दूसरा GPU नहीं चुना जाता:

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   # नाम से
MLWindow(1920, 1080, device=0)                          # क्रमांक से
record_scene(MyScene, "live.mp4", device="discrete")    # प्रकार से
```

**आउटपुट विनिर्देश**: डिफ़ॉल्ट `1920×1080@60` (`SUPPORTED_WIDTH/HEIGHT/FPS` केवल डिफ़ॉल्ट मान हैं, ऊपरी सीमा नहीं)। माँगा गया आकार/फ़्रेम दर जैसा है वैसा लागू होता है, और जाँच `real_time_manim/output_format.py` में केंद्रित है: सम पक्ष 320–7680 px, क्षेत्रफल ≤ 33.2 Mpx, पूर्णांक फ़्रेम दर 1–240; परीक्षित सीमा से बाहर के वैध संयोजन पर एक पंक्ति का संकेत प्रिंट होता है, और बेतुके मान पर `OutputFormatError` उठता है जो नियम का नाम लेता है। 16:9 के अलावा `config.frame_width` पिक्सेल अनुपात (`8 * w / h`) का पालन करता है, इसलिए `to_edge`/`to_corner` के स्थान ManimCE से मेल खाते हैं।

विंडो बनने के बाद `win.scene = self` manim दृश्य को उससे बाँधता है, `win.play(...)` प्लेबैक चलाता है, और `win.close()` समापन करता है (जब **रिकॉर्डिंग हेल्पर द्वारा लपेटा जाता है** तो यह साथ में एन्कोडिंग भी समाप्त करता है: `record._AutoRecord` वास्तविक `MLWindow.close()` से पहले `_finish_fast_record()` / `stop_record()` चलाता है, इस पेज का `enable_fast_record` अनुभाग देखें)।

#### उदाहरण: `w` / `h` / `hidden` (गहराई से जुड़े पैरामीटरों का समूह)

दोनों क्लिप एक-एक आकार माँगती हैं (960×540 / 1080×1080), और आउटपुट वही दो आकार होते हैं — विंडो अब आउटपुट का आकार तय नहीं करती, दृश्यता केवल यह प्रभावित करती है कि डेस्कटॉप पर विंडो खुलती है या नहीं। 1:1 वाला हिस्सा नया पक्षानुपात नियम भी दिखाता है: `frame_width` 8 हो जाता है, और केंद्र तथा `to_edge(UP)` की स्थिति ManimCE से मेल खाती है।

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class MLWindowDemo(Scene):
    SIZE = "MLWindow(1920, 1080)  hidden=True"   # विंडो पैरामीटर: आकार + छिपी है या नहीं
    W, H = 960, 540   # विंडो आकार: जितना माँगें उतना ही आउटपुट (सम पक्ष, 320–7680)

    def construct(self):
        win = MLWindow(self.W, self.H)   # एक RTM विंडो बनाएँ: "w" / "h" ठीक ये दो पैरामीटर हैं
        win.scene = self   # "self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        label = Text(self.SIZE, font_size=38, color=YELLOW).to_edge(UP)   # स्क्रीन पर विंडो पैरामीटरों का यह समूह दिखाएँ
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # नीला वर्ग
        self.add(label)   # लेबल को दृश्य में डालें
        win.play(Create(sq), run_time=0.8)   # वर्ग बनाएँ
        win.play(sq.animate.scale(1.2), run_time=0.6)   # वर्ग को बड़ा करें
        win.play(Wait(0.5))   # 0.5s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें


class MLWindowBig(MLWindowDemo):
    SIZE = "MLWindow(1080, 1080)"   # 1:1 पर बदलें: चित्र की चौड़ाई पिक्सेल अनुपात से 8 हो जाती है (frame_width = 8 * w / h)
    W, H = 1080, 1080   # वर्गाकार आउटपुट: to_edge(UP) / केंद्र अभी भी ManimCE से मेल खाते हैं


if __name__ == "__main__" and ("mlwindow" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(MLWindowDemo, out_path="mlwin_small.mp4", hidden=True, verbose=True)   # hidden=True: विंडो कभी नहीं खुलती (स्क्रीन पर न समाने वाले आकार के लिए हमेशा यही)
    fast_record_scene(MLWindowBig, out_path="mlwin_big.mp4", hidden=True, verbose=True)   # 1:1 आउटपुट: केंद्रित तत्वों की स्थिति frame_width तय करता है
```

यह कोड क्या करता है: `MLWindowDemo` `MLWindow(1920, 1080)` माँगता है, `MLWindowBig` `MLWindow(1080, 1080)`; दोनों `hidden=True` हैं (ऑफ़लाइन पूरी गति, कोई पॉपअप नहीं), और लेबल माँगा गया आकार स्क्रीन पर लिखता है।

960×540 (16:9):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-540.mp4" controls width="560"></video>

1080×1080 (1:1, `frame_width` = 8):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-1080.mp4" controls width="560"></video>

> नोट:
>
> - दृश्यमान विंडो (`hidden=False`) का आकार विंडो मैनेजर तय करता है: स्क्रीन पर न समाने वाले आकार को वह बदल देता है, और रिकॉर्डिंग वास्तविक drawable आकार से माँगे गए आकार पर वापस स्केल करती है; सटीक बड़े आकार के लिए `hidden=True` इस्तेमाल करें।
> - `hidden=False` पर विंडो फ़ोकस छीन लेती है और रिकॉर्डिंग के बाद अपने आप बंद हो जाती है।

### `MLWindow.set_post(...)` (ब्लूम / टोनमैप)

```python
def set_post(self, enabled=True, *, bloom=None, threshold=None, knee=None,
             exposure=None, radius=None, tonemap=None)
```

इस विंडो के लिए नेटिव पोस्ट पास चालू करता है। सब कुछ वैकल्पिक है; जिस पैरामीटर को आप छोड़ देते हैं वह अपना वर्तमान मान रखता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `enabled` | `bool` | `True` | `False` कॉपी और हर पोस्ट पास छोड़ देता है; तब चित्र बिल्कुल नो-पोस्ट पाथ जैसा होता है |
| `bloom` | `float` | `0.6` | कितना धुँधला हाइलाइट जोड़ा जाता है (`0` ग्लो अक्षम करता है) |
| `threshold` | `float` | `0.82` | वह लूमा जिससे ऊपर पिक्सेल ब्राइट पास में जाता है |
| `knee` | `float` | `0.12` | `threshold` के आसपास सॉफ़्ट-नी चौड़ाई |
| `exposure` | `float` | `1.0` | टोन कर्व से पहले गुणक |
| `radius` | `float` | `1.6` | हाफ़-रेज़ोल्यूशन टेक्सेल में ब्लर त्रिज्या |
| `tonemap` | `str` | `"none"` | `"none"`, `"aces"` या `"reinhard"` |

```python
class BloomDemo(Scene):
    def construct(self):
        win = MLWindow()
        win.scene = self
        win.set_post(bloom=0.9, threshold=0.65, tonemap="aces")
        self.add(Circle(radius=1.2, color=WHITE, fill_opacity=1, stroke_width=0))
        win.play(Wait(1.0))
        win.close()
```

नोट:

- यह पास दृश्य के resolve होने के बाद और स्क्रीनशॉट/प्रस्तुति से पहले चलता है, इसलिए `win.screenshot(...)`, `fast_record_scene` और `record_scene` सभी इसे शामिल करते हैं।
- `set_post(bloom=0, tonemap="none")` पोस्ट बंद छोड़ने के पिक्सेल-समान है।
- `tonemap="aces"` एक वास्तविक ग्रेड है (सफ़ेद 255 लगभग ~204 हो जाता है और मिडटोन उठते हैं)। पहले से चमकीले दृश्य पर उपयोग करते समय `exposure` से क्षतिपूर्ति करें; `"none"` आधार छवि को अछूता रखता है और केवल ग्लो जोड़ता है।
- लागत एक फ़ुल-रेज़ोल्यूशन कॉपी और कुछ 1/4-रेज़ोल्यूशन पास हैं; 1080p पर मापा गया यह फ़्रेम-टाइम शोर के भीतर रहता है।
- कोड के बिना: `RTM_POST=1` (या `RTM_POST=aces`) इसे हर विंडो के लिए सक्षम करता है; `RTM_POST_BLOOM`, `RTM_POST_THRESHOLD`, `RTM_POST_KNEE`, `RTM_POST_EXPOSURE`, `RTM_POST_RADIUS` और `RTM_POST_TONEMAP` मानों को ओवरराइड करते हैं।

### `MLWindow.enable_fast_record(...)` (निम्न-स्तरीय रिकॉर्डिंग प्रवेश बिंदु)

```python
def enable_fast_record(self, path, fps=None, segment=None, hidden=True,
                       count_only=False, encoder=None, crf=None, preset=None,
                       bitrate=None, threads=None, vaapi_device=None):
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `path` | `str` | —(required) | MP4 आउटपुट पाथ (पाइप मोड), या `segment` मोड में BMP फ़्रेम निर्देशिका |
| `fps` | `int \| None` | `None` → 60 | फ़्रेम दर; पूर्णांक 1–240, परीक्षित सीमा से बाहर एक पंक्ति का संकेत प्रिंट होता है |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` → BMP निर्देशिका मोड |
| `hidden` | `bool` | `True` | विंडो छिपाएँ (win32 पर `ShowWindow(SW_HIDE)`) |
| `count_only` | `bool` | `False` | केवल फ़्रेम गिनें: कोई कैप्चर नहीं, कोई GPU रेंडरिंग नहीं |

`fast_record_scene` के अंदर `MLWindow` बनाने के बाद ठीक यही कॉल किया जाता है; **एन्कोडिंग फ़िनिश-अप उस `close` से होता है जिसे `fast_record_scene` / `record_scene` द्वारा इंस्टॉल किया गया `record._AutoRecord` लपेटता है, जो पहले `_finish_fast_record()` (या `stop_record()`) कॉल करता है, और फिर वास्तविक `MLWindow.close()` निष्पादित करता है** (`record.py:181-186`, `window/recording.py:217-221`)।

रोज़मर्रा के उपयोग के लिए `fast_record_scene` पर्याप्त है; इस परत का उपयोग केवल तब करें जब आपको विंडो को सीधे नियंत्रित करना हो। लाइव रिकॉर्डिंग का निम्न-स्तरीय समकक्ष `win.start_record(path, fps=60)` ... `win.stop_record()` है (यही जोड़ी `record_scene` उपयोग करता है)।

इस अनुभाग में कोई क्लिप नहीं है: इसके प्रत्येक पैरामीटर का नाम और अर्थ `fast_record_scene` जैसा ही है, और स्क्रीन पर प्रभाव ऊपर के संबंधित उदाहरणों में है।

> नोट: इस परत का सीधे उपयोग करने का अर्थ है कि फ़िनिश-अप की ज़िम्मेदारी आपकी है — `MLWindow.close()` स्वयं **कोई रिकॉर्डिंग-एन्कोडिंग फ़िनिश-अप नहीं करता**, और **`enable_fast_record(...)` + `win.close()` को हाथ से कॉल करने से फ़िनिश-अप नहीं होता**; आपको आंतरिक `win._finish_fast_record()` कॉल करना होगा (आंतरिक API, सामान्य दृश्यों में आवश्यक नहीं)। अगर आप इसे भूल जाते हैं (`fast_record_scene` से जाते समय इसका अर्थ है `win.close()` भूलना) तो ffmpeg पाइप बंद नहीं होता, और वीडियो अधूरा रहता है / मौजूद ही नहीं होता।
>
> साथ ही, `segment` मोड में लिखे गए BMP फ़ाइल नाम `frame_000000.bmp` से शुरू होते हैं; आवश्यकतानुसार उन्हें सॉर्ट करें।

**सारांश**: क्लिप बनाने की तीन चीज़ें हैं — दृश्य को `fast_record_scene` को पास करें (या दृश्यमान विंडो चाहिए तो `record_scene`), फ़ाइल को `out_path` में दें, और फ़ॉर्मैट (चौड़ाई, ऊँचाई, फ़्रेम दर) `MLWindow(w, h, fps=...)` या रिकॉर्डिंग फ़ंक्शन के `width=`/`height=`/`fps=` से तय करें; बाकी हर `config`/कमांड-लाइन आदत छोड़नी होगी।

पृष्ठभूमि रंग ही एकमात्र वायर्ड-अप config कुंजी है, देखें [01-गुणवत्ता और आउटपुट](01-गुणवत्ता-और-आउटपुट.md)।

क्लिप स्थिति: `scene_forms` 342 फ़्रेम / 5.70s, `out_path` 114 फ़्रेम / 1.90s, `fps-30` 57 फ़्रेम / 1.90s (30 fps), `fps-60` 114 फ़्रेम / 1.90s, `mlwindow-540` और `mlwindow-1080` प्रत्येक 114 फ़्रेम / 1.90s; `record_scene` 130 फ़्रेम / 2.17s। दोनों fps क्लिप के चित्र फ़्रेम-दर-फ़्रेम संरेखित हैं, केवल फ़्रेम संख्या अलग है — यही प्रमाण है कि फ़्रेम दर वास्तव में लागू होती है।

---

इन्हें भी देखें: [01-गुणवत्ता और आउटपुट](01-गुणवत्ता-और-आउटपुट.md) | [03-पाथ और विंडो](03-पथ-और-विंडो.md) | [04-ManimCE CLI चीट शीट](04-ManimCE-CLI-चीट-शीट-RTM-द्वारा-समर्थित-नहीं.md)
