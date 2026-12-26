# F3. Part Design – toàn bộ công cụ

**Mục tiêu:** biết từng lệnh tạo, khoét, hoàn thiện, nhân bản. File mẫu: [`samples/03-part-design.FCStd`](../../samples/03-part-design.FCStd), mỗi Body là một lệnh.

Nguyên tắc: **1 Body = 1 khối liền**. Các feature chồng lên nhau theo thứ tự trong cây; feature cuối (Tip) là kết quả.

## 3.1 Thêm vật liệu

![Thêm vật liệu](../img/full/pd-1.png)

| Lệnh | Cần gì | Tuỳ chọn đáng nhớ |
|---|---|---|
| **Pad** | 1 sketch kín | *Length*, *Up to first*, *Up to last*, *Up to face*, *Up to shape*; *One side / Two sides / Symmetric*; **Taper angle** (vát thành) |
| **Revolve** | Nửa tiết diện + trục | Tiết diện không được cắt ngang trục. Góc < 360° được |
| **Additive Loft** | ≥ 2 sketch trên các mặt khác nhau | *Ruled* = mặt thẳng, *Closed* = nối vòng |
| **Additive Pipe** | Tiết diện + đường dẫn | Tiết diện vuông góc với đầu đường dẫn. *Corner transition* cho đường gãy góc |
| **Additive Helix** | Tiết diện + trục | *Pitch*, *Height*, *Turns*; **Cone angle** cho lò xo côn. Bước xoắn phải lớn hơn bề cao tiết diện |
| **Additive Primitive** | | Box, Cylinder, Sphere, Cone, Ellipsoid, Torus, Prism, Wedge (vd *Additive Box*) |

## 3.2 Bớt vật liệu

![Bớt vật liệu](../img/full/pd-2.png)

| Lệnh | Ghi chú |
|---|---|
| **Pocket** | Ngược của Pad. *Through all* cho lỗ xuyên. Không thấy lỗ: tick **Reversed** |
| **Hole** | Xem 3.3 |
| **Groove** | Ngược của Revolve: rãnh vòng, rãnh O-ring |
| **Subtractive Loft / Subtractive Pipe / Subtractive Helix** | Khoét phễu / rãnh theo đường / **ren** |
| **Subtractive Primitive** | Khoét bằng khối có sẵn |

Từ 26.3 các lệnh khoét có thêm *Operation = Common*: chỉ giữ phần giao thay vì cắt bỏ.

## 3.3 Lệnh Hole

![Hole](../img/full/hole.png)

Sketch chỉ cần **đường tròn hoặc điểm tại tâm lỗ**, đường kính vẽ bao nhiêu cũng được; Hole tự lấy theo tiêu chuẩn.

| Ô | Chọn |
|---|---|
| Standard | ISO metric regular/fine, UNC, UNF, UNEF, NPT, BSP, BSW, BSF, ISO tyre |
| Size | `M6x1.0`, `M8x1.25`… |
| Head type | *Counterbore* (bu lông đầu trụ chìm), *Countersink* (vít đầu côn), *Counterdrill* |
| Threaded | Bỏ tick = lỗ trơn cho bu lông xuyên qua. Tick = lỗ để ta-rô |
| **Model thread** | Vẽ ren thật. Nặng máy, chỉ bật khi in 3D |

## 3.4 Hoàn thiện (Dress-Up)

![Hoàn thiện và nhân bản](../img/full/pd-3.png)

| Lệnh | Chọn gì | Ghi chú |
|---|---|---|
| **Fillet** | Cạnh hoặc mặt | *Use all edges* bo hết. Bán kính phải nhỏ hơn cạnh kề |
| **Chamfer** | Cạnh hoặc mặt | *Equal distance*, *Two distances*, *Distance and angle* |
| **Draft** | Mặt bên + mặt trung hoà | Góc thoát khuôn, thường 1–3° |
| **Thickness** | Mặt sẽ **mở ra** | Biến khối đặc thành vỏ. *Make thickness inwards* để giữ kích thước ngoài |
| **Defeaturing** (từ 26.3) | Mặt cần xoá | Xoá lỗ, bo góc trên file STEP nhập về |

Thứ tự ít gãy: Draft → Fillet lớn → Thickness → Fillet nhỏ/Chamfer.

## 3.5 Nhân bản (Transformation)

