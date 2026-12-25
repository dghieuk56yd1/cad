# F11. Mesh, đám mây điểm, dựng ngược

**Mục tiêu:** xử lý STL: sửa lỗi, giảm tam giác, đổi thành khối để sửa tiếp. File mẫu: [`samples/11-mesh.FCStd`](../../samples/11-mesh.FCStd).

![Mesh](../img/full/mesh.png)

Mesh chỉ là vỏ tam giác: không có lỗ, cạnh, bán kính. Vì vậy **không** Fillet hay Pocket được trực tiếp.

## 11.1 Workbench Mesh

| Nhóm | Lệnh |
|---|---|
| Nhập/tạo | Import Mesh…, Export Mesh…, **Mesh From Shape**, Regular Solid |
| Kiểm | **Evaluate and Repair**, Evaluate Solid, Face Info, Curvature Plot, Curvature Info, Bounding Box Info |
| Sửa | Harmonize Normals, Flip Normals, Fill Holes, Close Hole, Add Triangle, Remove Components, Remove Components Manually |
| Đổi lưới | Smooth, Refinement, **Decimate**, Scale |
| Boolean | Union, Intersection, Difference (cần cài OpenSCAD) |
| Cắt | Cut, Trim, Trim With Plane, Section From Plane, Cross-Sections |
| Tách/gộp | Merge, Split by Components, Segmentation, Segmentation From Best-Fit Surfaces |
| Trải phẳng | Unwrap Mesh, Unwrap Face |

## 11.2 CAD → mesh

**Mesh From Shape** → *Standard*: *Surface deviation* 0.05 mm, *Angular deviation* 10–15° cho in 3D. Mẫu có bản 2 mm và 0.05 mm để so mặt trụ.

## 11.3 Sửa STL tải về

1. **Evaluate and Repair** → *All above tests* → Analyze → Repair. 2. **Fill Holes** (mẫu `thung_lo` → `va_lo`). 3. **Harmonize Normals**.
4. **Evaluate Solid** phải báo kín.

> Dữ liệu quét 3D dày: Smooth rồi Decimate bớt 80 % tam giác vẫn giữ dáng (mẫu `decimate`). Mesh xuất từ CAD: **đừng** làm vậy. Khi thử với một chi tiết CAD, thể tích tụt từ 24891 xuống 6471 mm³. Muốn nhẹ hơn thì tạo lưới lại với độ lệch lớn hơn.

## 11.4 STL → khối để sửa

1. Part > **Shape From Mesh** (tolerance 0.05–0.1). 2. Part > **Convert to Solid**. 3. Part > **Refine Shape** (gộp mặt phẳng). 4. **Check Geometry**. 5. **New Body** → Part Design tiếp.

Hợp với STL dưới ~10 000 tam giác, nhiều mặt phẳng. Mặt trụ sau khi đổi vẫn là nhiều dải phẳng: nếu cần chuẩn, đo rồi **vẽ lại** đè lên mesh, thường nhanh hơn.

## 11.5 Khoét lỗ trên STL

Đổi thành khối (11.4) → Part **Cut** → Mesh From Shape lại. Đừng tin boolean trực tiếp trên mesh: khi viết mẫu, `Mesh.difference()` trong Python cho 14996 mm³ thay vì 11968, mà kiểm kín vẫn báo đạt. Cách qua khối ra 11978.

## 11.6 Points, Reverse Engineering, Inspection

| Workbench | Lệnh | Dùng |
|---|---|---|
| **Points** | Import Points…, Export Points…, Convert to Points, Structured Point Cloud, Merge Point Clouds, Cut Point Cloud | Đám mây điểm `.asc .pcd .ply .e57` |
| **Reverse Engineering** | Approximate B-Spline Surface…, Approximate B-Spline Curve…, Plane, Cylinder, Sphere, Polynomial Surface; Mesh Segmentation…, Manual Segmentation…, From Components, Wire From Mesh Boundary…; Poisson…, Structured Point Clouds, Refinement | Ép mặt chuẩn vào vùng quét |
| **Inspection** | **Visual Inspection**, Inspection… | Tô màu sai lệch giữa bản quét và CAD |

Quy trình dựng ngược: dọn mesh → đặt lại gốc toạ độ (Placement) → *Cross-Sections* lấy tiết diện → *Approximate B-Spline Curve* hoặc vẽ sketch đè lên → Pad/Loft → *Visual Inspection* so với mesh, sai lệch < 0.2 mm là đạt.

## Bài tập

1. Mở mẫu, chạy *Evaluate and Repair* cho `thung_lo` và `va_lo`, so kết quả.
2. Tải một STL bất kỳ, khoét lỗ Ø5 theo 11.5, xuất lại, kiểm *Evaluate Solid*.
3. Xuất `02-mat-bich` ra STL, làm như không có file gốc, vẽ lại bằng Part Design rồi so bằng *Visual Inspection*.

[← F10](10-techdraw.md) · [F12. FEM →](12-fem.md)
