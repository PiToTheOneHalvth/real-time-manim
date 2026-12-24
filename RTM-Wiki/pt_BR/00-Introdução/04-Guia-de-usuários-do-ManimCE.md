# Guia de usuários do ManimCE

Se você já escreveu animações com **ManimCE** (o comando de linha `manim`) antes, esta página mapeia cada função para sua contraparte do real-time-manim. **O RTM não tem comando `manim`, nem flags de linha de comando, e não lê `manim.cfg`.**
## Migração mais rápida (três passos)

1. Troque o import de `from manim import ...` por `from real_time_manim import ...` (o RTM traz um ManimCE 0.21.0 completo — formas, cores e animações são usadas **exatamente da mesma maneira**);
2. Adicione duas linhas no início de cada `construct`: `win = MLWindow(1920, 1080)` e `win.scene = self`, além de `win.close()` no final;
3. Substitua a renderização por linha de comando por `fast_record_scene(SceneName, out_path="xxx.mp4")`.

## Tabela de mapeamento de funções

| ManimCE | RTM | Notas |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `fast_record_scene(Hello, out_path="out.mp4")` | A linha de comando não existe de forma alguma; você renderiza por meio de funções |
| `from manim import *` | `from real_time_manim import *` | O mesmo namespace (o RTM traz o ManimCE) |
| `self.play(...)` | `win.play(...)` | No RTM, a reprodução passa pela janela; `self.play` também funciona depois que a janela é vinculada, mas métodos de cena que chamam `self.play` internamente (como `move_camera`) precisam de `self.play = win.play` antes |
| `self.wait(1)` | `win.play(Wait(1))` | `Wait` é importado de `real_time_manim.vulkan_bind` (também está no `from real_time_manim import *` de nível superior) |
| `-ql / -qm / -qh / -qp / -qk` | nenhum | O RTM não separa por faixas de qualidade: o tamanho vem de `MLWindow(w, h)` e a taxa de quadros de `fps=` |
| `--fps 30` | `fast_record_scene(..., fps=30)` | Inteiro de 1 a 240, respeitado como pedido |
| `-o name` | `out_path="xxx.mp4"` | Passe um caminho de arquivo terminando em `.mp4` diretamente |
| `--format png` / `-s` (salvar último quadro) | `FrameServer.save_frame(t, path)` / `segment=(a, b)` | Salve qualquer quadro como PNG em O(1); exporte um segmento como um diretório de BMPs |
| `--save_sections` / `next_section` | nenhum (não produz arquivos) | Divida em várias cenas e grave cada uma, ou corte com ffmpeg |
| `--renderer cairo/opengl` | nenhum | O RTM é sempre Vulkan; sem escolha |
| `-a, --write_all` | chame cada um você mesmo | `fast_record_scene(A); fast_record_scene(B)` |
| `--dry_run` | `count_only=True` | Apenas conta quadros; não captura nada, não grava arquivos |
| `-t, --transparent` | nenhum | A saída nunca é transparente (fundo preto) |
| `manim.cfg` | em grande parte não é lido | Apenas algumas chaves importam: `background_color` (a cor de fundo, alterável — consulte [Qualidade e saída](../01-Cenas-e-Câmeras/Configuração/01-Qualidade-e-Saída.md)), `seed`, caminhos do tex |
| `Scene.render()` / file_writer | não existe | O RTM executa `setup() → construct() → tear_down()` por conta própria |
| `MathTex(...)` | mesmo nome | Com o typst instalado, compila via Typst — **sem necessidade de LaTeX**; sem o typst, recorre ao LaTeX |
| `Tex(...)` | mesmo nome | Sempre precisa de LaTeX |
| `--enable_gui` / `-p --preview` | `FramePreview(S).run()` / `hidden=False` | A pré-visualização interativa é substituída pela janela de pré-visualização de quadros |
| `self.add_sound(...)` | mesmo nome | Funciona; `gain` está em **dB**, não é um multiplicador |
| magia Jupyter `%%manim` | nenhuma | Execute scripts diretamente, sem magia |

Para uma referência rápida linha a linha de cada flag, consulte [Folha de referência da CLI do ManimCE](../01-Cenas-e-Câmeras/Configuração/04-Folha-de-consulta-da-CLI-do-ManimCE-não-suportada-pelo-RTM.md).

## Forma mínima de uma cena

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela do RTM (padrão 1920×1080@60; w, h, fps= aceitam outros valores)
        win.scene = self   # vincula a cena à janela (obrigatório)
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # desenha o quadrado ao longo de 1.0 segundo
        win.play(sq.animate.scale(1.5), run_time=1.0)   # amplia o quadrado
        win.play(Wait(0.5))   # espera 0.5 segundos
        win.close()   # fecha a janela (obrigatório, caso contrário o vídeo nunca é gravado em disco)

fast_record_scene(MyScene, "my_scene.mp4")# exporta para my_scene.mp4 no diretório do projeto
```

Observe as duas regras rígidas: sem `win.scene = self`, o `play` dá erro imediatamente; sem `win.close()`, a codificação do vídeo nunca termina e o arquivo pode ficar vazio.

## Mapeamento de erros

| O que você fez | O que você verá | Correção |
| --- | --- | --- |
| `import manim` antes de `import real_time_manim` | `RuntimeWarning` (as identidades de classe vêm do manim externo) | Sempre importe `real_time_manim` primeiro |
| Passou um Mobject simples para `play` | `TypeError: Unexpected argument ... passed to MLWindow.play()` | Envolva-o em `FadeIn`/`Create`/`Write`, ou faça `self.add(...)` antes |
| Esqueceu `win.scene = self` | `RuntimeError: win.play() called before the scene was bound...` | Vincule dentro de `construct` |
| Esqueceu `win.close()` | Arquivo de saída vazio/incompleto | Chame `win.close()` no final |
| Colocou um parâmetro desconhecido em `play` | Aviso impresso: `unsupported keyword(s) ... ignored` | Passe apenas `run_time`/`rate_func`; passe todo o resto aos construtores de animação |
| Usou `next_section` para dividir em seções | Nada é produzido | Divida em cenas ou corte com ffmpeg |
| Chamou `Scene.render()` | Ninguém o chama; sem saída | Use `fast_record_scene` / `record_scene` |
| `MathTex` relata `latex error converting to dvi` | Sem LaTeX e a rota do typst falhou | Instale `real-time-manim[typst]`, ou verifique o escape da fórmula (escreva-a como raw string) |

---

Veja também: [Início rápido](02-Guia-de-início-rápido.md) · [Folha de referência da CLI do ManimCE](../01-Cenas-e-Câmeras/Configuração/04-Folha-de-consulta-da-CLI-do-ManimCE-não-suportada-pelo-RTM.md) · [Opções de gravação e janela do RTM](../01-Cenas-e-Câmeras/Configuração/05-Opções-de-Gravação-e-Janela-do-RTM.md)
