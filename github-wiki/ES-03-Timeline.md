> [English](03-Timeline) · [简体中文](ZH-03-Timeline) · [繁體中文](TW-03-Timeline) · [日本語](JA-03-Timeline) · [한국어](KO-03-Timeline) · [हिन्दी](HI-03-Timeline) · **Español** · [Português](PT-03-Timeline) · [Français](FR-03-Timeline) · [Deutsch](DE-03-Timeline) · [Русский](RU-03-Timeline)

# 03 Timeline y direccionamiento de fotogramas

## Por qué un timeline

El Manim tradicional avanza `Scene.play` fotograma a fotograma contra el reloj real mientras los `Mobject` mutan en su lugar. Saltar al fotograma N significa reproducir desde 0, y eso hace lentas la grabación, la vista previa y el trabajo paralelo.

El `Timeline` de RTM representa la escena como entradas de animación sobre un único eje temporal global:

```python
tl = Timeline(window, scene)
tl.add(FadeIn(sq), start=0.0)
tl.add(Transform(sq, circle), start=1.0)
tl.finalize()
tl.render_at(1.5)      # el fotograma de los 1.5 s, directo
```

Requiere que `interpolate(alpha)` sea una **función pura de alpha**: `begin()` captura copias de inicio/fin y después cualquier alpha puede recalcular el estado.

## Estructura de datos

```text
Timeline
  _entries: [{anim, start, run_time, stateful}, ...]
  duration: start + run_time de la última entrada
  _prepared: True después de finalize()
  _baseline: instantánea del estado escrito de la escena (solo hace falta en schedules escalonados)
  _start_snapshots: estado al begin() de cada animación
  _frozen_windows: rangos [start, end) del freeze_current_frame de CE
```

## finalize()

`finalize()` corre una vez, y el orden importa:

1. **Decidir si hace falta baseline**: si las entradas no arrancan todas en 0 (el timeline global de `FrameServer` / `jobs=N`), primero se toma una instantánea completa de `scene.mobjects`.
2. `begin()` de las entradas **en orden ascendente de start**; antes de cada una, las anteriores se adelantan hasta su start, así las animaciones encadenadas (termina A, empieza B) ven el estado final de A y no el estado inicial de la escena.
3. Registrar el snapshot inicial de cada animación, para que un seek pueda volver al estado "todavía no empezó".
4. Resolver la semántica frozen/stepped de `Wait` y construir `_frozen_windows`.

El baseline es la corrección del #122: `begin()` puede llamar a `interpolate(0)` y escribir mobjects que no le pertenecen; sin baseline, esas escrituras contaminan todos los fotogramas anteriores.

## evaluate(t)

`evaluate(t)` solo cambia el estado de la escena; nunca dibuja:

- **Primera vez / hacia adelante**: la escena ya trae el estado del fotograma previo, basta con avanzar en orden de inicio las entradas que empezaron.
- **Seek hacia atrás / primer paso escalonado**: restaurar el baseline y luego devolver las entradas "sin empezar" a sus snapshots iniciales (en orden descendente de inicio, para que la más antigua se escriba al final).
- **Ventana congelada**: no se manejan updaters; la imagen se mantiene, pero `_last_t` sigue avanzando y el primer fotograma tras la ventana recibe el dt anterior.
- **Updaters**: `drive_animation_updaters` avanza primero la copia propia de la animación y después interpola los mobjects, igual que `Scene.update_to_time` de CE.
- **Hooks de finish**: con `finish_hooks=True`, una entrada ejecuta `finish()` una vez al terminar y conserva su estado final, para que cosas como `Blink` no vuelvan a interpolarse hacia atrás.

## render_at(t)

```text
render_at(t, readback=False)
  ├─ evaluate(t)          # cambia el estado de la escena
  ├─ sync(scene)          # encola ese estado como comandos nativos
  ├─ tick()               # registra el command buffer, somete, presenta
  └─ request_readback()   # opcional: copia este fotograma a staging antes de presentar
```

El orden no puede invertirse: `sync` tiene que encolar el estado de `t` antes de que `tick` lo dibuje. Una versión temprana los tenía al revés y la lectura posterior a `render_at(t)` devolvía el fotograma anterior.

## frame_times(fps)

`Timeline.frame_times` construye la lista de tiempos desde **la retícula de fotogramas local de cada play**:

- las entradas con el mismo `start` forman un grupo;
- cada grupo usa la regla de conteo de CE (`ce_frame_count`);
- los waits congelados cuentan con `int()`, para que `round(duration*fps)` no pueda discrepar del playback de un solo fotograma.

Así un índice de fotograma significa lo mismo en `FramePreview`, `FrameServer`, `record_mp4` y en los workers paralelos.

## FrameServer

```python
fs = FrameServer(MyScene)      # un construct + build_timeline
fs.render_frame(1.5)           # O(1)
fs.grab(1.5)                   # render + lectura de vuelta
fs.save_frame(1.5, "f.png")
fs.close()
```

`FrameServer` oculta la ventana por defecto; `show_frame(t)` la muestra. `save_frame_async` mueve la codificación/escritura PNG a un pool de hilos, dejando en el hilo principal solo la lectura de vuelta de GPU.

## Animaciones con estado

Las siguientes no son funciones puras de alpha:

- acumulativas (`Rotate`, `Rotating`, `SpeedModifier`, `ChangeSpeed`, ...);
- las que traen sus propios updaters;
- `interpolate_mobject` a medida que dependen de estado externo (contadores de módulo, `Story.state(t)`, ...).

`Timeline.add` las marca `stateful`; `strict=True` las rechaza de plano. `FrameServer` sigue funcionando, pero la semántica de un seek arbitrario queda a cargo de la animación. Las animaciones propias deberían guardar el estado en una copia del mobject o mantener `interpolate(alpha)` sin efectos secundarios.

## Archivos clave

- `real_time_manim/timeline.py`: `Timeline`, `finalize`, `evaluate`, `render_at`, `frame_times`
- `real_time_manim/frames.py`: `FrameServer`, `grab`, `save_frame`
- `real_time_manim/window/play.py`: el bucle `play` en vivo
