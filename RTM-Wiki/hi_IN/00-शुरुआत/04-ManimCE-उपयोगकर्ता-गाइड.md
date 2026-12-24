# ManimCE उपयोगकर्ता गाइड

यदि आपने पहले **ManimCE** (यानी `manim` कमांड लाइन) से एनिमेशन लिखे हैं, तो यह पेज हर फ़ंक्शन को उसके real-time-manim समकक्ष पर मैप करता है। **RTM में कोई `manim` कमांड नहीं है, कोई कमांड-लाइन फ़्लैग नहीं है, और यह `manim.cfg` नहीं पढ़ता।**

## सबसे तेज़ माइग्रेशन (तीन चरण)

1. इम्पोर्ट को `from manim import ...` से बदलकर `from real_time_manim import ...` कर दें (RTM में पूरा ManimCE 0.21.0 शामिल है — shapes, colors और animations **बिल्कुल उसी तरह** उपयोग होते हैं);
2. हर `construct` के शुरू में दो लाइनें जोड़ें: `win = MLWindow(1920, 1080)` और `win.scene = self`, तथा अंत में `win.close()` जोड़ें;
3. कमांड-लाइन रेंडर की जगह `fast_record_scene(SceneName, out_path="xxx.mp4")` का उपयोग करें।

## फ़ंक्शन मैपिंग तालिका

| ManimCE | RTM | टिप्पणियाँ |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `fast_record_scene(Hello, out_path="out.mp4")` | कमांड लाइन का अस्तित्व ही नहीं है; आप फ़ंक्शन के ज़रिए रेंडर करते हैं |
| `from manim import *` | `from real_time_manim import *` | वही namespace (RTM में ManimCE शामिल है) |
| `self.play(...)` | `win.play(...)` | RTM में प्लेबैक विंडो के ज़रिए होता है; विंडो बाइंड होने के बाद `self.play` भी काम करता है, लेकिन जो scene methods अंदर से `self.play` कॉल करते हैं (जैसे `move_camera`), उनके लिए पहले `self.play = win.play` करना पड़ता है |
| `self.wait(1)` | `win.play(Wait(1))` | `Wait` को `real_time_manim.vulkan_bind` से इम्पोर्ट किया जाता है (टॉप-लेवल `from real_time_manim import *` में भी शामिल है) |
| `-ql / -qm / -qh / -qp / -qk` | कोई नहीं | RTM में क्वालिटी tier नहीं हैं: आकार `MLWindow(w, h)` से, फ़्रेम दर `fps=` से |
| `--fps 30` | `fast_record_scene(..., fps=30)` | पूर्णांक 1–240, जो दिया जाए वही लागू होता है |
| `-o name` | `out_path="xxx.mp4"` | सीधे `.mp4` पर समाप्त होने वाला फ़ाइल पाथ दें |
| `--format png` / `-s` (अंतिम फ़्रेम सहेजें) | `FrameServer.save_frame(t, path)` / `segment=(a, b)` | किसी भी फ़्रेम को O(1) में PNG के रूप में सहेजें; किसी सेगमेंट को BMPs की डायरेक्टरी के रूप में एक्सपोर्ट करें |
| `--save_sections` / `next_section` | कोई नहीं (कोई फ़ाइल नहीं बनती) | कई scenes में बाँटकर हर एक को रिकॉर्ड करें, या ffmpeg से काटें |
| `--renderer cairo/opengl` | कोई नहीं | RTM हमेशा Vulkan है; कोई विकल्प नहीं |
| `-a, --write_all` | हर एक को स्वयं कॉल करें | `fast_record_scene(A); fast_record_scene(B)` |
| `--dry_run` | `count_only=True` | केवल फ़्रेम गिनता है; कुछ कैप्चर नहीं करता, कोई फ़ाइल नहीं लिखता |
| `-t, --transparent` | कोई नहीं | आउटपुट कभी पारदर्शी नहीं होता (काली पृष्ठभूमि) |
| `manim.cfg` | अधिकतर नहीं पढ़ा जाता | केवल कुछ कीज़ मायने रखती हैं: `background_color` (पृष्ठभूमि का रंग, बदला जा सकता है — देखें [क्वालिटी और आउटपुट](../01-दृश्य-और-कैमरे/कॉन्फ़िगरेशन/01-गुणवत्ता-और-आउटपुट.md)), `seed`, tex पाथ |
| `Scene.render()` / file_writer | मौजूद नहीं | RTM स्वयं `setup() → construct() → tear_down()` चलाता है |
| `MathTex(...)` | वही नाम | typst इंस्टॉल होने पर यह Typst से कंपाइल होता है — **LaTeX की ज़रूरत नहीं**; typst न होने पर LaTeX पर फ़ॉलबैक होता है |
| `Tex(...)` | वही नाम | हमेशा LaTeX चाहिए |
| `--enable_gui` / `-p --preview` | `FramePreview(S).run()` / `hidden=False` | इंटरैक्टिव प्रीव्यू की जगह फ़्रेम प्रीव्यू विंडो आती है |
| `self.add_sound(...)` | वही नाम | काम करता है; `gain` **dB** में है, गुणक में नहीं |
| `%%manim` Jupyter magic | कोई नहीं | स्क्रिप्ट सीधे चलाएँ, कोई magic नहीं |

