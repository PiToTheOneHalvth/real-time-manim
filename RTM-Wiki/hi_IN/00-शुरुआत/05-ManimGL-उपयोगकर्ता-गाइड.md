# ManimGL उपयोगकर्ता गाइड

यदि आपने पहले **ManimGL** (3b1b का इंटरैक्टिव `manimgl` संस्करण) के साथ एनिमेशन लिखे हैं, तो यह पृष्ठ उसके फ़ंक्शन्स को उनके real-time-manim समकक्षों पर मैप करता है। RTM **real-time रेंडरिंग इंजन** है, manimGL की तरह (manimGL OpenGL का उपयोग करता है; RTM Vulkan का उपयोग करता है और लगभग 1.9–2.8× तेज़ है), लेकिन इंटरैक्शन मॉडल पूरी तरह अलग है: RTM में **न `manimgl` कमांड लाइन है, न एनिमेशन के बीच में `embed`, और न ही लाइव कोड रीलोड** — इंटरैक्शन की जगह "फ़्रेम प्रीव्यू विंडो" ले लेती है।

## फ़ंक्शन मैपिंग तालिका

| ManimGL | RTM | नोट |
| --- | --- | --- |
| `manimgl scene.py` (एक विंडो खोलता है और एनिमेशन चलाता है) | सीधे स्क्रिप्ट के `construct` को चलाएँ, या `FramePreview(S).run()` | RTM में विंडो `construct` के अंदर `MLWindow` द्वारा बनाई जाती है |
| `manimgl scene.py -w` (वीडियो लिखें) | `fast_record_scene(S, out_path="out.mp4")` | ऑफ़लाइन तेज़ रेंडर, फ़्रेम-सटीक |
| `manimgl scene.py -w -o` (लिखने के बाद स्वतः खोलें) | mp4 स्वयं खोलें | कोई स्वतः-खुलना नहीं |
| `-l / -m / -h` क्वालिटी फ़्लैग | कोई नहीं | RTM में कोई टियर नहीं हैं: डिफ़ॉल्ट 1920×1080@60 है; `MLWindow(w, h, fps=)` या `fast_record_scene(..., width=, height=, fps=)` से दूसरा आकार/फ़्रेम दर चुनें |
| `self.embed()` (एनिमेशन के बीच में Python REPL में उतरना) | कोई नहीं | किसी फ़्रेम पर "रुकने" के लिए `FramePreview` स्क्रबिंग का उपयोग करें |
| `self.wait()` पॉपअप इनपुट बॉक्स | `FramePreview` का `p` (play) / `s` (PNG सहेजें) / `q` (quit) | दृश्य के अंदर कोई इनपुट बॉक्स नहीं |
| `self.wait(stop_condition=...)` | `win.play(Wait(..., stop_condition=...))` | बना हुआ है; लेकिन केवल आगे की ओर प्लेबैक के दौरान प्रभावी होता है (स्क्रबिंग के समय असुरक्षित) |
| लाइव कोड रीलोड (live edit) | कोई नहीं | संपादित करें, फिर स्क्रिप्ट दोबारा चलाएँ |
| `%%manim -w` IPython मैजिक | कोई नहीं | स्क्रिप्ट सीधे चलाएँ, कोई मैजिक नहीं |
| `config.renderer = "opengl"` | कोई नहीं | RTM सदैव Vulkan है; कोई विकल्प नहीं |
| `-s, --skip_animations` (अंत तक जाएँ) | `FrameServer.save_frame(fs.duration, path)` | O(1) में कोई भी फ़्रेम, अंतिम सहित |
| `gui` पैनल (pyqt विजेट) | कोई नहीं | एकमात्र नियंत्रण पट्टी फ़्रेम प्रीव्यू वाली है (टेक्स्ट बॉक्स / स्लाइडर) |
| `self.add_sound(...)` | वही नाम | काम करता है; `gain` **dB** में है |
| `from manimlib import *` | `from real_time_manim import *` | RTM का नेमस्पेस **ManimCE 0.21.0** है, manimGL का `manimlib` नहीं — क्लास और एनिमेशन नाम अधिकतर समान हैं; जहाँ विवरण भिन्न हों, वहाँ CE मान्य है |

## न्यूनतम दृश्य स्वरूप

manimGL में, `construct` सीधे `self.play(...)` कॉल करता है; RTM में एक अतिरिक्त विंडो ऑब्जेक्ट होता है:

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ (डिफ़ॉल्ट 1920×1080@60; w, h, fps= से कुछ और चुनें)
        win.scene = self   # दृश्य को विंडो से बाँधें (आवश्यक)
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # 1.0 सेकंड में वृत्त को फ़ेड इन करें
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # वृत्त को दाईं ओर खिसकाएँ
        win.play(Wait(0.5))   # 0.5 सेकंड प्रतीक्षा करें
        win.close()   # विंडो बंद करें (आवश्यक, अन्यथा वीडियो कभी डिस्क पर नहीं पहुँचेगा)

fast_record_scene(MyScene, "my_scene.mp4")# प्रोजेक्ट डायरेक्टरी में my_scene.mp4 पर निर्यात करें
```

manimGL की तरह, एनिमेशन `alpha` (समय) के शुद्ध फ़ंक्शन हैं, इसलिए कोई भी फ़्रेम तुरंत परिकलित किया जा सकता है — प्रवेश बिंदु बस "कोड रीलोड + `embed`" से बदलकर [फ़्रेम प्रीव्यू](03-रिकॉर्डिंग-के-तरीके.md) स्क्रबर हो गया है।

## त्रुटि मैपिंग

| आपने क्या किया | आपको क्या दिखेगा | समाधान |
| --- | --- | --- |
| `import real_time_manim` से पहले `import manimlib` या `import manim` | `RuntimeWarning` (क्लास पहचान बाहरी प्रति से आती है) | सदैव पहले `real_time_manim` आयात करें |
| `self.embed()` / `interactive_embed` का उपयोग किया | एट्रिब्यूट मौजूद नहीं है | फ़्रेम खोजने के लिए `FramePreview` का उपयोग करें |
| `win.scene = self` भूल गए | `RuntimeError: win.play() called before the scene was bound...` | इसे `construct` के अंदर बाँधें |
| `win.close()` भूल गए | खाली/अपूर्ण आउटपुट फ़ाइल | अंत में `win.close()` कॉल करें |
| `play` को सीधा Mobject दिया | `TypeError: Unexpected argument ... passed to MLWindow.play()` | इसे `FadeIn`/`Create` में लपेटें, या पहले `self.add(...)` करें |
| manimGL के केवल-`manimlib` क्लास का उपयोग किया | आयात नहीं होता, या भिन्न व्यवहार करता है | ManimCE 0.21.0 के क्लास नाम लिखें (RTM का नेमस्पेस वही है) |

---

इन्हें भी देखें: [क्विकस्टार्ट](02-क्विकस्टार्ट.md) · [रिकॉर्डिंग विधियाँ](03-रिकॉर्डिंग-के-तरीके.md) · [ManimCE उपयोगकर्ता गाइड](04-ManimCE-उपयोगकर्ता-गाइड.md)
