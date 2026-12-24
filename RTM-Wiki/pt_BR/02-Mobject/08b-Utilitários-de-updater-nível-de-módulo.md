# Utilitários de updater (nível de módulo)

Funções de conveniência em nível de módulo fornecidas por `manim.animation.updaters`: redesenhar em uma linha, translação/rotação constante e transformar uma animação em um updater.

## Parâmetros

### always_redraw

```python
def always_redraw(func: Callable[[], M]) -> M
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `func` | callable sem parâmetros | — | uma função fábrica que retorna um novo `Mobject` |

> **Retorna**: o `Mobject` com seu updater já anexado (ou seja, o primeiro resultado de `func()`); basta `self.add(...)` nele. A forma padrão de fazer um `ValueTracker` conduzir "uma forma que depende do valor atual" — a cada quadro a fábrica é reexecutada e seu resultado recebe `become`.

#### Exemplo: um ponto em um trilho

Um `ValueTracker` se move ao longo de um trilho e `always_redraw` redesenha um ponto a partir do valor atual a cada quadro — a posição do ponto acompanha o número em tempo real.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysRedrawDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        alpha = ValueTracker(0.0)   #rastreador de valor
        track = Line(LEFT * 3.0, RIGHT * 3.0, color=GREY)   #um trecho de trilho
        self.add(track)   #adiciona à cena
        bead = always_redraw(lambda: Dot(color=RED, radius=0.12).move_to(LEFT * 3.0 + alpha.get_value() * RIGHT))   #redesenha o ponto a partir do valor atual a cada quadro
        self.add(bead)   #adiciona à cena (o valor de retorno é o objeto com seu updater anexado)
        win.play(alpha.animate.set_value(6.0), run_time=1.7)   #conduz o rastreador: o ponto percorre o trilho de forma constante
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: o trilho cinza vai de `x=-3` a `x=+3`; enquanto o `ValueTracker` anima de 0 a 6, `always_redraw(lambda: Dot(...))` constrói um ponto totalmente novo **a cada quadro** — sua posição é calculada a partir de `alpha.get_value()` e aplicada com `become` sobre o ponto antigo.

O efeito é um ponto vermelho deslizando de forma constante ao longo do trilho: o número muda e a forma é sempre calculada e desenhada na hora. Esta é a postura padrão para "uma forma que depende de algum valor que muda".

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_redraw.mp4" controls width="560"></video>

> Nota: a função fábrica deve retornar um **novo objeto** e é executada a cada quadro — portanto não coloque trabalho pesado nela (como construir um `Text` a cada vez).
>
> O objeto de `always_redraw` também pode ir direto para uma animação `play` (como `TransformFromCopy`); internamente é apenas `add_updater` + `become`.

### always / f_always (funções em nível de módulo)

```python
def always(method: Callable, *args, **kwargs) -> Mobject
def f_always(method: Callable[[M], None], *arg_generators, **kwargs) -> M
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `method` | método vinculado | — | deve ser um método em uma instância de `Mobject`, caso contrário a asserção falha |
| `*args` | any | — | parâmetros fixos, avaliados uma vez no momento da anexação (apenas `always`) |
| `*arg_generators` | callables sem parâmetros | — | geradores de argumentos chamados uma vez por quadro e então passados ao método alvo (apenas `f_always`) |

> **Retorna**: o `Mobject` ao qual o método pertence. Mesmo nome da propriedade `Mobject.always`, mas **uma coisa diferente**; os parâmetros de `always` são avaliados uma vez no momento da anexação, enquanto os de `f_always` são avaliados a cada quadro — a única diferença entre os dois.

#### Exemplo: um rótulo seguidor por linha

