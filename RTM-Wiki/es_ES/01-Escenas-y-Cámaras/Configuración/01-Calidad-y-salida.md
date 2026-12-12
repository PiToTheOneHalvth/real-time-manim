# Calidad y salida

El conjunto de claves de `config` de manim que gobiernan la «calidad y salida» —resolución, tasa de fotogramas, formato, nombre del archivo de salida, ...— **en su mayoría no están cableadas** en RTM: RTM no pasa por el renderizador de manim, el formato de salida se da en Python — lo decide el `MLWindow(w, h, fps=)` de la escena (1920×1080@60 por defecto), los `width=`/`height=`/`fps=` del grabador pueden sobrescribirlo, y `RTM_RESOLUTION`/`RTM_FPS` fijan el valor predeterminado de un shell; el nombre del archivo de salida lo da el `out_path` de la función de grabación.

Solo una clave de toda esta página está realmente cableada: `background_color` (color de fondo); cámbiela y el efecto es inmediato — hay un clip más abajo. Hay otras dos excepciones: `seed` surte efecto de forma indirecta, y `renderer` es, en cambio, algo que no debería rellenar.

## Parámetros

### Claves de calidad y salida de `config` (la mayoría no están cableadas; `seed` / `renderer` véase la tabla)

**Qué hace**: en ManimCE este conjunto de claves controla la resolución, la tasa de fotogramas, el formato de salida, el nombre del archivo, etc.; RTM no lee en absoluto la ruta de calidad y salida (escribirlas en un script no tiene efecto en pantalla). Solo hay dos excepciones: `seed` fija indirectamente los números aleatorios mediante `Scene.__init__`, y `renderer` lo lee el ManimCE incluido (así que no lo rellene).

La siguiente tabla marca, punto por punto, el estado de cableado de RTM y «quién se encarga de esto».

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `pixel_width` | `int` | `1920` | no cableada: el ancho de salida lo decide `MLWindow(w, h)` (cualquier valor par de 320–7680 px) |
| `pixel_height` | `int` | `1080` | no cableada: el alto de salida, igual que la anterior |
| `quality` | `str \| None` | `high_quality` | no cableada: **puede rellenar** `low_quality` / `medium_quality` / `high_quality` / `production_quality` / `fourk_quality`, pero RTM no cambia ningún parámetro por nivel: rellene lo que rellene, la imagen no cambia (el tamaño y la tasa se eligen con `MLWindow(w, h, fps=)`) |
| `frame_rate` | `float` | `60` | no cableada: la tasa de fotogramas la dan `fast_record_scene(fps=...)` o `MLWindow(..., fps=)` (entero de 1–240) |
| `format` | `str \| None` | `mp4` | no cableada: **puede rellenar** `png` / `gif` / `mp4` / `webm` / `mov`, pero RTM solo produce `mp4`; para obtener una imagen por fotograma use `segment=(...)` para exportar BMP |
| `output_file` | `str` | `""` | no cableada: el nombre del archivo de salida viene dado por `fast_record_scene(out_path=...)` |
| `background_color` | `ManimColor` | `BLACK` | **cableada**: la única clave que funciona, véase la sección siguiente |
| `background_opacity` | `float` | `1` | no cableada: **puede rellenar** 0–1, pero el color de borrado que RTM envía hacia abajo solo tiene RGB, así que la salida es siempre opaca |
| `transparent` | `bool` | `False` | no cableada: RTM no produce un fondo transparente (rellenar la fila anterior con 0 tampoco ayuda) |
| `save_last_frame` | `bool` | `False` | no cableada: si solo quiere un fotograma, use `segment=(n, n+1)` para exportar BMP |
| `write_to_movie` | `bool` | `True` | no cableada: si no quiere escribir un archivo, use `count_only=True` (solo contar fotogramas, no escribir nada) |
| `write_all` | `bool` | `False` | no cableada: RTM no tiene el concepto de «renderizar todas las escenas del archivo»; para renderizar una escena dada, simplemente llámela una a una en su propio script |
| `save_sections` | `bool` | `False` | no cableada: si quiere salida por secciones, divídala en varias escenas y grábela por separado |
| `zero_pad` | `int` | `4` | no cableada (número de dígitos de relleno con ceros para el índice PNG; RTM no produce una secuencia PNG) |
| `movie_file_extension` | `str` | `.mp4` | no cableada: siempre `.mp4` |
| `from_animation_number` | `int` | `0` | no cableada: para empezar a renderizar desde la N-ésima animación, comente las llamadas a `win.play(...)` anteriores |
| `upto_animation_number` | `int` | `-1` | no cableada: igual que la anterior — para renderizar hasta un punto, elimine las llamadas a `win.play(...)` posteriores |
| `preview` | `bool` | `False` | no cableada: para ver mientras se renderiza, use `fast_record_scene(hidden=False)` o `record_scene` |
| `show_in_file_browser` | `bool` | `False` | no cableada |
| `verbosity` | `str` | `INFO` | no cableada: **puede rellenar** `DEBUG`/`INFO`/`WARNING`/`ERROR`/`CRITICAL`, pero cuánto registra RTM lo gobierna `fast_record_scene(verbose=...)` |
| `progress_bar` | `str` | `display` | no cableada: **puede rellenar** `display`/`leave`/`none`, pero RTM solo imprime una línea, `[FastRecord] Saved: ...` |
| `disable_caching` | `bool` | `False` | no cableada: RTM no tiene caché de película parcial, cada ejecución es un renderizado completo |
| `flush_cache` | `bool` | `False` | no cableada (no hay caché que vaciar) |
| `max_files_cached` | `int` | `100` | no cableada (igual que la anterior) |
| `disable_caching_warning` | `bool` | `False` | no cableada |
| `seed` | `int \| None` | `None` | **surte efecto de forma indirecta**: el valor por defecto de `random_seed` en `Scene.__init__` es `config.seed` (se toma de él cuando no se pasa explícitamente, luego `random.seed(...)` / `np.random.seed(...)`, `manim/scene/scene.py:180,223-224`) — `config.seed = 42` fija igualmente los números aleatorios. Para fijar los números aleatorios, sigue siendo recomendable pasar `random_seed=...` explícitamente (véase [Escenas especiales / 01-MovingCameraScene](../Escenas-especiales/01-MovingCameraScene-paneo-y-zoom-de-cámara.md)) |
| `renderer` | `RendererType` | `cairo` | **no rellenar**: el renderizador de RTM es realmente Vulkan y no cambiará a OpenGL por esto, **pero mucho del código de ManimCE incluido lo lee** (`Scene.__init__` eligiendo renderizador/`mouse_point`, la selección de la clase `VMobject`, etc.); rellenar `opengl` cambia o incluso rompe el comportamiento, así que en absoluto es «totalmente sin efecto» |
| `dry_run` | `bool` | `False` | no cableada: ejecutar el pipeline sin escribir archivos = `count_only=True` |
| `save_pngs` | `bool` | `False` | no cableada (**obsoleta**): para imágenes fotograma a fotograma use `segment=(...)` |
| `save_as_gif` | `bool` | `False` | no cableada (**obsoleta**): RTM no produce GIF, convierta el mp4 usted mismo |

