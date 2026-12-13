# Параметры записи и окна RTM

В RTM нет командной строки `manim`, и она не читает `config` manim: **запись** выполняется двумя функциями из `real_time_manim.record` (`fast_record_scene` — офлайн на полной скорости / `record_scene` — в реальном времени и с видимым окном), **окно, кадр и частоту кадров** задаёт `MLWindow(w, h, fps=...)`: по умолчанию 1920×1080@60, принимается любая чётная сторона 320–7680 px (площадь ≤ 33,2 Mpx) и любая целая частота 1–240 fps. На этой странице описаны собственные ключевые параметры RTM, для каждого приведён клип.

## Параметры

### `fast_record_scene(...)` (офлайн-быстрая запись)

```python
def fast_record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                      hidden=True, count_only=False, segment=None, overwrite=True,
                      cleanup=True, verbose=True, jobs=None, encoder=None,
                      crf=None, preset=None, bitrate=None, threads=None,
                      vaapi_device=None, device=None) -> dict:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `scene` | класс / экземпляр / вызываемый объект без аргументов `Scene` | —(обязательно) | запускаемая сцена. **Можно передать**: класс сцены (чаще всего), экземпляр сцены, любую функцию без аргументов (см. пример) |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | **путь к файлу** выходного `.mp4` (не шаблон каталога); подкаталоги создаются автоматически; когда одна сцена открывает несколько окон, к последующим окнам добавляется `_partN` |
| `fps` | `int \| None` | `None` → 60 | выходная частота кадров, любое целое 1–240. Она одновременно задаёт `-framerate` кодировщика и сетку кадров play; для значения вне матрицы печатается строка-подсказка, нецелое / <1 / >240 вызывают `OutputFormatError` (см. пример) |
| `hidden` | `bool` | `True` | **Можно передать** `True` (окно никогда не появляется, офлайн на полной скорости) / `False` (показывать окно во время рендеринга) |
| `count_only` | `bool` | `False` | режим проверки: только подсчёт кадров, без захвата, без рендеринга на GPU и без записи файлов |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` экспортирует **каталог BMP** по диапазону кадров (`out_path` становится каталогом) вместо одного MP4 |
| `overwrite` | `bool` | `True` | при `False` уже существующий целевой файл вызывает `FileExistsError` |
| `cleanup` | `bool` | `True` | удалять временные результаты этого запуска после записи; общие кеши `media/Tex` / `media/texts` сохраняются. `False` также сохраняет временные результаты этого запуска |
| `verbose` | `bool` | `True` | печатать ли строку прогресса для каждого окна |
| `jobs` | `int \| "auto" \| None` | `None` (`RTM_JOBS` меняет значение по умолчанию) | число worker-процессов, см. «Параллельные записи» |
| `encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device` | — | см. «Параметры кодировщика» | кодировщик и качество/битрейт; по умолчанию x264 `-crf 18 -preset fast` |

**Возвращает**: `dict` — `{"out_path": ..., "windows": [...], "files": [...], "with_audio": [...]}`; `files` — это выходные файлы, которые действительно существуют на диске (пусто при `count_only`).

**Параллельные записи** (`jobs=N`) запускают сцену в нескольких процессах. Каждому работнику всё равно приходится заново создавать mobject'ы (сцены manim не сериализуются через pickle), но дорогостоящие чистые данные можно подготовить один раз: поместить их в `@classmethod prepare()` и прочитать через `prepared()`. Родительский процесс вычисляет их один раз, а каждый работник загружает pickle.

Чтобы не передавать `jobs=` при каждом вызове, задайте переменную окружения: `export RTM_JOBS=auto` (или `RTM_JOBS=4`), и все `fast_record_scene` в этой оболочке будут ей следовать. Явный аргумент важнее, включая `jobs=1`, чтобы принудительно включить один проход при заданной переменной; неразбираемое значение игнорируется, а не роняет рендер.

Один проход использует одно ядро Python плюс кодировщик (~3 ядра на 16-ядерной машине), поэтому **разделение — единственный переключатель, задействующий больше ядер**. Измерено на сцене из 1080 кадров: 14.0 с / 3.4 ядра за один проход, 8.9 с / 8.5 ядра с `RTM_JOBS=auto`.

**Но для коротких клипов `jobs` не включайте (измерено)**: каждый worker заново импортирует модули и пересобирает сцену (около 2–4 с), а `jobs="auto"` уже заплатил за зондирование, даже если в итоге решил «не разделять» (создаёт `FrameServer` и пробегает несколько кадров для замера). Поэтому клип 4 с / 240 кадров получается наоборот медленнее:

| Конфигурация | vector | heavy | static |
| --- | --- | --- | --- |
| `jobs=None` (по умолчанию) | 13 мс/кадр | 18 мс/кадр | 9 мс/кадр |
| `jobs="auto"` | 14 | 20 | 12 |
| `jobs=4` | 16 | 19 | 15 |

Перелом наступает на клипах по 20 с: heavy в одном проходе 20,9 с → `jobs=4` 17,2 с (1,21×). Практическое правило: **< 8 с — `jobs=None`; больше 8 с — `auto`; длинные клипы или повторный рендеринг одной сцены — фиксированный `jobs=4`.**

