# Transformaciones de emparejamiento: TransformMatchingShapes / Tex

Esta familia de transformaciones divide tanto la fuente como el destino en «partes» y luego las empareja por clave: cada parte recibe primero una **clave**, las partes con la misma clave se `Transform`an entre sí, y las partes con claves distintas se desvanecen / aparecen (o se transforman forzosamente, según los parámetros).

Escenas como la derivación de una fórmula o la reordenación de letras, donde «solo se mueven los términos que cambian», son su terreno natural.

## Parámetros

### `TransformMatchingShapes`

```python
TransformMatchingShapes(mobject, target_mobject, transform_mismatches=False,
                        fade_transform_mismatches=False, key_map=None, **kwargs)
```

Empareja por **forma**. Toma todos los submobjects con puntos de ambos lados, los normaliza (los mueve al origen, fija la altura en 1, conserva las coordenadas con 3 decimales) y calcula sus hashes: los hashes iguales cuentan como «la misma forma» y se transforman entre sí; las partes de origen no emparejadas se desvanecen y las partes de destino aparecen con un fundido de entrada.

Un uso típico es reordenar letras, como en `Text("abcdef")` → `Text("uvwxyz")`.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | la fuente (se elimina al terminar; `target_mobject` toma el relevo) |
| `target_mobject` | `Mobject` | — | el destino (se añade a la escena al terminar) |
| `transform_mismatches` | `bool` | `False` | `True`: las partes no emparejadas también se deforman forzosamente con `Transform` |
| `fade_transform_mismatches` | `bool` | `False` | `True`: las partes no emparejadas hacen la transición con `FadeTransformPieces` |
| `key_map` | `dict \| None` | `None` | especifica manualmente «claves distintas que aun así deben emparejarse»: `{source key: target key}` |
| `**kwargs` | … | — | se pasan a cada subtransformación interna (habitualmente `path_arc=PI/2`), además de los parámetros comunes de `Animation` |

> **Devuelve**: una instancia de `TransformMatchingShapes`.

#### Ejemplo: emparejamiento predeterminado por misma forma (`path_arc` a lo largo de un arco)

