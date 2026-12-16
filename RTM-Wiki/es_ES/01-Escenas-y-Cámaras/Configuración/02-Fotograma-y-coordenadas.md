# Fotograma y coordenadas

El **sistema de coordenadas lógico** de la imagen: por defecto mide 8,0 de alto y 14,222... de ancho (= 8×16/9), con el centro en el origen — coordenadas como `to_edge(UP)` y `[7.11, 0, 0]` se calculan dentro de esta caja.

Este conjunto de claves sirve como **valores de referencia de diseño** en RTM: leerlos está bien (las funciones de diseño funcionan como de costumbre y las imágenes de los dos motores coinciden), pero **escribirlos no está controlado** — no se garantiza que la imagen de RTM sea la misma que la de ManimCE (el error anterior de que «las curvas no escalan con las líneas rectas» se corrigió el 2026-10-16, pero los dos motores aún los leen en momentos diferentes; véanse los ejemplos de abajo).

Si desea mover la cámara, use `self.camera.frame` de `MovingCameraScene` (véase [Escenas especiales / 01-MovingCameraScene](../Escenas-especiales/01-MovingCameraScene-paneo-y-zoom-de-cámara.md)).

## Parámetros

### `frame_width` / `frame_height` / `frame_x_radius` / `frame_y_radius` (tamaño lógico del fotograma)

```python
config.frame_width: float = 14.222222   # ancho lógico de la imagen; frame_x_radius = la mitad de este
config.frame_height: float = 8.0        # alto lógico de la imagen; frame_y_radius = la mitad de este
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | alto lógico de la imagen (unidades manim). Se puede leer: los márgenes de `to_edge` / `next_to` se calculan a partir de él. **No recomendado para escribir**: CE lo lee cuando se construye la cámara, RTM solo lo lee durante la conversión de imagen, así que no se garantiza que las imágenes de los dos motores coincidan (véase el ejemplo de abajo; el error por el que las curvas/líneas rectas escalaban de forma inconsistente se corrigió el 2026-10-16) |
| `frame_width` | `float` | `14.222...` (= 8×16/9) | ancho lógico de la imagen. Se puede leer; **no recomendado para escribir**, igual que arriba |
| `frame_y_radius` | `float` | `4.0` | `frame_height/2`. Escribir este valor también cambia `frame_height`; la misma trampa que arriba |
| `frame_x_radius` | `float` | `7.111...` | `frame_width/2`. Escribir este valor también cambia `frame_width`; la misma trampa que arriba |

#### Ejemplo: fotograma predeterminado

Coloque puntos rojos en las cuatro esquinas de la imagen y ponga un cuadrado y un círculo en el centro: los puntos rojos quedan exactamente pegados a las cuatro esquinas del fotograma, el cuadrado es cuadrado y el círculo es redondo — el área visible es la caja 14,222×8,0 en 16:9, y la conversión de coordenadas es uniforme y no está distorsionada.

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        edge_x = 14.222222 / 2   # x del borde derecho de la imagen: = "frame_width" / 2 = "frame_x_radius"
        edge_y = 8.0 / 2   # y del borde superior de la imagen: = "frame_height" / 2 = "frame_y_radius"
        label = Text("frame_width=14.222  frame_height=8.0", font_size=34,
                     color=WHITE).to_edge(UP, buff=0.3)   # mostrar el tamaño del fotograma en pantalla
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (edge_x - 0.25), sy * (edge_y - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # un punto rojo en cada esquina: las cuatro esquinas del fotograma
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # cuadrado: evidencia de que el fotograma no está distorsionado
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # círculo: igual que arriba
        self.add(label)   # colocar el rótulo en la escena
        win.play(FadeIn(corners), run_time=1.2)   # hacer aparecer con fundido los puntos rojos de las cuatro esquinas
        win.play(Create(sq), Create(circ), run_time=1.5)   # dibujar el cuadrado y el círculo
        win.play(Wait(1.6))   # esperar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: primero calcula las cuatro esquinas del área visible a partir de `frame_width/2 ≈ 7.111` y `frame_height/2 = 4.0`, y coloca un punto rojo en cada una; después dibuja un cuadrado y un círculo en el centro.

Si la relación de aspecto del fotograma fuera incorrecta, el círculo se estiraría hasta convertirse en una elipse y el cuadrado en un rectángulo; en el vídeo ambos tienen formas estándar y los puntos rojos quedan exactamente en las cuatro esquinas, lo que muestra que el área visible es la caja 14,222×8,0 en 16:9. El texto de la parte superior muestra el tamaño actual del fotograma.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_layout.mp4" controls width="560"></video>

> Nota: las constantes como `edge_x = 14.222222 / 2` escritas directamente en el código son las más robustas (coinciden con los valores predeterminados de `config` de manim); también puede leer `config.frame_x_radius` directamente, lo que da el mismo resultado con los valores predeterminados.
>
> Los puntos rojos se desplazan 0,25 hacia dentro, de modo que justo revelan el límite sin salirse de la pantalla — si están demasiado cerca, el borde de la pantalla recorta la mitad de un punto.

#### Ejemplo: reescritura del fotograma (los dos motores se comportan de forma diferente)

El mismo código reduce a la mitad `config.frame_x_radius` / `frame_y_radius` en `__init__` (fotograma de 7,11×4,0) y luego coloca los mismos objetos.

- **En ManimCE el campo de visión realmente se reduce a la mitad** (la cámara lee `config` al construirse y la imagen se amplía para llenar toda la pantalla).
- **En RTM, las líneas rectas y las curvas escalan con el mismo factor** (el error de conversión de curvas se corrigió el 2026-10-16; RTM lee la misma clave de `config` durante la conversión de imagen).

Ambos lados terminan siendo coherentes; este vídeo de ejemplo se volvió a renderizar el 2026-10-17 (`mean|diff|` 0.417, `frames>4.0: 0`).

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameOverrideDemo(Scene):
    def __init__(self, **kwargs):
        self._saved = (config.frame_x_radius, config.frame_y_radius)   # recordar primero los dos radios predeterminados
        config.frame_x_radius = 3.555   # reescribir "frame_x_radius": el ancho de la imagen pasa a 7,11
        config.frame_y_radius = 2.0     # reescribir "frame_y_radius": el alto de la imagen pasa a 4,0
        super().__init__(**kwargs)   # la cámara se construye aquí; CE lee el fotograma modificado

    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        label = Text("frame_x_radius=3.555  frame_y_radius=2.0", font_size=18,
                     color=WHITE).to_edge(UP, buff=0.3)   # mostrar en pantalla los radios reescritos
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (3.555 - 0.25), sy * (2.0 - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # los puntos rojos de las esquinas colocados para el fotograma reescrito
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # cuadrado: igual que en el ejemplo anterior
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # círculo: igual que en el ejemplo anterior
        self.add(label)   # colocar el rótulo en la escena
        win.play(FadeIn(corners), run_time=1.2)   # hacer aparecer con fundido los puntos rojos de las cuatro esquinas
        win.play(Create(sq), Create(circ), run_time=1.5)   # dibujar el cuadrado y el círculo
        win.play(Wait(1.6))   # esperar 0,1.6 s
        win.close()   # cerrar la ventana RTM
        config.frame_x_radius, config.frame_y_radius = self._saved   # restaurar los valores predeterminados para que los ejemplos posteriores no se vean afectados
```

