# Camera (la cámara base de Cairo)

La cámara base que hace el trabajo silencioso detrás de cada escena: RTM la construye por usted a partir de la ventana, y casi nunca la construirá a mano. En el uso cotidiano solo tres cosas son realmente utilizables: el color de fondo, la prueba `is_in_frame` y el orden de dibujo `use_z_index`.

Los parámetros restantes del constructor, y la mitad de la API dedicada a "leer píxeles / capturar fotogramas a mano", pertenecen a la tubería de píxeles de Cairo — RTM renderiza con Vulkan y no tiene conexión con ellos (marcados más abajo).

## Parámetros

### class Camera (parámetros del constructor)

```python
def __init__(self, background_image: str | None = None, frame_center: Point3D = ORIGIN, image_mode: str = "RGBA", n_channels: int = 4, pixel_array_dtype: str = "uint8", cairo_line_width_multiple: float = 0.01, use_z_index: bool = True, background: PixelArray | None = None, pixel_height: int | None = None, pixel_width: int | None = None, frame_height: float | None = None, frame_width: float | None = None, frame_rate: float | None = None, background_color: ParsableManimColor | None = None, background_opacity: float | None = None, **kwargs: Any) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `background_image` | `str \| None` | `None` | ruta de la imagen de fondo; **sin conexión**: las imágenes de fondo pertenecen a la composición de píxeles de Cairo, que el renderizado vectorial de RTM no reconoce |
| `frame_center` | `Point3D` | `ORIGIN` | centro de la imagen; **no recomendado cambiarlo**: CE desplaza la imagen según él, mientras que la imagen de RTM permanece fija en el centro (solo cambia el centro usado por la prueba `is_in_frame`), así que los dos motores difieren |
| `image_mode` | `str` | `"RGBA"` | modo de píxeles; **sin conexión** (solo pixel-array; RTM no tiene `pixel_array`) |
| `n_channels` | `int` | `4` | número de canales de píxeles; **sin conexión**, igual que arriba |
| `pixel_array_dtype` | `str` | `"uint8"` | dtype del pixel-array; **sin conexión**, igual que arriba |
| `cairo_line_width_multiple` | `float` | `0.01` | múltiplo del ancho de línea de Cairo; **sin conexión**: RTM rasteriza los trazos por sí mismo y no usa este factor |
| `use_z_index` | `bool` | `True` | si se dibuja ordenado por `z_index`; **acepta** `True`/`False`, efectivo en ambos motores (cambiar el atributo en tiempo de ejecución también funciona, véase el ejemplo 3) |
| `background` | `PixelArray \| None` | `None` | pixel-array de fondo inicial; **sin conexión**, solo pixel-array |
| `pixel_height` | `int \| None` | `None` → toma `config` | píxeles de altura grabados por la cámara Cairo; **no decide la salida de RTM**: la altura de salida procede de `MLWindow(w, h)` / `width=`/`height=` del grabador (1080 por defecto), por lo que cambiar esto no altera la imagen |
| `pixel_width` | `int \| None` | `None` → toma `config` | píxeles de ancho registrados por la cámara Cairo; del mismo modo, el ancho de salida procede de `MLWindow(w, h)` (por defecto 1920) |
| `frame_height` | `float \| None` | `None` → toma `config` | altura del fotograma lógico (por defecto 8.0); **no se recomienda cambiar**: las coordenadas siguen el fotograma `config` y los parámetros del constructor no pueden llegar a la cámara de todos modos |
| `frame_width` | `float \| None` | `None` → toma `config` | ancho del fotograma lógico (por defecto 14.222, actualizado a partir de la relación de aspecto de píxeles de `MLWindow`); como se ha indicado anteriormente |
| `frame_rate` | `float \| None` | `None` → toma la `config` | frecuencia de fotogramas grabada por la cámara Cairo; **no decide la salida del RTM**: la frecuencia de fotogramas procede de `MLWindow(..., fps=)` / `fps=` de la grabadora (60 por defecto) |
| `background_color` | `ParsableManimColor \| None` | `None` → `config.background_color` | color de fondo; se acepta cualquier color, pero el parámetro del constructor no puede pasar (véase abajo), así que la propiedad es más directa (ejemplo 1) |
| `background_opacity` | `float \| None` | `None` → `config.background_opacity` | opacidad del fondo 0–1; legible y escribible pero la salida no cambia (ejemplo 1) |
| `**kwargs` | `Any` | — | parámetros de palabra clave extra (listados en la firma) |

**Devuelve**: nada (construye una instancia). Todo parámetro que sea `None` toma automáticamente el valor homónimo de `config`.

Por qué esta sección no tiene vídeo: `Scene` solo almacena la **clase** `camera_class`, y el renderizador construye la cámara con una llamada sin argumentos `camera_class()` — los parámetros del constructor simplemente no pueden pasar (para pasarlos debe usar `functools.partial(Camera, ...)` o una subclase que sobrescriba los valores por defecto).

Y ninguno de estos parámetros merece el esfuerzo:

- los parámetros de la tubería de píxeles, que RTM no usa en absoluto;
- los dos relacionados con el fondo — cambie la propiedad directamente (ejemplo 1);
- `use_z_index` — cambiar el atributo en tiempo de ejecución funciona igual de bien (ejemplo 3).

### Camera.background_color / Camera.background_opacity (propiedades)

```python
def background_color(self) -> ManimColor:
def background_color(self, color: ManimColor) -> None:
def background_opacity(self) -> float:
def background_opacity(self, alpha: float) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `color` | `ManimColor` | — | asignar reconstruye el fondo de inmediato; **acepta** cualquier cadena o constante de color (`"#1E3A5F"`, `BLUE`, …) |
| `alpha` | `float` | — | 0–1; **legible y escribible, pero la imagen de salida no cambia** — el vídeo almacena solo RGB, sin canal alfa |

