# 01-Cenas-e-Câmeras

> Índice de recursos · 17 páginas.

## Cenas Especiais

| Página | Recursos |
| --- | --- |
| [01-MovingCameraScene-pan-e-zoom-da-câmera](Cenas-especiais/01-MovingCameraScene-pan-e-zoom-da-câmera.md) | MovingCameraScene · self.camera.frame |
| [02-ThreeDScene-cena-3D](Cenas-especiais/02-ThreeDScene-cena-3D.md) | ThreeDScene · set_camera_orientation / move_camera · begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation · add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects · SpecialThreeDScene |
| [03-ZoomedScene-cena-de-zoom-em-imagem-em-imagem](Cenas-especiais/03-ZoomedScene-cena-de-zoom-em-imagem-em-imagem.md) | ZoomedScene · ZoomedScene.activate_zooming · get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor |
| [04-VectorScene](Cenas-especiais/04-VectorScene.md) | VectorScene · add_plane / add_axes · add_vector / get_vector · write_vector_coordinates, label_vector, get_vector_label · get_basis_vectors / get_basis_vector_labels · vector_to_coords · lock_in_faded_grid / coords_to_vector / show_ghost_movement |
| [05-LinearTransformationScene](Cenas-especiais/05-LinearTransformationScene.md) | LinearTransformationScene · apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose · apply_nonlinear_transformation / apply_function · add_title / get_unit_square / add_unit_square · add_vector / write_vector_coordinates / add_transformable_label |

## Cenas

| Página | Recursos |
| --- | --- |
| [01-Fundamentos-de-cena](Cenas/01-Fundamentos-de-cena.md) | Scene · Scene.setup · Scene.render · Scene.camera |
| [02-Exibindo-conteúdo-add-remove-e-ordem-z](Cenas/02-Exibindo-conteúdo-add-remove-e-ordem-z.md) | Scene.add · Scene.remove · Scene.clear · bring_to_front · Scene.replace |
| [03-Play-e-wait-a-família-play-wait](Cenas/03-Play-e-wait-a-família-play-wait.md) | Scene.play · Wait · Scene.add_updater · Scene.validate_run_time |
| [04-Seções-sublegendas-e-som](Cenas/04-Seções-sublegendas-e-som.md) | Scene.add_sound · Scene.next_section · Scene.add_subcaption · interactive_embed |

## Câmeras

| Página | Recursos |
| --- | --- |
| [01-Camera-a-câmera-base-do-Cairo](Câmeras/01-Camera-a-câmera-base-do-Cairo.md) | Camera · Camera.background_color / Camera.background_opacity · Camera.is_in_frame · Camera.use_z_index · leitura de pixels e captura manual |
| [02-MovingCamera-a-câmera-móvel](Câmeras/02-MovingCamera-a-câmera-móvel.md) | MovingCamera · MovingCamera.frame_height / frame_width / frame_center · MovingCamera.auto_zoom |
| [03-ThreeDCamera-a-câmera-3D](Câmeras/03-ThreeDCamera-a-câmera-3D.md) | ThreeDCamera · parâmetros de visualização do ThreeDCamera · ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects · ThreeDCamera.project_point / project_points · ThreeDCamera.capture_mobjects |

## Configuração

| Página | Recursos |
| --- | --- |
| [01-Qualidade-e-Saída](Configuração/01-Qualidade-e-Saída.md) | config · background_color |
| [02-Quadro-e-coordenadas](Configuração/02-Quadro-e-coordenadas.md) | frame_width · top |
| [03-Caminhos-e-Janelas](Configuração/03-Caminhos-e-Janelas.md) | config · out_path |
| [04-Folha-de-consulta-da-CLI-do-ManimCE-não-suportada-pelo-RTM](Configuração/04-Folha-de-consulta-da-CLI-do-ManimCE-não-suportada-pelo-RTM.md) | parâmetros principais de renderização · flags globais / de saída / de usabilidade e subcomandos · comandos manim ↔ chamadas RTM |
| [05-Opções-de-Gravação-e-Janela-do-RTM](Configuração/05-Opções-de-Gravação-e-Janela-do-RTM.md) | fast_record_scene(...) · record_scene(...) · MLWindow(w, h, hidden) · MLWindow.enable_fast_record(...) |
