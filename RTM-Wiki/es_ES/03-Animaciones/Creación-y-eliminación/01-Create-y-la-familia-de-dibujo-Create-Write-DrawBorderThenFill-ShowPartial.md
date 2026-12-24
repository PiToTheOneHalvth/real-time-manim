# Create y la familia de dibujo: Create / Write / DrawBorderThenFill / ShowPartial

Esta sección cubre las clases clasificadas bajo «dibujarlo trazo a trazo»: todas recorren la ruta vectorial y hacen que un objeto exista desde la nada.

- `Create`: la animación de dibujo más estándar.
- `Write`: la animación de entrada más usada.
- `DrawBorderThenFill`: buena para formas que tienen relleno.
- `ShowPartial`: su clase base abstracta compartida.

## Parámetros

### `Create`

```python
Create(mobject, run_time=1.0, lag_ratio=1.0, **kwargs)
```

Hereda de `Create(Animation)` (implementación propia de RTM, `real_time_manim/animations/create.py`; **no** es una subclase de `ShowPartial`). Dibuja gradualmente **de principio a fin** a lo largo de la ruta vectorial: la animación de «dibujo» más estándar. La versión de RTM **no hace comprobación de tipos**; el valor por defecto `lag_ratio=1.0` hace que varios sub-trazos terminen **uno tras otro**.

> **Actualización del 2026-10-17 · importación**: la firma de esta página describe el `Create` **propio de RTM**, que debe importarse con `from real_time_manim.vulkan_bind import Create` (o `real_time_manim.animations`).
>
> El código de ejemplo importa desde el **nivel superior** de `real_time_manim`, por lo que obtiene la **versión integrada de ManimCE 0.21**:
>
> - `Create(ShowPartial)`
> - `introducer` está fijado en `True`
> - los objetos no vectoriales lanzan `TypeError`
>
> Las dos versiones comparten el mismo nombre, los mismos parámetros y el mismo uso; los ejemplos no dependen de esta diferencia.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(obligatorio) | el objeto a dibujar. **acepta** cualquier `VMobject`: `Square`/`Circle`/`Text`/`MathTex`/`Arrow`…; la versión propia de RTM no hace comprobación de tipos, así que un `Mobject` simple también se construye (la imagen sigue avanzando trazo a trazo) |
| `run_time` | `float` | `1.0` | segundos necesarios para terminar el dibujo; **acepta** cualquier número positivo |
| `lag_ratio` | `float` | `1.0` | proporción de escalonamiento de los sub-trazos; **acepta** `0`~`1`, `1.0` = dibujar uno tras otro, `0` = todos los trazos crecen al mismo tiempo |
| `introducer` | `bool` | `False` | añadir el objeto a la escena antes de reproducir. El `Create` propio de RTM **no fija** este parámetro (usa el `False` por defecto de `Animation`; pasar `True` explícitamente surte efecto). El ejemplo pasa `True` explícitamente, así que ambas versiones son equivalentes |
| resto | — | — | hereda `rate_func`/`remover`/`name`/`suspend_mobject_updating`/`reverse_rate_function`/`use_override` de `Animation` (véase [Ciclo de vida y parámetros comunes](../Comunes/01-Ciclo-de-vida-de-la-animación-y-parámetros-comunes-del-constructor.md)) |

> **Devuelve**: una instancia de `Create`.

#### Ejemplo: todos los parámetros comunes, letras dibujadas una tras otra mediante lag_ratio

