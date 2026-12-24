# Guia de início rápido

Esta página coloca você rapidamente no real-time-manim: sua primeira cena, transformações e uma animação que transforma `Hello, world!` em `Hello, real-time-manim!`. Recomendamos fortemente concluir o guia de instalação e ter o real-time-manim funcionando antes de ler esta página, para que você possa acompanhar enquanto lê.

## Renderizando um círculo

1. Em um projeto com o real-time-manim instalado, crie um novo arquivo (chame-o de `main.py`)
2. Copie o código abaixo para o seu arquivo

```python
from real_time_manim import *

class CreateCircle(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena à janela
        circle = Circle()# cria um círculo
        circle.set_fill(PINK, opacity=0.5)  # define o preenchimento e a opacidade do círculo
        win.play(FadeIn(circle), run_time=1.0)   # faz o círculo aparecer gradualmente em 1.0 segundo
        win.close()   # fecha a janela

fast_record_scene(CreateCircle)# exporta o vídeo para ~/Downloads/output.mp4
```

3. Abra um terminal, ative o ambiente virtual (no VS Code recomendamos executar `source .venv/bin/activate`) e então execute:

```bash
python main.py
```

4. Abra `~/Downloads/output.mp4` e você verá o vídeo renderizado.

### Explicação

Vamos ver o que cada parte faz.

```py
from real_time_manim import *
```

```py
class CreateCircle(Scene):
    def construct(self):
        ...
```

Neste trecho, o código principal vai dentro de `construct(self)` — ou seja, sobrescrevemos o método `construct` da classe `Scene`. Dentro de `construct` você pode adicionar objetos, animações e efeitos visuais: é ali que o programa de animação principal da biblioteca `real-time-manim` é escrito.

```python
win = MLWindow(1920, 1080)
win.scene = self
```

Essas duas linhas criam a janela RTM e vinculam a cena atual a ela (esses dois números são o tamanho da saída — 1920×1080 por padrão, e qualquer lado par de 320–7680 px é respeitado). No `real-time-manim`, as janelas são renderizadas pelo `MLWindow`, que usa Vulkan — o `cairo renderer` em Python foi totalmente substituído pelo motor Vulkan, o que acelera a renderização.

```python
circle = Circle()# cria um círculo
circle.set_fill(PINK, opacity=0.5)  # define o preenchimento e a opacidade do círculo
```

Aqui vinculamos o círculo ao nome de variável `circle`, para que possamos controlar a animação por meio desse nome. Cada objeto também pode receber propriedades (como a chamada `.set_fill` aqui) que alteram sua aparência.

```py
win.play(FadeIn(circle), run_time=1.0)   # faz o círculo aparecer gradualmente em 1.0 segundo
```

Esta é a principal chamada de renderização de animação: um `FadeIn`, que faz o círculo aparecer gradualmente no quadro. A animação pode ser trocada por outra, e sua duração é definida pelo parâmetro final (aqui `run_time=1.0`).

## Renderizando a animação `Hello, world! → Hello, real-time-manim`

1. Anexe o código abaixo ao final do arquivo

```python
class HelloWorld(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a cena à janela
        text = Text("Hello, world!")# cria um texto
        win.play(FadeIn(text), run_time=1.0)   # faz o texto aparecer gradualmente em 1.0 segundo
        text2 = Text("Hello, real-time-manim!")# cria um segundo texto
        win.play(Transform(text, text2), run_time=2.0)   # transforma no segundo texto ao longo de 2.0 segundos
        win.play(Wait(0.5))   # espera 0.5 segundos
        win.close()   # fecha a janela

fast_record_scene(HelloWorld, "hello.mp4")# exporta o vídeo para hello.mp4 no diretório do projeto
```

2. Execute novamente no ambiente virtual

```bash
python main.py
```

3. Abra `hello.mp4` no diretório do projeto e você verá o texto se transformar de `Hello, world!` para `Hello, real-time-manim!`.

### Explicação

```python
text = Text("Hello, world!")# cria um texto
```

Aqui vinculamos o texto ao nome de variável `text`; `Text` converte uma string em um objeto de texto (um mobject). Como o `circle` na seção anterior, podemos controlar o objeto de texto por meio desse nome de variável e atribuir a ele propriedades como `.set_fill`.

```python
win.play(Transform(text, text2), run_time=2.0)   # transforma no segundo texto ao longo de 2.0 segundos
```

Este é o coração desta seção: `Transform` transforma o primeiro objeto no segundo. Aqui `text` se deforma suavemente de `Hello, world!` para `Hello, real-time-manim!`; a duração da transformação é definida pelo `run_time=2.0` final, exatamente como na seção anterior.
