# Ciclo de vida das animações e parâmetros comuns do construtor

Toda classe de animação (`Create`/`FadeIn`/…) herda o ciclo de vida de quatro fases de `Animation` e compartilha um conjunto de parâmetros comuns do construtor; o `win.play(...)` do RTM aceita esses argumentos nomeados. Entenda esses dois pontos e muitos "porquês" se respondem sozinhos.

## Parâmetros

### `Animation` (classe base de animação: ciclo de vida + parâmetros comuns do construtor)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,
          reverse_rate_function=False, name=None, remover=False,
          suspend_mobject_updating=True, introducer=False, use_override=True)
```

Todo objeto de animação passa por quatro fases em um único `win.play(...)`; **você não precisa sobrescrevê-las**, mas entendê-las explica muitos "porquês":

| Fase | Quando | O que faz |
| --- | --- | --- |
| `begin()` | inicialização única antes da reprodução | salva `starting_mobject = mobject.copy()`, constrói o alvo e suspende o updater se necessário (quando `suspend_mobject_updating=True`) |
| `interpolate(alpha)` | chamado uma vez por quadro, `alpha` 0 → 1 | a interpolação real; `rate_func` e `lag_ratio` entram em ação aqui (`get_sub_alpha()` calcula o progresso de cada submobject) |
| `finish()` | quando a reprodução termina | força `interpolate(1)` e restaura o updater |
| `_setup_scene()` / `clean_up_from_scene(scene)` | antes do início / após o fim | adiciona o mobject do **introducer** à cena antes de iniciar; remove o mobject do **remover** da cena após o término |

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject \| None` | `None` | o objeto animado; **o que pode ser passado**: qualquer `Mobject`. Com `None`, um `Mobject` vazio é usado (normalmente passa-se um para qualquer coisa que não seja `Wait`/`Add`) |
| `run_time` | `float` | `1.0` | duração total da animação (segundos). **O que pode ser passado**: qualquer número positivo. **As classes próprias do RTM não validam no momento da construção** (o valor é armazenado diretamente; negativo/0 não gera erro); a **versão ManimCE** lança `ValueError("The run_time of Animation cannot be negative...")` no momento da construção (`0` não gera erro). O fallback do RTM fica em `win.play`: lança `ValueError` para **um play inteiro cujo `run_time` total <= 0** (`window/play.py:_validate_play_run_time`, correspondendo ao `Scene.validate_run_time` do CE), e um valor positivo menor que um quadro é elevado a um quadro com um aviso |
| `lag_ratio` | `float` | `0.0` | proporção de atraso entre submobjects: o progresso do submobject `i` = `rate_func` aplicada a `alpha*full_length - i*lag_ratio`, em que `full_length = (n-1)*lag_ratio + 1`; não altera a duração total, apenas a redistribui entre os `n` submobjects |
| `rate_func` | `Callable` | `smooth` | função de taxa, que decide o mapeamento "progresso ↔ tempo". **O que pode ser passado**: `linear`, `smooth`, `there_and_back`, `rush_into`, `rush_from`, `double_smooth`, `exponential_decay`, … (veja [Funções de taxa](../../08-Utilitários/02-Rate-functions.md)) |
| `reverse_rate_function` | `bool` | `False` | `True` inverte a função de taxa (uma sensação de "rebobinar"). **Não recomendado** como `remover`/`introducer`: não altera essas duas flags |
| `name` | `str \| None` | `None` | o nome exibido no log de renderização, com padrão `<class name>(<Mobject name>)`. **Não recomendado alterar**: afeta apenas o log, a imagem não muda |
| `remover` | `bool` | `False` | `True` remove o mobject da cena quando a reprodução termina |
| `introducer` | `bool` | `False` | `True` adiciona o mobject à cena antes da reprodução |
| `suspend_mobject_updating` | `bool` | `True` | suspende o updater do próprio mobject durante a animação (para que o updater não sobrescreva a interpolação). **Não recomendado alterar**: com um mobject que não tem updater, ambos os valores produzem uma imagem idêntica |
| `use_override` | `bool` | `True` | se deve usar a versão sobrescrita caso o tipo do mobject tenha sobrescrito esta classe de animação com `override_animation`. O mecanismo de sobrescrita está conectado (`Animation.__new__` consulta o registro de sobrescritas, `animation_override_for` oferece fallback por mesmo nome entre namespaces, e `False` mantém a classe de animação original). **Não recomendado alterar**: você não precisará disso no dia a dia |

