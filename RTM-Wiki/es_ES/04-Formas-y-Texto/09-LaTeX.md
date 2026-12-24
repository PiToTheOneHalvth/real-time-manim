# LaTeX

Esta sección cubre las tres clases de composición tipográfica `Tex` / `MathTex` / `SingleStringMathTex`: mezclar texto normal con fórmulas, fórmulas puras (con partes separables) y la fórmula de una sola cadena más ligera. Cada clase incluye un ejemplo.

> **Tanto RTM como ManimCE pasan por LaTeX**: `Tex` / `MathTex` necesitan una distribución de LaTeX utilizable en la máquina; si no desea instalar LaTeX, use [Typst](10-Typst.md) (`Typst` / `TypstMath`, o simplemente escriba `MathTex` y deje que RTM lo dirija automáticamente).
>
> **El primer renderizado espera al compilador**: con una caché fría, una compilación de LaTeX puede tardar de 1 a 2 segundos; con una ventana visible, RTM muestra un pequeño aviso de «compilando fórmula» (véase [Inicio rápido](../00-Introducción/02-Inicio-rápido.md)); no se trata de un bloqueo.

## Parámetros

### `Tex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, tex_environment: str = "document", **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | obligatorio | mezclar texto normal con fórmulas; las fórmulas van dentro de `$...$`, p. ej., el `r"The area is $A = \pi r^2$."` del ejemplo |
| `font_size` | `float` | `48` | tamaño de fuente; el ejemplo usa 40 / 48 / 36 |
| `color` | `ManimColor \| None` | `None` | color general (el texto normal y las fórmulas cambian juntos); el ejemplo usa `TEAL` |
| `tex_environment` | `str` | `"document"` | entorno de LaTeX externo; el ejemplo lo cambia a `"align*"` (un entorno matemático) |

