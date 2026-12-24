# Estilo y color (nivel Mobject)

Los puntos de entrada de estilo que el propio `Mobject` proporciona; `set_fill` / `set_stroke` / `set_opacity` están definidos en `VMobject`, véase [04 Formas y texto](../04-Formas-y-Texto/07-Estilos-de-VMobject-1-relleno-trazo-y-estilo-del-objeto-completo.md). Todos los métodos siguientes devuelven `self`.

## Parámetros

### set_color

```python
def set_color(color: ParsableManimColor = PURE_YELLOW, alpha: Any = None,
              family: bool = True) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `color` | cadena de color / `ManimColor` | `PURE_YELLOW` | **puede pasar** `"red"`, `"#ff0000"`, `RED`, `ManimColor("#83c167")` |
| `alpha` | cualquiera | `None` | solo existe en la firma de la clase base `Mobject`; `VMobject.set_color` **no tiene ese parámetro**, por lo que pasárselo a un objeto vectorial lanza `TypeError` directamente |
| `family` | `bool` | `True` | `False` cambia solo sus propios atributos y **no recurre** a los submobjects |

> **Devuelve**: self. Por defecto recurre a todos los submobjects; `color=` también actualiza `self.color` (que el posterior `to_original_color` usa para restablecer).

#### Ejemplo: el `family` de `set_color`

Un cuadrado amarillo pequeño (un submobject) anidado dentro de un cuadrado azul grande: `set_color(ORANGE)` por defecto cambia todo el grupo, incluidos los submobjects; `set_color(GREEN, family=False)` cambia solo los atributos propios del grupo — el submobject sigue naranja (el grupo en sí no se dibuja, así que la imagen no cambia).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetColorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        sq = Square(color=BLUE, side_length=2.2, fill_opacity=0.7)   #cuadrado azul
        kid = Square(color=YELLOW, side_length=0.8, fill_opacity=0.9)   #cuadrado amarillo pequeño
        g = Group(sq, kid)   #introduce el cuadrado pequeño en el grupo como submobject
        self.add(g)   #añadir a la escena
        win.play(g.animate.set_color(ORANGE), run_time=1.2)   #family=True por defecto: cambia todo el grupo, incluidos los submobjects
        win.play(g.animate.set_color(GREEN, family=False), run_time=1.2)   #family=False: cambia solo los atributos propios del grupo
        print("sq =", sq.get_color(), "| kid =", kid.get_color())   #el submobject sigue naranja: family=False no se propaga hacia abajo
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: con un "cuadrado grande rodeando a un cuadrado pequeño", el primer `set_color(ORANGE)` usa el `family=True` por defecto y todo el grupo pasa de azul a naranja (también el cuadrado pequeño); el segundo `set_color(GREEN, family=False)` solo pone verde el atributo de color propio del `Group` — pero el contenedor en sí no se dibuja, así que ningún cuadrado se mueve en pantalla, y la consola imprime `sq = #FF862F | kid = #FF862F`, lo que demuestra que el submobject siguió naranja y que el cambio con `family=False` no se propagó hacia abajo.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-set_color.mp4" controls width="560"></video>

> Nota: el parámetro `alpha` existe solo en la firma de la clase base `Mobject`, `VMobject.set_color` **no lo tiene** — pasar `set_color(RED, alpha=0.5)` a un cuadrado lanza `TypeError` directamente (probado en 0.21). Para cambiar la opacidad, use `set_fill(opacity=...)` / `fade_to`. Usar `family=False` sobre un contenedor (`Group`) no cambia prácticamente nada — lo que ha cambiado no forma parte del dibujo.

### set_color_by_gradient / set_submobject_colors_by_gradient / degradados radiales

