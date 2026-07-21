# Simple Film - Blender 100% Code

Dự án phim ngắn đơn giản được dựng hoàn toàn bằng Python (bpy) trong Blender, không dùng thao tác chuột thủ công.

## Yêu cầu
- Blender 4.5.11 LTS
- VS Code + extension "Blender Development"

## Cấu trúc dự án

simple_film/
├── scripts/
│ └── build_scene.py # Script chính: dựng scene, animation, render
├── assets/ # Tài nguyên bổ sung (texture, model...)
├── renders/ # Video/ảnh render ra (không lưu trên git)
└── README.md


## Cách chạy
1. Mở Blender, mở VS Code trong thư mục dự án.
2. Chạy lệnh "Blender: Start" trong VS Code (Ctrl+Shift+P) để kết nối tới Blender.
3. Mở file `scripts/build_scene.py`.
4. Chạy "Blender: Run Script" (Ctrl+Shift+P) để dựng scene và render.
5. File video kết quả sẽ xuất tại `renders/output.mp4`.

## Nội dung scene
- 1 khối lập phương màu xanh dương, tự xoay 360 độ trong 2 giây (60 frame, 30fps).
- Camera và ánh sáng cố định.
- Render bằng Eevee, xuất video MP4 (H264), độ phân giải 1280x720.