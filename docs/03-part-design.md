# Chương 3. Part Design

**Mục tiêu:** từ sketch ra khối 3D, vẽ xong một link thật của robot.

> Chương này chỉ dạy phần đủ để vẽ robot. Toàn bộ công cụ Part Design: [F3](freecad/03-part-design.md).

## 3.1 Bộ lệnh cốt lõi

| Lệnh | Việc |
|---|---|
| **Pad** | Kéo sketch thành khối |
| **Pocket** | Khoét theo sketch |
| **Hole** | Lỗ ren / lỗ bắt vít theo tiêu chuẩn |
| **Revolve** | Xoay sketch quanh trục (puly, trục bậc) |
| **Fillet / Chamfer** | Bo / vát cạnh |
| **Polar / Linear Pattern, Mirror** | Nhân bản feature |

Chi tiết robot thường đối xứng quanh trục khớp, nên hãy dùng Pad/Pocket kiểu **Symmetric**: kéo đều hai phía, mặt phẳng sketch luôn nằm giữa chi tiết.
(Trong property: `SideType = Symmetric` ở FreeCAD ≥ 1.1, `Midplane = true` ở bản cũ hơn.)

## 3.2 Thực hành: `upper_arm_body`

![4 bước vẽ cánh tay trên](img/upper-arm-steps.png)

Tiếp từ sketch ở chương 2, tất cả sketch đều đặt trên **XZ-plane**:

| # | Sketch | Feature |
|---|---|---|
| 1 | Viên thuốc 36 × 150 | **Pad** 30 mm, Symmetric |
| 2 | Chữ nhật rộng 80, cao 60, đáy ở cao độ 120 | **Pocket** 16 mm, Symmetric → tạo càng chữ U |
| 3 | Tròn Ø12, tâm trên trục đứng, cao 150 | **Pocket** 96 mm, Symmetric → lỗ khuỷu xuyên hai má |
| 4 | Tròn Ø11.6 tại gốc | **Pad** 48 mm, Symmetric → chốt vai |

Chốt nhỏ hơn lỗ 0.4 mm là khe hở để in 3D và quay được.

## 3.3 Thực hành: `base_body`

1. Sketch **XY-plane**: tròn Ø120 tại gốc → **Pad** 40 mm.
2. Sketch **XY-plane**: tròn Ø6, tâm cách gốc 50 mm → **Pocket** *Through all*. Không thấy lỗ thì tick **Reversed**.
3. Chọn Pocket → **Polar Pattern**: trục = pháp tuyến sketch, 4 lần, 360°.
4. Chọn cạnh tròn mặt trên → **Chamfer** 3 mm.

> **Pocket đi ngược hướng Pad.** Sketch nằm dưới đáy khối thì Pocket mặc định khoét ra ngoài không khí. Tick *Reversed* là xong.

## 3.4 Thói quen tốt

- Bám sketch vào **mặt phẳng gốc** (XY/XZ/YZ), hạn chế vẽ lên mặt của khối. Mặt có thể đổi tên khi bạn sửa feature trước, làm feature sau gãy (*topological naming*). FreeCAD từ 1.0 đã đỡ nhiều nhưng chưa hết hẳn.
- **Fillet/Chamfer để cuối cùng.** Chúng bám vào cạnh nên dễ gãy nhất.
- Đặt tên feature (`F2`): `pad_arm` dễ hiểu hơn `Pad003`.
- Cuối mỗi link: **Part Design > Check Geometry**, và chắc rằng Body chỉ có **1 solid**.

## Bài tập

1. Vẽ `base_body`. Kiểm tra bằng **Tools > Measure** (bản 26.3 có thêm **Mass Properties**): thể tích phải là **446.2 cm³**.
2. Vẽ xong `upper_arm_body`: thể tích phải là **167.4 cm³**. Lệch là có kích thước sai.

[← Chương 2](02-sketch.md) · [Chương 4 →](04-tham-so.md)
