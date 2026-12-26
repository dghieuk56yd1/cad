# FreeCAD từ số 0: vẽ mọi thứ, rồi tới robot trong MuJoCo

Hai phần, học độc lập được:

- **Phần 1 – FreeCAD đầy đủ chức năng** (F1–F14): từng workbench, từng lệnh, có file mẫu mở ra xem được. Không dính tới robot.
- **Phần 2 – Robot** (chương 1–14): vẽ cánh tay **arm3** một lần, dùng ở ba nơi: FreeCAD, URDF/Xacro (ROS 2), MuJoCo. Chương 14 làm y vậy với **robot bạn tự vẽ**.

## Phần 1 – FreeCAD đầy đủ chức năng

![Mười bài vẽ](docs/img/full/bai-ve.png)

| Nhóm | Chương | Nội dung |
|---|---|---|
| **Nền** | [F1. Thao tác chung](docs/freecad/01-thao-tac-chung.md) | Nhìn, chọn, đo, datum, nhập/xuất |
| | [F2. Sketcher](docs/freecad/02-sketcher.md) | Mọi hình vẽ, ràng buộc, B-spline |
| | [F3. Part Design](docs/freecad/03-part-design.md) | Mọi lệnh tạo, khoét, hoàn thiện, nhân bản |
| | [F4. Mười bài vẽ](docs/freecad/04-bai-ve.md) | Giá đỡ, mặt bích, hộp, bu lông, lò xo, chai, khuỷu ống, bánh răng, núm, cánh quạt |
| **Dựng hình khác** | [F5. Part](docs/freecad/05-part.md) | Khối, boolean, sửa STEP |
| | [F6. Draft](docs/freecad/06-draft.md) | 2D kiểu AutoCAD, chữ nổi, mảng, DXF |
| | [F7. Surface](docs/freecad/07-surface.md) | Vỏ cong tự do |
| | [F8. Bảng tính, biểu thức, Link](docs/freecad/08-bang-tinh-bieu-thuc-link.md) | Một file ra nhiều cỡ |
| **Lắp và bản vẽ** | [F9. Assembly](docs/freecad/09-assembly.md) | 13 loại khớp, mô phỏng cơ cấu |
| | [F10. TechDraw](docs/freecad/10-techdraw.md) | Bản vẽ kỹ thuật, dung sai, PDF/DXF |
| **Sản xuất, tính toán** | [F11. Mesh và quét 3D](docs/freecad/11-mesh-scan.md) | Sửa STL, STL → khối |
| | [F12. FEM](docs/freecad/12-fem.md) | Tính bền, nhiệt, dao động |
| | [F13. CAM và in 3D](docs/freecad/13-cam-in-3d.md) | G-code phay, quy tắc in |
| | [F14. Workbench khác](docs/freecad/14-workbench-khac.md) | BIM, Robot, OpenSCAD, Material, addon |

Lộ trình theo mục đích: [F14.7](docs/freecad/14-workbench-khac.md#147-học-tiếp).

## Phần 2 – Robot: FreeCAD → URDF/Xacro → MuJoCo

![arm3 trong FreeCAD](docs/img/ui.png)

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
| **Robot của bạn** | [14. Robot tự vẽ → URDF, MuJoCo](docs/14-robot-cua-ban.md) | Lắp robot bất kỳ, bấm một macro ra URDF/Xacro, một lệnh ra MuJoCo |

Đã biết FreeCAD (hoặc học xong F1–F4): vào thẳng chương 5. Đã có URDF: vào chương 11. Chỉ muốn đưa robot của mình sang mô phỏng: vào chương 14.

## Chạy thử robot trong 2 phút

```bash
pip install "mujoco>=3.5" xacro pyyaml pytest
```
```bash
cd arm3/mujoco && python build_mjcf.py && python sim.py --pick
```

Để FreeCAD chạy theo: mở `arm3/cad/arm3.FCStd`, vào **Macro > Macros**, chạy `robot_panel.py`, chọn **Đi theo MuJoCo**.

## Cấu trúc

```
samples/                      file mẫu của Phần 1, mở thẳng bằng FreeCAD
├── bai-ve/                   10 bài vẽ (F4)
├── lap-rap/                  7 cơ cấu lắp ráp (F9)
└── src/                      script Python đã dựng ra các file trên
arm3/                         robot của Phần 2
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
cad2sim/                      công cụ cho robot tự vẽ (chương 14)
├── export_assembly.py        macro: Assembly bất kỳ → URDF + Xacro + STL
├── make_mujoco.py            → file MuJoCo, tự kiểm, mở xem
├── xe_2_banh/, can_truc/     hai robot mẫu, có sẵn kết quả
└── build_samples.py          script dựng hai mẫu
```

## Vòng lặp làm việc

```
sửa arm3.FCStd ──> export_robot.py ──> cad.yaml + STL ──┬─> xacro ──> URDF (ROS 2)
                                                        └─> build_mjcf.py ──> arm3.xml ──> sim.py
```

## Đã kiểm chứng với

**Phần 1:** mọi file mẫu dựng lại được, không lỗi, trên FreeCAD 1.1.3 và 26.3 (Linux); thể tích, tỉ số truyền, ứng suất đã so với công thức. File `03-part-design-26` chỉ dành cho 26.3. Lệnh có ghi "từ 26.3" không có trong 1.1. Chưa kiểm: các workbench ở F14, nhóm lệnh Points / Reverse Engineering / Inspection, G-code trên máy thật, Windows và macOS.

**Phần 2:** FreeCAD 1.1.3 và 26.3 · MuJoCo 3.5, 3.7, 3.12, 4.2 · xacro 2.2 · ROS 2 Humble (build, robot_state_publisher; chưa mở RViz).
**Chương 14:** 8 cơ cấu (xe, cần trục, 4 khâu, tay quay, bánh răng, dây đai, cụm lồng nhau, file ngoài) xuất giống nhau trên FreeCAD 1.1.3 và 26.3; MuJoCo 3.3–4.2 (thử 4 cơ cấu); `colcon build` và robot_state_publisher trên Humble. Kéo chuột tới hết giới hạn khớp xoay rồi so với MuJoCo: trùng (1.1.3 cả hai chiều, 26.3 một chiều). Chưa mở RViz.
FreeCAD 1.0 chưa thử, nhưng script có nhánh dự phòng cho chỗ API khác biệt đã biết.
