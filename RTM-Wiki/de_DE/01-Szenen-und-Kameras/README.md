# 01-Szenen-und-Kameras

> Funktionsindex · 17 Seiten.

## Spezielle Szenen

| Seite | Funktionen |
| --- | --- |
| [01-MovingCameraScene-Kamera-Schwenk-und-Zoom](Spezielle-Szenen/01-MovingCameraScene-Kamera-Schwenk-und-Zoom.md) | MovingCameraScene · self.camera.frame |
| [02-ThreeDScene-3D-Szene](Spezielle-Szenen/02-ThreeDScene-3D-Szene.md) | ThreeDScene · set_camera_orientation / move_camera · begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation · add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects · SpecialThreeDScene |
| [03-ZoomedScene-Bild-in-Bild-Zoom-Szene](Spezielle-Szenen/03-ZoomedScene-Bild-in-Bild-Zoom-Szene.md) | ZoomedScene · ZoomedScene.activate_zooming · get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor |
| [04-VectorScene](Spezielle-Szenen/04-VectorScene.md) | VectorScene · add_plane / add_axes · add_vector / get_vector · write_vector_coordinates, label_vector, get_vector_label · get_basis_vectors / get_basis_vector_labels · vector_to_coords · lock_in_faded_grid / coords_to_vector / show_ghost_movement |
| [05-LinearTransformationScene](Spezielle-Szenen/05-LinearTransformationScene.md) | LinearTransformationScene · apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose · apply_nonlinear_transformation / apply_function · add_title / get_unit_square / add_unit_square · add_vector / write_vector_coordinates / add_transformable_label |

## Szenen

| Seite | Funktionen |
| --- | --- |
| [01-Scene-Grundlagen](Szenen/01-Grundlagen-der-Szene.md) | Scene · Scene.setup · Scene.render · Scene.camera |
| [02-Inhalte-anzeigen](Szenen/02-Inhalte-anzeigen-Hinzufügen-Entfernen-und-Z-Reihenfolge.md) | Scene.add · Scene.remove · Scene.clear · bring_to_front · Scene.replace |
| [03-Play-und-Warten](Szenen/03-Abspielen-und-Warten-die-Familie-play-wait.md) | Scene.play · Wait · Scene.add_updater · Scene.validate_run_time |
| [04-Untertitel-und-Ton](Szenen/04-Sections-Untertitel-und-Ton.md) | Scene.add_sound · Scene.next_section · Scene.add_subcaption · interactive_embed |

## Kameras

| Seite | Funktionen |
| --- | --- |
| [01-Camera-die-Cairo-Basiskamera](Kameras/01-Camera-die-Cairo-Basiskamera.md) | Camera · Camera.background_color / Camera.background_opacity · Camera.is_in_frame · Camera.use_z_index · Pixelauslesen und manuelle Aufnahme |
| [02-MovingCamera-die-bewegliche-Kamera](Kameras/02-MovingCamera-die-bewegliche-Kamera.md) | MovingCamera · MovingCamera.frame_height / frame_width / frame_center · MovingCamera.auto_zoom |
| [03-ThreeDCamera-die-3D-Kamera](Kameras/03-ThreeDCamera-die-3D-Kamera.md) | ThreeDCamera · ThreeDCamera-Ansichtsparameter · ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects · ThreeDCamera.project_point / project_points · ThreeDCamera.capture_mobjects |

## Konfiguration

| Seite | Funktionen |
| --- | --- |
| [01-Qualität-und-Ausgabe](Konfiguration/01-Qualität-und-Ausgabe.md) | config · background_color |
| [02-Frame-und-Koordinaten](Konfiguration/02-Frame-und-Koordinaten.md) | frame_width · top |
| [03-Pfade-und-Fenster](Konfiguration/03-Pfade-und-Fenster.md) | config · out_path |
| [04-ManimCE-CLI-Cheatsheet](Konfiguration/04-ManimCE-CLI-Cheat-Sheet-von-RTM-nicht-unterstützt.md) | Haupt-Renderparameter · globale / Ausgabe- / Benutzerfreundlichkeits-Flags und Unterbefehle · manim-Befehle ↔ RTM-Aufrufe |
| [05-RTM-Aufnahme-und-Fensteroptionen](Konfiguration/05-RTMs-Aufzeichnungs-und-Fensteroptionen.md) | fast_record_scene(...) · record_scene(...) · MLWindow(w, h, hidden) · MLWindow.enable_fast_record(...) |