**Devuelve**: el getter devuelve `ManimColor` / `float`; el setter no devuelve nada, y la asignación surte efecto de inmediato (sin necesidad de esperar a la animación del siguiente fotograma).

#### Ejemplo: background_color / background_opacity

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE).set_fill(BLUE, 0.8)   #un cuadrado azul como referencia
        cap = Text("default background", font_size=32, color=YELLOW).to_edge(UP)   #rótulo en la parte superior
        self.add(sq, cap)   #añade el cuadrado y el rótulo a la escena
        win.play(FadeIn(sq), run_time=1.0)   #el cuadrado aparece con un fundido: en este punto aún el fondo negro por defecto
        win.play(Wait(0.9))   #mantiene 1.6s
        self.camera.background_color = "#1E3A5F"   #cambia el color de fondo: la asignación surte efecto de inmediato
        cap.become(Text("background_color = '#1E3A5F'", font_size=32, color=YELLOW).to_edge(UP))   #cambia el texto del rótulo por el color de fondo
        win.play(Wait(1.5))   #mantiene 2.4s para ver el fondo azul marino
        self.camera.background_opacity = 0.6   #cambia la opacidad del fondo: legible y escribible
        info = Text("background_opacity = 0.6 (video unchanged)", font_size=26, color=WHITE).next_to(cap, DOWN)   #vuelve a leer la opacidad: la salida es un MP4 opaco
        self.add(info)   #añade la lectura a la escena
        win.play(Wait(1.6))   #mantiene 1.6s: la imagen no se desvanece
        win.close()   #cierra la ventana RTM
```

Qué hace este código: primero coloca un cuadrado azul; en este punto el fondo sigue siendo el negro por defecto de manim.

Luego la única línea `self.camera.background_color = "#1E3A5F"` cambia el fondo a azul marino — no hay que reproducir ninguna animación; la imagen cambia en el instante en que ocurre la asignación, y en el vídeo se ve claramente cómo el fondo salta de color.

Después escribe `background_opacity = 0.6` e imprime el valor actual en pantalla: el valor se puede leer y escribir, pero la salida es un MP4 opaco (solo RGB), así que la imagen en la segunda mitad no se mueve.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-background.mp4" controls width="560"></video>

> Nota:
>
> - el color de fondo puede cambiarse en cualquier momento y surte efecto al instante, así que una "transición por cambio de color" no necesita ninguna animación adicional.
> - `background_opacity` es solo un número registrado en la cámara y se descarta al exportar el vídeo — para un efecto translúcido establezca `fill_opacity` en el propio mobject, y no espere que el fondo se desvanezca.
> - `MLWindow(w, h)` devuelve exactamente el tamaño solicitado; una combinación válida pero no probada imprime una línea de aviso, y un tamaño fuera de rango genera `OutputFormatError`.

### Camera.is_in_frame(mobject)

```python
def is_in_frame(self, mobject: Mobject) -> bool:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto a probar; **acepta** cualquier mobject (sus hijos no se cuentan por separado) |

