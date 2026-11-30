# पथ और विंडो

`config` में, **आउटपुट पथ** को नियंत्रित करने वाली कुंजियाँ (`media_dir` के आसपास निर्देशिका टेम्पलेट का समूह) और **विंडो** (OpenGL प्रीव्यू विंडो की स्थिति/आकार/फ़ुलस्क्रीन) RTM में **अंतिम क्लिप पथ के लिए बिल्कुल भी जोड़ी नहीं गई हैं**: RTM का आउटपुट ठीक वही एक फ़ाइल पथ है जो आप देते हैं (`out_path`), और विंडो को `MLWindow(w, h, hidden)` नियंत्रित करता है।

**अपवाद**: `tex_dir` / `text_dir` / `assets_dir` अब भी **मध्यवर्ती उत्पादों** के लिए प्रभावी होते हैं (LaTeX/Typst संकलन निर्देशिका, `Text` का svg, छवि/ऑडियो लुकअप निर्देशिका), और `tex_template` / `tex_template_file` वास्तव में प्रभावी होते हैं (मापन 2026-10-17, नीचे तालिका देखें)।

आप जो चाहें सब कुछ किया जा सकता है, केवल प्रवेश बिंदु बदल गया है — तुलना के लिए इस पृष्ठ के अंत में दिया गया उदाहरण देखें, और पैरामीटर विवरण के लिए [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md) देखें।

## पैरामीटर

### `config` की आउटपुट-पथ कुंजियाँ (चीट-शीट C; अंतिम क्लिप जोड़ी नहीं गई है, मध्यवर्ती उत्पाद `tex_dir` / `text_dir` / `assets_dir` देखते हैं)

**यह क्या करता है**: ManimCE में यह कुंजी-समूह `media/videos/...` और `media/Tex` जैसे निर्देशिका टेम्पलेट जोड़ता है; RTM की **अंतिम क्लिप** इस टेम्पलेट से नहीं गुज़रती — उत्पाद एक ही फ़ाइल है, `out_path` (साथ में एक अस्थायी manim `media/` निर्देशिका जो रिकॉर्डिंग के बाद स्वचालित रूप से साफ़ हो जाती है)।

