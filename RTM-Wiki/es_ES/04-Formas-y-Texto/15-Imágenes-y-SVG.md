# Imágenes y SVG

Las clases de entrada para colocar fotos de mapa de bits y archivos vectoriales SVG en una escena. Un ejemplo por clase, y cada ejemplo cambia una vez cada uno de los **parámetros rellenables** de esa clase (`ImageMobjectFromCamera` y `VMobjectFromSVGPath` solían ser "no grabados por separado" y ahora se han añadido).

> **Tres trampas fáciles (todas verificadas en los ejemplos, idénticas en ambos motores)**
> 1. El nombre de la clase es **`ImageMobject`** (`m` minúscula), no el `ImageMObject` de documentación antigua; `real_time_manim` exporta `ImageMobject`, `ImageMobjectFromCamera`, `SVGMobject`, `VMobjectFromSVGPath` y `Camera` en el nivel superior; `AbstractImageMobject` **no** está en el nivel superior y hay que importarlo desde `manim.mobject.types.image_mobject` (normalmente no se construye directamente).
> 2. `SVGMobject(..., svg_default={...})` es la tabla de estilos por defecto **completa**: todas las claves deben estar presentes (`color` / `fill_color` / `fill_opacity` / `stroke_color` / `stroke_opacity` / `stroke_width` / `opacity`), y si falta una clave se obtiene `KeyError: 'color'`.
> 3. `VMobjectFromSVGPath(path_obj, ...)` quiere un **`svgelements.Path` ya analizado** (`se.Path("M 0 0 L 2 0 L 2 2 Z")`); pasar directamente una cadena `d` lanza `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` — el `str` escrito en la tabla antigua de la página es incorrecto.

## Parámetros

### `ImageMobject`

```python
def __init__(self, filename_or_array: StrPath | np.ndarray, scale_to_resolution: int = 1080, invert: bool = False, image_mode: str = "RGBA", **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `filename_or_array` | `str \| Path \| np.ndarray` | requerido | ruta de la imagen (png/jpg…) o un arreglo de píxeles; el ejemplo usa `../../en_US/04-Shapes-and-Text/assets/demo_photo.png` |
| `scale_to_resolution` | `int` | `1080` | altura de resolución objetivo a la que se escala la imagen; ajústela a `120` con `NEAREST` y se pixela claramente |
| `invert` | `bool` | `False` | inversión de color (común en escaneos/imágenes con fondo oscuro) |
| `image_mode` | `str` | `'RGBA'` | modo de píxeles (`'RGBA'` con canal alfa, `'RGB'` sin él) |

Métodos: `set_opacity(alpha)`, `get_pixel_array()` (devuelve un arreglo `uint8` de forma `(H, W, 4)`), `set_resampling_algorithm(algorithm)`.

#### Ejemplo: por defecto / baja resolución + NEAREST / `invert` / `set_opacity` + `image_mode` / lectura del arreglo de píxeles

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("15-ImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título
        photo = os.path.join(ASSETS, "demo_photo.png")   # el parámetro "filename_or_array": la ruta de la imagen

        # —— por defecto: scale_to_resolution=1080 ——
        a = ImageMobject(photo).scale_to_fit_width(3.6).move_to([-4.4, 0.9, 0])
        cap = Text("default", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.3)
        win.play(FadeIn(a), FadeIn(cap), run_time=1.0)

        # —— scale_to_resolution reducido + remuestreo NEAREST: pixelación ——
        b = ImageMobject(photo, scale_to_resolution=120)   # el parámetro "scale_to_resolution"
        b.set_resampling_algorithm(Image.Resampling.NEAREST)   # el método "set_resampling_algorithm"
        b.scale_to_fit_width(3.6).move_to([0, 0.9, 0])
        cap2 = Text("scale_to_resolution=120 + NEAREST", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.3)
        win.play(FadeIn(b), FadeIn(cap2), run_time=1.0)

        # —— invert=True: invertir los colores ——
        c = ImageMobject(photo, invert=True).scale_to_fit_width(3.6).move_to([4.4, 0.9, 0])   # the "invert" parameter
        cap3 = Text("invert=True", font_size=18, color=GREY_B).next_to(c, DOWN, buff=0.3)
        win.play(FadeIn(c), FadeIn(cap3), run_time=1.0)

        # —— set_opacity + image_mode: superponer semitransparentemente sobre otra ——
        d = ImageMobject(photo, image_mode="RGB").scale_to_fit_width(3.0).move_to([-1.4, -1.9, 0])   # the "image_mode" parameter
        e = ImageMobject(photo).scale_to_fit_width(3.0).move_to([-0.2, -1.9, 0])   # the one underneath
        d.set_opacity(0.5)   # el método "set_opacity(alpha)"
        cap4 = Text("set_opacity(0.5)  image_mode='RGB'", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.3)
        win.play(FadeIn(e), FadeIn(d), FadeIn(cap4), run_time=1.2)

        # —— get_pixel_array: imprimir la forma del arreglo de píxeles como lectura ——
        arr = d.get_pixel_array()   # el método "get_pixel_array()"
        cap5 = Text("pixel_array %s %s" % (arr.shape, arr.dtype),
                    font_size=18, color=GREY_B).next_to(e, DOWN, buff=1.0)
        win.play(FadeIn(cap5), run_time=0.9)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 2: ImageMobjectFromCamera —— usar la imagen de la cámara como imagen
```

