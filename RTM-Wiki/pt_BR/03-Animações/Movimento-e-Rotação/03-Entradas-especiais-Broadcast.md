# Entradas especiais: Broadcast

A seção "7.4 Special entrances" do manual cobre aqui apenas uma classe, `Broadcast`: ela emite cópias que se espalham anel por anel a partir de um ponto focal, produzindo um efeito de ondulação de radar/sonar.

Verificado como renderizável — `Broadcast` não está na própria lista de exportação de animações do RTM; os exemplos usam o `Broadcast` do próprio manim renderizado pela timeline do RTM, com o patch `_spec.Broadcast` do RTM fazendo funcionar. Os dois conjuntos de parâmetros têm cada um o seu próprio clipe.

## Parâmetros

### Broadcast

```python
Broadcast(mobject, focal_point=ORIGIN, n_mobs=5, initial_opacity=1, final_opacity=0,
          initial_width=0.0, remover=True, lag_ratio=0.2, run_time=3, **kwargs)
```

Herda de `Broadcast(LaggedStart) ← AnimationGroup`, de `animation/specialized.py`. A partir de `focal_point` ele **emite `n_mobs` cópias da forma espalhando-se anel por anel**: cada cópia faz `Restore` de `initial_width` até o seu tamanho original enquanto sua opacidade vai de `initial_opacity` a `final_opacity`.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | a forma sendo transmitida (internamente copiada `n_mobs` vezes, o original não é afetado). **aceita** qualquer objeto vetorial como `Circle`, `Dot` |
| `focal_point` | `Sequence[float]` | `ORIGIN` | o centro de emissão. **aceita** um ponto de coordenada — tanto valores por palavra-chave quanto posicionais têm efeito estrito (corrigido em 2026-10-16: um `focal_point=ORIGIN` explícito dá a semântica do manual, e a forma posicional `Broadcast(mob, ORIGIN, 3)` não levanta mais `TypeError`). Quando não é passado, o patch do RTM ainda usa o centro do mobject (uma diferença pré-existente; o padrão é deixado como está para que as renderizações existentes permaneçam inalteradas; ambos os exemplos o passam explicitamente) |
| `n_mobs` | `int` | `5` | número de cópias |
| `initial_opacity` | `float` | `1` | opacidade inicial (0–1) |
| `final_opacity` | `float` | `0` | opacidade final (0–1) |
| `initial_width` | `float` | `0.0` | largura inicial (`0` começa de um ponto, `0.2` começa de um pequeno círculo) |
| `remover` | `bool` | `True` | remover as cópias ao terminar |
| `lag_ratio` | `float` | `0.2` | proporção de escalonamento entre anéis (quanto maior, mais "um após o outro") |
| `run_time` | `float` | `3` | duração total |
| `**kwargs` | `Any` | — | repassados para `LaggedStart`/`AnimationGroup` (por exemplo `rate_func`) |

> **Retorna**: `Animation` (entregue-a a `play` para reproduzi-la). Ela depende de `LaggedStart` — o RTM também a renderiza com a classe do próprio manim (veja as medições em [Composição](../Composição/01-AnimationGroup-e-razões-de-defasagem-LaggedStart-LaggedStartMap.md)).

#### Exemplo: uma onda de radar de 6 anéis espalhando-se do ponto focal até a transparência

