# इंस्टॉलेशन

यह पेज आपको real-time-manim की हर डिपेंडेंसी इंस्टॉल करने की प्रक्रिया से गुज़ारता है। real-time-manim **Windows 10/11** और **macOS** को सपोर्ट करता है (Linux बिल्ड नहीं है) और इसके लिए Python 3.11 या उससे बाद का वर्ज़न ज़रूरी है।

यहाँ सब कुछ इंस्टॉल हो जाने के बाद, अपना पहला एनिमेशन रेंडर करने के लिए [क्विकस्टार्ट](02-Quickstart.md) पढ़ें।

## इंस्टॉल सूची

| डिपेंडेंसी | यह किसके लिए है | ज़रूरी है? |
| --- | --- | --- |
| Python 3.11+ | वह इंटरप्रेटर जो real-time-manim चलाता है | ज़रूरी |
| real-time-manim | RTM खुद (अपने साथ ManimCE 0.21.0 लाता है — **manim अलग से इंस्टॉल न करें**) | ज़रूरी |
| Vulkan (macOS पर MoltenVK) | RTM का रेंडरिंग इंजन | ज़रूरी |
| ffmpeg | रिकॉर्डिंग के समय फ़्रेमों को mp4 में संयोजित करता है | वीडियो रिकॉर्डिंग के लिए ज़रूरी |
| typst | `MathTex` फ़ॉर्मूलों के लिए कंपाइलेशन बैकएंड (इसके साथ फ़ॉर्मूलों के लिए LaTeX की ज़रूरत नहीं) | वैकल्पिक |
| LaTeX (TeX Live / MacTeX / MiKTeX) | `Tex` टेक्स्ट फ़ॉर्मूलों के लिए हमेशा ज़रूरी; typst के बिना `MathTex` के लिए भी ज़रूरी | वैकल्पिक |

## 1. Python इंस्टॉल करें

