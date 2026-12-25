# F2. Sketcher – toàn bộ công cụ

**Mục tiêu:** biết hết lệnh vẽ 2D, ràng buộc và sửa. File mẫu: [`samples/02-sketcher.FCStd`](../../samples/02-sketcher.FCStd).

![Sketcher](../img/full/sketcher.png)

Sketch có chữ `(free)` là cố ý chưa ràng buộc, để bạn tập.

## 2.1 Vẽ (nhóm Geometries)

| Lệnh | Phím | Cách click |
|---|---|---|
| Point | `G` `Y` | 1 điểm. Dùng làm tâm lỗ cho *Hole* |
| Polyline | `G` `M` | Click liên tiếp. Bấm `M` khi đang vẽ để đổi thẳng / vuông góc / cung tiếp tuyến |
| Line | `G` `L` | 2 điểm |
| Arc From Center / Arc From 3 Points | `G` `A` / `G` `3` `A` | Tâm–đầu–cuối / đầu–cuối–điểm giữa |
| Elliptical Arc, Hyperbolic Arc, Parabolic Arc | `G` `E` `A`, `G` `H`, `G` `J` | Cung conic |
| Circle From Center / Circle From 3 Points | `G` `C` / `G` `3` `C` | |
| Ellipse From Center / Ellipse From 3 Points | `G` `E` `E` / `G` `3` `E` | |
| Rectangle / Centered Rectangle / Rounded Rectangle | `G` `R` / `G` `V` / `G` `O` | Centered: click tâm rồi góc |
| Triangle, Square, Pentagon, Hexagon, Heptagon, Octagon, Polygon | `G` `P` `3`…`8`, `G` `P` `R` | Tâm rồi một đỉnh |
| Slot / Arc Slot | `G` `S` / `G` `S` `2` | Rãnh thẳng / rãnh cong |
| B-Spline / Periodic B-Spline | `G` `B` `B` / `G` `B` `P` | Click điểm điều khiển (cong không đi qua điểm) |
| B-Spline From Knots / Periodic B-Spline From Knots | `G` `B` `I` / `G` `B` `O` | Cong **đi qua** các điểm |
| Text (từ 26.3, thử nghiệm) | | Chữ trong sketch |
| **Toggle Construction Geometry** | `G` `N` | Đổi nét thật ↔ nét dựng. Nét dựng không tạo khối |

`Esc`, chuột phải hoặc *Stop Operation*: thoát lệnh. Ở khung *Tasks*, mỗi lệnh có ô nhập số ngay lúc vẽ.

## 2.2 Ràng buộc hình học

| Lệnh | Phím | Khoá được gì | Bớt DoF |
|---|---|---|---|
| Coincident Constraint | `C` | 2 điểm trùng; điểm nằm trên cạnh; 2 đường tròn đồng tâm | 2 (hoặc 1) |
| Horizontal/Vertical Constraint | `A` | Tự chọn ngang hoặc dọc. Riêng: Horizontal Constraint `H`, Vertical Constraint `V` | 1 |
| Parallel Constraint | `P` | Song song | 1 |
| Perpendicular Constraint | `N` | Vuông góc | 1 |
| Tangent/Collinear Constraint | `T` | Tiếp tuyến; 2 đoạn thẳng → thẳng hàng | 1 |
| Equal Constraint | `E` | Bằng độ dài / bán kính | 1 |
| Symmetric Constraint | `S` | 2 điểm đối xứng qua đường hoặc điểm | 2 |
| Block Constraint | `K` `B` | Đóng băng cả hình (hợp với B-spline nhập từ ngoài) | hết |
| Refraction Constraint | `K` `W` | Khúc xạ ánh sáng, chỉ dùng trong quang học | 1 |
| Group Constraint (từ 26.3) | | Gom nhiều hình thành một khối cứng | |

**Tiếp tuyến tại đầu mút:** chọn 2 *điểm đầu* rồi bấm `T`. Một lệnh vừa nối vừa tiếp tuyến. Chọn 2 *đường* thì chỉ tiếp tuyến, chưa nối.

## 2.3 Ràng buộc kích thước

| Lệnh | Phím |
|---|---|
| **Dimension** – tự đoán, dùng cái này là đủ 90% | `D` |
| Horizontal Dimension / Vertical Dimension | `L` / `I` |
| Distance Dimension | `K` `D` |
| Radius Dimension / Diameter Dimension / Radius/Diameter Dimension | `K` `R` / `K` `O` / `K` `S` |
| Angle Dimension | `K` `A` |
| Lock Position (ghim cả x và y) | `K` `L` |

![Ràng buộc](../img/full/sketch-rang-buoc.png)

- **Toggle Driving/Reference Constraints** `K` `X`: đổi kích thước điều khiển (đỏ) thành **kích thước tham chiếu** (chỉ đọc). Trong hình là số 28.2843.
- **Toggle Constraints** `K` `Z`: tắt tạm một ràng buộc.
- Đặt tên khi nhập số (`rong`, `cao`) rồi dùng làm biến: ở sketch mẫu `cao = .Constraints.rong * 0.7`. Dấu chấm đầu = chính sketch này.

