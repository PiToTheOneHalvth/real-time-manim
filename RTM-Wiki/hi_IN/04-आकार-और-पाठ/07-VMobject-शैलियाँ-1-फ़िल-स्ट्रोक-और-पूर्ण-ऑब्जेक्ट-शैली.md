# VMobject शैलियाँ (1): फ़िल, स्ट्रोक और पूर्ण-ऑब्जेक्ट शैली

निम्नलिखित विधियाँ `VMobject` पर `mobject/types/vectorized_mobject.py` में परिभाषित हैं, और ये **सभी आकृतियों / पाठ / आव्यूहों / तालिकाओं के लिए सामान्य** हैं (`Mobject` परत में `scale`/`rotate`/`shift` इस पृष्ठ के दायरे से बाहर हैं)। इन शैली चैनलों को वास्तविक रेंडरिंग द्वारा सत्यापित किया गया है: मूल `set_fill` / `set_stroke` / `set_color` वर्ग काम करते हैं, `set_style` का बहु-स्टॉप ग्रेडिएंट और शीन प्रभावी होते हैं, और केवल `background_image` टेक्सचर फ़िल ही काम नहीं करता।

## VMobject कंस्ट्रक्टर शैली पैरामीटर (फ़िल/स्ट्रोक मदें)
`VMobject(fill_color=None, fill_opacity=0.0, stroke_color=None, stroke_opacity=1.0, stroke_width=4, background_stroke_color=BLACK, background_stroke_opacity=1.0, background_stroke_width=0, sheen_factor=0.0, joint_type=None, sheen_direction=UL, close_new_points=False, cap_style=CapStyleType.AUTO, **kwargs)`: ये शैली पैरामीटर हैं जिन्हें आप किसी भी सदिश वर्ग के निर्माण के समय सीधे पास कर सकते हैं; ये पूरी तरह से `**kwargs` के माध्यम से ठोस आकृति तक पहुँचते हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor` | `None` | फ़िल रंग |
| `fill_opacity` | `float` | `0.0` | फ़िल अपारदर्शिता (डिफ़ॉल्ट रूप से कोई फ़िल नहीं) |
| `stroke_color` | `ManimColor` | `None` | स्ट्रोक रंग |
| `stroke_opacity` | `float` | `1.0` | स्ट्रोक अपारदर्शिता |
| `stroke_width` | `float` | `4` | स्ट्रोक चौड़ाई (वैश्विक डिफ़ॉल्ट `DEFAULT_STROKE_WIDTH = 4` है) |
| `background_stroke_color` | `ManimColor` | `BLACK` | पृष्ठभूमि स्ट्रोक रंग (गहरी पृष्ठभूमि पर आरोपित बाहरी स्ट्रोक) |
| `background_stroke_opacity` | `float` | `1.0` | पृष्ठभूमि स्ट्रोक अपारदर्शिता |
| `background_stroke_width` | `float` | `0` | पृष्ठभूमि स्ट्रोक चौड़ाई |
| `sheen_factor` | `float` | `0.0` | शीन / ग्रेडिएंट तीव्रता |
| `sheen_direction` | `array-like` | `UL` | शीन दिशा |
| `joint_type` | `str \| None` | `None` | कोने के जोड़ की शैली (`round`/`miter`/`bevel`) |
| `close_new_points` | `bool` | `False` | क्या नए बिंदु बंद होते हैं |
| `cap_style` | `int \| str` | `AUTO` | अंत-कैप शैली (`round`/`square`/`projecting`) |

## VMobject.set_fill
`set_fill(color=None, opacity=None, family=True)`: फ़िल रंग और अपारदर्शिता सेट करें; `opacity=None` का अर्थ है अपारदर्शिता न बदलें।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `color` | `ManimColor \| list \| None` | `None` | फ़िल रंग (रंगों की सूची बहु-रंग फ़िल देती है) |
| `opacity` | `float \| None` | `None` | फ़िल अपारदर्शिता (0 से 1) |
| `family` | `bool` | `True` | क्या इसे उप-ऑब्जेक्ट्स पर लागू करना है |

संबंधित पठन: `get_fill_color()`, `get_fill_opacity()`।

## VMobject.set_stroke
`set_stroke(color=None, width=None, opacity=None, background=False, family=True)`: स्ट्रोक रंग, चौड़ाई और अपारदर्शिता सेट करें; `background=True` के साथ यह "पृष्ठभूमि स्ट्रोक" को बदलता है। यदि आप नहीं चाहते कि स्केल करते समय स्ट्रोक चौड़ाई भी साथ में स्केल हो, तो `mob.scale(2, scale_stroke=True)` का उपयोग करें।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `color` | `ManimColor \| None` | `None` | स्ट्रोक रंग |
| `width` | `float \| None` | `None` | स्ट्रोक चौड़ाई |
| `opacity` | `float \| None` | `None` | स्ट्रोक अपारदर्शिता |
| `background` | `bool` | `False` | क्या पृष्ठभूमि स्ट्रोक बदलना है |
| `family` | `bool` | `True` | क्या इसे उप-ऑब्जेक्ट्स पर लागू करना है |

संबंधित पठन: `get_stroke_width()`, `get_stroke_color()`, `get_stroke_opacity()`।

## VMobject.set_style (केवल `background_image` प्रभावी नहीं होता)
`set_style(fill_color=None, fill_opacity=None, stroke_color=None, stroke_width=None, stroke_opacity=None, background_stroke_color=None, background_stroke_width=None, background_stroke_opacity=None, sheen_factor=None, sheen_direction=None, background_image=None, family=True)`: पूरी सदिश शैली को एक साथ सेट करें (`set_fill` + `set_stroke` + शीन का संयुक्त संस्करण); जिन मदों का पैरामीटर `None` है वे अपने मूल मान बनाए रखते हैं।

> नोट: शीन (`sheen_factor`/`sheen_direction`) और **बहु-रंग / बहु-स्टॉप ग्रेडिएंट फ़िल** RTM के Vulkan पथ पर प्रभावी हैं — बहु-स्टॉप ग्रेडिएंट अब एकल रंग में औसत नहीं किया जाता, बल्कि पहले और अंतिम स्टॉप को लेकर एक मूल रैखिक ग्रेडिएंट चलाया जाता है (देखें `render/util.py:220-351`, समर्पित परीक्षण `tests/test_gradient_fill_stops.py`)। केवल `background_image` (टेक्सचर फ़िल) ही RTM के अंतर्गत प्रभावी नहीं होता।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor \| None` | `None` | फ़िल रंग |
| `fill_opacity` | `float \| None` | `None` | फ़िल अपारदर्शिता |
| `stroke_color` | `ManimColor \| None` | `None` | स्ट्रोक रंग |
| `stroke_width` | `float \| None` | `None` | स्ट्रोक चौड़ाई |
| `stroke_opacity` | `float \| None` | `None` | स्ट्रोक अपारदर्शिता |
| `background_stroke_color` | `ManimColor \| None` | `None` | पृष्ठभूमि स्ट्रोक रंग |
| `background_stroke_width` | `float \| None` | `None` | पृष्ठभूमि स्ट्रोक चौड़ाई |
| `background_stroke_opacity` | `float \| None` | `None` | पृष्ठभूमि स्ट्रोक अपारदर्शिता |
| `sheen_factor` | `float \| None` | `None` | शीन तीव्रता |
| `sheen_direction` | `array-like \| None` | `None` | शीन दिशा |
| `background_image` | `str \| None` | `None` | पृष्ठभूमि टेक्सचर छवि पथ — **RTM का Vulkan पथ इसके लिए जोड़ा नहीं गया है, इसलिए इसे भरने का कोई दृश्य प्रभाव नहीं होता** |
| `family` | `bool` | `True` | क्या इसे उप-ऑब्जेक्ट्स पर लागू करना है |

संबंधित पठन: `get_style(simple=False)`, `match_style(vmobject, family=True)`।

## VMobject.set_color
`set_color(color, family=True)`: रंग को एकसमान रूप से बदलें (एक सुविधाजनक प्रवेश बिंदु जो एक साथ फ़िल और स्ट्रोक को प्रभावित करता है, जो `Text`/`Dot` आदि पर सबसे स्पष्ट होता है)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `color` | `ManimColor` | आवश्यक | नया रंग |
| `family` | `bool` | `True` | क्या इसे उप-ऑब्जेक्ट्स पर लागू करना है |

संबंधित पठन: `get_color()`।

## उदाहरण

```python
sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)
sq.set_stroke(color=YELLOW, width=8)          # ManimCE equivalent: sq.set_stroke(...)
sq.set_color(GREEN)
```

इन्हें भी देखें: [VMobject शैलियाँ (2)](07b-VMobject-शैलियाँ-2-अपारदर्शिता-शीन-और-पथ-प्रबंधन.md) · [मूल आकृतियाँ](01-आधारभूत-आकृतियाँ-1-चाप-वृत्त-और-बिंदु.md) · [कंटेनर और समूहीकरण](06-कंटेनर-VGroup-और-समूहीकरण.md)
