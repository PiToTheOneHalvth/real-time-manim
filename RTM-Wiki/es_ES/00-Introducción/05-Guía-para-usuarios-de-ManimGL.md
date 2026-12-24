# Guía para usuarios de ManimGL

Si ya has creado animaciones con **ManimGL** (la versión interactiva `manimgl` de 3b1b), en esta página se establecen las correspondencias entre sus funciones y las de real-time-manim. RTM es un **motor de renderizado en tiempo real** como manimGL (manimGL utiliza OpenGL; RTM utiliza Vulkan y es aproximadamente 1.9-2.8 veces más rápido), pero el modelo de interacción es completamente diferente: RTM **no tiene línea de comandos `manimgl`, ni `embed` de animación intermedia, ni recarga de código en tiempo real**: la interacción se sustituye por la «ventana de vista previa de fotogramas».

## Tabla de correspondencia de funciones

| ManimGL | RTM | Notas |
| --- | --- | --- |
| `manimgl scene.py` (abre una ventana y reproduce la animación) | ejecutar directamente el `construct` del script, o `FramePreview(S).run()` | En RTM la ventana la crea `MLWindow` dentro de `construct` |
| `manimgl scene.py -w` (escribir vídeo) | `fast_record_scene(S, out_path="out.mp4")` | Renderizado rápido sin conexión, exacto por fotograma |
| `manimgl scene.py -w -o` (abrir automáticamente después de escribir) | abrir el mp4 usted mismo | Sin apertura automática |
| Indicadores de calidad `-l / -m / -h` | Ninguno | El RTM no tiene niveles: por defecto 1920×1080@60; elegir otro tamaño/velocidad con `MLWindow(w, h, fps=)` o `fast_record_scene(..., width=, height=, fps=)` |
| `self.embed()` (entrar en un REPL de Python en mitad de la animación) | ninguna | Para «detenerse en un fotograma», utilice el desplazamiento de `FramePreview` |
| `self.wait()` cuadro de entrada emergente | `p` (reproducir) / `s` (guardar PNG) / `q` (salir) de `FramePreview` | Sin cuadro de entrada en la escena |
| `self.wait(stop_condition=...)` | `win.play(Wait(..., stop_condition=...))` | Se mantiene; pero solo tiene efecto durante la reproducción hacia delante (no es seguro al desplazarse) |
| Recarga de código en vivo (edición en vivo) | ninguna | Edite y luego vuelva a ejecutar el script |
| `%%manim -w` magia de IPython | ninguna | Ejecute los scripts directamente, sin magia |
| `config.renderer = "opengl"` | ninguna | RTM siempre usa Vulkan; no hay elección |
| `-s, --skip_animations` (saltar al final) | `FrameServer.save_frame(fs.duration, path)` | Cualquier fotograma en O(1), incluido el último |
| panel `gui` (widgets de pyqt) | ninguna | La única barra de control es la de la vista previa de fotogramas (cuadro de texto / control deslizante) |
| `self.add_sound(...)` | mismo nombre | Funciona; `gain` está en **dB** |
| `from manimlib import *` | `from real_time_manim import *` | El espacio de nombres de RTM es **ManimCE 0.21.0**, no `manimlib` de manimGL — los nombres de clases y animaciones son en su mayoría los mismos; donde difieren los detalles, prevalece CE |

## Estructura mínima de una escena

En manimGL, `construct` llama directamente a `self.play(...)`; en RTM hay un objeto de ventana adicional:

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM (por defecto 1920×1080@60; elija otro con w, h, fps=)
        win.scene = self   # vincular la escena a la ventana (obligatorio)
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # hacer aparecer un círculo con fundido durante 1.7 segundo
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # mover el círculo a la derecha
        win.play(Wait(0.5))   # esperar 0,0.5 segundos
        win.close()   # cerrar la ventana (obligatorio; de lo contrario, el vídeo nunca se guardará en disco)

fast_record_scene(MyScene, "my_scene.mp4")# exportar a my_scene.mp4 en el directorio del proyecto
```

Como en manimGL, las animaciones son funciones puras de `alpha` (el tiempo), por lo que cualquier fotograma puede calcularse al instante — el punto de entrada solo ha cambiado de «recarga de código + `embed`» al desplazamiento de la [vista previa de fotogramas](03-Métodos-de-grabación.md).

## Correspondencia de errores

| Qué hizo | Qué verá | Solución |
| --- | --- | --- |
| `import manimlib` o `import manim` antes de `import real_time_manim` | `RuntimeWarning` (las identidades de clase provienen de la copia externa) | Importe siempre `real_time_manim` primero |
| Usó `self.embed()` / `interactive_embed` | El atributo no existe | Use `FramePreview` para encontrar fotogramas |
| Olvidó `win.scene = self` | `RuntimeError: win.play() called before the scene was bound...` | Vincúlelo dentro de `construct` |
| Olvidó `win.close()` | Archivo de salida vacío o incompleto | Llame a `win.close()` al final |
| Pasó un Mobject sin envolver a `play` | `TypeError: Unexpected argument ... passed to MLWindow.play()` | Envuélvalo en `FadeIn`/`Create`, o use `self.add(...)` primero |
| Usó clases exclusivas de `manimlib` de manimGL | No se pueden importar o se comportan de forma distinta | Escriba los nombres de clase de ManimCE 0.21.0 (que es el espacio de nombres de RTM) |

---

Véase también: [Inicio rápido](02-Inicio-rápido.md) · [Métodos de grabación](03-Métodos-de-grabación.md) · [Guía para usuarios de ManimCE](04-Guía-para-usuarios-de-ManimCE.md)
