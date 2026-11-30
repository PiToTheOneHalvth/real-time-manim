# 01-シーンとカメラ

> 機能インデックス · 17ページ

## 特殊シーン

| ページ | 機能 |
| --- | --- |
| [01-MovingCameraScene-カメラのパンとズーム](特殊シーン/01-MovingCameraScene-カメラのパンとズーム.md) | MovingCameraScene · self.camera.frame |
| [02-ThreeDScene-3Dシーン](特殊シーン/02-ThreeDScene-3Dシーン.md) | ThreeDScene · set_camera_orientation / move_camera · begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation · add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects · SpecialThreeDScene |
| [03-ZoomedScene-ピクチャ-イン-ピクチャ-ズームシーン](特殊シーン/03-ZoomedScene-ピクチャ-イン-ピクチャ-ズームシーン.md) | ZoomedScene · ZoomedScene.activate_zooming · get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor |
| [04-VectorScene](特殊シーン/04-VectorScene.md) | VectorScene · add_plane / add_axes · add_vector / get_vector · write_vector_coordinates, label_vector, get_vector_label · get_basis_vectors / get_basis_vector_labels · vector_to_coords · lock_in_faded_grid / coords_to_vector / show_ghost_movement |
| [05-LinearTransformationScene](特殊シーン/05-LinearTransformationScene.md) | LinearTransformationScene · apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose · apply_nonlinear_transformation / apply_function · add_title / get_unit_square / add_unit_square · add_vector / write_vector_coordinates / add_transformable_label |

## シーン

| ページ | 機能 |
| --- | --- |
| [01-シーンの基本](シーン/01-シーンの基本.md) | Scene · Scene.setup · Scene.render · Scene.camera |
| [02-コンテンツの表示-追加-削除とZオーダー](シーン/02-コンテンツの表示-追加-削除とZオーダー.md) | Scene.add · Scene.remove · Scene.clear · bring_to_front · Scene.replace |
| [03-Play-と-wait-play-wait-ファミリー](シーン/03-Play-と-wait-play-wait-ファミリー.md) | Scene.play · Wait · Scene.add_updater · Scene.validate_run_time |
| [04-セクション-サブキャプション-サウンド](シーン/04-セクション-サブキャプション-サウンド.md) | Scene.add_sound · Scene.next_section · Scene.add_subcaption · interactive_embed |

## カメラ

| ページ | 機能 |
| --- | --- |
| [01-Camera-Cairo-ベースカメラ](カメラ/01-Camera-Cairo-ベースカメラ.md) | Camera · Camera.background_color / Camera.background_opacity · Camera.is_in_frame · Camera.use_z_index · ピクセル読み取りと手動キャプチャ |
| [02-MovingCamera-可動カメラ](カメラ/02-MovingCamera-可動カメラ.md) | MovingCamera · MovingCamera.frame_height / frame_width / frame_center · MovingCamera.auto_zoom |
| [03-ThreeDCamera-3Dカメラ](カメラ/03-ThreeDCamera-3Dカメラ.md) | ThreeDCamera · ThreeDCamera ビューパラメータ · ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects · ThreeDCamera.project_point / project_points · ThreeDCamera.capture_mobjects |

## 設定

| ページ | 機能 |
| --- | --- |
| [01-品質と出力](設定/01-品質と出力.md) | config · background_color |
| [02-フレームと座標](設定/02-フレームと座標.md) | frame_width · top |
| [03-パスとウィンドウ](設定/03-パスとウィンドウ.md) | config · out_path |
| [04-ManimCE-CLI-チートシート-RTM-では非サポート](設定/04-ManimCE-CLI-チートシート-RTM-では非サポート.md) | 主なレンダリングパラメータ · グローバル / 出力 / ユーザビリティのフラグとサブコマンド · manim コマンド ↔ RTM 呼び出し |
| [05-RTMの録画とウィンドウオプション](設定/05-RTMの録画とウィンドウオプション.md) | fast_record_scene(...) · record_scene(...) · MLWindow(w, h, hidden) · MLWindow.enable_fast_record(...) |