> **Retorna**: uma instância de `Animation`; passe-a diretamente para `win.play(...)`.

### `Animation.set_default`

```python
@classmethod
def set_default(cls, **kwargs) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | os padrões a substituir em massa (por exemplo, `run_time=2, rate_func=linear`); **o que pode ser passado**: qualquer parâmetro do construtor da tabela acima. Aplica-se globalmente e **não é recomendado** alterá-lo em código de biblioteca; chamá-lo sem argumentos `set_default()` restaura os padrões originais |

> **Retorna**: nada (modifica os padrões do construtor daquela classe de animação no lugar).

### `set_rate_func` (método encadeável)

```python
def set_rate_func(self, rate_func: Callable[[float], float]) -> "Animation":
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | — | a nova função de taxa (por exemplo, `linear`). Retorna `self`, então o encadeamento continua |

> **Retorna**: `self` (altera `rate_func` no lugar e retorna a si mesmo). Métodos encadeáveis como `set_run_time` / `get_run_time` / `get_rate_func` / `set_name` / `is_introducer` / `is_remover` / `copy` estão todos implementados no próprio `Animation` do RTM (teste `tests/test_gap_wait_timeline.py`).

#### Exemplo: parâmetros comuns do construtor de Animation, um a um

Ele passa os parâmetros do construtor explicitamente, um a um: `run_time` / `lag_ratio` / `rate_func` / `reverse_rate_function` / `introducer` / `remover`, além dos padrões em massa de `set_default` e do método encadeável `set_rate_func`.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Rotate,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_Lifecycle_and_Common_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parâmetros w / h / hidden
        win.scene = self                          # parâmetro win.scene

        title = Text("01-Animation lifecycle and common parameters", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # —— assinatura na tela: os parâmetros do construtor que todas as animações compartilham ——
        s1 = Text("Animation(mobject, lag_ratio=0.0, run_time=1.7, rate_func=smooth,", font_size=28, color=GREY_B)
        s2 = Text("           reverse_rate_function=False, name=None, remover=False,", font_size=28, color=GREY_B)
        s3 = Text("           introducer=False, use_override=True)", font_size=28, color=GREY_B)
        sig = VGroup(s1, s2, s3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.0)
        win.play(FadeIn(sig, shift=DOWN), run_time=1.0)

        # —— Etapa 1: run_time + rate_func ——
        l1 = Text("Create(sq, run_time=2.3, rate_func=linear)", font_size=30, color=GREY_B)
        l1.next_to(sig, DOWN, buff=0.35)
        sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.4 + DOWN * 2.4)
        ci = Circle(radius=0.62, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.4)
        tri = Triangle(color=ORANGE).scale(0.75).set_fill(ORANGE, 0.5).shift(RIGHT * 3.4 + DOWN * 2.4)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.9)
        win.play(Create(sq, run_time=2.3, rate_func=linear))    # parâmetros run_time / rate_func

        # —— Etapa 2: lag_ratio: Write escalonado por glifo ——
        win.play(FadeOut(l1), run_time=0.8)
        l2 = Text("Write(txt, lag_ratio=0.5, run_time=2.5)", font_size=30, color=GREY_B)
        l2.next_to(sig, DOWN, buff=0.35)
        txt = Text("lag_ratio", font_size=40, color=YELLOW).shift(DOWN * 2.4)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.9)
        win.play(Write(txt, lag_ratio=0.5, run_time=2.5))       # parâmetro lag_ratio (glifos escritos um a um)
        win.play(FadeOut(VGroup(l2, txt)), run_time=0.8)

        # —— Etapa 3: introducer / remover: os dois hooks de ciclo de vida para entrar/sair da cena ——
        l3 = Text("FadeIn(sq2, introducer=True) / FadeOut(sq2, remover=True)",
                  font_size=30, color=GREY_B).next_to(sig, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.5).shift(DOWN * 2.4)
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)
        win.play(FadeIn(sq2, introducer=True, shift=UP, run_time=1.6))   # parâmetro introducer
        win.play(Wait(0.8))
        win.play(FadeOut(sq2, remover=True, run_time=1.6))               # parâmetro remover

        # —— Etapa 4: reverse_rate_function: rebobinar ——
        win.play(FadeOut(l3), run_time=0.8)
        l4 = Text("Rotate(tri, PI/2, reverse_rate_function=True)", font_size=30, color=GREY_B)
        l4.next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)
        win.play(Rotate(tri, PI / 2, reverse_rate_function=True,
                        run_time=2.0, rate_func=linear))        # parâmetro reverse_rate_function (rebobina de PI/2 de volta para 0)
        win.play(FadeOut(l4), run_time=0.8)

        # —— Etapa 5: padrões em massa de set_default + método encadeável set_rate_func ——
        l5 = Text("Rotate.set_default(run_time=2.0, rate_func=linear)", font_size=30, color=GREY_B)
        l6 = Text("  ->  win.play(Rotate(ci, PI/2))   # 2.0s linear from the defaults", font_size=28, color=GREY_B)
        l7 = Text("rot.set_rate_func(linear)  # chained method on RTM's Animation", font_size=28, color=GREY_B)
        sig5 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.9)
        Rotate.set_default(run_time=2.0, rate_func=linear)      # Animation.set_default(**kwargs)
        win.play(Rotate(ci, PI / 2))                            # parâmetros run_time=1.2 / rate_func=linear (dos padrões)
        Rotate.set_default()                                    # chamado sem argumentos para restaurar os padrões
        rot = Rotate(ci, -PI / 2, run_time=1.5)
        rot.set_rate_func(linear)                               # método set_rate_func
        win.play(rot)

        win.play(FadeOut(VGroup(title, sig, sq, ci, tri, sig5)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Lifecycle_and_Common_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Lifecycle-and-Common-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

O que este código faz: ele abre escrevendo o título e toda a assinatura `Animation(...)`, depois demonstra em cinco etapas —

- ① `Create(sq, run_time=1.4, rate_func=linear)` — uma duração não padrão mais velocidade constante;
- ② `Write(txt, lag_ratio=0.5, run_time=1.6)` — escalonado por glifo, escrito caractere por caractere;
- ③ `FadeIn(sq2, introducer=True)` / `FadeOut(sq2, remover=True)` — percorre os dois hooks para entrar e sair da cena;
- ④ `Rotate(tri, PI/2, reverse_rate_function=True)` — gira de volta a partir do ponto final;
- ⑤ `Rotate.set_default(run_time=1.2, rate_func=linear)` faz o `Rotate(ci, PI/2)` posterior rodar linearmente por 1,2 segundos sem quaisquer argumentos; no final, `set_default()` restaura os padrões e `set_rate_func(linear)` altera a função de taxa manualmente para comparação.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/01-Lifecycle-and-Common-Parameters.mp4" controls width="560"></video>

> Nota:
>
> - `FadeOut` fixa `remover=True` internamente (passar ou não passar não faz diferença).
> - O `introducer` de `FadeIn` **não é fixo** no RTM: o padrão é `False`, e um `introducer=True` explícito é aceito. Para demonstrar "introducer/remover em qualquer animação", passá-lo para `Create` / uma animação personalizada é mais confiável.
> - `set_default` é um interruptor global de nível de classe; lembre-se de restaurá-lo após o uso.

Não demonstrado:

- `name` — afeta apenas repr/o log de renderização, a imagem não muda;
- `suspend_mobject_updating` — sem vídeo: com um mobject que não tem updater, True/False produzem uma imagem idêntica;
- `use_override` — o mecanismo de sobrescrita está conectado (registro `override_animation` + fallback por mesmo nome entre namespaces de `animation_override_for`, `use_override=False` mantém a classe original), ainda não demonstrado: precisa de uma subclasse personalizada de Mobject, e não há diferença visível de parâmetro;
- `set_run_time` / `set_name` / `get_run_time` / `get_rate_func` / `is_introducer` / `is_remover` / `copy` — implementados (teste `tests/test_gap_wait_timeline.py`), ainda não demonstrados: puro acesso a atributos, sem diferença na imagem.

---

Veja também: [parâmetros de play e wait](02-Parâmetros-de-Scene.play-wait-pause-wait_until.md) · [sintaxe .animate](03-Sintaxe-do-.animate-e-generate_target-MoveToTarget.md) · [A família Fade](../Desvanecimentos/01-A-família-Fade-FadeIn-FadeOut.md)
