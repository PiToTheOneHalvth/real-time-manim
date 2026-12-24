# Matrices

Renderiza una lista 2D como una matriz con corchetes (`mobject/matrix.py`): los corchetes se renderizan con LaTeX y los elementos con `MathTex` por defecto. Un ejemplo por función, y el ejemplo de `Matrix` recorre **todos sus parámetros de constructor**.

> **`font_size` no es un parámetro de matriz**: `Matrix(..., font_size=40)` genera `TypeError: Mobject.__init__() got an unexpected keyword argument 'font_size'` (`**kwargs` llega finalmente a `Mobject.__init__`).
> Para ajustar el tamaño de fuente de los elementos, use `element_to_mobject_config={"font_size": …}`.
> Cuando los elementos son **números**, no cambie `element_to_mobject` por `Text`/`MathTex` (esperan cadenas, y `Text(1.2)` genera `AttributeError: 'int' object has no attribute 'find'`); use `DecimalNumber`/`Integer` para elementos numéricos.

## Parámetros

### `Matrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any] | Vector2DLike], v_buff: float = 0.8, h_buff: float = 1.3, bracket_h_buff: float = MED_SMALL_BUFF, bracket_v_buff: float = MED_SMALL_BUFF, add_background_rectangles_to_entries: bool = False, include_background_rectangle: bool = False, element_to_mobject: type[VMobject] | Callable[..., VMobject] = MathTex, element_to_mobject_config: dict = {}, element_alignment_corner: Vector3DLike = DR, left_bracket: str = "[", right_bracket: str = "]", stretch_brackets: bool = True, bracket_config: dict = {}, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | obligatorio | datos 2D; los elementos se dan como cadenas (renderizados con `MathTex` por defecto) o números |
| `v_buff` | `float` | `0.8` | espaciado entre filas; el `1.6` del ejemplo las separa para comparar |
| `h_buff` | `float` | `1.3` | espaciado entre columnas; el ejemplo usa `2.6` |
| `bracket_h_buff` | `float` | `MED_SMALL_BUFF` (0.25) | espaciado **horizontal** entre los corchetes y el contenido; el ejemplo usa `0.8` |
| `bracket_v_buff` | `float` | `MED_SMALL_BUFF` | espaciado **vertical** entre los corchetes y el contenido; el ejemplo usa `0.7` |
| `add_background_rectangles_to_entries` | `bool` | `False` | añade un bloque de fondo a **cada elemento** |
| `include_background_rectangle` | `bool` | `False` | añade un fondo a **toda la matriz** |
| `element_to_mobject` | `class`/`callable` | `MathTex` | clase de renderizado de elementos; cuando los elementos de la matriz sean **números**, use una clase que acepte números (`DecimalNumber`/`Integer`) |
| `element_to_mobject_config` | `dict` | `{}` | la configuración pasada a la clase de renderizado de elementos (p. ej. `{"font_size": 40}`) |
| `element_alignment_corner` | `array-like` | `DR` | la esquina de alineación de un elemento dentro de su celda; el ejemplo compara `UL` con el `DR` por defecto |
| `left_bracket` | `str` | `"["` | forma del corchete izquierdo; el ejemplo lo cambia a `"("` y `r"\langle"` |
| `right_bracket` | `str` | `"]"` | forma del corchete derecho; se combina con `r"\rangle"` |
| `stretch_brackets` | `bool` | `True` | si los corchetes se estiran con la altura de la matriz; con `False`, los corchetes de una matriz alta y estrecha ya no crecen |
| `bracket_config` | `dict` | `{}` | configuración del estilo de los corchetes; el ejemplo usa `{"color": ORANGE}` |

Métodos: `get_rows()` / `get_columns()` / `get_entries()` / `get_brackets()` / `get_mob_matrix()` devuelven las estructuras correspondientes; `set_row_colors(*colors)` / `set_column_colors(*colors)` colorean por fila/columna; `add_background_to_entries()` añade un fondo a cada celda después.

