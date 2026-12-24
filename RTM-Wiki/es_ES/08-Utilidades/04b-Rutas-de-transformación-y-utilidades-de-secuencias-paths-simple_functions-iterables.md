# Rutas de transformación y utilidades de secuencias: paths, simple_functions, iterables

Tres pequeños módulos de utilidades: trayectorias de transformación, funciones matemáticas sencillas y manejo de secuencias; todos disponibles mediante `from manim import ...` salvo que se indique lo contrario. RTM reutiliza directamente la implementación de manim: el hook `path_func` de `Transform` y las operaciones de secuencia de numpy son idénticas bit a bit. Los dos ejemplos de esta página demuestran las tres trayectorias de `path_along_arc` y los bordes cerrados de `adjacent_pairs` + los valores de tres funciones matemáticas sencillas; todos se han renderizado en RTM.

## `path_along_arc` — transformar a lo largo de un arco (`utils/paths.py`)

```python
path_along_arc(arc_angle: float, axis: Vector3DLike = OUT) -> PathFuncType
```

Para `Transform(m1, m2, path_func=...)`: hace que cada punto viaje a lo largo de un arco, girando `arc_angle` radianes para alcanzar el final (alrededor de `axis`). `arc_angle=TAU/2` es media vuelta, `-TAU/2` la inversa; `|arc_angle| < 0.01` degenera automáticamente a una trayectoria recta.

| Parámetro | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `arc_angle` | `float` | obligatorio | ángulo que barre cada punto (radianes, puede ser negativo) |
| `axis` | `Vector3DLike` | `OUT` | eje de rotación |

> **Devuelve**: `PathFuncType` con la firma `(start_points, end_points, alpha) -> points`; se pasa directamente a `Transform(..., path_func=...)`.

#### Ejemplo: tres trayectorias de transformación de la misma cuerda

Tres carriles tienen puntos de inicio y fin idénticos (la misma cuerda) y parten juntos: el carril superior `path_along_arc(-TAU / 2)` se abomba por encima de la cuerda, el carril central es una trayectoria recta por defecto y el carril inferior `path_along_arc(TAU / 2)` se abomba por debajo; el arco de media vuelta es exactamente un semicírculo con la cuerda como diámetro.

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathArcDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04b-path_along_arc", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        xs0, xs1 = -1.8, 1.8   #x de inicio y fin compartida de los tres carriles (misma longitud de cuerda)
        lanes = [
            (1.1, GREEN, "path_along_arc(-TAU/2)", -TAU / 2),   #superior: media vuelta en sentido inverso (el arco se abomba hacia arriba)
            (-0.2, BLUE, "straight (default)", None),   #central: trayectoria recta por defecto
            (-1.4, RED, "path_along_arc(TAU/2)", TAU / 2),   #inferior: media vuelta hacia delante (el arco se abomba hacia abajo)
        ]
        movers = []
        for y, c, nm, arc in lanes:
            track = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            track.set_stroke(opacity=0.3)   #cuerda (línea recta de referencia, translúcida)
            lab = Text(nm, font_size=16, color=c).next_to(track, UP, buff=0.15)   #nombre del carril sobre la pista
            s0 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs0, y, 0])   #anillo de inicio
            s1 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs1, y, 0])   #anillo de fin
            dot = Dot([xs0, y, 0], radius=0.14, color=c)   #punto de salida
            target = Dot([xs1, y, 0], radius=0.14, color=c)   #punto objetivo al final
            win.play(FadeIn(VGroup(track, lab, s0, s1)), run_time=0.9)   #posiciones de los carriles primero
            movers.append((dot, target, arc))
        win.play(FadeIn(VGroup(*[m for m, _, _ in movers])), run_time=0.8)   #los tres puntos toman posición
        win.play(*[Transform(m, t, path_func=path_along_arc(a) if a else None,
                             run_time=2.5)
                   for m, t, a in movers])   #una cuerda × tres path_funcs que comienzan juntos
        note = Text("Transform(..., path_func=path_along_arc(arc))",
                    font_size=18, color=YELLOW).to_edge(DOWN)   #nota inferior
        win.play(FadeIn(note), run_time=0.8)   #la nota aparece con fundido
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: la cuerda translúcida gris de cada carril es la referencia de «distancia en línea recta», y tres puntos de colores realizan simultáneamente una `Transform` al mismo punto final; solo difiere `path_func`. Los puntos verde y rojo se abomban como semicírculos en lados opuestos de la cuerda (`±TAU/2` son exactamente semicírculos con diámetro igual a la cuerda), mientras que el punto azul va en línea recta por defecto. Si se toma cualquier fotograma intermedio, se ven los tres puntos en trayectorias completamente distintas.

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-paths.mp4" controls width="560"></video>