#### Ejemplo: tamaño de fuente / color / cambio de entorno

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana de RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana de RTM llamada "win"
        title = Text("09-Tex", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— predeterminado: escribir fórmulas en $...$ dentro del texto normal; font_size controla el tamaño general ——
        t1 = Tex(r"The area is $A = \pi r^2$.", font_size=40).move_to([0, 1.5, 0])   # los parámetros "*tex_strings / font_size"
        win.play(Write(t1), FadeIn(cap("Tex(...font_size=40)", t1)), run_time=1.3)

        # —— color: el color general (el texto normal y las fórmulas cambian juntos) ——
        t2 = Tex(r"$E = mc^2$", font_size=48, color=TEAL).move_to([0, 0.2, 0])   # el parámetro "color"
        win.play(Write(t2), FadeIn(cap("color=TEAL", t2)), run_time=1.3)

        # —— tex_environment: cambiar a un entorno matemático ("document" por defecto) ——
        t3 = Tex(r"a + b = c", font_size=36,
                 tex_environment="align*").move_to([0, -1.4, 0])   # el parámetro "tex_environment"
        win.play(Write(t3), FadeIn(cap('tex_environment="align*"', t3)), run_time=1.3)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana de RTM


# ===== Ejemplo 2: MathTex —— fórmulas puras con partes separables ===========
```

Qué hace este código:

- La primera es texto normal mezclado (`$A = \pi r^2$` es una fórmula en línea, tamaño de fuente 40).
- La segunda contiene solo una fórmula, coloreada por completo de `TEAL`.
- La tercera cambia `tex_environment` a `"align*"` para ver cómo se distribuye el mismo contenido en un entorno matemático.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-tex.mp4" controls width="560"></video>

> Nota: con `tex_environment="document"` **no** use `\\` para romper líneas manualmente (no compila, de forma consistente en ambos motores en las pruebas); para obtener un salto de línea, divida en varios objetos `Tex` o cambie a un entorno como `align*`/`gather*`.

### `MathTex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | obligatorio | cada argumento posicional es una parte; `{{ }}` luego divide una parte en varias (véase [métodos de partes](09b-Métodos-de-partes-de-MathTex-listas-y-títulos.md)) |
| `font_size` | `float` | `48` | tamaño de fuente; el ejemplo usa 48 / 44 |
| `color` | `ManimColor \| None` | `None` | color general; el ejemplo usa `ORANGE` |

#### Ejemplo: una cadena de fórmula completa / colorear partes explícitas / estilo general

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MathTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana de RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana de RTM llamada "win"
        title = Text("09-MathTex", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— predeterminado: cada argumento posicional es una parte; una sola cadena puede contener varios $...$ ——
        m1 = MathTex(r"x^2 + y^2 = z^2", font_size=48).move_to([0, 1.4, 0])   # el parámetro "*tex_strings"
        win.play(Write(m1), FadeIn(cap("MathTex(r\"x^2 + y^2 = z^2\")", m1)), run_time=1.5)

        # —— partes explícitas: cada parte es su propia unidad, útil para colorear una más adelante ——
        m2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=48).move_to([0, 0.0, 0])   # la división de partes con "{{ }}"
        m2[0].set_color(RED)
        m2[2].set_color(GREEN)
        m2[4].set_color(BLUE)
        win.play(Write(m2), FadeIn(cap("each part coloured separately", m2)), run_time=1.5)

        # —— color / font_size: el estilo general ——
        m3 = MathTex(r"\int_0^1 x^2\,dx = \frac{1}{3}", font_size=44,
                     color=ORANGE).move_to([0, -1.6, 0])   # los parámetros "color / font_size"
        win.play(Write(m3), FadeIn(cap("color=ORANGE, font_size=44", m3)), run_time=1.5)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana de RTM


# ===== Ejemplo 3: SingleStringMathTex —— una sola cadena de fórmula ===========
```

Qué hace este código: el primero escribe directamente una cadena de fórmula completa; el segundo usa `{{ }}` para dividir `x^2+y^2=z^2` en cinco partes y colorea las partes `x`/`y`/`z` de rojo, verde y azul; el tercero es una integral definida, con `color=ORANGE` y tamaño de fuente 44.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-mathtex.mp4" controls width="560"></video>

> Nota: dentro de `MathTex` no se vuelve a escribir `$` (ya está en modo matemático); para obtener por partes, divida explícitamente, porque `{{ }}` dentro de una sola cadena solo separa la primera parte (de forma consistente en ambos motores en las pruebas).

### `SingleStringMathTex`

```python
def __init__(self, tex_string: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `tex_string` | `str` | obligatorio | toma **una** sola cadena y no divide partes; es la hoja de glifos de `Text` / `MathTex` |
| `font_size` | `float` | `48` | tamaño de fuente; el ejemplo usa 44 / 64 |
| `color` | `ManimColor \| None` | `None` | color general; el ejemplo usa `TEAL` |

#### Ejemplo: una suma / colorear la cadena completa / aumentar el tamaño de fuente

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class SingleStringDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana de RTM
        win.scene = self   # vincular la escena de manim llamada "self" a la ventana de RTM llamada "win"
        title = Text("09-SingleStringMathTex", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=0.9)   # escribir el título

        # —— toma una sola cadena: sin división de partes, el objeto de fórmula más ligero ——
        s1 = SingleStringMathTex(r"\sum_{i=1}^{n} i = \frac{n(n+1)}{2}",
                                 font_size=44).move_to([0, 1.2, 0])   # el parámetro "tex_string"
        win.play(Write(s1), FadeIn(cap("SingleStringMathTex(sum)", s1)), run_time=1.5)

        # —— diferencia con MathTex: tiene una sola parte, así que no se puede obtener por partes ——
        s2 = SingleStringMathTex(r"[a, b] = [c, d]", font_size=44,
                                 color=TEAL).move_to([0, -0.4, 0])
        win.play(Write(s2), FadeIn(cap("one object for the whole string (color=TEAL)", s2)), run_time=1.5)

        # —— cambie font_size una vez más para ver el escalado ——
        s3 = SingleStringMathTex(r"f(x) = e^{-x^2}", font_size=64).move_to([0, -2.2, 0])
        win.play(Write(s3), FadeIn(cap("font_size=64", s3)), run_time=1.5)
        win.play(Wait(1.6))   # mantener para ver el resultado
        win.close()   # cerrar la ventana de RTM
```

Qué hace este código:

- La primera es una fórmula de suma (tamaño 44).
- La segunda colorea toda la cadena de `TEAL`.
- La tercera aumenta `font_size` a 64 para ver el escalado proporcional; las tres son una sola parte sin subpartes que dividir.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-singlestring.mp4" controls width="560"></video>

> Nota: `SingleStringMathTex` es el más ligero de los tres (una sola capa de hojas de glifos) y se adapta a casos en los que una fórmula solo necesita mostrarse, no dividirse en partes; para colorear por términos, use `MathTex` y divida explícitamente.

---

Véase también: [Subcadenas y listas](09b-Métodos-de-partes-de-MathTex-listas-y-títulos.md) · [Typst](10-Typst.md) · [Text](08-Text.md)