Qué hace este código: el mismo archivo renderizado cinco veces.

- El primero usa el valor por defecto (`scale_to_resolution=1080`).
- El segundo reduce la resolución a 120 y cambia el algoritmo de remuestreo a `NEAREST`, lo que parece mosaico al ampliarlo.
- El tercero es `invert=True`, invirtiendo todos los colores.
- El cuarto es `image_mode='RGB'` con `set_opacity(0.5)`, superpuesto semitransparentemente sobre otra copia de la misma imagen, de modo que se ve la de debajo a través.
- Por último, la forma y el dtype de `get_pixel_array()` se imprimen como lecturas.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-image.mp4" controls width="560"></video>

> Nota: `scale_to_resolution` decide "cuánto se reducen los píxeles al cargar", mientras que el tamaño con el que la imagen aparece en pantalla lo decide `.scale()`/`.set(height=…)`; el mosaico solo se ve cuando ambos son pequeños, así que el ejemplo reduce deliberadamente ambas direcciones.

### `ImageMobjectFromCamera`

```python
def __init__(self, camera: MovingCamera, default_display_frame_config: dict | None = None, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `camera` | `Camera` | requerido | la cámara de origen; en una escena es `self.camera`, y primero debe usar `capture_mobject(...)` para capturar la imagen en `pixel_array` antes de que haya contenido |
| `default_display_frame_config` | `dict \| None` | `{"stroke_width": 3, "stroke_color": WHITE, "buff": 0}` | el estilo por defecto del marco exterior; el ejemplo da un marco grueso amarillo `{"stroke_width": 6, "stroke_color": YELLOW, "buff": 0}` |

Métodos: `add_display_frame(**kwargs)` (añadir/cambiar el marco exterior después; los kwargs sobrescriben `default_display_frame_config`), `get_pixel_array()`.

#### Ejemplo: `capture_mobject` + el marco del constructor + `add_display_frame`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageFromCameraDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("15-ImageMobjectFromCamera", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— colocar primero algunos objetos en la escena y luego "fotografiarlos" con la cámara ——
        sq = Square(side_length=1.5, color=BLUE).move_to([-2.4, 1.4, 0])
        tri = Triangle(color=GREEN).scale(0.9).move_to([0.4, 1.4, 0])
        dot = Dot([2.6, 1.4, 0], color=ORANGE, radius=0.35)
        win.play(Create(sq), Create(tri), FadeIn(dot), run_time=1.0)
        self.camera.capture_mobject(VGroup(sq, tri, dot))   # dibujar estos tres objetos en el arreglo de píxeles de la cámara

        # —— default_display_frame_config: especificar el estilo del marco al construir ——
        img = ImageMobjectFromCamera(self.camera,
                                     default_display_frame_config={"stroke_width": 6, "stroke_color": YELLOW, "buff": 0})   # los parámetros "camera / default_display_frame_config"
        img.set(height=2.4).move_to([-3.6, -1.3, 0])
        win.play(FadeIn(img), run_time=1.3)   # el marco es grueso y amarillo

        # —— add_display_frame: añadir el marco después (puede sobrescribir el estilo) ——
        img2 = ImageMobjectFromCamera(self.camera)   # el parámetro "camera"
        img2.set(height=2.4).move_to([0.8, -1.3, 0])
        img2.add_display_frame(stroke_color=TEAL, buff=0.1)   # el método "add_display_frame(**kwargs)"
        win.play(FadeIn(img2), run_time=1.3)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 3: AbstractImageMobject —— los tres métodos del arreglo de píxeles ===
```

