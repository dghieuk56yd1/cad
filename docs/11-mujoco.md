# Chương 11. MuJoCo

**Mục tiêu:** đưa URDF vào MuJoCo, thêm servo, gắp được vật.

```bash
pip install "mujoco>=3.5"
```

## 11.1 Xem nhanh

```bash
cd arm3/mujoco && python build_mjcf.py && python -m mujoco.viewer --mjcf=arm3.xml
```

`Space` dừng/chạy. Tab **Control** bên phải kéo servo. Giữ `Ctrl` + kéo chuột vào vật để tác dụng lực.

## 11.2 URDF nạp thẳng được, nhưng thiếu

MuJoCo đọc URDF trực tiếp. Bốn cờ cần biết, đặt trong khối `<mujoco>` của URDF:

```xml
<mujoco>
  <compiler discardvisual="false" fusestatic="false" strippath="false"/>
</mujoco>
```

| Cờ | Ý nghĩa |
|---|---|
| `discardvisual` | Mặc định với URDF là **bỏ** mesh visual. Đặt `false` để giữ |
| `fusestatic` | Mặc định với URDF là **gộp** link nối `fixed`, nên `base_link` biến mất. Đặt `false` để giữ |
| `strippath` | Từ MuJoCo 3.7 mặc định là `false`: giữ nguyên đường dẫn mesh. Bản cũ hơn tự bỏ đường dẫn, chỉ tìm tên file |
| `meshdir` | Thư mục mesh, nếu dùng `strippath="true"` |

`package://` không đọc được với bản cài từ pip, nên hãy xuất URDF bằng `mesh_dir` tương đối.

Thứ URDF không có và `build_mjcf.py` thêm vào: actuator, sensor, sàn, đèn, vật để gắp, keyframe.

## 11.3 Sửa bằng code: `MjSpec`

Đừng sửa tay `arm3.xml`: lần export sau sẽ mất. Sửa trong `build_mjcf.py`:

```python
spec = mujoco.MjSpec.from_file("arm3.urdf")
spec.worldbody.add_geom(name="floor", type=mujoco.mjtGeom.mjGEOM_PLANE, size=[1, 1, .05])

a = spec.add_actuator(name="joint2", target="joint2", trntype=mujoco.mjtTrn.mjTRN_JOINT)
a.set_to_position(kp=60, kv=3)          # lực = kp*(ctrl - q) - kv*qvel

model = spec.compile()
open("arm3.xml", "w").write(spec.to_xml())
```

## 11.4 Actuator

| Kiểu | `ctrl` là | Dùng khi |
|---|---|---|
| position | Góc đặt | Servo (Dynamixel, Feetech), dễ nhất |
| velocity | Tốc độ đặt | Bánh xe |
| motor | Mô-men | Học tăng cường, điều khiển lực |

- `effort` trong URDF thành `actuatorfrcrange`: servo không vượt được lực này.
- `armature`: quán tính rotor nhìn qua hộp số. Thêm một ít (0.005) thì mô phỏng ổn định hơn rõ rệt.
- Tinh chỉnh: tăng `kp` tới khi sai số tĩnh đủ nhỏ, rồi tăng `kv` tới khi hết dao động.

## 11.5 Va chạm: ba bẫy chắc chắn gặp

**1. Mesh collision luôn bị lấp thành khối lồi (convex hull).** Trái: hình nhìn thấy. Phải: thứ MuJoCo dùng để tính va chạm. Càng chữ U bị lấp kín:

![Convex hull](img/mujoco-collision.png)

Với arm3 điều này vô hại, vì link cha–con không va nhau. Nếu cần chỗ lõm thật (ngàm, móc), xem 13.1.

**2. Link đầu tiên kẹt cứng dù actuator vẫn ra lực.** MuJoCo tự bỏ va chạm giữa cha và con, **trừ khi cha đứng yên với world**. `base_link` đứng yên, nên mâm xoay cọ vào mặt đế: joint1 đặt 90° mà dừng ở 38°. Cách sửa:

```python
spec.add_exclude(name="base_turret", bodyname1="base_link", bodyname2="turret_link")
```

**3. Gắp vật bằng ngón dạng mesh thì trượt.** Trên MuJoCo ≤ 3.7, ngón dạng mesh lún tới 8 mm vào khối rồi tuột; chỉnh ma sát gần như không cứu được. Đổi collision của ngón sang `box` thì lún dưới 1 mm và gắp chắc trên mọi bản đã thử (3.5, 3.7, 3.12, 4.2):

```python
for g in spec.body("left_finger_link").geoms:
    if g.contype:                            # chỉ geom va chạm, không đụng visual
        g.type = mujoco.mjtGeom.mjGEOM_BOX   # MuJoCo tự khớp hộp vừa với mesh
```

Trong viewer: **Group enable** → tắt nhóm 2 (visual), bật nhóm 3 (collision) để thấy hình va chạm. Bật **Contact Point** để thấy điểm tiếp xúc lạ.

## 11.6 Mimic

Bản MuJoCo mới tự đổi `<mimic>` thành `<equality>` (3.12 chưa có, 3.14 đã có). Với bản cũ, thẻ này bị bỏ qua **im lặng** và ngón phải thả lỏng. `build_mjcf.py` tự thêm nếu thiếu.

Chỉ đặt actuator cho khớp chính (`finger_left`), không đặt cho khớp mimic.

## 11.7 Gắp vật

```bash
python sim.py --pick
```

![Gắp – nhấc – đặt](img/mujoco-pick.png)

`sim.py` có hai phần đáng đọc:

- `ik(x, y, z)`: động học ngược giải tích bằng định lý cos. Chiều dài tay lấy từ `cad.yaml`, nên đổi `L1` trong FreeCAD thì IK tự đúng.
- `pick_plan()`: danh sách `(thời điểm, tư thế)`, nội suy tuyến tính.

Vật bị trượt khỏi tay? Theo thứ tự: collision ngón là khối cơ bản chưa (11.5), rồi `friction`, `condim=4`, `kp` của ngón, và `<option cone="elliptic" impratio="10"/>`.

## Bài tập

1. Dời khối đỏ tới (0.15, 0.05) và sửa `pick_plan` để gắp.
2. Đổi `kp` của joint2 thành 5. Tay võng bao nhiêu độ? Vì sao?

[← Chương 10](10-xacro-ros2.md) · [Chương 12 →](12-ket-noi-truc-tiep.md)
