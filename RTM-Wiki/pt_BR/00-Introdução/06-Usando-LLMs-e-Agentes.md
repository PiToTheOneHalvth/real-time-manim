# Usando LLMs e Agentes

O real-time-manim é um projeto jovem: LLMs de uso geral (ChatGPT, Claude etc.) quase não têm nada sobre ele nos dados de treinamento — mas o RTM em si é **o modelo de dados do ManimCE + uma janela Vulkan**, então um modelo que já sabe escrever ManimCE já conhece 90% do trabalho. A peça que falta é apenas a camada RTM. Esta página ensina como fornecer essa camada ao modelo: com o contexto certo, o código RTM que ele escreve geralmente roda na primeira tentativa.

## 1. O que seu modelo sabe e o que não sabe

| Ele já sabe | Ele não sabe (específico do RTM) |
| --- | --- |
| Todas as classes, animações e cores do ManimCE (o RTM inclui o ManimCE 0.21.0 — o namespace é idêntico) | A camada de janela: `MLWindow`, `win.play`, `win.scene`, `win.close` |
| Escrever Python, ler tracebacks | O RTM **não tem CLI do manim** — você renderiza via `fast_record_scene` |
| Tudo dos tutoriais genéricos de Manim | Regras do RTM: 1920×1080@60 fixo, Vulkan, roteamento typst |

Resumindo: **não faça ele reaprender o ManimCE — apenas preencha a camada RTM**. Aqui está ela.

## 2. Cole este bloco de contexto para ele

Para qualquer modelo (chat na web, Claude Code, Codex — todos funcionam), cole este bloco antes do primeiro pedido. Recomenda-se inglês — os documentos de referência voltados a agentes estão em inglês:

```text
You are writing real-time-manim (RTM) code. RTM is a Vulkan real-time rendering
backend for ManimCE: it bundles ManimCE 0.21.0 and re-exports the whole namespace,
so every ManimCE class/animation works — but the driving layer is different.

Hard facts (do not contradict these):
- Import name: real_time_manim (underscores). Never write real-time-manim (the
  pip package name, hyphens) in an import. Always import real_time_manim first.
- There is NO manim CLI. Render from Python:
    fast_record_scene(SceneClass, "out.mp4")   # offline, no window, frame-exact
    record_scene(SceneClass, "out.mp4")        # visible window, wall-clock
- Every scene must create an MLWindow inside construct():
    win = MLWindow(1920, 1080)   # size is force-corrected to 1920x1080
    win.scene = self           # REQUIRED binding
    win.play(...)              # playback goes through the window, not self.play
    win.close()                # REQUIRED, or nothing is flushed
- Output is fixed at 1920x1080 @ 60 fps: no -ql/-qm quality flags, no --fps,
  no transparent output, manim.cfg is mostly not read.
- MathTex compiles via Typst when the typst extra is installed (no LaTeX needed);
  Tex always needs LaTeX.
- Reference (read before coding, in this order): RTM-Wiki/agent/README.md first,
  then the domain file (runtime, scene-camera, mobject, animation-transform,
  animation-motion, geometry, text, coords-charts, three-d, graph-vector, utils),
  then gotchas.md for errors, patterns.md for recipes.
```

### Explicação

- A primeira linha estabelece a relação RTM–ManimCE: o modelo trata o RTM não como uma biblioteca desconhecida, mas como "a stack que ele já conhece + uma camada de janela";
- As "Hard facts" são todas restrições rígidas (veja [Métodos de gravação](03-Métodos-de-gravação.md) e as tabelas de parâmetros em cada capítulo) — com elas, o modelo não vai inventar um `manim -qh` inexistente;
- O último parágrafo é uma lista de leitura: ler a referência antes de codar rende mais do que tentativa e erro.

## 3. Aponte-o para o wiki do agente

O repositório contém uma **referência condensada voltada a agentes**: `RTM-Wiki/agent/`, 14 arquivos cobrindo todos os capítulos 00–08, além de um catálogo de erros e receitas:

| Arquivo | Cobre |
| --- | --- |
| `README.md` | Visão geral: fatos, restrições rígidas, pontos de entrada, modos de execução, ordem de leitura (**leia primeiro**) |
| `runtime.md` | Instalação, execução, MLWindow, gravação, quadros arbitrários, Timeline |
| `scene-camera.md` | Ciclo de vida da cena, play/wait, adicionar à tela, cenas especiais, câmeras, config |
| `mobject.md` / `animation-transform.md` / `animation-motion.md` / `geometry.md` / `text.md` / `coords-charts.md` / `three-d.md` / `graph-vector.md` / `utils.md` | Referências por domínio (correspondem aos capítulos 01–08 deste manual) |
| `gotchas.md` | Catálogo de erros: erro → causa → correção (leia antes de depurar) |
| `patterns.md` | Receitas prontas para copiar e colar: esqueletos de cena, updaters, câmeras, 3D, gráficos… |

Duas formas de alimentá-lo:

1. **O agente roda dentro do repositório** (Claude Code / Codex / Hermes): não faça nada — o `AGENTS.md` na raiz do repositório os direciona automaticamente para `RTM-Wiki/agent/README.md`;
2. **Chat na web**: ele não consegue ler o repositório; o bloco da seção 2 é suficiente. Para mais, cole o `agent/README.md` inteiro depois dele.

## 4. O esqueleto mínimo de cena

Peça ao agente para começar a partir deste esqueleto em vez de escrever do zero:

```python
from real_time_manim import *

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM (o tamanho é corrigido à força para 1920x1080)
        win.scene = self   # vincula a cena à janela (obrigatório)
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # desenha o quadrado em 1 segundo
        win.play(Wait(0.5))   # espera 0.5 segundos
        win.close()   # fecha a janela (obrigatório, caso contrário nada é enviado)

fast_record_scene(MyScene, "out.mp4")# exporta para out.mp4 no diretório do projeto
```

### Explicação

- O esqueleto são quatro coisas: **criar a janela, vincular a cena, executar (play), fechar** — sem `win.scene = self`, o `play` dá erro imediatamente; sem `win.close()`, o arquivo pode ficar vazio;
- `fast_record_scene` renderiza offline: sem janela, exato por quadro, alguns segundos por execução (veja [Métodos de gravação](03-Métodos-de-gravação.md)).

## 5. Erros comuns dos agentes

| Ele escreveu | O que você verá | Diga isto a ele |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `command not found` | O RTM não tem CLI; use `fast_record_scene(Hello, "out.mp4")` |
| `from manim import *` / `import manimlib` | `RuntimeWarning` (identidades de classe da cópia externa) | Sempre `import real_time_manim` primeiro |
| `import real-time-manim` | `SyntaxError` | O nome do import é `real_time_manim` (underscores) |
| Esqueceu `win.scene = self` | `RuntimeError: win.play() called before the scene was bound...` | Vincule dentro de `construct` |
| Esqueceu `win.close()` | Arquivo de saída vazio/incompleto | Chame `win.close()` no final |
| Mobject puro passado para `win.play` | `TypeError: Unexpected argument ... passed to MLWindow.play()` | Envolva em `FadeIn`/`Create`/`Write` |
| Flags `-ql` / `--fps 30` / `-t` | Elas não existem | A saída é fixa em 1920×1080@60, uma única qualidade |
| Inventou uma API RTM que não existe | `AttributeError` | Peça para ele ler primeiro o arquivo correspondente em `RTM-Wiki/agent/`, ou faça um grep no código-fonte |

## 6. Fluxo de trabalho: deixe-o executar o código sozinho

`fast_record_scene` não abre janela e renderiza em segundos, então o ciclo "escrever → executar → ler o erro → corrigir" é muito rápido:

1. Cole o bloco da seção 2 + seu pedido (um agente que consegue ler o repositório deve ler `AGENTS.md` primeiro);
2. Deixe-o executar `python xxx.py` sozinho (Claude Code / Codex conseguem executar comandos);
3. Se falhar, cole o traceback de volta na íntegra — ele consegue lê-lo, e as entradas em `gotchas.md` vão corresponder;
4. Um chat na web não consegue executar código: você executa e cola o traceback de volta — mesmo efeito.

---

Veja também: [Instalação](01-Instalação.md) · [Início rápido](02-Guia-de-início-rápido.md) · [Métodos de gravação](03-Métodos-de-gravação.md) · [Guia para usuários do ManimCE](04-Guia-de-usuários-do-ManimCE.md)