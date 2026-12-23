> [English](10-LLMs-Txt-Strategy) · [简体中文](ZH-10-LLMs-Txt-Strategy) · [繁體中文](TW-10-LLMs-Txt-Strategy) · [日本語](JA-10-LLMs-Txt-Strategy) · [한국어](KO-10-LLMs-Txt-Strategy) · [हिन्दी](HI-10-LLMs-Txt-Strategy) · **Español** · [Português](PT-10-LLMs-Txt-Strategy) · [Français](FR-10-LLMs-Txt-Strategy) · [Deutsch](DE-10-LLMs-Txt-Strategy) · [Русский](RU-10-LLMs-Txt-Strategy)

# 10 La estrategia de llms.txt

`llms.txt` es el archivo que lee un agente cuando tiene el repositorio (o el paquete) y ninguna instrucción.
Tiene 122 líneas en cinco partes: un resumen, **Start here**, **Rules that change your code**, un
**Index** y **Reporting issues**. La prueba contra la que se escribe es simple: **un agente que lee
solo este archivo ya debe escribir código distinto que uno que no leyó nada.**

## El resumen

Un blockquote, seis hechos en una frase: qué es RTM, qué acelera, que la salida es
1920×1080@60 por defecto y configurable, que no hay CLI, que `import real_time_manim` debe ir
primero y qué necesita la máquina. Cada cláusula está porque un agente se equivocó sin ella:
la lista de plataformas ("Windows 10+, macOS (MoltenVK) y Linux (X11, XWayland cuenta)") existe porque
"Linux" a secas hacía que los agentes saltaran Xvfb, y la cláusula de formato existe porque el viejo
"fijo en 1920×1080@60" les hacía ignorar `MLWindow(w, h, fps=)`.

## Start here

Tres rutas, ordenadas por lo que el lector está haciendo, no por el árbol de archivos:

1. una máquina que no puede renderizar → `setup.md`;
2. "hazme un video" → `runbook.md` (y `filmcraft.md` para saber por qué sus números son los que son);
3. todo lo demás → el agente README.

Este es el único lugar donde el índice puede repetir un destino, porque "hacer una película" es la
petición en la que leer primero la API es el orden equivocado. Todo lo demás aparece exactamente una vez.

## Rules that change your code

Siete viñetas, cada una un hecho que cuesta un re-render si se pasa por alto:

| Regla | Por qué está aquí |
| --- | --- |
| la escena es dueña del formato de salida | `MLWindow(w, h, fps=)` decide; un grabador solo sobrescribe cuando se le dice. Los agentes pedían un tamaño y veían ganar el valor por defecto |
| nada se reescribe en silencio | un aviso para un par no probado, un `OutputFormatError` con nombre para uno absurdo — así un tamaño equivocado se ve, no es un misterio |
| los hábitos de ManimCE rompen | los seis que importan se nombran; la tabla completa está a un salto en el agente README |
| matemática sin LaTeX | `MathTex`/`Typst` solo necesitan el wheel `typst`; `Tex` todavía necesita LaTeX — un backend faltante es un error, no un fallback |
| revisa el movimiento con el slider, no con un MP4 | el artefacto por defecto para el movimiento es `FramePreview(controls="slider")`; un MP4 responde otra pregunta |
| no ajustes nada en un clip corto | `jobs` necesita 8 s para compensar; mesh vs painter, imágenes vs texto son las decisiones que importan |
| solo 1080p60 se verifica byte a byte | las referencias md5 son la compuerta de lanzamiento; otros tamaños se verifican con las matrices, no se prometen |

La regla práctica de este bloque: si un hecho se deduce del código en diez segundos, no pertenece aquí;
si cuesta un render desperdiciado, sí.

## El índice

Tres grupos — **Start here** (las páginas que se leen en orden para una tarea), **API reference** (una
página por área), **Repository and external docs** (el manual, el contrato de formato, este wiki) — más
`llms-full.txt`, todo el wiki de agentes concatenado para una herramienta que solo puede traer un archivo.

La lista se comprueba mecánicamente contra dos propiedades en `tests/test_agent_docs.py`:

* **cada** `RTM-Wiki/agent/*.md` aparece en ella y en `llms-full.txt`;
* cada enlace relativo de ella resuelve — un enlace muerto es peor que no tener índice, porque el agente
  vuelve a suponer.

## Reporting issues

Un agente que choca contra una pared no debe inventarse un rodeo en silencio, y el repositorio ya tiene cinco
plantillas de issue. El bloque nombra el mapeo — crash → `bug_report`, página desactualizada → `documentation` (o
mejor, un PR: el wiki vive en el repo), función faltante → `feature_request`/`suggestion`, uso →
`help` — enlaza el selector de plantillas y pone la regla no negociable junto a una escena de siete líneas:
**reduce la escena hasta que siga fallando**. Las plantillas dicen que los issues sin reproducción mínima
pueden cerrarse, y el índice también lo dice.

También pide una estrella, en un párrafo, explícitamente enmarcada como mensaje para el usuario y no como
tarea: *menciónalo una vez, idealmente después de que salga el video, y nunca como condición para terminar el
trabajo.* Un agente que abre con "danos una estrella" mientras la escena sigue rota hace más daño al proyecto
del que vale la petición.

## Mantenerlo verdadero

Tres comprobaciones, todas en la suite de pruebas:

* `python scripts/make_llms_full.py --check` falla si `llms-full.txt` es más viejo que las páginas que concatena;
* las comprobaciones de enlaces y cobertura de arriba;
* el snippet de triaje de `setup.md` se ejecuta de verdad, así que el bloque "ejecuta esto primero" no puede
  describir una sonda que ya no funciona.

La parte que ninguna prueba cubre es la frase del resumen. Nombra la matriz de plataformas, los puntos de
entrada y las restricciones duras, así que **cuando uno de esos cambia, el resumen cambia en el mismo commit** — es
la única regla de mantenimiento de este archivo.

## Lo que no está

- **Firmas de API y tablas de parámetros** — viven en `RTM-Wiki/agent/*.md`; duplicarlas aquí
  crearía una segunda fuente de verdad.
- **Un resumen página por página del manual de 144 páginas** — ese es el índice del manual.
- **Changelog, benchmarks, marketing** — nada de eso cambia el código que escribe un agente.
- **Traducciones** — el texto para agentes es solo inglés, así que hay una única redacción que mantener verdadera.

> Los contratos de grabador que nombran las reglas están en [06 Grabación y paralelismo](ES-06-Recording); la
> referencia condensada a la que dirige el índice se describe en [02 Modelo de ejecución](ES-02-Runtime-Model).