#### Ejemplo: recorrido por los doce parámetros del constructor + tres métodos

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("13-Matrix", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        stage = VGroup()   # matriz + leyenda del paso anterior: se desvanecen antes del siguiente paso para que nada se superponga
        def show(mob, cap, t=0.55):
            nonlocal stage
            grp = VGroup(mob, Text(cap, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.35))
            if len(stage):
                win.play(FadeOut(stage), run_time=0.7)
            win.play(Write(mob), run_time=t)
            win.play(FadeIn(grp[1]), run_time=0.7)
            stage = grp

        # —— parámetros por defecto: una matriz entera de 2x2 ——
        show(Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}), "Matrix([[1,2],[3,4]])")

        # —— v_buff / h_buff: espaciado entre filas y columnas ——
        show(Matrix([[1, 2], [3, 4]], v_buff=1.6, h_buff=2.6, element_to_mobject_config={"font_size": 40}),
             "v_buff=1.6  h_buff=2.6")

        # —— bracket_h_buff / bracket_v_buff: espaciado entre los corchetes y el contenido ——
        show(Matrix([[1, 2], [3, 4]], bracket_h_buff=0.8, bracket_v_buff=0.7, element_to_mobject_config={"font_size": 40}),
             "bracket_h_buff=0.8  bracket_v_buff=0.7")

        # —— left_bracket / right_bracket: cambia las formas de los corchetes ——
        show(Matrix([[1, 2], [3, 4]], left_bracket="(", right_bracket=")", element_to_mobject_config={"font_size": 40}),
             'left_bracket="("  right_bracket=")"')
        show(Matrix([[1, 2], [3, 4]], left_bracket=r"\langle", right_bracket=r"\rangle", element_to_mobject_config={"font_size": 40}),
             'left_bracket=r"\\langle"  right_bracket=r"\\rangle"')

        # —— stretch_brackets=False: los corchetes ya no se estiran con la altura (evidente en una matriz alta y estrecha) ——
        show(Matrix([[1], [2], [3], [4]], stretch_brackets=False, element_to_mobject_config={"font_size": 34}),
             "stretch_brackets=False")

        # —— add_background_rectangles_to_entries / include_background_rectangle ——
        show(Matrix([[1, 2], [3, 4]], add_background_rectangles_to_entries=True, element_to_mobject_config={"font_size": 40}),
             "add_background_rectangles_to_entries=True")
        show(Matrix([[1, 2], [3, 4]], include_background_rectangle=True, element_to_mobject_config={"font_size": 40}),
             "include_background_rectangle=True")

        # —— element_to_mobject / element_to_mobject_config: cambia la clase de renderizado de elementos ——
        show(Matrix([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                    element_to_mobject_config={"font_size": 36}),
             'element_to_mobject=Text  config={"font_size": 36}')

        # —— element_alignment_corner: cambia la esquina de alineación dentro de la celda (visible cuando los elementos tienen tamaños distintos) ——
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=UL, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=UL")
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=DR, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=DR (default)")

        # —— bracket_config: cambia solo el estilo de los corchetes ——
        show(Matrix([[1, 2], [3, 4]], bracket_config={"color": ORANGE}, element_to_mobject_config={"font_size": 40}),
             'bracket_config={"color": ORANGE}')

        # —— métodos: set_column_colors / set_row_colors / add_background_to_entries / get_* ——
        win.play(FadeOut(stage), run_time=0.7)   # limpia primero la comparación del paso anterior
        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        m2 = m.copy()
        win.play(Write(m), run_time=1.0)
        m.set_column_colors(RED, BLUE)   # el método "set_column_colors(*colors)"
        win.play(Write(m), run_time=0.8)
        win.play(FadeOut(m), run_time=0.7)
        m2.set_row_colors(GREEN, PURPLE)   # el método "set_row_colors(*colors)"
        m2.add_background_to_entries()   # el método "add_background_to_entries()"
        win.play(Write(m2), run_time=1.0)   # colores por fila + un bloque de fondo por celda
        info = Text("entries=%d rows=%d cols=%d brackets=%d" % (
            len(m2.get_entries()), len(m2.get_rows()), len(m2.get_columns()),
            len(m2.get_brackets())), font_size=20, color=GREY_B).next_to(m2, DOWN, buff=0.4)
        win.play(FadeIn(info), run_time=0.8)   # los métodos "get_entries / get_rows / get_columns / get_brackets"
        win.play(Wait(1.6))   # pausa para ver el resultado
        win.close()   # cierra la ventana RTM


# ===== Ejemplo 2: DecimalMatrix —— una matriz decimal ========================
```

Qué hace este código: reutiliza la misma matriz de 2×2 sección a sección.

- Primero el aspecto por defecto y luego, uno a uno: `v_buff`/`h_buff`, `bracket_h_buff`/`bracket_v_buff`, `left_bracket`/`right_bracket` (paréntesis redondos, corchetes angulares), `stretch_brackets`, los dos tipos de bloque de fondo, `element_to_mobject`, `element_alignment_corner` y `bracket_config`; cada sección tiene debajo una línea de leyenda con el parámetro.
- La última sección demuestra los métodos: `set_column_colors` colorea por columna, `set_row_colors` colorea por fila, `add_background_to_entries()` añade un fondo después, y luego se imprimen en una línea las longitudes de `get_entries/get_rows/get_columns/get_brackets` como lecturas.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-matrix.mp4" controls width="560"></video>

> Nota: `**kwargs` se propaga hasta `Mobject.__init__`, por lo que una clave como `font_size`, que "parece que debería existir", en realidad genera `TypeError`. Los corchetes se dibujan con LaTeX —`stretch_brackets=False` solo detiene el estiramiento, la forma sigue pasando por LaTeX—, así que el estilo de los corchetes también se puede colorear con `bracket_config`.

### `DecimalMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | obligatorio | datos numéricos (floats) |
| `element_to_mobject` | `class`/`callable` | `DecimalNumber` | clase de renderizado de elementos. **Sí puede** poner `DecimalNumber` (la opción por defecto) u otra clase que acepte números (como `Integer`); no ponga `Text`/`MathTex`: `Text(1.2)` genera `AttributeError` |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | configuración de los elementos; el ejemplo hace 1 / 3 / 0 decimales una vez cada uno |

#### Ejemplo: 1 decimal / 3 decimales / 0 decimales + cambio a renderizado con `Integer`

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DecimalMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("13-DecimalMatrix", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        # —— por defecto: element_to_mobject=DecimalNumber, num_decimal_places=1 en la configuración ——
        d1 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("DecimalMatrix([[...]])", font_size=18, color=GREY_B).next_to(d1, DOWN, buff=0.35)
        win.play(Write(d1), FadeIn(cap1), run_time=1.2)   # 1 decimal por defecto

        # —— element_to_mobject_config: cambia a 3 decimales ——
        d2 = DecimalMatrix([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3, "font_size": 40}).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(d2, DOWN, buff=0.35)
        win.play(Write(d2), FadeIn(cap2), run_time=1.2)   # mantiene 3 decimales

        # —— element_to_mobject_config: 0 decimales = visualización redondeada ——
        d3 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]],
                           element_to_mobject_config={"num_decimal_places": 0, "font_size": 40}).move_to(LEFT * 2.6 + DOWN * 1.8)
        cap3 = Text("num_decimal_places=0", font_size=18, color=GREY_B).next_to(d3, DOWN, buff=0.35)
        win.play(Write(d3), FadeIn(cap3), run_time=1.2)   # 0 decimales = visualización redondeada

        # —— element_to_mobject: cambia la clase completa (pasa a renderizado con Integer, los elementos se vuelven enteros) ——
        # no cambie a Text/MathTex: esperan cadenas, mientras que los elementos de DecimalMatrix son floats,
        # así que Text(1.2) genera AttributeError de inmediato (comprobado).
        d4 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40}).move_to(RIGHT * 2.6 + DOWN * 1.8)
        cap4 = Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(d4, DOWN, buff=0.35)
        win.play(Write(d4), FadeIn(cap4), run_time=1.2)   # cambia a renderizado con Integer (elimina los decimales)
        win.play(Wait(1.6))   # pausa para ver el resultado
        win.close()   # cierra la ventana RTM


