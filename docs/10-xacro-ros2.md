# Chương 10. Xacro & ROS 2

**Mục tiêu:** viết xacro không chứa số đo nào. Số lấy từ CAD, xacro chỉ lo cấu trúc.

## 10.1 Xacro = URDF có biến và hàm

| Cú pháp | Việc |
|---|---|
| `<xacro:property name="r" value="0.05"/>` rồi `${r*2}` | Biến, tính toán |
| `<xacro:macro name="..." params="...">` | Hàm sinh ra link/joint |
| `<xacro:arg name="gripper" default="true"/>` rồi `$(arg gripper)` | Tham số dòng lệnh |
| `<xacro:if value="...">` / `<xacro:unless>` | Bật/tắt từng phần |
| `<xacro:include filename="..."/>` | Chia file |
| `xacro.load_yaml('file.yaml')` | Đọc dữ liệu ngoài |

## 10.2 Ý tưởng chính

Đừng chép số từ CAD vào xacro. Để FreeCAD ghi `cad.yaml`, xacro đọc nó:

```
arm3_description/
├── config/cad.yaml           <- FreeCAD sinh ra, không sửa tay
├── meshes/{visual,collision}/
└── urdf/
    ├── arm3.macros.xacro     <- cấu trúc, viết một lần
    └── arm3.urdf.xacro       <- file chính, tham số
```

```xml
<xacro:property name="cad" value="${xacro.load_yaml('../config/cad.yaml')}"/>

<xacro:macro name="cad_joint" params="cad name prefix">
  <xacro:property name="J" value="${cad['joints'][name]}"/>
  <joint name="${prefix}${name}" type="${J['type']}">
    <parent link="${prefix}${J['parent']}"/>
    <child link="${prefix}${J['child']}"/>
    <origin xyz="${' '.join(map(str, J['xyz']))}" rpy="${' '.join(map(str, J['rpy']))}"/>
    <axis xyz="${' '.join(map(str, J['axis']))}"/>
    ...
```

Đường dẫn tương đối được tính từ **file xacro**, nên gọi từ thư mục nào cũng được.
Đừng dùng `$(dirname)` để thay thế: với xacro 2.2 cài bằng pip nó báo *no file/directory information available*.

## 10.3 Sinh URDF

```bash
xacro arm3/arm3_description/urdf/arm3.urdf.xacro > arm3.urdf
```

Không có ROS vẫn chạy được (`pip install xacro`). Các biến thể:

```bash
xacro arm3/arm3_description/urdf/arm3.urdf.xacro gripper:=false > arm3_no_gripper.urdf
```
```bash
xacro arm3/arm3_description/urdf/arm3.urdf.xacro dual:=true > arm3_dual.urdf
```

`dual:=true` gọi macro `arm3` hai lần với `prefix` khác nhau: một robot hai tay mà không chép dòng nào.

## 10.4 Chạy trong ROS 2

```bash
ln -s "$PWD/arm3/arm3_description" ~/ros2_ws/src/
```
```bash
cd ~/ros2_ws && colcon build --symlink-install --packages-select arm3_description && source install/setup.bash
```
```bash
ros2 launch arm3_description display.launch.py
```

Trong RViz: **Fixed Frame** = `world`, **Add > RobotModel**, **Description Topic** = `/robot_description`. Kéo slider của `joint_state_publisher_gui`.

Đường dẫn mesh:

| Nơi dùng | Dạng |
|---|---|
| ROS 2 / RViz / Gazebo | `package://arm3_description/meshes/...` (mặc định) |
| MuJoCo, công cụ ngoài ROS | tương đối: `mesh_dir:=../arm3_description/meshes` |

## Bài tập

1. Thêm `xacro:arg` tên `mount_z` để đặt robot lên bàn cao 0.7 m.
2. Thêm link `camera_link` gắn `fixed` vào `forearm_link`, bật/tắt bằng `camera:=true`.

[← Chương 9](09-urdf.md) · [Chương 11 →](11-mujoco.md)
