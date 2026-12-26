# Chương 2. Sketch

**Mục tiêu:** vẽ hình 2D **ràng buộc đủ** (0 bậc tự do).

> Chương này chỉ dạy phần đủ để vẽ robot. Toàn bộ công cụ Sketcher: [F2](freecad/02-sketcher.md).

## 2.1 Vì sao phải ràng buộc đủ

Sketch chưa ràng buộc đủ vẫn dùng được, nhưng khi bạn đổi một kích thước thì phần còn thả lỏng có thể nhảy sang chỗ khác.
Với robot, điều đó nghĩa là lỗ trục lệch khỏi trục khớp mà không báo lỗi gì.

Dấu hiệu đã đủ: hình chuyển xanh lá và Tasks ghi **Fully constrained**.

![Sketch cánh tay trên](img/sketch.png)

## 2.2 Quy trình 4 bước

1. **New Body** → **New Sketch** → chọn mặt phẳng.
2. Vẽ **ước lượng**, không cần đúng kích thước.
3. Thêm ràng buộc **hình học** (trùng, tiếp tuyến, đối xứng…).
4. Thêm ràng buộc **kích thước** sau cùng.

## 2.3 Công cụ hay dùng

| Vẽ | Phím | | Ràng buộc | Phím |
|---|---|---|---|---|
| Line | `G` `L` | | Coincident (trùng điểm) | `C` |
| Rectangle | `G` `R` | | Horizontal / Vertical | `H` / `V` |
| Circle | `G` `C` | | Tangent | `T` |
| Slot | `G` `S` | | Equal | `E` |
| Trim | `G` `T` | | Symmetric | `S` |
| External Projection | `G` `X` | | **Dimension** (tự đoán loại) | `D` |
| Đường dựng (construction) | `G` `N` | | Diameter | `K` `O` |

Chỉ cần nhớ `D`: nó tự chọn ngang, dọc, bán kính hay góc theo thứ bạn click.

## 2.4 Thực hành: biên dạng cánh tay trên

Hình viên thuốc, tâm dưới ở gốc toạ độ, tâm trên cách 150 mm.

1. Part Design → **New Body** → **New Sketch** → chọn **XZ-plane** → OK.
2. `G` `S`: click tâm dưới gần gốc, tâm trên thẳng phía trên, click lần ba để chọn bề rộng.
3. `C`: click tâm dưới, rồi click gốc toạ độ → trùng nhau.
4. `C`: click tâm trên, rồi click trục đứng → tâm trên nằm trên trục.
5. `D`: click hai tâm, nhập `150 mm`.
6. `D`: click cung tròn, nhập đường kính `36 mm` (bán kính thì `18 mm`).
7. Tasks báo **Fully constrained** → **Close**.

> **Vì sao tâm dưới phải nằm ở gốc?** Đó là trục khớp vai. Đặt gốc đúng trục khớp ngay từ sketch đầu tiên thì về sau không phải bù offset ở đâu cả. Đây là quy tắc quan trọng nhất của giáo trình (chương 5).

## 2.5 Lỗi thường gặp

| Thông báo | Nguyên nhân | Cách sửa |
|---|---|---|
| *redundant constraints* | Hai ràng buộc nói cùng một điều. Ví dụ: hai đầu cạnh đã đối xứng qua trục đứng thì cạnh đó đã nằm ngang, thêm Horizontal là thừa | Click link trong Tasks để chọn cái thừa, `Delete` |
| *over-constrained / conflicting* | Hai kích thước mâu thuẫn | Xoá cái thêm sau cùng |
| Pad báo lỗi *wire is not closed* | Biên dạng hở | Kéo thử từng đỉnh, chỗ nào tách ra thì thêm Coincident |
| Sketch nhảy lung tung | Còn bậc tự do | Kéo thử xem điểm nào chạy, ràng buộc điểm đó |

## Bài tập

1. Vẽ hình chữ nhật 60 × 30 có tâm ở gốc, chỉ dùng Symmetric và 2 kích thước.
2. Vẽ 1 lỗ Ø6 cách gốc 50 mm trên trục đứng. Sẽ dùng cho chân đế ở chương 3.

[← Chương 1](01-cai-dat-giao-dien.md) · [Chương 3 →](03-part-design.md)