# ===== Ejemplo 3: IntegerMatrix —— una matriz entera =======================
```

Qué hace este código: las cuatro matrices decimales solo difieren en `num_decimal_places` dentro de `element_to_mobject_config` o en `element_to_mobject`. La fila superior es de 1 posiciones (el valor predeterminado) y de 3 posiciones (conserva más decimales), y la fila inferior compara 0 posiciones (visualización redondeada) con `element_to_mobject=Integer` (cambia a la representación de números enteros) una al lado de la otra; ambas son visibles a la vez en lugar de volver a dibujarse en el mismo lugar, por lo que se puede ver directamente que se representan de forma idéntica.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-decimal.mp4" controls width="560"></video>

> Nota: `element_to_mobject_config` es un **reemplazo completo**, no se combina con los valores por defecto, así que al cambiar el número de decimales lo más seguro es escribir también `font_size` (que es lo que hace el ejemplo).

### `IntegerMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = Integer, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | obligatorio | datos numéricos |
| `element_to_mobject` | `class`/`callable` | `Integer` | clase de renderizado de elementos; el ejemplo la cambia a `DecimalNumber` para que los elementos se compongan como decimales (`Text`/`MathTex` generan error con elementos numéricos) |
| Otros | — | — | igual que en `Matrix` (el ejemplo usa `v_buff` / `h_buff`) |

