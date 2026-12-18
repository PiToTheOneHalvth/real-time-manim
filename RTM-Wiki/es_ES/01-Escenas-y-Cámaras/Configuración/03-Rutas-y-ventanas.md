# Rutas y ventanas

En `config`, las claves que gobiernan la **ruta de salida** (el lote de plantillas de directorios en torno a `media_dir`) y la **ventana** (posición/tamaño/pantalla completa de la ventana de vista previa de OpenGL) **no están conectadas en absoluto para la ruta del clip final** en RTM: la salida de RTM es exactamente la única ruta de archivo que usted indique (`out_path`), y la ventana se gobierna con `MLWindow(w, h, hidden)`.

**Excepción**: `tex_dir` / `text_dir` / `assets_dir` siguen teniendo efecto para los **productos intermedios** (el directorio de compilación de LaTeX/Typst, el svg de `Text`, el directorio de búsqueda de imágenes/audio), y `tex_template` / `tex_template_file` sí tienen efecto real (medido el 2026-10-17, véase la tabla de abajo).

Todo lo que usted quiera puede hacerse, solo ha cambiado el punto de entrada — para la correspondencia véase el ejemplo al final de esta página, y para los detalles de los parámetros véase [05-Opciones-de-grabación-y-ventana-de-RTM](05-Opciones-de-grabación-y-ventana-de-RTM.md).

## Parámetros

### Claves de ruta de salida de `config` (chuleta C; el clip final no está conectado, los productos intermedios véanse en `tex_dir` / `text_dir` / `assets_dir`)

**Qué hace**: en ManimCE este lote de claves ensambla plantillas de directorios como `media/videos/...` y `media/Tex`; el **clip final** de RTM no pasa por esta plantilla — el producto es un único archivo, `out_path` (más un directorio temporal `media/` de manim que se limpia automáticamente tras la grabación).

Pero el propio pipeline de LaTeX / Text / imágenes de manim sigue funcionando, y las claves de directorio que lee siguen teniendo efecto.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `media_dir` | `str` | `./media` | clip final no conectado: la plantilla del directorio raíz de salida es inútil, a RTM se le da directamente la ruta de archivo `out_path`. Pero `tex_dir` / `text_dir` por defecto son sus subdirectorios, así que cambiarlo también mueve los productos intermedios de LaTeX / Text; nótese además que el asistente de limpieza `util.clear_media()` solo elimina `<cwd>/media` (`real_time_manim/util.py:144-166`) y **no sigue** a `config.media_dir` |
| `video_dir` | `str` | `{media_dir}/videos/{module_name}/{quality}` | no conectado: igual que arriba |
| `sections_dir` | `str` | `{video_dir}/sections` | no conectado: para salida por secciones, divida en escenas y grábemelas por separado |
| `images_dir` | `str` | `{media_dir}/images/{module_name}` | no conectado |
| `partial_movie_dir` | `str` | `{video_dir}/partial_movie_files/{scene_name}` | no conectado: RTM no tiene caché parcial y no generará películas parciales |
| `tex_dir` | `str` | `{media_dir}/Tex` | **tiene efecto para los productos intermedios**: el directorio de compilación de LaTeX/Typst es exactamente `config.get_dir("tex_dir")` (`manim/utils/tex_file_writing.py:105,202,277`, `manim/utils/typst_file_writing.py:84`); cambiarlo mueve los archivos intermedios `.tex`/`.svg` (medido el 2026-10-17: tras fijarlo a un directorio temporal, los `.tex`/`.svg` de `Tex('a + b')` realmente acabaron allí); **lo único no conectado es la ruta de salida del clip final** (RTM solo usa `out_path`). Por defecto está bajo `media/`; el `cleanup` del grabador nunca lo elimina (use `clear_tex_cache()` para vaciar la caché de LaTeX) |
| `text_dir` | `str` | `{media_dir}/texts` | **tiene efecto para los productos intermedios**: el directorio de caché de svg de `Text` es exactamente `config.get_dir("text_dir")` (`manim/mobject/text/text_mobject.py:841,1388`; medido el 2026-10-17, `Text('hello rtm')` acabó en el directorio cambiado), igual que arriba |
| `log_dir` | `str` | `{media_dir}/logs` | no conectado: RTM no escribe archivos de registro, la salida va a la terminal |
| `assets_dir` | `str` | `./` | **tiene efecto para el directorio de búsqueda**: `get_full_raster_image_path` / `get_full_svg_image_path` (`manim/utils/images.py:27-38`, el audio en `manim/utils/sounds.py:24` igualmente) tratan `config.get_dir("assets_dir")` como uno de los directorios de búsqueda por defecto — primero intenta la ruta relativa que usted da tal cual, y luego intenta un archivo del mismo nombre bajo `assets_dir` (medido el 2026-10-17: tras cambiarlo, un png del mismo nombre en el nuevo directorio pudo ser encontrado por `ImageMobject`). **Lo único no conectado es la ruta de salida del clip final** |
| `input_file` | `str \| Path` | — | no conectado: RTM no tiene el concepto de "el script que se está renderizando" |
| `scene_names` | `list[str]` | `[]` | no conectado: qué escena renderizar = qué `fast_record_scene` usted llame en su propio script |
| `custom_folders` | `str` | `False` | no conectado (la estructura de directorios personalizada falla junto con `media_dir`) |
| `tex_template` | `TexTemplate` | plantilla por defecto | **sí tiene efecto real**: `config.tex_template` es un objeto `TexTemplate` real (medido el 2026-10-17, `type(...) == TexTemplate`, `hasattr(..., "add_to_preamble") == True`), y RTM pasa por el propio pipeline de LaTeX de manim (`manim/utils/tex_file_writing.py:56-57,98-99` lee `config["tex_template"]` directamente) — medido: tras añadir una línea de comentario personalizada a la plantilla, el `.tex` escrito lleva esa línea |
| `tex_template_file` | `Path` | `""` | **sí tiene efecto real**: el getter de `tex_template` hace `TexTemplate.from_file(...)` cuando esta clave no está vacía (`manim/_config/utils.py:1811-1820`); fijarla equivale a reemplazar toda la plantilla |
| `plugins` | `list[str]` | `[]` | no conectado: los plugins los carga la línea de comandos de manim, y RTM no pasa por la línea de comandos |
| `log_to_file` | `bool` | `False` | no conectado |
| `ffmpeg_loglevel` | `str` | `ERROR` | no conectado: RTM arranca ffmpeg por sí mismo (stderr se descarta directamente), esta clave no puede llegar a él |
| `notify_outdated_version` | `bool` | `True` | no conectado |
| `no_latex_cleanup` | `bool` | `False` | no conectado: el `cleanup` de RTM elimina solo la salida transitoria de esta ejecución, nunca `media/Tex`; use `clear_tex_cache()` para eliminar los intermedios de LaTeX |
| `preview_command` | `str` | `""` | no conectado: tras renderizar, abra su propio reproductor para ver |