Un único Text recibe todo el conjunto de parámetros comunes de `Animation`: `lag_ratio=0.3` hace que las letras se escalonen y aparezcan una tras otra, y el resto se nombra uno a uno.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-Create", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("Create(mobject, lag_ratio=0.3, introducer=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.1, rate_func=smooth, remover=False, ...)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma de dos líneas de "Create"
        obj1 = Text("Create", font_size=52, color=BLUE).next_to(lab1, DOWN, buff=0.7)   # las letras dibujadas trazo a trazo
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # la etiqueta aparece con fundido desde abajo
        win.play(
            Create(obj1,                               # parámetro "mobject"
                   lag_ratio=0.3,                      # parámetro "lag_ratio": las letras se dibujan una tras otra
                   introducer=True,                    # parámetro "introducer"
                   run_time=2.1,                       # parámetro "run_time"
                   rate_func=smooth,                   # parámetro "rate_func"
                   remover=False,                      # parámetro "remover": se conserva tras el dibujo
                   name="Create(Text)",                # parámetro "name"
                   suspend_mobject_updating=True,      # parámetro "suspend_mobject_updating"
                   reverse_rate_function=False,        # parámetro "reverse_rate_function"
                   use_override=True),                 # parámetro "use_override"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # pausa de 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: pasa todo el conjunto de parámetros comunes de `Animation` a `Create` de una vez; preste especial atención a `lag_ratio=0.3`.

- `lag_ratio=0.3`: cada letra del Text se dibuja con un escalonamiento del 30 % por turno (el valor por defecto `1.0` es una tras otra, y `0` hace crecer todos los trazos al mismo tiempo).
- `rate_func=smooth`: el final tiene suavizado.
- `remover=False`: las letras permanecen en pantalla después de dibujarse.
- `introducer=True`: no hace falta añadir el objeto a la escena a mano antes de reproducir.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-create.mp4" controls width="560"></video>

### `Write`

```python
Write(mobject, rate_func=linear, reverse=False, run_time=None, lag_ratio=None, **kwargs)
```

Hereda de `Write(DrawBorderThenFill) ← DrawBorderThenFill(Animation)`. Simula la «escritura a mano / dibujo a mano»: primero traza el contorno y luego rellena, apareciendo trazo a trazo; es la animación de entrada más usada; `Text`, `Tex`, `MathTex` y cualquier `VMobject` funcionan.

La tasa por defecto es `linear`. `run_time` y `lag_ratio` tienen ambos `None` por defecto y se eligen automáticamente según la complejidad del objeto (`run_time=1` cuando `length < 15`, si no `2`; `lag_ratio = min(4/length, 0.2)`); si los pasa explícitamente, prevalecen sus valores. `reverse=True` lo convierte en «escritura hacia atrás» y establece automáticamente `remover=True`, `introducer=False`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | —(obligatorio) | el objeto a escribir |
| `rate_func` | `Callable` | `linear` | **no recomendado cambiarlo**: la velocidad constante es lo que encaja con la intuición de la escritura a mano |
| `reverse` | `bool` | `False` | `True` escribe en orden inverso y usa `remover=True` por defecto (se elimina una vez escrito) |
| `run_time` | `float \| None` | `None` | **acepta** cualquier número positivo; si no se pasa, se elige a partir de la longitud como `1` o `2` |
| `lag_ratio` | `float \| None` | `None` | **acepta** `0`~`1`; si no se pasa, es `min(4/max(1,length), 0.2)` |
| resto | — | — | parámetros comunes de `Animation` + `stroke_width=2`/`stroke_color=None` de `DrawBorderThenFill` |

> **Devuelve**: una instancia de `Write`.

#### Ejemplo: escritura a mano lineal a velocidad constante que sobrescribe los valores automáticos de run_time / lag_ratio

«Hello Manim» se escribe con `Write`, con `run_time=1.5` / `lag_ratio=0.2` sobrescribiendo el valor por defecto basado en la longitud.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-Write", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l3 = Text("Write(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.4, lag_ratio=0.2, stroke_width=2, ...)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma de dos líneas de "Write"
        obj2 = Text("Hello Manim", font_size=48, color=GREEN).next_to(lab2, DOWN, buff=0.7)   # el texto que se escribe
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # la etiqueta aparece con fundido desde abajo
        win.play(
            Write(obj2,                                # parámetro "vmobject"
                  rate_func=linear,                    # parámetro "rate_func": escritura a mano a velocidad constante
                  reverse=False,                       # parámetro "reverse": escribir en orden hacia delante
                  run_time=2.4,                        # parámetro "run_time": sobrescribe el valor automático
                  lag_ratio=0.2,                       # parámetro "lag_ratio": sobrescribe el valor automático
                  stroke_width=2,                      # parámetro "stroke_width"
                  stroke_color=None),                  # parámetro "stroke_color"
            run_time=2.4,
        )
        win.play(Wait(1.6))   # pausa de 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `Write(obj2, rate_func=linear, run_time=1.5, lag_ratio=0.2, ...)` traza primero el contorno y luego rellena, escribiendo «Hello Manim» trazo a trazo. Solo la velocidad constante de `linear` parece escritura a mano; pasar `run_time` / `lag_ratio` explícitamente sobrescribe la lógica por defecto basada en la longitud (véase la nota).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-write.mp4" controls width="560"></video>

> Nota: cuando no se pasan `run_time` / `lag_ratio`, `Write` los elige a partir del número de letras (`length<15` → `run_time=1`, si no `2`; `lag_ratio=min(4/max(1,length), 0.2)`); páselos explícitamente para controlarlo con precisión; el ejemplo hace exactamente eso.

### `DrawBorderThenFill`

```python
DrawBorderThenFill(mobject, run_time=2.0, stroke_width=2, stroke_color=None,
                   rate_func=double_smooth, introducer=True, **kwargs)
```

Hereda de `DrawBorderThenFill(Animation)` (implementación propia de RTM). Es una **animación de dos etapas que dibuja primero el contorno y luego muestra el relleno**, y además es la clase padre directa de `Write`; pero no tiene lógica automática propia de `lag_ratio` ni subdivide trazo a trazo, así que encaja para hacer aparecer como un todo una «forma con relleno». La versión propia de RTM **no hace comprobación de tipos**.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(obligatorio) | el objeto vectorial que se anima; la versión propia de RTM no hace comprobación de tipos |
| `run_time` | `float` | `2` | duración total (compartida por las dos etapas). **acepta** cualquier número positivo |
| `rate_func` | `Callable` | `double_smooth` | cada una de las dos etapas recibe una pasada de suavizado, lo que da la sensación de «pausa y luego relleno»; **no recomendado cambiarlo** |
| `stroke_width` | `float` | `2` | ancho del contorno en la primera etapa. **acepta** cualquier número positivo |
| `stroke_color` | `str \| None` | `None` | color del contorno; cuando es `None` toma el color de trazo propio del objeto (o su color de relleno si no hay trazo) |
| `introducer` | `bool` | `True` | añadir a la escena antes de reproducir (la versión propia de RTM lo convierte en un parámetro explícito, por defecto `True`, y se puede pasar `False`) |
| resto | — | — | parámetros comunes de `Animation` |

> **Devuelve**: una instancia de `DrawBorderThenFill`.

#### Ejemplo: contorno azul con stroke_width=6 + relleno con pausas mediante double_smooth

Un cuadrado naranja sólido pasa por ambas etapas: primero se traza un contorno grueso con `stroke_width=6`, `stroke_color=BLUE`, luego hace una pausa antes de rellenarse de naranja.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderFillDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-DrawBorderThenFill", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l5 = Text("DrawBorderThenFill(vmobject, run_time=2.9,",
                  font_size=30, color=GREY_B)
        l6 = Text("    rate_func=double_smooth, stroke_width=6,",
                  font_size=30, color=GREY_B)
        l7 = Text("    stroke_color=BLUE, introducer=True)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma de tres líneas
        obj3 = (Square(side_length=1.8, color=ORANGE)
                .set_fill(ORANGE, 1.0).next_to(lab3, DOWN, buff=0.6))   # el cuadrado naranja relleno
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # la etiqueta aparece con fundido desde abajo
        win.play(
            DrawBorderThenFill(                        # parámetro "vmobject"
                obj3,
                run_time=2.9,                          # parámetro "run_time"
                rate_func=double_smooth,               # parámetro "rate_func": una pasada de suavizado por etapa
                stroke_width=6,                        # parámetro "stroke_width": un contorno más grueso
                stroke_color=BLUE,                     # parámetro "stroke_color": un contorno azul
                introducer=True),                      # parámetro "introducer"
            run_time=2.9,
        )
        win.play(Wait(1.6))   # pausa de 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: dos etapas — `DrawBorderThenFill` traza primero el contorno del cuadrado con una línea azul de `stroke_width=6` (`stroke_color=BLUE`), `double_smooth` hace que haya una pausa entre las dos etapas y luego entra el relleno naranja. A diferencia de `Write`, no subdivide trazo a trazo; el contorno completo aparece de una sola vez.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-border_fill.mp4" controls width="560"></video>

### `ShowPartial` (clase base abstracta, no recomendado usarla directamente)

```python
ShowPartial(mobject, **kwargs)
```

Hereda de `ShowPartial(Animation)` (**esta es una clase de ManimCE**: `ShowPartial` no está en la lista de exportación propia de las 39 animaciones de RTM, así que viene con la ManimCE integrada que se importa desde el nivel superior de `real_time_manim`).

Es una **clase base abstracta** y, en CE, es la clase padre de las animaciones que «muestran solo una parte del trazo en cada fotograma» (`Create`, `ShowPassingFlash`). Al construirse comprueba si el objeto tiene un método `pointwise_become_partial`, y lanza `TypeError` si no lo tiene.

Instanciarla directamente hace que, al reproducirse, se informe de `NotImplementedError("Please use Create or ShowPassingFlash")`, así que **los usuarios no deberían usarla directamente**; se incluye aquí solo para explicar la cadena de herencia en el lado de CE.

El `Create` / `ShowPassingFlash` **propios** de RTM **no** son sus subclases (cada uno hereda directamente de `Animation`). En RTM sí se puede reproducir pasándola directamente: `real_time_manim/compat.py` parchea `_get_bounds` y renderiza con límites al estilo de Create.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `VMobject \| OpenGLVMobject \| OpenGLSurface` | —(obligatorio) | el objeto que se anima |
| resto | — | — | parámetros comunes de `Animation` (esta clase no tiene parámetros adicionales) |

> **Devuelve**: una instancia de `ShowPartial` (**no la reproduzca directamente**, use `Create` / `ShowPassingFlash`).

#### Ejemplo: la clase base abstracta reproducida directamente, un círculo dibujado a lo largo de su ruta

Se construye y reproduce una vez `ShowPartial(obj4, run_time=1.3, introducer=True)` para ver el efecto de «dibujar una parte» que comparte con `Create` (se puede reproducir en RTM gracias al parche de compatibilidad).

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShowPartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-ShowPartial", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l8 = Text("ShowPartial(mobject, run_time=2.1, introducer=True)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # etiqueta de firma
        obj4 = Circle(radius=0.7, color=GREEN).next_to(l8, DOWN, buff=0.7)   # el círculo dibujado fotograma a fotograma
        win.play(FadeIn(l8, shift=DOWN), run_time=0.9)   # la etiqueta aparece con fundido desde abajo
        win.play(
            ShowPartial(obj4,                          # parámetro "mobject"
                        run_time=2.1,                  # parámetro "run_time"
                        introducer=True),              # parámetro "introducer"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # pausa de 0,1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: la clase base abstracta `ShowPartial(obj4, run_time=1.3)` se reproduce directamente — un círculo verde se dibuja a lo largo de su ruta desde el punto inicial hasta el final, igual que en la familia de `Create`; su valor es ser la clase padre de `Create` / `ShowPassingFlash`, así que el código normal no debería usarla directamente.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-showpartial.mp4" controls width="560"></video>

---

Véase también: [Ciclo de vida y parámetros comunes](../Comunes/01-Ciclo-de-vida-de-la-animación-y-parámetros-comunes-del-constructor.md) · [Eliminación inversa](02-Eliminación-inversa-Uncreate-Unwrite-Add.md) · [Revelado de subconjuntos](03-Revelar-submobjects-uno-a-uno-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md)
