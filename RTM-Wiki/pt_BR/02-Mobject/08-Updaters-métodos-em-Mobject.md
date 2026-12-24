# Updaters: métodos em Mobject

Anexe a um objeto uma função que "executa a cada quadro": acompanhamento, acúmulo de movimento, leituras ao vivo.

## Parâmetros

### add_updater

```python
def add_updater(update_function: _Updater, index: int | None = None,
                call_updater: bool = False) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `update_function` | callable | — | `f(mob)` é a forma não baseada em tempo, uma vez por quadro; `f(mob, dt)` é a forma baseada em tempo, em que `dt` são os segundos desde o quadro anterior |
| `index` | `int` ou `None` | `None` | posição de inserção; `None` anexa ao final (isso decide a ordem de execução) |
| `call_updater` | `bool` | `False` | com `True` ele executa uma vez imediatamente após ser anexado (`dt=0`) |

> **Retorna**: self. **Um objeto com updater precisa ser `self.add(...)`ado na cena para ser acionado** (`ValueTracker` não é diferente, veja [ValueTracker](10-ValueTracker-números-animáveis.md)). Os updaters continuam em execução durante as animações.

#### Exemplo: baseado em tempo vs. não baseado em tempo

Um quadrado giratório carrega um updater baseado em tempo (`f(mob, dt)`); um rótulo carrega dois não baseados em tempo — um escreve o comprimento fixo do lado `1.00` a cada quadro (ele não lê a largura da caixa delimitadora que muda com a rotação, então o número fica estável em vez de oscilar), e o outro usa `index=0, call_updater=True` para encaixar-se imediatamente sob o quadrado e segui-lo até o fim.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   #quadrado azul
        self.add(sq)   #adiciona à cena (um objeto com updater precisa estar na cena para ser acionado)
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #baseado em tempo f(mob, dt): gira 90° por segundo
        sq.add_updater(spin)   #anexa o updater
        lbl = DecimalNumber(1.0, num_decimal_places=2, color=YELLOW).scale(0.7).shift(LEFT * 3.5 + DOWN * 1.6)   #rótulo de leitura
        val = lambda d: d.set_value(round(float(sq.side_length), 2))   #non-time-based f(mob): read the square's bounding-box width every frame
        pos = lambda d: d.next_to(sq, DOWN, buff=0.3)   #não baseado em tempo: o rótulo segue o quadrado
        lbl.add_updater(val)   #anexado ao final da lista por padrão
        lbl.add_updater(pos, index=0, call_updater=True)   #insere no início e executa uma vez imediatamente ao anexar
        self.add(lbl)   #adiciona o rótulo à cena
        win.play(Wait(1.7))   #mantém por 1.7 segundo: o quadrado continua girando e o número continua atualizando
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=1.0)   #os updaters continuam acionando durante a animação
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: o quadrado azul carrega um updater **baseado em tempo** — `f(mob, dt)` girando `dt × 90°` por quadro (exatamente 90° em um segundo) — e gira a uma taxa visivelmente constante durante o `Wait` de 1.7 segundo.

Enquanto o quadrado gira, a largura de sua caixa delimitadora continuaria mudando, mas o updater do rótulo numérico amarelo escreve o `sq.side_length` fixo (`1.00`) a cada quadro, então o número fica no lugar e não oscila mais; o outro updater não baseado em tempo mantém o rótulo preso abaixo do quadrado. `index=0` insere o updater de posição no início da lista de execução, e `call_updater=True` o coloca no lugar no instante em que é anexado.

Durante a animação final `animate.shift`, a rotação continua, o rótulo se desloca com o quadrado e o número permanece um `1.00` estável.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-add_updater.mp4" controls width="560"></video>

> Nota: **não armazene valores em cache nos parâmetros** de um updater não baseado em tempo — escrever `d.next_to(sq, UP, buff=0.3)` de modo que a posição de `sq` seja lida novamente a cada vez é o que mantém o acompanhamento; o mesmo vale para o açúcar sintático `always.next_to`.
>
> Esquecer o `self.add` no objeto é o motivo mais comum de "o updater não faz nada".

### remove_updater / clear_updaters

```python
def remove_updater(update_function: _Updater) -> Self
def clear_updaters(recursive: bool = True) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `update_function` | callable | — | o que é passado deve ser **o mesmo objeto de função** (mantenha-o em uma variável) |
| `recursive` | `bool` | `True` | apenas `clear_updaters`: se deve limpar também os submobjects |

> **Retorna**: self. `remove_updater` remove **um** por referência; `clear_updaters` esvazia todos (se a mesma função foi anexada várias vezes, todas são removidas).

#### Exemplo: anexar, remover, reanexar, limpar

