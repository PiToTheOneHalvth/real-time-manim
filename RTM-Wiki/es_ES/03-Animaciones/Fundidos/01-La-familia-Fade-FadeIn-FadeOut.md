# La familia Fade: FadeIn / FadeOut

Las animaciones de entrada y desaparición más usadas: `FadeIn` aparece desde «totalmente transparente + (opcional) desplazamiento/escala» hasta el estado normal; `FadeOut` se desvanece en sentido inverso y se elimina automáticamente de la escena; `shift` / `target_position` / `scale` se combinan en un efecto compuesto de desplazamiento, escalado y opacidad.

## Parámetros

### `FadeIn`

```python
FadeIn(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> En el código fuente, `FadeIn.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)` (implementación propia de RTM, `real_time_manim/animations/fade_in.py`). La línea anterior es la **firma combinada realmente utilizable**, la misma en ambas versiones.

Hereda de `FadeIn(Animation)`. Los tres parámetros opcionales controlan una cosa cada uno:

- `shift` decide la dirección;
- `target_position` decide la posición inicial;
- `scale` decide el tamaño inicial.

En el lado de RTM, `introducer` **no está fijado** (por defecto `False`; pasar `True` explícitamente tiene efecto y es inofensivo).

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(obligatorio) | uno o más (más de 1 se envuelve en un `Group`). Pase al menos uno: la versión CE lanza `ValueError("At least one mobject must be passed.")`, mientras que la versión propia de RTM no da error con `mobjects` vacío y simplemente no tiene objeto que animar |
| `shift` | `np.ndarray \| None` | `None` | el vector de desplazamiento al aparecer (entra desde `-shift`). **acepta** `UP`/`DOWN`/`LEFT`/`RIGHT`/cualquier vector; cuando es `None` y no se da `target_position`, es `ORIGIN` (un cambio puro de opacidad) |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | la posición inicial de aparición. **acepta** coordenadas o un mobject (toma su **centro** y calcula automáticamente `shift = target_position - mobject.get_center()`) |
| `scale` | `float` | `1` | el factor de escala inicial: aparece mientras escala desde `scale` veces hasta el tamaño original. **acepta** cualquier número positivo. Desde 2026-10-16 también tiene efecto en **VMobjects hoja** (`Circle`/`Square`/`Dot`) (antes solo funcionaba en contenedores con submobjects y las hojas se ignoraban silenciosamente) |
| `introducer` | `bool` | `False` | **no está fijado** en el lado de RTM y se puede pasar (por defecto `False`) |
| resto | — | — | parámetros comunes de `Animation` (`run_time=1.0`, `rate_func=smooth`, `lag_ratio=0`, `name`, `suspend_mobject_updating`, `reverse_rate_function`, `use_override`). El `FadeIn` propio de RTM **no es una subclase de `Transform`** y no tiene parámetros `path_arc` / `path_func` (si se pasan, `**kwargs` se los traga y no tienen efecto) |

> **Devuelve**: una instancia de `FadeIn`.

#### Ejemplo: los tres estilos de entrada shift / scale / target_position

El cuadrado `FadeIn(sq, shift=DOWN, scale=0.5, ...)` vuelve a crecer hasta su sitio desde abajo a la mitad de tamaño, y el círculo `FadeIn(ci, target_position=ORIGIN, ...)` entra desplazándose desde el centro de la imagen.

La misma fila también nombra uno por uno los parámetros comunes de `Animation` `run_time` / `lag_ratio` / `name`, etc., y coloca los dos `FadeIn` en un mismo `win.play` para que terminen juntos.

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    smooth, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-FadeIn", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   #write the title
        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=24, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')",
                  font_size=24, color=GREY_B)
        l3 = Text("FadeIn(c, target_position=ORIGIN)", font_size=24, color=GREY_B)
        lab1 = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #two-line "FadeIn" signature label

        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # objeto de demostración "sq"
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # objeto de demostración "ci"
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # la etiqueta aparece desde abajo
        win.play(
            FadeIn(sq,                               # uno de "*mobjects"
                   shift=DOWN,                       # parámetro "shift": entra desde abajo
                   scale=0.5,                        # parámetro "scale": vuelve a tamaño completo desde la mitad
                   run_time=1.8,                     # parámetro "run_time"
                   lag_ratio=0.0,                    # parámetro "lag_ratio"
                   name="FadeIn(Square)",            # parámetro "name"
                   suspend_mobject_updating=True,    # parámetro "suspend_mobject_updating"
                   reverse_rate_function=False,      # parámetro "reverse_rate_function"
                   use_override=True),               # parámetro "use_override"
            FadeIn(ci,                               # el segundo de "*mobjects" (otra instancia)
                   target_position=ORIGIN,           # parámetro "target_position": entra desplazándose desde el centro
                   run_time=1.8),                    # parámetro "run_time"
            run_time=1.8, rate_func=smooth,          # "rate_func" a nivel de play
        )
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: la etiqueta primero muestra la llamada completa y luego los dos objetos aparecen por separado.

- El cuadrado «vuelve a crecer» hasta su sitio desde abajo a la mitad de tamaño: `shift` da la dirección y `scale` el tamaño inicial.
- El círculo entra desplazándose desde el centro de la imagen `ORIGIN`: `target_position` da el punto de inicio.

Dentro de los paréntesis, `run_time` / `lag_ratio` / `name` / `suspend_mobject_updating` / `reverse_rate_function` / `use_override` son todos parámetros comunes de `Animation`; véase [Ciclo de vida y parámetros comunes](../Comunes/01-Ciclo-de-vida-de-la-animación-y-parámetros-comunes-del-constructor.md) para una explicación línea por línea. Cuando termina la aparición, los objetos permanecen en la escena sin cambios.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadein.mp4" controls width="560"></video>

### `FadeOut`

```python
FadeOut(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> Igual que `FadeIn`: el `FadeOut.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)` propio de RTM, con los tres parámetros opcionales tomados de la clase padre `_Fade`. La línea anterior es la **firma combinada realmente utilizable**, la misma en ambas versiones.

Hereda de `FadeOut(Animation)`. El objeto **se desvanece** hasta desaparecer y se elimina automáticamente de la escena al terminar.

`remover=True` es un **valor fijo** en la versión propia de RTM: primero llama a `super.__init__` y luego sobrescribe `self.remover = True`, así que pasar `remover=False` se sobrescribe.

Algo como `shift=UP*2` puede producir un efecto de «alejarse desplazándose», y `target_position=other` puede hacer que un objeto se desvanezca hacia otro objeto.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(obligatorio) | uno o más (más de 1 se envuelve en un `Group`). Pase al menos uno: la versión CE lanza `ValueError`, mientras que la versión propia de RTM no da error pero no tiene objeto que animar |
| `shift` | `np.ndarray \| None` | `None` | el vector de desplazamiento al desvanecerse (sale desplazándose en esa dirección). **acepta** lo mismo que `FadeIn`; cuando es `None` y no se da `target_position`, es `ORIGIN` (se desvanece en el sitio) |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | la posición final del desvanecimiento. **acepta** coordenadas o un mobject (toma el centro y calcula `shift` automáticamente) |
| `scale` | `float` | `1` | el factor de escala final: se encoge a `scale` veces durante el desvanecimiento. **acepta** cualquier número positivo. Desde 2026-10-16 también tiene efecto en **VMobjects hoja** (igual que `FadeIn`) |
| resto | — | — | mismos que `FadeIn`: parámetros comunes de `Animation` (`introducer` por defecto `False` y se puede pasar, `remover` está **fijado en `True`**). La versión propia de RTM tiene además un método interno `_park_opacity(mob, value)` (deja la opacidad de la animación en el nodo que visita el recorrido de pintura, por lo que solo las subclases con wrappers separados necesitan sobrescribirlo), un parámetro no público |

> **Devuelve**: una instancia de `FadeOut`.

#### Ejemplo: deriva con shift / encogimiento con scale / desvanecimiento con target_position

El cuadrado y el círculo que dejó el segmento anterior se colocan primero de forma estática en la escena y luego se demuestran con dos `FadeOut`:

- `FadeOut(sq, shift=UP, ...)` hace que el cuadrado se desplace hacia arriba;
- `FadeOut(ci, scale=0.3, target_position=ORIGIN, ...)` hace que el círculo se encoja al 30 % mientras se desvanece hacia el centro.

La etiqueta de intercambio también se cambia por una nueva con un `FadeOut`.

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    linear, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeOutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-FadeOut", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=30, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')   FadeIn(c, target_position=ORIGIN)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # la etiqueta de firma que dejó el segmento anterior
        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # el objeto "sq" que se va a desvanecer
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # el objeto "ci" que se va a desvanecer
        self.add(lab1, sq, ci)   # colocar primero los objetos de demostración en la escena de forma estática (el protagonista de este ejemplo es "FadeOut")
        l3 = Text("FadeOut(sq, shift=UP, run_time=1.7)   FadeOut(ci, scale=0.3, ...)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # la etiqueta de intercambio (en el mismo lugar que lab1)
        win.play(FadeOut(lab1), FadeIn(l3, shift=DOWN), run_time=0.9)   # la etiqueta antigua se desvanece y la nueva entra en el sitio
        win.play(
            FadeOut(sq,                              # uno de "*mobjects"
                    shift=UP,                        # parámetro "shift": se desplaza hacia arriba al salir
                    run_time=1.7,                    # parámetro "run_time"
                    lag_ratio=0.0),                  # parámetro "lag_ratio"
            FadeOut(ci,                              # el segundo de "*mobjects"
                    scale=0.3,                       # parámetro "scale": se encoge a 0.3 veces durante el desvanecimiento
                    target_position=ORIGIN,          # parámetro "target_position": se desvanece hacia el centro
                    run_time=1.7,                    # parámetro "run_time"
                    name="FadeOut(Circle)"),         # parámetro "name"
            run_time=1.7, rate_func=linear,          # "rate_func" a nivel de play
        )
        win.play(FadeOut(l3), run_time=0.9)   # la etiqueta también se desvanece
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el «resultado» del segmento anterior se coloca directamente en la escena con `self.add` (el protagonista de este segmento es el desvanecimiento, así que no hace falta representar otra vez la entrada), y un `FadeOut(lab1)` al principio cambia la etiqueta antigua por una nueva.

Luego el cuadrado con `shift=UP` se desplaza hacia arriba, y el círculo con `scale=0.3` se encoge al 30 % y con `target_position=ORIGIN` se desvanece hacia el centro.

Cuando `FadeOut` termina, elimina automáticamente el objeto de la escena (`remover=True`), así que después de que la etiqueta se desvanezca al final, la imagen se cierra limpiamente.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadeout.mp4" controls width="560"></video>

### «Cambio de página» al estilo del manual: `AnimationGroup` uno por uno

El clásico recurso de cambio de página del manual: un `AnimationGroup(FadeOut(old, shift=UP), FadeIn(new1, new2, shift=UP), lag_ratio=0.0)` saca el objeto antiguo hacia arriba mientras los nuevos objetos entran desde abajo al mismo tiempo (véase [AnimationGroup y proporciones de retardo](../Composición/01-AnimationGroup-y-proporciones-de-retardo-LaggedStart-LaggedStartMap.md) para los parámetros propios de `AnimationGroup` y más usos).

`AnimationGroup` importado desde el nivel superior de `real_time_manim` funciona normalmente en RTM, y el ejemplo lo usa. La **versión propia** de RTM hacía antes que esta combinación «sacara como de costumbre, pero faltara la entrada»; se corrigió el 2026-10-16 y ahora funcionan ambas versiones (véase la nota siguiente).

#### Ejemplo: uno sale y otro entra

Primero se dibuja un cuadrado rojo con `Create`; luego un `AnimationGroup(FadeOut(x, shift=UP), FadeIn(ya, yb, shift=UP), lag_ratio=0.0)` lo cambia por un «círculo amarillo + triángulo verde».

```python
from real_time_manim import Scene, Square, Circle, Triangle, Text, \
    RED, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, \
    AnimationGroup, Create, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class SwapGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-AnimationGroup swap", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l4 = Text("AnimationGroup(FadeOut(x, shift=UP), FadeIn(y1, y2, shift=UP))",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # etiqueta de firma de la combinación
        x = (Square(side_length=1.2, color=RED).set_fill(RED, 0.6)
             .next_to(l4, DOWN, buff=0.7).shift(LEFT * 2.0))   # el cuadrado rojo "x" que se va a intercambiar
        ya = Circle(radius=0.5, color=YELLOW).move_to(x)   # objeto de entrada uno: apilado en la posición original de "x"
        yb = (Triangle(color=GREEN).scale(0.9)
              .next_to(l4, DOWN, buff=0.7).shift(RIGHT * 2.0))   # objeto de entrada dos
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)   # la etiqueta aparece desde abajo
        win.play(Create(x), run_time=1.3)   # dibujar primero el cuadrado que se va a intercambiar
        win.play(
            AnimationGroup(
                FadeOut(x, shift=UP),                # salida: se desplaza hacia arriba
                FadeIn(ya, yb, shift=UP),            # entrada: los nuevos objetos aparecen desde abajo
                lag_ratio=0.0,                       # parámetro "lag_ratio": suben y bajan a la vez
            ),
            run_time=2.0,
        )
        win.play(Wait(1.6))   # pausa de 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `AnimationGroup` pone la «salida» y la «entrada» en el mismo `win.play`, y `lag_ratio=0.0` hace que las dos mitades suban y bajen a la vez; en el video, mientras el cuadrado rojo se aleja desplazándose hacia arriba, el círculo amarillo y el triángulo verde aparecen desde abajo en la posición original de «x», visualmente como si una tarjeta vieja fuera reemplazada por tarjetas nuevas.

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-swap.mp4" controls width="560"></video>

> Nota:
>
> - Los `introducer`/`remover` de `FadeIn`/`FadeOut` **en la versión CE** son valores fijos del constructor, así que no los pase explícitamente (provoca un `TypeError`); la versión propia de RTM acepta `FadeIn(introducer=...)`.
> - `FadeTransform` / `FadeTransformPieces` pertenecen al capítulo de «transformaciones» y no están en esta página.

No demostrable:

- `introducer`: el `FadeIn` propio de RTM **no lo fija** y se puede pasar (por defecto `False`); solo la versión CE lo fija en `True` y pasarlo provoca un `TypeError`; no hay diferencia visual entre las dos versiones. El `remover` de `FadeOut` está fijado en `True` en ambos lados, sin diferencia.
- `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` / `replace_mobject_with_target_in_scene`: los `FadeIn`/`FadeOut` propios de RTM no son subclases de `Transform` y no tienen ninguno de estos parámetros (si se pasan, se los traga `**kwargs` y no se notan en una aparición/desaparición pura).
- `*mobjects` vacío: la versión CE lanza `ValueError`, la versión propia de RTM no da error, y ninguna tiene una imagen visible.

---

Véase también: [Ciclo de vida y parámetros comunes](../Comunes/01-Ciclo-de-vida-de-la-animación-y-parámetros-comunes-del-constructor.md) · [Create y la familia de dibujo](../Creación-y-eliminación/01-Create-y-la-familia-de-dibujo-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Eliminación inversa](../Creación-y-eliminación/02-Eliminación-inversa-Uncreate-Unwrite-Add.md)