Um anel verde-azulado é copiado 6 vezes; as cópias crescem de forma escalonada a partir de um pequeno círculo e desaparecem, dando anel após anel de onda espalhando-se para fora.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("03-Broadcast", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l1 = Text("Broadcast(ring, focal_point=ORIGIN, n_mobs=6,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.3, run_time=3.7)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        focal = Dot(point=DOWN * 1.4, radius=0.07, color=TEAL_A)   # centro de emissão
        ring = Circle(radius=2.0, color=TEAL_A).move_to(focal)   # o anel sendo transmitido
        win.play(FadeIn(sig, shift=DOWN), FadeIn(focal), run_time=0.9)   # aparece o rótulo e o ponto focal
        win.play(Broadcast(ring, focal_point=focal.get_center(), n_mobs=6,   # parâmetro "focal_point / n_mobs"
                           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,   # parâmetro "opacidade / initial_width"
                           lag_ratio=0.3, run_time=3.7))   # parâmetro "lag_ratio / run_time"
        win.play(Wait(1.6))   # segura para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: coloca um anel grande sobre um ponto focal verde-azulado na parte inferior do quadro, e `Broadcast` o copia 6 vezes; cada cópia cresce do pequeno círculo de `initial_width=0.2` de volta ao seu tamanho total, escalonada por `lag_ratio=0.3`, enquanto sua opacidade esmaece de 1 a 0 — anel após anel de onda de radar espalhando-se para fora.

`remover=True` limpa as cópias ao terminar, deixando apenas o ponto focal.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast.mp4" controls width="560"></video>

> Nota: quando `focal_point` não é passado, o padrão ainda é o centro do mobject (uma diferença pré-existente do RTM, deixada como está para que as renderizações existentes permaneçam inalteradas); apenas um valor **explícito** corresponde à semântica do manual — e agora tanto valores por palavra-chave quanto posicionais têm efeito estrito (ambos os exemplos o passam explicitamente por palavra-chave).

#### Exemplo: um conjunto de comparação com um ponto focal diferente, menos anéis e um final semitransparente

O segundo conjunto de parâmetros: 4 anéis, um início mais largo, terminando com 40% de opacidade, um escalonamento mais largo e `rate_func=smooth`.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastTunedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        title = Text("03-BroadcastTuned", font_size=34, color=YELLOW).to_edge(UP)   # título da página
        win.play(Write(title), run_time=1.0)   # escreve o título

        l1 = Text("Broadcast(ring, focal_point=SPOT, n_mobs=4,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.5, run_time=3.4, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # rótulo da assinatura
        spot = Dot(point=LEFT * 2.6 + DOWN * 1.4, radius=0.09, color=GREY_B)   # o novo centro de emissão
        ring = Circle(radius=1.5, color=TEAL_A).move_to(spot)   # um anel menor
        win.play(FadeIn(sig, shift=DOWN), FadeIn(spot), run_time=0.9)   # aparece o rótulo e o ponto focal
        win.play(Broadcast(ring, focal_point=spot.get_center(), n_mobs=4,   # parâmetro "n_mobs=4" (menos anéis)
                           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,   # parâmetro "opacidade / initial_width" (final semitransparente)
                           lag_ratio=0.5, run_time=3.4, rate_func=smooth))   # parâmetro "lag_ratio / rate_func"
        win.play(Wait(1.6))   # segura para ver o resultado
        win.close()   # fecha a janela RTM
```

O que este código faz: o ponto focal se move para o ponto cinza à esquerda do quadro, o raio do anel passa a 1.5 e todo o conjunto de parâmetros é trocado:

- apenas 4 anéis;
- o início já é meio anel de largura (`initial_width=0.5`);
- ele para em 40% de opacidade no final;
- o escalonamento é ampliado para `lag_ratio=0.5`;
- `rate_func=smooth`.

As ondulações são menos numerosas, mais lentas e "mais fracas". Vistos lado a lado, os dois exemplos mostram o que cada parâmetro da tabela acima faz isoladamente.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast_tuned.mp4" controls width="560"></video>

Não demonstrado: o `remover` do `Broadcast` — sem vídeo: o que é removido no final são as cópias internas, que são indistinguíveis na tela uma vez que `final_opacity=0`. A seção do manual não tem outras entradas.

> **Atualização de 2026-10-16**: o padrão de `focal_point` ainda é o centro do mobject (uma diferença pré-existente do RTM; o padrão não muda para que as renderizações existentes permaneçam as mesmas), mas um valor explícito agora tem efeito estrito — a palavra-chave `focal_point=ORIGIN` dá a semântica do manual, e a forma posicional `Broadcast(mob, ORIGIN, 3)` não levanta mais `TypeError` de imediato (antes ela travava).

---

Veja também: [AnimationGroup e Lag Ratios](../Composição/01-AnimationGroup-e-razões-de-defasagem-LaggedStart-LaggedStartMap.md) · [Animações de rotação](01-Animações-de-rotação-Rotate-e-Rotating.md)