> Nota:
>
> - El arco de `path_along_arc` es **un arco barrido alrededor del punto medio entre inicio y fin**; en `±π` es un semicírculo con la cuerda como diámetro, y la «altura de abombamiento» del arco es igual a la mitad de la longitud de la cuerda; una cuerda demasiado larga saca el arco de la pantalla, así que deje suficiente espacio al encuadrar.
> - Con ángulos pequeños (`< 0.01`) degenera automáticamente a una línea recta y no vibrará por problemas numéricos.

## Otras funciones de trayectoria (`utils/paths.py`)

| Firma | Significado |
| --- | --- |
| `straight_path() -> PathFuncType` | trayectoria recta (comportamiento predeterminado de `Transform`) |
| `clockwise_path() -> PathFuncType` | semicírculo en sentido horario (= `path_along_arc(-π)`) |
| `counterclockwise_path() -> PathFuncType` | semicírculo en sentido antihorario (= `path_along_arc(π)`) |
| `path_along_circles(arc_angle, circles_centers, axis=OUT)` | cada punto gira alrededor de su **propio** centro (no está en el nivel superior; requiere `real_time_manim.manim.utils.paths.path_along_circles`) |
| `spiral_path(angle, axis=OUT)` | trayectoria en espiral que gira mientras converge al punto final (no está en el nivel superior; requiere `real_time_manim.manim.utils.paths.spiral_path`) |
| `STRAIGHT_PATH_THRESHOLD = 0.01` | los ángulos por debajo de este valor degeneran automáticamente a una trayectoria recta (no está en el nivel superior) |

## `iterables` — utilidades de secuencia

> Las entradas marcadas con ⚙ necesitan `from real_time_manim.manim.utils.iterables import ...` (ruta profunda; los alias de RTM resuelven al mismo módulo incluido); el resto están disponibles mediante `from real_time_manim import ...`.

