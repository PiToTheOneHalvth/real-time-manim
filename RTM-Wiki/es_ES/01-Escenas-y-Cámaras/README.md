# 01-Escenas-y-Cámaras

> Índice de funcionalidades · 17 páginas.

## Escenas especiales

| Página | Funcionalidades |
| --- | --- |
| [01-MovingCameraScene-paneo-y-zoom-de-cámara](Escenas-especiales/01-MovingCameraScene-paneo-y-zoom-de-cámara.md) | MovingCameraScene · self.camera.frame |
| [02-ThreeDScene-escena-3D](Escenas-especiales/02-ThreeDScene-escena-3D.md) | ThreeDScene · set_camera_orientation / move_camera · begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation · add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects · SpecialThreeDScene |
| [03-ZoomedScene-escena-de-zoom-en-imagen-dentro-de-imagen](Escenas-especiales/03-ZoomedScene-escena-de-zoom-en-imagen-dentro-de-imagen.md) | ZoomedScene · ZoomedScene.activate_zooming · get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor |
| [04-VectorScene](Escenas-especiales/04-VectorScene.md) | VectorScene · add_plane / add_axes · add_vector / get_vector · write_vector_coordinates, label_vector, get_vector_label · get_basis_vectors / get_basis_vector_labels · vector_to_coords · lock_in_faded_grid / coords_to_vector / show_ghost_movement |
| [05-LinearTransformationScene](Escenas-especiales/05-LinearTransformationScene.md) | LinearTransformationScene · apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose · apply_nonlinear_transformation / apply_function · add_title / get_unit_square / add_unit_square · add_vector / write_vector_coordinates / add_transformable_label |

## Escenas

| Página | Funciones |
| --- | --- |
| [01-Conceptos-básicos-de-Scene](Escenas/01-Conceptos-básicos-de-Scene.md) | Scene · Scene.setup · Scene.render · Scene.camera |
| [02-Mostrar-contenido-add-remove-y-orden-z](Escenas/02-Mostrar-contenido-add-remove-y-orden-z.md) | Scene.add · Scene.remove · Scene.clear · bring_to_front · Scene.replace |
| [03-Reproducir-y-esperar-la-familia-play-wait](Escenas/03-Reproducir-y-esperar-la-familia-play-wait.md) | Scene.play · Wait · Scene.add_updater · Scene.validate_run_time |
| [04-Secciones-subcaptiones-y-sonido](Escenas/04-Secciones-subcaptiones-y-sonido.md) | Scene.add_sound · Scene.next_section · Scene.add_subcaption · interactive_embed |

## Cámaras

| Página | Funciones |
| --- | --- |
| [01-Camera-la-cámara-base-de-Cairo](Cámaras/01-Camera-la-cámara-base-de-Cairo.md) | Camera · Camera.background_color / Camera.background_opacity · Camera.is_in_frame · Camera.use_z_index · lectura de píxeles y captura manual |
| [02-MovingCamera-la-cámara-móvil](Cámaras/02-MovingCamera-la-cámara-móvil.md) | MovingCamera · MovingCamera.frame_height / frame_width / frame_center · MovingCamera.auto_zoom |
| [03-ThreeDCamera-la-cámara-3D](Cámaras/03-ThreeDCamera-la-cámara-3D.md) | ThreeDCamera · parámetros de vista de ThreeDCamera · ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects · ThreeDCamera.project_point / project_points · ThreeDCamera.capture_mobjects |

## Configuración

| Página | Funciones |
| --- | --- |
| [01-Calidad-y-salida](Configuración/01-Calidad-y-salida.md) | config · background_color |
| [02-Fotograma-y-coordenadas](Configuración/02-Fotograma-y-coordenadas.md) | frame_width · top |
| [03-Rutas-y-ventanas](Configuración/03-Rutas-y-ventanas.md) | config · out_path |
| [04-Chuleta-de-la-CLI-de-ManimCE-no-admitida-por-RTM](Configuración/04-Chuleta-de-la-CLI-de-ManimCE-no-admitida-por-RTM.md) | parámetros principales de renderizado · flags globales / de salida / de usabilidad y subcomandos · comandos manim ↔ llamadas RTM |
| [05-Opciones-de-grabación-y-ventana-de-RTM](Configuración/05-Opciones-de-grabación-y-ventana-de-RTM.md) | fast_record_scene(...) · record_scene(...) · MLWindow(w, h, hidden) · interruptores de ejecución (diagnóstico / capa estática / avisos de compilación) · MLWindow.enable_fast_record(...) |