Um `spin` nomeado é anexado e gira; `remove_updater(spin)` o retira pelo mesmo objeto de função; uma função anônima é trocada para fazê-lo cair e, por fim, `clear_updaters()` apaga tudo de uma só vez — cada etapa verificada imprimindo a contagem.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveClearDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #quadrado verde
        spin = lambda m, dt: m.rotate(dt * 120 * DEGREES)   #mantenha nomeado: a remoção precisa do mesmo objeto de função
        sq.add_updater(spin)   #anexa
        self.add(sq)   #adiciona à cena
        print("updaters after attach =", len(sq.get_updaters()))   #1
        win.play(Wait(1.2))   #ele começa a girar
        sq.remove_updater(spin)   #remove pelo mesmo objeto de função
        print("updaters after remove =", len(sq.get_updaters()))   #0
        sq.add_updater(lambda m, dt: m.shift(DOWN * dt))   #anexa outra função anônima: cai 1 por segundo
        win.play(Wait(1.0))   #ele cai
        sq.clear_updaters()   #limpa todos os updaters (recursivo)
        print("updaters after clear =", len(sq.get_updaters()))   #0
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: o quadrado verde primeiro anexa o `spin` nomeado e gira por 1.2 s (console `updaters after attach = 1`); `remove_updater(spin)` passa **o mesmo objeto de função** para retirá-lo e o quadrado para na hora (`0`); em seguida, uma função anônima é anexada para fazê-lo cair de forma constante por 1.0 s; por fim, `clear_updaters()` esvazia tudo e a queda também para (`0`).

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-remove_clear.mp4" controls width="560"></video>

> Nota: `remove_updater` precisa da mesma função por **igualdade de referência** — um `lambda m, dt: ...` anônimo não pode ser apontado novamente, então guarde-o em uma variável se quiser removê-lo.
>
> `clear_updaters(recursive=True)` limpa os submobjects recursivamente; passe `recursive=False` para limpar apenas os próprios.

### suspend_updating / resume_updating / update

```python
def suspend_updating(recursive: bool = True) -> Self
def resume_updating(recursive: bool = True) -> Self
def update(dt: float = 0, recursive: bool = True) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `recursive` | `bool` | `True` | se deve agir recursivamente sobre os submobjects |
| `dt` | `float` | `0` | apenas `update`: os segundos passados aos updaters baseados em tempo |

> **Retorna**: self. `suspend_updating` pausa a execução mas **a função permanece na lista**; `resume_updating` executa uma vez imediatamente com `dt=0` ao retomar; `update(dt)` o dispara uma vez manualmente — normalmente o loop de renderização o chama, e você só precisa dele fora de uma `Scene` (scripts interativos, testes unitários); enquanto suspenso, `update` o ignora completamente.

#### Exemplo: girar → parar → girar de novo → disparar manualmente

Um quadrado giratório gira por 1.0 s e depois pausa (parado por 1.0 s), gira novamente por 0.8 s após retomar e, por fim, é disparado uma vez manualmente com `update(dt=0)`.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SuspendDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=RED, side_length=1.0, fill_opacity=0.6).shift(UP * 1.5)   #quadrado vermelho
        sq.add_updater(lambda m, dt: m.rotate(dt * 120 * DEGREES))   #gira 120° por segundo
        self.add(sq)   #adiciona à cena
        win.play(Wait(1.0))   #ele começa a girar
        sq.suspend_updating(recursive=True)   #pausa: a função continua na lista, apenas não executa
        win.play(Wait(1.0))   #ele para de girar
        sq.resume_updating(recursive=True)   #retoma: executa uma vez imediatamente com dt=0
        win.play(Wait(0.8))   #ele gira de novo
        sq.update(dt=0, recursive=True)   #dispara uma vez manualmente (necessário apenas fora do loop de renderização)
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: depois que o quadrado vermelho anexa seu updater de rotação, ele passa por quatro etapas.

- Durante o primeiro `Wait` ele gira a uma taxa constante.
- Durante o segundo `Wait`, após `suspend_updating(recursive=True)`, ele para completamente (o updater continua anexado à lista, apenas não executa).
- `resume_updating` o retoma e ele gira novamente na terceira etapa.
- Por fim, `sq.update(dt=0, recursive=True)` o dispara uma vez manualmente (`dt=0`, então não há efeito visível — essa API serve para uso fora do loop de renderização, e o que o vídeo mostra é que ela não quebra o ritmo normal).

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-suspend.mp4" controls width="560"></video>

> Nota:
>
> - O uso típico é `suspend_updating` **durante uma animação** para que o updater não interfira na interpolação, e depois `resume_updating` quando ela termina.
> - Ao retomar, ele executa os updaters não baseados em tempo uma vez com `dt=0`, de modo que rótulos de acompanhamento se encaixam de volta no lugar imediatamente.
> - `update` raramente é necessário — o RTM aciona cada quadro automaticamente.

### always (propriedade)

```python
def always.method(*args, **kwargs) -> _UpdaterBuilder
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `*args`, `**kwargs` | `Any` | — | parâmetros passados diretamente para o método alvo |