| Firma | Frecuencia | Significado |
| --- | --- | --- |
| `listify(obj) -> list` | 🟡 | conversión inteligente a lista: una cadena se convierte en `[str]`, un iterable en `list(...)` y cualquier otra cosa en `[obj]` |
| `tuplify(obj) -> tuple` | ⚪ | lo mismo, a tupla |
| `adjacent_pairs(objects)` | 🟡 | pares adyacentes circulares: `[1,2,3,4] → (1,2),(2,3),(3,4),(4,1)` (común para dibujar los bordes de un polígono) |
| `adjacent_n_tuples(objects, n)` | ⚪ | tuplas circulares de longitud `n` (generalización de `adjacent_pairs`) |
| `remove_nones(sequence) -> list` | 🟡 | elimina todos los elementos «falsy» (`None`, `""`, `0`, `False`, …) |
| `list_update(l1, l2) -> list` | 🟡 | fusión con deduplicación, **preservando el orden de l2** |
| `list_difference_update(l1, l2) -> list` | 🟡 | elementos de `l1` que no están en `l2` |
| `concatenate_lists(*list_of_lists) -> list` | 🟡 | aplanar varias listas en una |
| `remove_list_redundancies(lst) -> list` | 🟡 | deduplicación que conserva la **última** aparición (ordenada por la última posición); reemplaza `list(set(...))` |
| `make_even(i1, i2) -> tuple[list, list]` | ⚪ | rellena la más corta **repitiendo elementos anteriores** para igualar la longitud |
| `make_even_by_cycling(i1, i2) -> tuple[list, list]` | ⚪ | lo mismo, pero rellenando mediante **ciclos** |
| `all_elements_are_instances(iterable, Class) -> bool` | ⚪ | si todos los elementos son de un tipo |
| `stretch_array_to_length(nparray, length)` | ⚪ | remuestrea por índices un array a una longitud objetivo |
| ⚙ `batch_by_property(items, property_func)` | ⚪ | divide una secuencia en lotes contiguos con la misma propiedad |
| ⚙ `resize_array(nparray, length)` | ⚪ | rellena/trunca cíclicamente hasta una longitud |
| ⚙ `resize_preserving_order(nparray, length)` | ⚪ | redimensiona duplicando elementos (preservando el orden) |
| ⚙ `resize_with_interpolation(nparray, length)` | ⚪ | redimensiona mediante interpolación lineal |
| ⚙ `uniq_chain(*args)` | ⚪ | generador: produce todos los elementos deduplicados en el orden dado |
| ⚙ `hash_obj(obj) -> int` | ⚪ | hash para contenedores mutables (dict/set/list) |

#### Ejemplo: bordes cerrados de `adjacent_pairs` y tres funciones matemáticas sencillas

A la izquierda, los bordes de cuatro puntos se dibujan uno a uno con `adjacent_pairs`. Obsérvese que el cuarto borde va automáticamente desde el último punto **hasta el primero**, cerrando el cuadrilátero. A la derecha, tres líneas dan los valores reales de `choose(5, 2)` (escrito como `\binom{5}{2} = 10`), `clip(3.7, 0, 1)` y `sigmoid(0)`. El encabezado, las tres líneas matemáticas y la nota inferior se han compuesto con `MathTex` (vía Typst) utilizando flechas `\to` en lugar de ASCII `->` simple.

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SequenceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #crear una ventana RTM
        win.scene = self   #vincular la ventana de manim llamada "self" a la ventana RTM llamada "win"
        title = Text("04b-iterables_functions", font_size=34, color=YELLOW).to_edge(UP)   #título de la página
        win.play(Write(title), run_time=1.0)   #escribir el título

        pts = [(-3.2, -0.9, 0), (-1.5, -2.0, 0),   #cuatro puntos a la izquierda (un cuadrilátero irregular)
               (-0.9, 0.5, 0), (-2.9, 1.4, 0)]
        head = MathTex(r"\text{adjacent_pairs: } 4 \text{ pts} \to 4 \text{ edges}",
                       font_size=24, color=GREY_B)
        head.move_to([-2.1, 2.1, 0])   #título de la figura izquierda
        dots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   #cuatro vértices
        win.play(FadeIn(head), FadeIn(dots), run_time=1.0)   #título y vértices se posicionan primero
        edges = [Line(a, b, color=BLUE, stroke_width=4)   #pares adyacentes: (1,2)(2,3)(3,4)(4,1)
                 for a, b in adjacent_pairs(pts)]   #el último par (4,1) se añade automáticamente, cerrando el cuadrilátero
        for e in edges:
            win.play(Create(e), run_time=0.8)   #dibujar los cuatro bordes uno a uno (el cuarto vuelve al inicio)

        vals = VGroup(
            MathTex(r"\binom{5}{2} = %d" % choose(5, 2), font_size=27, color=WHITE),
            MathTex(r"\text{clip}(3.7, 0, 1) = %.1f" % clip(3.7, 0, 1), font_size=27, color=GREEN),
            MathTex(r"\text{sigmoid}(0) = %.3f" % sigmoid(0), font_size=27, color=TEAL),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)   #tres líneas de valores a la derecha
        vals.move_to([1.9, 0.3, 0])
        win.play(FadeIn(vals), run_time=1.2)   #las tres líneas de valores aparecen con fundido
        note = MathTex(r"\text{remove_list_redundancies: } [1,2,1,3,2] \to [1,3,2]",
                       font_size=26, color=YELLOW).to_edge(DOWN)   #dedup keeping the last occurrence
        win.play(FadeIn(note), run_time=0.8)   #la nota inferior aparece con fundido
        win.play(Wait(1.6))   #esperar 1.6 s
        win.close()   #cerrar la ventana RTM
