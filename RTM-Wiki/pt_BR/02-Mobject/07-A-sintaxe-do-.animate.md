# A sintaxe do .animate

Transformar "qualquer método que você chama em um objeto" em uma animação de transição é o padrão mais comum na pré-visualização ao vivo.

## Parâmetros

### .animate (propriedade)

```python
def animate(**play_kwargs) -> _AnimationBuilder
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `**play_kwargs` | `Any` | — | as palavras-chave logo após `.animate(...)` **não são parâmetros de `Scene.play`**; elas são aplicadas via `setattr` ao objeto de animação depois que ele é construído (`run_time=`, `rate_func=`, `lag_ratio=`…); elas **devem vir logo após `.animate`, antes da chamada do método** |

> **Retorna**: um `_AnimationBuilder`, que `Scene.play` finalmente transforma em uma animação. `mob.set_fill(RED)` muda instantaneamente, `mob.animate.set_fill(RED)` reproduz uma animação de transição; vários métodos podem ser encadeados em **uma única** animação.

**Três armadilhas comuns**

1. O mesmo objeto pode aparecer apenas uma vez em um único `play`: escreva `m.animate.shift(RIGHT).rotate(PI)` em vez de dividir em duas animações.
2. `.animate` é **interpolação linear entre pontos**, não animação por caminho; para se mover ao longo de um caminho ou girar continuamente por ângulo, use `MoveAlongPath` / `Rotate` / `Rotating`.
3. Para acompanhar as mudanças contínuas de um `ValueTracker`, use um updater em vez de `.animate`.

#### Exemplo: deslocamento, encadeamento, parâmetros de play e `set`

Um quadrado vermelho faz um deslocamento simples, encadeia "escala + rotação" em uma animação de duas etapas e então passa parâmetros de play via `animate(run_time=..., rate_func=there_and_back)`.

Um retângulo laranja demonstra `set` com `animate`.

```python
from real_time_manim import Scene, Square, Rectangle, \
    RED, ORANGE, DOWN, LEFT, RIGHT, PI, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimateBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        s = Square(color=RED, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   #quadrado vermelho
        self.add(s)   #adiciona à cena
        win.play(s.animate.shift(RIGHT * 1.6), run_time=0.5)   #o ".animate" mais simples: um deslocamento
        win.play(s.animate.scale(1.5).rotate(PI / 6), run_time=0.6)   #encadeado: uma animação em duas etapas
        win.play(s.animate(run_time=0.8, rate_func=there_and_back).shift(DOWN), run_time=0.8)   #parâmetros de play logo após ".animate"
        rect = Rectangle(width=2.0, height=1.0, color=ORANGE, fill_opacity=0.6).shift(RIGHT * 3.5)   #retângulo laranja
        self.add(rect)   #adiciona à cena
        win.play(rect.animate.set(width=5.0), run_time=0.5)   #set com animate: dimensiona para as dimensões alvo
        win.play(Wait(0.4))   #espera 0,4 s
        win.close()   #fecha a janela RTM
```

O que este código faz: o quadrado vermelho executa três etapas.

- `animate.shift`: o uso mais simples, um deslocamento.
- `animate.scale(1.5).rotate(PI / 6)`: encadeia escala e rotação **juntas** para que uma única animação faça ambas suavemente (dividir em dois plays gira primeiro e escala depois — uma aparência completamente diferente).
- `animate(run_time=0.8, rate_func=there_and_back).shift(DOWN)`: parâmetros de play logo após `.animate`, então o quadrado desce e volta.

O retângulo laranja à direita demonstra `rect.animate.set(width=5.0)`: uma animação de transição que dimensiona para **dimensões alvo** (em vez de por um fator).

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-animate.mp4" controls width="560"></video>

> Nota:
>
> - Os parâmetros entre parênteses de `.animate(...)` **só aceitam** atributos válidos para `setattr` no objeto de animação (`run_time` / `rate_func` / `lag_ratio` / `reverse_rate_function`…); coloque-os na posição de argumento do método e eles se tornam argumentos do método — `animate.shift(2)` e `animate(run_time=2)` são duas coisas totalmente diferentes.
> - Métodos encadeados são executados em ordem, e `run_time` é a duração total da **cadeia inteira**.
> - `lag_ratio=0.3` não tem efeito em um objeto **sem submobjects**; o RTM agora emite um `UserWarning` para dizer isso explicitamente em vez de ficar em silêncio.

### override_animate (decorador de nível de módulo)

```python
def override_animate(method: types.MethodType) -> Callable[[types.MethodType], types.MethodType]
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `method` | método não vinculado | — | o método que está sendo substituído (definido em uma subclasse de `Mobject`) |

> **Retorna**: um decorador. Ele especifica, para um método personalizado, "qual animação reproduzir quando chamado por meio de `.animate`": o método decorado retorna uma `Animation`, e `.animate.method(...)` a reproduz em vez de "executar diretamente e depois interpolar". **Limitação**: o método substituído **não pode** aparecer encadeado com outros métodos no mesmo `.animate`.

#### Exemplo: uma chamada simples vs. uma chamada `.animate`

`PulseSquare` define um método simples `pulse` (escala diretamente, instantaneamente) e o associa a uma animação `Transform` via `@override_animate(pulse)`.

O bloco da esquerda é chamado diretamente e cresce instantaneamente; o bloco da direita é chamado por meio de `.animate` e cresce suavemente.

```python
from real_time_manim import Scene, Square, \
    PURPLE, LEFT, RIGHT, Transform, override_animate
from real_time_manim.vulkan_bind import MLWindow, Wait

class PulseSquare(Square):   #uma subclasse personalizada: associa um método simples a uma animação dedicada
    def pulse(self, scale_factor):   #chamada simples: escala diretamente (instantaneamente)
        self.scale(scale_factor)

    @override_animate(pulse)   #diz ao "pulse" qual animação reproduzir em uma chamada ".animate"
    def _pulse_animation(self, scale_factor, anim_args=None):   #parâmetros correspondem ao método original, mais anim_args
        if anim_args is None:
            anim_args = {}
        target = self.copy().scale(scale_factor)   #forma alvo
        return Transform(self, target, **anim_args)   #retorna a animação: faz a transição suavemente


class OverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        ds = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   #esquerda: chamado diretamente
        ds2 = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(RIGHT * 3.5)   #direita: chamado por meio de animate
        self.add(ds, ds2)   #adiciona à cena
        ds.pulse(1.4)   #uma chamada direta → passa pelo método simples (cresce instantaneamente)
        win.play(Wait(0.5))   #vê a mudança instantânea
        win.play(ds2.animate.pulse(1.4), run_time=0.6)   #uma chamada ".animate" → substituída pela animação retornada (suave)
        win.play(Wait(0.4))   #espera 0,4 s
        win.close()   #fecha a janela RTM
```

O que este código faz: `PulseSquare.pulse(1.4)` normalmente é apenas "um `scale` direto" — o bloco da esquerda é chamado diretamente e cresce em um quadro.

Na mesma classe, o método decorado com `@override_animate(pulse)` define "o que reproduzir em uma chamada `.animate`": o `ds2.animate.pulse(1.4)` do bloco da direita o aciona, ele retorna um `Transform` (um instantâneo após a escala), e o bloco da direita cresce **suavemente**. Um método, dois estilos de chamada, dois comportamentos — esse é o ponto do override.

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-override.mp4" controls width="560"></video>

> Nota:
>
> - O método do decorador (o `_xxx_animation` que começa com sublinhado) tem uma assinatura com os parâmetros do método original mais `anim_args` (os parâmetros de play dentro de `.animate(...)`); seu valor de retorno deve ser uma `Animation`.
> - O método substituído **não pode** ser misturado com outros métodos na mesma cadeia `.animate` (isso gera erro ou ignora o override).
> - Uma chamada direta sempre passa pela implementação original; mantenha os dois comportamentos distinguindo-os com este decorador.

### add_animation_override / animation_override_for (métodos de classe)

```python
def add_animation_override(animation_class: type[Animation],
                           override_func: FunctionOverride) -> None
def animation_override_for(animation_class: type[Animation]) -> FunctionOverride | None
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | a classe de animação substituída, como `FadeIn` |
| `override_func` | callable | — | uma função que retorna a nova animação, recebendo os parâmetros do construtor |

> **Retorna**: `None` para o primeiro; a função registrada ou `None` para o segundo. Registra/consulta programaticamente "a implementação substituta de uma classe de animação para esta subclasse" — a camada abaixo de `@override_animate`. Ela **se aplica apenas à classe atual** (não às subclasses); registrar a mesma classe de animação duas vezes lança `MultiAnimationOverrideException`.

#### Exemplo: registrando FadeIn → FadeOut

Registre "`FadeIn` se torna `FadeOut`" para `FlashSquare`: imprima a consulta ao registro, e reproduzir `FadeIn(sq)` na verdade executa um fade-out — o quadrado visível some na hora.

```python
from real_time_manim import Scene, Square, \
    TEAL, FadeIn, FadeOut, Transform
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlashSquare(Square):   #apenas uma classe transportadora para o registro
    pass


class AddOverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        FlashSquare.add_animation_override(FadeIn, lambda mobject, **kwargs: FadeOut(mobject))   #registra: FadeIn se torna FadeOut
        print("override_for(FadeIn) =", FlashSquare.animation_override_for(FadeIn))   #consulta: obtém a função registrada
        print("override_for(Transform) =", FlashSquare.animation_override_for(Transform))   #nunca registrado: None
        sq = FlashSquare(color=TEAL, side_length=1.4, fill_opacity=0.7)   #quadrado verde-azulado
        self.add(sq)   #adiciona à cena
        win.play(FadeIn(sq), run_time=0.6)   #o código diz FadeIn; o registro troca por FadeOut (o objeto visível desaparece com fade na hora)
        win.play(Wait(0.4))   #espera 0,4 s
        win.close()   #fecha a janela RTM
```

O que este código faz: três etapas no total.

- Primeiro, registre uma regra na classe `FlashSquare` — "quando esta classe encontrar `FadeIn`, troque por uma função que retorna `FadeOut`".
- `animation_override_for(FadeIn)` consulta a função recém-registrada, enquanto `animation_override_for(Transform)` não encontra nada e retorna `None`.
- Então, um quadrado verde-azulado **já na tela** é reproduzido com `win.play(FadeIn(sq))` — o registro entra em vigor, `FadeOut` realmente é executado, e o quadrado desaparece com fade na hora.

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-add_override.mp4" controls width="560"></video>

> Nota: o registro é **no nível da classe** e **não é herdado pelas subclasses**; registrar a mesma classe de animação duas vezes lança `MultiAnimationOverrideException` (remova a antiga antes de alterá-la).
>
> Esta API é de nível mais baixo que `@override_animate` — ela substitui **por classe de animação**, enquanto `@override_animate` substitui **por método**; prefira a última para animações personalizadas do dia a dia.

---

Veja também: [Cópia, Derivação e Estado](06-Cópia-Derivação-e-Estado.md) | [Animações com Updater](09-Classes-de-animação-com-updater-executadas-diretamente-por-Scene.play.md)