## 2.4 Sửa (nhóm Sketcher Tools)

| Lệnh | Phím | Việc |
|---|---|---|
| Fillet / Chamfer | `G` `F` `F` / `G` `F` `C` | Bo / vát góc: click đỉnh hoặc 2 cạnh |
| Trim Edge | `G` `T` | Xoá đoạn thừa tới giao điểm |
| Split Edge | `G` `Z` | Tách cạnh thành 2 tại chỗ click |
| Extend Edge | `G` `Q` | Kéo dài tới cạnh khác |
| **External Projection** | `G` `X` | Lấy cạnh của khối 3D làm mốc trong sketch (nét tím) |
| External Intersection | `G` `I` | Lấy giao tuyến của mặt 3D với mặt phẳng sketch |
| Carbon Copy | `G` `W` | Chép cả sketch khác, vẫn liên kết kích thước |
| Move / Array Transform | `W` | Di chuyển; tăng số bản = mảng hàng × cột |
| Rotate / Polar Transform | `Z` `P` | Xoay; tăng số bản = mảng tròn |
| Scale | `Z` `P` `S` | Phóng to thu nhỏ |
| Offset | `Z` `T` | Tạo viền cách đều |
| Mirror | `Z` `S` | Đối xứng, vẫn giữ ràng buộc Symmetric |
| Remove Axes Alignment | `Z` `R` | Đổi ngang/dọc thành vuông góc/song song để xoay được cả hình |
| Copy Elements, Cut Elements, Paste Elements | `Ctrl+C/X/V` | Chép giữa hai sketch |
| Delete All Geometry, Delete All Constraints | | Dọn sạch |

## 2.5 B-spline

Geometry to B-Spline (đổi cung/đoạn thành spline) · Increase B-Spline Degree / Decrease B-Spline Degree · Increase Knot Multiplicity / Decrease Knot Multiplicity (bội cao = gãy góc) · Insert Knot · Join Curves (nối 2 spline).

Xem thông tin: Toggle B-Spline Degree, Toggle B-Spline Control Polygon, **Toggle B-Spline Curvature Comb** (lược cong, thấy ngay chỗ gồ ghề), Toggle B-Spline Knot Multiplicity, Toggle B-Spline Control Point Weight. Tất cả nằm trong nút **Toggle B-Spline Information Layer**.

Mẹo: spline càng ít điểm càng mượt. 4–6 điểm là đủ cho hầu hết biên dạng.

## 2.6 Quản lý sketch

| Lệnh | Việc |
|---|---|
| New Sketch, Edit Sketch, Leave Sketch, Cancel Editing (từ 26.3) | Mở, đóng, huỷ thay đổi |
| Attach Sketch / Reorient Sketch | Gắn lại sang mặt khác / đổi hướng |
| Merge Sketches, Mirror Sketch | Gộp, lật thành sketch mới |
| **Validate Sketch** | Tìm điểm tưởng trùng mà hở, sửa hàng loạt. Dùng ngay sau khi nhập DXF |
| Align View to Sketch `Q` `P`, Toggle Section View `Q` `S` | Nhìn thẳng / cắt bỏ phần khối che sketch |
| Select Under-Constrained Elements `Z` `F` | **Chỉ ra phần còn thiếu ràng buộc** |
| Select Redundant Constraints `Z` `P` `R`, Select Conflicting Constraints `Z` `P` `C` | Chỉ ra ràng buộc thừa, mâu thuẫn |
| Select Associated Constraints `Z` `K`, Select Associated Geometry `Z` `E` | Hình này có ràng buộc nào, và ngược lại |
| Select Origin, Select Horizontal Axis, Select Vertical Axis | Chọn gốc/trục khi bị che |
| Toggle Internal Geometry, Toggle Circular Helper for Arcs, Switch Virtual Space `Z` `Z` | Ẩn bớt cho đỡ rối |
| Toggle Grid, Toggle Snap, Rendering Order | Lưới, bắt điểm |

## 2.7 Đếm bậc tự do

Mỗi hình thêm vào có sẵn: điểm 2, đoạn thẳng 4, đường tròn 3, cung 5, ellipse 5. Ràng buộc trừ dần tới 0.

Ví dụ hình chữ nhật: 4 đoạn × 4 = 16 → 4 Coincident (−8) → 2 ngang + 2 dọc (−4) → còn 4: hai kích thước (−2) và ghim một góc vào gốc (−2) = **0**.

## Bài tập

1. Mở `rb_kich_thuoc`, đổi `rong` thành 80. `cao` phải tự thành 56.
2. Mở `trim (free)`: ràng buộc hai đường tròn bằng nhau, cách tâm 20, cho tới khi hiện *Fully constrained*.
3. Vẽ tấm lục giác cạnh 20 có lỗ Ø10 ở tâm và 6 lỗ Ø4 ở 6 góc, dùng *Rotate / Polar Transform* cho 6 lỗ.
4. Vẽ hình tay cầm bằng *B-Spline From Knots*, bật *Curvature Comb*, chỉnh cho lược không đổi hướng đột ngột.

[← F1](01-thao-tac-chung.md) · [F3. Part Design →](03-part-design.md)