> **Retorna**: um `_UpdaterBuilder` (efetivo assim que é anexado). `t.always.next_to(sq, UP)` é equivalente a `t.add_updater(lambda m: m.next_to(sq, UP), call_updater=True)`; cada método na cadeia é seu **próprio** updater **independente**. Não escreva métodos somente leitura como `mob.always.get_value(...)` — os parâmetros são avaliados uma vez no momento da anexação, então use `add_updater` para valores que precisam ser recalculados a cada quadro.

#### Exemplo: um rótulo que acompanha

Uma linha, `tag.always.next_to(sq, UP, buff=0.3)`, configura o acompanhamento — conforme o quadrado se move, o rótulo permanece colado acima dele o tempo todo.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.0)   #quadrado azul
        self.add(sq)   #adiciona à cena
        tag = Text("tag", font_size=28, color=YELLOW)   #o rótulo que acompanha
        tag.always.next_to(sq, UP, buff=0.3)   #açúcar sintático: equivalente a add_updater(..., call_updater=True)
        self.add(tag)   #adiciona à cena
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   #o rótulo acompanha o tempo todo
        win.play(Wait(1.6))   #espera 1.6s
        win.close()   #fecha a janela RTM
```

O que este código faz: uma linha, `tag.always.next_to(sq, UP, buff=0.3)`, anexa "o rótulo sempre 0.3 diretamente acima do quadrado" como um updater (ele executa uma vez no momento da anexação, então já está no lugar certo desde o início); durante os 1.5 s em que o quadrado se move para a direita, o `tag` amarelo permanece grudado nele o caminho todo. Isso é açúcar sintático para `add_updater(lambda m: m.next_to(...), call_updater=True)`.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-always.mp4" controls width="560"></video>

> Nota: os parâmetros de `.always.method(...)` são **avaliados uma vez no momento da anexação** — escrever `t.always.next_to(sq, UP)` funciona (`sq` é uma referência, então sua posição é lida novamente a cada execução), mas não espere que ele recalcule as expressões dos parâmetros a cada quadro; para parâmetros dinâmicos por quadro, use `add_updater(lambda m: m.next_to(target(), UP))` honestamente.
>
> É uma coisa diferente da função `always` no nível do módulo (veja [Utilitários de Updater](08b-Utilitários-de-updater-nível-de-módulo.md)).

### get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters

```python
def get_updaters() -> list[_Updater]
def get_time_based_updaters() -> list[_TimeBasedUpdater]
def has_time_based_updater() -> bool
def match_updaters(mobject: Mobject) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | apenas `match_updaters`: copia sua lista de updaters (somente a do próprio objeto) |

> **Retorna**: os três primeiros retornam listas / um `bool` (uma dádiva para depuração); `match_updaters` retorna self.

#### Exemplo: consultar e copiar

Depois que o quadrado anexa uma rotação, três resultados de consulta são impressos; depois que `match_updaters(square)` do ponto vermelho os copia, ele também gira.

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class QueryMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a janela manim chamada "self" à janela RTM chamada "win"
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #quadrado verde
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #mantenha nomeado
        sq.add_updater(spin)   #anexa
        self.add(sq)   #adiciona à cena
        print("get_updaters =", len(sq.get_updaters()))   #1
        print("get_time_based_updaters =", len(sq.get_time_based_updaters()))   #1
        print("has_time_based_updater =", sq.has_time_based_updater())   #True
        d2 = Dot(color=RED, radius=0.1).shift(RIGHT * 3.0)   #ponto vermelho
        d2.match_updaters(sq)   #copia a lista de updaters de sq (somente os do próprio sq)
        self.add(d2)   #adiciona à cena
        print("d2 updaters =", len(d2.get_updaters()))   #1
        win.play(Wait(1.6))   #ambos estão girando
        win.close()   #fecha a janela RTM
```

O que este código faz: depois que o quadrado verde anexa o `spin` baseado em tempo, as três consultas passam — `get_updaters` tem comprimento 1, `get_time_based_updaters` tem comprimento 1 e `has_time_based_updater` é `True`.

Um único `match_updaters(sq)` no ponto vermelho à direita copia a lista de updaters do quadrado (`d2 updaters = 1`), então ele também gira de forma constante — os dois objetos compartilham o mesmo objeto de função e ambos giram corretamente.

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-query_match.mp4" controls width="560"></video>

> Nota: `match_updaters` copia apenas a lista **própria** do outro (não recorre aos submobjects); o que é copiado é uma referência de função — quando a mesma função executa em dois objetos, cada um recebe seu próprio `mob`, sem interferência cruzada.
>
> Para depurar "o updater está realmente anexado", as impressões desses três irmãos são tudo de que você precisa.

---

Veja também: [Utilitários de Updater](08b-Utilitários-de-updater-nível-de-módulo.md) | [ValueTracker](10-ValueTracker-números-animáveis.md)