`always(tag.next_to, sq, UP, ...)` mantém o rótulo amarelo permanentemente acima do quadrado; `f_always(tag2.next_to, lambda: sq, lambda: DOWN, ...)` usa geradores de argumentos para manter o rótulo verde abaixo.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysFnDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=1.2).shift(LEFT * 3.0)   #quadrado azul
        self.add(sq)   #adiciona à cena
        tag = Text("always", font_size=24, color=YELLOW)   #o rótulo superior
        always(tag.next_to, sq, UP, buff=0.3)   #always: parâmetros avaliados uma vez no momento da anexação (a referência continua funcionando)
        self.add(tag)   #adiciona à cena
        tag2 = Text("f_always", font_size=24, color=GREEN)   #o rótulo inferior
        f_always(tag2.next_to, lambda: sq, lambda: DOWN, buff=0.3)   #f_always: os geradores de argumentos são reavaliados a cada quadro
        self.add(tag2)   #adiciona à cena
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   #os dois rótulos, um acima e um abaixo, acompanham o tempo todo
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: o rótulo amarelo acima do quadrado azul é anexado com `always(tag.next_to, sq, UP, buff=0.3)` — o parâmetro `sq` é uma referência, então avaliá-lo uma vez no momento da anexação é suficiente (sua posição é lida novamente a cada execução).

O rótulo verde abaixo usa `f_always`, com a referência escrita como `lambda: sq` e a direção como `lambda: DOWN`, cada uma chamada uma vez por quadro antes de ser passada.

Durante os 0,8 s em que o quadrado se move para a direita, os dois rótulos acompanham acima e abaixo o tempo todo — qualquer um funciona no dia a dia, mas quando você precisa de "uma referência / direção diferente a cada quadro" só `f_always` consegue.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_fn.mp4" controls width="560"></video>

> Nota:
>
> - O que `always` recebe deve ser um **método vinculado** (`tag.next_to`, não `Tag.next_to`); passá-lo errado faz `assert_is_mobject_method` lançar `AssertionError`.
> - Os parâmetros mantêm o valor do momento da anexação — use `f_always` para valores que mudam.
> - Ele e a propriedade `Mobject.always` (veja [Updaters](08-Updaters-métodos-em-Mobject.md)) são duas implementações separadas com comportamento quase idêntico.

### always_shift / always_rotate

```python
def always_shift(mobject: M, direction: Vector3DLike = RIGHT, rate: float = 0.1) -> M
def always_rotate(mobject: M, rate: float = 20 * DEGREES, **kwargs) -> M
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | o objeto sendo movido / rotacionado |
| `direction` | vetor | `RIGHT` | a direção da translação (é normalizada, então a magnitude não importa) |
| `rate` | `float` | `0.1` / `20 * DEGREES` | a distância percorrida por segundo / o ângulo girado por segundo |
| `**kwargs` | `Any` | — | apenas `always_rotate`: repassado para `Mobject.rotate` (como `about_point=`) |

> **Retorna**: aquele objeto. Cada um anexa um updater baseado em tempo — o objeto se move/rotaciona de forma constante **sem saber disso**, não é `play`ado e avança com o tempo da cena; pare-o com `clear_updaters()`. O exemplo também demonstra `assert_is_mobject_method` (um auxiliar de verificação de argumentos que confirma que o que foi passado é um método vinculado de `Mobject`; ele retorna `None`).

#### Exemplo: mover e rotacionar ao mesmo tempo

Um triângulo verde anexa tanto `always_shift` (mover 1 para a direita por segundo) quanto `always_rotate` (90° por segundo), movendo e rotacionando ao mesmo tempo por 1,2 s, e `clear_updaters()` para ambos juntos.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysShiftRotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        tri = Triangle(color=GREEN).set_fill(GREEN, opacity=1).scale(0.8).shift(DOWN * 1.5 + LEFT * 3.0)   #triângulo verde
        self.add(tri)   #adiciona à cena
        assert_is_mobject_method(tri.shift)   #auxiliar de verificação de argumentos: confirma que é um método vinculado em um Mobject (retorna None)
        print("assert_is_mobject_method -> None")
        always_shift(tri, direction=RIGHT, rate=1.0)   #translação constante para a direita: 1,0 unidade por segundo
        always_rotate(tri, rate=PI / 2)   #autorrotação constante: 90° por segundo
        win.play(Wait(2.0))   #movendo e rotacionando ao mesmo tempo
        tri.clear_updaters()   #para ambos os updaters juntos
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: o triângulo verde sólido anexa `always_shift(direction=RIGHT, rate=1.0)` e `always_rotate(rate=PI / 2)` — dois updaters baseados em tempo **independentes** conduzindo-o ao mesmo tempo, então durante o `Wait` de 1,2 segundos ele desliza 1,2 unidades para a direita enquanto gira no sentido horário cerca de 108°.

Sem `play`, sem classes de animação — tudo é conduzido pelo loop de renderização a cada quadro; `clear_updaters()` para ambos. `assert_is_mobject_method(tri.shift)` demonstra a verificação de argumentos que essas funções usam internamente (ela retorna `None`).

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_shift_rotate.mp4" controls width="560"></video>

> Nota: várias chamadas `always_*` se acumulam (cada uma é seu próprio updater); `always_rotate` rotaciona em torno do próprio centro por padrão — adicione `about_point=` para rotacionar em torno de outro ponto.
>
> Para "ir por um tempo, parar por um tempo" você precisa anexar/limpar updaters por conta própria, ou mudar para uma animação `animate`.

### turn_animation_into_updater / cycle_animation

```python
def turn_animation_into_updater(animation: Animation, cycle: bool = False,
                                delay: float = 0, **kwargs) -> Mobject