हर फ़्लैग के लाइन-दर-लाइन त्वरित संदर्भ के लिए देखें [ManimCE CLI चीट शीट](../01-दृश्य-और-कैमरे/कॉन्फ़िगरेशन/04-ManimCE-CLI-चीट-शीट-RTM-द्वारा-समर्थित-नहीं.md)।

## न्यूनतम scene का स्वरूप

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ (डिफ़ॉल्ट 1920×1080@60; w, h, fps= से कुछ और चुनें)
        win.scene = self   # scene को विंडो से बाइंड करें (आवश्यक)
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # 1.0 सेकंड में वर्ग बनाएँ
        win.play(sq.animate.scale(1.5), run_time=1.0)   # वर्ग को बड़ा करें
        win.play(Wait(0.5))   # 0.5 सेकंड प्रतीक्षा करें
        win.close()   # विंडो बंद करें (आवश्यक, अन्यथा वीडियो कभी डिस्क पर नहीं पहुँचेगा)

fast_record_scene(MyScene, "my_scene.mp4")# प्रोजेक्ट डायरेक्टरी में my_scene.mp4 पर एक्सपोर्ट करें
```

दो कड़े नियम ध्यान में रखें: `win.scene = self` के बिना `play` तुरंत एरर देता है; `win.close()` के बिना वीडियो एन्कोडिंग कभी पूरी नहीं होती और फ़ाइल खाली रह सकती है।

## एरर मैपिंग

| आपने क्या किया | आपको क्या दिखेगा | समाधान |
| --- | --- | --- |
| `import real_time_manim` से पहले `import manim` | `RuntimeWarning` (class identities बाहरी manim से आती हैं) | हमेशा `real_time_manim` पहले इम्पोर्ट करें |
| `play` को सीधा Mobject दिया | `TypeError: Unexpected argument ... passed to MLWindow.play()` | इसे `FadeIn`/`Create`/`Write` में लपेटें, या पहले `self.add(...)` करें |
| `win.scene = self` भूल गए | `RuntimeError: win.play() called before the scene was bound...` | इसे `construct` के अंदर बाइंड करें |
| `win.close()` भूल गए | खाली/अधूरी आउटपुट फ़ाइल | अंत में `win.close()` कॉल करें |
| `play` में कोई अज्ञात पैरामीटर डाला | चेतावनी प्रिंट होती है: `unsupported keyword(s) ... ignored` | केवल `run_time`/`rate_func` दें; बाकी सब animation constructors को दें |
| सेक्शन में बाँटने के लिए `next_section` इस्तेमाल किया | कुछ भी नहीं निकलता | scenes में बाँटें या ffmpeg से काटें |
| `Scene.render()` कॉल किया | इसे कोई कॉल नहीं करता; कोई आउटपुट नहीं | `fast_record_scene` / `record_scene` का उपयोग करें |
| `MathTex` में `latex error converting to dvi` आता है | LaTeX नहीं है और typst मार्ग विफल रहा | `real-time-manim[typst]` इंस्टॉल करें, या फ़ॉर्मूला का escaping जाँचें (इसे raw string के रूप में लिखें) |

---

इन्हें भी देखें: [क्विकस्टार्ट](02-क्विकस्टार्ट.md) · [ManimCE CLI चीट शीट](../01-दृश्य-और-कैमरे/कॉन्फ़िगरेशन/04-ManimCE-CLI-चीट-शीट-RTM-द्वारा-समर्थित-नहीं.md) · [RTM रिकॉर्ड और विंडो विकल्प](../01-दृश्य-और-कैमरे/कॉन्फ़िगरेशन/05-RTM-के-रिकॉर्ड-और-विंडो-विकल्प.md)
