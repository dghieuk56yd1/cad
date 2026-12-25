# F7. Surface – mặt cong tự do

**Mục tiêu:** dựng vỏ cong mà Loft/Pipe không làm được. File mẫu: [`samples/07-surface.FCStd`](../../samples/07-surface.FCStd).

![Surface](../img/full/surface.png)

| Lệnh | Đầu vào | Dùng khi |
|---|---|---|
| **Filling** | ≥ 1 vòng cạnh kín, thêm được cạnh/điểm bên trong | Vá lỗ, mặt phồng qua điểm định trước. Ép tiếp tuyến (G1), cong liên tục (G2) với mặt kề |
| **Fill Boundary Curves** | 2, 3 hoặc 4 cạnh nối nhau | Nhanh, mặt đẹp nhất khi có đúng 4 cạnh. Kiểu: *Stretched*, *Coons*, *Curved* |
| **Sections** | Nhiều đường song song | Thân tàu, cánh, vỏ xe |
| **Extend Face** | 1 mặt | Kéo dài mặt để cắt khối cho lố |
| **Curve on Mesh** | Mesh | Vẽ đường bám trên lưới tam giác (dựng lại từ scan) |
| **Blend Curve** | 2 cạnh | Đường nối trơn G1–G4 |

## 7.1 Quy trình vỏ cong

1. Vẽ khung đường: sketch *B-Spline From Knots* trên các Datum Plane, hoặc Draft B-Spline 3D.
2. Các đầu mút phải **trùng khít**: dùng External Projection + Coincident.
3. Dựng từng mặt bằng Filling / Fill Boundary Curves.
4. Ghép: Part **Shape Builder** → *Shell from faces* → *Solid from shell*. Vỏ mỏng: Part **3D Offset** 2 mm, bật *Fill offset* → ra khối (mẫu `Day_2mm`).
5. **Check Geometry**, rồi **New Body** để làm tiếp bằng Part Design.

## 7.2 Kiểm tra độ trơn

- Sketch: *Toggle B-Spline Curvature Comb*.
- Mặt: **Appearance > Texture Mapping**, nhìn vệt sáng có gãy ở mép nối không.

## 7.3 Lỗi thường gặp

| Triệu chứng | Cách xử lý |
|---|---|
| *Fill Boundary Curves*: `Curves are disjoint` dù các cạnh đã khít | Kiểu *Coons* từ chối cạnh B-spline: đổi sang *Stretched* hoặc *Curved* (đã gặp ở cả 1.1.3 và 26.3) |
| Mặt nhăn | Bớt điểm điều khiển, chia nhỏ vùng, bỏ ràng buộc G2 |
| *Solid from shell* không ra khối | Vỏ còn hở. Tìm khe, dựng lại mặt đó |

## Bài tập

1. Mở mẫu, đổi Z của `diem_ep` từ 28 thành 45. Mặt `Filling` phải phồng theo.
2. Dựng vỏ chuột máy tính: 4 đường biên + 1 đường sống lưng → Filling → 3D Offset 1.5.

Cần nhiều hơn (Gordon surface, sweep 2 rail, trim mặt): cài addon **Curves** (F14).

[← F6](06-draft.md) · [F8. Bảng tính, biểu thức, Link →](08-bang-tinh-bieu-thuc-link.md)
