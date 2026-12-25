# Chương 5. Cấu trúc robot trong FreeCAD

**Mục tiêu:** tổ chức model sao cho chuyển sang URDF/MuJoCo không phải tính lại gì.

Đây là chương quan trọng nhất. Đa số lỗi "mesh bay lung tung" khi sang URDF là do bỏ qua chương này.

## 5.1 Ba quy tắc

1. **Mỗi link = một `App::Part`** (**Edit > Create > New Part**), bên trong có một hoặc nhiều Body.
2. **Gốc của Part nằm đúng trên trục khớp** nối nó với link cha.
3. **Ở tư thế 0, mọi hệ trục song song nhau** (X trước, Y trái, Z lên) → `rpy="0 0 0"` cho mọi khớp.

Khi đó ba thế giới khớp 1–1:

| FreeCAD | URDF | MuJoCo |
|---|---|---|
| `App::Part` | `<link>` | `<body>` |
| Part lồng trong Part | `<parent>` / `<child>` | body lồng nhau |
| `Placement.Base` | `<origin xyz>` | `pos` |
| Trục quay của Placement | `<axis>` | `axis` |
| `Q.joint1` | góc khớp | `qpos` |

## 5.2 Cây link của arm3

```
base_link                      gốc: tâm đáy đế
└── turret_link      joint1    xoay Z   tại z = BaseH
    └── upper_arm_link  joint2 xoay Y   tại z = ShoulderH
        └── forearm_link joint3 xoay Y  tại z = L1
            ├── left_finger_link   trượt +Y  tại z = L2
            └── right_finger_link  trượt −Y  tại z = L2   (mimic)
```

Kéo thả Part này vào Part kia trong cây để lồng. Tên đặt đúng như tên link URDF: chữ thường, `_link` ở cuối.

![Các link, vẽ trong hệ trục riêng](img/links.png)

## 5.3 Vẽ các link còn lại

`base_body` và `upper_arm_body` đã vẽ ở chương 3. Toạ độ dưới đây tính trong hệ trục **của chính link đó**.

**`turret_body`** – gốc ở tâm đáy mâm

| Sketch | Feature |
|---|---|
| XY: tròn Ø80 | Pad 12 |
| XZ: viên thuốc rộng 40, tâm trên cao 50 | Pad 48 Symmetric |
| XY: tròn Ø160 | Pocket Through all (cắt phần thò xuống dưới) |
| XZ: chữ nhật 80 × 90, đáy ở 12 | Pocket 32 Symmetric (khe cho cánh tay) |
| XZ: tròn Ø12, cao 50 | Pocket 96 Symmetric (lỗ trục vai) |

**`forearm_body`** – gốc ở trục khuỷu

| Sketch | Feature |
|---|---|
| XZ: viên thuốc rộng 30, tâm trên cao 105 | Pad 14 Symmetric |
| YZ: chữ nhật 64 × 12, đáy ở 108 | Pad 30 Symmetric (bàn kẹp) |
| XZ: tròn Ø11.6 tại gốc | Pad 30 Symmetric (chốt khuỷu) |

**`left_finger_body` / `right_finger_body`** – gốc ở mặt kẹp

| Sketch | Feature |
|---|---|
| XZ: chữ nhật 20 × 45, đáy ở 0 | Pad 10 về phía +Y (ngón trái) hoặc −Y (ngón phải) |

Thể tích để đối chiếu: turret **92.9**, forearm **75.0**, mỗi ngón **9.0 cm³**.

## 5.4 Đặt link vào vị trí bằng biểu thức

Tạo VarSet thứ hai tên `Q`: `joint1`, `joint2`, `joint3` kiểu `App::PropertyAngle`, `finger_left` kiểu `App::PropertyDistance`, tất cả bằng 0.

Chọn từng `App::Part`, tab **Data** → **Placement**, gắn ƒx:

| Link | Position | Axis | Angle |
|---|---|---|---|
| `turret_link` | z = `Dim.BaseH` | 0 0 1 | `Q.joint1` |
| `upper_arm_link` | z = `Dim.ShoulderH` | 0 1 0 | `Q.joint2` |
| `forearm_link` | z = `Dim.L1` | 0 1 0 | `Q.joint3` |
| `left_finger_link` | y = `Dim.Gap + Q.finger_left`, z = `Dim.L2` | | |
| `right_finger_link` | y = `-Dim.Gap - Q.finger_left`, z = `Dim.L2` | | |

Vậy là có động học thuận: đổi `Q.joint2` thì cánh tay, cẳng tay và gripper cùng quay, vì chúng nằm trong nhau.

Nếu khớp **bắt buộc** phải nghiêng ở tư thế 0, viết cả Placement thành tích hai phần:

```
create(<<placement>>; create(<<vector>>; 0; 0; Dim.L1); create(<<rotation>>; 0; 30; 0))
  * create(<<placement>>; create(<<vector>>; 0; 0; 0); create(<<rotation>>; create(<<vector>>; 0; 1; 0); Q.joint3))
```

Phần đầu là `<origin>` của URDF, phần sau là chuyển động của khớp.

## 5.5 Làm nhanh bằng script

`build_arm3.py` làm toàn bộ chương 2–5, rồi tự kiểm tra sketch và số solid:

```bash
freecadcmd arm3/cad/build_arm3.py
```

Chạy trong GUI (Macro > Macros) nếu muốn file lưu cả màu. Chạy bằng `freecadcmd` thì không có màu.

## Bài tập

1. Tự dựng `turret_link` và `upper_arm_link` trong file mới, gắn `Q`, đổi `Q.joint2` = 45 và quan sát.
2. Cố tình vẽ `forearm_body` với gốc ở **giữa** cẳng tay. Đổi `Q.joint3`: nó quay quanh đâu? Đó chính là lỗi hay gặp nhất khi xuất URDF.

[← Chương 4](04-tham-so.md) · [Chương 6 →](06-chuyen-dong-freecad.md)
