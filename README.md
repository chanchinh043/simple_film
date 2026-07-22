import bpy
import math
import colorsys

# ================================================================
# CẤU HÌNH
# ================================================================
RENDER_OUTPUT = False

NUM_CUBES = 36
RADIUS = 5
TOTAL_FRAMES = 150

# ----- 1. Dọn dẹp scene -----
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = TOTAL_FRAMES
scene.render.fps = 30

# ----- 2. Hàm tiện ích: material phát sáng nhẹ -----
def create_glow_material(name, color, emission_strength=1.5):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Emission Color"].default_value = (*color, 1)
    bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat

def create_basic_material(name, color):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    return mat

# Hàm đặt lại "gốc xoay" (origin) của 1 object về 1 điểm cụ thể
# -> cần thiết để tay xoay đúng quanh vai, chứ không xoay quanh giữa tay
def set_origin_to_point(obj, point):
    bpy.context.scene.cursor.location = point
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    obj.select_set(False)

# ----- 3. Tạo nhân vật người que đơn giản -----
def build_character(location=(0, 0, 0)):
    cx, cy, cz = location
    parts = {}

    # Root: object rỗng làm gốc nhân vật, để di chuyển cả người cùng lúc nếu cần
    bpy.ops.object.empty_add(location=(cx, cy, cz))
    root = bpy.context.active_object
    root.name = "Character_Root"

    skin_mat = create_basic_material("SkinMat", (0.85, 0.65, 0.5))
    shirt_mat = create_basic_material("ShirtMat", (0.2, 0.5, 0.9))

    # --- Thân (torso) ---
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.35, depth=1.0, location=(cx, cy, cz + 1.5))
    torso = bpy.context.active_object
    torso.name = "Character_Torso"
    torso.data.materials.append(shirt_mat)
    torso.parent = root
    parts["torso"] = torso

    # --- Đầu ---
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.3, location=(cx, cy, cz + 2.3))
    head = bpy.context.active_object
    head.name = "Character_Head"
    head.data.materials.append(skin_mat)
    head.parent = root
    parts["head"] = head

    # --- Chân trái / phải (đứng yên) ---
    for side, sign in [("L", -1), ("R", 1)]:
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.13, depth=1.2,
            location=(cx + sign * 0.15, cy, cz + 0.4))
        leg = bpy.context.active_object
        leg.name = f"Character_Leg_{side}"
        leg.data.materials.append(shirt_mat)
        leg.parent = root
        parts[f"leg_{side}"] = leg

    # --- Tay trái (đứng yên, buông thẳng) ---
    shoulder_L = (cx - 0.5, cy, cz + 1.9)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.11, depth=0.9, location=(cx - 0.5, cy, cz + 1.45))
    arm_L = bpy.context.active_object
    arm_L.name = "Character_Arm_L"
    arm_L.data.materials.append(skin_mat)
    set_origin_to_point(arm_L, shoulder_L)
    arm_L.parent = root
    parts["arm_L"] = arm_L

    # --- Tay phải (sẽ vẫy chào - cần khớp vai để xoay) ---
    shoulder_R = (cx + 0.5, cy, cz + 1.9)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.11, depth=0.9, location=(cx + 0.5, cy, cz + 1.45))
    arm_R = bpy.context.active_object
    arm_R.name = "Character_Arm_R"
    arm_R.data.materials.append(skin_mat)
    set_origin_to_point(arm_R, shoulder_R)  # đặt gốc xoay tại vai
    arm_R.parent = root
    parts["arm_R"] = arm_R

    return root, parts

char_root, char_parts = build_character(location=(0, 0, 0))

# ----- 4. Animation vẫy tay cho Character_Arm_R -----
arm_R = char_parts["arm_R"]
scene.frame_set(1)
arm_R.rotation_euler = (0, 0, 0)
arm_R.keyframe_insert(data_path="rotation_euler", frame=1)

wave_keys = [(1, 0), (20, 40), (40, -10), (60, 40), (80, -10), (100, 0)]
for frame, angle_deg in wave_keys:
    scene.frame_set(frame)
    arm_R.rotation_euler = (math.radians(angle_deg), 0, 0)
    arm_R.keyframe_insert(data_path="rotation_euler", frame=frame)

# Làm mượt chuyển động vẫy tay
if arm_R.animation_data and arm_R.animation_data.action:
    for fcurve in arm_R.animation_data.action.fcurves:
        for kp in fcurve.keyframe_points:
            kp.interpolation = 'SINE'

# ----- 5. Nhân vật xoay nhẹ tại chỗ (để nhìn đủ các góc camera) -----
scene.frame_set(1)
char_root.rotation_euler = (0, 0, 0)
char_root.keyframe_insert(data_path="rotation_euler", frame=1)
scene.frame_set(TOTAL_FRAMES)
char_root.rotation_euler = (0, 0, math.radians(360))
char_root.keyframe_insert(data_path="rotation_euler", frame=TOTAL_FRAMES)