```

Qué hace este código: cuatro puntos rojos introducidos en orden en `adjacent_pairs` producen los cuatro pares `(1,2)(2,3)(3,4)(4,1)`. Los cuatro bordes azules se dibujan uno a uno y el último **cierra** naturalmente la forma; esa es la idea de los «pares adyacentes circulares» (dibujar el contorno de un polígono arbitrario en una sola pasada).

Las tres líneas de la derecha son los valores en vivo de tres funciones matemáticas sencillas: binomial `C(5,2)=10`, recorte `clip(3.7,0,1)=1.0`, `sigmoid(0)=0.500`.

La línea inferior explica que la función de deduplicación «conserva la última aparición»: el último `2` está al final, por lo que va después de `3`.

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-iterables.mp4" controls width="560"></video>

> Nota:
>
> - `adjacent_pairs` devuelve un **iterador zip**, no una lista (envuélvalo en `list(...)` para volver a iterar o para obtener `len`).
> - `remove_list_redundancies` conserva la **última** aparición, por lo que `[1,2,1,3,2]` da `[1,3,2]`, no `[1,2,3]`; para el orden de primera aparición use `dict.fromkeys` usted mismo.

## `simple_functions` — ayudantes matemáticos sencillos (`utils/simple_functions.py`)

| Firma | Frecuencia | Significado |
| --- | --- | --- |
| `sigmoid(x) -> float` | 🟡 | logística `1/(1+e^-x)`; usada por el `length_func` predeterminado de `ArrowVectorField` para la saturación; el lado derecho del ejemplo 2 ya muestra `sigmoid(0) = 0.500` |
| `clip(a, min_a, max_a)` | 🟡 | limita `a` a `[min_a, max_a]`; funciona con cualquier objeto comparable; el ejemplo 2 muestra `clip(3.7, 0, 1) = 1.0` |
| `choose(n, k) -> int` | ⚪ | binomial `C(n,k)` (con `lru_cache`); el ejemplo 2 muestra `choose(5, 2) = 10` |
| `binary_search(function, target, lower_bound, upper_bound, tolerance=1e-4) -> float \| None` | ⚪ | bisección numérica: encuentra `x` en el intervalo con `function(x) == target`, o `None` si no se encuentra |

No demostradas: `listify` / `tuplify` / `adjacent_n_tuples` / `remove_nones` / `list_update` / `list_difference_update` / `concatenate_lists` / `make_even` / `resize_*` / `batch_by_property` / `uniq_chain` / `hash_obj` / `binary_search` / `straight_path` / `clockwise_path` / `counterclockwise_path` / `path_along_circles` / `spiral_path` — los tres primeros grupos son funciones de datos puras con entradas y salidas de listas/tuplas/números, por lo que la pantalla solo puede reformular sus resultados como texto (el ejemplo 2 ya ofrece representantes de las mismas familias).

`clockwise_path` / `counterclockwise_path` son idénticas bit a bit a `path_along_arc(±π)` en el ejemplo 1, y `straight_path` es el comportamiento predeterminado del carril central en el ejemplo 1.

---

Véase también: [Utilidades de vectores y geometría](04-Utilidades-de-vectores-y-geometría-1-space_ops.md) | [Direcciones y constantes](03-Direcciones-y-constantes-matemáticas.md)