Qué hace este código: coloca exactamente los mismos objetos que el ejemplo anterior, solo que primero cambia los dos radios del fotograma a 3,555 / 2,0 en `__init__` (es decir, un fotograma de 7,11×4,0) antes de construir la escena, y los restaura al final.

El cambio está enteramente en la conversión de imagen: ManimCE lee el nuevo fotograma, el campo de visión se reduce a la mitad y los mismos objetos llenan toda la pantalla; RTM lee el mismo `config.frame_height` durante la conversión de imagen, las líneas rectas y las curvas escalan con el mismo factor, y la imagen final coincide con la de ManimCE (la inconsistencia de conversión entre curvas y líneas rectas se corrigió el 2026-10-16; el clip se volvió a renderizar el 2026-10-17).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_override.mp4" controls width="560"></video>

> Nota:
>
> - **No ajuste el fotograma cambiando las claves de fotograma de `config`** — CE y RTM tienen cada uno su propia interpretación (CE las lee cuando se construye la cámara, RTM durante la conversión de imagen), y no se garantiza que las imágenes coincidan.
> - Para obtener el campo de visión deseado, use `self.camera.frame.animate.set(width=...)` de `MovingCameraScene` ([Escenas especiales / 01-MovingCameraScene](../Escenas-especiales/01-MovingCameraScene-paneo-y-zoom-de-cámara.md)); esa ruta es coherente en ambos motores.
> - `config` es global: recuerde restaurarlo después del ejemplo; de lo contrario, el diseño de todas las escenas posteriores también se reducirá.

### `top` / `bottom` / `left_side` / `right_side` (puntos medios de los bordes), `aspect_ratio` / `frame_size` (solo lectura)

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `top` / `bottom` | `Vector3D` | `[0, ±4, 0]` | solo lectura: las coordenadas del punto medio del borde superior/inferior; al colocar rótulos, basta con `move_to(config.top)` |
| `left_side` / `right_side` | `Vector3D` | `[±7.111..., 0, 0]` | solo lectura: las coordenadas del punto medio del borde izquierdo/derecho, igual que arriba |
| `aspect_ratio` | `float` | `1.777...` | solo lectura: relación de aspecto de píxeles. Sigue a `MLWindow(w, h)` (con 16:9 es 16/9), no es un valor fijo; para cambiar el fotograma hay que cambiar el tamaño de la ventana |
| `frame_size` | `tuple[int, int]` | `(1920, 1080)` | solo lectura: `(pixel_width, pixel_height)`, igual que arriba |