**Devuelve**: `bool`. Una prueba puramente matemática con los límites del visor: si todo el objeto está fuera de la pantalla, devuelve `False`, y **el hecho de que se vea aunque sea una porción cuenta como `True`** (en el modo RTM, el visor sigue el fotograma actual: 1920 × 1080 por defecto corresponde a 14.222 × 8, `config.frame_width` cambia con la relación de aspecto de `MLWindow(w, h)`, `ORIGIN` central; en el modo `MovingCamera`, se calcula a partir de su `frame`).

#### Ejemplo: is_in_frame

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IsInFrameDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana manim llamada "self" a la ventana RTM llamada "win"
        near = Square(color=BLUE).set_fill(BLUE, 0.8)   #el cuadrado en el centro de la pantalla: dentro del visor
        far = Circle(radius=0.8, color=RED).shift(RIGHT * 10)   #el círculo lejano: fuera del visor
        cap = Text("camera.is_in_frame(mobject) -> bool", font_size=30, color=YELLOW).to_edge(UP)   #rótulo en la parte superior
        info = Text("square=%s  circle=%s" % (self.camera.is_in_frame(near), self.camera.is_in_frame(far)),
                    font_size=28, color=WHITE).next_to(cap, DOWN)   #primera lectura: cuadrado True, círculo False
        self.add(near, far, cap, info)   #añade los cuatro objetos a la escena
        win.play(FadeIn(near), run_time=1.0)   #el cuadrado aparece con un fundido
        win.play(Wait(1.0))   #mantiene 1.7s
        win.play(near.animate.shift(RIGHT * 8.5), run_time=1.5)   #empuja el cuadrado fuera del visor
        info.become(Text("after move: square=%s" % self.camera.is_in_frame(near),
                    font_size=28, color=WHITE).next_to(cap, DOWN))   #segunda lectura: el cuadrado pasa a False
        win.play(Wait(1.6))   #mantiene 1.6s y termina
        win.close()   #cierra la ventana RTM
```

Qué hace este código: coloca un cuadrado en el centro de la pantalla y un círculo muy a la derecha (tan lejos que es completamente invisible), y primero lee un conjunto de resultados de `is_in_frame` en pantalla — cuadrado `True`, círculo `False`; luego desliza el cuadrado fuera de la imagen y vuelve a probar tras la animación, y la lectura cambia a `False`.

Toda la prueba es un cálculo geométrico puro que no toca el renderizado, por lo que llamarla en cualquier momento devuelve al instante; se usa a menudo para lógica del tipo "cambiar el plano cuando un objeto sale del fotograma".

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-is_in_frame.mp4" controls width="560"></video>

> Nota:
>
> - el criterio es "¿se intersecta con el visor?", y un objeto medio fuera de pantalla sigue devolviendo `True`; el círculo colocado en `RIGHT * 10` y añadido a la escena es completamente invisible, que es exactamente el efecto de `False` — no hay que adivinar si algo está en pantalla, basta con preguntarlo.
> - El visor sencillo de `Camera` sigue el fotograma actual (por defecto 14.222×8, actualizado con la relación de aspecto de `MLWindow`). `frame_center` también desplaza el centro de prueba (pero la imagen no se mueve, véase la tabla anterior), así que, si no está seguro, deje `frame_center` tal cual.

### Camera.use_z_index

**Qué hace**: si se dibuja ordenado por `z_index`. El atributo es legible y escribible (`True`/`False`), y cambiarlo surte efecto en el siguiente fotograma.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `use_z_index` | `bool` | `True` | **acepta** `True` (ordenado por `z_index`, mayor `z_index` dibujado encima) / `False` (dibujado en orden de adición, lo añadido después encima) |

**Devuelve**: nada (una asignación de atributo ordinaria).

#### Ejemplo: use_z_index

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UseZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana manim llamada "self" a la ventana RTM llamada "win"
        a = Square(color=BLUE).set_fill(BLUE, 0.9).shift(LEFT * 0.4)   #el cuadrado azul: añadido a la escena primero
        a.z_index = 1   #orden z alto: dibujado encima cuando use_z_index=True
        b = Square(color=RED).set_fill(RED, 0.9).shift(RIGHT * 0.4)   #el cuadrado rojo: añadido a la escena después
        b.z_index = 0   #orden z bajo: dibujado encima solo cuando se dibuja puramente en orden de adición
        cap = Text("use_z_index=True", font_size=32, color=YELLOW).to_edge(UP)   #rótulo en la parte superior
        self.add(a, b, cap)   #añade a y luego b a la escena
        win.play(Wait(1.7))   #mantiene 2.6s: azul encima (dibujado ordenado por z_index)
        self.camera.use_z_index = False   #desactiva el orden z: cambia a dibujar en orden de adición
        cap.become(Text("use_z_index=False", font_size=32, color=YELLOW).to_edge(UP))   #cambia el texto del rótulo en consecuencia
        win.play(Wait(1.7))   #mantiene 1.7s: rojo encima (lo añadido después se dibuja encima)
        win.close()   #cierra la ventana RTM
```

