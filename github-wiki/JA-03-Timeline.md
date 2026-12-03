> [English](03-Timeline) · [简体中文](ZH-03-Timeline) · [繁體中文](TW-03-Timeline) · **日本語** · [한국어](KO-03-Timeline) · [हिन्दी](HI-03-Timeline) · [Español](ES-03-Timeline) · [Português](PT-03-Timeline) · [Français](FR-03-Timeline) · [Deutsch](DE-03-Timeline) · [Русский](RU-03-Timeline)

# 03 タイムラインとフレームアドレッシング

## なぜタイムラインか

従来の Manim は `Scene.play` を実時間に合わせてフレームごとに進め、`Mobject` はその場で変形します。N フレーム目に飛ぶには 0 から再生し直すしかなく、これで録画・プレビュー・並列化は遅くなります。

RTM の `Timeline` は「シーン」を 1 本のグローバル時間軸上のアニメーション条目として表現します：

```python
tl = Timeline(window, scene)
tl.add(FadeIn(sq), start=0.0)
tl.add(Transform(sq, circle), start=1.0)
tl.finalize()
tl.render_at(1.5)      # 1.5s のフレームを直接得る
```

前提は `interpolate(alpha)` が **alpha の純関数**であること。`begin()` で開始/終了のコピーを捕捉すれば、以降どんな alpha でも状態を再計算できます。

## データ構造

```text
Timeline
  _entries: [{anim, start, run_time, stateful}, ...]
  duration: 最後の条目の start + run_time
  _prepared: finalize() 後は True
  _baseline: シーンの作者側状態のスナップショット（staggered schedule だけ必要）
  _start_snapshots: 各アニメーションの begin 時の状態
  _frozen_windows: CE の freeze_current_frame の [start, end)
```

## finalize()

`finalize()` は一度だけ実行され、順序が重要です：

1. **baseline が必要かを判断**：条目がすべて 0 開始でない場合（`FrameServer` / `jobs=N` のグローバル時間軸）、まず `scene.mobjects` の完全な状態をスナップショットする。
2. **開始時間の昇順**で条目を `begin()`。各条目の前に、より早い条目を自身の start まで進める。これで連鎖アニメーション（A の終わりに B）の B は A の終点を見ます。シーンの初期状態ではなく。
3. 各アニメーションの開始スナップショットを記録し、シークで「まだ始まっていない」状態に戻せるようにする。
4. `Wait` の frozen/stepped のセマンティクスを解決し、`_frozen_windows` を構築する。

baseline は #122 の修正点です：`begin()` は `interpolate(0)` を呼び、自分の所有でない mobject に書き込むことがあります。baseline がなければ、この書き込みはそれより古いすべてのフレームを汚染します。

## evaluate(t)

`evaluate(t)` はシーン状態だけを変え、描きません：

- **初回 / 前方**：シーンはすでに前フレームの状態を持っている。開始済みの条目を開始順に進めるだけ。
- **後方シーク / 初の staggered**：先に baseline を復元し、「まだ始まっていない」条目を開始スナップショットに戻す（開始順の逆。最も早いものが最後に書かれるように）。
- **frozen window**：アップデータは駆動しない。画面は保持されるが `_last_t` は進み続け、ウィンドウ終了後の最初のフレームには前フレーム分の dt が入る。
- **アップデータ**：`drive_animation_updaters` はまずアニメーション自身のコピーを進め、その後 mobject を補間する。CE の `Scene.update_to_time` に揃えた形。
- **finish フック**：`finish_hooks=True` なら、条目は終了後に `finish()` を一度だけ実行して終点を保持。`Blink` のように補間し戻されてほしくないものが対象。

## render_at(t)

```text
render_at(t, readback=False)
  ├─ evaluate(t)          # シーン状態を変える
  ├─ sync(scene)          # その状態をネイティブコマンドに積む
  ├─ tick()               # コマンドバッファーを記録し、提出し、present
  └─ request_readback()   # 任意：present 前にこのフレームを staging へコピー
```

順序は反転できません：`sync` は `t` の状態を先に積まれなければ、`tick` が正しいフレームを描けません。初期実装は順序が逆で、`render_at(t)` 後の読み戻しは前フレームを返していました。

## frame_times(fps)

`Timeline.frame_times` は **play ごとのローカルフレームグリッド**から時刻リストを作ります：

- 同じ `start` の条目は 1 グループ；
- 各グループは CE のフレーム数規則（`ce_frame_count`）；
- frozen wait は `int()` でフレームを数える。`round(duration*fps)` が単一フレーム再生と食い違うことを防ぎます。

これでフレーム番号が `FramePreview`、`FrameServer`、`record_mp4`、並列 worker のどこでも同じ意味になります。

## FrameServer

```python
fs = FrameServer(MyScene)      # 一度の construct + build_timeline
fs.render_frame(1.5)           # O(1)
fs.grab(1.5)                   # 描画 + 読み戻し
fs.save_frame(1.5, "f.png")
fs.close()
```

`FrameServer` は既定でウィンドウを非表示にします。`show_frame(t)` で表示。`save_frame_async` は PNG エンコード/書き込みをスレッドプールへ回し、メインスレッドには GPU 読み戻しだけを残します。

## 状態を持つアニメーション

次は alpha の純関数ではありません：

- 累積型アニメーション（`Rotate`、`Rotating`、`SpeedModifier`、`ChangeSpeed` など）；
- 自身のアップデータを持つアニメーション；
- 外部状態に依存するカスタム `interpolate_mobject`（モジュールレベルのカウンター、`Story.state(t)` など）。

`Timeline.add` はこれらを `stateful` に印します。`strict=True` は即座に拒否します。`FrameServer` は引き続き動きますが、任意シークのセマンティクスはアニメーション側の責任です。カスタムアニメーションは状態を mobject のコピーに置くか、`interpolate(alpha)` を副作用なしに保ってください。

## 主要ファイル

- `real_time_manim/timeline.py`：`Timeline`、`finalize`、`evaluate`、`render_at`、`frame_times`
- `real_time_manim/frames.py`：`FrameServer`、`grab`、`save_frame`
- `real_time_manim/window/play.py`：ライブの `play` ループ