Para cambiar la calidad/salida, los puntos de entrada correspondientes en RTM son estos (para los parámetros detallados véase [05-Opciones-de-grabación-y-ventana-de-RTM](05-Opciones-de-grabación-y-ventana-de-RTM.md)):

| Qué quiere cambiar | Uso en RTM | Descripción |
| --- | --- | --- |
| Resolución | `MLWindow(w, h)` | cualquier valor par de 320–7680 px (área ≤ 33,2 Mpx); fuera de la matriz probada imprime una línea de aviso |
| Tasa de fotogramas | `fast_record_scene(fps=...)` / `MLWindow(..., fps=)` | cualquier entero de 1–240, igual que la anterior |
| Nombre del archivo de salida | `fast_record_scene(out_path=...)` | indique la ruta del archivo directamente; no pasa por la plantilla de directorio `media_dir` |
| Color de fondo | `self.camera.background_color` | el ejemplo más abajo en esta página |
| Cantidad de registro | `fast_record_scene(verbose=...)` | `True` imprime una línea de progreso por ventana, `False` es modo silencioso |

Estas claves no tienen nada que mostrar en pantalla (aparte de `background_color`, cambiarlas no produce imagen), así que esta sección no tiene clip; la única que realmente puede ver es el color de fondo, véase la sección siguiente.

> Nota: escribir este conjunto de claves en un script **no genera un error**, y la gran mayoría **tampoco tiene efecto** (dos excepciones: `seed` fija indirectamente los números aleatorios mediante el valor por defecto de `random_seed` de `Scene.__init__`; `renderer` es, en cambio, algo que **no debería rellenar**, el ManimCE incluido lo lee).
>
> El escollo más fácil es pensar que `config.frame_rate = 30` producirá un vídeo a 30fps — en realidad RTM siempre produce a 60fps. Si quiere un vídeo que no sea a 60fps, su única opción es convertirlo usted mismo con ffmpeg después de renderizar.
>
> Para los indicadores de línea de comandos correspondientes a estas claves en ManimCE, véase [04-Chuleta-de-la-CLI-de-ManimCE-no-admitida-por-RTM](04-Chuleta-de-la-CLI-de-ManimCE-no-admitida-por-RTM.md).

