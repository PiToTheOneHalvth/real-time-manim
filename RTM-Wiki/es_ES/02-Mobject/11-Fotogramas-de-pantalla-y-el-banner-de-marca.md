# Fotogramas de pantalla y el banner de marca

Rectángulos de maqueta de diseño y el banner oficial del logotipo de Manim — los objetos visuales de baja frecuencia en `frame.py` / `logo.py`.

## Parámetros

### ScreenRectangle

```python
def ScreenRectangle(aspect_ratio: float = 16.0 / 9.0, height: float = 4,
                    **kwargs: Any) -> None
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `aspect_ratio` | `float` | `16/9` | relación de aspecto |
| `height` | `float` | `4` | altura |
| `**kwargs` | `Any` | — | se pasan a `Rectangle` (`color=`, `fill_opacity=`, …) |

> **Devuelve**: un nuevo `ScreenRectangle` (hereda todos los métodos de `Rectangle`). Un rectángulo construido con una «relación de pantalla», que normalmente representa «una pantalla / un área de diseño», y se organiza con `arrange`, `to_edge`. **Propiedad adicional de lectura/escritura `aspect_ratio`**: asignarle un valor llama automáticamente a `stretch_to_fit_width`, cambiando la relación sin cambiar la altura.

#### Ejemplo: una pantalla de maqueta 16:9 y `aspect_ratio`

Dos rectángulos de pantalla 16:9 uno al lado del otro; establecer el `aspect_ratio` del derecho a 1.0 mantiene la altura y reduce el ancho hasta igualarlo a la altura.

```python
from real_time_manim import Scene, ScreenRectangle, \
    BLUE, GREEN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScreenRectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de Manim llamada "self" a la ventana RTM llamada "win"
        s1 = ScreenRectangle(height=2.6, color=BLUE)   # una pantalla de maqueta generada en 16:9
        s1.shift(LEFT * 3.4)   # colocarla a la izquierda
        s2 = ScreenRectangle(height=2.6, color=GREEN).next_to(s1, RIGHT, buff=0.5)   # una comparación a la derecha
        self.add(s1, s2)   # añadir a la escena
        print("s1 width, height =", round(s1.width, 2), round(s1.height, 2))   #16:9
        win.play(FadeIn(s1), FadeIn(s2), run_time=1.0)   # fundido de entrada
        s2.aspect_ratio = 1.0   # propiedad adicional de lectura/escritura: se convierte en un cuadrado, altura sin cambios (surte efecto al instante)
        print("s2 after =", round(s2.aspect_ratio, 2), round(s2.width, 2), round(s2.height, 2))   #1.0 2.6 2.6
        win.play(Wait(1.6))   # pausar para ver el resultado
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: dos rectángulos de pantalla de 2.6 de alto aparecen con fundido uno al lado del otro — la relación ancho-alto de `s1` es 4.62 : 2.6 = 16 : 9 (verificable en la consola).

Luego, asignar directamente `s2.aspect_ratio = 1.0` hace que el setter `stretch_to_fit_width` reduzca el ancho a 2.6 mientras la **altura permanece igual**, así que la pantalla verde se convierte en un cuadrado en pantalla. Este es el bloque de construcción básico para «maquetar según la relación de pantalla».

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-screen_rect.mp4" controls width="560"></video>

> Nota: asignar `aspect_ratio` es **instantáneo** (para una transición escriba `animate.set(aspect_ratio=...)`); solo cambia el ancho y nunca toca `height`.
>
> El rectángulo de maqueta es un área en **coordenadas de mundo**; no espere que siga automáticamente el zoom de la cámara (véase la nota sobre ajuste a bordes en [02 Posicionamiento](02-Posicionamiento.md)).

### FullScreenRectangle

```python
def FullScreenRectangle(**kwargs: Any) -> None
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | se pasan a `ScreenRectangle` (p. ej. `fill_opacity=`, `color=`) |

> **Devuelve**: un nuevo `FullScreenRectangle`. Un rectángulo que cubre toda la pantalla (su altura proviene de `config.frame_height`), usado comúnmente como máscara o fondo atenuado: `FullScreenRectangle(fill_opacity=0.7, color=BLACK)`.

#### Ejemplo: una máscara de atenuación a pantalla completa

Se coloca una máscara negra semitransparente sobre una escena de texto blanco y un cuadrado, atenuándolo todo; `remove` retira la máscara y restaura la escena.

```python
from real_time_manim import Scene, Square, Text, FullScreenRectangle, \
    BLUE, WHITE, BLACK, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FullScreenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de Manim llamada "self" a la ventana RTM llamada "win"
        txt = Text("SCENE", font_size=48, color=WHITE)   # texto blanco
        sq = Square(color=BLUE, side_length=1.5).shift(DOWN * 1.5)   # cuadrado azul
        self.add(txt, sq)   # añadir a la escena
        win.play(FadeIn(txt), FadeIn(sq), run_time=0.9)   # hacer aparecer el contenido con fundido
        mask = FullScreenRectangle(fill_opacity=0.7, color=BLACK)   # una máscara de atenuación que cubre toda la pantalla
        self.add(mask)   # añadir a la escena
        win.play(FadeIn(mask), run_time=1.0)   # la máscara aparece con fundido: toda la pantalla se atenúa
        win.play(Wait(0.9))   # pausar para ver el efecto de la máscara
        self.remove(mask)   # retirar la máscara
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el texto blanco y el cuadrado azul aparecen con fundido primero, luego aparece con fundido un `FullScreenRectangle(fill_opacity=0.7, color=BLACK)` — cubre toda la pantalla automáticamente (sin necesidad de calcular el tamaño), atenuándolo todo al 30 % de brillo.