> Nota:
>
> - El error más común: "colocar" el archivo de salida en la plantilla de `media_dir` y luego buscar `media/videos/xxx/1080p60/` — RTM simplemente no generará esa ruta; el archivo está exactamente donde dice su `out_path` (los subdirectorios inexistentes se crean automáticamente).
> - El `cleanup` de RTM elimina solo la salida transitoria de esta ejecución; las cachés compartidas `media/Tex` y `media/texts` permanecen en su sitio.

### Claves de ventana de `config` (chuleta D, todas no conectadas)

**Qué hace**: en ManimCE este lote de claves configura la ventana de vista previa de OpenGL (posición, tamaño, pantalla completa, interruptores de depuración); en RTM la ventana la crea `MLWindow(w, h, hidden, fps=)`, y el tamaño y la tasa son justamente los que se dan ahí (1920×1080@60 por defecto, cualquier lado par de 320–7680 px y una tasa entera de 1–240 fps); este lote de claves en sí no está conectado.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `enable_gui` | `bool` | `False` | no conectado (el panel de control de DearPyGUI; RTM no lo tiene) |
| `gui_location` | `tuple[int,...]` | `(0,0)` | no conectado |
| `fullscreen` | `bool` | `False` | no conectado: la salida grabada es siempre un fotograma de 1920×1080, independientemente de si la ventana está en pantalla completa |
| `window_position` | `str` | `UR` | no conectado: RTM no gestiona la posición de la ventana (la posición de la ventana emergente sigue al sistema) |
| `window_size` | `str \| tuple` | `default` | no conectado: el tamaño de la ventana = los dos parámetros de `MLWindow(w, h)` (1920×1080 por defecto, cualquier valor par de 320–7680) |
| `window_monitor` | `int` | `0` | no conectado (en qué monitor renderizar) |
| `force_window` | `bool` | `False` | no conectado: para abrir una ventana use `fast_record_scene(hidden=False)` o `record_scene` |
| `enable_wireframe` | `bool` | `False` | no conectado (depuración de estructura alámbrica) |
| `use_projection_fill_shaders` | `bool` | `False` | no conectado (interruptor de compatibilidad de shaders de OpenGL; RTM usa su propio pipeline de renderizado) |
| `use_projection_stroke_shaders` | `bool` | `False` | no conectado (igual que arriba) |
| `media_embed` | `bool \| None` | `False` | no conectado (vídeo embebido en Jupyter) |
| `media_width` | `str` | `60%` | no conectado (igual que arriba) |

> Nota: `hidden` es el único interruptor de visibilidad de una ventana de RTM (un parámetro del constructor o `fast_record_scene(hidden=...)`); solo afecta a si aparece una ventana en **su escritorio** — el contenido del vídeo grabado es exactamente el mismo — esto tiene una comparación de clips, véase el ejemplo de `MLWindow` en [05-Opciones-de-grabación-y-ventana-de-RTM](05-Opciones-de-grabación-y-ventana-de-RTM.md).

### Correspondencia del lado de RTM: las rutas van a `out_path`, las ventanas a `MLWindow`