#### Ejemplo: por defecto / cambio a `DecimalNumber` / espaciado entre filas y columnas

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IntegerMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("13-IntegerMatrix", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        # —— por defecto: element_to_mobject=Integer ——
        i1 = IntegerMatrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("IntegerMatrix([[...]])", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.35)
        win.play(Write(i1), FadeIn(cap1), run_time=1.2)

        # —— element_to_mobject: cambia a renderizado con DecimalNumber (los elementos se componen como decimales) ——
        # no cambie a Text/MathTex: esperan cadenas, mientras que los elementos de la matriz son números, así que Text(1)
        # genera AttributeError (comprobado de forma idéntica en ambos motores).
        i2 = IntegerMatrix([[1.5, 2.5], [3.5, 4.5]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}
                           ).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.35)
        win.play(Write(i2), FadeIn(cap2), run_time=1.2)

        # —— el resto de parámetros son iguales que en Matrix: v_buff / h_buff también funcionan ——
        i3 = IntegerMatrix([[1, 2, 3], [4, 5, 6]], v_buff=1.4, h_buff=2.2,
                           element_to_mobject_config={"font_size": 40}).move_to(DOWN * 1.9)
        cap3 = Text("v_buff=1.4  h_buff=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.35)
        win.play(Write(i3), FadeIn(cap3), run_time=1.2)
        win.play(Wait(1.6))   # pausa para ver el resultado
        win.close()   # cierra la ventana RTM


# ===== Ejemplo 4: MobjectMatrix —— los elementos son Mobjects arbitrarios =====
```

Qué hace este código: a la izquierda está el comportamiento por defecto (renderizado entero) y a la derecha se cambia `element_to_mobject` por `DecimalNumber` con `num_decimal_places=1`, de modo que los elementos ganan puntos decimales; la tercera matriz de 2×3 cambia `v_buff`/`h_buff`, lo que demuestra que el resto de parámetros se comparte por completo con `Matrix`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-integer.mp4" controls width="560"></video>

> Nota: la clase de renderizado por defecto de `IntegerMatrix` es `Integer` (la opción más natural para elementos enteros); para mostrar decimales, no use `IntegerMatrix`, use `DecimalMatrix` directamente.

### `MobjectMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = <identity>, **kwargs) -> None:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `matrix` | `list[list[Mobject]]` | obligatorio | cada celda es un **Mobject ya creado** (`Circle`/`Square`/`Dot`…) |
| `element_to_mobject` | `callable` | la función identidad (`lambda m: m`) | función de conversión de elementos; el ejemplo pasa `lambda m: m.copy().scale(0.5)` para reducir todo a la mitad |
| Otros | — | — | igual que en `Matrix` (el ejemplo usa `v_buff` / `h_buff`) |

