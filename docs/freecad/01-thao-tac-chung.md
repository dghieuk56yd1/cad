# F1. Thao tác chung

**Mục tiêu:** dùng thạo những thứ workbench nào cũng có: nhìn, chọn, đo, di chuyển, nhóm, nhập/xuất.

## 1.1 Nhìn (menu View)

| Lệnh | Phím | Việc |
|---|---|---|
| Fit All / Fit Selection | `V` `F` / `V` `S` | Vừa màn hình / vừa phần đang chọn |
| Isometric, Front, Top, Right, Rear, Bottom, Left | `0`–`6` | Góc nhìn chuẩn. Dimetric, Trimetric nằm trong **Axonometric** |
| Home | `Home` | Về góc nhìn mặc định |
| Align to Selection | | Nhìn thẳng góc vào mặt đang chọn |
| Orthographic View / Perspective View | `V` `O` / `V` `P` | Chiếu song song (nên dùng khi vẽ) / phối cảnh |
| Box Zoom, Zoom In, Zoom Out | `Ctrl+B`, `Ctrl++`, `Ctrl+-` | Phóng theo khung |
| Rotate Left / Rotates Right | `Shift+←` / `Shift+→` | Xoay màn hình 90° |
| Store Working View / Recall Working View | `Shift+End` / `End` | Nhớ rồi quay lại một góc nhìn |
| Freeze Display | | Lưu nhiều góc nhìn (Freeze View, Save Views…, Load Views…, Clear Views) |
| **Draw Style** | | As Is, Points, Wireframe, Hidden Line, No Shading, Shaded, Flat Lines |
| **Clipping View** | | Cắt ngang để nhìn bên trong, không sửa vật |
| Bounding Box, Toggle Axis Cross | , `A` `C` | Khung bao, trục toạ độ |
| Toggle Transparency, Appearance, Random Color, Texture Mapping | `V` `T`, `Ctrl+D` | Màu, độ trong, vân bề mặt |
| Document Window: Docked, Undocked, Fullscreen; New 3D View | `V` `D`, `V` `U`, `F11` | Tách cửa sổ, mở 2 góc nhìn cùng một file |
| Toggle Bottom Panels, Overlay Docked Panel | `Ctrl+0` | Ẩn/hiện, làm trong suốt các bảng |

## 1.2 Chọn

- `Ctrl`+click: chọn thêm. `Ctrl+A`: Select All. Click lại lần nữa vào mặt đang chọn: chọn lên cả vật.
- **Selection Filter** (toolbar): Vertex Selection, Edge Selection, Face Selection, No Selection Filters. Dùng khi cần bo cạnh mà cứ dính mặt.
- **Box Selection** `Shift+B`, **Box Element Selection** `Shift+E`: quét khung.
- **Clarify Selection** `G` `G`: hiện danh sách những thứ nằm chồng dưới con trỏ, kể cả bị che.
- **Toggle Selectability**: khoá không cho click trúng vật nền.
- Visibility: Toggle Visibility `Space`, Show Selection, Hide Selection, Select Visible Objects, Show All Objects, Hide All Objects, Toggle All Objects.
- Tree View Actions: Sync View, Sync Selection, Go to Selection `T` `G`, Collapse/Expand, Selection Back / Selection Forward. Còn lại: Sync Placement, Preselection, Record Selection, Single Document / Multi Document, Initiate Dragging.

## 1.3 Sửa, hoàn tác, tính lại

| Lệnh | Phím | |
|---|---|---|
| Undo / Redo | `Ctrl+Z` / `Ctrl+Shift+Z` | Click giữ để lùi nhiều bước |
| Recompute | `F5` | Tính lại model. Dấu tick xanh trong cây = chưa tính |
| Cut, Copy, Paste, Delete, Duplicate Selection | `Ctrl+X/C/V`, `Del` | Duplicate nằm trong **Edit** |
| Toggle Edit Mode, Edit Mode (Default, Transform, Cutting, Color) | | Bấm đúp vật = Default |
| Properties, Preferences | `Alt+Enter`, `Ctrl+,` | |

## 1.4 Di chuyển vật

1. **Transform** (chuột phải vào vật): kéo mũi tên hoặc cung xoay, có ô bước nhảy.
2. **Placement**: gõ số. *Position*, *Angle*, *Axis*; đổi *Rotation axis with angle* ↔ *Euler angles*.
3. **Align To…**: chọn mặt vật A, chọn mặt vật B, áp hai mặt vào nhau (dựng nhanh, không ràng buộc).
4. **Attachment**: bám theo mặt/cạnh vật khác, vật kia đổi thì nó đổi theo.

> Muốn các chi tiết giữ quan hệ khi chuyển động thì dùng Assembly (F9), không dùng 4 cách này.

## 1.5 Datum (hình tham chiếu)

