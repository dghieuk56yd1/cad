# F6. Draft – vẽ 2D kiểu AutoCAD, mảng, chữ, ghi chú

**Mục tiêu:** vẽ nhanh theo toạ độ, bắt điểm, tạo mảng và chữ 3D. File mẫu: [`samples/06-draft.FCStd`](../../samples/06-draft.FCStd).

![Draft](../img/full/draft.png)

**Draft hay Sketcher?** Sketcher có ràng buộc, dùng làm chi tiết. Draft không ràng buộc, gõ toạ độ và bắt điểm như AutoCAD, dùng cho mặt bằng, đường dẫn 3D, DXF, mảng.

## 6.1 Mặt phẳng làm việc và bắt điểm

- **Working Plane** (`W` `P`): Top / Front / Side, theo mặt đang chọn, hoặc tự động theo góc nhìn. Mọi nét vẽ nằm trên mặt phẳng này. **Working Plane Proxy** lưu lại để dùng tiếp.
- Khi đang vẽ: gõ `X`, `Tab`, `Y`, `Enter` để nhập toạ độ. *Relative* tính từ điểm trước, *Global* tính theo gốc file.
- Thanh **Snap**: Snap Lock (bật/tắt chung), Snap Endpoint, Snap Midpoint, Snap Center, Snap Angle, Snap Intersection, Snap Perpendicular, Snap Extension, Snap Parallel, Snap Special, Snap Near, Snap Ortho, Snap Grid, Snap Working Plane, Snap Dimensions, Toggle Grid (`G` `R`).
- Giữ `Shift` = khoá phương, giữ `Ctrl` = bắt điểm.

## 6.2 Vẽ

| Lệnh | Phím | Lệnh | Phím |
|---|---|---|---|
| Line | `L` `I` | Polyline | `P` `L` |
| Fillet | `F` `I` | Arc / Arc From 3 Points | `A` `R` / (1.1: `A` `T`) |
| Circle | `C` `I` | Ellipse | `E` `L` |
| Rectangle | `R` `E` | Polygon | `P` `G` |
| B-Spline | `B` `S` | Cubic Bézier Curve / Bézier Curve | `B` `Z` là Bézier Curve |
| Point | | Facebinder (gom các mặt chọn thành một) | `F` `F` |
| **Shape From Text** | | Hatch (tô gạch từ file .pat) | `H` `A` |

Rectangle có sẵn property *Fillet Radius*, *Rows*, *Columns*. Polyline có *Closed*, *Make Face*, *Subdivisions*.

### Chữ nổi / chữ khắc

1. **Shape From Text**: gõ chữ, cao 16 mm, chọn **file font** `.ttf`. Font phải có dấu tiếng Việt, vd DejaVu, Arial, Roboto.
2. Part **Extrude** 4 mm → chữ nổi (mẫu `Chu_noi`).
3. Khắc lên chi tiết: Part **Cut** chi tiết với khối chữ, hoặc trong Part Design kéo chữ vào Body rồi **Pocket**.

## 6.3 Sửa

| Lệnh | Phím | Việc |
|---|---|---|
| Move, Rotate, Scale, Mirror | `M` `V`, `R` `O`, `S` `C`, `M` `I` | Tick *Copy* để vừa làm vừa sao chép |
| Offset | `O` `S` | Đường cách đều |
| **Trimex** | `T` `R` | Cắt / kéo dài / đùn mặt |
| Stretch | `S` `H` | Kéo giãn vài đỉnh |
| Join / Split | `J` `O` / `S` `P` | Nối / tách polyline |
| Edit | `D` `E` | Kéo trực tiếp các điểm |
| Highlight Subelements | `H` `S` | Tô sáng đỉnh/cạnh để sửa |
| **Upgrade / Downgrade** | `U` `P` / `D` `N` | Đường → đường kín → mặt → khối, và ngược lại |
| Convert Wire/B-Spline | | Đổi qua lại |
| **Draft to Sketch** | | Đổi Draft ↔ Sketch (nhập DXF xong dùng cái này) |
| Set Slope, Flip Dimension, Clone `C` `L` | | Đặt độ dốc, lật kích thước, bản sao theo gốc |
| Shape 2D View, Force 2D View Update | | Hình chiếu 2D của khối 3D, đặt ngay trong không gian model |
| Heal | | Sửa đối tượng Draft lỗi từ file cũ |

## 6.4 Mảng (Array Tools)

| Lệnh | Việc |
|---|---|
| Array | Lưới X × Y × Z |
| Polar Array | Quanh một tâm |
| Circular Array | Nhiều vòng đồng tâm |
| **Path Array** | Dọc theo đường cong, *Align* cho xoay theo hướng (lan can, bóng đèn) |
| Point Array | Vào các điểm cho trước |
| Twisted Path Array | Dọc đường, có xoắn |
| Path Link Array, Point Link Array, Twisted Path Link Array | Như trên, dùng Link nên nhẹ hơn nhiều |

Mảng trong Draft dùng được cho **mọi vật 3D**, không riêng hình 2D.

## 6.5 Ghi chú và quản lý

- Text (`T` `E`), Dimension (`D` `I`), Label (`D` `L`), **Annotation Styles**: đổi cỡ chữ, mũi tên hàng loạt.
- **Manage Layers**, New Layer, Add to Layer: như layer AutoCAD, xuất DXF giữ nguyên layer.
- New Named Group, Add to Group, Select Group, Add to Construction Group, Toggle Construction Mode, Toggle Wireframe (`Shift+Space`), Set Style, Apply Current Style, Show Snap Toolbar.

## 6.6 DXF cho cắt laser

1. Chọn mặt phẳng của chi tiết → **Shape 2D View** (hoặc Upgrade/Downgrade lấy mặt).
2. Chọn hình 2D → **File > Export… > DXF**.
3. Nhập ngược: **Import…** DXF → chọn hết → **Draft to Sketch** → **Validate Sketch** → Pad.

Tuỳ chọn nằm ở **Preferences > Import-Export > DXF**. Kiểm tra kích thước 1 cạnh sau khi nhập: file vẽ bằng inch sẽ sai 25.4 lần.

## Bài tập

1. Vẽ mặt bằng phòng 4 × 3 m bằng Polyline gõ toạ độ, ghi kích thước.
2. Rải 12 trụ Ø10 cao 50 theo B-Spline bằng *Path Array*.
3. Khắc tên mình sâu 1 mm lên nắp hộp ở bài 3.

[← F5](05-part.md) · [F7. Surface →](07-surface.md)
