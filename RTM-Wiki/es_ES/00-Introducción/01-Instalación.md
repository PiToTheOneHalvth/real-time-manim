# Instalación

Esta página le guía por la instalación de todas las dependencias de real-time-manim. real-time-manim funciona en **Windows 10/11**, **macOS** y **Linux** (X11, o un escritorio Wayland a través de XWayland). Los paquetes son específicos de plataforma: los wheels de Windows y macOS (Apple Silicon) incluyen la librería nativa; en Linux, PyPI instala desde el sdist, que ya contiene un `vulkan_core.so` x86-64 precompilado (también se adjunta un wheel Linux x86-64 en cada GitHub Release); en otras plataformas o arquitecturas se compila una vez como se explica abajo. Se requiere Python 3.11 o posterior.

Cuando haya instalado todo lo que aparece aquí, lea [Inicio rápido](02-Inicio-rápido.md) para renderizar su primera animación.

## La lista de instalación

| Dependencia | Para qué sirve | ¿Obligatorio? |
| --- | --- | --- |
| Python 3.11+ | El intérprete que ejecuta real-time-manim | Obligatorio |
| real-time-manim | El propio RTM (incluye su propia ManimCE 0.21.0 — **no instale manim por separado**) | Obligatorio |
| Vulkan (MoltenVK en macOS) | El motor de renderizado de RTM | Obligatorio |
| ffmpeg | Compone los fotogramas en un mp4 al grabar | Obligatorio para grabar vídeo |
| typst | Backend de compilación para fórmulas `MathTex` (con él no necesita LaTeX para las fórmulas) | Opcional |
| LaTeX (TeX Live / MacTeX / MiKTeX) | Siempre necesario para fórmulas de texto `Tex`; también necesario para `MathTex` sin typst | Opcional |

## 1. Instalar Python