[python.org](https://www.python.org/downloads/) से **Python 3.11 या बाद का वर्ज़न** डाउनलोड और इंस्टॉल करें, इंस्टॉल के दौरान "Add Python to PATH" पर टिक करें (Windows)।

टर्मिनल में सत्यापित करें:

```bash
python3 --version
```

अगर यह कोई वर्ज़न (3.11 या बाद का) प्रिंट करता है, तो आगे बढ़ें।

## 2. वर्चुअल एनवायरनमेंट बनाएँ (अनुशंसित)

हम सुझाव देते हैं कि हर real-time-manim प्रोजेक्ट को अपना अलग वर्चुअल एनवायरनमेंट दें ताकि इसके पैकेज दूसरे प्रोजेक्ट्स से टकराएँ नहीं:

```bash
python3 -m venv .venv   # प्रोजेक्ट डायरेक्टरी में वर्चुअल एनवायरनमेंट बनाएँ
```

हर बार उपयोग से पहले इसे एक्टिवेट करें (VS Code का टर्मिनल आपके लिए इसे एक्टिवेट करने का विकल्प देगा):

```bash
# Windows
.venv\Scripts\activate
```

```bash
# macOS
source .venv/bin/activate
```

## 3. real-time-manim इंस्टॉल करें

```bash
pip install real-time-manim            # सिर्फ़ पैकेज
pip install "real-time-manim[typst]"   # पैकेज + typst (अनुशंसित: LaTeX के बिना MathTex फ़ॉर्मूलें)
```

`[typst]` extra `typst>=0.14` भी इंस्टॉल करता है, जिसके बाद `MathTex` सीधे काम करता है। LaTeX की ज़रूरत आपको तभी है जब आप `Tex` (पूरी पंक्ति के टेक्स्ट फ़ॉर्मूले) का उपयोग करते हैं।

### Windows पर Vulkan

Windows wheel `vulkan_core.dll` के साथ आता है — **आपको अलग से Vulkan SDK की ज़रूरत नहीं है**। Vulkan ड्राइवर आपके GPU ड्राइवर से आते हैं: बस NVIDIA / AMD / Intel ग्राफ़िक्स ड्राइवर को नवीनतम में अपडेट करें। आपको Vulkan SDK की ज़रूरत तभी है जब आप RTM के native हिस्से खुद कंपाइल करना चाहें (`native/build.ps1`)।

### macOS पर Vulkan (MoltenVK)

macOS में native Vulkan नहीं है; RTM **MoltenVK** के ज़रिए चलता है (एक Vulkan → Metal अनुवाद परत):

```bash
brew install molten-vk   # Homebrew से MoltenVK इंस्टॉल करें
```

PyPI एक पहले से बना macOS arm64 wheel प्रकाशित करता है, जिसे `pip install` सीधे उपयोग करता है। अगर pip sdist पर लौटता है (Intel Mac, या मेल न खाने वाला platform tag), तो sdist native सोर्स के साथ एक पहले से बना `vulkan_core.dylib` भी भेजता है और wheel को स्थानीय रूप से बनाता है। Apple Silicon पर, अगर वह बिल्ड विफल हो जाए, तो इस एनवायरनमेंट वेरिएबल के साथ फिर से प्रयास करें:

```bash
MACOSX_DEPLOYMENT_TARGET=12 python3 -m pip install real-time-manim
```

native लाइब्रेरी को सोर्स से बनाना `bash native/build_mac.sh` है (सिर्फ़ रेपो डेवलपमेंट के लिए ज़रूरी)।

## 4. ffmpeg इंस्टॉल करें (वीडियो रिकॉर्डिंग के लिए ज़रूरी)

रिकॉर्डिंग के समय, RTM फ़्रेमों को mp4 में संयोजित करने के लिए ffmpeg पर निर्भर करता है, इसलिए ffmpeg आपके `PATH` पर होना चाहिए:

```bash
# macOS
brew install ffmpeg
```

```bash
# Windows: winget, या आधिकारिक साइट से डाउनलोड करके PATH में जोड़ें
winget install ffmpeg
```

सत्यापित करें:

```bash
ffmpeg -version
```

## 5. (वैकल्पिक) LaTeX इंस्टॉल करें

typst इंस्टॉल होने पर, `MathTex` (इनलाइन फ़ॉर्मूलों) को LaTeX की ज़रूरत नहीं; लेकिन `Tex` (पूरी पंक्ति का फ़ॉर्मूला टेक्स्ट) को **हमेशा** LaTeX चाहिए:

| प्लेटफ़ॉर्म | इंस्टॉल कैसे करें | आकार |
| --- | --- | --- |
| macOS | `brew install --cask mactex-no-gui` (या हल्का BasicTeX) | बड़ा (कई GB) |
| Windows | [TeX Live](https://tug.org/texlive/) या MiKTeX इंस्टॉल करें | बड़ा |

अगर आप `Tex` नहीं लिखते और सिर्फ़ `MathTex` + typst उपयोग करते हैं, तो इस सेक्शन को छोड़ दें।

## 6. इंस्टॉलेशन सत्यापित करें

नीचे दिए गए कोड को `main.py` के रूप में सहेजें और चलाएँ; अगर यह mp4 बनाता है, तो पूरी चेन काम कर रही है:

```python
from real_time_manim import *

class Hello(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # दृश्य को विंडो से बाँधें
        text = Text("Hello, real-time-manim!")
        win.play(FadeIn(text), run_time=1.0)   # टेक्स्ट को 1 सेकंड में फ़ेड इन करें
        win.close()   # विंडो बंद करें

fast_record_scene(Hello, "hello.mp4")# प्रोजेक्ट डायरेक्टरी में hello.mp4 पर एक्सपोर्ट करें
```

```bash
python main.py
```

अगर यह काम करता है, तो `hello.mp4` प्रोजेक्ट डायरेक्टरी में आ जाता है और कंसोल `[FastRecord] Saved: ...` प्रिंट करता है।

## सामान्य त्रुटियाँ

| त्रुटि | कारण | समाधान |
| --- | --- | --- |
| `FileNotFoundError: vulkan_core.dll not found...` | native लाइब्रेरी गायब है | Windows: wheel फिर से इंस्टॉल करें; macOS: `bash native/build_mac.sh` चलाएँ, फिर फिर से इंस्टॉल करें |
| `RuntimeError: Vulkan_Init failed` | Vulkan डिवाइस/ड्राइवर इनिशियलाइज़ेशन विफल | GPU ड्राइवर अपडेट करें (macOS: पुष्टि करें कि `brew install molten-vk` सफल हुआ) |
| `[Record] ffmpeg not found` | ffmpeg PATH पर नहीं है | सेक्शन 4 की तरह ffmpeg इंस्टॉल करें |
| `latex error converting to dvi` | LaTeX के बिना `Tex`/`MathTex` उपयोग किया | LaTeX इंस्टॉल करें, या `MathTex` के लिए typst इंस्टॉल करें (सेक्शन 3) |

> नोट: real-time-manim **अपने साथ** ManimCE 0.21.0 **लेकर आता है** — `pip install manim` अलग से न करें, और `import real_time_manim` से पहले `import manim` न करें (ऐसा करने से RTM बाहरी manim कॉपी का उपयोग करने लगता है)। हमेशा `real_time_manim` से ही इम्पोर्ट करें।

---

इन्हें भी देखें: [क्विकस्टार्ट](02-Quickstart.md) · [रिकॉर्डिंग के तरीके](03-Recording-Methods.md)