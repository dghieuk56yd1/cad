# F10. TechDraw – bản vẽ kỹ thuật

**Mục tiêu:** từ khối 3D ra bản vẽ A3 có hình chiếu, mặt cắt, kích thước, xuất PDF/DXF. File mẫu: [`samples/10-techdraw.FCStd`](../../samples/10-techdraw.FCStd), kết quả [PDF](../../samples/10-techdraw.pdf).

![TechDraw](../img/full/techdraw-ui.png)

## 10.1 Làm một bản vẽ

1. **New Page From Template** → `ISO/A3_Landscape_TD.svg`. (**New Page** dùng khung mặc định.)
2. Chọn chi tiết, chọn hướng nhìn trong 3D → **New View**. Chọn thêm hướng trong bảng Tasks thì thành nhóm hình chiếu (*Projection Group*).
3. Chọn hình chiếu → **Section View** → chọn hướng cắt → OK.
4. **Dimension**: chọn cạnh/2 điểm/đường tròn rồi bấm, tự đoán kiểu.
5. Bấm đúp chấm xanh trên khung tên để điền chữ. 6. Export PDF / SVG / DXF.

**Góc chiếu:** Việt Nam/ISO dùng *first angle*, Mỹ dùng *third angle*. Đặt ở **Preferences > TechDraw > General**.

## 10.2 Hình

| Lệnh | Việc |
|---|---|
| New View, Projection Group | Hình chiếu đơn / nhóm |
| **Section View**, Complex Section View | Cắt phẳng / cắt bậc, cắt xoay theo đường tự vẽ |
| **Detail View** | Trích phóng to |
| Broken View | Cắt lìa chi tiết dài |
| Active View, Draft View, BIM View, Spreadsheet View | Ảnh chụp 3D / hình Draft / mặt cắt BIM / bảng tính lên bản vẽ |
| Clip Group, Share View, Project Shape | Khung cắt / dùng chung hình / chiếu ra 3D |
| Insert SVG, Bitmap Image | Logo, ảnh |
| View Stacking Order: Stack Top, Stack Bottom, Stack Up, Stack Down | Thứ tự đè |
| Update Template Fields, Redraw Page, Print All Pages, Toggle View Frames, Toggle View Lock, Position Section View | |

Property hay chỉnh của hình: *Scale*, *Hard Hidden* (nét khuất), *Smooth Visible*, *Hatch Scale*.

## 10.3 Kích thước

| Nhóm | Lệnh |
|---|---|
| Cơ bản | Length, Horizontal Length, Vertical Length, Radius, Diameter, Angle, Angle From 3 Points, Arc Length, Area Annotation |
| Bao | Horizontal Extent, Vertical Extent |
| Nối tiếp | Horizontal / Vertical / Oblique **Chain** Dimension |
| Từ chuẩn chung | Horizontal / Vertical / Oblique **Coordinate** Dimension |
| Vát mép | Horizontal / Vertical Chamfer Dimension |
| Trục đo | Axonometric Length Dimension |
| Sắp xếp | Align … Chain Dimensions, Cascade … Dimensions |
| Chữ | Insert '⌀' Prefix, Insert '□' Prefix, Insert 'n×' Prefix, Remove Prefix, Increase / Decrease Decimal Places, Customize Format Label |
| Sửa | Repair Dimension References khi kích thước mất gốc sau khi sửa model |

**Dung sai:** bấm đúp kích thước → *Over tolerance* +0.02, *Under tolerance* −0.01, hoặc *Theoretically exact*. **Lắp ghép:** Hole/Shaft Fit → chọn H7/g6, trị số tự điền.

**6 lỗ giống nhau:** ghi `6x ⌀%.1f` vào *Format Specifier*. `%.1f` là chỗ số đo thật được điền.

## 10.4 Ký hiệu và nét

| Lệnh | Việc |
|---|---|
| Centerline on Face, Centerline Between 2 Lines, Centerline Between 2 Points | Đường tâm |
| **Circle Centerlines**, **Bolt Circle Centerlines** | Dấu tâm lỗ / vòng chia lỗ |
| Cosmetic Thread Hole/Bolt – Side View / Bottom View | Ký hiệu ren (không cần vẽ ren thật) |
| Balloon Annotation, Leader Line, Text Annotation (1.1) / Rich Text Annotation | Số thứ tự, đường dẫn, chữ |
| **Surface Finish Symbol**, **Weld Symbol** | Độ nhám, mối hàn |
| Image Hatch, Geometric Hatch | Mặt cắt vật liệu (mẫu .svg / .pat) |
| Cosmetic Vertex, Midpoint Vertices, Quadrant Vertices, Cosmetic Intersection Vertices, Offset Vertex | Điểm phụ để bắt kích thước |
| Cosmetic Line Through 2 Points, Cosmetic Parallel Line, Cosmetic Perpendicular Line, Cosmetic 1/2/3 Point Circle, Cosmetic Arc | Nét phụ |
| Extend Line, Shorten Line, Edit Line Appearance, Change Line Attributes, Select Line Attributes…, Toggle Edge Visibility, Remove Cosmetic Object | Sửa nét |
| Align Vertices/Edge Vertically / Horizontally, Arc Length Annotation | Xoay hình cho thẳng |

## 10.5 Xuất

| Lệnh | Dùng cho |
|---|---|
| Export Page as PDF | In, gửi khách |
| Export Page as SVG | Chỉnh tiếp trong Inkscape |
| Export Page as DXF | Mở trong AutoCAD. Để cắt laser nên xuất từ khối (F6.6), không từ trang vẽ |

In PDF nhớ chọn **100 %**, tắt *Fit to page*, rồi đo thử một kích thước trên giấy.

## 10.6 Kiểm trước khi gửi xưởng

- [ ] Đủ kích thước dựng lại được chi tiết, không ghi trùng
- [ ] Có mặt cắt cho mọi lỗ/hốc bên trong
- [ ] Dung sai ở chỗ lắp ghép, độ nhám ở mặt gia công
- [ ] Khung tên: tên, vật liệu, tỉ lệ, góc chiếu, số lượng, đơn vị

## Bài tập

1. Dựng lại bản vẽ mẫu từ `02-mat-bich`: hình bằng, cắt A-A, trích B 2:1, hình chiếu trục đo.
2. Vẽ bản vẽ giá đỡ chữ L (bài 1) đủ kích thước, rồi đưa bạn khác vẽ lại chỉ từ bản vẽ. Thể tích phải ra 26.67 cm³.
3. Bản vẽ lắp có Exploded View + Balloon + BOM cho bài tập 2 của F9.

[← F9](09-assembly.md) · [F11. Mesh →](11-mesh-scan.md)
