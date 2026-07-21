import bpy
import math
import os

# ----- 1. Dọn dẹp scene -----
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# ----- 2. Tạo Cube -----
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 0))
cube = bpy.context.active_object
cube.name = "MyCube"

# ----- 3. Tạo Material (màu) cho cube -----
mat = bpy.data.materials.new(name="CubeMaterial")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.2, 0.5, 0.9, 1)  # màu xanh dương
cube.data.materials.append(mat)

# ----- 4. Tạo Camera -----
bpy.ops.object.camera_add(location=(6, -6, 4), rotation=(1.1, 0, 0.8))
camera = bpy.context.active_object
camera.name = "MyCamera"
bpy.context.scene.camera = camera  # đặt làm camera chính để render

# ----- 5. Tạo Light -----
bpy.ops.object.light_add(type='SUN', location=(4, -4, 8))
light = bpy.context.active_object
light.data.energy = 3

# ----- 6. Thiết lập animation cho Cube (xoay 360 độ) -----
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 60      # 60 frame ~ 2 giây nếu chạy 30fps
scene.render.fps = 30

scene.frame_set(1)
cube.rotation_euler = (0, 0, 0)
cube.keyframe_insert(data_path="rotation_euler", frame=1)

scene.frame_set(60)
cube.rotation_euler = (0, 0, math.radians(360))
cube.keyframe_insert(data_path="rotation_euler", frame=60)

scene.frame_set(1)

# ----- 7. Thiết lập Render Settings -----
scene.render.engine = 'BLENDER_EEVEE_NEXT'   # Eevee (Blender 4.2+ đổi tên thành EEVEE_NEXT)
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100

# Xuất ra định dạng video MP4 (dùng FFmpeg)
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'

# Đường dẫn xuất file - LƯU Ý: đổi đường dẫn này đúng với máy bạn
output_path = r"D:\2 Video\Blender\simple_film\renders\output.mp4"
scene.render.filepath = output_path

print("Scene + Animation + Render Settings đã sẵn sàng!")

# ----- 8. Render animation -----
bpy.ops.render.render(animation=True)

print(f"Render hoàn tất! File lưu tại: {output_path}")