Tras una pausa de 0.4 segundos para ver el efecto, `self.remove(mask)` retira la máscara y restaura lo original. Esta es la forma estándar de hacer un «atenuado para una transición».

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-fullscreen.mp4" controls width="560"></video>

> Nota: la máscara se construye con el **tamaño del fotograma** (`frame_height`/`frame_width`), a diferencia de `ScreenRectangle`; `remove` la retira al instante, así que para desvanecerla anime su `fill_opacity`.
>
> Si `add` varias máscaras una encima de otra, la última añadida se dibuja encima.

### ManimBanner

```python
def ManimBanner(dark_theme: bool = True)
def create(run_time: float = 2) -> AnimationGroup
def expand(run_time: float = 1.5, direction: str = "center") -> Succession
def scale(scale_factor: float, **kwargs: Any) -> Self
```

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `dark_theme` | `bool` | `True` | `True` tema oscuro (texto claro), `False` tema claro (texto oscuro) |
| `run_time` | `float` | `2` / `1.5` | duración de la animación de `create` / `expand` |
| `direction` | `str` | `"center"` | la dirección a la que cede el icono de `expand`. **Solo** se aceptan `"left"` / `"right"` / `"center"`; cualquier otro valor lanza `ValueError` |
| `scale_factor` | `float` | — | multiplicador de escala |

> **Devuelve**: `create` devuelve un `AnimationGroup` (la forma del logotipo girando y entrando, más la letra `M` apareciendo con fundido; es una sobrescritura de `Create`, así que funcionan tanto `banner.create()` como `Create(banner)`); `expand` devuelve una `Succession` (expande el logotipo de solo icono al banner completo «manim», y solo después de expandir se añade con `add` el grupo de letras `anim`); `scale` es una versión sobrescrita: además registra `self.scale_factor` y escala en sincronía el grupo de letras `anim` aún no montado, manteniendo el espaciado correcto cuando se ejecuta `expand()` — **debe usar esta versión, no la evite**. Atributos comunes: `M`, `circle`, `square`, `triangle`, `shapes`, `anim` (aparece solo tras expandir), `font_color`, `scale_factor`.

#### Ejemplo: create → expand → una dirección ilegal

Un banner de tema oscuro escalado a 0.8 en la parte inferior: `create` reproduce la entrada del logotipo y `expand` lo expande al logotipo textual completo; luego un `try` demuestra que una `direction` ilegal lanza `ValueError`, y finalmente se imprime el atributo `anim` para confirmar que está montado tras expandir.

```python
from real_time_manim import Scene, ManimBanner, \
    DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BannerDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crear una ventana RTM
        win.scene = self   # vincular la escena de Manim llamada "self" a la ventana RTM llamada "win"
        banner = ManimBanner(dark_theme=True)   # banner de tema oscuro
        banner.scale(0.8)   # debe usar la escala sobrescrita: escala en sincronía el grupo de letras aún no montado
        banner.to_edge(DOWN, buff=0.8)   # colocarlo en la parte inferior
        print("font_color =", banner.font_color, "| scale_factor =", banner.scale_factor)   # atributos comunes
        self.add(banner)   # añadir a la escena
        cap = Text("ManimBanner: ManimCE's own banner; the letters spell Manim", font_size=22,
                   color=GREY_B).to_edge(UP)   #say what this banner is -- not a plug
        self.add(cap)
        win.play(banner.create(run_time=2.0))   #the logo spins in; the letter M fades in
        win.play(banner.expand(run_time=1.7, direction="center"))   #expand to the full "manim" banner
        try:
            banner.expand(direction="up")   # una dirección ilegal lanza ValueError
        except ValueError as exc:
            print("expand illegal direction ->", str(exc)[:50])
        print("anim attribute =", getattr(banner, "anim", None) is not None)   # anim se monta solo tras expandir
        win.play(Wait(1.6))   # pausar 1.6 s
        win.close()   # cerrar la ventana RTM
```

Qué hace este código: el `ManimBanner` de tema oscuro primero se escala con `scale(0.8)` (se requiere la versión sobrescrita; de lo contrario, el espaciado de `expand` es incorrecto) y se coloca en la parte inferior; `banner.create(run_time=1.2)` reproduce la entrada — la forma del logotipo gira y entra y la letra `M` aparece con fundido; luego `expand(run_time=1.0, direction="center")` hace que el icono ceda y lo expande al logotipo textual completo «manim».

Por último, un `try` ejecuta un `expand(direction="up")` ilegal y la consola imprime el mensaje de `ValueError` (solo se aceptan `left/right/center`); el atributo `anim` imprime `True` — el grupo de letras se monta solo tras expandir.

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-banner.mp4" controls width="560"></video>

> Nota: `create` y luego `expand` es el orden recomendado oficialmente (`expand` asume que el logotipo ya está en pantalla); hacer primero expand muestra el icono cediendo antes de haber entrado siquiera.
>
> `banner.scale(...)` debe usar la versión sobrescrita propia del banner (escala en sincronía el grupo `anim` aún no montado); llamar directamente a `Mobject.scale(banner, ...)` desalineará el espaciado de las letras durante la expansión.

---

Véase también: [APIs misceláneas](11b-El-resto-de-la-API-poco-frecuente-pero-público.md) | [Sintaxis de animate](07-La-sintaxis-.animate.md)