| Lo que usted quiere hacer | Uso en RTM | Véase |
| --- | --- | --- |
| Especificar el archivo de salida | `fast_record_scene(..., out_path="my.mp4")` | el ejemplo de `out_path` en [05](05-Opciones-de-grabación-y-ventana-de-RTM.md) |
| Salida a un subdirectorio | `out_path="clips/my.mp4"` (directorio creado automáticamente) | igual que arriba |
| Tamaño de la ventana | `MLWindow(w, h)` (1920×1080 por defecto, cualquier valor par de 320–7680) | el ejemplo de `MLWindow` en [05](05-Opciones-de-grabación-y-ventana-de-RTM.md) |
| Visibilidad de la ventana | `fast_record_scene(..., hidden=...)` | igual que arriba |
| Ver mientras se renderiza / grabación en vivo | `record_scene(...)` | el ejemplo de `record_scene` en [05](05-Opciones-de-grabación-y-ventana-de-RTM.md) |
| Conservar el directorio temporal de manim | `fast_record_scene(..., cleanup=False)` | [05](05-Opciones-de-grabación-y-ventana-de-RTM.md) |

#### Ejemplo: correspondencia config -> RTM

Este ejemplo no demuestra un único parámetro; en lugar de ello, anima en pantalla la relación de "quién manda" de las dos tablas de arriba: una línea para la clave de `config`, una línea para el punto de entrada real de RTM.

```python
from real_time_manim import Scene, Text, MathTex, VGroup, ORANGE, GREY_B, UP, DOWN, LEFT, RIGHT, Write, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

def arrow_row(left, right, font_size=30, color=GREY_B):
    # left/right stay in Text's code font; the arrow uses MathTex(r"\to"), auto-routed to Typst (no LaTeX needed)
    return VGroup(
        Text(left, font_size=font_size, color=color),
        MathTex(r"\to", font_size=font_size, color=color),
        Text(right, font_size=font_size, color=color),
    ).arrange(RIGHT, buff=0.35)


class ConfigToRtmDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana de RTM
        win.scene = self   # vincular la ventana de manim llamada "self" a la ventana de RTM llamada "win"
        title = arrow_row("config", "RTM", font_size=42, color=ORANGE).to_edge(UP, buff=0.7)   # title line
        rows = VGroup(
            arrow_row("media_dir / video_dir", "out_path = my.mp4"),
            arrow_row("window_size / window_position", "MLWindow(w, h)"),
            arrow_row("fullscreen / force_window", "hidden"),
            arrow_row("preview", "hidden=False"),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT).next_to(title, DOWN, buff=0.8)   # disponer las cuatro filas
        self.add(title)   # poner el título en la escena
        win.play(Write(title), run_time=1.3)   # escribir el título
        for row in rows:   # llevar las filas de correspondencia a la pantalla una a una
            win.play(FadeIn(row, shift=UP * 0.15), run_time=0.9)   # desvanecer una fila
        win.play(Wait(1.6))   # esperar 1.6s
        win.close()   # cerrar la ventana de RTM
```

Qué hace este código: primero escribe el título «config → RTM» y luego desvanece las cuatro filas de correspondencia una a una (el texto izquierdo/derecho mantiene la fuente de código de `Text` y la flecha central usa `MathTex(r"\to")`, que RTM enruta automáticamente a su Typst integrado, sin instalar LaTeX):

- las plantillas de directorios se convierten en `out_path`;
- el tamaño/posición de la ventana se convierte en `MLWindow(w, h)`;
- la pantalla completa/forzar la apertura de ventana se convierte en `hidden`;
- la vista previa tras renderizar se convierte en `hidden=False`.

Finalmente espera 0.5s y se detiene. El vídeo es una versión condensada de esta página: las claves de `config` de la izquierda no están conectadas en absoluto, y el lado derecho es el punto de entrada real de RTM.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/03-Paths-and-Windows-config_to_rtm.mp4" controls width="560"></video>

> Nota: cuando no recuerde la correspondencia, basta una frase — "ruta = `out_path`, ventana = `MLWindow`, trate el resto de las claves de config como inexistentes".
>
> El `cleanup` de RTM solo elimina la salida transitoria de esta ejecución; `media/Tex` y `media/texts` sobreviven, así que las cachés siguen funcionando entre renderizados.

Cada clave de `config` de esta página no tiene efecto en pantalla, y lo único que produce un clip es esta animación de correspondencia (versión RTM de 6.5s; las flechas usan tipografía matemática de Typst mientras el vídeo de referencia de CE aún muestra las antiguas flechas de texto `->`).

---

Véase también: [01-Calidad-y-salida](01-Calidad-y-salida.md) | [02-Fotograma-y-coordenadas](02-Fotograma-y-coordenadas.md) | [04-Chuleta-de-la-CLI-de-ManimCE-no-admitida-por-RTM](04-Chuleta-de-la-CLI-de-ManimCE-no-admitida-por-RTM.md) | [05-Opciones-de-grabación-y-ventana-de-RTM](05-Opciones-de-grabación-y-ventana-de-RTM.md)