लेकिन manim की अपनी LaTeX / Text / छवि पाइपलाइन अब भी चल रही है, और वे जिन निर्देशिका कुंजियों को पढ़ते हैं वे अब भी प्रभावी होती हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `media_dir` | `str` | `./media` | अंतिम क्लिप जोड़ी नहीं गई: आउटपुट रूट निर्देशिका टेम्पलेट बेकार है, RTM को सीधे फ़ाइल पथ `out_path` दिया जाता है। लेकिन `tex_dir` / `text_dir` इसकी उपनिर्देशिकाओं को डिफ़ॉल्ट करते हैं, इसलिए इसे बदलने से LaTeX / Text मध्यवर्ती उत्पाद भी स्थानांतरित हो जाते हैं; यह भी ध्यान दें कि क्लीनअप सहायक `util.clear_media()` केवल `<cwd>/media` हटाता है (`real_time_manim/util.py:144-166`) और **`config.media_dir` का अनुसरण नहीं करता** |
| `video_dir` | `str` | `{media_dir}/videos/{module_name}/{quality}` | जोड़ी नहीं गई: ऊपर जैसा ही |
| `sections_dir` | `str` | `{video_dir}/sections` | जोड़ी नहीं गई: अनुभागीय आउटपुट के लिए, दृश्यों में विभाजित करें और उन्हें अलग से रिकॉर्ड करें |
| `images_dir` | `str` | `{media_dir}/images/{module_name}` | जोड़ी नहीं गई |
| `partial_movie_dir` | `str` | `{video_dir}/partial_movie_files/{scene_name}` | जोड़ी नहीं गई: RTM में कोई आंशिक कैश नहीं है और आंशिक मूवी उत्पन्न नहीं करेगा |
| `tex_dir` | `str` | `{media_dir}/Tex` | **मध्यवर्ती उत्पादों के लिए प्रभावी**: LaTeX/Typst संकलन निर्देशिका ठीक `config.get_dir("tex_dir")` है (`manim/utils/tex_file_writing.py:105,202,277`, `manim/utils/typst_file_writing.py:84`); इसे बदलने से `.tex`/`.svg` मध्यवर्ती फ़ाइलें स्थानांतरित हो जाती हैं (मापन 2026-10-17: इसे अस्थायी निर्देशिका पर सेट करने के बाद, `Tex('a + b')` का `.tex`/`.svg` वास्तव में वहाँ पहुँचा); **जो जोड़ा नहीं गया है वह केवल अंतिम क्लिप आउटपुट पथ है** (RTM केवल `out_path` का उपयोग करता है)। डिफ़ॉल्ट रूप से यह `media/` के अंतर्गत है; रिकॉर्डर का `cleanup` इसे कभी नहीं हटाता (LaTeX कैश साफ़ करने के लिए `clear_tex_cache()` का उपयोग करें) |
| `text_dir` | `str` | `{media_dir}/texts` | **मध्यवर्ती उत्पादों के लिए प्रभावी**: `Text` की svg कैश निर्देशिका ठीक `config.get_dir("text_dir")` है (`manim/mobject/text/text_mobject.py:841,1388`; मापन 2026-10-17, `Text('hello rtm')` बदली हुई निर्देशिका में पहुँचा), ऊपर जैसा ही |
| `log_dir` | `str` | `{media_dir}/logs` | जोड़ी नहीं गई: RTM लॉग फ़ाइलें नहीं लिखता, आउटपुट टर्मिनल पर जाता है |
| `assets_dir` | `str` | `./` | **लुकअप निर्देशिका के लिए प्रभावी**: `get_full_raster_image_path` / `get_full_svg_image_path` (`manim/utils/images.py:27-38`, ऑडियो `manim/utils/sounds.py:24` भी इसी प्रकार) `config.get_dir("assets_dir")` को डिफ़ॉल्ट खोज निर्देशिकाओं में से एक मानते हैं — यह पहले आपके दिए सापेक्ष पथ को जैसा है वैसा आज़माता है, फिर `assets_dir` के अंतर्गत उसी नाम की फ़ाइल आज़माता है (मापन 2026-10-17: इसे बदलने के बाद, नई निर्देशिका में उसी नाम का png `ImageMobject` द्वारा पाया जा सका)। **जो जोड़ा नहीं गया है वह केवल अंतिम क्लिप आउटपुट पथ है** |
| `input_file` | `str \| Path` | — | जोड़ी नहीं गई: RTM में "जो स्क्रिप्ट रेंडर हो रही है" की कोई अवधारणा नहीं है |
| `scene_names` | `list[str]` | `[]` | जोड़ी नहीं गई: कौन-सा दृश्य रेंडर करना है = आप अपनी स्क्रिप्ट में कौन-सा `fast_record_scene` कॉल करते हैं |
| `custom_folders` | `str` | `False` | जोड़ी नहीं गई (कस्टम निर्देशिका संरचना `media_dir` के साथ ही विफल हो जाती है) |
| `tex_template` | `TexTemplate` | डिफ़ॉल्ट टेम्पलेट | **वास्तव में प्रभावी**: `config.tex_template` एक वास्तविक `TexTemplate` ऑब्जेक्ट है (मापन 2026-10-17, `type(...) == TexTemplate`, `hasattr(..., "add_to_preamble") == True`), और RTM manim की अपनी LaTeX पाइपलाइन से गुज़रता है (`manim/utils/tex_file_writing.py:56-57,98-99` सीधे `config["tex_template"]` पढ़ता है) — मापन: टेम्पलेट में एक कस्टम टिप्पणी पंक्ति जोड़ने के बाद, लिखा गया `.tex` वह पंक्ति लेकर आया |
| `tex_template_file` | `Path` | `""` | **वास्तव में प्रभावी**: `tex_template` का गेटर तब `TexTemplate.from_file(...)` करता है जब यह कुंजी रिक्त न हो (`manim/_config/utils.py:1811-1820`); इसे सेट करना पूरे टेम्पलेट को बदलने के समान है |
| `plugins` | `list[str]` | `[]` | जोड़ी नहीं गई: प्लगइन manim कमांड लाइन द्वारा लोड होते हैं, और RTM कमांड लाइन से नहीं गुज़रता |
| `log_to_file` | `bool` | `False` | जोड़ी नहीं गई |
| `ffmpeg_loglevel` | `str` | `ERROR` | जोड़ी नहीं गई: RTM स्वयं ffmpeg शुरू करता है (stderr सीधे छोड़ दिया जाता है), यह कुंजी उस तक नहीं पहुँच सकती |
| `notify_outdated_version` | `bool` | `True` | जोड़ी नहीं गई |
| `no_latex_cleanup` | `bool` | `False` | जोड़ी नहीं गई: RTM का `cleanup` केवल इस रन का क्षणिक आउटपुट हटाता है, कभी `media/Tex` नहीं; LaTeX मध्यवर्ती उत्पादों को हटाने के लिए `clear_tex_cache()` का उपयोग करें |
| `preview_command` | `str` | `""` | जोड़ी नहीं गई: रेंडरिंग के बाद, देखने के लिए अपना स्वयं का प्लेयर खोलें |

