# Direcciones y constantes matemáticas

Las constantes viven en `constants.py` y todas están disponibles mediante `from manim import ...`; las tablas siguientes cubren los 64 nombres exportados. Las constantes de dirección son `numpy.ndarray`, así que puede sumarlas y multiplicarlas por escalares directamente (`2 * UP + 3 * RIGHT`).

RTM reutiliza directamente el módulo de constantes de manim; los valores son idénticos bit a bit a los de upstream.

Ambos ejemplos —la construcción de direcciones y la división del círculo— se han renderizado en RTM; las constantes de valor puro como tamaños, calidad y pesos de fuente no tienen una representación visual propia y se recogen en las tablas de la segunda mitad de la página.

## Vectores de dirección y de eje (14)

| Constante | Valor | Significado |
| --- | --- | --- |
| `ORIGIN` | `[0, 0, 0]` | origen |
| `UP` | `[0, 1, 0]` | +Y una unidad |
| `DOWN` | `[0, -1, 0]` | −Y una unidad |
| `RIGHT` | `[1, 0, 0]` | +X una unidad |
| `LEFT` | `[-1, 0, 0]` | −X una unidad |
| `IN` | `[0, 0, -1]` | −Z una unidad (**hacia dentro de la pantalla**) |
| `OUT` | `[0, 0, 1]` | +Z una unidad (**hacia fuera de la pantalla**, el eje 3D por defecto) |
| `X_AXIS` | `[1, 0, 0]` | vector base X |
| `Y_AXIS` | `[0, 1, 0]` | vector base Y |
| `Z_AXIS` | `[0, 0, 1]` | vector base Z |
| `UL` | `UP + LEFT` = `[-1, 1, 0]` | diagonal superior izquierda |
| `UR` | `UP + RIGHT` = `[1, 1, 0]` | diagonal superior derecha |
| `DL` | `DOWN + LEFT` = `[-1, -1, 0]` | diagonal inferior izquierda |
| `DR` | `DOWN + RIGHT` = `[1, 1, 0]` | diagonal inferior derecha |

#### Ejemplo: ocho direcciones y construcción de diagonales

