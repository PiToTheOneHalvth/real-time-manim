> [English](08-Caching-and-Limits) · [简体中文](ZH-08-Caching-and-Limits) · [繁體中文](TW-08-Caching-and-Limits) · [日本語](JA-08-Caching-and-Limits) · [한국어](KO-08-Caching-and-Limits) · **हिन्दी** · [Español](ES-08-Caching-and-Limits) · [Português](PT-08-Caching-and-Limits) · [Français](FR-08-Caching-and-Limits) · [Deutsch](DE-08-Caching-and-Limits) · [Русский](RU-08-Caching-and-Limits)

# 08 कैश, प्रदर्शन और सीमाएँ

## कैश की परतें

RTM का प्रदर्शन इसी से आता है कि वही काम हर फ़्रेम दोबारा न हो। कैश कई स्तरों पर रहते हैं:

| कैश | कहाँ | अमान्य किससे |
| --- | --- | --- |
| टेक्स्ट/गणित संकलन | manim के `media/Tex`, `media/texts` | सामग्री बदलना / `clear_tex_cache()` |
| ImageMobject टेक्सचर | `mob._rtm_tex_cache` | `_rtm_tex_rev` / `_rtm_alpha_rev` |
| batch उत्सर्जन | `_rtm_quad_run` / `_rtm_poly_run` | ज्यामिति, viewport या रंग का बदलाव |
| mesh प्रक्षेपण | `MeshBatch._projected`, `_idx_key`, `_lit_key` | `mark_geometry_dirty()` / viewport बदलाव |
| static परत | `MLWindow._static_layer` | कैमरा/पृष्ठभूमि/अपडेटर का बदलाव |
| 3D फलक-छायांकन | `mob._rtm_shade_cache` | ज्यामिति/रंग/प्रकाश का बदलाव |

### टेक्स्ट और गणित

- `[typst]` extra लगे हो तो `MathTex` प्रक्रिया-भीतर के Typst बैकएंड से चलता है, LaTeX नहीं चाहिए;
- संकलित आउटपुट manim के media कैश में गिरता है;
- समानांतर workers को निजी media निर्देशिकाएँ मिलती हैं, इससे SVG और अस्थायी फ़ाइलें आपस में टकराती नहीं;
- `restore_tex_cache` / `save_tex_cache` संकलन-कैश को मशीनों के बीच ढोते हैं।

### छवियाँ

`send_image` असली काम सिर्फ़ सचमुच-बदली टेक्सचरों पर करता है:

- पूरी-पारदर्शी छवियाँ alpha देखते ही छोड़ दी जाती हैं, पिक्सेल-काम से पहले;
- स्थिर छवियों का opaque RGBA buffer, digest और ctypes कॉपी कैश रहते हैं;
- एकसमान alpha वाला `set_opacity` सिर्फ़ quad की opacity बदलता है, पिक्सेल alpha दोबारा नहीं लिखता;
- पिक्सेल-वार masks फिर भी दोबारा चढ़ते हैं (कैमरा-फ़्रेम revision काउंटर पर जीते हैं)।

### mesh

- `append_indexed` अद्वितीय vertices को एक ही बार project करता है;
- viewport और ज्यामिति जमी रहें तो प्रक्षेपण, gathering और index buffer दोबारा-इस्तेमाल होते हैं;
- `mark_geometry_dirty()` दस्तूर अमान्य करने का हुक है।

### static परत

जिन जड़ों में अपडेटर नहीं, वे एक texture में बेक हो सकती हैं; उसके बाद हर फ़्रेम में सिर्फ़ एक image quad ड्रॉ होता है। क़ीमत "जमे हुए पिक्सेल" है — कोई भी अपडेटर, जिसमें दूसरी वस्तुओं पर लिखने वाला भी शामिल, बेकिंग बंद कर देता है।

## प्रदर्शन मॉडल

एक फ़्रेम की लागत मोटे तौर पर बँटती है:

```text
CPU: ड्रॉ-यूनिट घूमना → प्रक्षेपण → native कमांड/vertices भरना
GPU: अपलोड → mesh → painter → छवियाँ → post
IO:  readback → ffmpeg (रिकॉर्डिंग में)
```

1080p पर कुछ व्यावहारिक अनुमान:

