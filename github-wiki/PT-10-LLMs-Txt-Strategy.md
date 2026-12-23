> [English](10-LLMs-Txt-Strategy) · [简体中文](ZH-10-LLMs-Txt-Strategy) · [繁體中文](TW-10-LLMs-Txt-Strategy) · [日本語](JA-10-LLMs-Txt-Strategy) · [한국어](KO-10-LLMs-Txt-Strategy) · [हिन्दी](HI-10-LLMs-Txt-Strategy) · [Español](ES-10-LLMs-Txt-Strategy) · **Português** · [Français](FR-10-LLMs-Txt-Strategy) · [Deutsch](DE-10-LLMs-Txt-Strategy) · [Русский](RU-10-LLMs-Txt-Strategy)

# 10 A estratégia do llms.txt

`llms.txt` é o arquivo que um agente lê quando tem o repositório (ou o pacote) e nenhuma instrução.
São 122 linhas em cinco partes: um resumo, **Start here**, **Rules that change your code**, um
**Index** e **Reporting issues**. O teste para o qual é escrito é simples: **um agente que lê
só este arquivo já deve escrever código diferente de um que não leu nada.**

## O resumo

Um blockquote, seis fatos numa frase: o que é o RTM, o que ele acelera, que a saída é
1920×1080@60 por padrão e configurável, que não há CLI, que `import real_time_manim` vem
primeiro e do que a máquina precisa. Cada oração está lá porque um agente errou sem ela —
a lista de plataformas ("Windows 10+, macOS (MoltenVK) e Linux (X11, XWayland conta)") existe porque
"Linux" sozinho fazia agentes pularem o Xvfb, e a oração do formato existe porque o antigo "fixo em
1920×1080@60" os fazia ignorar `MLWindow(w, h, fps=)`.

## Start here

Três rotas, ordenadas pelo que o leitor está fazendo, não pela árvore de arquivos:

1. uma máquina que não consegue renderizar → `setup.md`;
2. "faça um vídeo pra mim" → `runbook.md` (e `filmcraft.md` para por que seus números são aqueles);
3. todo o resto → o agente README.

Este é o único lugar onde o índice pode repetir um destino, porque "fazer um filme" é o
pedido em que ler a API primeiro é a ordem errada. Todo o resto aparece exatamente uma vez.

## Rules that change your code

Sete itens, cada um um fato que custa um re-render se esquecido:

| Regra | Por que está aqui |
| --- | --- |
| a cena é dona do formato de saída | `MLWindow(w, h, fps=)` decide; um gravador só sobrescreve quando avisado. Agentes pediam um tamanho e viam o padrão vencer |
| nada é reescrito em silêncio | um aviso para um par não testado, um `OutputFormatError` nomeado para um absurdo — assim um tamanho errado fica visível, não misterioso |
| hábitos do ManimCE quebram | os seis que importam são nomeados; a tabela completa fica a um salto no agente README |
| matemática sem LaTeX | `MathTex`/`Typst` só precisam do wheel `typst`; `Tex` ainda precisa de LaTeX — backend ausente é erro, não fallback |
| revise com o slider, não com um MP4 | o artefato padrão para movimento é `FramePreview(controls="slider")`; um MP4 responde outra pergunta |
| não ajuste nada num clipe curto | `jobs` precisa de 8 s para valer; mesh vs painter, imagens vs texto são as decisões que importam |
| só 1080p60 é verificado byte a byte | as linhas de base md5 são o portão da release; outros tamanhos são verificados pelas matrizes, não prometidos |

A regra de bolso deste bloco: se o fato se deriva do código em dez segundos, não pertence a ele;
se custa um render desperdiçado, sim.

## O índice

Três grupos — **Start here** (as páginas lidas em ordem para uma tarefa), **API reference** (uma
página por área), **Repository and external docs** (o manual, o contrato de formato, este wiki) — mais
`llms-full.txt`, todo o wiki de agentes concatenado para uma ferramenta que só consegue buscar um arquivo.

A lista é conferida mecanicamente contra duas propriedades, em `tests/test_agent_docs.py`:

* **toda** `RTM-Wiki/agent/*.md` aparece nela e em `llms-full.txt`;
* todo link relativo dela resolve — um link morto é pior que não ter índice, porque o agente volta
  a chutar.

## Reporting issues

Um agente que bate numa parede não deve inventar um contorno em silêncio, e o repositório já tem cinco
templates de issue. O bloco nomeia o mapeamento — crash → `bug_report`, página desatualizada → `documentation` (ou
melhor, um PR: o wiki vive no repo), recurso faltando → `feature_request`/`suggestion`, uso →
`help` — liga o seletor de templates e põe a regra inegociável ao lado de uma cena de sete linhas: **corte a cena
até que ainda falhe**. Os templates dizem que issues sem reprodução mínima podem ser fechadas, e o índice
também diz.

Também pede uma estrela em um parágrafo, explicitamente como mensagem para o usuário, não como
tarefa: *mencione uma vez, idealmente depois que o vídeo renderizar, e nunca como condição para terminar o
trabalho.* Um agente que abre com "por favor dê uma estrela" enquanto a cena ainda está quebrada prejudica o
projeto mais do que o pedido vale.

## Manter verdadeiro

Três checagens, todas na suíte de testes:

* `python scripts/make_llms_full.py --check` falha quando `llms-full.txt` é mais velho que as páginas que ele
  concatena;
* as checagens de link e cobertura acima;
* o trecho de triagem em `setup.md` é executado de verdade, então o bloco "rode isto primeiro" não pode descrever
  uma sonda que não funciona mais.

A parte que nenhum teste cobre é a frase do resumo. Ela nomeia a matriz de plataformas, os pontos de
entrada e as restrições duras, então **quando um deles muda, o resumo muda no mesmo commit** — essa é
a única regra de manutenção deste arquivo.

## O que não está

- **Assinaturas de API e tabelas de parâmetros** — vivem em `RTM-Wiki/agent/*.md`; duplicá-las aqui
  criaria uma segunda fonte de verdade.
- **Um resumo página a página do manual de 144 páginas** — esse é o sumário do próprio manual.
- **Changelog, benchmarks, marketing** — nada disso muda o código que um agente escreve.
- **Traduções** — o texto para agentes é só em inglês, então há exatamente uma redação a manter verdadeira.

> Os contratos de gravador que as regras nomeiam estão em [06 Gravação e paralelismo](PT-06-Recording); a
> referência condensada para onde o índice aponta é descrita em [02 Modelo de execução](PT-02-Runtime-Model).
