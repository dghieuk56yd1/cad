# FreeCAD → URDF/Xacro → MuJoCo: từ số 0 tới robot biết gắp đồ

Giáo trình 13 chương, đi kèm một robot mẫu chạy thật: **arm3** (3 khớp quay + gripper mimic).
Vẽ một lần trong FreeCAD, dùng được ở cả ba nơi: kéo khớp ngay trong FreeCAD, URDF/Xacro cho ROS 2, MJCF cho MuJoCo.

![arm3 trong FreeCAD](docs/img/ui.png)

## Mục lục

| Phần | Chương | Học xong làm được |
|---|---|---|
| **Cơ bản** | [1. Cài đặt & giao diện](docs/01-cai-dat-giao-dien.md) | Mở FreeCAD, xoay/zoom, hiểu cây model |
| | [2. Sketch](docs/02-sketch.md) | Vẽ biên dạng 2D ràng buộc đủ |
| | [3. Part Design](docs/03-part-design.md) | Vẽ hoàn chỉnh cánh tay trên |
| | [4. Thiết kế tham số](docs/04-tham-so.md) | Đổi 1 số, cả robot đổi theo |
| **Robot** | [5. Cấu trúc robot](docs/05-cau-truc-robot.md) | Đặt gốc link đúng trục khớp, dựng cây link |
| | [6. Chuyển động trong FreeCAD](docs/06-chuyen-dong-freecad.md) | Slider, kéo chuột, animation |
| | [7. Python trong FreeCAD](docs/07-python.md) | Viết macro, chạy không giao diện |
| | [8. Khối lượng, quán tính, mesh](docs/08-khoi-luong-mesh.md) | Xuất STL + quán tính đúng đơn vị |
| **Mô phỏng** | [9. URDF](docs/09-urdf.md) | Đọc/viết URDF, kiểm tra lỗi |
| | [10. Xacro & ROS 2](docs/10-xacro-ros2.md) | Package xacro lấy số từ CAD |
| | [11. MuJoCo](docs/11-mujoco.md) | MJCF, servo, gắp vật |
| **Nâng cao** | [12. Nối FreeCAD ↔ MuJoCo](docs/12-ket-noi-truc-tiep.md) | Slider FreeCAD lái robot MuJoCo và ngược lại |
| | [13. Nâng cao & sửa lỗi](docs/13-nang-cao-sua-loi.md) | Collision lõm, cơ cấu kín, bảng tra lỗi |

Học theo thứ tự. Đã biết FreeCAD: vào thẳng chương 5. Đã có URDF: vào chương 11.

## Chạy thử trong 2 phút

```bash
pip install "mujoco>=3.5" xacro pyyaml pytest
```
```bash
cd arm3/mujoco && python build_mjcf.py && python sim.py --pick
```

Để FreeCAD chạy theo: mở `arm3/cad/arm3.FCStd`, vào **Macro > Macros**, chạy `robot_panel.py`, chọn **Đi theo MuJoCo**.

## Cấu trúc

```
arm3/
├── cad/
│   ├── arm3.FCStd            model tham số (nguồn gốc duy nhất của mọi con số)
│   ├── arm3_assembly.FCStd   bản lắp ráp, kéo bằng chuột
│   ├── robot.json            màu, vật liệu, giới hạn khớp
│   ├── build_arm3.py         dựng arm3.FCStd từ đầu
│   ├── build_assembly.py     dựng arm3_assembly.FCStd
│   ├── export_robot.py       xuất STL + cad.yaml
│   └── robot_panel.py        bảng slider + cầu nối MuJoCo
├── arm3_description/         package ROS 2: urdf/ (xacro), meshes/, config/cad.yaml
├── mujoco/                   build_mjcf.py, sim.py, arm3.xml
└── tests/                    đối chiếu FreeCAD = URDF = MuJoCo
```

## Vòng lặp làm việc

```
sửa arm3.FCStd ──> export_robot.py ──> cad.yaml + STL ──┬─> xacro ──> URDF (ROS 2)
                                                        └─> build_mjcf.py ──> arm3.xml ──> sim.py
```

## Đã kiểm chứng với

FreeCAD 1.1.3 và 26.3 · MuJoCo 3.5, 3.7, 3.12, 4.2 · xacro 2.2 · ROS 2 Humble (build, robot_state_publisher; chưa mở RViz).
FreeCAD 1.0 chưa thử, nhưng script có nhánh dự phòng cho chỗ API khác biệt đã biết.
