# 01-씬과-카메라

> 기능 색인 · 17페이지.

## 특수 씬

| 페이지 | 기능 |
| --- | --- |
| [01-MovingCameraScene-카메라-팬과-줌](특수-씬/01-MovingCameraScene-카메라-팬과-줌.md) | MovingCameraScene · self.camera.frame |
| [02-ThreeDScene-3D-씬](특수-씬/02-ThreeDScene-3D-씬.md) | ThreeDScene · set_camera_orientation / move_camera · begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation · add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects · SpecialThreeDScene |
| [03-ZoomedScene-화면-속-화면-줌-씬](특수-씬/03-ZoomedScene-화면-속-화면-줌-씬.md) | ZoomedScene · ZoomedScene.activate_zooming · get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor |
| [04-VectorScene](특수-씬/04-VectorScene.md) | VectorScene · add_plane / add_axes · add_vector / get_vector · write_vector_coordinates, label_vector, get_vector_label · get_basis_vectors / get_basis_vector_labels · vector_to_coords · lock_in_faded_grid / coords_to_vector / show_ghost_movement |
| [05-LinearTransformationScene](특수-씬/05-LinearTransformationScene.md) | LinearTransformationScene · apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose · apply_nonlinear_transformation / apply_function · add_title / get_unit_square / add_unit_square · add_vector / write_vector_coordinates / add_transformable_label |

## 씬

| 페이지 | 기능 |
| --- | --- |
| [01-씬-기초](씬/01-씬-기초.md) | Scene · Scene.setup · Scene.render · Scene.camera |
| [02-콘텐츠-표시-추가-제거-및-z-순서](씬/02-콘텐츠-표시-추가-제거-및-z-순서.md) | Scene.add · Scene.remove · Scene.clear · bring_to_front · Scene.replace |
| [03-재생과-대기-play-wait-계열](씬/03-재생과-대기-play-wait-계열.md) | Scene.play · Wait · Scene.add_updater · Scene.validate_run_time |
| [04-섹션-부제목-사운드](씬/04-섹션-부제목-사운드.md) | Scene.add_sound · Scene.next_section · Scene.add_subcaption · interactive_embed |

## 카메라

| 페이지 | 기능 |
| --- | --- |
| [01-Camera-Cairo-기본-카메라](카메라/01-Camera-Cairo-기본-카메라.md) | Camera · Camera.background_color / Camera.background_opacity · Camera.is_in_frame · Camera.use_z_index · 픽셀 읽기 및 수동 캡처 |
| [02-MovingCamera-움직일-수-있는-카메라](카메라/02-MovingCamera-움직일-수-있는-카메라.md) | MovingCamera · MovingCamera.frame_height / frame_width / frame_center · MovingCamera.auto_zoom |
| [03-ThreeDCamera-3D-카메라](카메라/03-ThreeDCamera-3D-카메라.md) | ThreeDCamera · ThreeDCamera view parameters · ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects · ThreeDCamera.project_point / project_points · ThreeDCamera.capture_mobjects |

## 구성

| 페이지 | 기능 |
| --- | --- |
| [01-품질-및-출력](구성/01-품질-및-출력.md) | config · background_color |
| [02-프레임과-좌표계](구성/02-프레임과-좌표계.md) | frame_width · top |
| [03-경로와-창](구성/03-경로와-창.md) | config · out_path |
| [04-ManimCE-CLI-치트-시트-RTM에서는-지원하지-않음](구성/04-ManimCE-CLI-치트-시트-RTM에서는-지원하지-않음.md) | 주요 렌더링 매개변수 · 전역 / 출력 / 사용성 플래그 및 하위 명령 · manim 명령 ↔ RTM 호출 |
| [05-RTM의-녹화-및-창-옵션](구성/05-RTM의-녹화-및-창-옵션.md) | fast_record_scene(...) · record_scene(...) · MLWindow(w, h, hidden) · 실행 스위치(진단 / 정적 프레임 레이어 / 컴파일 힌트) · MLWindow.enable_fast_record(...) |