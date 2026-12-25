# Chương 9. URDF

**Mục tiêu:** đọc và viết được URDF, tự bắt lỗi.

## 9.1 Hai loại thẻ

URDF là một **cây**: `link` (khối cứng) nối bằng `joint`.

```xml
<?xml version="1.0"?>
<robot name="mini">
  <link name="base_link"/>

  <link name="arm_link">
    <inertial>
      <origin xyz="0 0 0.075" rpy="0 0 0"/>          <!-- trọng tâm, trong hệ trục link -->
      <mass value="0.2"/>
      <inertia ixx="4e-4" iyy="4e-4" izz="4e-5" ixy="0" ixz="0" iyz="0"/>
    </inertial>
    <visual>
      <origin xyz="0 0 0.075"/>
      <geometry><box size="0.03 0.03 0.15"/></geometry>
    </visual>
    <collision>
      <origin xyz="0 0 0.075"/>
      <geometry><box size="0.03 0.03 0.15"/></geometry>
    </collision>
  </link>

  <joint name="shoulder" type="revolute">
    <parent link="base_link"/>
    <child link="arm_link"/>
    <origin xyz="0 0 0.09" rpy="0 0 0"/>             <!-- vị trí khớp trong hệ trục CHA -->
    <axis xyz="0 1 0"/>                              <!-- trong hệ trục của khớp -->
    <limit lower="-1.57" upper="1.57" effort="5" velocity="3"/>
    <dynamics damping="0.05" friction="0.02"/>
  </joint>
</robot>
```

## 9.2 Các loại khớp

| type | Chuyển động | `<limit>` |
|---|---|---|
| `fixed` | Không | Không |
| `revolute` | Quay có giới hạn | lower, upper (rad), effort (N·m), velocity (rad/s) |
| `continuous` | Quay vô hạn (bánh xe) | effort, velocity |
| `prismatic` | Trượt | lower, upper (m), effort (N), velocity (m/s) |

**mimic**: khớp chạy theo khớp khác, dùng cho gripper:

```xml
<mimic joint="finger_left" multiplier="1.0" offset="0.0"/>
```

## 9.3 Từ CAD sang URDF

| Thẻ | Lấy từ đâu |
|---|---|
| `<origin>` của joint | `Placement` của Part con khi `Q = 0` |
| `<axis>` | Trục quay của Placement |
| `<inertial>` | Vật liệu + hình khối (chương 8) |
| `<visual>/<collision>` `<origin>` | **Luôn bằng 0**, vì mesh xuất trong hệ trục link |
| `<limit>`, `<dynamics>` | Datasheet động cơ, ghi trong `robot.json` |

Nếu bạn phải chỉnh `<origin>` của visual cho khớp hình, hãy quay lại chương 5: gốc Part đang đặt sai.

## 9.4 Kiểm tra

```bash
sudo apt install liburdfdom-tools
```
```bash
check_urdf arm3.urdf
```

```
root Link: world has 1 child(ren)
    child(1):  base_link
        child(1):  turret_link
            ...
```

Checklist:

- [ ] Đúng **một** link gốc, không link nào có hai cha.
- [ ] Link gốc **không có** `<inertial>` (KDL cảnh báo). arm3 dùng link rỗng `world` nối `fixed` tới `base_link`.
- [ ] Mọi khớp động có `effort` và `velocity` khác 0.
- [ ] Mọi link động có quán tính hợp lệ.

## 9.5 URDF không làm được gì

- Vòng kín (cơ cấu 4 khâu), actuator, sensor, môi trường, tiếp xúc mềm. Những thứ này khai báo trong MJCF (chương 11) hoặc thẻ mở rộng.

## Bài tập

1. Lưu đoạn `mini` ở trên, chạy `check_urdf`.
2. Thêm `forearm_link` và khớp khuỷu cách vai 0.15 m.

[← Chương 8](08-khoi-luong-mesh.md) · [Chương 10 →](10-xacro-ros2.md)
