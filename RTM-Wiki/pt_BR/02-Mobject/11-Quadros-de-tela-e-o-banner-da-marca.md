# Quadros de tela e o banner da marca

Retângulos de mock-up de layout e o banner oficial do logo Manim — os objetos visuais de baixa frequência em `frame.py` / `logo.py`.

## Parâmetros

### ScreenRectangle

```python
def ScreenRectangle(aspect_ratio: float = 16.0 / 9.0, height: float = 4,
                    **kwargs: Any) -> None
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `aspect_ratio` | `float` | `16/9` | proporção (aspect ratio) |
| `height` | `float` | `4` | altura |
| `**kwargs` | `Any` | — | repassados para `Rectangle` (`color=`, `fill_opacity=`, …) |

> **Retorna**: um novo `ScreenRectangle` (herda todos os métodos de `Rectangle`). Um retângulo construído em uma "proporção de tela", geralmente representando "uma tela / uma área de layout", e organizado com `arrange`, `to_edge`. **Propriedade extra de leitura/escrita `aspect_ratio`**: atribuir a ela chama automaticamente `stretch_to_fit_width`, alterando a proporção sem mudar a altura.

#### Exemplo: uma tela mock-up 16:9 e `aspect_ratio`

Dois retângulos de tela 16:9 lado a lado; definir o `aspect_ratio` do direito para 1.0 mantém a altura e encolhe a largura até igualar a altura.

```python
from real_time_manim import Scene, ScreenRectangle, \
    BLUE, GREEN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScreenRectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        s1 = ScreenRectangle(height=2.6, color=BLUE)   # uma tela mock-up gerada em 16:9
        s1.shift(LEFT * 3.4)   # coloca à esquerda
        s2 = ScreenRectangle(height=2.6, color=GREEN).next_to(s1, RIGHT, buff=0.5)   # uma comparação à direita
        self.add(s1, s2)   # adiciona à cena
        print("s1 width, height =", round(s1.width, 2), round(s1.height, 2))   #16:9
        win.play(FadeIn(s1), FadeIn(s2), run_time=1.0)   # fade in
        s2.aspect_ratio = 1.0   # propriedade extra de leitura/escrita: torna-se um quadrado, altura inalterada (tem efeito instantâneo)
        print("s2 after =", round(s2.aspect_ratio, 2), round(s2.width, 2), round(s2.height, 2))   #1.0 2.6 2.6
        win.play(Wait(1.6))   # pausa para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: dois retângulos de tela com 2.6 de altura entram com fade in lado a lado — a razão largura-altura de `s1` é 4.62 : 2.6 = 16 : 9 (verificável no console).

Em seguida, atribuir `s2.aspect_ratio = 1.0` diretamente faz o setter `stretch_to_fit_width` encolher a largura para 2.6 enquanto a **altura permanece a mesma**, então a tela verde se torna um quadrado na tela. Este é o bloco de construção básico para "layout por proporção de tela".

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-screen_rect.mp4" controls width="560"></video>

> Nota: atribuir `aspect_ratio` é **instantâneo** (para uma transição escreva `animate.set(aspect_ratio=...)`); ele só altera a largura e nunca mexe em `height`.
>
> O retângulo mock-up é uma área em **coordenadas de mundo**; não espere que ele acompanhe o zoom da câmera automaticamente (veja a nota sobre encaixe nas bordas em [02 Positioning](02-Posicionamento.md)).

### FullScreenRectangle

```python
def FullScreenRectangle(**kwargs: Any) -> None
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | repassados para `ScreenRectangle` (por exemplo `fill_opacity=`, `color=`) |

> **Retorna**: um novo `FullScreenRectangle`. Um retângulo que cobre a tela inteira (sua altura vem de `config.frame_height`), comumente usado como máscara ou fundo escurecido: `FullScreenRectangle(fill_opacity=0.7, color=BLACK)`.

#### Exemplo: uma máscara de escurecimento em tela cheia

Uma máscara preta semitransparente é sobreposta a uma cena com texto branco e um quadrado, escurecendo tudo; `remove` retira a máscara e restaura a cena.

```python
from real_time_manim import Scene, Square, Text, FullScreenRectangle, \
    BLUE, WHITE, BLACK, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FullScreenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        txt = Text("SCENE", font_size=48, color=WHITE)   # texto branco
        sq = Square(color=BLUE, side_length=1.5).shift(DOWN * 1.5)   # quadrado azul
        self.add(txt, sq)   # adiciona à cena
        win.play(FadeIn(txt), FadeIn(sq), run_time=0.9)   # faz o conteúdo entrar com fade in
        mask = FullScreenRectangle(fill_opacity=0.7, color=BLACK)   # uma máscara de escurecimento cobrindo a tela inteira
        self.add(mask)   # adiciona à cena
        win.play(FadeIn(mask), run_time=1.0)   # a máscara entra com fade in: a tela inteira escurece
        win.play(Wait(0.9))   # pausa para ver o efeito da máscara
        self.remove(mask)   # retira a máscara
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o texto branco e o quadrado azul entram com fade in primeiro, depois um `FullScreenRectangle(fill_opacity=0.7, color=BLACK)` entra com fade in — ele cobre a tela inteira automaticamente (sem necessidade de calcular o tamanho), escurecendo tudo para 30% do brilho.

