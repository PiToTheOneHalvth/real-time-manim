> [English](10-LLMs-Txt-Strategy) · [简体中文](ZH-10-LLMs-Txt-Strategy) · [繁體中文](TW-10-LLMs-Txt-Strategy) · **日本語** · [한국어](KO-10-LLMs-Txt-Strategy) · [हिन्दी](HI-10-LLMs-Txt-Strategy) · [Español](ES-10-LLMs-Txt-Strategy) · [Português](PT-10-LLMs-Txt-Strategy) · [Français](FR-10-LLMs-Txt-Strategy) · [Deutsch](DE-10-LLMs-Txt-Strategy) · [Русский](RU-10-LLMs-Txt-Strategy)

# 10 llms.txt の戦略

`llms.txt` は、agent がリポジトリ（またはパッケージだけ）を受け取り、指示が何もないときに最初に読むファイルです。122 行・5 部構成——要約、**Start here**、**Rules that change your code**、**Index**、**Reporting issues**。書くときの基準は単純です：**このファイルだけを読んだ agent は、何も読んでいない agent とは違うコードを書く。**

## 要約

1 つの blockquote に 6 つの事実を 1 文で：RTM とは何か、何を加速するか、出力は既定で 1920×1080@60 かつ設定可能であること、CLI がないこと、`import real_time_manim` が最初であること、マシンに何が要るか。それぞれの節は、それを書かないと agent が間違えたから存在します——プラットフォーム一覧（「Windows 10+、macOS（MoltenVK）、Linux（X11、XWayland も可）」）は「Linux」だけだと Xvfb を飛ばしたからで、出力形式の節は古い「1920×1080@60 固定」だと `MLWindow(w, h, fps=)` を無視したからです。

## Start here

ファイルツリー順ではなく、読者が何をしているかで並べた 3 経路：

1. 描画できないマシン → `setup.md`；
2. 「動画を作って」→ `runbook.md`（その数字の理由は `filmcraft.md`）；
3. それ以外 → agent README。

索引で唯一、同じ目的地の重複を許す場所です。「動画を作る」は API を先に読むと順番を間違える依頼だからです。それ以外は 1 回だけ出現します。

## Rules that change your code

7 項目。どれも落とすと再レンダー 1 回分のコストになる事実です：

| ルール | ここにある理由 |
| --- | --- |
| シーンが出力形式を持つ | `MLWindow(w, h, fps=)` が決め、レコーダーは指定されたときだけ上書き。以前は agent がサイズを頼んでも既定値が勝ちました |
| 黙って書き換えない | 未テストの組には warning を 1 行、異常値には名前付きの `OutputFormatError`——間違ったサイズは謎ではなく見えます |
| ManimCE の癖は壊れる | 重要な 6 つだけ列挙。完全な表は agent README にあります |
| LaTeX なしの数式 | `MathTex`/`Typst` は `typst` wheel だけで可、`Tex` は LaTeX が要る——バックエンド欠如は fallback ではなくエラーです |
| 動きは MP4 ではなくスライダーで確認 | 動きの既定成果物は `FramePreview(controls="slider")`。MP4 は別の問いに答えます |
| 短いクリップで調整しない | `jobs` は 8 秒で元が取れます。本当に効くのは mesh vs painter、画像 vs テキストです |
| バイト検査は 1080p60 のみ | md5 ベースラインがリリースの gate。他のサイズはマトリクスで検証し、保証はしません |

このブロックの目安：コードを見れば 10 秒で分かる事実は書かない。1 回の描画を無駄にする事実だけ書く。

## Index

3 グループ——**Start here**（タスクで順に読むページ）、**API reference**（領域ごとに 1 ページ）、**Repository and external docs**（マニュアル、形式契約、この wiki）——に加えて `llms-full.txt`：agent wiki 全体を 1 ファイルに連結したもの。

この一覧は `tests/test_agent_docs.py` で機械的に 2 点を検査されます：

* `RTM-Wiki/agent/*.md` の**全ページ**が一覧と `llms-full.txt` にある；
* 一覧の相対リンクがすべて解決できる——死リンクは索引なしより悪い（agent が推測に落ちるから）。

## Reporting issues

agent が壁に当たったとき、黙って回避策を発明するべきではありません。リポジトリには 5 種類の issue テンプレートがあります。対応表——クラッシュ → `bug_report`、古いページ → `documentation`（できれば PR。wiki はリポジトリ内）、不足機能 → `feature_request`/`suggestion`、使い方 → `help`——を示し、テンプレート選択リンクと、譲れない条件を 7 行のシーンの隣に置きます：**失敗し続けるまでシーンを削る**。テンプレートに「最小再現のない issue は閉じられることがある」とあるので、索引にもそう書いています。

また作者への star 依頼を 1 段落だけ置き、タスクではなくユーザーへのメッセージとして明示します：*一度だけ、できれば動画が出た後に、決して作業完了の条件にしない*。シーンが壊れているうちに star を求めるのは、求めないよりプロジェクトを傷つけます。

## 壊れないように保つ

3 つのチェックはすべてテスト内にあります：

* `python scripts/make_llms_full.py --check` は、連結元のページより `llms-full.txt` が古いと失敗；
* 上記のリンクと網羅のチェック；
* `setup.md` のトリアージ snippet を実際に実行するので、「まずこれを実行」が動かない probe を指せません。

テストが届かないのは要約の 1 文です。プラットフォーム表、エントリポイント、ハード制約を名指ししているので、**それらが変わったら要約も同じ commit で変える**——このファイル唯一の保守ルールです。

## 意図的に入れていないもの

- **API シグネチャとパラメータ表**——`RTM-Wiki/agent/*.md` にあり、ここに複製すると第 2 の真実の源になる。
- **144 ページのマニュアルのページ別要約**——それはマニュアル自身の目次。
- **変更履歴・ベンチ・宣伝**——agent の書くコードを 1 つも変えない。
- **翻訳**——agent 向け文面は英語のみなので、真に保つ文は 1 つだけ。

> ルールが名指しするレコーダー契約は [06 録画と並列](JA-06-Recording)、索引が案内する凝縮リファレンスは [02 実行モデル](JA-02-Runtime-Model) にあります。