# ----- 6. Vòng tròn cube dạng sóng xung quanh nhân vật -----
cubes = []
for i in range(NUM_CUBES):
    angle = (i / NUM_CUBES) * 2 * math.pi
    x = math.cos(angle) * RADIUS
    y = math.sin(angle) * RADIUS

    bpy.ops.mesh.primitive_cube_add(size=0.6, location=(x, y, 0))
    cube = bpy.context.active_object
    cube.name = f"WaveCube_{i:02d}"

    hue = i / NUM_CUBES
    r, g, b = colorsys.hsv_to_rgb(hue, 0.85, 1.0)
    cube.data.materials.append(create_glow_material(f"Mat_{i:02d}", (r, g, b)))

    cubes.append(cube)

WAVE_HEIGHT = 3.0
WAVE_CYCLES = 2
STEPS = 20

for i, cube in enumerate(cubes):
    phase_offset = (i / NUM_CUBES) * 2 * math.pi
    for step in range(STEPS + 1):
        frame = int(1 + step * (TOTAL_FRAMES - 1) / STEPS)
        t = step / STEPS
        z = math.sin(t * WAVE_CYCLES * 2 * math.pi + phase_offset) * WAVE_HEIGHT
        scene.frame_set(frame)
        cube.location.z = z
        cube.keyframe_insert(data_path="location", index=2, frame=frame)

    scene.frame_set(1)
    cube.rotation_euler = (0, 0, 0)
    cube.keyframe_insert(data_path="rotation_euler", frame=1)
    scene.frame_set(TOTAL_FRAMES)
    cube.rotation_euler = (0, 0, math.radians(720))
    cube.keyframe_insert(data_path="rotation_euler", frame=TOTAL_FRAMES)

    if cube.animation_data and cube.animation_data.action:
        for fcurve in cube.animation_data.action.fcurves:
            if fcurve.data_path == "location":
                for kp in fcurve.keyframe_points:
                    kp.interpolation = 'SINE'

# ----- 7. Ánh sáng -----
bpy.ops.object.light_add(type='SUN', location=(0, 0, 10))
sun = bpy.context.active_object
sun.name = "AmbientLight"
sun.data.energy = 1.5

light_colors = [(1, 0.2, 0.4), (0.2, 0.5, 1), (0.3, 1, 0.4)]
for idx, color in enumerate(light_colors):
    bpy.ops.object.light_add(type='POINT', location=(RADIUS + 3, 0, 3))
    plight = bpy.context.active_object
    plight.name = f"StageLight_{idx}"
    plight.data.energy = 400
    plight.data.color = color

    start_angle = (idx / len(light_colors)) * 2 * math.pi
    for step in range(9):
        frame = int(1 + step * (TOTAL_FRAMES - 1) / 8)
        t = step / 8
        angle = start_angle + t * 2 * math.pi
        x = math.cos(angle) * (RADIUS + 3)
        y = math.sin(angle) * (RADIUS + 3)
        scene.frame_set(frame)
        plight.location = (x, y, 3)
        plight.keyframe_insert(data_path="location", frame=frame)

# ----- 8. Camera bay vòng quanh, nhìn vào nhân vật -----
bpy.ops.object.camera_add(location=(0, -14, 6))
camera = bpy.context.active_object
camera.name = "MyCamera"
bpy.context.scene.camera = camera

bpy.ops.object.empty_add(location=(0, 0, 1.5))  # nhìn ngang tầm ngực nhân vật
target = bpy.context.active_object
target.name = "CameraTarget"

track = camera.constraints.new(type='TRACK_TO')
track.target = target
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'

for step in range(9):
    frame = int(1 + step * (TOTAL_FRAMES - 1) / 8)
    t = step / 8
    angle = t * 2 * math.pi
    x = math.cos(angle) * 14
    y = math.sin(angle) * 14
    scene.frame_set(frame)
    camera.location = (x, y, 6)
    camera.keyframe_insert(data_path="location", frame=frame)

# ----- 9. Reset -----
scene.frame_set(1)

# ----- 10. Render Settings -----
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.eevee.use_bloom = True

scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'

output_path = r"D:\2 Video\Blender\simple_film\renders\output.mp4"
scene.render.filepath = output_path

print("Scene đã dựng xong: Nhân vật vẫy tay + vòng sóng màu + đèn sân khấu + camera bay quanh!")

if RENDER_OUTPUT:
    print("Đang render animation ra file...")
    bpy.ops.render.render(animation=True)
    print(f"Render hoàn tất! File lưu tại: {output_path}")
else:
    print("Scene đã dựng xong. Chuyển viewport sang Rendered mode rồi bấm Space để xem preview.")