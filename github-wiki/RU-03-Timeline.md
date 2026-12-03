> [English](03-Timeline) · [简体中文](ZH-03-Timeline) · [繁體中文](TW-03-Timeline) · [日本語](JA-03-Timeline) · [한국어](KO-03-Timeline) · [हिन्दी](HI-03-Timeline) · [Español](ES-03-Timeline) · [Português](PT-03-Timeline) · [Français](FR-03-Timeline) · [Deutsch](DE-03-Timeline) · **Русский**

# 03 Timeline и адресация кадров

## Зачем таймлайн

Классический Manim ведёт `Scene.play` покадрово по настенным часам, а `Mobject` меняются на месте. Прыжок к кадру N означает перепроигрывание с нуля — из-за этого запись, предпросмотр и параллельная работа тормозят.

`Timeline` RTM представляет сцену как записи анимаций на одной глобальной временной оси:

```python
tl = Timeline(window, scene)
tl.add(FadeIn(sq), start=0.0)
tl.add(Transform(sq, circle), start=1.0)
tl.finalize()
tl.render_at(1.5)      # кадр на 1.5 с, напрямую
```

Условие: `interpolate(alpha)` должно быть **чистой функцией alpha** — `begin()` захватывает копии начала/конца, после чего любое alpha пересчитывает состояние.

## Структура данных

```text
Timeline
  _entries: [{anim, start, run_time, stateful}, ...]
  duration: start + run_time последней записи
  _prepared: True после finalize()
  _baseline: снимок авторского состояния сцены (нужен только для сдвинутых расписаний)
  _start_snapshots: состояние на begin() каждой анимации
  _frozen_windows: диапазоны [start, end) из CE freeze_current_frame
```

## finalize()

`finalize()` выполняется один раз, и порядок важен:

1. **Решить, нужен ли baseline**: если записи стартуют не все с 0 (глобальный таймлайн `FrameServer` / `jobs=N`), сначала снять полный снимок `scene.mobjects`.
2. Вызвать `begin()` записей **в порядке возрастания start**; перед каждой advance'нуть более ранние до их start, чтобы цепочка (закончилась A, началась B) видела в B конечное состояние A, а не начальное состояние сцены.
3. Записать стартовый снимок каждой анимации, чтобы seek мог вернуться в состояние «ещё не началась».
4. Разобрать семантику frozen/stepped у `Wait` и построить `_frozen_windows`.

Baseline — фикс из #122: `begin()` может вызвать `interpolate(0)` и писать в чужие mobjects; без baseline эти записи отравляют все более ранние кадры.

## evaluate(t)

`evaluate(t)` меняет только состояние сцены; рисовать он не может:

- **первый вызов / вперёд**: сцена уже несёт состояние предыдущего кадра, достаточно advance'нуть начатые записи по порядку start.
- **обратный seek / первый сдвинутый шаг**: восстановить baseline, затем вернуть «ещё не начатые» записи к их стартовым снимкам (в обратном порядке start, чтобы самая ранняя писалась последней).
- **окно заморозки**: апдейтеры не гонятся; картинка держится, но `_last_t` продолжает идти, и первый кадр после окна получает dt предыдущего.
- **апдейтеры**: `drive_animation_updaters` сначала двигает собственную копию анимации, затем интерполирует mobjects — в согласии с `Scene.update_to_time` из CE.
- **finish-хуки**: при `finish_hooks=True` записка после завершения один раз вызывает `finish()` и дальше держит конечное состояние, чтобы такие вещи, как `Blink`, не интерполировались обратно.

## render_at(t)

```text
render_at(t, readback=False)
  ├─ evaluate(t)          # изменить состояние сцены
  ├─ sync(scene)          # поставить это состояние в очередь нативных команд
  ├─ tick()               # записать command buffer, отправить, present
  └─ request_readback()   # опционально: скопировать кадр в staging до present
```

Порядок обратимым быть не может: `sync` обязан сначала поставить состояние `t`, и только `tick` его рисует. В ранней версии порядок был обратным, и обратное чтение после `render_at(t)` возвращало предыдущий кадр.

## frame_times(fps)

`Timeline.frame_times` строит список времён по **локальной кадровой сетке каждого play**:

- записи с одинаковым `start` образуют группу;
- в группе действует правило подсчёта CE (`ce_frame_count`);
- замороженные wait считают кадрами через `int()`, чтобы `round(duration*fps)` никогда не расходилось с поштучным воспроизведением.

Так номер кадра значит одно и то же в `FramePreview`, `FrameServer`, `record_mp4` и у параллельных воркеров.

## FrameServer

```python
fs = FrameServer(MyScene)      # один construct + build_timeline
fs.render_frame(1.5)           # O(1)
fs.grab(1.5)                   # рендер + обратное чтение
fs.save_frame(1.5, "f.png")
fs.close()
```

`FrameServer` по умолчанию прячет окно; `show_frame(t)` показывает. `save_frame_async` отдаёт кодирование PNG и запись на диск пулу потоков, оставляя на главном потоке только обратное чтение GPU.

## Анимации с состоянием

Перечисленное не является чистыми функциями alpha:

- аккумуляторные (`Rotate`, `Rotating`, `SpeedModifier`, `ChangeSpeed`, ...);
- анимации со своими апдейтерами;
- самодельный `interpolate_mobject`, зависящий от внешнего состояния (модульные счётчики, `Story.state(t)`, ...).

`Timeline.add` помечает их `stateful`; `strict=True` отвергает сразу. `FrameServer` всё равно работает, но семантика произвольного seek — ответственность анимации. Своим анимациям стоит держать состояние в копии mobject или обеспечивать `interpolate(alpha)` без побочных эффектов.

## Ключевые файлы

- `real_time_manim/timeline.py`: `Timeline`, `finalize`, `evaluate`, `render_at`, `frame_times`
- `real_time_manim/frames.py`: `FrameServer`, `grab`, `save_frame`
- `real_time_manim/window/play.py`: живой цикл `play`
