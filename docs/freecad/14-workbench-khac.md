# F14. BIM, Robot, OpenSCAD, Material, addon

**Mục tiêu:** biết các workbench còn lại làm gì để tìm đúng chỗ khi cần. Chương này là bảng tra; không có file mẫu kèm theo.

## 14.1 BIM – nhà cửa

Thứ tự: **BIM Setup** (đơn vị, tầng) → **Setup Project** → **Site** → **Building** → **Level** → vẽ tường.

| Nhóm | Lệnh | Phím |
|---|---|---|
| Kết cấu | **Wall**, Curtain Wall, Column, Beam, **Slab**, Truss, Custom Rebar | `W` `A`, `C` `W`, `C` `O`, `B` `M`, `S` `B`, `T` `U`, `R` `B` |
| Cửa, mái | **Door**, **Window**, Roof, Stairs, Covering (từ 26.3) | `D` `O`, `W` `N`, `R` `F`, `S` `R`, `C` `V` |
| Khác | Space (phòng, tự tính m²), Panel, Frame, Fence, Pipe, Connector, Equipment | |
| Khối chung | Profile (thép I, U, L…), Box, Shape Builder, Facebinder, Objects Library, Component, External Reference | |
| Lắp ghép | Add Component, Remove Component, Cut With Plane, Extrude Face, Array, Path/Polar/Point Link Array, Unclone, Copy, Compound | |
| Trục, mặt cắt | Axis, Axis System, Grid, **Section Plane** | `A` `X`, `S` `E` |
| Bản vẽ | 2D Drawing, Section View, Section Cut, Force 2D View Update, New Page, New View, Aligned / Horizontal / Vertical Dimension, Leader | |
| Quản lý | Manage Doors and Windows, Manage IFC Elements / Quantities / Properties, Manage Classification, Manage Layers, Views Manager, Material | |
| Bảng kê | **Schedule** (khối lượng, số cửa), Report (từ 26.3), Survey, Preflight Checks | |

Các thanh *Drafting Tools*, *Draft Snap*, *2D Tools* và nhóm Move / Rotate / Upgrade / Downgrade của BIM chính là lệnh Draft, xem [F6](06-draft.md). Union, Difference, Intersection, Extrude giống [F5](05-part.md).

Phòng 4 × 3 m trong 5 bước: Level → Polyline (gõ toạ độ) → chọn polyline + **Wall** (dày 200, cao 3000) → **Door**/**Window** click vào tường (tự khoét) → **Slab** từ polyline. Xuất **IFC** để mở trong Revit/ArchiCAD.

## 14.2 Robot – cánh tay công nghiệp 6 trục

| Lệnh | Việc |
|---|---|
| Place Robot | Đặt robot có sẵn (KUKA) hoặc file VRML + CSV |
| Trajectory, Insert in Trajectory (`A` vị trí robot, `W` vị trí chuột) | Lập quỹ đạo |
| **Edge to Trajectory** | Cạnh của chi tiết thành đường hàn/dán keo |
| Dress-Up Trajectory, Trajectory Compound | Thêm khoảng cách, tốc độ / nối quỹ đạo |
| Set Home Position, Move to Home, Set Default Orientation, Set Default Values | |
| Simulate Trajectory | Chạy thử |
| Export Trajectory: Kuka Compact / Full Subroutine | Xuất KRL |

Chỉ hợp robot 6 trục kiểu KUKA. Robot tự thiết kế thì dùng Assembly hoặc macro ([chương 6](../06-chuyen-dong-freecad.md)).

## 14.3 OpenSCAD

- Mở file `.scad`/`.csg`: cần cài chương trình OpenSCAD, trỏ đường dẫn trong Preferences.
- Replace Object, Remove Objects and Children, Explode Group, Expand Placements: dọn cây sau khi nhập.
- Refine Shape Feature, Increase Tolerance Feature, Convert Edges to Faces: sửa hình.
- Mirror / Scale / Resize Mesh Feature: biến đổi mesh.
- Thanh công cụ còn lại (Check Geometry, Primitive, Shape Builder, Cut, Union, Intersection, Extrude, Revolve) lấy từ Part, xem [F5](05-part.md).

## 14.4 Material

**Edit** mở thư viện vật liệu: khối lượng riêng, E, giới hạn chảy, nhiệt, màu hiển thị. Tạo thẻ riêng: chép một thẻ có sẵn → sửa số → lưu vào *User*. Thẻ này dùng cho **Mass Properties**, FEM và BIM.

## 14.5 Addon Manager

**Tools > Addon Manager** → tìm → Install → khởi động lại.

| Addon | Để làm gì |
|---|---|
| **Fasteners** | Bu lông, đai ốc, long đen ISO/DIN/ASME, bấm vào lỗ là gắn. Khỏi vẽ bài 4 |
| **SheetMetal** | Tôn gấp: gờ, góc, khai triển ra DXF |
| **Curves** | Gordon surface, sweep 2 rail, nối mặt (bổ sung F7) |
| **freecad.gears** | Răng nghiêng, côn, trục vít, xích |
| ThreadProfile | Ren chuẩn nhẹ hơn Helix |
| Lattice2 | Mảng phức tạp |
| Render | Ảnh như thật |
| Defeaturing | Dọn file STEP |
| RobotCAD (CROSS) | Xuất URDF, ROS 2, xem [chương 9](../09-urdf.md) |

Addon do cộng đồng viết, chạy với toàn quyền của bạn: chỉ cài cái có nhiều người dùng và còn cập nhật.

## 14.6 Không biết lệnh nằm đâu

1. **Help > What's This?** (`Shift+F1`) rồi bấm vào nút.
2. Ô tìm ở **Tools > Customize > Keyboard**: gõ tên lệnh để xem nhóm và phím.
3. Trang `wiki.freecad.org`, tìm "tên workbench + tên lệnh".

## 14.7 Học tiếp

| Hướng | Lộ trình |
|---|---|
| Cơ khí | F2 → F3 → F4 → F9 → F10 → F12 |
| In 3D, đồ gia dụng | F2 → F3 → F4 → F11 → F13 |
| Mẫu mã, vỏ hộp | F2 → F7 → F5 → F11 |
| Kiến trúc | F1 → F6 → F14 → F10 |
| Robot | F2 → F3 → F9 → [robot của bạn](../14-robot-cua-ban.md) → [arm3](../05-cau-truc-robot.md) |

[← F13](13-cam-in-3d.md) · [Mục lục](../../README.md)
