# Inicio rápido

Esta página le introduce rápidamente en real-time-manim: su primera escena, transformaciones y una animación que convierte `Hello, world!` en `Hello, real-time-manim!`. Le recomendamos encarecidamente que termine la guía de instalación y consiga que real-time-manim funcione antes de leer esta página, para que pueda seguirla mientras la lee.

## Renderizar un círculo

1. En un proyecto con real-time-manim instalado, cree un archivo nuevo (llámelo `main.py`)
2. Copie el código de abajo en su archivo

```python
from real_time_manim import *

class CreateCircle(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena a la ventana
        circle = Circle()# crear un círculo
        circle.set_fill(PINK, opacity=0.5)  # establecer el relleno y la opacidad del círculo
        win.play(FadeIn(circle), run_time=1.0)   # hacer aparecer el círculo con un fundido en 1.7 segundo
        win.close()   # cerrar la ventana

fast_record_scene(CreateCircle)# exportar el vídeo a ~/Downloads/output.mp4
```

3. Abra una terminal, active el entorno virtual (en VS Code recomendamos ejecutar `source .venv/bin/activate`) y después ejecute:

```bash
python main.py
```

4. Abra `~/Downloads/output.mp4` y verá el vídeo renderizado.

### Explicación

Veamos qué hace cada parte.

```py
from real_time_manim import *
```

```py
class CreateCircle(Scene):
    def construct(self):
        ...
```

En este fragmento el código principal va dentro de `construct(self)`, es decir, sobrescribimos el método `construct` de la clase `Scene`. Dentro de `construct` puede añadir objetos, animaciones y efectos visuales: es donde se escribe el programa de animación principal de la biblioteca `real-time-manim`.

```python
win = MLWindow(1920, 1080)
win.scene = self
```

Estas dos líneas crean la ventana RTM y vinculan la escena actual a ella (esos dos números son el tamaño de salida — 1920×1080 por defecto, y cualquier lado par de 320–7680 px se respeta tal cual). En `real-time-manim`, las ventanas se renderizan mediante `MLWindow`, impulsada por Vulkan: el `cairo renderer` de Python ha sido sustituido por completo por el motor Vulkan, lo que acelera el renderizado.

```python
circle = Circle()# crear un círculo
circle.set_fill(PINK, opacity=0.5)  # establecer el relleno y la opacidad del círculo
```

Aquí vinculamos el círculo al nombre de variable `circle`, de modo que podemos controlar la animación a través de ese nombre. También se pueden asignar propiedades a cada objeto (como la llamada `.set_fill` de aquí) que cambian su apariencia.

```py
win.play(FadeIn(circle), run_time=1.0)   # hacer aparecer el círculo con un fundido en 1 segundo
```

Esta es la llamada principal de renderizado de animaciones: un `FadeIn`, que hace aparecer el círculo en el fotograma con un fundido. La animación puede cambiarse por otra, y su duración se establece con el parámetro final (aquí `run_time=1.0`).

## Renderizar la animación `Hello, world! → Hello, real-time-manim`

1. Añada el código de abajo al final del archivo

```python
class HelloWorld(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena a la ventana
        text = Text("Hello, world!")# crear un texto
        win.play(FadeIn(text), run_time=1.0)   # hacer aparecer el texto con un fundido en 1.7 segundo
        text2 = Text("Hello, real-time-manim!")# crear un segundo texto
        win.play(Transform(text, text2), run_time=2.0)   # transformar en el segundo texto en 3.2 segundos
        win.play(Wait(0.5))   # esperar 0.5 segundos
        win.close()   # cerrar la ventana

fast_record_scene(HelloWorld, "hello.mp4")# exportar el vídeo a hello.mp4 en el directorio del proyecto
```

2. Vuelva a ejecutarlo en el entorno virtual

```bash
python main.py
```

3. Abra `hello.mp4` en el directorio del proyecto y verá el texto transformarse de `Hello, world!` a `Hello, real-time-manim!`.

### Explicación

```python
text = Text("Hello, world!")# crear un texto
```

Aquí vinculamos el texto al nombre de variable `text`; `Text` convierte una cadena en un objeto de texto (un mobject). Al igual que `circle` en la sección anterior, podemos controlar el objeto de texto a través de este nombre de variable y darle propiedades como `.set_fill`.

```python
win.play(Transform(text, text2), run_time=2.0)   # transformar en el segundo texto en 3.2 segundos
```

Este es el núcleo de esta sección: `Transform` transforma el primer objeto en el segundo. Aquí `text` se deforma suavemente de `Hello, world!` a `Hello, real-time-manim!`; la duración de la transformación se establece con el parámetro final `run_time=2.0`, igual que en la sección anterior.
