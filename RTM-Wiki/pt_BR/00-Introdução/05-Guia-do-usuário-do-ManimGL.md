# Guia do usuário do ManimGL

Se você já escreveu animações com o **ManimGL** (a versão interativa `manimgl` do 3b1b) antes, esta página mapeia suas funções para as equivalentes no real-time-manim. O RTM é um **motor de renderização em tempo real** como o manimGL (o manimGL usa OpenGL; o RTM usa Vulkan e é cerca de 1.9–2.8× mais rápido), mas o modelo de interação é completamente diferente: o RTM **não tem linha de comando `manimgl`, nem `embed` no meio da animação, nem recarregamento de código ao vivo** — a interação é substituída pela "janela de pré-visualização de quadros".

## Tabela de mapeamento de funções

| ManimGL | RTM | Observações |
| --- | --- | --- |
| `manimgl scene.py` (abre uma janela e reproduz a animação) | execute o `construct` do script diretamente, ou `FramePreview(S).run()` | No RTM a janela é criada por `MLWindow` dentro de `construct` |
| `manimgl scene.py -w` (grava vídeo) | `fast_record_scene(S, out_path="out.mp4")` | Renderização offline rápida, exata por quadro |
| `manimgl scene.py -w -o` (abre automaticamente após gravar) | abra o mp4 você mesmo | Sem abertura automática |
| Flags de qualidade `-l / -m / -h` | nenhuma | O RTM não tem níveis: padrão 1920×1080@60; escolha outro tamanho/taxa com `MLWindow(w, h, fps=)` ou `fast_record_scene(..., width=, height=, fps=)` |
| `self.embed()` (entra em um REPL Python no meio da animação) | nenhum | Para "parar em um quadro", use o controle de quadros do `FramePreview` |
| caixa de entrada popup de `self.wait()` | `p` (play) / `s` (save PNG) / `q` (quit) do `FramePreview` | Sem caixa de entrada na cena |
| `self.wait(stop_condition=...)` | `win.play(Wait(..., stop_condition=...))` | Mantido; mas só tem efeito durante a reprodução para frente (inseguro ao percorrer quadros) |
| Recarregamento de código ao vivo (edição ao vivo) | nenhum | Edite e execute o script novamente |
| magic `%%manim -w` do IPython | nenhum | Execute os scripts diretamente, sem magic |
| `config.renderer = "opengl"` | nenhum | O RTM é sempre Vulkan; sem escolha |
| `-s, --skip_animations` (pula para o final) | `FrameServer.save_frame(fs.duration, path)` | Qualquer quadro em O(1), incluindo o último |
| painel `gui` (widgets pyqt) | nenhum | A única barra de controle é a da pré-visualização de quadros (caixa de texto / slider) |
| `self.add_sound(...)` | mesmo nome | Funciona; `gain` está em **dB** |
| `from manimlib import *` | `from real_time_manim import *` | O namespace do RTM é **ManimCE 0.21.0**, não o `manimlib` do manimGL — os nomes de classes e animações são em grande parte os mesmos; onde os detalhes diferem, o CE prevalece |

## Estrutura mínima de uma cena

No manimGL, `construct` chama `self.play(...)` diretamente; no RTM há um objeto de janela adicional:

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM (padrão 1920×1080@60; w, h, fps= aceitam outros valores)
        win.scene = self   # vincula a cena à janela (obrigatório)
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # faz um círculo aparecer em 1.0 segundo
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # move o círculo para a direita
        win.play(Wait(0.5))   # espera 0.5 segundos
        win.close()   # fecha a janela (obrigatório, caso contrário o vídeo nunca é gravado em disco)

fast_record_scene(MyScene, "my_scene.mp4")# exporta para my_scene.mp4 no diretório do projeto
```

Assim como no manimGL, as animações são funções puras de `alpha` (tempo), então qualquer quadro pode ser calculado instantaneamente — o ponto de entrada apenas mudou de "recarregamento de código + `embed`" para o controle de quadros da [pré-visualização de quadros](03-Métodos-de-gravação.md).

## Mapeamento de erros

| O que você fez | O que você verá | Correção |
| --- | --- | --- |
| `import manimlib` ou `import manim` antes de `import real_time_manim` | `RuntimeWarning` (as identidades das classes vêm da cópia externa) | Sempre importe `real_time_manim` primeiro |
| Usou `self.embed()` / `interactive_embed` | O atributo não existe | Use `FramePreview` para encontrar quadros |
| Esqueceu `win.scene = self` | `RuntimeError: win.play() called before the scene was bound...` | Vincule dentro de `construct` |
| Esqueceu `win.close()` | Arquivo de saída vazio/incompleto | Chame `win.close()` no final |
| Passou um Mobject puro para `play` | `TypeError: Unexpected argument ... passed to MLWindow.play()` | Envolva-o em `FadeIn`/`Create`, ou faça `self.add(...)` primeiro |
| Usou classes exclusivas do `manimlib` do manimGL | Não importável, ou comporta-se de forma diferente | Escreva os nomes de classes do ManimCE 0.21.0 (é o que o namespace do RTM é) |

---

Veja também: [Início rápido](02-Guia-de-início-rápido.md) · [Métodos de gravação](03-Métodos-de-gravação.md) · [Guia do usuário do ManimCE](04-Guia-de-usuários-do-ManimCE.md)