- खाली `FrameServer.render_frame` मिलीसेकंड के कोटि का;
- टेक्स्ट/वक्र-बाहुल्य दृशियाँ CPU एमीटरों और vertex-गिनति से बँधी चलती हैं;
- बड़ी meshes में मुख्य खर्च Python प्रक्षेपण + vertex अपलोड का है, draw calls का नहीं;
- bloom/tonemapping एक पूरी-स्क्रीन कॉपी + अर्ध-रिज़ॉल्यूशन pass, 1080p पर ~0.4 ms GPU;
- `jobs=N` रैखिक नहीं बढ़ता: readback, एन्कोडिंग, मेमोरी-बैंडविड्थ और प्रक्रिया-आरंभ सब लाभ काटते हैं।

## निदान

`RTM_DIAGNOSTICS=1` प्रति play एक लाइन छापता है:

```text
[rtm] play 3: 60f 0.42s | static=on mesh=0v tex_uploads=0 post=off
```

मतलब:

- `static=on/off`: static परत शामिल हुई या नहीं;
- `mesh=...v`: इस play की शिखर mesh-vertex गिनति; 262k/524k के पास पहुँचे तो सावधान;
- `tex_uploads`: असली टेक्सचर-अपलोड की गिनति;
- `post=on/off`: post-processing चालू है या नहीं।

`RTM_AUTO_DEPTH_DEBUG=1` स्वचालित-गहराई मार्ग की जड़ें और vertex-गिनतियाँ छापता है।

## कड़े प्रतिबंध

- **आउटपुट फ़ॉर्मैट**: डिफ़ॉल्ट 1920×1080@60; 320–7680 px की कोई भी सम भुजा (क्षेत्रफल ≤ 33.2 Mpx) और 1–240 का कोई भी पूर्णांक fps स्वीकार्य है, परखे गए matrix के बाहर एक warning और असंगत मानों पर `OutputFormatError`।
- **प्रति प्रक्रिया एक विंडो**: native Vulkan स्थिति प्रक्रिया-वैश्विक है; समानांतर रिकॉर्डिंग कई प्रक्रियाओं से होती है।
- **mesh में पिक्सेल-वार पारदर्शिता-सॉर्ट नहीं**: समतलीय अर्धपारदर्शी ज्यामिति सबमिट-क्रम में रंगती है।
- **स्थिति-वान एनिमेशन**: `Rotate`, `SpeedModifier`, अपडेटर-वाले, और बाहरी स्थिति पर निर्भर कस्टम `interpolate_mobject` मनमानी seek के लिए शुद्ध-फलन अर्थ की गारंटी नहीं देते।
- **macOS**: MoltenVK चाहिए (`brew install molten-vk`); bloom, lit mesh और painter depth 2.0.14 में macOS पर सत्यापित हैं; dylib में अनुपलब्ध वैकल्पिक batch accelerations अपने-आप Python path पर fallback होंगे।
- **ffmpeg**: रिकॉर्डिंग हेतु `PATH` में अनिवार्य।

## आम अड़चनें

| लक्षण | आम कारण | इलाज |
| --- | --- | --- |
| बहुत टेक्स्ट में धीमा | हर फ़्रेम ग्लिफ़ दोबारा संकलन/भेजना | कैश लगाओ, `Text` हर फ़्रेम दोबारा मत बनाओ |
| सतहें धीमी | painter फलक-दर-फलक सबमिट | `MeshBatch.from_surface` / `RTM_AUTO_DEPTH` |
| रिकॉर्ड की फ़्रेम-गिनति ग़लत | `duration*fps` से अनुमान | `Timeline.frame_times` इस्तेमाल करो |
| समानांतर खंडों की सीमा पर उछाल | H.264 I-frame का कीवर्तीकरण | मध्यवर्ती आउटपुट बिना-हानि रखो, या उसी keyframe पर तुलना |
| आधा चित्र ग़ायब | vertex गिनति `MAX_VERTICES` से ऊपर | दृश्य काटो / bezier विभाजन घटाओ |
| mac पर चलता ही नहीं | MoltenVK नहीं | `brew install molten-vk` |

## मुख्य फ़ाइलें

- `real_time_manim/render/image.py`: छवि-टेक्सचर कैश
- `real_time_manim/window/core.py`: static परत, mesh सबमिशन
- `real_time_manim/window/play.py`: static परत की तैयारी, निदान-पंक्ति
- `real_time_manim/render/util.py`: 3D छायांकन कैश
- `real_time_manim/util.py`: टेक्स्ट-कैश सहायक

> दृश्य-प्रकारवार नापी गई तेज़ियाँ [09 दृश्य-प्रकारवार प्रदर्शन](HI-09-Performance) में हैं।