Qué hace este código: primero coloca tres objetos en la escena (un cuadrado, un triángulo, un punto) y usa `self.camera.capture_mobject(...)` para "fotografiarlos" en la cámara. Después, la misma imagen de la cámara se convierte en dos objetos de imagen: al de la izquierda se le da un marco grueso amarillo al construirlo (`default_display_frame_config`), y el de la derecha usa el marco por defecto y luego `add_display_frame(stroke_color=TEAL, buff=0.1)` lo cambia a un marco verde azulado después.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-imagefromcamera.mp4" controls width="560"></video>

> Nota: toma el `pixel_array` de la cámara en ese **momento**, así que el orden es "colocar los objetos → `capture_mobject` → luego construir el objeto de imagen"; cambiar la escena después no vuelve a escribir en esta imagen (es una instantánea estática).

### `AbstractImageMobject`

```python
def __init__(self, scale_to_resolution: int, pixel_array_dtype: str = "uint8", resampling_algorithm: Resampling = Resampling.BICUBIC, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `scale_to_resolution` | `int` | requerido | altura de resolución objetivo (la clase concreta `ImageMobject` rellena `1080` por usted) |
| `pixel_array_dtype` | `str` | `'uint8'` | tipo del arreglo de píxeles; el ejemplo escribe `"uint8"` y lo imprime como lectura |
| `resampling_algorithm` | `Resampling` | `BICUBIC` | el algoritmo de remuestreo usado al escalar; el ejemplo compara `Image.Resampling.BICUBIC` con `NEAREST` |

**No la construya directamente** (es una clase base abstracta y tampoco se exporta en el nivel superior): cuando le interesen el arreglo de píxeles y el remuestreo, use sus métodos — `get_pixel_array()`, `set_resampling_algorithm(...)`, `set_color(...)`.

#### Ejemplo: `NEAREST` + `set_color` + una comparación con `BICUBIC`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AbstractImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("15-AbstractImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título
        photo = os.path.join(ASSETS, "demo_photo.png")

        # —— una clase base abstracta no se construye directamente: tome una instancia concreta y use sus métodos ——
        img = ImageMobject(photo, scale_to_resolution=200, pixel_array_dtype="uint8")   # los parámetros "scale_to_resolution / pixel_array_dtype"
        img.set_resampling_algorithm(Image.Resampling.NEAREST)   # el método "set_resampling_algorithm"
        img.scale_to_fit_width(4.6).move_to([-3.4, 0.4, 0])   #fit to width: native width is pixels/100; scale(1.3) floods the screen
        arr = img.get_pixel_array()   # el método "get_pixel_array()"
        cap = Text("dtype=%s shape=%s" % (arr.dtype, arr.shape),
                   font_size=18, color=GREY_B).next_to(img, DOWN, buff=0.35)
        win.play(FadeIn(img), FadeIn(cap), run_time=1.2)

        # —— set_color: teñir todo el conjunto ——
        img.set_color(RED)   # el método "set_color(color)"
        cap2 = Text("set_color(RED)", font_size=18, color=GREY_B).next_to(cap, DOWN, buff=0.2)
        win.play(FadeIn(cap2), run_time=0.9)

        # —— la misma imagen con un algoritmo de remuestreo diferente (BICUBIC): bordes más suaves ——
        img2 = ImageMobject(photo, scale_to_resolution=200, resampling_algorithm=Image.Resampling.BICUBIC)   # el parámetro "resampling_algorithm"
        img2.set(height=img.height).move_to([2.6, 0.4, 0])
        cap3 = Text("resampling=BICUBIC", font_size=18, color=GREY_B).next_to(img2, DOWN, buff=0.35)
        win.play(FadeIn(img2), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 4: SVGMobject —— archivos vectoriales ===============================
```

Qué hace este código: usa una instancia de `ImageMobject` para demostrar la interfaz de la clase base.

