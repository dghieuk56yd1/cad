# F5. Workbench Part

**Mục tiêu:** dựng và cắt ghép khối tự do, không theo Body. File mẫu: [`samples/05-part.FCStd`](../../samples/05-part.FCStd).

**Part hay Part Design?** Một chi tiết cơ khí nhiều bước: Part Design. Ghép/cắt nhiều vật, sửa file STEP, dựng hình nhanh từ khối cơ bản, làm việc với mặt: Part. Đưa kết quả Part vào Part Design: chọn vật → **New Body** (thành *Base Feature*).

## 5.1 Khối nguyên thuỷ

Cube, Cylinder, Sphere, Cone, Torus, Tube; **Primitive** mở bảng có thêm Plane, Ellipsoid, Prism, Wedge, Helix, Spiral, Circle, Ellipse, Point, Line, Regular Polygon.
Mẹo: Cylinder có *Angle* < 360 để ra miếng quạt.

## 5.2 Từ 2D ra 3D

![Dựng khối](../img/full/part-2.png)

| Lệnh | Việc |
|---|---|
| Extrude | Kéo sketch/mặt, có *Taper*, hai phía. Bỏ *Create solid* thì ra mặt |
| Revolve | Xoay quanh trục tuỳ ý |
| Loft | Nối nhiều tiết diện |
| Sweep | Quét theo đường (chọn cạnh rồi bấm). Bật *Frenet* khi đường là xoắn ốc |
| Ruled Surface | Mặt kẻ giữa 2 cạnh |
| Face From Wires | Biến đường kín thành mặt, đường trong thành lỗ |
| Shape Builder | Ghép tay: đỉnh → cạnh → mặt → vỏ → khối |
| Project on Surface | Chiếu hình/chữ lên mặt cong theo hướng đang nhìn |

## 5.3 Cắt ghép

![Boolean](../img/full/part-1.png)

| Lệnh | Kết quả |
|---|---|
| Cut | A trừ B: **chọn A trước, B sau** |
| Union, Intersection | Hợp, giao |
| Boolean Operation | Bảng chọn đủ 4 phép |
| Section | Chỉ **đường** giao giữa hai vật |
| Cross-Sections | Cắt lát song song → các đường |
| **Join Shapes**: Connect Shapes | Nối 2 ống, tự thông lòng |
| Embed Shapes | Cắm ống B vào A: lòng B thông sang A, nhưng đầu ống B vẫn thò vào trong lòng A |
| Cutout Shape | Khoét ở A chỗ vừa khít B |
| **Split Shapes**: Boolean Fragments | Hợp nhưng giữ mọi vách ngăn (dùng cho FEM nhiều vật liệu) |
| Slice Apart / Slice to Compound | Dùng mặt B cắt A thành nhiều mảnh rời / gom chung |
| Boolean XOR | Giữ phần không chồng nhau |
| **Compound**, Explode Compound, Compound Filter | Gom nhóm không gộp khối / tách ra / lọc theo thể tích |
| Persistent Section Cut | Mặt cắt lưu lại được trong file (menu **Part**) |

So thể tích trong file mẫu: `Connect` 7074.6, `Embed` 7576.7 mm³. Chênh nhau chính là đoạn ống B thò trong lòng A mà Embed giữ lại; Connect cắt bỏ nên lòng A sạch.

## 5.4 Hoàn thiện

Fillet (nhập được **bán kính thay đổi** dọc cạnh: *Variable radius*), Chamfer, Thickness, **3D Offset** (phồng đều mọi phía), **2D Offset** (viền cách đều của mặt phẳng), Mirror, Scale, Defeaturing (xoá mặt/lỗ), Appearance per Face (tô màu từng mặt).

## 5.5 Menu Part: chuyển đổi và sửa hình

| Lệnh | Việc |
|---|---|
| Shape From Mesh → Convert to Solid | STL thành khối (F11) |
| Points From Shape | Rải điểm lên vật |
| Reverse Shapes | Lật pháp tuyến (khối có thể tích âm) |
| **Refine Shape** | Gộp các mặt đồng phẳng bị vụn sau boolean |
| Simple Copy / Transformed Copy / Shape Element Copy | Bản sao chết, không còn tham số |
| Set Tolerance | Nới dung sai để boolean chạy được |
| **Check Geometry** | Tìm lỗi hình học. Chạy trước khi in, tính FEM, xuất STEP |
| Attachment | Sửa mốc bám |
| Inspect Appearance, Inspect Material | Xem thuộc tính |

**Link Arrays** (từ 26.3): Linear Link Array, Polar Link Array, Circular Link Array, Path Link Array, Point Link Array: mảng bản sao nhẹ, xem F8.

## 5.6 Boolean không chạy thì làm gì

1. **Check Geometry** cả hai vật.
2. Hai mặt trùng khít hoặc tiếp xúc đúng một đường là ca khó nhất: dời đi 0.01 mm hoặc kéo dài dụng cụ cắt cho **lố** ra ngoài.
3. Refine Shape rồi thử lại. 4. Tăng *Fuzzy tolerance* của phép boolean lên 0.001.

## Bài tập

1. Làm nút giao ống chữ T bằng *Connect Shapes*, rồi thử lại bằng Union để thấy vách ngăn trong lòng.
2. Cube 30 cắt bởi Sphere bán kính 19 cùng tâm, giao tiếp với Cylinder → viên xúc xắc bo tròn.
3. Dùng *Slice Apart* tách vỏ hộp ở bài 3 làm hai nửa để in.

[← F4](04-bai-ve.md) · [F6. Draft →](06-draft.md)
