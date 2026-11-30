# 01-दृश्य-और-कैमरे

> फ़ीचर अनुक्रमणिका · 17 पृष्ठ।

## विशेष दृश्य

| पृष्ठ | फ़ीचर |
| --- | --- |
| [01-MovingCameraScene-कैमरा-पैन-और-ज़ूम](विशेष-दृश्य/01-MovingCameraScene-कैमरा-पैन-और-ज़ूम.md) | MovingCameraScene · self.camera.frame |
| [02-ThreeDScene-3D-दृश्य](विशेष-दृश्य/02-ThreeDScene-3D-दृश्य.md) | ThreeDScene · set_camera_orientation / move_camera · begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation · add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects · SpecialThreeDScene |
| [03-ZoomedScene-पिक्चर-इन-पिक्चर-ज़ूम-दृश्य](विशेष-दृश्य/03-ZoomedScene-पिक्चर-इन-पिक्चर-ज़ूम-दृश्य.md) | ZoomedScene · ZoomedScene.activate_zooming · get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor |
| [04-VectorScene](विशेष-दृश्य/04-VectorScene.md) | VectorScene · add_plane / add_axes · add_vector / get_vector · write_vector_coordinates, label_vector, get_vector_label · get_basis_vectors / get_basis_vector_labels · vector_to_coords · lock_in_faded_grid / coords_to_vector / show_ghost_movement |
| [05-LinearTransformationScene](विशेष-दृश्य/05-LinearTransformationScene.md) | LinearTransformationScene · apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose · apply_nonlinear_transformation / apply_function · add_title / get_unit_square / add_unit_square · add_vector / write_vector_coordinates / add_transformable_label |

## दृश्य

| पृष्ठ | फ़ीचर |
| --- | --- |
| [01-दृश्य-मूल-बातें](दृश्य/01-दृश्य-की-मूल-बातें.md) | Scene · Scene.setup · Scene.render · Scene.camera |
| [02-सामग्री-प्रदर्शित-करना](दृश्य/02-सामग्री-प्रदर्शित-करना-add-remove-और-z-order.md) | Scene.add · Scene.remove · Scene.clear · bring_to_front · Scene.replace |
| [03-Play-और-Wait](दृश्य/03-play-और-wait-play-wait-परिवार.md) | Scene.play · Wait · Scene.add_updater · Scene.validate_run_time |
| [04-उपशीर्षक-और-ध्वनि](दृश्य/04-अनुभाग-उपकैप्शन-और-ध्वनि.md) | Scene.add_sound · Scene.next_section · Scene.add_subcaption · interactive_embed |

## कैमरे

| पृष्ठ | फ़ीचर |
| --- | --- |
| [01-कैमरा-Cairo-आधार-कैमरा](कैमरे/01-कैमरा-Cairo-आधार-कैमरा.md) | Camera · Camera.background_color / Camera.background_opacity · Camera.is_in_frame · Camera.use_z_index · पिक्सेल पढ़ना और मैन्युअल कैप्चर |
| [02-MovingCamera-चलायमान-कैमरा](कैमरे/02-MovingCamera-चलायमान-कैमरा.md) | MovingCamera · MovingCamera.frame_height / frame_width / frame_center · MovingCamera.auto_zoom |
| [03-ThreeDCamera-3D-कैमरा](कैमरे/03-ThreeDCamera-3D-कैमरा.md) | ThreeDCamera · ThreeDCamera दृश्य पैरामीटर · ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects · ThreeDCamera.project_point / project_points · ThreeDCamera.capture_mobjects |

## कॉन्फ़िगरेशन

| पृष्ठ | फ़ीचर |
| --- | --- |
| [01-गुणवत्ता-और-आउटपुट](कॉन्फ़िगरेशन/01-गुणवत्ता-और-आउटपुट.md) | config · background_color |
| [02-फ़्रेम-और-निर्देशांक](कॉन्फ़िगरेशन/02-फ़्रेम-और-निर्देशांक.md) | frame_width · top |
| [03-पथ-और-विंडो](कॉन्फ़िगरेशन/03-पथ-और-विंडो.md) | config · out_path |
| [04-ManimCE-CLI-चीट-शीट](कॉन्फ़िगरेशन/04-ManimCE-CLI-चीट-शीट-RTM-द्वारा-समर्थित-नहीं.md) | मुख्य रेंडर पैरामीटर · वैश्विक / आउटपुट / उपयोगिता फ़्लैग और उपकमांड · manim कमांड ↔ RTM कॉल |
| [05-RTM-रिकॉर्ड-और-विंडो-विकल्प](कॉन्फ़िगरेशन/05-RTM-के-रिकॉर्ड-और-विंडो-विकल्प.md) | fast_record_scene(...) · record_scene(...) · MLWindow(w, h, hidden) · MLWindow.enable_fast_record(...) |