def cycle_animation(animation: Animation, **kwargs) -> Mobject
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `animation` | `Animation` | — | a animação a transformar em updater (**ela não passa por `play`**) |
| `cycle` | `bool` | `False` | se deve repetir para sempre (`cycle_animation` é um atalho para `cycle=True`) |
| `delay` | `float` | `0` | os segundos de atraso antes de começar |

> **Retorna**: o `Mobject` ao qual a animação pertence. Ela não passa por `play` e avança automaticamente com o tempo da cena, removendo seu updater quando termina (com `cycle=True` ela continua para sempre até você limpá-la manualmente com `clear_updaters()`).

#### Exemplo: uma volta completa vs. girar para sempre

`turn_animation_into_updater(Rotate(..., angle=TAU), cycle=False)` do bloco da esquerda para por conta própria após uma volta completa; `cycle_animation(...)` do bloco da direita continua girando até ser parado manualmente.

```python
from real_time_manim import (
    Scene, Square, Triangle, Line, Dot, Text, ValueTracker,
    BLUE, RED, GREEN, YELLOW, GREY, ORANGE,
    UP, DOWN, LEFT, RIGHT, PI, TAU, FadeIn, Rotate,
    always_redraw, always, f_always, always_shift, always_rotate,
    turn_animation_into_updater, cycle_animation, assert_is_mobject_method,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + UP * 1.5)   #esquerda: termina após uma volta completa
        self.add(sq)   #adiciona à cena
        turn_animation_into_updater(Rotate(sq, angle=TAU), cycle=False, delay=0)   #transforma a animação em updater: ela avança com o tempo da cena
        win.play(Wait(1.6))   #observa-a completar uma volta completa sozinha
        sq2 = Square(color=ORANGE, side_length=1.0).shift(RIGHT * 3.5 + UP * 1.5)   #direita: repete para sempre
        self.add(sq2)   #adiciona à cena
        cycle_animation(Rotate(sq2, angle=TAU))   #atalho para cycle=True: continua girando para sempre
        win.play(Wait(1.6))   #observa-a continuar girando
        sq2.clear_updaters()   #para-a
        win.play(Wait(1.6))   #aguarda 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: os dois quadrados recebem, cada um, uma forma de "transformar uma animação em um updater".

A animação `Rotate` do bloco da esquerda **não** é entregue a `play`; em vez disso, `turn_animation_into_updater(...)` a transforma em um updater — ela rotaciona por conta própria com o tempo da cena e termina automaticamente após uma volta completa (`TAU`). O bloco da direita usa `cycle_animation(...)` (ou seja, `cycle=True`) para repetir para sempre, então durante os mesmos 0,9 s ela avança o quanto avançar, e `clear_updaters()` finalmente a para manualmente.

Bom para efeitos como "continuar girando/piscando em segundo plano" que você não quer que ocupem `play`.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-anim_updater.mp4" controls width="560"></video>

> Nota: uma vez que o objeto de animação foi passado, **não o `play` você mesmo** (isso o conduziria duas vezes); uma animação com `cycle=True` deve ser parada manualmente.
>
> `delay=` escalona o início de vários updaters de animação.

---

Veja também: [Updaters](08-Updaters-métodos-em-Mobject.md) | [Updater Animations](09-Classes-de-animação-com-updater-executadas-diretamente-por-Scene.play.md) | [ValueTracker](10-ValueTracker-números-animáveis.md)