**Параметры кодирования почти не влияют на скорость**: разница между `crf` 18 (по умолчанию) и 23 лежит в пределах шума (клип 4 с: text 3,24 против 3,07 с, heavy 4,25 против 4,41 с), `preset` по умолчанию — `fast`. Сравнивая скорость с ManimCE, берите `RTM_CRF=23`, чтобы совпасть с жёстко заданным 23 у CE, и не сравнивайте 18 у RTM с 23 у CE.

**Сравнение скорости с ManimCE**: используйте `scripts/bench/compare.py` (в каждом случае чередуя RTM→CE и беря медиану из 3 прогонов), не запускайте двумя партиями — на одном ноутбуке результаты уплывают на ±15% между партиями. `max_inflight_encoders` у CE (переменная окружения `CE_INFLIGHT`) здесь не рычаг: 1→4 по замерам ничего не меняет (vector 29→30, heavy 105→107, изображение 133→145 мс/кадр), потому что CE упирается в растеризацию на CPU, а не в кодирование. Замер на 1080p60, клип 4 с, RTM `crf=23`: vector 13 против 29 (2,2×), heavy 18 против 105 (5,8×), text 13 против 25 (1,9×), static 9 против 19 (2,1×), изображение 10 против 133 (13×), изображение+маска 9 против 236 (26×).

> Клип `jobs=N` рендерит **те же кадры**, что и один проход (`jobs=None`) — проверено покадрово на 240 и 1080 кадрах, включая сцены с updater, — но два файла `.mp4` не совпадают побайтно: каждый worker кодирует свой сегмент, а части склеиваются через `-c copy`, поэтому каждый сегмент начинается с IDR и x264 перестраивает эти кадры немного иначе. Чтобы проверить именно *рендерер*, кодируйте без потерь (`crf=0`, где реконструкция равна входу) и сравнивайте кадры; команды — в `tests/README.md`. Сцены, зависящие от побочных эффектов `finish()` отдельных анимаций, по-прежнему требуют `jobs=None`.

```python
from real_time_manim import Scene, prepared, shared_prepare

class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}      # только numpy/dicts/lists

    def construct(self):
        data = prepared()                      # None вне записи
        world = shared_prepare("world-v3", build_world)   # тоже один раз
```

`prepared()` возвращает `None`, когда сцена запускается напрямую (без рекордера), поэтому сохраните запасной вариант, если сцена должна также работать автономно. `shared_prepare(key, builder, version=...)` — небольшой межпроцессный кеш для случаев, когда перестраивать код в classmethod неудобно; увеличивайте `version`, когда меняются входные данные builder'а.

#### Пример: `scene` (класс / экземпляр / вызываемый объект без аргументов)

Одна и та же сцена записывается трижды тремя разными способами передачи: передайте класс (RTM сам создаёт экземпляр и выполняет `setup()`+`construct()`), передайте экземпляр, передайте функцию без аргументов.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class SceneFormDemo(Scene):
    TAG = "scene = class"   # способ передачи: класс / экземпляр / вызываемый объект без аргументов

    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        label = Text(self.TAG, font_size=40, color=YELLOW).to_edge(UP)   # показать текущий способ передачи на экране
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # синий квадрат
        self.add(label)   # добавить метку в сцену
        win.play(Create(sq), run_time=0.8)   # нарисовать квадрат
        win.play(sq.animate.scale(1.2), run_time=0.6)   # увеличить квадрат
        win.play(Wait(0.5))   # подождать 0,5 с
        win.close()   # закрыть окно RTM


class SceneFormInstance(SceneFormDemo):
    TAG = "scene = instance"   # та же сцена, изменена на форму экземпляра


class SceneFormCallable(SceneFormDemo):
    TAG = "scene = callable"   # та же сцена, изменена на форму вызываемого объекта без аргументов


def run_callable():
    SceneFormCallable().construct()   # форма вызываемого объекта без аргументов: функция без аргументов, выполняющая сцену до конца