- Primero se dan `scale_to_resolution=200` y `pixel_array_dtype="uint8"`, con remuestreo `NEAREST`, y se leen una vez el tipo de dato y la forma de `get_pixel_array()` y se imprimen debajo.
- Luego `set_color(RED)` tiñe toda la imagen.
- A la derecha se coloca la misma imagen pero con `resampling_algorithm=BICUBIC`, y sus bordes son más suaves que los de la izquierda.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-abstractimage.mp4" controls width="560"></video>

> Nota: `set_color()` "tiñe con una capa de color" toda la imagen (una multiplicación), no reemplaza la paleta; para fundidos de entrada/salida, `set_opacity()` es más natural.

### `SVGMobject`

```python
def __init__(self, file_name: str | Path | None = None, should_center: bool = True, height: float | None = 2, width: float | None = None, color: ManimColor | None = None, opacity: float | None = None, fill_color: ManimColor | None = None, fill_opacity: float | None = None, stroke_color: ManimColor | None = None, stroke_opacity: float | None = None, stroke_width: float | None = None, svg_default: dict | None = None, path_string_config: dict | None = None, use_svg_cache: bool = True, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `file_name` | `str \| Path \| None` | `None` | ruta del archivo SVG (el ejemplo usa `../../en_US/04-Shapes-and-Text/assets/demo_icon.svg`) |
| `should_center` | `bool` | `True` | si se mueve la forma al origen y se centra; `False` mantiene el origen de coordenadas en el archivo |
| `height` | `float \| None` | `2` | la altura tras la carga (el ejemplo usa `1.1`, `1.5`) |
| `width` | `float \| None` | `None` | escalar por anchura (elija uno de `height` y `width`; el ejemplo usa `2.2`) |
| `color` | `ManimColor \| None` | `None` | un único color para todo (cambian tanto el relleno como el trazo); el ejemplo usa `WHITE` |
| `opacity` | `float \| None` | `None` | opacidad global; el ejemplo usa `0.6` |
| `fill_color` | `ManimColor \| None` | `None` | color de relleno; el ejemplo usa `TEAL` |
| `fill_opacity` | `float \| None` | `None` | opacidad de relleno; el ejemplo usa `0.8` |
| `stroke_color` | `ManimColor \| None` | `None` | color del trazo; el ejemplo usa `ORANGE` |
| `stroke_opacity` | `float \| None` | `None` | opacidad del trazo; el ejemplo usa `1.0` |
| `stroke_width` | `float \| None` | `None` | grosor del trazo; el ejemplo usa `8` |
| `svg_default` | `dict \| None` | `None` | la tabla de estilos por defecto **completa** (todas las claves deben estar presentes; de lo contrario, `KeyError: 'color'`); normalmente los parámetros `fill_*`/`stroke_*` anteriores son más sencillos |
| `path_string_config` | `dict \| None` | `None` | la config pasada al análisis de cada ruta (p. ej. `{"long_lines": True}`) |
| `use_svg_cache` | `bool` | `True` | reutilizar la caché de análisis para el mismo archivo; desactívelo al comparar dibujos |

Devuelve un `SVGMobject` (sus subobjetos son las rutas individuales, y cada una de ellas puede cambiar de color/animarse); `Text` en sí mismo es una subclase de este.

#### Ejemplo: por defecto / `height` + `color` / `width` / `should_center` / el conjunto de relleno y trazo / `svg_default` / cambiar el color ruta por ruta

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("15-SVGMobject", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título
        icon_path = os.path.join(ASSETS, "demo_icon.svg")   # el parámetro "file_name"

        # —— por defecto: height=2, should_center=True ——
        i1 = SVGMobject(icon_path).move_to([-5.4, 0.9, 0])
        win.play(FadeIn(i1), FadeIn(Text("default", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.2)), run_time=1.0)

        # —— height / color: solo cambiar la altura y unificar el color ——
        i2 = SVGMobject(icon_path, height=1.1, color=WHITE).move_to([-2.8, 0.9, 0])   # los parámetros "height / color"
        win.play(FadeIn(i2), FadeIn(Text("height=1.1 color=WHITE", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.2)), run_time=1.0)

        # —— width: escalar por anchura (elegir uno de height y width) ——
        i3 = SVGMobject(icon_path, width=2.2).move_to([0.2, 0.9, 0])   # el parámetro "width"
        win.play(FadeIn(i3), FadeIn(Text("width=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.2)), run_time=1.0)

        # —— should_center=False: ya no se centra (el origen permanece en el origen del archivo) ——
        i4 = SVGMobject(icon_path, height=1.1, should_center=False).move_to([2.6, 0.9, 0])   # el parámetro "should_center"
        win.play(FadeIn(i4), FadeIn(Text("should_center=False", font_size=18, color=GREY_B).next_to(i4, DOWN, buff=0.2)), run_time=1.0)

        # —— el conjunto de relleno/trazo + opacidad ——
        i5 = SVGMobject(icon_path, height=1.5, opacity=0.6, fill_color=TEAL, fill_opacity=0.8,
                        stroke_color=ORANGE, stroke_opacity=1.0, stroke_width=8,
                        use_svg_cache=False).move_to([-4.6, -2.0, 0])   # los parámetros "opacity / fill_* / stroke_* / use_svg_cache"
        win.play(FadeIn(i5), FadeIn(Text("fill/stroke set", font_size=18, color=GREY_B).next_to(i5, DOWN, buff=0.2)), run_time=0.6)

        # —— svg_default / path_string_config: sobrescribir los estilos por defecto dentro del archivo ——
        # svg_default es la tabla de estilos por defecto **completa** (todas las claves deben estar presentes; si falta una, es un KeyError)
        i6 = SVGMobject(icon_path, height=1.5,
                        svg_default={"color": None, "fill_color": RED, "fill_opacity": 1.0,
                                     "stroke_color": YELLOW, "stroke_opacity": 1.0,
                                     "stroke_width": 6, "opacity": None},
                        path_string_config={"long_lines": True}).move_to([-1.4, -2.0, 0])   # los parámetros "svg_default / path_string_config"
        win.play(FadeIn(i6), FadeIn(Text("svg_default={full style table}", font_size=18, color=GREY_B).next_to(i6, DOWN, buff=0.2)), run_time=0.6)

        # —— los subobjetos son las rutas individuales: puede cambiarles el color uno por uno ——
        i7 = SVGMobject(icon_path, height=1.5).move_to([2.2, -2.0, 0])
        i7[0].set_color(PURPLE)   # la primera ruta (la estrella)
        i7[1].set_color(GREEN)   # la segunda ruta (el círculo)
        win.play(FadeIn(i7), FadeIn(Text("i7[0] / i7[1] recoloured", font_size=18, color=GREY_B).next_to(i7, DOWN, buff=0.2)), run_time=0.6)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM


# ===== Ejemplo 5: VMobjectFromSVGPath —— datos de ruta a mano =================
```

