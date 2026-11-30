# RTM-Wiki (Manual em inglês)

Um snapshot do manual em inglês para o Real-Time-Manim (RTM): **123 páginas**, 9 capítulos, **351** clipes de exemplo.

Cada API tem sua própria seção, cada uma com um vídeo de exemplo; as tabelas de parâmetros detalham "o que você pode passar / o que você não deve passar / por que não tem efeito".

## Estrutura

```
RTM-Wiki/
└─ en_US/
   ├─ README.md          ← este arquivo (visão geral)
   ├─ 00-Getting-Started/           6 páginas   instalação, início rápido, métodos de gravação, guias do usuário ManimCE/ManimGL, LLMs e agentes
   ├─ 01-Scenes-and-Cameras/       17 páginas   ciclo de vida da cena, play, cenas especiais, câmeras, config
   ├─ 02-Mobjects/                 16 páginas   construção e contêineres, posicionamento, medição, transformações, estilo, cópia, updaters
   ├─ 03-Animations/               32 páginas   criação/remoção, desvanecimentos, transformações, ênfase, crescimento, movimento/rotação, composição, texto e números
   ├─ 04-Shapes-and-Text/          23 páginas   geometria, linhas e setas, polígonos, anotações, booleanos, estilos, Text/LaTeX/Typst/matrizes/tabelas/imagens
   ├─ 05-Coordinates-and-Plots/    14 páginas   reta numérica, Axes, conversão, grades, curvas, áreas, polar, BarChart, marcações
   ├─ 06-Three-Dimensional/         5 páginas   primitivas 3D, superfícies, poliedros, utilitários
   ├─ 07-Graphs-and-Vector-Fields/  4 páginas   Graph/DiGraph, campos vetoriais, linhas de corrente
   └─ 08-Utilities/                 6 páginas   cores, rate functions, constantes de direção, utilitários de vetores e geometria
```

Dentro de um capítulo:

```
<chapter>/README.md             o índice do capítulo (lista de páginas + clipe de exemplo e ponto de entrada do código-fonte de cada página)
<chapter>/<page>.md             a página (título + introdução + uma seção por função: assinatura / tabela de parâmetros / código de exemplo / vídeo / notas)
<chapter>/../en_US/assets/RTM output    os clipes de exemplo do capítulo (os mp4s incorporados nas páginas)
<chapter>/assets/RTM code/      os scripts de demonstração que produzem esses clipes (os blocos de código da página correspondem a eles palavra por palavra)
```

## Como ler

1. Comece com o `README.md` do capítulo e depois clique nas páginas de que precisar;
2. Cada página tem um formato fixo: **uma seção por função (ou grupo de parâmetros)**, contendo uma assinatura, uma tabela de parâmetros, código de exemplo completo, um vídeo de exemplo e notas opcionais;
3. Nas tabelas de parâmetros: `accepted` = valores utilizáveis; `not recommended` = utilizável, mas evite; `not wired / unwired` = o RTM não o lerá (a descrição dá a alternativa);
4. O vídeo apenas demonstra o efeito do parâmetro — a tabela de parâmetros e o texto "O que este código faz" são a autoridade.

## Como produzir os exemplos

Os scripts de exemplo dependem apenas do próprio RTM (`fast_record_scene` renderiza offline, sem necessidade de janela):

```powershell
# uma página: renderiza todos os exemplos da página e os concatena no vídeo da página (gravado em ../en_US/assets/RTM output)
python "...\RTM-Wiki\en_US\04-Shapes-and-Text\assets\RTM code\12-Numbers-and-Variables.py"

# renderiza um único exemplo
python "...\RTM-Wiki\en_US\04-Shapes-and-Text\assets\RTM code\12-Numbers-and-Variables.py" decimal
```

- A saída é fixada em **1920×1080@60** (um script que grava `MLWindow(960, 540)` é corrigido e imprime um aviso; isso é esperado);
- Executar um script precisa de `PYTHONPATH` apontando para a raiz do repositório real-time-manim (ou execute de dentro desse repositório);
- O `<video>` de cada página fica em `../en_US/assets/RTM output`, nomeado `<page>-<sample>.mp4`.

## Caches (três camadas, limpos de forma diferente)

| cache | onde | o que ele salva | como limpar |
| --- | --- | --- | --- |
| Fórmulas LaTeX / Typst | `media/Tex` (+ `tex_cache/`) | recompilar matemática | `clear_tex_cache()` (`dry_run=True` para visualizar) |
| texto → SVG (Pango) | `media/texts/<hash>.svg` | reexecutar o layout do Pango, ~2 ms por string | `clear_media()` |
| SVG analisado → mobjects | memória do processo (`SVG_HASH_TO_MOB_MAP`) | análise de `svgelements` + um VMobject por glifo, 4–20 ms por string | saída do processo; `Text(use_svg_cache=False)` opta por não usar por objeto |

```python
from real_time_manim import (
    restore_tex_cache, save_tex_cache, clear_tex_cache, clear_media,
)

restore_tex_cache("tex_cache")   # antes: coloca os SVGs de fórmulas salvos de volta em media/Tex
save_tex_cache("tex_cache")      # depois: mantém as fórmulas recém-compiladas
clear_tex_cache()                # apaga media/Tex e tex_cache/ (dry_run=True para visualizar)
clear_media()                    # apaga toda a árvore media/, incluindo media/texts
```

- **`clear_tex_cache()` não toca em `media/texts`** — os SVGs de texto precisam de `clear_media()`.
- `fast_record_scene(..., cleanup=True)` é o padrão e remove apenas a saída transitória desta execução
  (vídeos, imagens, filmes parciais, seções, logs); os caches compartilhados `media/Tex` e `media/texts`
  sobrevivem e são reutilizados na próxima renderização. Passe `cleanup=False` para manter também a saída transitória desta execução.
- O hash de texto cobre o conteúdo **e** o estilo (fonte, tamanho, cor, `t2c`, espaçamento entre linhas, ligaduras), então uma cópia vermelha e uma azul são arquivos diferentes.
- A camada em memória tem limite FIFO de 256 entradas e só armazena a partir da **segunda** construção de uma string; rótulos repetidos são construídos ~2,5× mais rápido, enquanto cada novo valor de `DecimalNumber` não é afetado.