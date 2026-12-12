# Uso de LLM y agentes

real-time-manim es un proyecto joven: los LLM de propósito general (ChatGPT, Claude, etc.) casi no tienen nada sobre él en sus datos de entrenamiento; pero RTM en sí es **el modelo de datos de ManimCE + una ventana Vulkan**, así que un modelo capaz de escribir ManimCE ya conoce el 90 % del trabajo. Lo que falta es solo la capa RTM. Esta página le enseña a entregar esa capa al modelo: con el contexto adecuado, el código RTM que escribe suele ejecutarse al primer intento.

## 1. Qué sabe y qué no sabe su modelo

| Ya lo sabe | No lo sabe (específico de RTM) |
| --- | --- |
| Todas las clases, animaciones y colores de ManimCE (RTM incluye ManimCE 0.21.0: el namespace es idéntico) | La capa de ventana: `MLWindow`, `win.play`, `win.scene`, `win.close` |
| Escribir Python, leer tracebacks | RTM **no tiene CLI de manim**: se renderiza mediante `fast_record_scene` |
| Todo lo que aparece en los tutoriales genéricos de Manim | Reglas de RTM: 1920×1080@60 fijo, Vulkan, enrutado a typst |

Conclusión: **no haga que vuelva a aprender ManimCE, solo complétele la capa RTM**. Aquí está.

## 2. Pegue este bloque de contexto

Para cualquier modelo (chat web, Claude Code, Codex: todos funcionan), pegue este bloque antes de la primera petición. Se recomienda el inglés: los documentos de referencia para agentes están en inglés:

```text
Está escribiendo código de real-time-manim (RTM). RTM es un backend de renderizado
en tiempo real sobre Vulkan para ManimCE: incluye ManimCE 0.21.0 y reexporta todo
el namespace, así que cualquier clase/animación de ManimCE funciona; pero la capa
que lo controla es distinta.

Hechos incuestionables (no los contradiga):
- Nombre del import: real_time_manim (con guiones bajos). Nunca escriba
  real-time-manim (el nombre del paquete pip, con guiones) en un import. Importe
  siempre real_time_manim primero.
- NO existe la CLI de manim. Renderice desde Python:
    fast_record_scene(SceneClass, "out.mp4")   # offline, sin ventana, exacto fotograma a fotograma
    record_scene(SceneClass, "out.mp4")        # ventana visible, tiempo de reloj real
- Toda escena debe crear un MLWindow dentro de construct():
    win = MLWindow(1920, 1080)   # el tamaño se corrige a la fuerza a 1920x1080
    win.scene = self           # enlace OBLIGATORIO
    win.play(...)              # la reproducción pasa por la ventana, no por self.play
    win.close()                # OBLIGATORIO, o no se vuelca nada
- La salida está fijada a 1920x1080 @ 60 fps: sin flags de calidad -ql/-qm, sin --fps,
  sin salida transparente; manim.cfg apenas se lee.
- MathTex compila mediante Typst cuando el extra typst está instalado (no hace falta
  LaTeX); Tex siempre necesita LaTeX.
- Referencia (léala antes de programar, en este orden): primero RTM-Wiki/agent/README.md,
  después el archivo de dominio (runtime, scene-camera, mobject, animation-transform,
  animation-motion, geometry, text, coords-charts, three-d, graph-vector, utils),
  y luego gotchas.md para los errores y patterns.md para las recetas.
```

### Explicación

- La primera línea establece la relación RTM–ManimCE: el modelo trata RTM no como una biblioteca desconocida, sino como «la pila que ya conoce + una capa de ventana»;
- Los «Hechos incuestionables» son todas restricciones duras (véase [Métodos de grabación](03-Métodos-de-grabación.md) y las tablas de parámetros de cada capítulo): con ellos, el modelo no inventará un `manim -qh` inexistente;
- El último párrafo es una lista de lectura: leer la referencia antes de programar supera al ensayo y error.

## 3. Oriéntelo hacia la wiki para agentes

El repositorio contiene toda una **referencia condensada orientada a agentes**: `RTM-Wiki/agent/`, 14 archivos que cubren todos los capítulos 00–08, además de un catálogo de errores y recetas:

| Archivo | Cubre |
| --- | --- |
| `README.md` | Panorama general: hechos, restricciones duras, puntos de entrada, modos de ejecución, orden de lectura (**léalo primero**) |
| `runtime.md` | Instalación, ejecución, MLWindow, grabación, fotogramas arbitrarios, Timeline |
| `scene-camera.md` | Ciclo de vida de la escena, play/wait, añadir a pantalla, escenas especiales, cámaras, config |
| `mobject.md` / `animation-transform.md` / `animation-motion.md` / `geometry.md` / `text.md` / `coords-charts.md` / `three-d.md` / `graph-vector.md` / `utils.md` | Referencias de dominio (corresponden a los capítulos 01–08 de este manual) |
| `gotchas.md` | Catálogo de errores: error → causa → solución (léalo antes de depurar) |
| `patterns.md` | Recetas listas para copiar y pegar: esqueletos de escena, updaters, cámaras, 3D, gráficas… |

Dos formas de entregarla:

1. **El agente se ejecuta dentro del repositorio** (Claude Code / Codex / Hermes): no haga nada; el `AGENTS.md` de la raíz del repositorio lo redirige automáticamente a `RTM-Wiki/agent/README.md`;
2. **Chat web**: no puede leer el repositorio; el bloque de la sección 2 basta. Para más detalle, pegue después el `agent/README.md` completo.

## 4. El esqueleto de escena mínimo

Haga que el agente parta de este esqueleto en lugar de escribir desde cero:

```python
from real_time_manim import *

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM (el tamaño se corrige a la fuerza a 1920x1080)
        win.scene = self   # vincula la escena a la ventana (obligatorio)
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # dibuja el cuadrado durante 1 segundo
        win.play(Wait(0.5))   # espera 0.5 segundos
        win.close()   # cierra la ventana (obligatorio, de lo contrario no se vuelca nada)

fast_record_scene(MyScene, "out.mp4")# exporta a out.mp4 en el directorio del proyecto
```

### Explicación

- El esqueleto son cuatro cosas: **crear la ventana, vincular la escena, reproducir, cerrar**; sin `win.scene = self`, `play` da error de inmediato; sin `win.close()`, el archivo puede quedar vacío;
- `fast_record_scene` renderiza sin conexión: sin ventana, exacto fotograma a fotograma, unos segundos por ejecución (véase [Métodos de grabación](03-Métodos-de-grabación.md)).

## 5. Errores que cometen habitualmente los agentes

| Lo que escribió | Lo que verá | Dígale esto |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `command not found` | RTM no tiene CLI; use `fast_record_scene(Hello, "out.mp4")` |
| `from manim import *` / `import manimlib` | `RuntimeWarning` (identidades de clase de la copia externa) | Importe siempre `import real_time_manim` primero |
| `import real-time-manim` | `SyntaxError` | El nombre del import es `real_time_manim` (con guiones bajos) |
| Olvidó `win.scene = self` | `RuntimeError: win.play() called before the scene was bound...` | Vincúlela dentro de `construct` |
| Olvidó `win.close()` | Archivo de salida vacío o incompleto | Llame a `win.close()` al final |
| Pasó un Mobject sin animación a `win.play` | `TypeError: Unexpected argument ... passed to MLWindow.play()` | Envuélvalo en `FadeIn`/`Create`/`Write` |
| Flags `-ql` / `--fps 30` / `-t` | No existen | La salida está fijada a 1920×1080@60, con una sola calidad |
| Inventó una API de RTM que no existe | `AttributeError` | Haga que lea primero el archivo correspondiente de `RTM-Wiki/agent/`, o que busque en el código fuente |

## 6. Flujo de trabajo: deje que ejecute el código él mismo

`fast_record_scene` no abre ninguna ventana y renderiza en segundos, así que el ciclo «escribir → ejecutar → leer el error → corregir» es muy rápido:

1. Pegue el bloque de la sección 2 + su petición (un agente que pueda leer el repositorio debería leer `AGENTS.md` primero);
2. Déjele ejecutar `python xxx.py` por sí mismo (Claude Code / Codex pueden ejecutar comandos);
3. Si falla, pegue de vuelta el traceback tal cual: puede leerlo, y las entradas de `gotchas.md` coincidirán;
4. Un chat web no puede ejecutar código: ejecútelo usted y pegue de vuelta el traceback; el efecto es el mismo.

---

Véase también: [Instalación](01-Instalación.md) · [Inicio rápido](02-Inicio-rápido.md) · [Métodos de grabación](03-Métodos-de-grabación.md) · [Guía para usuarios de ManimCE](04-Guía-para-usuarios-de-ManimCE.md)