Un punto marca el origen; las cuatro flechas cardinales se dibujan en orden derecha → arriba → izquierda → abajo, y después las cuatro flechas diagonales aparecen con un fundido a la vez; la nota inferior explica cómo se construyen las diagonales y el significado en el eje Z de `IN` / `OUT`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Arrow, Circle, Arc,
    BLUE, GREEN, RED, ORANGE, PURPLE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UL, UR, DL, DR,
    PI, TAU, DEGREES, compass_directions,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DirectionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("03-direction constants", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribe el título

        origin = Dot(ORIGIN, radius=0.07, color=WHITE)   #origen ORIGIN
        win.play(FadeIn(origin), run_time=0.8)   #muestra primero el origen
        lab0 = Text("ORIGIN", font_size=16, color=WHITE).next_to(origin, DOWN + LEFT, buff=0.25)   #nudge down-left: all four arrows start here
        win.play(FadeIn(lab0), run_time=0.7)   #etiqueta del origen

        mains = [("RIGHT", RIGHT, BLUE), ("UP", UP, GREEN),   #las cuatro direcciones cardinales
                 ("LEFT", LEFT, RED), ("DOWN", DOWN, ORANGE)]
        for nm, d, c in mains:   #dibuja las flechas en orden derecha → arriba → izquierda → abajo
            ar = Arrow(ORIGIN, 2.0 * d, buff=0, color=c, stroke_width=6)   #flecha de dirección de una unidad de longitud
            lb = Text(nm, font_size=20, color=c).next_to(ar.get_end(), d, buff=0.2)   #escribe el nombre de la constante fuera de la flecha
            win.play(Create(ar), run_time=1.0)   #dibuja la flecha
            win.play(FadeIn(lb), run_time=0.7)   #y luego añade su nombre

        diags = [("UR", UR), ("UL", UL), ("DL", DL), ("DR", DR)]   #las cuatro direcciones diagonales
        dgrp = VGroup()
        for nm, d in diags:   #diagonal = suma de dos direcciones cardinales, todas a la vez
            ar = Arrow(ORIGIN, 1.7 * d, buff=0, color=PURPLE, stroke_width=5)
            lb = Text(nm, font_size=18, color=PURPLE).next_to(ar.get_end(), d, buff=0.18)
            dgrp.add(ar, lb)
        win.play(FadeIn(dgrp), run_time=1.0)   #todo el grupo de flechas diagonales aparece con un fundido
        note = Text("UR = UP + RIGHT   |   IN / OUT = Z axis", font_size=18,
                    color=GREY_B).to_edge(DOWN)   #nota sobre cómo se construyen las diagonales y el eje Z
        win.play(FadeIn(note), run_time=0.8)   #la nota aparece con un fundido
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: coloca un punto blanco en el origen etiquetado como "ORIGIN" y luego dibuja una flecha del doble de longitud en cada dirección derecha → arriba → izquierda → abajo, con el nombre de la constante en el color correspondiente fuera de la flecha; las cuatro diagonales (`UR` / `UL` / `DL` / `DR`) se agrupan y aparecen con un fundido a la vez, y la nota inferior explica que "diagonal = suma de dos direcciones cardinales" y que `IN` / `OUT` recorren el eje Z.

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-directions.mp4" controls width="560"></video>

> Nota: las constantes de dirección son `numpy.ndarray` y **no** tienen alias más allá de `IN` / `OUT`: `IN = [0, 0, -1]` apunta hacia dentro de la pantalla y `OUT = [0, 0, 1]` hacia fuera; también puede escribir simplemente `UP + RIGHT` para una diagonal, ya que `UR` es solo su alias ya preparado.

## Constantes matemáticas `PI` / `TAU` / `DEGREES` y `compass_directions`

| Constante | Valor | Significado |
| --- | --- | --- |
| `PI` | `3.14159265…` | π |
| `TAU` | `2 * PI = 6.28318530…` | circunferencia/radio (radianes en una vuelta completa) |
| `DEGREES` | `TAU / 360 = 0.01745329…` | factor grado→radián: `30 * DEGREES` |

`compass_directions(n, start_vect=RIGHT, clockwise=False)` rota `start_vect` por `TAU / n` ` n ` veces, devolviendo `n` vectores de dirección equiespaciados alrededor de un círculo (`dot[0]` es la dirección inicial); úselo para brújulas, divisiones y flechas con ángulos iguales.

#### Ejemplo: dividir un círculo en 8 y tres longitudes de arco

La mitad izquierda usa `compass_directions(8, start_vect=RIGHT)` para colocar 8 puntos de dirección equiespaciados sobre un círculo auxiliar (el 0.º se marca como dirección inicial); la mitad derecha superpone tres arcos con el mismo centro —`TAU` (vuelta completa), `PI` (media vuelta) y `45 * DEGREES` (un arco de 45°)— y enumera los tres valores debajo.

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Arrow, Circle, Arc,
    BLUE, GREEN, RED, ORANGE, PURPLE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UL, UR, DL, DR,
    PI, TAU, DEGREES, compass_directions,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CompassMathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana manim llamada "self" a la ventana RTM llamada "win"
        title = Text("03-compass_directions", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribe el título

        # —— mitad izquierda: compass_directions rota start_vect n veces ——
        c = [-3.6, -0.4, 0]   #centro de la figura izquierda
        ring = Circle(radius=1.6, color=GREY_B, stroke_width=3).move_to(c)   #círculo auxiliar
        pts = compass_directions(8, start_vect=RIGHT)   #parte de la derecha y rota TAU/8 cada vez para obtener 8 direcciones
        dots = VGroup(*[Dot(1.6 * p + c, radius=0.07,
                            color=BLUE if i == 0 else YELLOW) for i, p in enumerate(pts)])   #el índice 0 es start_vect
        lab_l = Text("compass_directions(8, start_vect=RIGHT)", font_size=15, color=GREY_B)
        lab_l.move_to([-3.6, 1.7, 0])   #título de la figura izquierda
        lab_r = Text("dot[0] = start_vect", font_size=15, color=BLUE)
        lab_r.next_to(ring, DOWN, buff=0.35)   #el punto azul es la dirección inicial
        win.play(Create(ring), FadeIn(lab_l), run_time=1.0)   #círculo auxiliar y título
        win.play(FadeIn(dots), FadeIn(lab_r), run_time=1.0)   #8 puntos de dirección equiespaciados
        # —— mitad derecha: las tres constantes matemáticas TAU / PI / DEGREES ——
        cc = [3.0, 0.2, 0]   #centro de la figura derecha
        full = Arc(radius=1.5, start_angle=0, angle=TAU, arc_center=cc,
                   color=BLUE, stroke_width=4)   #una vuelta completa = TAU
        half = Arc(radius=1.5, start_angle=0, angle=PI, arc_center=cc,
                   color=GREEN, stroke_width=7)   #media vuelta = PI
        wedge = Arc(radius=1.5, start_angle=0, angle=45 * DEGREES, arc_center=cc,
                    color=RED, stroke_width=12)   #45° = 45 * DEGREES
        vals = VGroup(
            Text("TAU = 6.28319", font_size=17, color=BLUE),
            Text("PI = 3.14159", font_size=17, color=GREEN),
            Text("45 * DEGREES = 0.78540", font_size=17, color=RED),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)   #tres líneas de valores, con los mismos colores que los tres arcos
        vals.move_to([3.0, -2.4, 0])   #colocadas debajo de la figura derecha
        win.play(Create(full), run_time=1.3)   #dibuja primero la vuelta completa
        win.play(Create(half), run_time=1.0)   #luego superpone la media vuelta
        win.play(Create(wedge), run_time=0.8)   #por último el arco de 45°
        win.play(FadeIn(vals), run_time=1.0)   #las tres líneas de valores aparecen con un fundido
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: a la izquierda se dibuja un círculo auxiliar y `compass_directions(8, start_vect=RIGHT)` coloca 8 puntos de dirección equiespaciados, con el 0.º coloreado deliberadamente en azul para mostrar "es la dirección inicial".

A la derecha se dibujan tres arcos de grosores distintos con el mismo centro en el orden "vuelta completa → media vuelta → 45°", y tres líneas de valores del mismo color debajo indican los tamaños reales de `TAU`, `PI` y `45 * DEGREES`; para convertir grados en radianes, basta con multiplicar por `DEGREES`.

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-compass_math.mp4" controls width="560"></video>

> Nota:
>
> - `compass_directions` devuelve **vectores de dirección** (longitud 1); para colocar puntos debe multiplicar usted mismo por un radio (en el ejemplo, `1.6 * p + c`); `clockwise=True` rota en sentido contrario.
> - `Arc(angle=...)` toma **radianes**: escriba `45 * DEGREES`, no `45`.

## Tamaños, márgenes y tiempos por defecto (19)

| Constante | Valor | Significado | Constante | Valor | Significado |
| --- | --- | --- | --- | --- | --- |
| `START_X` | `30` | ancho inicial del lienzo (px, interno) | `START_Y` | `20` | alto inicial del lienzo (px, interno) |
| `DEFAULT_DOT_RADIUS` | `0.08` | radio por defecto de `Dot` / `Dot3D` | `DEFAULT_SMALL_DOT_RADIUS` | `0.04` | radio por defecto más pequeño de punto |
| `DEFAULT_DASH_LENGTH` | `0.05` | longitud de segmento por defecto de `DashedLine` | `DEFAULT_ARROW_TIP_LENGTH` | `0.35` | longitud por defecto de la punta de flecha |
| `SMALL_BUFF` | `0.1` | unidad de espaciado más pequeña | `MED_SMALL_BUFF` | `0.25` | unidad de espaciado pequeña-media |
| `MED_LARGE_BUFF` | `0.5` | unidad de espaciado media-grande | `LARGE_BUFF` | `1` | unidad de espaciado grande |
| `DEFAULT_MOBJECT_TO_EDGE_BUFFER` | `0.5` (= `MED_LARGE_BUFF`) | relleno por defecto de mobject→borde del fotograma | `DEFAULT_MOBJECT_TO_MOBJECT_BUFFER` | `0.25` (= `MED_SMALL_BUFF`) | relleno por defecto entre dos mobjects |
| `DEFAULT_POINTWISE_FUNCTION_RUN_TIME` | `3.0` | duración por defecto (s) de las animaciones del tipo `apply_points_function` | `DEFAULT_WAIT_TIME` | `1.0` | duración por defecto (s) de `self.wait()` |
| `DEFAULT_POINT_DENSITY_2D` | `25` | densidad de muestreo de curvas 2D | `DEFAULT_POINT_DENSITY_1D` | `10` | densidad de muestreo de curvas 1D |
| `DEFAULT_STROKE_WIDTH` | `4` | ancho de trazo por defecto | `DEFAULT_FONT_SIZE` | `48` | tamaño de fuente por defecto |
| `SCALE_FACTOR_PER_FONT_POINT` | `1/960` | factor punto tipográfico → escala | | | |

## Calidad de renderizado, renderizador y varios (10)

| Constante | Valor/Tipo | Significado | Constante | Valor/Tipo | Significado |
| --- | --- | --- | --- | --- | --- |
| `QUALITIES` | `dict[str, QualityDict]` | tabla de calidades: `fourk_quality(3840×2160@60, k)`, `production_quality(2560×1440@60, p)`, `high_quality(1920×1080@60, h)`, `medium_quality(1280×720@30, m)`, `low_quality(854×480@15, l)`, `example_quality(854×480@30, sin flag)` | `DEFAULT_QUALITY` | `"high_quality"` | calidad por defecto (`-ql/-qm/-qh` la sobrescriben) |
| `EPILOG` | `str` | texto de créditos al final del renderizado | `CONTEXT_SETTINGS` | `cloup.Context.settings` | ajustes de visualización de agrupación/restricciones de parámetros de la CLI |
| `SHIFT_VALUE` | `65505` | código de la tecla Shift del teclado (para atajos) | `CTRL_VALUE` | `65507` | código de la tecla Ctrl del teclado |
| `RESAMPLING_ALGORITHMS` | `dict` | mapa de nombres de algoritmos de cambio de tamaño de imagen: `nearest/none→NEAREST`, `bilinear/linear→BILINEAR`, `bicubic/cubic→BICUBIC` | `RendererType` | `Enum` | `RendererType.CAIRO` (2D/vectorial por defecto) y `RendererType.OPENGL`; `config.renderer = "cairo"/"opengl"` se convierte a él |
| `LineJointType` | `Enum` | estilo de unión de polilíneas: `AUTO=0`, `ROUND=1`, `BEVEL=2`, `MITER=3` (se usa mediante `joint_type=`) | `CapStyleType` | `Enum` | estilo de extremo de línea: `AUTO=0`, `ROUND=1`, `BUTT=2`, `SQUARE=3` (se usa mediante `cap_style=`) |

## Peso e inclinación de texto (constantes Pango; se pasan a `Text(weight=, slant=)`) (14)

| Constante | Significado | Constante | Significado |
| --- | --- | --- | --- |
| `NORMAL` | normal | `BOLD` | negrita |
| `ITALIC` | cursiva (nativa de la fuente) | `THIN` | extrafina (100) |
| `OBLIQUE` | oblicua | `ULTRALIGHT` | ultraligera (200) |
| `MEDIUM` | media (500) | `LIGHT` | ligera (300) |
| `SEMIBOLD` | seminegrita (600) | `SEMILIGHT` | semiligera (250) |
| `ULTRABOLD` | ultranegrita (800) | `BOOK` | peso de cuerpo book (400) |
| `HEAVY` | pesada (900) | `ULTRAHEAVY` | ultrapesada (950) |

## Constantes de mensajes de la CLI (4)

| Constante | Significado | Constante | Significado |
| --- | --- | --- | --- |
| `SCENE_NOT_FOUND_MESSAGE` | `"{} is not in the script"`: aviso de fallo al buscar una escena | `CHOOSE_NUMBER_MESSAGE` | aviso al elegir una escena/parámetro de forma interactiva |
| `INVALID_NUMBER_MESSAGE` | aviso de número de escena no válido | `NO_SCENE_MESSAGE` | aviso cuando el script no tiene escenas |

No demostrado: `START_X` / `DEFAULT_DOT_RADIUS` / `SMALL_BUFF` / `QUALITIES` / `EPILOG` / `SHIFT_VALUE` / `NORMAL` / `SCENE_NOT_FOUND_MESSAGE` y las otras 47 constantes de valor o texto puro: todas son valores por defecto y avisos que solo pueden "usarse de forma incidental" en pantalla y no pueden mostrar una diferencia por sí mismos; los valores provienen del mismo código fuente de manim y RTM los reutiliza bit a bit, por lo que se recogen en las tablas anteriores. Las partes visibles de las constantes de dirección y matemáticas ya están cubiertas por los dos ejemplos.

---

Véase también: [Funciones de ritmo](02-Rate-functions.md) | [Utilidades de vectores y geometría](04-Utilidades-de-vectores-y-geometría-1-space_ops.md)
