# Chương 13. Nâng cao & sửa lỗi

## 13.1 Collision lõm

Ba cách, theo thứ tự nên thử:

1. **Khối cơ bản.** Thay mesh collision bằng vài hộp/trụ. Nhanh và ổn định nhất; ngón kẹp của arm3 làm theo cách này (11.5). Trong URDF, một link có thể có nhiều `<collision>`.
2. **Chia Body trong FreeCAD.** Tách càng chữ U thành 3 Body lồi, xuất 3 STL.
3. **Tự động chia lồi** bằng [CoACD](https://github.com/SarahWeiii/CoACD) (`pip install coacd trimesh`):

```python
import coacd, trimesh
m = trimesh.load("turret_link.stl")
parts = coacd.run_coacd(coacd.Mesh(m.vertices, m.faces), threshold=0.05)
for i, (v, f) in enumerate(parts):
    trimesh.Trimesh(v, f).export(f"turret_link_{i}.stl")
```

   Với mâm xoay của arm3, `threshold=0.05` cho ra 12 khối lồi. Tăng `threshold` để ít khối hơn.

## 13.2 Cơ cấu kín (4 khâu, gripper song song)

URDF không mô tả được vòng kín. Cách làm:

1. FreeCAD: dùng **Assembly**, solver xử lý được vòng kín.
2. URDF: cắt vòng tại một khớp, để hở.
3. MuJoCo: nối lại bằng ràng buộc:

```python
e = spec.add_equality(type=mujoco.mjtEq.mjEQ_CONNECT, name1="link_a", name2="link_b",
                      objtype=mujoco.mjtObj.mjOBJ_BODY)
e.data[:3] = [0, 0, 0.05]      # điểm nối, trong hệ trục của link_a
spec.add_exclude(bodyname1="link_a", bodyname2="link_b")   # hai link chồng nhau tại chốt
```

Thiếu dòng `add_exclude`, va chạm đẩy hai link ra khỏi nhau: thử với chốt Ø10 thì hở 5 mm, có nó thì còn 0.1 mm.

## 13.3 Kiểm tra tự động

```bash
freecadcmd arm3/tests/freecad_fk.py
```
```bash
cd arm3 && python -m pytest -q tests
```

| Test | Bắt lỗi |
|---|---|
| FK FreeCAD = URDF = MuJoCo ở 8 tư thế, sai số < 1 µm | Sai gốc, sai trục, sai thứ tự rpy |
| Trọng tâm tính từ STL = `<inertial>` | Nhầm mm/m, mesh lệch gốc |
| Khối lượng tới được MuJoCo | Quán tính bị thay thế âm thầm |
| Gắp và đặt vật | Cả chuỗi |

Đổi gốc khớp lệch đúng 1 mm là 8 test đỏ. Hãy chạy sau mỗi lần sửa CAD.

## 13.4 Sát robot thật hơn

- **Khối lượng:** cân từng link kèm động cơ, ốc, dây. Vẽ động cơ thành Body riêng với density riêng; `export_robot.py` tự gộp nhiều Body trong một link.
- **Ma sát khớp:** đo dòng điện khi quay chậm → `friction`, `damping`.
- **Servo:** ghi đáp ứng bước của khớp thật, chỉnh `kp`, `kv` cho trùng.

## 13.5 Công cụ có sẵn

Hai addon xuất robot từ FreeCAD, đáng thử khi đã hiểu nguyên lý:

- [CROSS](https://github.com/galou/freecad.cross): sinh package mô tả robot (xacro hoặc URDF) cho ROS.
- [RobotCAD](https://github.com/drfenixion/freecad.robotcad): sinh package ROS 2 kèm launch cho Gazebo và RViz.

Tôi chưa kiểm chứng hai addon này với FreeCAD 26.3. Cách làm của giáo trình ít phụ thuộc hơn: chỉ cần FreeCAD gốc và vài trăm dòng Python bạn tự sửa được.

## 13.6 Bảng tra lỗi

| Triệu chứng | Nguyên nhân thường gặp | Chương |
|---|---|---|
| Link quay quanh chỗ sai | Gốc Part không nằm trên trục khớp | 5 |
| Mesh to gấp 1000 lần | Quên đổi mm → m | 8 |
| Mesh lệch, phải chỉnh `<origin>` của visual | Xuất mesh theo world thay vì theo link | 8, 9 |
| Robot rung hoặc nổ tung trong MuJoCo | Vật liệu `Default`, quán tính quá nhỏ, `kp` quá lớn | 8, 11 |
| *inertia must satisfy A + B >= C* | Nhầm đơn vị hoặc chép sai quán tính | 8 |
| Khớp đầu tiên không quay hết | Va chạm với link đứng yên → `exclude` | 11 |
| Tay võng xuống | `kp` thấp, hoặc `effort` không đủ sức | 11 |
| Vật tuột khỏi gripper | Collision ngón là mesh, ma sát thấp | 11 |
| Ngón phải không theo ngón trái | MuJoCo cũ bỏ qua `<mimic>` | 11 |
| Mất `base_link` trong MuJoCo | `fusestatic` | 11 |
| Không thấy mesh đẹp trong MuJoCo | `discardvisual` | 11 |
| *Error opening file ... .stl* | Đường dẫn `package://` hoặc `strippath` | 10, 11 |
| *The graph must be a DAG* khi tạo joint bằng Python | `Reference1/2` trỏ vào Assembly thay vì vào chi tiết | 6 |
| Ngón kẹp bay đi khi phát Simulation | Khớp thiếu Motion | 6 |
| Script headless "thành công" nhưng không có file | `freecadcmd` luôn trả exit code 0 | 7 |

## 13.7 Dự án cuối khoá

Thêm khớp **cổ tay** `joint4` (xoay quanh trục dọc cẳng tay) vào arm3:

1. FreeCAD: tách bàn kẹp khỏi `forearm_body` thành `wrist_link`, thêm `Q.joint4`, chuyển hai ngón vào `wrist_link`.
2. `robot.json`: thêm link và khớp.
3. Xacro: thêm một dòng `cad_link` và một dòng `cad_joint`.
4. `build_mjcf.py`: thêm `joint4` vào `KP`, `KV` và keyframe; dời site `tcp`.
5. Chạy lại test. FK xanh là bạn đã làm chủ cả chuỗi.

[← Chương 12](12-ket-noi-truc-tiep.md) · [Chương 14 →](14-robot-cua-ban.md)