Qué hace este código: siete tomas del mismo icono.

- Por defecto: altura 2, centrado.
- `height=1.1` más `color=WHITE`.
- `width=2.2`.
- `should_center=False`: se puede ver que no se mueve de vuelta al origen.
- `opacity` + `fill_color/fill_opacity` + `stroke_color/stroke_opacity/stroke_width` dados juntos, con `use_svg_cache=False`.
- `svg_default` recibe una tabla de estilos completa (relleno rojo, trazo amarillo), junto con `path_string_config`.
- Por último, `i7[0]` (la estrella) e `i7[1]` (el círculo) se tiñen de púrpura y verde, lo que demuestra que los subobjetos son las rutas individuales.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svg.mp4" controls width="560"></video>

> Nota: `color` sobrescribe tanto el relleno como el trazo, así que si quiere relleno y trazo de colores diferentes, no use `color`, use `fill_color` + `stroke_color`; una vez que se da `svg_default`, este **reemplaza** todo el conjunto de estilos por defecto (no se fusiona), y por eso el ejemplo escribe las siete claves.

### `VMobjectFromSVGPath`

```python
def __init__(self, path_obj: svgelements.Path, long_lines: bool = False, should_subdivide_sharp_curves: bool = False, should_remove_null_curves: bool = False, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `path_obj` | `svgelements.Path` | requerido | un objeto de ruta **ya analizado**: `se.Path("M 0 0 L 2 0 L 2 2 Z")`; pasar un `str` lanza `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` |
| `long_lines` | `bool` | `False` | cómo se dividen los segmentos rectos largos (el ejemplo compara `True`) |
| `should_subdivide_sharp_curves` | `bool` | `False` | subdividir en esquinas pronunciadas (el ejemplo usa `True`) |
| `should_remove_null_curves` | `bool` | `False` | eliminar segmentos de longitud cero (el ejemplo usa `True`; se introducen deliberadamente dos puntos duplicados en la ruta) |

Cada hoja de glifo de `Text` / `MathTex` es un objeto de este tipo (así que, de hecho, se renderiza de forma rutinaria todo el tiempo); solo necesita construir uno usted mismo cuando "tiene únicamente los datos `d` a mano y ningún archivo SVG".

#### Ejemplo: un triángulo / `long_lines` / los tres conmutadores / una `d` copiada de un archivo SVG

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("15-VMobjectFromSVGPath", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— path_obj debe ser un svgelements.Path ya analizado (pasar una cadena directamente lanza una excepción) ——
        tri = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 Z"), color=TEAL).move_to([-4.4, 1.0, 0])   # el parámetro "path_obj"
        win.play(Create(tri), FadeIn(Text("se.Path(\"M 0 0 L 2 0 L 2 2 Z\")", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.25)), run_time=1.2)

        # —— long_lines: cómo se dividen los segmentos rectos largos ——
        curve = VMobjectFromSVGPath(se.Path("M 0 0 C 1 0 2 1 2 2 L 5 2 Z"),
                                    long_lines=True, color=GOLD).move_to([-0.9, 1.0, 0])   # el parámetro "long_lines"
        win.play(Create(curve), FadeIn(Text("long_lines=True", font_size=18, color=GREY_B).next_to(curve, DOWN, buff=0.25)), run_time=1.2)

        # —— should_subdivide_sharp_curves: subdividir en esquinas pronunciadas ——
        sharp = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 L 0 2 Z"),
                                    should_subdivide_sharp_curves=True, color=ORANGE).move_to([2.8, 1.0, 0])   # el parámetro "should_subdivide_sharp_curves"
        win.play(Create(sharp), FadeIn(Text("should_subdivide_sharp_curves=True", font_size=18, color=GREY_B).next_to(sharp, DOWN, buff=0.25)), run_time=1.2)

        # —— should_remove_null_curves: descartar segmentos de longitud cero ——
        nulls = VMobjectFromSVGPath(se.Path("M 0 0 L 0 0 L 2 0 L 2 0 L 2 2 Z"),
                                    should_remove_null_curves=True, color=PURPLE).move_to([-3.0, -2.0, 0])   # el parámetro "should_remove_null_curves"
        win.play(Create(nulls), FadeIn(Text("should_remove_null_curves=True", font_size=18, color=GREY_B).next_to(nulls, DOWN, buff=0.25)), run_time=1.2)

        # —— una d copiada de un archivo SVG se puede usar de la misma manera ——
        star = VMobjectFromSVGPath(se.Path("M 60 8 L 74 45 L 114 45 L 82 68 L 94 106 L 60 82 L 26 106 L 38 68 L 6 45 L 46 45 Z"),
                                   color=YELLOW).scale(0.02).move_to([1.2, -2.0, 0])
        win.play(Create(star), FadeIn(Text("d copied from demo_icon.svg", font_size=18, color=GREY_B).next_to(star, DOWN, buff=0.25)), run_time=0.6)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: se pasan cuatro cadenas `d` a `se.Path(...)` para analizarlas y luego se alimentan a `VMobjectFromSVGPath`.

- Triángulo: el uso más básico.
- Una ruta con una curva: combinada con `long_lines=True`.
- Cuadrado: combinado con `should_subdivide_sharp_curves=True`.
- Una ruta con puntos duplicados: combinada con `should_remove_null_curves=True`.

Por último, la `d` de la estrella se copia de `demo_icon.svg` y se dibuja de la misma manera.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svgpath.mp4" controls width="560"></video>

> Nota: los comentarios sobre los tres conmutadores `long_lines` / `should_subdivide_sharp_curves` / `should_remove_null_curves` dicen "solo efectivos con el renderizador OpenGL"; en rutas que no son OpenGL, pasarlos **no** lanza un error, la forma simplemente no cambia, y el ejemplo los dibuja todos para facilitar la comparación.

---

Véase también: [Text](08-Text.md) · [Llaves](16-Anotaciones-con-llaves.md) · [Contenedores y agrupación](06-Contenedores-VGroup-y-agrupación.md)
