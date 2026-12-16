# Guía para usuarios de ManimCE

Si ya ha escrito animaciones con **ManimCE** (la línea de comandos `manim`), esta página asigna cada función a su equivalente en real-time-manim. **RTM no tiene comando `manim`, ni indicadores de línea de comandos, ni lee `manim.cfg`.**

## Migración más rápida (tres pasos)

1. Cambie la importación de `from manim import ...` a `from real_time_manim import ...` (RTM incluye un ManimCE 0.21.0 completo: las formas, los colores y las animaciones se usan **exactamente igual**);
2. Añada dos líneas al inicio de cada `construct`: `win = MLWindow(1920, 1080)` y `win.scene = self`, además de `win.close()` al final;
3. Sustituya el renderizado por línea de comandos por `fast_record_scene(SceneName, out_path="xxx.mp4")`.

## Tabla de correspondencia de funciones

| ManimCE | RTM | Notas |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `fast_record_scene(Hello, out_path="out.mp4")` | La línea de comandos no existe en absoluto; se renderiza mediante funciones |
| `from manim import *` | `from real_time_manim import *` | El mismo espacio de nombres (RTM incluye ManimCE) |
| `self.play(...)` | `win.play(...)` | En RTM la reproducción pasa por la ventana; `self.play` también funciona una vez vinculada la ventana, pero los métodos de la escena que llaman a `self.play` internamente (como `move_camera`) necesitan `self.play = win.play` primero |
| `self.wait(1)` | `win.play(Wait(1))` | `Wait` se importa desde `real_time_manim.vulkan_bind` (también en el `from real_time_manim import *` de nivel superior) |
| `-ql / -qm / -qh / -qp / -qk` | ninguno | RTM no tiene niveles de calidad: el tamaño se elige con `MLWindow(w, h)` y la tasa con `fps=` |
| `--fps 30` | `fast_record_scene(..., fps=30)` | Un entero de 1 a 240; se respeta tal cual |
| `-o name` | `out_path="xxx.mp4"` | Pase directamente una ruta de archivo terminada en `.mp4` |
| `--format png` / `-s` (guardar el último fotograma) | `FrameServer.save_frame(t, path)` / `segment=(a, b)` | Guarde cualquier fotograma como PNG en O(1); exporte un segmento como un directorio de BMP |
| `--save_sections` / `next_section` | ninguno (no produce archivos) | Divida en varias escenas y grabe cada una, o corte con ffmpeg |
| `--renderer cairo/opengl` | ninguno | RTM es siempre Vulkan; no hay elección |
| `-a, --write_all` | llame a cada uno usted mismo | `fast_record_scene(A); fast_record_scene(B)` |
| `--dry_run` | `count_only=True` | Solo cuenta fotogramas; no captura nada ni escribe archivos |
| `-t, --transparent` | ninguno | La salida nunca es transparente (fondo negro) |
| `manim.cfg` | en su mayoría no se lee | Solo importan algunas claves: `background_color` (el color de fondo, modificable; véase [Calidad y salida](../01-Escenas-y-Cámaras/Configuración/01-Calidad-y-salida.md)), `seed`, rutas de tex |
| `Scene.render()` / file_writer | no existe | RTM ejecuta `setup() → construct() → tear_down()` por sí mismo |
| `MathTex(...)` | el mismo nombre | Con typst instalado compila mediante Typst — **no se necesita LaTeX**; sin typst recurre a LaTeX |
| `Tex(...)` | el mismo nombre | Siempre necesita LaTeX |
| `--enable_gui` / `-p --preview` | `FramePreview(S).run()` / `hidden=False` | La vista previa interactiva se sustituye por la ventana de vista previa de fotogramas |
| `self.add_sound(...)` | el mismo nombre | Funciona; `gain` está en **dB**, no es un multiplicador |
| magia de Jupyter `%%manim` | ninguno | Ejecute los scripts directamente, sin magia |

Para una referencia rápida línea por línea de cada indicador, véase [Chuleta de la CLI de ManimCE](../01-Escenas-y-Cámaras/Configuración/04-Chuleta-de-la-CLI-de-ManimCE-no-admitida-por-RTM.md).

## Forma mínima de una escena

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana de RTM (por defecto 1920×1080@60; elija otro con w, h, fps=)
        win.scene = self   # vincula la escena a la ventana (obligatorio)
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # dibuja el cuadrado durante 1.7 segundo
        win.play(sq.animate.scale(1.5), run_time=1.0)   # amplía el cuadrado
        win.play(Wait(0.5))   # espera 0.5 segundos
        win.close()   # cierra la ventana (obligatorio, de lo contrario el vídeo nunca se guarda en disco)

fast_record_scene(MyScene, "my_scene.mp4")# exporta a my_scene.mp4 en el directorio del proyecto
```

Tenga en cuenta las dos reglas estrictas: sin `win.scene = self`, `play` da error de inmediato; sin `win.close()`, la codificación del vídeo nunca termina y el archivo puede quedar vacío.

## Correspondencia de errores

| Lo que hizo | Lo que verá | Solución |
| --- | --- | --- |
| `import manim` antes de `import real_time_manim` | `RuntimeWarning` (las identidades de clase provienen del manim externo) | Importe siempre `real_time_manim` primero |
| Pasó un Mobject sin envolver a `play` | `TypeError: Unexpected argument ... passed to MLWindow.play()` | Envuélvalo en `FadeIn`/`Create`/`Write`, o use `self.add(...)` primero |
| Olvidó `win.scene = self` | `RuntimeError: win.play() called before the scene was bound...` | Vincúlelo dentro de `construct` |
| Olvidó `win.close()` | Archivo de salida vacío o incompleto | Llame a `win.close()` al final |
| Puso un parámetro desconocido en `play` | Se imprime una advertencia: `unsupported keyword(s) ... ignored` | Pase solo `run_time`/`rate_func`; todo lo demás va a los constructores de la animación |
| Usó `next_section` para dividir en secciones | No sale nada | Divida en escenas o corte con ffmpeg |
| Llamó a `Scene.render()` | Nadie lo llama; no hay salida | Use `fast_record_scene` / `record_scene` |
| `MathTex` informa `latex error converting to dvi` | No hay LaTeX y la ruta de typst falló | Instale `real-time-manim[typst]`, o revise el escape de la fórmula (escríbala como cadena sin procesar) |

---

Véase también: [Inicio rápido](02-Inicio-rápido.md) · [Chuleta de la CLI de ManimCE](../01-Escenas-y-Cámaras/Configuración/04-Chuleta-de-la-CLI-de-ManimCE-no-admitida-por-RTM.md) · [Opciones de grabación y ventana de RTM](../01-Escenas-y-Cámaras/Configuración/05-Opciones-de-grabación-y-ventana-de-RTM.md)