```python
def set_color_by_gradient(*colors: ParsableManimColor) -> Self
def set_submobject_colors_by_gradient(*colors: ParsableManimColor) -> Self
def set_colors_by_radial_gradient(center: Point3DLike | None = None, radius: float = 1,
                                  inner_color: ParsableManimColor = WHITE,
                                  outer_color: ParsableManimColor = BLACK) -> Self
def set_submobject_colors_by_radial_gradient(center=None, radius=1,
                                             inner_color=WHITE, outer_color=BLACK) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `*colors` | colores | — | los colores finales del degradado lineal, al menos 1, normalmente 2–3 |
| `center` | punto o `None` | `None` | el centro del degradado; `None` usa su propio centro (solo radial) |
| `radius` | `float` | `1` | la distancia a la que se alcanza el color exterior (solo radial) |
| `inner_color` / `outer_color` | colores | `WHITE` / `BLACK` | el color interior / exterior del degradado radial |

> **Devuelve**: self. Ambas versiones `set_*` reparten colores sólidos entre los **descendientes que tienen vértices**, por orden o por distancia — el color es **por objeto**, no un degradado real dentro de una misma forma. `set_color_by_gradient` llama internamente a `set_submobject_colors_by_gradient`; lo mismo ocurre con los dos métodos radiales.

#### Ejemplo: degradados lineales y radiales

Cuatro filas de formas pequeñas, un método cada una: degradado lineal (azul→rojo, verde→púrpura) y degradado radial (blanco dentro / azul fuera, amarillo dentro / rojo fuera) — cada fila toma sus colores del orden de los submobjects o de su distancia al centro.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        r1 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   #una fila de cuatro cuadrados
        r1.arrange(RIGHT, buff=0.25).shift(UP * 2.2)
        self.add(r1)   #añadir a la escena
        win.play(r1.animate.set_color_by_gradient(BLUE, RED), run_time=1.0)   #degradado por todo el grupo: los cuatro cuadrados toman los colores intermedios por turno
        r2 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   #segunda fila
        r2.arrange(RIGHT, buff=0.25).shift(UP * 0.7)
        self.add(r2)   #añadir a la escena
        win.play(r2.animate.set_submobject_colors_by_gradient(GREEN, PURPLE), run_time=1.0)   #colorea los submobjects uno a uno directamente (una implementación equivalente)
        r3 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   #tercera fila: círculos de distintos tamaños
        r3.arrange(RIGHT, buff=0.35).shift(DOWN * 1.0)
        self.add(r3)   #añadir a la escena
        win.play(r3.animate.set_colors_by_radial_gradient(radius=1.6, inner_color=WHITE, outer_color=BLUE), run_time=1.0)   #radial: colores tomados por distancia al centro
        r4 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   #cuarta fila
        r4.arrange(RIGHT, buff=0.35).shift(DOWN * 2.4)
        self.add(r4)   #añadir a la escena
        win.play(r4.animate.set_submobject_colors_by_radial_gradient(radius=1.6, inner_color=YELLOW, outer_color=RED), run_time=1.0)   #igual que arriba
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: cuatro filas de formas pequeñas demuestran el cuarteto de degradados. La primera fila de cuatro cuadrados, `set_color_by_gradient(BLUE, RED)`, toma los colores intermedios de azul a rojo de izquierda a derecha (medidos `#58C4DD → #8EA3AF → #C58282 → #FC6255`); la segunda fila usa `set_submobject_colors_by_gradient` para obtener exactamente el mismo resultado — el primero llama internamente al segundo. La tercera fila de tres círculos de distinto tamaño usa `set_colors_by_radial_gradient`, tomando colores entre blanco dentro y azul fuera según la **distancia al centro** de cada submobject (el círculo central es el más blanco); la cuarta fila es la versión correspondiente con `set_submobject_colors_by_radial_gradient`, amarillo dentro y rojo fuera.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-gradient.mp4" controls width="560"></video>

> Nota: esto reparte colores sólidos **por submobject**, no un degradado real dentro de una misma forma — con un solo submobject en el grupo se ve un único color sólido. Para hacer un degradado **dentro de una sola forma**, use algo más allá de `set_fill(color1, opacity).set_style(...)` (los colores por vértice de un `VMobject`) o pase a un relleno de textura/patrón; la capa `Mobject` no ofrece nada de esto. `radius` / `center` solo importan en las versiones radiales.

### fade_to / fade

```python
def fade_to(color: ParsableManimColor, alpha: float, family: bool = True) -> Self
def fade(darkness: float = 0.5, family: bool = True) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `color` | color | — | color objetivo (solo `fade_to`) |
| `alpha` | `float` | — | proporción de mezcla 0–1 (solo `fade_to`) |
| `darkness` | `float` | `0.5` | cuánto más oscuro / tenue (solo `fade`) |
| `family` | `bool` | `True` | si se recurre a los submobjects |

> **Devuelve**: self. `fade_to` mezcla el color hacia el objetivo en la proporción `alpha` (`alpha=0.7` = siete décimas partes del color nuevo); la lógica real de `fade` vive en `VMobject.fade` — **cambia la opacidad, no el color** — y funciona en objetos vectoriales, pero no en un `Mobject` desnudo.

#### Ejemplo: mezcla con `fade_to` y desvanecimiento con `fade`

Dos cuadrados azules: el `fade_to(RED, 0.7)` del izquierdo lo mezcla hacia el rojo; el `fade(darkness=0.6)` del derecho lo desvanece (`get_color` sigue siendo azul).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        f1 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(LEFT * 2.5)   #izquierda: mezcla de colores
        f2 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(RIGHT * 2.5)   #derecha: desvanecimiento
        self.add(f1, f2)   #añadir a la escena
        win.play(f1.animate.fade_to(RED, 0.7), run_time=1.2)   #mezcla un 70% hacia el rojo
        win.play(f2.animate.fade(darkness=0.6), run_time=1.2)   #desvanece el objeto vectorial un 60%
        print("f1 =", f1.get_color(), "| f2 =", f2.get_color())   #verificar leyendo los colores
        win.play(Wait(1.6))   #espera 1.6 s
        win.close()   #cierra la ventana RTM
```