`abcdef` se reordena como `uvwxyz`. Con los parámetros predeterminados, las letras de la misma forma se intercambian a lo largo de un arco, mientras que las partes con forma distinta se desvanecen y las letras nuevas aparecen con un fundido de entrada.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-ShapesDefault", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l1 = Text("TransformMatchingShapes(src, tar, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l2 = Text("    fade_transform_mismatches=False, key_map=None, path_arc=PI/2)",
                  font_size=28, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma de dos líneas
        src = Text("abcdef", font_size=44).next_to(lab1, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar = Text("uvwxyz", font_size=44).move_to(src)   # target: the rearranged sentence
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # la etiqueta aparece con un fundido desde abajo
        self.add(src)   # añadir primero la fuente a la escena (se elimina al terminar y el destino toma el relevo)
        win.play(
            TransformMatchingShapes(                # parámetro "mobject" (fuente, se elimina al terminar)
                src,
                tar,                                # parámetro "target_mobject" (toma el relevo de la escena al terminar)
                transform_mismatches=False,         # parámetro "transform_mismatches": False, las partes con forma distinta se desvanecen y aparecen
                fade_transform_mismatches=False,    # parámetro "fade_transform_mismatches": False
                key_map=None,                       # parámetro "key_map": None, sin emparejamiento manual
                path_arc=PI / 2,                    # parámetro "path_arc" (**kwargs): las partes de la misma forma viajan a lo largo de un arco
            ),
            run_time=4.0,
        )
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: la frase de origen `src` primero se añade a la escena con `self.add`. `TransformMatchingShapes` normaliza cada letra de ambos lados y luego las empareja por el hash de su forma: las letras de la misma forma `h`/`e`/`o`… viajan a lo largo del arco `path_arc=PI/2` hasta sus posiciones en las nuevas palabras, y las letras que no coinciden se desvanecen en el sitio mientras las letras de destino aparecen con un fundido de entrada. Al terminar, se elimina la frase de origen y `tar` toma el relevo de la escena.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_default.mp4" controls width="560"></video>

#### Ejemplo: `transform_mismatches=True` fuerza una deformación

La misma frase se ejecuta de nuevo con una sola diferencia: `transform_mismatches=True`, de modo que las partes que no coinciden ya no se desvanecen y aparecen, sino que se deforman forzosamente mediante `Transform`.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesMismatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-ShapesMismatch", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l3 = Text("TransformMatchingShapes(src, tar, transform_mismatches=True, ...)",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # etiqueta de firma
        src2 = Text("abcdef", font_size=44).next_to(l3, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar2 = Text("uvwxyz", font_size=44).move_to(src2)   # target: the rearranged sentence
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # la etiqueta aparece con un fundido desde abajo
        self.add(src2)   # añadir primero la fuente a la escena (se elimina al terminar y el destino toma el relevo)
        win.play(
            TransformMatchingShapes(                # parámetro "mobject" (fuente, se elimina al terminar)
                src2,
                tar2,                               # parámetro "target_mobject" (toma el relevo de la escena al terminar)
                transform_mismatches=True,          # parámetro "transform_mismatches": True, las partes con forma distinta también se deforman forzosamente
                fade_transform_mismatches=False,    # parámetro "fade_transform_mismatches": False
                key_map=None,                       # parámetro "key_map": None, sin emparejamiento manual
                path_arc=PI / 2,                    # parámetro "path_arc" (**kwargs): las partes de la misma forma viajan a lo largo de un arco
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: la misma fuente y el mismo destino que el anterior, solo que `transform_mismatches=True`, así que las partes cuyos hashes no coinciden también se deforman forzosamente mediante `Transform` (una transformación brusca entre formas) en lugar de que cada una se desvanezca por su cuenta. Si se ponen ambos uno al lado del otro, se distinguen las dos formas de terminar: «desvanecerse y aparecer» frente a «deformación forzada».

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_mismatch.mp4" controls width="560"></video>

#### Ejemplo: emparejamiento manual de claves con `key_map`

`cat` → `hat`: `key_map` empareja manualmente la `"c"` de origen, con forma distinta, con la `"h"` de destino, de modo que solo la primera letra se intercambia y se transforma.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesKeyMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-ShapesKeyMap", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l4 = Text("key_map = {shape_key('c'): shape_key('h')}  # manual key pairing",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # etiqueta de firma
        l5 = Text("TransformMatchingShapes(cat, hat, key_map=key_map, ...)",
                  font_size=28, color=GREY_B).next_to(l4, DOWN, buff=0.06)   # segunda línea de firma
        lab2 = VGroup(l4, l5)
        src3 = Text("cat", font_size=52, color=GREY_B).next_to(lab2, DOWN, buff=0.8).shift(LEFT * 2.0)   # palabra de origen cat
        tar3 = Text("hat", font_size=52, color=GREY_B).move_to(src3)   # palabra de destino hat (solo cambia la primera letra)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # la etiqueta aparece con un fundido desde abajo
        self.add(src3)   # añadir primero la fuente a la escena (se elimina al terminar y el destino toma el relevo)
        key_map = {
            TransformMatchingShapes.get_mobject_key(src3[0]):   # la clave de forma de la letra de origen "c"
            TransformMatchingShapes.get_mobject_key(tar3[0]),   # la clave de forma de la letra de destino "h"
        }
        win.play(
            TransformMatchingShapes(                # parámetro "mobject" (fuente, se elimina al terminar)
                src3,
                tar3,                               # parámetro "target_mobject" (toma el relevo de la escena al terminar)
                transform_mismatches=False,         # parámetro "transform_mismatches": False
                fade_transform_mismatches=False,    # parámetro "fade_transform_mismatches": False
                key_map=key_map,                    # parámetro "key_map" (emparejamiento forzado "c" -> "h")
                path_arc=PI / 2,                    # parámetro "path_arc" (**kwargs): las partes de la misma forma viajan a lo largo de un arco
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `get_mobject_key(src3[0])` / `get_mobject_key(tar3[0])` calculan en el momento las claves de forma de la primera letra de origen `c` y de la primera letra de destino `h` (formas distintas, por lo que sus hashes son naturalmente distintos). Una vez que las dos claves se colocan en `key_map`, ese par de letras se empareja forzosamente: solo la primera letra se intercambia y se transforma, mientras que `a`/`t` permanecen en su sitio.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_keymap.mp4" controls width="560"></video>

### `TransformMatchingTex`

```python
TransformMatchingTex(mobject, target_mobject, transform_mismatches=False,
                     fade_transform_mismatches=False, key_map=None, **kwargs)
```

Empareja por el **`tex_string` del fragmento de LaTeX**: siempre que la cadena fuente TeX de alguna subparte sea la misma en ambos lados, se transforman entre sí — una gran herramienta para «mientras se deriva una fórmula, solo se mueven los términos que cambian y el resto permanece en su sitio». Para `Group`/`VGroup`, desciende recursivamente hasta las partes que realmente llevan un `tex_string`. (El ejemplo de MathTex se ha medido en RTM: MathTex pasa por el canal de conversión de Typst y la fórmula se renderiza carácter por carácter correctamente)

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | fuente |
| `target_mobject` | `Mobject` | — | destino |
| `transform_mismatches` | `bool` | `False` | si las partes no emparejadas se `Transform`an forzosamente |
| `fade_transform_mismatches` | `bool` | `False` | si las partes no emparejadas usan `FadeTransformPieces` |
| `key_map` | `dict \| None` | `None` | emparejamiento manual de claves `{source key: target key}` |
| `**kwargs` | … | — | parámetros de las subtransformaciones internas y los parámetros comunes de `Animation` |

> **Devuelve**: una instancia de `TransformMatchingTex`.

#### Ejemplo: `fade_transform_mismatches` contrastado con el comportamiento predeterminado

MathTex empareja por `tex_string`; la misma fórmula se ejecuta dos veces, `x²+y²=z²` → `x²=z²−y²`, primero con `fade_transform_mismatches=True` y luego de vuelta al comportamiento predeterminado para comparar.

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class MatchingTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("01-MatchingTex", font_size=34, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribir el título

        l6 = Text("TransformMatchingTex(eq1, eq2, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l7 = Text("    fade_transform_mismatches=True, key_map=None)",
                  font_size=28, color=GREY_B)
        lab3 = VGroup(l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # etiqueta de firma de dos líneas
        eq1 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").next_to(lab3, DOWN, buff=0.8)   # fórmula de origen x²+y²=z²
        eq2 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # fórmula de destino x²=z²−y²
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # la etiqueta aparece con un fundido desde abajo
        self.add(eq1)   # añadir primero la fórmula de origen a la escena (se elimina al terminar y el destino toma el relevo)
        win.play(
            TransformMatchingTex(                  # parámetro "mobject" (fuente, se elimina al terminar)
                eq1,
                eq2,                                # parámetro "target_mobject" (toma el relevo de la escena al terminar)
                transform_mismatches=False,         # parámetro "transform_mismatches": False
                fade_transform_mismatches=True,     # parámetro "fade_transform_mismatches": True, las partes con forma distinta usan FadeTransformPieces
                key_map=None,                       # parámetro "key_map": None, sin emparejamiento manual
            ),
            run_time=3.7,
        )
        # comparación con el comportamiento predeterminado de la misma transformación: las partes con forma distinta se desvanecen / aparecen directamente
        eq3 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").move_to(eq1)   # comparación: se vuelve a cambiar la fórmula de origen
        eq4 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # comparación: la misma fórmula de destino
        l8 = VGroup(
            Text("(default) transform_mismatches=False,", font_size=28, color=GREY_B),
            Text("          fade_transform_mismatches=False", font_size=28, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #comparison label: two lines so it is not clipped
        win.play(FadeOut(VGroup(lab3, eq2)), FadeIn(l8, shift=DOWN), run_time=1.0)   #swap labels; the result makes room
        self.add(eq3)   # añadir a la escena la fórmula de origen de la comparación
        win.play(
            TransformMatchingTex(                  # parámetro "mobject" (fuente, se elimina al terminar)
                eq3,
                eq4,                                # parámetro "target_mobject" (toma el relevo de la escena al terminar)
                transform_mismatches=False,         # parámetro "transform_mismatches": False
                fade_transform_mismatches=False,    # parámetro "fade_transform_mismatches": False, las partes con forma distinta se desvanecen y aparecen directamente
                key_map=None,                       # parámetro "key_map": None, sin emparejamiento manual
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: `x²+y²=z²` se transforma en `x²=z²−y²`. Las cadenas fuente TeX de `x²`/`=`/`z²` son las mismas en ambos lados, así que permanecen en su sitio; solo `+`/`y²` y `−`/`y²` se mueven.

La primera pasada tiene `fade_transform_mismatches=True`, así que las partes con forma distinta hacen la transición con `FadeTransformPieces`; después de cambiar la etiqueta, la segunda pasada usa el comportamiento predeterminado, en el que las partes con forma distinta se desvanecen y las partes nuevas aparecen directamente. Si se ponen ambas una al lado de la otra, se aprecia la diferencia del parámetro.

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-tex.mp4" controls width="560"></video>

> Nota:
>
> - `TransformMatchingShapes` / `TransformMatchingTex` se importan desde `real_time_manim.vulkan_bind` (implementación propia de RTM, véase el registro de correcciones al inicio).
> - Las claves de `key_map` deben calcularse en el momento con `Class.get_mobject_key(part)`, por ejemplo `TransformMatchingShapes.get_mobject_key(src3[0])`; recuerde emparejar la clave de origen con la clave de destino y no escriba la dirección al revés.
> - Recuerde hacer `self.add` del objeto de origen a la escena primero: la fuente se elimina al terminar y el destino toma el relevo.

### `TransformMatchingAbstractBase` (clase base abstracta)

```python
TransformMatchingAbstractBase(mobject, target_mobject, transform_mismatches=False,
                              fade_transform_mismatches=False, key_map=None, **kwargs)
```

La **clase base abstracta** de las dos clases anteriores; define dos hooks estáticos: `get_mobject_parts` (dividir en partes) y `get_mobject_key` (calcular claves). Si se instancia directamente, las llamadas a los hooks lanzan `raise NotImplementedError`; solo es necesario crear una subclase para personalizar el «emparejamiento por contenido de texto / por un atributo personalizado».

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | fuente |
| `target_mobject` | `Mobject` | — | destino |
| `transform_mismatches` | `bool` | `False` | si las partes no emparejadas se `Transform`an forzosamente |
| `fade_transform_mismatches` | `bool` | `False` | si las partes no emparejadas usan `FadeTransformPieces` |
| `key_map` | `dict \| None` | `None` | emparejamiento manual de claves `{source key: target key}` |
| `**kwargs` | … | — | parámetros de las subtransformaciones internas y los parámetros comunes de `Animation` |

> **Devuelve**: una instancia de la clase base (**no se puede reproducir directamente**).
>
> **Reglas para tratar las partes no emparejadas** (compartidas por las tres clases):
>
> - `transform_mismatches=True` → se usa `Transform`;
> - `fade_transform_mismatches=True` → se usa `FadeTransformPieces`;
> - ambos `False` (predeterminado) → las partes de origen hacen `FadeOut` hacia el destino y las partes de destino hacen `FadeIn` hacia el origen.
>
> Para personalizar el emparejamiento, cree una subclase e implemente los dos hooks (el ejemplo `MatchByColor` del manual usa `submobjects` + `str(get_color())` como clave).

### `TransformMatchingStrings` (el «emparejamiento por cadena» mencionado en el manual)

La capacidad de emparejar por contenido de cadena ya la cubre `TransformMatchingTex` (por `tex_string`). Se ha medido que importarlo directamente lanza:

```text
ImportError: cannot import name 'TransformMatchingStrings' from 'manim'
(C:\...\Lib\site-packages\manim\__init__.py). Did you mean: 'TransformMatchingShapes'?
```

No demostrable: `TransformMatchingAbstractBase` es una clase base abstracta (`get_mobject_key` directamente `raise NotImplementedError`) y no se puede reproducir directamente; el emparejamiento personalizado (por ejemplo, por color) requiere crear una subclase e implementar los dos hooks. `TransformMatchingStrings` no existe en ninguno de los dos motores actuales (véase la subsección anterior y el error sin procesar).

---

Véase también: [Crear y la familia del dibujo](../Creación-y-eliminación/01-Create-y-la-familia-de-dibujo-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Escribir y desescribir](../Texto-y-números/01-Escritura-y-borrado-letra-a-letra-AddTextLetterByLetter-y-compañía.md)
