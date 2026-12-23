> [English](06-Recording) · [简体中文](ZH-06-Recording) · [繁體中文](TW-06-Recording) · [日本語](JA-06-Recording) · [한국어](KO-06-Recording) · [हिन्दी](HI-06-Recording) · [Español](ES-06-Recording) · [Português](PT-06-Recording) · [Français](FR-06-Recording) · [Deutsch](DE-06-Recording) · **Русский**

# 06 Запись и параллелизм

## Три пути записи

| Точка входа | Окно | Источник кадров | Для чего |
| --- | --- | --- | --- |
| `fast_record_scene` | скрытое | обратное чтение GPU по кадрам → pipe ffmpeg | быстрее всего, пакетные рендеры |
| `record_scene` | видимое | поток рендера сэмплирует предъявленный кадр | смотреть / интерактив |
| `FrameServer` + `save_frame` | скрытое | `render_at(t)` по требованию + PNG | статичные кадры, миниатюры, раскадровки |

Все три разделяют `sync → paint → tick`, поэтому вывод идентичен.

## Поток fast_record_scene

```text
fast_record_scene(SceneCls, out.mp4)
  ├─ scene_lifecycle(scene)        # setup/construct/tear_down
  │    └─ construct() создаёт MLWindow
  ├─ _AutoRecord обёртывает close()
  ├─ enable_fast_record(out, fps, hidden)
  ├─ _run_timeline(...)            # на каждый кадр evaluate + sync + tick
  │    └─ обратное чтение каждого кадра → stdin ffmpeg
  └─ close() → _finish_fast_record() → ffmpeg завершается
```

`fast_record_scene` берёт число кадров из `Timeline.frame_times(fps)`, а не из `round(duration*fps)`, поэтому границы play совпадают с поштучным воспроизведением.

`count_only=True` строит и замеряет сцену без записи файла; `segment=(start, end)` экспортирует каталог BMP вместо MP4.

## Pipe ffmpeg

- запись открывает подпроцесс ffmpeg и пишет пиксели из staging-буфера прямо в его stdin;
- fast record читает BGRA-пиксели через общий zero-copy readback-ring в Windows/Linux; macOS по умолчанию использует VideoToolbox (`RTM_MAC_VT=0` включает x264 pipe), а скрытая запись по умолчанию пропускает present (`RTM_NO_PRESENT=0` отключает); старый путь BGR24/BMP — только fallback;
- аргументы кодировщика лежат в `window/recording.py::fast_pipe_ffmpeg_args`;
- аппаратные кодировщики включаются явно: `encoder=` / `RTM_VIDEO_ENCODER` (`h264_nvenc`, `h264_qsv`, `h264_vaapi`, `h264_videotoolbox`); настройка через `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`;
- `ffmpeg` обязан быть в `PATH`, иначе ошибка явная.

`_finish_fast_record` закрывает stdin и ждёт выхода кодировщика; порядок `close()` гарантирует, что кодирование закончится до разборки Vulkan.

## FrameServer

```python
fs = FrameServer(MyScene)       # один construct + build_timeline
fs.render_frame(t)              # O(1)
fs.grab(t)                      # рендер + обратное чтение
fs.save_frame(t, "f.png")
fs.save_frame_async(t, "f.png") # кодирование/запись PNG в пуле потоков
fs.flush()
fs.close()
```

- окно по умолчанию скрыто;
- `render_at` рендерит один кадр, не завися от предыдущего;
- `save_frame_async` использует ограниченную очередь плюс пул потоков, на главном потоке остаётся только обратное чтение GPU.

## Параллелизм jobs=N

### Планирование

```text
_parallel_plan(scene, jobs)
  ├─ _scene_token()              # только импортируемые классы Scene
  ├─ разведка FrameServer(scene)   # один construct, читаем n_frames
  ├─ проверить, что окно одно
  └─ вернуть {jobs, scene_ref, n_frames}
```

`jobs` действует только на скрытые окна без `count_only` и без `segment`; экземпляры, лямбды и классы, определённые внутри функций, откатываются к одному процессу.

### Резка на блоки

`_record_worker.frame_block(n_frames, jobs, index)` режет диапазон кадров на сплошные блоки: первые `n_frames % jobs` воркеров получают по лишнему кадру, и склейка даёт ровно полную последовательность.

Каждый воркер:

1. импортирует сцену в своём процессе;
2. создаёт своё скрытое `MLWindow`;
3. прогоняет `construct()` заново через `FrameServer(scene)`;
4. рендерит только свой диапазон кадров;
5. пишет `seg_XXX.mp4`;
6. родитель склеивает сегменты без потерь через ffmpeg concat.

### Общий prepare

Пересобирать mobjects каждому воркеру всё равно придётся (они не pickle'ятся), но дорогое чистое вычисление данных можно сделать один раз:

```python
class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}   # picklable

    def construct(self):
        data = prepared()                   # посчитано в родителе, здесь только загрузка
        grid = shared_prepare("grid-v2", build_grid)
```

- родитель один раз выполняет `prepare()` и пишет pickle;
- воркеры загружают через `prepared()`;
- `shared_prepare(key, builder, version=...)` — универсальный дисковый кеш с межпроцессной блокировкой;
- `RTM_PREPARE_DIR` может указывать на постоянный кеш.

## Звук и субтитры

Воркеры складывают реплики `add_sound` и записи `play(subcaption=...)` в `.sounds.json` / `.subcaptions.json`; родитель после склейки мультиплексирует звук и делает SRT.

## Ограничения записи

- одно `MLWindow` на процесс; параллелизм — это несколько процессов, а не несколько окон.
- воркеры `jobs=N` не вызывают `finish()` / `clean_up_from_scene()` анимаций; сцена, зависящая от этих побочных эффектов, требует `jobs=None`.
- fast record учитывает запрошенные `width=`/`height=`/`fps=`; по умолчанию 1920×1080 при 60 fps.
- `cleanup=True` удаляет только временный вывод этого запуска и никогда не трогает общие кеши `media/Tex` / `media/texts`.

## Ключевые файлы

- `real_time_manim/record.py`: `fast_record_scene`, `record_scene`, `_parallel_plan`, `_fast_record_parallel`
- `real_time_manim/_record_worker.py`: блоки кадров и кодирование на воркер
- `real_time_manim/prepare.py`: `prepared`, `shared_prepare`
- `real_time_manim/window/recording.py`: pipe ffmpeg, `_AutoRecord`
