> [English](04-Paint-Pipeline) · [简体中文](ZH-04-Paint-Pipeline) · [繁體中文](TW-04-Paint-Pipeline) · [日本語](JA-04-Paint-Pipeline) · [한국어](KO-04-Paint-Pipeline) · **हिन्दी** · [Español](ES-04-Paint-Pipeline) · [Português](PT-04-Paint-Pipeline) · [Français](FR-04-Paint-Pipeline) · [Deutsch](DE-04-Paint-Pipeline) · [Русский](RU-04-Paint-Pipeline)

# 04 ड्रॉ क्यू और क्रम

## sync() बस self.mobjects को घूमकर ड्रॉ नहीं करता

ManimCE का ड्रॉ क्रम सीधा document क्रम नहीं है। `MLWindow.sync(scene)` पहले "इस फ़्रेम में क्या, किस क्रम में ड्रॉ करना है" को एक विलंबित क्यू में इकट्ठा करता है, फिर flush करता है:

```text
sync(scene)
  ├─ कैमरा / पृष्ठभूमि प्रकाशित
  ├─ static परत के दोबारा-उपयोग का फ़ैसला
  ├─ दृश्य की जड़ mobjects खोलो
  ├─ हर ड्रॉ-यूनिट को CE नियमों से _PaintQueue में डालो
  ├─ mesh सबमिट (स्पष्ट batch + दृश्य के MeshMobject)
  └─ queue.flush() → एमीटर → native command list
```

## CE के क्रम-नियम

`paint_order.depth_key()` `ThreeDCamera.get_mobjects_to_display` की नकल करता है:

- `shade_in_3d=False` वाले mobject की गहराई `inf` (हमेशा 3D सामग्री के ऊपर);
- 3D वस्तुएँ `get_z_index_reference_point()` (या `z_index_group` का केंद्र) और कैमरा-घूर्णन आव्यूह की तीसरी पंक्ति का dot-product इस्तेमाल करती हैं;
- 2D दृश्यों में घूर्णन-आव्यूह नहीं होता, इसलिए हर गहराई `inf` है और document क्रम जीतता है।

`_PaintQueue` चार-हिस्सों की कुंजी पर क्रमबद्ध करता है:

```text
(depth_key, z_index, family_preorder, visit_order)
```

स्थिर सॉर्ट यह गारंटी देता है:

1. ज़्यादा कैमरा-गहराई (करीब) बाद में ड्रॉ होती है;
2. बराबर गहराई पर `z_index`;
3. फिर CE का flat किया हुआ family क्रम;
4. अंत में visit क्रम।

## ड्रॉ-यूनिट्स

"यूनिट" ज़रूरी नहीं एक mobject हो:

- `Text` ग्लिफ़ या लाइन हिसाब से कई यूनिट्स में बँट सकता है;
- एक कंटेनर टूट सकता है ताकि अलग-अलग जड़ों के बच्चे गहराई से interleaved हों;
- `fixed_in_frame_mobjects` गहराई-सॉर्ट से छूटते हैं और स्क्रीन-स्पेस में रहते हैं;
- सपाट Square / Polygon पात्र होने पर batch उत्सर्जन (`_send_quad_batch` / `_send_polygon_batch`) इस्तेमाल करते हैं।

## एमीटर → native command list

हर यूनिट अंत में `render/` के किसी एमीटर को बुलाता है, जो एक native कमांड जोड़ता है:

| Python एमीटर | native प्रवेश | कमांड |
| --- | --- | --- |
| rect / circle / line / ellipse | `AddRect` / `AddCircle` / ... | `CMD_*` |
| polygon / bezier fill | `AddPolygon` / `AddBezierPath` | `CMD_POLYGON` / `CMD_BEZIER` |
| line strip / dashed | `AddLineStripF` / `AddDashedLine` | `CMD_LINE_STRIP` / ... |
| text ग्लिफ़ | प्रायः polygon / bezier | वही |
| छवि | `AddImageQuad` | `CMD_IMAGE` |
| mesh | `AddMesh` / `AddMeshIndexed` / `...Lit` | अलग mesh चैनल |

command list **सबमिट-क्रम** दर्ज करता है; native पुनर्वाचन उसी क्रम में vertices बनाता है, इसीलिए painter का "बाद में ड्रॉ पहले को ढँकता है" नियम बचा रहता है।

## static परत

अगर इस फ़्रेम की किसी जड़ में अपडेटर नहीं है, `play.py` "कभी न हिलने वाली" जड़ों को एक texture में बेक कर सकता है:

1. static जड़ों को offscreen लक्ष्य में रेंडर करो;
2. नतीजे को एक image quad की तरह सबमिट करो;
3. `sync` उन जड़ों के ids छोड़ देता है, सिर्फ़ गतिशील ड्रॉ होता है।

नियम:

- दृश्य या किसी mobject में कोई अपडेटर → बेकिंग बंद (अपडेटर दूसरी वस्तुओं पर लिख सकते हैं, इसलिए static का फ़ैसला भरोसेमंद नहीं);
- पृष्ठभूमि या कैमरे का बदलाव परत को अमान्य करके दोबारा बेक कराता है;
- static परत पिक्सेल है, ज्यामिति नहीं — mesh गहराई में भाग नहीं लेती, painter overlay की तरह ऊपर चिपती है।

## mesh बनाम painter

native पहले mesh ड्रॉ करता है (depth test + depth write), फिर painter:

```text
mesh (गहराई-जाँच + लेखन)
  ↓
painter प्रिमिटिव (गहराई-जाँच, लेखन नहीं)
  ↓
छवि / टेक्स्ट ओवरले
```

- स्पष्ट `win.set_mesh(batch)`, दृश्य के `MeshMobject` और स्वचालित `Surface` रास्ता — सब mesh बनते हैं।
- painter प्रिमिटिव डिफ़ॉल्ट में सबसे ऊपर; केवल `shade_in_3d=True` वाली यूनिट्स अपनी गहराई mesh की `[0,1]` सीमा में mapping करके ओक्लूज़न में शामिल होती हैं।
- 2D टेक्स्ट/गणित/छवियाँ गहराई 0 रखती हैं, "हमेशा 3D से ऊपर" की पुरानी सेमैंटिक्स बरकरार।

## पारदर्शिता और क्रम

- painter की alpha blending सबमिट-क्रम पर टिकी है, इसलिए क्यू का सॉर्ट स्थिर होना ज़रूरी है।
- mesh में पिक्सेल-वार पारदर्शिता-सॉर्ट नहीं: समतलीय अर्धपारदर्शी फलक भी सबमिट-क्रम में रंगते हैं; सटीक क्रम चाहिए तो batch काटो या समतलीय ओवरलैप बचाओ।
- जड़ों का समूह पिक्सेल में बेक करना उनके आंतरिक क्रम को जमा देता है; केवल निश्चित-विधि (deterministic) सामग्री के लिए इस्तेमाल करो।

## मुख्य फ़ाइलें

- `real_time_manim/window/paint_order.py`: `depth_key`, `_PaintQueue`, batching
- `real_time_manim/window/paint.py`: ठोस एमीटर और batch उत्सर्जन
- `real_time_manim/window/core.py`: `sync`, static परत, mesh सबमिशन
- `real_time_manim/window/play.py`: static परत की तैयारी और play लूप
