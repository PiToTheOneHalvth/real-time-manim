# ValueTracker: números animáveis

`ValueTracker` é um **invisível** "contêiner de números" que codifica um valor em coordenadas de vértices, de modo que pode ser animado com `.animate` e lido por um updater.

Ele é o centro que conecta parâmetros variáveis às animações.

## Parâmetros

### Construtor de ValueTracker

```python
def ValueTracker(value: float = 0, **kwargs: Any) -> None
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `value` | `float` | `0` | valor inicial |
| `**kwargs` | `Any` | — | repassado para `Mobject.__init__` |

> **Retorna**: uma nova instância de `ValueTracker`.
>
> **Notas de uso**: para dirigi-lo com um updater você **deve `self.add(tracker)`** (caso contrário a cena não o avançará); para alterar o valor durante a reprodução use `win.play(tracker.animate.set_value(...))`; você também pode alterá-lo instantaneamente com `tracker += 1.5` (sem animação). Ele não exibe nada por si só — para desenhar o número use `DecimalNumber` + um updater ou `always_redraw`.

### get_value / set_value / increment_value

```python
def get_value() -> float
def set_value(value: float) -> Self
def increment_value(d_value: float) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `value` | `float` | — | valor alvo (apenas `set_value`) |
| `d_value` | `float` | — | incremento, pode ser negativo (apenas `increment_value`) |

> **Retorna**: `get_value` retorna um `float`; os outros dois retornam o próprio objeto e podem ser encadeados. Leia / defina / some ao valor atual.

#### Exemplo: definir valores, aritmética e a armadilha do `+=`