Qué hace este código: dos cuadrados azules idénticos, un método cada uno. El `fade_to(RED, 0.7)` del izquierdo mezcla el color un 70% hacia el rojo e imprime `#CA7F7D` (unas siete partes de rojo y tres de azul); el `fade(darkness=0.6)` del derecho desvanece visiblemente el cuadrado, pero `get_color` sigue leyendo **azul** `#58C4DD` — porque `VMobject.fade` ajusta el canal de opacidad y deja intacto el atributo de color.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-fade.mp4" controls width="560"></video>

> Nota: `fade_to` cambia el color mientras que `fade` cambia la opacidad — no son simétricos, así que no los confunda; para una animación de desvanecimiento use `FadeOut` directamente. Cuanto mayor es `darkness`, más tenue queda (`1.0` = desaparece por completo); para un `Mobject` desnudo sin noción de color de relleno/trazo, `fade` no hace nada.

### get_color / match_color / to_original_color

```python
def get_color() -> ManimColor
def match_color(mobject: Mobject) -> Self
def to_original_color() -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | el objeto de referencia (solo `match_color`) |

> **Devuelve**: `get_color` devuelve un `ManimColor`, los otros dos devuelven self. `match_color` fija tanto `self.color` como el color al del objeto de referencia (**el antiguo `self.color` también se sobrescribe**); `to_original_color` vuelve a aplicar `self.color` sobre toda la familia — su uso real es limpiar los colores **por submobject** de objetos como `Text`.

#### Ejemplo: leer, copiar y limpiar colores de submobjects

Un cuadrado rojo hace `match_color` con el color del cuadrado verde; un texto blanco tiene solo sus dos primeras letras en rojo, y `to_original_color()` limpia los colores individuales de los glifos de una vez.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        a = Square(color=RED, side_length=1.4).shift(LEFT * 3.0 + UP * 1.2)   #cuadrado rojo
        b = Square(color=GREEN, side_length=1.4).shift(RIGHT * 3.0 + UP * 1.2)   #cuadrado verde
        self.add(a, b)   #añadir a la escena
        print("a =", a.get_color())   #leer el color actual
        win.play(a.animate.match_color(b), run_time=1.2)   #poner el color de b en a
        print("after match: a =", a.get_color(), "b =", b.get_color())
        w = Text("color", font_size=38, color=WHITE).shift(DOWN * 1.6)   #texto blanco: los glifos pueden colorearse individualmente
        w[0:2].set_color(RED)   #colorear en rojo solo las dos primeras letras
        self.add(w)   #añadir a la escena
        win.play(FadeIn(w), run_time=0.9)   #fundir el texto de entrada
        win.play(Wait(1.0))   #ver que las dos primeras letras son rojas
        w.to_original_color()   #restablecer self.color en todo el objeto: se limpian los colores individuales de los glifos
        print("after reset w =", w.get_color())   #el atributo imprime negro (el color de Text es negro por defecto)
        win.play(Wait(1.6))   #ver que todos los glifos quedan restaurados
        win.close()   #cierra la ventana RTM
```

Qué hace este código: en la fila superior, el cuadrado rojo primero lee su propio color como rojo (`#FC6255`) con `get_color()`, y tras `match_color(b)` pasa a coincidir con el cuadrado verde (`#83C167`). Tenga en cuenta que este paso sobrescribe también el `self.color` de `a`, así que un `to_original_color()` posterior no lo volverá a poner rojo.