| Lệnh | Tham số |
|---|---|
| **Mirror** | Mặt phẳng gương |
| **Linear Pattern** | Hướng, tổng dài hoặc khoảng cách, số lượng; bật được hướng thứ 2 thành lưới |
| **Polar Pattern** | Trục, góc, số lượng |
| **Multi-Transform** | Ghép nhiều phép: mẫu `multi_1` = Linear × 3, Mirror X, Mirror Y → 12 lỗ từ 1 lỗ |
| **Circular Pattern** (từ 26.3) | Vòng tròn đồng tâm: khoảng cách vòng, số vòng, đối xứng |
| **Path Pattern** (từ 26.3) | Rải theo đường cong |
| **Point Pattern** (từ 26.3) | Rải vào các điểm của một sketch |

![Lệnh mới 26.3](../img/full/pd-26.png)

File [`03-part-design-26.FCStd`](../../samples/03-part-design-26.FCStd) chỉ mở được bằng 26.3 trở lên.

> **Path/Point Pattern bị lệch chỗ:** đổi trạng thái *Relative to first*. Vẽ feature gốc đúng ngay điểm đầu của đường/điểm rồi thì: Path cần **bật**, Point cần **tắt**.

Chọn nhiều feature cùng lúc (vd trụ + lỗ ren) rồi mới bấm Pattern thì cả cụm được nhân. Mẫu: `4_tru` trong bài hộp điện.

## 3.6 Tham chiếu và nhiều Body

| Lệnh | Việc |
|---|---|
| New Body, New Sketch, Attach Sketch, Edit Sketch, Validate Sketch, Check Geometry | |
| Datum Plane, Datum Line, Datum Point, Local Coordinate System | Xem F1.5. Mẫu `datum` = trụ nghiêng 30° |
| **Sub-Shape Binder** | Mượn mặt/cạnh của Body khác vào Body này, tự cập nhật. Dùng cho nắp khớp hộp |
| Shape Binder | Bản cũ của Sub-Shape Binder, chỉ còn dùng cho file cũ |
| Clone | Body mới lấy khối gốc làm nền, sửa tiếp được |
| **Boolean Operation** | Fuse / Cut / Common giữa các Body |
| Set Tip | Quay về một feature giữa chừng để chèn thêm feature sau nó |
| Move Feature After…, Move Object To… | Đổi thứ tự / chuyển Body |
| Duplicate Object, Suppressed (property) | Chép / tắt tạm feature |

> **Boolean giữa hai Body đã bị dời chỗ:** 26.3 cắt theo vị trí thật đang thấy trên màn hình, 1.1 bỏ qua Placement của Body đích. Để hai bản cho cùng kết quả, giữ Body đích ở gốc toạ độ khi làm Boolean.

## 3.7 Trình tạo sẵn (menu Part Design)

- **Involute Gear**: bánh răng thân khai → ra biên dạng, Pad lên là xong (bài 8).
- **Sprocket**: đĩa xích theo tiêu chuẩn ISO/ANSI.
- **Shaft Design Wizard**: trục bậc, kèm biểu đồ nội lực.

## 3.8 Lỗi thường gặp

| Triệu chứng | Nguyên nhân |
|---|---|
| Body ra nhiều khối rời mà **không** báo lỗi | Feature mới không chạm khối cũ. *Allow Compound* của Body mặc định đang bật nên FreeCAD cho qua. Tắt đi thì nó báo *Result has multiple solids* |
| *Wire is not closed* | Sketch hở. **Validate Sketch** |
| Fillet không tính được | Bán kính quá lớn, hoặc bo chạm bo. Giảm bán kính, bo từng cạnh |
| Feature đỏ sau khi sửa sketch cũ | Mặt/cạnh tham chiếu đã đổi. Bấm đúp feature, chọn lại |
| Helix lỗi hoặc rất chậm | Vòng ren chạm nhau. Để bước lớn hơn bề cao tiết diện ít nhất 0.01 mm |

## Bài tập

1. Trong file mẫu, bấm đúp `pad_two_1`, đổi *Two sides* thành *Symmetric* và quan sát.
2. Từ khối 40 × 30 × 20: Draft 5°, Fillet cạnh đứng 4, Thickness 1.5 mở mặt trên → khay nhựa.
3. Làm 10 bài ở F4.

[← F2](02-sketcher.md) · [F4. Mười bài vẽ →](04-bai-ve.md)
