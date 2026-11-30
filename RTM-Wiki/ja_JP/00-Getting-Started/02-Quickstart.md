# クイックスタート

このページでは、real-time-manim にすばやく入門できます。最初のシーン、変形、そして `Hello, world!` を `Hello, real-time-manim!` に変えるアニメーションを扱います。このページを読む前に、インストールガイドを終えて real-time-manim を動作させることを強く推奨します。そうすれば、読みながら手を動かせます。

## 円をレンダリングする

1. real-time-manim がインストールされたプロジェクトで、新しいファイル（`main.py` という名前）を作成します。
2. 以下のコードをファイルにコピーします。

```python
from real_time_manim import *

class CreateCircle(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # シーンをウィンドウにバインド
        circle = Circle()# 円を作成
        circle.set_fill(PINK, opacity=0.5)  # 円の塗りと不透明度を設定
        win.play(FadeIn(circle), run_time=1.0)   # 1秒かけて円をフェードイン
        win.close()   # ウィンドウを閉じる

fast_record_scene(CreateCircle)# 動画を ~/Downloads/output.mp4 に書き出す
```

3. ターミナルを開き、仮想環境をアクティブにします（VS Code では `source .venv/bin/activate` の実行を推奨します）。その後、次を実行します。

```bash
python main.py
```

4. `~/Downloads/output.mp4` を開くと、レンダリングされた動画が表示されます。

### 解説

各部分の動作を見てみましょう。

```py
from real_time_manim import *
```

```py
class CreateCircle(Scene):
    def construct(self):
        ...
```

このスニペットでは、メインのコードは `construct(self)` に記述します。つまり、`Scene` クラスの `construct` メソッドをオーバーライドします。`construct` の中にはオブジェクト、アニメーション、視覚効果を追加できます。ここが `real-time-manim` ライブラリのメインのアニメーションプログラムを書く場所です。

```python
win = MLWindow(960, 540)
win.scene = self
```

この2行は RTM ウィンドウを作成し、現在のシーンをそれにバインドします（RTM は常に 1920×1080 でレンダリングするため、括弧内の 960×540 は自動的に 1920×1080 に補正されます）。`real-time-manim` では、ウィンドウは Vulkan を利用した `MLWindow` によってレンダリングされます。Python の `cairo renderer` は完全に Vulkan エンジンに置き換えられ、レンダリングが高速化されています。

```python
circle = Circle()# 円を作成
circle.set_fill(PINK, opacity=0.5)  # 円の塗りと不透明度を設定
```

ここでは円を変数名 `circle` にバインドし、その名前を通してアニメーションを制御できるようにします。各オブジェクトには、見た目を変えるプロパティ（ここでの `.set_fill` 呼び出しなど）を与えることもできます。

```py
win.play(FadeIn(circle), run_time=1.0)   # 1秒かけて円をフェードイン
```

これがアニメーションをレンダリングする主要な呼び出しです。`FadeIn` は円をフレーム内にフェードインさせます。アニメーションは別のものに置き換えることができ、その長さは末尾のパラメータ（ここでは `run_time=1.0`）で設定します。

## `Hello, world! → Hello, real-time-manim` アニメーションのレンダリング

1. 以下のコードをファイルの末尾に追加します。

```python
class HelloWorld(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # シーンをウィンドウにバインド
        text = Text("Hello, world!")# テキストを作成
        win.play(FadeIn(text), run_time=1.0)   # 1秒かけてテキストをフェードイン
        text2 = Text("Hello, real-time-manim!")# 2つ目のテキストを作成
        win.play(Transform(text, text2), run_time=2.0)   # 2秒かけて2つ目のテキストへ変形
        win.play(Wait(0.5))   # 0.5秒待機
        win.close()   # ウィンドウを閉じる

fast_record_scene(HelloWorld, "hello.mp4")# 動画をプロジェクトディレクトリの hello.mp4 に書き出す
```

2. 仮想環境でもう一度実行します。

```bash
python main.py
```

3. プロジェクトディレクトリの `hello.mp4` を開くと、テキストが `Hello, world!` から `Hello, real-time-manim!` に変形するのが見えます。

### 解説

```python
text = Text("Hello, world!")# テキストを作成
```

ここではテキストを変数名 `text` にバインドします。`Text` は文字列をテキストオブジェクト（mobject）に変換します。前のセクションの `circle` と同様に、この変数名を通してテキストオブジェクトを制御し、`.set_fill` などのプロパティを与えることができます。

```python
win.play(Transform(text, text2), run_time=2.0)   # 2秒かけて2つ目のテキストへ変形
```

これがこのセクションの核心です。`Transform` は最初のオブジェクトを2つ目のオブジェクトへ変形させます。ここでは `text` が `Hello, world!` から `Hello, real-time-manim!` へ滑らかに変形します。変形の長さは、前のセクションと同様に末尾の `run_time=2.0` で設定します。