#### Ejemplo: colocar objetos ya creados / reducirlos con una función de conversión

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class MobjectMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("13-MobjectMatrix", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        # —— el element_to_mobject por defecto es la función identidad: coloca objetos ya creados directamente ——
        circles = MobjectMatrix([[Circle(radius=0.3, color=TEAL), Square(side_length=0.6, color=GREEN)],
                                 [Triangle(color=ORANGE).scale(0.4), Dot(radius=0.16, color=RED)]],
                                v_buff=1.0, h_buff=1.6).move_to(UP * 0.8)
        cap1 = Text("MobjectMatrix([[Circle, Square], [Triangle, Dot]])",
                    font_size=18, color=GREY_B).next_to(circles, DOWN, buff=0.35)
        win.play(Create(circles), FadeIn(cap1), run_time=1.6)

        # —— element_to_mobject: se le da una función de conversión (aquí reduce todo a la mitad) ——
        shrunk = MobjectMatrix([[Circle(radius=0.6, color=BLUE), Square(side_length=1.2, color=GOLD)],
                                [Triangle(color=PURPLE).scale(0.8), Dot(radius=0.3, color=YELLOW)]],
                               element_to_mobject=lambda m: m.copy().scale(0.5),   # el parámetro "element_to_mobject"
                               v_buff=1.0, h_buff=1.6).move_to(DOWN * 2.2)
        cap2 = Text("element_to_mobject=lambda m: m.copy().scale(0.5)",
                    font_size=18, color=GREY_B).next_to(shrunk, DOWN, buff=0.3)
        win.play(Create(shrunk), FadeIn(cap2), run_time=1.6)
        win.play(Wait(1.6))   # pausa para comparar los dos grupos
        win.close()   # cierra la ventana RTM


# ===== Ejemplo 5: get_det_text —— un título de determinante ======================
```

Qué hace este código: el grupo superior coloca cuatro objetos ya creados directamente como elementos de la matriz, sin pasar más que el espaciado. Los elementos del grupo inferior se hacen más grandes primero y luego se pasan a `element_to_mobject=lambda m: m.copy().scale(0.5)`; en pantalla ambos grupos tienen el mismo tamaño, lo que muestra que este parámetro es "la función de conversión para el objeto de cada celda" y sirve para escalar, recolorear o copiar de forma uniforme.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-mobject.mp4" controls width="560"></video>

> Nota: dentro de la función de conversión, llame a `m.copy()` antes de modificar; modificar directamente el objeto recibido también cambia el que tiene el llamador.

### `get_det_text`

```python
def get_det_text(matrix: Matrix, determinant: int | str | None = None, background_rect: bool = False, initial_scale_factor: float = 2) -> VGroup:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `matrix` | `Matrix` | obligatorio | un objeto matriz ya construido (se usa para leer el signo y el tamaño) |
| `determinant` | `int \| str \| None` | `None` | el valor del determinante; con `None` solo escribe `det(...)`, y si se indica, escribe `det(A) = value` |
| `background_rect` | `bool` | `False` | si se añade un rectángulo de fondo a este texto |
| `initial_scale_factor` | `float` | `2` | escala inicial (el ejemplo compara 1.0 / 1.4) |

#### Ejemplo: solo det / con valor / fondo y ampliado

```python
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DetTextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("13-get_det_text", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        win.play(Write(m), run_time=1.0)   # coloca primero la matriz

        # —— determinant=None: solo escribe det(...) ——
        d0 = get_det_text(m, initial_scale_factor=1.0)   # the "matrix / initial_scale_factor" parameters
        cap0 = Text("get_det_text(m, determinant=None): brackets only", font_size=22, color=GREY_B).to_edge(DOWN, buff=0.75)
        win.play(Write(d0), FadeIn(cap0), run_time=1.4)   #the matrix sits inside the parens: det( [1 2; 3 4] )

        # —— determinant con un valor: escribe det(A) = value ——
        d1 = get_det_text(m, determinant=-2, initial_scale_factor=1.0)   # the "determinant" parameter
        cap1 = Text("determinant=-2: appends = -2 on the right", font_size=22, color=GREY_B).to_edge(DOWN, buff=0.75)
        win.play(FadeOut(d0), FadeOut(cap0), run_time=0.4)
        win.play(Write(d1), FadeIn(cap1), run_time=1.2)

        # —— background_rect=True: añade un fondo negro a este texto ——
        d2 = get_det_text(m, determinant=-2, background_rect=True,
                          initial_scale_factor=1.4)   # the "background_rect / initial_scale_factor" parameters
        cap2 = Text("background_rect=True, initial_scale_factor=1.4: shaded det, larger", font_size=22, color=GREY_B).to_edge(DOWN, buff=0.75)
        win.play(FadeOut(d1), FadeOut(cap1), run_time=0.4)
        win.play(Write(d2), FadeIn(cap2), run_time=1.2)   # larger text with a background
        win.play(Wait(1.6))   # pausa para ver el resultado
        win.close()   # cierra la ventana RTM


# ===== Ejemplo 6: matrix_to_tex_string —— conversión a una cadena LaTeX =====
```

Qué hace este código: tras colocar una matriz de 2×2, se llama a `get_det_text` tres veces: la primera no pasa `determinant` (solo `det(...)`), la segunda da `-2` (escribiendo `det(A) = -2`) y la tercera combina `background_rect=True` con un `initial_scale_factor` mayor, de modo que el texto recibe un fondo y un tamaño de fuente mayor.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-dettext.mp4" controls width="560"></video>

> Nota: devuelve un `VGroup` (el texto + un bloque de fondo opcional), así que se puede posicionar directamente con `next_to(matrix, DOWN)` y también acepta `FadeIn`/`Transform` como un todo.

### `matrix_to_tex_string`

```python
def matrix_to_tex_string(matrix: np.ndarray) -> str:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | obligatorio | datos 2D; devuelve una cadena LaTeX de array desnudo **sin corchetes** |

#### Ejemplo: convertir dos tamaños de matriz en cadenas LaTeX y representarlas con `MathTex`

```python
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TexStringDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("13-matrix_to_tex_string", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        # —— un solo parámetro: los datos 2D; devuelve un str (un array desnudo, sin corchetes) ——
        for i, data in enumerate([np.array([[1, 2], [3, 4]]),
                                  np.array([[1, 2, 3], [4, 5, 6]])]):
            s = matrix_to_tex_string(data)   # el parámetro "matrix"
            rendered = MathTex(s, font_size=56).move_to([0, 1.0 - i * 2.1, 0])
            cap = Text("MathTex(matrix_to_tex_string(%d x %d))" % data.shape,
                       font_size=22, color=GREY_B).next_to(rendered, DOWN, buff=0.35)
            win.play(Write(rendered), FadeIn(cap), run_time=1.2)   # render the returned LaTeX with MathTex
        win.play(Wait(1.6))   # pausa para ver el resultado
        win.close()   # cierra la ventana RTM


# ===== Ejemplo 7: matrix_to_mobject —— conversión a un objeto MathTex ======
```

Qué hace este código: las matrices 2×2 y 2×3 se convierten cada una en una cadena LaTeX `s = matrix_to_tex_string(data)` y luego se pasan a `MathTex(s)` para que se muestren como una matriz en pantalla (el título indica el tamaño de la matriz y la cadena de llamadas). Esta es la función de bajo nivel a la que recurrir cuando «se quiere montar LaTeX uno mismo», más allá de `MathTex(..., tex_to_color_map=...)`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texstr.mp4" controls width="560"></video>

> Nota: la cadena devuelta **no tiene corchetes** (no es un objeto matriz); si quiere corchetes, escriba `\left[` / `\right]` usted mismo, o simplemente use `Matrix`.

### `matrix_to_mobject`

```python
def matrix_to_mobject(matrix: np.ndarray) -> MathTex:
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | obligatorio | datos 2D; devuelve un `MathTex` que puede ir directamente a pantalla (de nuevo sin corchetes) |

#### Ejemplo: convertir un array de enteros y otro de decimales en objetos

```python
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, MathTex, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TexMobjectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crea una ventana RTM
        win.scene = self   # vincula la escena de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("13-matrix_to_mobject", font_size=30, color=YELLOW).to_edge(UP)   # título de la página
        win.play(Write(title), run_time=1.0)   # escribe el título

        # —— de nuevo el único parámetro son los datos 2D; devuelve un MathTex que puede ir directamente a pantalla / recibir animación ——
        mob = matrix_to_mobject(np.array([[1, 2], [3, 4]]))   # el parámetro "matrix"
        cap = Text("matrix_to_mobject(np.array([[1,2],[3,4]]))",
                   font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.4)
        win.play(Write(mob), FadeIn(cap), run_time=1.3)   # composición de array desnudo (sin corchetes)

        mob2 = matrix_to_mobject(np.array([[1.5, 2.5], [3.5, 4.5]])).next_to(mob, DOWN, buff=1.2)
        cap2 = Text("matrix_to_mobject(2 x 2 floats)", font_size=18, color=GREY_B).next_to(mob2, DOWN, buff=0.4)
        win.play(Write(mob2), FadeIn(cap2), run_time=1.3)   # los decimales también se componen
        win.play(Wait(1.6))   # pausa para ver el resultado
        win.close()   # cierra la ventana RTM
```

Qué hace este código: dos arrays se convierten cada uno en un objeto `MathTex` y se escriben con `Write`: el de enteros se muestra tal cual y el de decimales lo compone LaTeX; como son `MathTex` normales, se puede seguir con `set_color_by_tex`, `Transform`, etc.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texmob.mp4" controls width="560"></video>

> Nota: la única diferencia con `matrix_to_tex_string` es si devuelve una cadena o un objeto ya creado; ninguno incluye corchetes, así que use `Matrix` si quiere corchetes.

---

Véase también: [LaTeX](09-LaTeX.md) · [Números y variables](12-Números-y-variables.md) · [Tablas](14-Tablas.md)
