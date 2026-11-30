# 01-Scènes-et-caméras

> Index des fonctionnalités · 17 pages.

## Scènes spéciales

| Page | Fonctionnalités |
| --- | --- |
| [01-MovingCameraScene-panoramique-et-zoom-de-la-caméra](Scènes-spéciales/01-MovingCameraScene-panoramique-et-zoom-de-la-caméra.md) | MovingCameraScene · self.camera.frame |
| [02-ThreeDScene-scène-3D](Scènes-spéciales/02-ThreeDScene-scène-3D.md) | ThreeDScene · set_camera_orientation / move_camera · begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation · add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects · SpecialThreeDScene |
| [03-ZoomedScene-scène-de-zoom-en-picture-in-picture](Scènes-spéciales/03-ZoomedScene-scène-de-zoom-en-picture-in-picture.md) | ZoomedScene · ZoomedScene.activate_zooming · get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor |
| [04-VectorScene](Scènes-spéciales/04-VectorScene.md) | VectorScene · add_plane / add_axes · add_vector / get_vector · write_vector_coordinates, label_vector, get_vector_label · get_basis_vectors / get_basis_vector_labels · vector_to_coords · lock_in_faded_grid / coords_to_vector / show_ghost_movement |
| [05-LinearTransformationScene](Scènes-spéciales/05-LinearTransformationScene.md) | LinearTransformationScene · apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose · apply_nonlinear_transformation / apply_function · add_title / get_unit_square / add_unit_square · add_vector / write_vector_coordinates / add_transformable_label |

## Scènes

| Page | Fonctionnalités |
| --- | --- |
| [01-Bases-de-la-scène](Scènes/01-Bases-de-la-scène.md) | Scene · Scene.setup · Scene.render · Scene.camera |
| [02-Afficher-du-contenu-add-remove-et-ordre-z](Scènes/02-Afficher-du-contenu-add-remove-et-ordre-z.md) | Scene.add · Scene.remove · Scene.clear · bring_to_front · Scene.replace |
| [03-Lecture-et-attente-la-famille-play-wait](Scènes/03-Lecture-et-attente-la-famille-play-wait.md) | Scene.play · Wait · Scene.add_updater · Scene.validate_run_time |
| [04-Sections-sous-titres-et-son](Scènes/04-Sections-sous-titres-et-son.md) | Scene.add_sound · Scene.next_section · Scene.add_subcaption · interactive_embed |

## Caméras

| Page | Fonctionnalités |
| --- | --- |
| [01-Caméra-la-caméra-de-base-Cairo](Caméras/01-Caméra-la-caméra-de-base-Cairo.md) | Camera · Camera.background_color / Camera.background_opacity · Camera.is_in_frame · Camera.use_z_index · lecture de pixels et capture manuelle |
| [02-MovingCamera-la-caméra-mobile](Caméras/02-MovingCamera-la-caméra-mobile.md) | MovingCamera · MovingCamera.frame_height / frame_width / frame_center · MovingCamera.auto_zoom |
| [03-ThreeDCamera-la-caméra-3D](Caméras/03-ThreeDCamera-la-caméra-3D.md) | ThreeDCamera · paramètres de vue de ThreeDCamera · ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects · ThreeDCamera.project_point / project_points · ThreeDCamera.capture_mobjects |

## Configuration

| Page | Fonctionnalités |
| --- | --- |
| [01-Qualité-et-sortie](Configuration/01-Qualité-et-sortie.md) | config · background_color |
| [02-Frame-et-coordonnées](Configuration/02-Frame-et-coordonnées.md) | frame_width · top |
| [03-Chemins-et-fenêtres](Configuration/03-Chemins-et-fenêtres.md) | config · out_path |
| [04-Aide-mémoire-de-la-CLI-ManimCE-non-pris-en-charge-par-RTM](Configuration/04-Aide-mémoire-de-la-CLI-ManimCE-non-pris-en-charge-par-RTM.md) | paramètres de rendu principaux · drapeaux globaux / de sortie / d'ergonomie et sous-commandes · commandes manim ↔ appels RTM |
| [05-Options-d-enregistrement-et-de-fenêtre-de-RTM](Configuration/05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md) | fast_record_scene(...) · record_scene(...) · MLWindow(w, h, hidden) · MLWindow.enable_fast_record(...) |