La fila inferior muestra el uso real de `to_original_color`: un texto blanco tiene solo sus dos primeras letras en rojo (los glifos son submobjects con sus propios colores), y `to_original_color()` restablece todos los glifos al color global de una vez — el "co" rojo en pantalla vuelve a blanco y toda la palabra queda de nuevo coherente. El `self.color` que se imprime en la consola es `#000000` (el atributo `color` del `Text` es negro por defecto, lo cual es algo distinto de que los glifos se dibujen en blanco; el color real de los glifos lo gestiona el `font_color` propio del `Text`).

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-get_match.mp4" controls width="560"></video>

> Nota: tras `match_color`, no cuente con que `to_original_color` restaure el color antiguo — el original ya se sobrescribió; para restaurarlo, haga primero `save_state()` (véase [Copia, derivación y estado](06-Copiar-derivar-y-estado.md)). `to_original_color` sirve para casos como "he coloreado algunos glifos de un `Text` / `MathTex` y quiero revertirlos de un solo golpe".

### set_z_index / set_z_index_by_z_Point3D

```python
def set_z_index(z_index_value: float, family: bool = True) -> Self
def set_z_index_by_z_Point3D() -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `z_index_value` | `float` | — | cualquier número; cuanto mayor, más arriba |
| `family` | `bool` | `True` | si se fijan todos los submobjects a la vez |

> **Devuelve**: self. **El orden de renderizado lo decide `z_index`, con independencia del orden de `add`** (solo valores de `z_index` iguales recurren al orden de inserción); el segundo método fija `z_index` a la **coordenada z del centro**, para la oclusión lejos/cerca en escenas 3D.

#### Ejemplo: `set_z_index` invierte el apilado

Dos cuadrados rojo y azul superpuestos: por defecto el azul, añadido después, queda encima; tras `zA.set_z_index(2)` el rojo lo adelanta; luego `set_z(3.0)` sobre el azul seguido de `set_z_index_by_z_Point3D()` fija su nivel a 3 a partir de su coordenada z, y vuelve a cubrir al rojo.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        zA = Square(color=RED, side_length=2.2, fill_opacity=0.85).shift(LEFT * 2.2)   #cuadrado rojo
        zB = Square(color=BLUE, side_length=2.2, fill_opacity=0.85).shift(LEFT * 1.3)   #cuadrado azul
        self.add(zA, zB)   #el azul, añadido después, está encima (niveles iguales recurren al orden de inserción)
        win.play(Wait(1.0))   #mirar primero el apilado por defecto
        zA.set_z_index(2)   #poner el nivel del rojo a 2: adelanta a la capa superior al instante
        win.play(Wait(1.0))   #pausa para ver el rojo cubriendo al azul
        zB.set_z(3.0)   #dar al azul una coordenada z (sin cambio visible de posición en un lienzo 2D)
        zB.set_z_index_by_z_Point3D()   #nivel del azul = coordenada z del centro = 3: vuelve a cubrir
        print("z_index:", zA.z_index, zB.z_index)   #2 3
        win.play(Wait(1.6))   #pausa para ver el azul cubriendo al rojo
        win.close()   #cierra la ventana RTM
```

Qué hace este código: dos cuadrados semitransparentes se solapan con un desplazamiento; el primer `Wait` muestra la regla por defecto — ambos `z_index` son 0, y **el azul, añadido después, está encima**; luego `zA.set_z_index(2)` eleva al instante el nivel del rojo a 2, y en el siguiente tramo de la imagen el rojo adelanta y cubre al azul; por último el azul recibe `set_z(3.0)` para tener una coordenada z (sin cambio visible de posición en un lienzo 2D), y `set_z_index_by_z_Point3D()` fija su `z_index` al centro z=3, así que el azul vuelve a cubrirlo. La consola imprime `z_index: 2 3.0`.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-z_index.mp4" controls width="560"></video>

> Nota:
>
> - `set_z_index` cambia el nivel **al instante**, sin transición; para un cambio gradual de nivel escriba su propio updater.
> - Solo cuando dos objetos comparten el mismo `z_index` importa el orden de `add`, así que "el último queda encima" es solo una coincidencia de valores por defecto iguales.
> - `set_z_index_by_z_Point3D` solo tiene sentido en una escena 3D (en 2D toda z es 0).

### add_background_rectangle (y las dos variantes recursivas)

