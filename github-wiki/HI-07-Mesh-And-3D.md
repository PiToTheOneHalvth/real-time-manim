> [English](07-Mesh-And-3D) · [简体中文](ZH-07-Mesh-And-3D) · [繁體中文](TW-07-Mesh-And-3D) · [日本語](JA-07-Mesh-And-3D) · [한국어](KO-07-Mesh-And-3D) · **हिन्दी** · [Español](ES-07-Mesh-And-3D) · [Português](PT-07-Mesh-And-3D) · [Français](FR-07-Mesh-And-3D) · [Deutsch](DE-07-Mesh-And-3D) · [Русский](RU-07-Mesh-And-3D)

# 07 mesh और 3D

## mesh क्यों

painter एक 2D pipeline है जो सबमिट-क्रम में ढँकता जाता है। आपस में काटती सतह, अपने ही किनारे को पार करती rim, या समतलीय grid सेलों के लिए — सिर्फ़ sorting से यह तय नहीं होता कि पिक्सेल-वार आगे क्या है। RTM का mesh मार्ग ज्यामिति GPU के depth buffer के हवाले कर देता है:

```text
mesh (गहराई-लेखन)
  ↓
painter (गहराई-जाँच, लेखन नहीं)
  ↓
टेक्स्ट / छवियाँ / 2D ओवरले
```

## MeshBatch रखने के दो तरीके

### स्पष्ट quads

```python
batch = MeshBatch()
batch.append(quads, colors)
```

- `quads`: `(Q, 4, 3)`, चों किनारों की world-space स्थितियाँ;
- `colors`: `(Q, 4, 4)`, किनारे-वार RGBA।

### अद्वितीय vertices + indices

```python
batch = MeshBatch()
batch.append_indexed(vertices, quads, colors)
```

- `vertices`: `(N, 3)` अद्वितीय vertices;
- `quads`: `(Q, 4)` पूर्णांक indices;
- साझा किनारे एक ही बार project होते हैं, फिर प्रति-quad इकट्ठे होते हैं।

`MeshBatch.from_surface(surface)` सादे `Surface` को indexed batch में बेक करता है; `MeshMobject.from_surface(...)` mesh को दृश्य का mobject बना देता है, इसलिए `shift/rotate/scale/.animate` उसे सचमुच हिलाते हैं।

**घनी `Surface` तेज़ रास्ता (2.0.14):** घनी `Surface` roots को `window/fast_surface.py` (`AddMesh`) GPU-batch कर सकता है, और rigid `Rotate` एक सतत face array अपडेट करता है (`manim/animation/rotation.py`); non-rigid/कस्टम paths सामान्य Transform रखते हैं।

## native indexed सबमिशन

मौजूदा native मार्ग प्रति quad **4 vertices + 6 uint32 indices** सबमिट करता है:

```text
AddMeshIndexed(vertex_count, x,y,z,rgba, index_count, indices)
```

पुराना मार्ग 6 फैलाए हुए vertices सबमिट करता था; indexing दोहराव हटाती है और धारिता इतनी बढ़ा देती है:

- `MAX_MESH_VERTS = 524,288`
- indexed मार्ग: `131,072` quads
- पुराना छह-vertex fallback: `87,381` quads

`MeshGroup(*batches)` / `win.set_mesh([a, b])` स्वतंत्र batches को फ़्रेम के एकल native mesh में मिला देते हैं; सूची का क्रम ही ड्रॉ क्रम। मालिकी और क्रम बदलते हैं, कुल धारिता नहीं।

## कई mesh और दृश्य

- `win.set_mesh(batch)`: स्पष्ट frame-level mesh, दृश्य के transforms का पीछा नहीं करता।
- `MeshMobject`: दृश्य का mobject; `sync` हर `MeshMobject` (नेस्टेड भी) उठाकर स्पष्ट batches के साथ फ़्रेम के एकल mesh में मिला देता है।
- `MeshGroup`: कई batches का समेकन; हर batch फिर भी अपना array स्वतंत्र अपडेट कर सकता है।

## प्रकाशित mesh

दो परस्पर-असाध्य रास्ते:

### CPU बेकिंग

```python
MeshMobject.from_surface(surf, shade=True)
```

- ManimCE की दो-पक्षीय शेडिंग किनारे-वार रंगों में बेक हो जाती है;
- ज्यामिति हिले और वैश्विक प्रकाश-स्रोत बदले तो दोबारा छायांकन;
- `win.set_mesh_light` पर निर्भर नहीं।

### GPU प्रकाश

```python
MeshBatch.from_surface(surf, lit=True)
# या MeshBatch(lit=True).append(quads, colors)
win.set_mesh_light(ambient=0.3, diffuse=0.8, specular=0.25, shininess=24)
```

- vertices normals साथ ले जाते हैं: `x,y,z,nx,ny,nz,r,g,b,a`;
- fragment स्टेज में Lambert + Blinn-Phong;
- `ambient=1, diffuse=0, specular=0` बिना-प्रकाश आउटपुट से पिक्सेल-वार समान;
- `append_indexed(normals=...)` vertex-वार मुलायम normals `(N,3)` और किनारा-वार फलकीय normals `(Q,4,3)` दोनों स्वीकारता है।

## painter की गहराई

टेक्स्ट, गणित और छवियाँ डिफ़ॉल्ट में सदा सबसे ऊपर। 3D प्रिमिटिव को mesh से ढँकवाना हो तो:

```python
label.set_shade_in_3d(True)
img.set_shade_in_3d(True)
```

उसकी ड्रॉ-यूनिट की गहराई mesh की `[0,1]` सीमा में map होकर गहराई-जाँच में शामिल हो जाती है; चिह्नित न की गई 2D सामग्री की गहराई 0 रहती है और ओवरले सेमैंटिक्स बरकरार।

## स्वचालित गहराई

`RTM_AUTO_DEPTH=1` पर `depth_mesh.py` "अपारदर्शी, एकसमान-रंगित, बिना-दिखाई-stroke" वाली `Surface` जड़ों को गहराई-चैनल में मोड़ने की कोशिश करता है; एक भी शर्त छूटे तो पूरा फ़्रेम painter पर लौट आता है, ताकि वस्तुओं-के-बीच का क्रम न बिगड़े।

## सीमाएँ

- केवल quads; त्रिभुज के लिए degenerate quad (दो कोने एक ही) बनाओ या `from_surface` से जाओ।
- पिक्सेल-वार पारदर्शिता-सॉर्ट नहीं; समतलीय अर्धपारदर्शी फलक सबमिट-क्रम में रंगते हैं।
- प्रति फ़्रेम एकल native mesh; धारिता पार होने पर `append` `ValueError` फेंकता है, और सार्वजनिक arrays पर सीधे लेखन कोरे-quad काटकर एक ही `RuntimeWarning` देता है।
- `MeshGroup` की प्रति-batch मालिकी frame बजट नहीं बदलती; कुल अभी भी `131,072` quads पर सीमा।
- `lit=True` और `shade=True` एक ही mesh पर नहीं चलते।

## मुख्य फ़ाइलें

- `real_time_manim/mesh.py`: `MeshBatch`, `MeshGroup`, `from_surface`, indexed/प्रकाश निर्माण
- `real_time_manim/mesh_mobject.py`: `MeshMobject`, दृश्य-transforms
- `real_time_manim/window/depth_mesh.py`: `RTM_AUTO_DEPTH`
- `real_time_manim/window/fast_surface.py`: घनी Surface GPU batch + तेज़ rigid Rotate
- `native/vulkan_draw.c`, `native/platform.c`: `AddMesh*` और lit pipeline