> नोट:
>
> - सबसे आम गलती: आउटपुट फ़ाइल को `media_dir` टेम्पलेट में "व्यवस्थित" करना और फिर `media/videos/xxx/1080p60/` खोजना — RTM वह पथ उत्पन्न ही नहीं करेगा; फ़ाइल ठीक वहीं है जहाँ आपका `out_path` कहता है (गैर-मौजूद उपनिर्देशिकाएँ स्वचालित रूप से बन जाती हैं)।
> - RTM का `cleanup` केवल इस रन का क्षणिक आउटपुट हटाता है; साझा `media/Tex` और `media/texts` कैश यथावत रहते हैं।

### `config` की विंडो कुंजियाँ (चीट-शीट D, सभी जोड़ी नहीं गई हैं)

**यह क्या करता है**: ManimCE में यह कुंजी-समूह OpenGL प्रीव्यू विंडो को कॉन्फ़िगर करता है (स्थिति, आकार, फ़ुलस्क्रीन, डिबग स्विच); RTM की विंडो `MLWindow(w, h, hidden)` द्वारा बनाई जाती है, और आकार केवल 1920×1080 हो सकता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `enable_gui` | `bool` | `False` | जोड़ी नहीं गई (DearPyGUI नियंत्रण पैनल; RTM में यह नहीं है) |
| `gui_location` | `tuple[int,...]` | `(0,0)` | जोड़ी नहीं गई |
| `fullscreen` | `bool` | `False` | जोड़ी नहीं गई: रिकॉर्ड किया गया आउटपुट सदैव 1920×1080 फ़्रेम होता है, चाहे विंडो फ़ुलस्क्रीन हो या न हो |
| `window_position` | `str` | `UR` | जोड़ी नहीं गई: RTM विंडो की स्थिति प्रबंधित नहीं करता (पॉपअप स्थिति सिस्टम का अनुसरण करती है) |
| `window_size` | `str \| tuple` | `default` | जोड़ी नहीं गई: विंडो आकार = `MLWindow(w, h)` के दो पैरामीटर, और केवल 1920×1080 |
| `window_monitor` | `int` | `0` | जोड़ी नहीं गई (किस मॉनिटर पर रेंडर करना है) |
| `force_window` | `bool` | `False` | जोड़ी नहीं गई: विंडो खोलने के लिए `fast_record_scene(hidden=False)` या `record_scene` का उपयोग करें |
| `enable_wireframe` | `bool` | `False` | जोड़ी नहीं गई (वायरफ़्रेम डिबग) |
| `use_projection_fill_shaders` | `bool` | `False` | जोड़ी नहीं गई (OpenGL शेडर संगतता स्विच; RTM अपनी रेंडर पाइपलाइन का उपयोग करता है) |
| `use_projection_stroke_shaders` | `bool` | `False` | जोड़ी नहीं गई (ऊपर जैसा ही) |
| `media_embed` | `bool \| None` | `False` | जोड़ी नहीं गई (Jupyter एम्बेडेड वीडियो) |
| `media_width` | `str` | `60%` | जोड़ी नहीं गई (ऊपर जैसा ही) |

> नोट: `hidden` RTM विंडो के लिए एकमात्र दृश्यता स्विच है (कंस्ट्रक्टर पैरामीटर या `fast_record_scene(hidden=...)`); यह केवल इस बात को प्रभावित करता है कि **आपके डेस्कटॉप** पर विंडो पॉप अप होती है या नहीं — रिकॉर्ड किया गया वीडियो सामग्री बिल्कुल वही रहती है — इसकी एक क्लिप तुलना है, [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md) में `MLWindow` उदाहरण देखें।

### RTM-पक्षीय तुलना: पथ `out_path` पर जाते हैं, विंडो `MLWindow` पर जाती है