**New Datum** trong nhóm *Structure*: **Datum Plane**, **Datum Line**, **Datum Point**, **Coordinate System**.
Đặt bằng *Attachment*: chọn tối đa 4 đối tượng làm mốc, chọn kiểu bám, rồi nhập *Attachment offset*.

| Muốn | Chọn mốc | Map mode |
|---|---|---|
| Mặt phẳng cách mặt A 20 mm | mặt A | *Plane face*, offset Z = 20 |
| Mặt phẳng nghiêng 30° | XY-plane | *Plane face*, xoay offset quanh X 30° |
| Mặt phẳng vuông góc đường cong | cạnh | *Normal to edge* (vẽ tiết diện cho Pipe) |
| Mặt phẳng qua 3 điểm | 3 đỉnh | *Plane by 3 points* |
| Trục giữa lỗ | cạnh tròn | *Concentric* |

## 1.6 Tổ chức file

- **New Part** (`App::Part`): thùng chứa có hệ toạ độ riêng, kéo cả nhóm đi được. **New Group**: chỉ là thư mục, không có toạ độ.
- **Variable Set**: xem F8. **Annotation Label**, **Text Document**: ghi chú trong file.
- **Link** (F8): dùng lại một chi tiết nhiều lần mà không nhân dung lượng.
- **Merge Document**: gộp file khác vào. **Save a Copy…**, **Revert**: lưu bản phụ, quay lại bản đã lưu.

## 1.7 Đo và kiểm tra (menu Tools)

| Lệnh | Việc |
|---|---|
| **Measure** | Click 1–2 phần tử: ra chiều dài, khoảng cách, góc, bán kính, diện tích, thể tích |
| **Mass Properties** (từ 26.3) | Khối lượng, trọng tâm, quán tính theo vật liệu |
| **Material** | Gán vật liệu. Vật liệu `Default` có khối lượng riêng gần bằng 0, nhớ đổi trước khi tính khối lượng |
| Units Converter | Đổi đơn vị |
| Dependency Graph | Vẽ sơ đồ cái nào phụ thuộc cái nào (cần cài Graphviz) |
| Document Utility | Bung file `.FCStd` (thực chất là file zip) |
| Scene Inspector, Edit Parameters | Gỡ lỗi, chỉnh cấu hình ẩn |
| Load Image…, Save Image…, View Turntable | Xem ảnh, chụp màn hình 3D độ phân giải cao, xoay bàn trình diễn |
| Customize | Đổi phím tắt, tự tạo toolbar |

Ít dùng: Document Information (tác giả, ghi chú của file), Close All, Print, Print Preview, Export PDF, Status Bar, Issue Camera Position, Toggle Transparent Panels, Bypass Mouse Events in Overlay Panels, Send to Python Console `Ctrl+Shift+P`, Execute Macro `Ctrl+F6`, Attach to Remote Debugger.

Đơn vị: **Preferences > General > Units**. Trong mọi ô số đều gõ được `1 in`, `2.5 cm`, `3/8 in`… theo ý mình, FreeCAD tự đổi.

## 1.8 Nhập / xuất

| Định dạng | Dùng khi | Lưu ý |
|---|---|---|
| **STEP** | Trao đổi với SolidWorks, Fusion, Inventor, gửi gia công | Giữ nguyên khối. **Chọn cái này đầu tiên** |
| IGES | Máy/phần mềm cũ | Mặc định chỉ ra **mặt**, mất khối: phải *Shape Builder* → *Shell from faces* → *Solid from shell* |
| BREP | Giữa các phần mềm dùng OpenCASCADE | |
| STL, 3MF, OBJ, PLY | In 3D, mô phỏng | Chỉ còn tam giác (F11) |
| DXF, SVG | Cắt laser, bản vẽ 2D | Xuất từ mặt/sketch phẳng |
| DWG | AutoCAD | Cần cài thêm bộ chuyển đổi (ODA hoặc LibreDWG) |
| IFC, DAE, glTF | Xây dựng, đồ hoạ | |

**File > Import…** thêm vào file đang mở, **Open…** mở thành file mới. **Export…** chỉ xuất **vật đang được chọn**.

Vẽ theo ảnh chụp: **Import…** file ảnh `.png`/`.jpg` để có mặt phẳng ảnh, bấm đúp để chỉnh tỉ lệ theo một kích thước đã biết.

## 1.9 Macro

**Record Macro** → thao tác → dừng → có file Python lặp lại đúng việc đó. **Macros** để chạy, sửa. Chi tiết: [chương 7](../07-python.md).

## Bài tập

1. Mở [`samples/05-part.FCStd`](../../samples/05-part.FCStd). Dùng *Clipping View* nhìn vào trong `Embed`.
2. Đo đường kính một lỗ và khoảng cách tâm hai lỗ trong [`02-mat-bich`](../../samples/bai-ve/02-mat-bich.FCStd).
3. Xuất `02-mat-bich` ra STEP, nhập lại, so thể tích trước và sau.

[Mục lục](../../README.md) · [F2. Sketcher →](02-sketcher.md)