Qué hace este código: dos cuadrados translúcidos superpuestos con un desplazamiento; el azul se añade primero pero tiene `z_index=1`, el rojo se añade después pero tiene `z_index=0`.

En la primera mitad `use_z_index=True` (lo predeterminado), el dibujo se ordena por `z_index` y en la superposición el azul queda sobre el rojo; a mitad la única línea `self.camera.use_z_index = False` desactiva el orden z y cambia de inmediato a dibujar en orden de adición, invirtiendo la superposición a rojo sobre azul.

El mismo par de objetos en la misma posición; cambiar solo este booleano invierte todo el apilamiento.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-use_z_index.mp4" controls width="560"></video>

> Nota: este es un atributo en tiempo de ejecución y la cámara no necesita reconstruirse — los parámetros del constructor no pueden entrar en `Camera` (véase la parte superior de esta página), así que basta con escribir `self.camera.use_z_index = False`.
>
> Además, cuando dos objetos tienen el mismo `z_index` los dos modos se ven exactamente igual (ambos siguen el orden de adición), así que para ver una diferencia debe dar a los objetos valores de `z_index` distintos como en el ejemplo.

### Lectura de píxeles y captura manual (capture_mobjects / capture_mobject / get_image / set_background_from_func)

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
def capture_mobject(self, mobject: Mobject, **kwargs: Any) -> None:
def get_image(self, pixel_array: PixelArray | list | tuple | None = None) -> Image.Image:
def set_background_from_func(self, coords_to_colors_func: Callable[[np.ndarray], np.ndarray]) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | `capture_mobjects`: los objetos a capturar |
| `mobject` | `Mobject` | — | `capture_mobject`: el objeto a capturar |
| `**kwargs` | `Any` | — | se reenvía a `get_mobjects_to_display`, p. ej. `excluded_mobjects=[...]` |
| `pixel_array` | `PixelArray \| list \| tuple \| None` | `None` | `get_image`: cuando es `None`, toma el fotograma actual |
| `coords_to_colors_func` | `Callable[[np.ndarray], np.ndarray]` | — | `set_background_from_func`: recibe un par de coordenadas (x,y) y devuelve un array de floats RGBA de 4 elementos |

**Devuelve**: `capture_mobjects` / `capture_mobject` / `set_background_from_func` no devuelven nada; `get_image` devuelve un `PIL.Image.Image`.

**Sin vídeo**: estas cuatro son APIs de la tubería de pixel-array de Cairo — dibujan la imagen en `camera.pixel_array` y la leen de vuelta. RTM usa renderizado vectorial con Vulkan y va directo a la ventana/encoder tras dibujar, así que no hay ningún pixel-array legible en absoluto, y estas llamadas no pueden obtener la imagen del fotograma actual.

Para "capturar un fotograma", use `fast_record_scene` para producir un clip y luego extraiga un fotograma con ffmpeg.

**Una distinción adicional**: el `background_image` de la **cámara** (un parámetro del constructor) no está conectado con RTM (véase la tabla de parámetros al principio de esta página); lo que se menciona aquí es `Mobject.color_using_background_image`, para **un mobject** — RTM solo toma el color medio de esa imagen como color de trazo del objeto (`real_time_manim/background_color.py:1-40`), lo cual no tiene nada que ver con "capturar un fotograma como fondo" y tampoco es un método de captura de fotogramas.

---

Véase también: [MovingCamera](02-MovingCamera-la-cámara-móvil.md), [ThreeDCamera](03-ThreeDCamera-la-cámara-3D.md), [MovingCameraScene](../Escenas-especiales/01-MovingCameraScene-paneo-y-zoom-de-cámara.md), [Conceptos básicos de Scene](../Escenas/01-Conceptos-básicos-de-Scene.md)