```python
def add_background_rectangle(color: ParsableManimColor | None = None,
                             opacity: float = 0.75, **kwargs: Any) -> Self
def add_background_rectangle_to_submobjects(**kwargs: Any) -> Self
def add_background_rectangle_to_family_members_with_points(**kwargs: Any) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `color` | color o `None` | `None` | color del fondo |
| `opacity` | `float` | `0.75` | opacidad del fondo |
| `**kwargs` | `Any` | — | se pasan a `BackgroundRectangle` (las dos últimas variantes toman este conjunto directamente) |

> **Devuelve**: self. El rectángulo de fondo se añade a la lista de submobjects (se dibuja debajo), lo que hace que textos y formas se lean mejor sobre un fondo recargado. Las tres versiones son: ponerse un fondo uno mismo / poner un fondo propio a cada submobject directo / poner un fondo propio a cada miembro de la familia que tenga vértices.

#### Ejemplo: fondos para texto y formas

Texto blanco sobre un fondo a rayas: un bloque detrás de toda la palabra mediante `add_background_rectangle`; las letras `A B` reciben cada una el suyo con la variante dos; los dos círculos reciben cada uno el suyo con la variante tres — todo lo que está sobre el fondo recargado resulta legible.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BgRectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crea una ventana RTM
        win.scene = self   #vincula la ventana de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("add_background_rectangle variants", font_size=32, color=YELLOW)
        title.to_edge(UP, buff=0.25)
        win.play(Write(title), run_time=1.0)
        bg = VGroup(*[Rectangle(width=2.0, height=6.0, color=c, fill_opacity=1.0) for c in (RED, BLUE, GREEN)])   #tres barras verticales de colores
        bg.arrange(RIGHT, buff=0)
        txt = Text("READABLE", font_size=44, color=WHITE).shift(UP * 1.6)   #texto blanco
        txt.add_background_rectangle(color=BLACK, opacity=0.95)   #poner un bloque negro semitransparente detrás
        win.play(FadeIn(bg), FadeIn(txt), run_time=1.2)   #fundir de entrada el fondo y el texto a la vez
        duo = VGroup(Text("A", font_size=36), Text("B", font_size=36)).arrange(RIGHT, buff=0.9)
        duo.shift(UP * 0.1)
        duo.add_background_rectangle_to_submobjects(color=BLACK, opacity=0.95)   #dar a cada letra su propio bloque
        rings = VGroup(Circle(radius=0.35), Circle(radius=0.35)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.8)
        rings.add_background_rectangle_to_family_members_with_points(color=BLACK, opacity=0.95)   #dar a cada miembro con vértices su propio bloque
        win.play(FadeIn(duo), FadeIn(rings), run_time=1.0)   #fundir de entrada los dos grupos
        cap = VGroup(
            Text("1. whole text: add_background_rectangle", font_size=20, color=WHITE),
            Text("2. each letter: add_background_rectangle_to_submobjects", font_size=20, color=WHITE),
            Text("3. each member: add_background_rectangle_to_family_members_with_points", font_size=20, color=WHITE),
        ).arrange(DOWN, buff=0.06, aligned_edge=LEFT).to_edge(DOWN, buff=0.16)
        cap.add_background_rectangle(color=BLACK, opacity=0.85)
        win.play(FadeIn(cap), run_time=0.8)
        win.play(Wait(2.4))
        win.close()   #cierra la ventana RTM
```

Qué hace este código: un título superior indica primero que esta sección trata sobre las tres variantes de `add_background_rectangle`; a continuación, se colocan tres barras verticales rojas, azules y verdes como «fondo ocupado», con el texto blanco `READABLE` en la parte superior; tiene un bloque negro detrás (`add_background_rectangle(color=BLACK, opacity=0.95)`), de modo que las partes que cruzan las rayas brillantes siguen siendo claramente legibles; el `A B` del medio utiliza la variante dos `add_background_rectangle_to_submobjects`, con un bloque detrás de **cada letra**; Los dos círculos de la parte inferior utilizan la variante tres `add_background_rectangle_to_family_members_with_points`, que respalda a todos los miembros de la familia que tienen vértices. Las tres líneas de texto de la parte inferior (`1.` / `2.` / `3.`) asignan cada llamada a sus objetos, y la función del fondo es hacer que el primer plano destaque sobre un fondo recargado.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-background.mp4" controls width="560"></video>

> Nota: el rectángulo de fondo es **un submobject del objeto** y se mueve/escala con él; poner fondo a todo un `Text` hace que el rectángulo envuelva **todos los glifos**, así que para poner fondo solo a algunas letras coloreadas, trocee los glifos y use la variante dos. `opacity` vale 0.75 por defecto, lo que puede verse demasiado oscuro sobre un fondo sólido — bájelo según convenga.

---

Véase también: [Construcción y contenedores](01-Construcción-contenedores-y-add-remove.md) | [Sintaxis de animate](07-La-sintaxis-.animate.md)