### `background_color` / `background_opacity`

```python
self.camera.background_color: ManimColor = BLACK   # clear colour: RTM reads it every frame, falling back to config.background_color
self.camera.background_opacity: float = 1.0        # only recorded on the camera; an opaque MP4 will not fade (consistent with ManimCE)
```

| Parámetro                   | Tipo           | Por defecto     | Descripción                                                                                                                                        |
| -------------------- | ------------ | ------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `background_color`   | `ManimColor` | `BLACK` | cableada: **puede rellenar** cualquier color de manim — `"#12233a"`, `BLUE`, `"#e8e4d8"`, ...; RTM lee el color de borrado de `scene.camera.background_color` en cada fotograma (recurriendo a `config.background_color` si no está definido) y lo envía hacia la capa nativa |
| `background_opacity` | `float`      | `1`     | no cableada: 0–1 se puede leer y escribir, pero no cambia la imagen — CE solo lo pone en el canal alfa del fotograma, y el alfa se descarta cuando se escribe el vídeo opaco, así que los clips finales de ambos motores son a todo color (desde el 2026-10-19 RTM y CE coinciden fotograma a fotograma, véase [01-Camera-la-cámara-base-de-Cairo](../Cámaras/01-Camera-la-cámara-base-de-Cairo.md)) |

#### Ejemplo: cambiar `background_color`

La misma escena cambiando solo `background_color` a un valor (más un color de etiqueta para que el texto sea legible), y el color base de toda la pantalla cambia; los dos clips están unidos, uno azul profundo y otro blanco hueso.

```python
from real_time_manim import Scene, Square, Text, WHITE, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundColorDemo(Scene):
    BG = "#12233a"    # background colour: change it to "#e8e4d8" and run again, the whole clear colour follows
    TXT = "#e8e4d8"   # label colour: a light background needs a dark colour to stay legible

    def construct(self):
        win = MLWindow(960, 540)   # create an RTM window
        win.scene = self   # bind the manim window named "self" to the RTM window named "win"
        self.camera.background_color = self.BG   # hand "background_color" to the camera: that is the clear colour
        label = Text("background_color = %s" % self.BG, font_size=38,
                     color=self.TXT).to_edge(UP)   # show the current background colour on screen
        sq = Square(side_length=2.0, color=WHITE).set_fill(WHITE, 0.8).set_stroke(width=4)   # white square: contrast against the background
        self.add(label)   # put the label into the scene
        win.play(Create(sq), run_time=0.8)   # draw the white square
        win.play(sq.animate.scale(1.25), run_time=0.6)   # scale the square up a little
        win.play(Wait(0.5))   # wait for 0.5s
        win.close()   # close the RTM window


class BackgroundColorLight(BackgroundColorDemo):
    BG = "#e8e4d8"    # same scene, just swap "background_color" to off-white
    TXT = "#12233a"   # swap the label back to deep blue
```

Qué hace este código: abre una ventana de RTM y le vincula la escena, luego fija `self.camera.background_color` a azul profundo — desde ese fotograma el color de borrado de toda la pantalla es ese.

Después pone en pantalla una línea de texto que muestra el color actual, dibuja un cuadrado blanco y lo escala un poco, espera 0.5s y se detiene; la subclase `BackgroundColorLight` solo cambia `BG` a blanco hueso (y el color de la etiqueta de vuelta a azul profundo), produciendo el segundo clip del vídeo.

Así que en el vídeo puede ver el color base cambiar de azul profundo a blanco hueso en toda la pantalla, mientras que el cuadrado, el texto y la animación son completamente iguales — lo único que cambia es el único parámetro, el color de borrado.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/01-Quality-and-Output-background_color.mp4" controls width="560"></video>

> Nota:
>
> - `background_color` se vuelve a leer en cada fotograma, así que cambiarlo a mitad también surte efecto de inmediato (el ejemplo lo fija una vez al principio).
> - Para las cadenas de color, el hexadecimal `"#rrggbb"` es lo más robusto; recuerde mantener los colores del texto/figuras en contraste con el fondo — en el ejemplo el fondo claro cambia la etiqueta a azul profundo.
> - No cuente con `background_opacity` / `transparent` — la salida de RTM es siempre un mp4 opaco.

---

Véase también: [02-Fotograma-y-coordenadas](02-Fotograma-y-coordenadas.md) | [03-Rutas-y-ventanas](03-Rutas-y-ventanas.md) | [05-Opciones-de-grabación-y-ventana-de-RTM](05-Opciones-de-grabación-y-ventana-de-RTM.md)