Descargue e instale **Python 3.11 o posterior** desde [python.org](https://www.python.org/downloads/), marcando "Add Python to PATH" durante la instalación (Windows).

Verifique en una terminal:

```bash
python3 --version
```

Si imprime una versión (3.11 o posterior), continúe.

## 2. Crear un entorno virtual (recomendado)

Recomendamos que cada proyecto de real-time-manim tenga su propio entorno virtual para que sus paquetes no entren en conflicto con los de otros proyectos:

```bash
python3 -m venv .venv   # crear el entorno virtual en el directorio del proyecto
```

Actívelo antes de cada uso (la terminal de VS Code le ofrecerá activarlo):

```bash
# Windows
.venv\Scripts\activate
```

```bash
# macOS
source .venv/bin/activate
```

## 3. Instalar real-time-manim

```bash
pip install real-time-manim            # solo el paquete
pip install "real-time-manim[typst]"   # paquete + typst (recomendado: fórmulas MathTex sin LaTeX)
```

El extra `[typst]` también instala `typst>=0.14`, tras lo cual `MathTex` funciona sin configuración adicional. Solo necesita LaTeX si usa `Tex` (fórmulas de texto de línea completa).

### Vulkan en Windows

El wheel de Windows incluye `vulkan_core.dll` — **no necesita un SDK de Vulkan por separado**. Los controladores de Vulkan provienen del controlador de su GPU: solo actualice el controlador gráfico NVIDIA / AMD / Intel a la última versión. Solo necesita el SDK de Vulkan si desea compilar usted mismo las partes nativas de RTM (`native/build.ps1`).

### Vulkan en macOS (MoltenVK)

macOS no tiene Vulkan nativo; RTM se ejecuta mediante **MoltenVK** (una capa de traducción de Vulkan → Metal):

```bash
brew install molten-vk   # instalar MoltenVK con Homebrew
```

PyPI publica un wheel macOS arm64 (Apple Silicon) precompilado, que `pip install` usa directamente. En un Mac Intel o con una etiqueta de plataforma que no coincida, pip puede recurrir al sdist: el sdist incluye las fuentes nativas y un `vulkan_core.dylib` arm64 precompilado, así que Apple Silicon puede compilar el wheel localmente; en un Mac Intel recompile el `vulkan_core.dylib` x86_64 con `bash native/build_mac.sh` antes de instalar. En Apple Silicon, si esa compilación falla, vuelva a intentarlo con esta variable de entorno:

```bash
MACOSX_DEPLOYMENT_TARGET=12 python3 -m pip install real-time-manim
```

Compilar la biblioteca nativa desde el código fuente se hace con `bash native/build_mac.sh` (solo es necesario para el desarrollo del repositorio).

### Vulkan en Linux (X11/XCB)

El renderizador de Linux abre una ventana X11 mediante XCB, por lo que funciona en cualquier entorno de escritorio; un escritorio Wayland también, a través de XWayland.
Instale primero el cargador de Vulkan y la librería cliente de X:

```bash
# Debian / Ubuntu
sudo apt install libvulkan1 libxcb1

# Fedora
sudo dnf install vulkan-loader libxcb

# Arch
sudo pacman -S vulkan-icd-loader libxcb
```

Todavía no hay wheel de Linux en PyPI: `pip install` usa el sdist, que ya incluye un `vulkan_core.so` x86-64 precompilado, así que basta con instalar las librerías de ejecución de arriba — no hace falta compilar. Cada GitHub Release también adjunta un wheel Linux x86-64. Solo hay que compilar el objeto compartido en otra arquitectura, o si modifica el propio renderizador:

```bash
sudo apt install build-essential libvulkan-dev libxcb1-dev   # compilador + cabeceras
bash native/build_linux.sh --install                          # -> real_time_manim/vulkan_core.so
```

`native/build_linux.sh` es equivalente a `build.ps1` / `build_mac.sh`: compila los mismos archivos fuente con `cc -fPIC -shared`
y enlaza `-lvulkan -lxcb`; el resultado queda en `dist/release/vulkan_core.so` (con `--install` se copia al directorio del paquete).
Los shaders SPIR-V ya vienen con el repositorio, así que no hace falta un compilador de shaders.

**Se requiere una sesión de escritorio.** En una máquina sin pantalla —servidor, contenedor, sesión SSH pura— la ventana no tiene dónde abrirse y RTM falla de inmediato:

```
RuntimeError: no X11 display: DISPLAY is unset, so the renderer cannot open a window.
real-time-manim needs a desktop session; on a headless machine run it under Xvfb ...
```

Para exportar fotogramas sin cabecera, use Xvfb:

```bash
Xvfb :99 -screen 0 1920x1080x24 &
DISPLAY=:99 python scene.py
```

Nota sobre la GPU: el driver de Vulkan lo aporta su driver gráfico (Mesa o el paquete del fabricante); un driver por software (Mesa `lavapipe`) también funciona,
y es así como la CI del proyecto renderiza fotogramas en máquinas sin GPU.

## 4. Instalar ffmpeg (necesario para grabar vídeo)

Al grabar, RTM se apoya en ffmpeg para componer los fotogramas en un mp4, por lo que ffmpeg debe estar en su `PATH`:

```bash
# macOS
brew install ffmpeg
```

```bash
# Windows: winget, o descargue desde el sitio oficial y añádalo a PATH
winget install ffmpeg
```

```bash
# Linux
sudo apt install ffmpeg
```

Verifique:

```bash
ffmpeg -version
```

## 5. (Opcional) Instalar LaTeX

Con typst instalado, `MathTex` (fórmulas en línea) no necesita LaTeX; pero `Tex` (texto de fórmula de línea completa) **siempre** necesita LaTeX:

| Plataforma | Cómo instalarlo | Tamaño |
| --- | --- | --- |
| macOS | `brew install --cask mactex-no-gui` (o el BasicTeX ligero) | Grande (varios GB) |
| Windows | Instalar [TeX Live](https://tug.org/texlive/) o MiKTeX | Grande |

Si no escribe `Tex` y solo usa `MathTex` + typst, omita esta sección.

## 6. Verificar la instalación

Guarde el código de abajo como `main.py` y ejecútelo; si produce un mp4, toda la cadena funciona:

```python
from real_time_manim import *

class Hello(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena a la ventana
        text = Text("Hello, real-time-manim!")
        win.play(FadeIn(text), run_time=1.0)   # hacer aparecer el texto gradualmente durante 1.7 segundo
        win.close()   # cerrar la ventana

fast_record_scene(Hello, "hello.mp4")# exportar a hello.mp4 en el directorio del proyecto
```

```bash
python main.py
```

Si funciona, `hello.mp4` aparece en el directorio del proyecto y la consola imprime `[FastRecord] Saved: ...`.

## Errores comunes

| Error | Causa | Solución |
| --- | --- | --- |
| `FileNotFoundError: vulkan_core.dll / .so / .dylib not found...` | Falta la biblioteca nativa | Windows / Linux: reinstale el paquete (en Linux también puede ejecutar `bash native/build_linux.sh --install`); macOS: ejecute `bash native/build_mac.sh` y luego reinstale |
| `RuntimeError: Vulkan_Init failed` | Falló la inicialización del dispositivo/controlador de Vulkan | Actualice el controlador de la GPU (macOS: confirme que `brew install molten-vk` se completó correctamente) |
| `[Record] ffmpeg not found` | ffmpeg no está en el PATH | Instale ffmpeg como en la sección 4 |
| `latex error converting to dvi` | Se usó `Tex`/`MathTex` sin LaTeX | Instale LaTeX, o instale typst para `MathTex` (sección 3) |

> Nota: real-time-manim **incluye** ManimCE 0.21.0 — no ejecute `pip install manim` por separado y no ejecute `import manim` antes de `import real_time_manim` (eso hace que RTM use la copia externa de manim). Importe siempre desde `real_time_manim`.

---

Véase también: [Inicio rápido](02-Inicio-rápido.md) · [Métodos de grabación](03-Métodos-de-grabación.md)