Uma leitura no topo mostra o valor do tracker em tempo real: anime 0→5, anime -2, `+= 2` para alterar instantaneamente; em seguida, vários resultados aritméticos são impressos (todos eles **novos objetos**).

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        tracker = ValueTracker(0.0)   # initial value 0
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # read the value every frame and display it
        self.add(lbl, tracker)   # tracker must be added to the scene to be driven
        win.play(tracker.animate.set_value(5.0), run_time=1.5)   # animated value change: 0 → 5
        win.play(tracker.animate.increment_value(-2.0), run_time=1.2)   # animated increment: -2
        tracker += 2.0   # change the value in place instantly (the += in-place version)
        print("after += :", tracker.get_value())   #5.0
        print("(tracker * 3).get_value() =", (tracker * 3).get_value())   #* → a new object, the original is unchanged
        print("- / / / // / % / ** =", (tracker - 1).get_value(), (tracker / 2).get_value(), (tracker // 2).get_value(), (tracker % 2).get_value(), (tracker ** 2).get_value())   #each arithmetic operator → a new ValueTracker
        print("bool(tracker) =", bool(tracker))   #bool is equivalent to bool(get_value())
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

O que este código faz: o rótulo de leitura chama `get_value()` a cada quadro para mostrar o valor atual, então as duas animações (0→5, depois -2) aparecem como um número que rola; em seguida, `tracker += 2.0` altera o valor **no lugar** instantaneamente — o número salta de 3.0 para 5.0 dentro de um quadro. As impressões no console verificam a aritmética: `tracker * 3`, `tracker - 1`, `/ // % **` retornam todos um **novo** `ValueTracker` (o original ainda mantém 5.0), e `bool(tracker)` é equivalente a `bool(get_value())`.

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-basic.mp4" controls width="560"></video>

> Nota: `tracker += 1.5` e `tracker = tracker + 1.5` significam coisas completamente diferentes: o primeiro modifica o objeto original **no lugar** (o updater associado ainda faz referência a ele), o segundo troca por um novo objeto — referências antigas continuam lendo o valor antigo, o que é o acidente mais comum de "o número não se move".
>
> O idioma mais comum é `tracker += dt` dentro de um updater baseado em tempo.

### interpolate

```python
def interpolate(mobject1: Mobject, mobject2: Mobject, alpha: float,
                path_func: PathFuncType = straight_path()) -> Self
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject1` / `mobject2` | `Mobject` | — | estado inicial / final (geralmente `ValueTracker`s temporários) |
| `alpha` | `float` | — | 0 = início, 1 = fim |
| `path_func` | callable | `straight_path()` | caminho de interpolação |

> **Retorna**: o próprio objeto. Ele sobrescreve `Mobject.interpolate` e interpola apenas o **array de pontos** (`ValueTracker` não tem noção de cor).

#### Exemplo: assumindo o estado interpolado instantaneamente

Após animar para 4, `interpolate(ValueTracker(0), ValueTracker(2), 0.5)` define instantaneamente o valor como 1.0 (o ponto médio entre 0 e 2) — a leitura salta em um único quadro.

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        tracker = ValueTracker(0.0)   # number tracker
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # read the value every frame and display it
        self.add(lbl, tracker)   # add to the scene
        win.play(tracker.animate.set_value(4.0), run_time=1.2)   # animate to 4.0 first
        tracker.interpolate(ValueTracker(0.0), ValueTracker(2.0), 0.5, path_func=straight_path())   # take the interpolation of 0 and 2 at 0.5 directly (instant)
        print("after interpolate =", tracker.get_value())   #1.0
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

O que este código faz: a leitura primeiro rola de 0 a 4.0 junto com a animação.

Em seguida, `interpolate` usa dois `ValueTracker`s temporários (0 e 2) para calcular o ponto médio em `alpha=0.5` e define **instantaneamente** o valor deste objeto como 1.0 — o número salta de 4.0 para 1.0 dentro de um quadro.

É exatamente o que `Transform` faz internamente ao transformar dois `ValueTracker`s; chamá-lo manualmente atende ao caso de "apenas definir um valor intermediário diretamente".

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-interpolate.mp4" controls width="560"></video>

> Nota: `interpolate` é uma função instantânea; para uma transição contínua, entregue o `animate` ao `Transform`.
>
> Os dois objetos temporários `ValueTracker(0)` / `ValueTracker(2)` são descartados após a criação; apenas seus arrays de pontos são usados.

### ComplexValueTracker

```python
def ComplexValueTracker(value: float = 0, **kwargs: Any) -> None
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `value` | `complex` / `float` | `0` | valor complexo inicial |

> **Retorna**: um novo `ComplexValueTracker`. Ele rastreia um parâmetro **complexo**, armazenando o valor internamente como `[real, imaginary, 0]`, de modo que `dot.move_to(ct.points)` pode usá-lo como uma posição geométrica. Ele sobrescreve `get_value -> complex` e `set_value(value) -> Self`.
>
> Os operadores aritméticos herdados são **verificados como inutilizáveis** na 0.21 (`tracker * 1j` / `tracker + 1` ambos levantam `TypeError: float argument must be a string or a real number, not 'complex'`), comportamento consistente com o upstream em ambos os motores.

#### Exemplo: um número complexo como coordenada

Partindo de `ComplexValueTracker(-2 + 1j)`, um ponto azul segue `ct.points` diretamente com um updater; `animate.set_value(3 + 2j)` move o ponto suavemente de (-2, 1) para (3, 2).

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        ct = ComplexValueTracker(-2 + 1j)   # complex tracker: the value is stored internally as [real, imaginary, 0]
        cdot = Dot(color=BLUE, radius=0.12)   # blue dot
        cdot.add_updater(lambda x: x.move_to(ct.points))   # the dot follows the internal coordinate directly
        lab = Text("z = -2.0 +1.0i", font_size=44, color=YELLOW).move_to(UP * 2.6)   #complex readout
        lab.add_updater(lambda m: m.become(
            Text("z = %.1f %+.1fi" % (ct.get_value().real, ct.get_value().imag),
                 font_size=44, color=YELLOW).move_to(UP * 2.6)))   #write real/imaginary part every frame
        self.add(cdot, ct, lab)   #add to the scene
        win.play(ct.animate.set_value(3 + 2j), run_time=1.7)   #animate the value: dot walks (-2, 1) -> (3, 2)
        cdot.clear_updaters()   # stop following
        print("ct.get_value() =", ct.get_value())   #3+2j
        #cannot be demonstrated: arithmetic like ct * 1j / ct + 1
        #    TypeError: float() argument must be a string or a real number, not 'complex'
        win.play(Wait(1.6))   # pause 1.6s
        win.close()   # close the RTM window
```

O que este código faz: `ComplexValueTracker(-2 + 1j)` armazena seu valor em coordenadas de pontos como `[real, imaginary, 0]`, e o updater do ponto azul chama `move_to(ct.points)` diretamente — o número complexo é literalmente a coordenada de tela.

`ct.animate.set_value(3 + 2j)` arrasta a parte real de -2 para 3 e a parte imaginária de 1 para 2 ao longo de 1.7 segundos, e o ponto azul voa suavemente para cima e para a direita ao longo de uma linha reta; uma vez concluída a mudança de valor, o acompanhamento é interrompido e `ct.get_value()` (`3+2j`) é impresso.

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-complex.mp4" controls width="560"></video>

> Não demonstrável: a aritmética de `ComplexValueTracker` `ct * 1j` / `ct + 1` / `ct * 2` — **comportamento upstream**: `TypeError: float argument must be a string or a real number, not 'complex'` (um escalar complexo armazenado em coordenadas de pontos reais é lido de volta como um float).
>
> `set_value` / `get_value` / `.animate` funcionam bem e todos os outros parâmetros nesta página foram renderizados; se você precisar de aritmética complexa, pegue `get_value`, faça a matemática você mesmo e passe de volta para `set_value`.

---

Veja também: [Updaters](08-Updaters-métodos-em-Mobject.md) | [Updater Utilities](08b-Utilitários-de-updater-nível-de-módulo.md)