Após pausar 0.4 segundos para ver o efeito, `self.remove(mask)` retira a máscara e restaura o original. Esta é a forma padrão de fazer um "escurecimento para transição".

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-fullscreen.mp4" controls width="560"></video>

> Nota: a máscara é construída com o **tamanho do quadro** (`frame_height`/`frame_width`), diferentemente de `ScreenRectangle`; `remove` a retira instantaneamente, então para fazer um fade out anime seu `fill_opacity`.
>
> Se você fizer `add` de várias máscaras umas sobre as outras, a última adicionada é desenhada por cima.

### ManimBanner

```python
def ManimBanner(dark_theme: bool = True)
def create(run_time: float = 2) -> AnimationGroup
def expand(run_time: float = 1.5, direction: str = "center") -> Succession
def scale(scale_factor: float, **kwargs: Any) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `dark_theme` | `bool` | `True` | `True` tema escuro (texto claro), `False` tema claro (texto escuro) |
| `run_time` | `float` | `2` / `1.5` | duração da animação de `create` / `expand` |
| `direction` | `str` | `"center"` | a direção para a qual o ícone do `expand` cede. **Apenas** `"left"` / `"right"` / `"center"` são aceitos; qualquer outro valor levanta `ValueError` |
| `scale_factor` | `float` | — | multiplicador de escala |

> **Retorna**: `create` retorna um `AnimationGroup` (a forma do logo girando e entrando mais a letra `M` surgindo com fade in; é uma sobrescrita de `Create`, então tanto `banner.create()` quanto `Create(banner)` funcionam); `expand` retorna um `Succession` (ele expande o logo apenas-ícone no banner "manim" completo, e só depois de expandir o grupo de letras `anim` é `add`ed); `scale` é uma versão sobrescrita: ela adicionalmente registra `self.scale_factor` e escala em conjunto o grupo de letras `anim` ainda não montado, mantendo o espaçamento correto quando `expand()` é executado — **você deve usar esta versão, não a contorne**. Atributos comuns: `M`, `circle`, `square`, `triangle`, `shapes`, `anim` (aparece apenas após expandir), `font_color`, `scale_factor`.

#### Exemplo: create → expand → uma direção ilegal

Um banner de tema escuro escalado em 0.8 na parte inferior: `create` reproduz a entrada do logo e `expand` o expande para a marca nominativa completa; em seguida um `try` demonstra uma `direction` ilegal levantando `ValueError`, e por fim o atributo `anim` é impresso para confirmar que ele está montado após expandir.

```python
from real_time_manim import Scene, ManimBanner, \
    DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BannerDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena manim chamada "self" à janela RTM chamada "win"
        banner = ManimBanner(dark_theme=True)   # banner de tema escuro
        banner.scale(0.8)   # deve usar o scale sobrescrito: ele escala em conjunto o grupo de letras ainda não montado
        banner.to_edge(DOWN, buff=0.8)   # coloca na parte inferior
        print("font_color =", banner.font_color, "| scale_factor =", banner.scale_factor)   # atributos comuns
        self.add(banner)   # adiciona à cena
        cap = Text("ManimBanner: ManimCE's own banner; the letters spell Manim", font_size=22,
                   color=GREY_B).to_edge(UP)   #say what this banner is -- not a plug
        self.add(cap)
        win.play(banner.create(run_time=2.0))   #the logo spins in; the letter M fades in
        win.play(banner.expand(run_time=1.7, direction="center"))   #expand to the full "manim" banner
        try:
            banner.expand(direction="up")   # uma direção ilegal levanta ValueError
        except ValueError as exc:
            print("expand illegal direction ->", str(exc)[:50])
        print("anim attribute =", getattr(banner, "anim", None) is not None)   # anim só é montado após expandir
        win.play(Wait(1.6))   # pausa de 1.6s
        win.close()   # fecha a janela RTM
```

O que este código faz: o `ManimBanner` de tema escuro primeiro recebe `scale(0.8)` (a versão sobrescrita é obrigatória, caso contrário o espaçamento de `expand` fica errado) e é posicionado na parte inferior; `banner.create(run_time=1.2)` reproduz a entrada — a forma do logo gira e entra e a letra `M` surge com fade in; então `expand(run_time=1.0, direction="center")` faz o ícone ceder e o expande para a marca nominativa "manim" completa.

Por fim, um `try` executa um `expand(direction="up")` ilegal e o console imprime a mensagem do `ValueError` (apenas `left/right/center` são aceitos); o atributo `anim` imprime `True` — o grupo de letras só é montado após expandir.

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-banner.mp4" controls width="560"></video>

> Nota: `create` e depois `expand` é a ordem oficialmente recomendada (`expand` assume que o logo já está na tela); fazer expand primeiro mostra o ícone cedendo antes mesmo de ele ter entrado.
>
> `banner.scale(...)` deve usar a versão sobrescrita do próprio banner (ela escala em conjunto o grupo `anim` ainda não montado); chamar `Mobject.scale(banner, ...)` diretamente desalinhará o espaçamento das letras durante a expansão.

---

Veja também: [Misc APIs](11b-O-restante-da-API-de-baixa-frequência-mas-público.md) | [animate Syntax](07-A-sintaxe-do-.animate.md)