| आप क्या करना चाहते हैं | RTM में उपयोग करें | देखें |
| --- | --- | --- |
| आउटपुट फ़ाइल निर्दिष्ट करें | `fast_record_scene(..., out_path="my.mp4")` | [05](05-RTM-Record-and-Window-Options.md) में `out_path` उदाहरण |
| उपनिर्देशिका में आउटपुट | `out_path="clips/my.mp4"` (निर्देशिका स्वचालित रूप से बनाई जाती है) | ऊपर जैसा ही |
| विंडो आकार | `MLWindow(w, h)` (केवल 1920×1080) | [05](05-RTM-Record-and-Window-Options.md) में `MLWindow` उदाहरण |
| विंडो दृश्यता | `fast_record_scene(..., hidden=...)` | ऊपर जैसा ही |
| रेंडर करते समय देखें / लाइव रिकॉर्डिंग | `record_scene(...)` | [05](05-RTM-Record-and-Window-Options.md) में `record_scene` उदाहरण |
| manim अस्थायी निर्देशिका रखें | `fast_record_scene(..., cleanup=False)` | [05](05-RTM-Record-and-Window-Options.md) |

#### उदाहरण: config -> RTM तुलना

यह उदाहरण किसी एकल पैरामीटर को प्रदर्शित नहीं करता; बल्कि यह ऊपर की दोनों तालिकाओं के "कौन प्रभारी है" संबंध को स्क्रीन पर एनिमेट करता है: `config` कुंजी के लिए एक पंक्ति, RTM के वास्तविक प्रवेश बिंदु के लिए एक पंक्ति।

```python
from real_time_manim import Scene, Text, VGroup, ORANGE, GREY_B, UP, DOWN, LEFT, Write, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ConfigToRtmDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # create an RTM window
        win.scene = self   # bind the manim window named "self" to the RTM window named "win"
        title = Text("config  ->  RTM", font_size=42, color=ORANGE).to_edge(UP, buff=0.7)   # title line
        rows = VGroup(
            Text("media_dir / video_dir  ->  out_path = my.mp4", font_size=30, color=GREY_B),
            Text("window_size / window_position  ->  MLWindow(w, h)", font_size=30, color=GREY_B),
            Text("fullscreen / force_window  ->  hidden", font_size=30, color=GREY_B),
            Text("preview  ->  hidden=False", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(title, DOWN, buff=0.7)   # lay out the four rows
        self.add(title)   # put the title into the scene
        win.play(Write(title), run_time=0.7)   # write the title
        for row in rows:   # bring the correspondence rows onto the screen one by one
            win.play(FadeIn(row, shift=UP * 0.15), run_time=0.4)   # fade in one row
        win.play(Wait(0.5))   # wait for 0.5s
        win.close()   # close the RTM window
```

यह कोड क्या करता है: यह पहले "config -> RTM" शीर्षक लिखता है, फिर चारों तुलना पंक्तियों को एक-एक करके फ़ेड इन करता है:

- निर्देशिका टेम्पलेट `out_path` बन जाते हैं;
- विंडो आकार/स्थिति `MLWindow(w, h)` बन जाती है;
- फ़ुलस्क्रीन/बलपूर्वक-विंडो-खोलना `hidden` बन जाता है;
- रेंडर के बाद प्रीव्यू `hidden=False` बन जाता है।

अंत में यह 0.5s प्रतीक्षा करता है और रुक जाता है। वीडियो इस पृष्ठ का संक्षिप्त संस्करण है: बाईं ओर की `config` कुंजियाँ सभी जोड़ी नहीं गई हैं, और दाईं ओर RTM का वास्तविक प्रवेश बिंदु है।

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/03-Paths-and-Windows-config_to_rtm.mp4" controls width="560"></video>

> नोट: जब आपको तुलना याद न रहे, तो एक वाक्य पर्याप्त है — "पथ = `out_path`, विंडो = `MLWindow`, बाकी config कुंजियों को अस्तित्वहीन मानें"।
>
> RTM का `cleanup` केवल इस रन का क्षणिक आउटपुट हटाता है; `media/Tex` और `media/texts` बचे रहते हैं, इसलिए कैश रेंडर के बीच काम करते रहते हैं।

दोनों इंजन पिक्सेल-दर-पिक्सेल एक समान हैं (168 फ़्रेम / 2.80s); इस पृष्ठ की प्रत्येक `config` कुंजी का स्क्रीन पर कोई प्रभाव नहीं है, और क्लिप उत्पन्न करने वाली एकमात्र चीज़ यही तुलना एनिमेशन है।

---

इन्हें भी देखें: [01-Quality-and-Output](01-Quality-and-Output.md) | [02-Frame-and-Coordinates](02-Frame-and-Coordinates.md) | [04-ManimCE-CLI-Cheat-Sheet](04-ManimCE-CLI-Cheat-Sheet.md) | [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md)