if __name__ == "__main__" and ("scene_forms" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(SceneFormDemo, out_path="scene_class.mp4", verbose=True)   # класс: самая распространённая форма
    fast_record_scene(SceneFormInstance(), out_path="scene_instance.mp4", verbose=True)   # экземпляр: создайте его сами и передайте
    fast_record_scene(run_callable, out_path="scene_callable.mp4", verbose=True)   # вызываемый объект без аргументов: весь поток пишете вы
```

Что делает этот код: три подкласса лишь меняют метку на `scene = class` / `scene = instance` / `scene = callable`, а содержимое сцены полностью одинаково; затем три вызова `fast_record_scene` записывают её в трёх формах — **класс, экземпляр, вызываемый объект без аргументов**, — и три полученных клипа соответствуют трём панелям в видео.

Когда вы передаёте класс, RTM создаёт экземпляр за вас и выполняет `setup()`+`construct()`; когда вы передаёте экземпляр, запускается именно он; когда вы передаёте функцию, она просто вызывается, и то, что она выполняет, полностью зависит от функции (в примере это `SceneFormCallable().construct()`).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-scene_forms.mp4" controls width="560"></video>

> Примечание: когда вы передаёте вызываемый объект без аргументов, RTM **не** вызывает `setup()` за вас — если ваша сцена зависит от `setup()` (например, у `MovingCameraScene` рамка кадрирования создаётся в `setup()`), передайте класс/экземпляр или вызовите его сами в функции. Для повседневного использования просто передавайте класс.

#### Пример: `out_path` (путь вывода)

`out_path` — это просто «куда попадёт файл»: укажите путь к файлу напрямую, несуществующие подкаталоги создаются автоматически, и он не проходит через набор шаблонов каталогов `media_dir`.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class OutPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        label = Text("out_path = clips/demo.mp4", font_size=38,
                     color=YELLOW).to_edge(UP)   # показать выходной путь на экране
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # синий квадрат
        self.add(label)   # добавить метку в сцену
        win.play(Create(sq), run_time=0.8)   # нарисовать квадрат
        win.play(sq.animate.scale(1.2), run_time=0.6)   # увеличить квадрат
        win.play(Wait(0.5))   # подождать 0,5 с
        win.close()   # закрыть окно RTM


if __name__ == "__main__" and ("out_path" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(OutPathDemo, out_path="clips/demo.mp4", verbose=True)   # out_path задаёт путь к файлу напрямую, подкаталоги создаются автоматически
```

Что делает этот код: содержимое сцены совпадает с предыдущим примером, за исключением того, что в вызове указано `out_path="clips/demo.mp4"` — результат попадает прямо в `demo.mp4` в подкаталоге `clips/`, и `clips/` создаётся автоматически, если его нет.

Видео, встроенное на странице, — это сам этот файл (в итоге опубликованный по соглашению об именовании как `../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4`).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4" controls width="560"></video>

> Примечание:
>
> - Если `out_path` не передан, по умолчанию запись идёт в `~/Downloads/output.mp4`, и легко случайно забить каталог загрузок на рабочем столе — лучше каждый раз явно указывать путь.
> - В сцене с несколькими окнами второе окно записывает `xxx_part2.mp4`; не допускайте, чтобы это совпало с именем файла, которое вы задали сами.

#### Пример: `fps` (настраиваемая частота кадров)

Одна и та же сцена запрашивает `fps=30` и `fps=60` и записывает по одному клипу: **оба клипа выходят с запрошенной частотой** — при 30 fps это 57 кадров, при 60 fps — 114 кадров, длительность в обоих случаях 1,90 с. Сетка кадров (`ce_frame_count`) тоже строится по этой частоте, поэтому `scene.time` и ритм анимации идут за частотой кадров, а не ускоряют/замедляют клип на 60 fps.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class FpsDemo(Scene):
    FPS = 30   # запрошенная частота кадров: при 30 действительно выходит 30 fps (кадров вдвое меньше, чем при 60)

    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        label = Text("fps = %d" % self.FPS, font_size=40, color=YELLOW).to_edge(UP)   # показать запрошенную частоту кадров на экране
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # синий квадрат
        self.add(label)   # добавить метку в сцену
        win.play(Create(sq), run_time=0.8)   # нарисовать квадрат
        win.play(sq.animate.scale(1.2), run_time=0.6)   # увеличить квадрат
        win.play(Wait(0.5))   # подождать 0,5 с
        win.close()   # закрыть окно RTM


class FpsDemo60(FpsDemo):
    FPS = 60   # та же сцена, запрашивает 60 fps


if __name__ == "__main__" and ("fps" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(FpsDemo, out_path="fps_30.mp4", fps=30, verbose=True)   # fps=30: клип выходит с 30 fps (сетка кадров тоже становится 30)
    fast_record_scene(FpsDemo60, out_path="fps_60.mp4", fps=60, verbose=True)   # fps=60: та же сцена, 114 кадров
```

Что делает этот код: две записи отличаются только `fps=30` / `fps=60` в вызове (в сцене число лишь выводится на метку). Вся разница — на временной оси: у клипа на 30 fps за 1,90 с всего 57 кадров, у клипа на 60 fps — 114; на экране движение идёт с одинаковой скоростью.

30 fps (1920×1080, 57 кадров):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-30.mp4" controls width="560"></video>

60 fps (1920×1080, 114 кадров):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-60.mp4" controls width="560"></video>

> Примечание: целые значения вне матрицы (например, 75) всё равно рендерятся, печатается только одна строка `[rtm] 75 fps is outside the tested rates ...`; нецелые, <1 и >240 вызывают `OutputFormatError` и не подменяются молча на 60.

#### Пример: `count_only` / `segment` / `overwrite` / `cleanup` / `verbose` (без клипа)

Эти пять параметров меняют «записывать ли, куда записывать, перезаписывать ли, сохранять ли временный каталог, выводить ли сообщения»; содержимое картинки при этом абсолютно одинаково (видео может даже не создаваться), поэтому приведены только код и измеренный вывод, без видео. Приведённая ниже проверка находится в демонстрационном скрипте; выполните `python 05-RTM-Record-and-Window-Options.py probes`, чтобы воспроизвести её:

```python
if __name__ == "__main__" and "probes" in sys.argv[1:]:
    result = fast_record_scene(FpsDemo, out_path="probe_count.mp4", count_only=True, verbose=True)   # count_only: только подсчёт кадров, без захвата и без файла
    print("count_only return value: ", result)   # out_path возвращается как обычно, но файла на диске нет
    fast_record_scene(FpsDemo, out_path="probe_bmp", segment=(0, 30), verbose=True)   # segment: экспортировать каталог BMP по диапазону кадров, а не MP4
    fast_record_scene(FpsDemo, out_path="probe_clean.mp4", cleanup=False, verbose=True)   # cleanup=False: сохранить временные результаты этого запуска
    try:
        fast_record_scene(FpsDemo, out_path="probe_clean.mp4", overwrite=False, verbose=True)   # overwrite=False: ошибка, если целевой файл уже существует
    except FileExistsError as exc:
        print("overwrite=False error: ", exc)   # FileExistsError: целевой файл уже существует
    fast_record_scene(FpsDemo, out_path="probe_quiet.mp4", verbose=False)   # verbose=False: не печатать строки прогресса
```

Измеренный вывод (по порядку):

| Параметр | Измеренное поведение |
| --- | --- |
| `count_only=True` | выводит `[FastRecord] Count: 114 frames`, не записывает файлы; `files` в возвращаемом значении — пустой список |
| `segment=(0, 30)` | выводит `[FastRecord] BMP mode (0, 30)` и `[FastRecord] BMP: 30 frames in ...`; каталог содержит `frame_000000.bmp` ~ `frame_000029.bmp` |
| `cleanup=False` | временные результаты этого запуска остаются на месте (по умолчанию удаляются только они; общие кеши всегда сохраняются) |
| `overwrite=False` | если целевой файл уже существует, возникает `FileExistsError: target already exists: ... (pass overwrite=True to replace it)` |
| `verbose=False` | не печатает строки прогресса вроде `[record] window #1 -> ...` / `[FastRecord] ...` |

> Примечание:
>
> - `segment` экспортирует **последовательность BMP** (без сжатия, занимает много места на диске); используйте её для подключения к покадровому инструментарию; если вы хотите лишь узнать, «сколько кадров в этой анимации», используйте `count_only=True` — это самый быстрый способ.
> - Защита `overwrite=False` проверяет только существование файла и не сравнивает содержимое — она хорошо подходит для предотвращения перезаписи в пакетных скриптах.

### `record_scene(...)` (запись в реальном времени с видимым окном)

```python
def record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                 overwrite=True, cleanup=True, verbose=True, encoder=None,
                 crf=None, preset=None, bitrate=None, threads=None,
                 vaapi_device=None, device=None) -> dict:
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `scene` | класс / экземпляр / вызываемый объект без аргументов `Scene` | —(обязательно) | запускаемая сцена, три формы такие же, как у `fast_record_scene` |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | путь к выходному файлу `.mp4`, как выше |
| `fps` | `int \| None` | `None` → собственная частота окна (по умолчанию 60) | частота кадров захвата, любое целое 1–240; о непроверенной частоте предупреждает один раз |
| `overwrite` | `bool` | `True` | как у `fast_record_scene` |
| `cleanup` | `bool` | `True` | как у `fast_record_scene` |
| `verbose` | `bool` | `True` | как у `fast_record_scene` |
| `encoder` и остальные | — | см. «Параметры кодировщика» | как у `fast_record_scene` (конвейер реального времени тоже отдаёт кадры прямо в ffmpeg) |

Отличие от `fast_record_scene` только в одном: **окно должно быть видимым**; анимация воспроизводится в реальном времени, а фоновый поток во время просмотра захватывает экран (внутри это `win.start_record(...)` ... `win.stop_record()`). Это подходит для ситуаций, когда вы рендерите, показывая кому-то; для пакетного производства клипов `fast_record_scene` намного быстрее.

#### Пример: `record_scene`

Та же анимация проходит через запись в реальном времени: появляется видимое окно, воспроизведение идёт до конца по фактическому времени, а фоновый поток захватывает экран и собирает mp4.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class RecordSceneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создать окно RTM
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        label = Text("record_scene = live window", font_size=38,
                     color=YELLOW).to_edge(UP)   # запись в реальном времени: окно видимо
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # синий квадрат
        self.add(label)   # добавить метку в сцену
        win.play(Create(sq), run_time=0.8)   # нарисовать квадрат
        win.play(sq.animate.scale(1.2), run_time=0.6)   # увеличить квадрат
        win.play(Wait(0.5))   # подождать 0,5 с
        win.close()   # закрыть окно RTM


if __name__ == "__main__" and ("record_scene" in sys.argv[1:] or not sys.argv[1:]):
    record_scene(RecordSceneDemo, out_path="record_scene.mp4", fps=60, verbose=True)   # запись в реальном времени с видимым окном: показать окно и запустить в реальном времени
```

Что делает этот код: содержимое сцены прежнее (метка заменена на `record_scene = live window`), но запись идёт через `record_scene` — вы увидите, как окно действительно появляется и проигрывает анимацию до конца, консоль выводит `[Record] Recording to ... at 60 fps`, а в конце сообщает `Captured N frames in X.Xs (... fps), encoding ...`.

Тайминг выходного видео соответствует реальному воспроизведению.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-record_scene.mp4" controls width="560"></video>

> Примечание: **количество кадров при записи в реальном времени не гарантирует совпадения с офлайн-рендерингом** — оно зависит от фактического времени (включая запуск/завершение окна), а скорость захвата ограничена производительностью машины (на этой машине измеренная скорость захвата — около 6,5 кадров/с; клип пересобирается до 60fps по фактической длительности, поэтому картинка немного дёргается, но ритм правильный: 130 кадров / 2,17 с против 114 кадров / 1,90 с офлайн).
>
> Для покадрово воспроизводимого вывода используйте `fast_record_scene`.

### Параметры кодировщика (`encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`)

Обе функции записи принимают одну и ту же группу параметров кодирования; значения по умолчанию — источник всех цифр и всех клипов в документации: **x264 `-crf 18 -preset fast`**. Если не передать ни одного, команда ffmpeg остаётся побайтно прежней.

| Параметр | Переменная окружения | По умолчанию | Описание |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | любой H.264-кодировщик ffmpeg: `h264_vaapi` (встроенная/дискретная графика Linux), `h264_nvenc` (NVIDIA), `h264_qsv` (Intel QSV), `h264_videotoolbox` (macOS) |
| `crf` | `RTM_VIDEO_CRF` | `18` | качество 0–51 (меньше — лучше): CRF у x264, CQ у NVENC, QP у VAAPI, global_quality у QSV. У аппаратных кодировщиков заменяет битрейт |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | профиль скорости x264 / NVENC (`ultrafast` … `veryslow`); кодировщики без такого варианта его игнорируют |
| `bitrate` | `RTM_VIDEO_BITRATE` | аппаратное по умолчанию `12M` | задаёт битрейт вместо качества; `-bufsize` берётся как удвоенный битрейт |
| `threads` | — | выбирает кодировщик | ограничивает число потоков кодирования; при параллельном `jobs=N` вычисляется как `(cpu - jobs) / jobs` |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | первый `/dev/dri/renderD*` | узел рендеринга для `*_vaapi`; если его нет, возникает `ValueError` с советом вернуться к `libx264` |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   # аппаратное кодирование в Linux
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")   # реальное время на NVIDIA
```

Замер (встроенная графика Intel Arc, 1080p60, картинка меняется в каждом кадре): `h264_vaapi` кодирует кадр за **5,3 мс**, x264 при том же качестве — за **14,2 мс**, времени CPU в 6 раз меньше (при `crf=20` PSNR относительно источника 47 dB). Но одна сцена RTM обычно упирается сначала в рендеринг, поэтому аппаратное кодирование в основном экономит CPU и освобождает ядра для `jobs=N`; по умолчанию остаётся x264, готовые клипы и данные замеров не меняются.

> VAAPI требует установленного в системе драйвера Intel iHD (`intel-media-driver`), иначе ffmpeg сообщает `Failed to initialise VAAPI connection`. Если кодировщик недоступен, выводится ошибка самого ffmpeg (`Unknown encoder ...`) — **молчаливого отката на x264 нет**.

### macOS: VideoToolbox (по умолчанию)

Офлайн-запись в macOS **по умолчанию больше не идёт через конвейер ffmpeg**: кадры прямо на GPU передаются в VideoToolbox (AVAssetWriter), без считывания 1080p и без конвейера; скрытая запись заодно пропускает present окна (`RTM_NO_PRESENT`, в macOS включён по умолчанию). Замер на M4 (1080p60, 240 кадров, 5 прогонов):

| Сцена | CE 0.21 | RTM по умолчанию (VT) | Принудительный pipe (`RTM_MAC_VT=0`) |
| --- | ---: | ---: | ---: |
| text | 10 мс/кадр | **10** | 12 |
| static | 8 | **8** | 8 |

- **`RTM_MAC_VT=0`** возвращает конвейер x264; «Параметры кодировщика» выше действуют только на конвейер и на VT не влияют.
- **`RTM_VT_BITRATE`** (по умолчанию `12000000`) задаёт целевой битрейт медиадвижка.
- Если в сборке нет `Vulkan_VTStart` (старая dylib) или на машине нет аппаратного кодировщика, происходит **автоматический откат** на конвейер, без ошибки.
- Проверка регрессий: `python scripts/bench/mac_vt_verify.py` (frozen hold 240 кадров, совпадение framemd5 для present/no-present, побайтное совпадение pipe).

### Рабочие переключатели (диагностика / статический слой / подсказки компиляции)

Эти переключатели не входят в сигнатуры функций: их задают переменными окружения, и любое непустое значение включает их.

| Переменная окружения | По умолчанию | Действие |
| --- | --- | --- |
| `RTM_DIAGNOSTICS` | не задана | непустая: после каждого `play` печатается строка статистики (см. ниже) |
| `RTM_NO_STATIC_LAYER` | не задана (статический слой включён) | непустая: отключает статический слой, каждый кадр рисуется целиком |
| `RTM_NO_PRESENT` | включается автоматически при скрытой записи + macOS | `1` / `0` принудительно включают или отключают (в X11 и Windows по умолчанию не форсируется) |
| `RTM_WAIT_POPUP` | `1` | `0`: отключает окно ожидания компиляции формул |
| `RTM_WAIT_POPUP_DELAY` | `0.35` | сколько ждать до появления окна ожидания (секунды) |
| `RTM_WAIT_ICON` | встроенный `wait.ico` | своя иконка окна ожидания |
| `RTM_LANG` | как в системе | язык окна ожидания: `zh` / `en` / `ja` / `ko` |

#### `RTM_DIAGNOSTICS=1`: одна строка на каждый `play`

```text
[rtm] play 1: 240f 1.79s | static=on mesh=0v tex_uploads=0 post=off
```

| Поле | Значение |
| --- | --- |
| `240f` / `1.79s` | число кадров и фактическое время этого `play` |
| `static=on` / `off` | работал ли статический слой в этом отрезке |
| `mesh=0v` | наибольшее число вершин в одном пакете трёхмерной сетки за этот отрезок |
| `tex_uploads` | сколько текстур загружено заново в этом отрезке |
| `post=off` | включены ли свечение / тональная компрессия (`set_post`) |

Искать «какой отрезок медленный» удобнее всего этим: рендеринг медленный — смотрите `static`, текстуры часто меняются — `tex_uploads`, трёхмерная сцена — `mesh`.

#### Статический слой (включён по умолчанию, отключается `RTM_NO_STATIC_LAYER`)

При офлайн-скрытой записи (`fast_record_scene`, по умолчанию `hidden=True`), если для отрезка `play` можно доказать, что какая-то часть **не меняется** (нет updater, нет трёхмерной сетки, нет своей камеры / изображения камеры), RTM запекает её в одну картинку, и дальше в каждом кадре перерисовываются только движущиеся mobject'ы. `static=on` в `RTM_DIAGNOSTICS` означает, что слой работает.

**Запекается всегда отрезок «до первого движущегося корня»**: статический слой рисуется один раз как фон, поэтому статические объекты, стоящие после движущихся (например, плашка заголовка, лежащая поверх анимации), в запекание не попадают и по-прежнему рисуются в исходном порядке. Это совпадает с правилом суффикса `static_mobjects` в ManimCE. `static=off` может означать и просто отсутствие такого статического префикса.

Местный замер static (1200 квадратов + 8 меток + один вращающийся квадрат, 240 кадров): **15 мс/кадр**, а с `RTM_NO_STATIC_LAYER=1` — **70 мс/кадр**.

> Включение и выключение **не совпадают побайтно**: при сравнении кадров с кодированием без потерь (`encoder="ffv1"`) на этой машине в этой сцене различается около **0,15%** пикселей (максимальная разница около 20 уровней), и все они лежат там, где сглаженный край движущегося объекта накладывается на сглаженный край статического — статический слой сначала разрешает (resolve) статическое содержимое в одну картинку и только потом смешивает, и порядок двух этих AA-проходов не воспроизвести. ManimCE в `static_image` делает так же, поэтому это не особенность RTM. md5 файла `mp4` из-за передачи этого остатка кодировщиком отличается целиком — не используйте его как меру различий рендеринга. Для строгого воспроизведения уже существующего файла перезапишите с `RTM_NO_STATIC_LAYER=1`.

### `MLWindow(w, h, hidden, device)` (окно и кадр)

```python
def __init__(self, w=None, h=None, hidden=None, *, fps=None, device=None):
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `w` | `int \| None` | `None` → 1920 | ширина вывода (пиксели). Принимается любая чётная 320–7680; нечётная, <320, >7680 и площадь >33,2 Mpx вызывают `OutputFormatError` |
| `h` | `int \| None` | `None` → 1080 | высота вывода, как выше; `w*h` определяет `config.frame_width = frame_height * w / h` |
| `fps` | `int \| None` | `None` → 60 | частота кадров вывода, целое 1–240 (именованный параметр) |
| `hidden` | `bool \| None` | `None` → следует атрибуту класса `_hidden_default` | **Можно передать** `True` (создать как скрытое окно) / `False` / `None` (следовать значению по умолчанию). Обычно не передаётся напрямую: `fast_record_scene(hidden=...)` уже задаёт его за вас |
| `device` | `int \| str \| None` | `None` → автоматически | какую видеокарту использовать, см. «Выбор видеокарты» ниже |

#### Выбор видеокарты (`device` / `RTM_VULKAN_DEVICE`)

По умолчанию **предпочитается дискретная карта**: на машине с гибридной графикой больше не берётся молча первая из перечисления (обычно встроенная). При инициализации окно печатает фактически используемую карту:

```text
[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]
```

| Запись | Значение |
| --- | --- |
| не передано / `None` / `"auto"` | сначала `discrete`, иначе устройство с наибольшим объёмом видеопамяти |
| `0`, `1` … | номер в `vkEnumeratePhysicalDevices` |
| `"discrete"` / `"integrated"` / `"virtual"` / `"cpu"` | устройство с наибольшей видеопамятью этого типа |
| `"5080"`, `"nvidia"`, `"radeon"` | **подстрока имени устройства без учёта регистра** |

`MLWindow`, `fast_record_scene`, `record_scene` и `FrameServer` принимают `device=`, а также можно задать переменную окружения `RTM_VULKAN_DEVICE`. **Если совпадения нет, перечисляются все устройства и выдаётся ошибка** — молча другая карта не подставляется:

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   # по имени
MLWindow(1920, 1080, device=0)                          # по номеру
record_scene(MyScene, "live.mp4", device="discrete")    # по типу
```

**Характеристики вывода**: по умолчанию `1920×1080@60` (`SUPPORTED_WIDTH/HEIGHT/FPS` — это лишь значения по умолчанию, а не пределы). Запрошенные размер и частота выполняются; проверка сосредоточена в `real_time_manim/output_format.py`: чётная сторона 320–7680 px, площадь ≤ 33,2 Mpx, целая частота 1–240; допустимая комбинация вне матрицы печатает одну строку-подсказку, а нелепые значения вызывают `OutputFormatError` с указанием правила. При соотношении сторон не 16:9 `config.frame_width` следует пиксельному соотношению (`8 * w / h`), поэтому `to_edge`/`to_corner` попадают туда же, куда в ManimCE.

После создания окна `win.scene = self` привязывает к нему сцену manim, `win.play(...)` управляет воспроизведением, а `win.close()` завершает работу (когда окно **обёрнуто помощником записи**, он заодно завершает кодирование: `record._AutoRecord` выполняет `_finish_fast_record()` / `stop_record()` перед настоящим `MLWindow.close()`, см. раздел `enable_fast_record` на этой странице).

#### Пример: `w` / `h` / `hidden` (группа тесно связанных параметров)

Два клипа запрашивают разные размеры (960×540 / 1080×1080), и на выходе получаются именно эти размеры — окно больше не участвует в выборе размера вывода, а видимость влияет только на то, появится ли окно на рабочем столе. Клип 1:1 заодно показывает новое правило соотношения сторон: `frame_width` становится 8, а центрирование и положение `to_edge(UP)` совпадают с ManimCE.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class MLWindowDemo(Scene):
    SIZE = "MLWindow(1920, 1080)  hidden=True"   # параметры окна: размер + скрыто ли оно
    W, H = 960, 540   # размер окна: сколько запрошено, столько и выходит (чётная сторона, 320–7680)

    def construct(self):
        win = MLWindow(self.W, self.H)   # создать окно RTM: "w" / "h" — это именно эти два параметра
        win.scene = self   # привязать окно manim с именем "self" к окну RTM с именем "win"
        label = Text(self.SIZE, font_size=38, color=YELLOW).to_edge(UP)   # показать этот набор параметров окна на экране
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # синий квадрат
        self.add(label)   # добавить метку в сцену
        win.play(Create(sq), run_time=0.8)   # нарисовать квадрат
        win.play(sq.animate.scale(1.2), run_time=0.6)   # увеличить квадрат
        win.play(Wait(0.5))   # подождать 0,5 с
        win.close()   # закрыть окно RTM


class MLWindowBig(MLWindowDemo):
    SIZE = "MLWindow(1080, 1080)"   # переключаемся на 1:1: ширина кадра по пиксельному соотношению становится 8 (frame_width = 8 * w / h)
    W, H = 1080, 1080   # квадратный вывод: to_edge(UP) / центрирование по-прежнему совпадают с ManimCE


if __name__ == "__main__" and ("mlwindow" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(MLWindowDemo, out_path="mlwin_small.mp4", hidden=True, verbose=True)   # hidden=True: окно никогда не появляется (так делайте для любого размера, который не влезает на экран)
    fast_record_scene(MLWindowBig, out_path="mlwin_big.mp4", hidden=True, verbose=True)   # вывод 1:1: положение центрированных элементов определяет frame_width
```

Что делает этот код: `MLWindowDemo` запрашивает `MLWindow(1920, 1080)`, `MLWindowBig` — `MLWindow(1080, 1080)`; обе записи идут с `hidden=True` (офлайн на полной скорости, без окна), а метка выводит на картинку запрошенный размер.

960×540 (16:9):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-540.mp4" controls width="560"></video>

1080×1080 (1:1, `frame_width` = 8):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-1080.mp4" controls width="560"></video>

> Примечание:
>
> - Размер видимого окна (`hidden=False`) определяет оконный менеджер: размер, который не влезает на экран, он перепишет, а запись отмасштабирует обратно к запрошенному размеру по фактическому drawable; для точных больших размеров используйте `hidden=True`.
> - При `hidden=False` окно забирает фокус и автоматически закрывается после записи.

### `MLWindow.set_post(...)` (bloom / tonemap)

```python
def set_post(self, enabled=True, *, bloom=None, threshold=None, knee=None,
             exposure=None, radius=None, tonemap=None)
```

Включает нативный пост-проход для этого окна. Все параметры необязательны; опущенный параметр сохраняет текущее значение.

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `enabled` | `bool` | `True` | `False` пропускает копирование и все пост-проходы; картинка тогда точно соответствует пути без пост-обработки |
| `bloom` | `float` | `0.6` | насколько добавляется размытое свечение (`0` отключает свечение) |
| `threshold` | `float` | `0.82` | порог яркости, выше которого пиксель участвует в проходе ярких участков |
| `knee` | `float` | `0.12` | ширина мягкого перехода вокруг `threshold` |
| `exposure` | `float` | `1.0` | множитель перед тональной кривой |
| `radius` | `float` | `1.6` | радиус размытия в текселях половинного разрешения |
| `tonemap` | `str` | `"none"` | `"none"`, `"aces"` или `"reinhard"` |

```python
class BloomDemo(Scene):
    def construct(self):
        win = MLWindow()
        win.scene = self
        win.set_post(bloom=0.9, threshold=0.65, tonemap="aces")
        self.add(Circle(radius=1.2, color=WHITE, fill_opacity=1, stroke_width=0))
        win.play(Wait(1.0))
        win.close()
```

Примечания:

- Проход выполняется после разрешения сцены и перед чтением/показом, поэтому `win.screenshot(...)`, `fast_record_scene` и `record_scene` все включают его.
- `set_post(bloom=0, tonemap="none")` попиксельно идентичен отключённой пост-обработке.
- `tonemap="aces"` — это настоящая цветокоррекция (белый 255 становится ~204, а средние тона поднимаются). Компенсируйте через `exposure`, если используете его на уже яркой сцене; `"none"` оставляет базовое изображение нетронутым и только добавляет свечение.
- Стоимость — одно копирование в полном разрешении плюс проходы в разрешении 1/4; по измерениям при 1080p она остаётся в пределах шума времени кадра.
- Без кода: `RTM_POST=1` (или `RTM_POST=aces`) включает это для каждого окна; `RTM_POST_BLOOM`, `RTM_POST_THRESHOLD`, `RTM_POST_KNEE`, `RTM_POST_EXPOSURE`, `RTM_POST_RADIUS` и `RTM_POST_TONEMAP` переопределяют значения.

### `MLWindow.enable_fast_record(...)` (низкоуровневая точка входа записи)

```python
def enable_fast_record(self, path, fps=None, segment=None, hidden=True,
                       count_only=False, encoder=None, crf=None, preset=None,
                       bitrate=None, threads=None, vaapi_device=None):
```

| Параметр | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `path` | `str` | —(обязательно) | выходной путь MP4 (режим канала), или каталог BMP-кадров в режиме `segment` |
| `fps` | `int \| None` | `None` → 60 | частота кадров; целое 1–240, для значения вне матрицы печатается строка-подсказка |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` → режим каталога BMP |
| `hidden` | `bool` | `True` | скрыть окно (в win32 — `ShowWindow(SW_HIDE)`) |
| `count_only` | `bool` | `False` | только подсчёт кадров: без захвата и без рендеринга на GPU |

Внутри `fast_record_scene` именно это вызывается после создания `MLWindow`; **завершение кодирования выполняет `close`, обёрнутый `record._AutoRecord`, который устанавливается `fast_record_scene` / `record_scene`: сначала вызывается `_finish_fast_record()` (или `stop_record()`), а затем выполняется настоящий `MLWindow.close()`** (`record.py:181-186`, `window/recording.py:217-221`).

Для повседневного использования достаточно `fast_record_scene`; используйте этот уровень, только когда нужно напрямую управлять окном. Низкоуровневый аналог записи в реальном времени — `win.start_record(path, fps=60)` ... `win.stop_record()` (именно эту пару использует `record_scene`).

В этом разделе нет клипа: каждый его параметр совпадает по имени и смыслу с `fast_record_scene`, а эффект на экране показан в соответствующих примерах выше.

> Примечание: при использовании этого уровня напрямую вы отвечаете за завершение — сам `MLWindow.close()` **не выполняет завершение кодирования записи**, и **ручной вызов `enable_fast_record(...)` + `win.close()` не завершает работу**; необходимо вызвать внутренний `win._finish_fast_record()` (внутренний API, в обычных сценах не нужен). Если забыть это (при работе через `fast_record_scene` это означает забыть `win.close()`), канал ffmpeg не закрывается, и видео получается неполным или не существует.
>
> Кроме того, имена BMP-файлов, записываемых в режиме `segment`, начинаются с `frame_000000.bmp`; сортируйте их по необходимости.

**Итог**: для получения клипа нужны три вещи — передать сцену в `fast_record_scene` (или в `record_scene`, если нужно видимое окно), указать файл в `out_path`, а формат (ширину, высоту, частоту кадров) задать через `MLWindow(w, h, fps=...)` или через `width=/height=/fps=` функций записи; все остальные привычки из `config`/командной строки нужно оставить.

Цвет фона — единственный подключённый ключ config, см. [01-Качество-и-вывод](01-Качество-и-вывод.md).

Состояние клипов: `scene_forms` 342 кадра / 5,70 с, `out_path` 114 кадров / 1,90 с, `fps-30` 57 кадров / 1,90 с (30 fps), `fps-60` 114 кадров / 1,90 с, `mlwindow-540` и `mlwindow-1080` по 114 кадров / 1,90 с; `record_scene` 130 кадров / 2,17 с. Картинка двух клипов с разной частотой совпадает покадрово и различается только числом кадров — именно это доказывает, что частота кадров действительно применяется.

---

См. также: [01-Качество-и-вывод](01-Качество-и-вывод.md) | [03-Пути-и-окна](03-Пути-и-окна.md) | [04-Шпаргалка-по-CLI-ManimCE-не-поддерживается-в-RTM](04-Шпаргалка-по-CLI-ManimCE-не-поддерживается-в-RTM.md)