#### Ejemplo: puntos medios de los bordes

Se colocan cuatro puntos rojos en las posiciones de `top` / `bottom` / `left_side` / `right_side` y se etiquetan con sus nombres, y un cursor blanco recorre los cuatro puntos en bucle — estas cuatro coordenadas son los anclajes más útiles al hacer el diseño.

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgePointsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la ventana manim llamada "self" a la ventana RTM llamada "win"
        edge_x = 14.222222 / 2   # x del borde derecho de la imagen: la coordenada x de "right_side"
        edge_y = 8.0 / 2   # y del borde superior de la imagen: la coordenada y de "top"
        pts = VGroup(
            Dot(color=RED, radius=0.12).move_to([0, edge_y - 0.3, 0]),   # top: el punto medio del borde superior
            Dot(color=RED, radius=0.12).move_to([edge_x - 0.3, 0, 0]),   # right_side: el punto medio del borde derecho
            Dot(color=RED, radius=0.12).move_to([0, -edge_y + 0.3, 0]),   # bottom: el punto medio del borde inferior
            Dot(color=RED, radius=0.12).move_to([-edge_x + 0.3, 0, 0]),   # left_side: el punto medio del borde izquierdo
        )
        names = VGroup(
            Text("top", font_size=28, color=YELLOW).next_to(pts[0], DOWN, buff=0.15),
            Text("right_side", font_size=28, color=YELLOW).next_to(pts[1], LEFT, buff=0.25),
            Text("bottom", font_size=28, color=YELLOW).next_to(pts[2], UP, buff=0.15),
            Text("left_side", font_size=28, color=YELLOW).next_to(pts[3], RIGHT, buff=0.25),
        )
        walker = Dot(color=WHITE, radius=0.18).move_to(pts[3])   # cursor: empieza en "left_side"
        self.add(pts, names, walker)   # colocar en la escena los cuatro puntos de borde, las cuatro filas de nombres y el cursor
        win.play(FadeIn(pts), FadeIn(names), run_time=1.2)   # hacer aparecer con fundido los cuatro puntos de borde y los nombres
        win.play(walker.animate.move_to(pts[0]), run_time=1.0)   # el cursor se desplaza a "top"
        win.play(walker.animate.move_to(pts[1]), run_time=1.0)   # el cursor se desplaza a "right_side"
        win.play(walker.animate.move_to(pts[2]), run_time=1.0)   # el cursor se desplaza a "bottom"
        win.play(Wait(1.6))   # esperar 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: coloca los cuatro puntos rojos en los puntos medios de los bordes superior, derecho, inferior e izquierdo respectivamente (las coordenadas son `±frame_x_radius`, `±frame_y_radius`), los etiqueta con sus nombres al lado y luego hace que un cursor blanco parta de `left_side` y se desplace a `top`, `right_side` y `bottom` en orden.

En el vídeo se ve claramente cómo estos cuatro anclajes tocan los centros exactos de los cuatro bordes de la imagen — al escribir el diseño, úselos para pegarse a un borde o simplemente `move_to(config.top)`.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-edge_points.mp4" controls width="560"></video>

> Nota:
>
> - `top` / `bottom` / `left_side` / `right_side` son propiedades de solo lectura calculadas; no intente asignarles valores. Para colocar algo en el borde, sirve tanto `move_to(config.top)` como `to_edge(UP, buff=...)`.
> - `aspect_ratio` / `frame_size` también son de solo lectura — «cambiar el fotograma» exige cambiar `MLWindow(w, h)`: la relación de aspecto en píxeles determina `frame_width = frame_height * w / h` (demostración en el ejemplo de `MLWindow` de [05-Opciones de grabación y ventana de RTM](05-Opciones-de-grabación-y-ventana-de-RTM.md)).

De los tres ejemplos, `frame_layout` y `edge_points` son idénticos píxel por píxel (114 fotogramas / 1,90 s, 156 fotogramas / 2,60 s); `frame_override` tiene el mismo recuento de fotogramas (114 fotogramas), y ambos lados terminan siendo coherentes (el error de inconsistencia de conversión entre curvas y líneas rectas se corrigió el 2026-10-16; el clip se volvió a renderizar el 2026-10-17); para la comparación, véase `../../../en_US/01-Scenes-and-Cameras/Configuration/assets/README.md`.

---

Véase también: [01-Calidad y salida](01-Calidad-y-salida.md) | [03-Rutas y ventanas](03-Rutas-y-ventanas.md) | [05-Opciones de grabación y ventana de RTM](05-Opciones-de-grabación-y-ventana-de-RTM.md)
