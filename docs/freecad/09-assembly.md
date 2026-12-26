# F9. Assembly – lắp ráp và cho chạy

**Mục tiêu:** dùng đủ 13 loại khớp, mô phỏng chuyển động ngay trong FreeCAD. File mẫu: [`samples/lap-rap/`](../../samples/lap-rap).

![Lắp ráp](../img/full/assembly.png)

## 9.1 Quy trình

1. **New Assembly** (`A`). 2. **Insert Component**: chọn chi tiết trong file này hoặc file khác **đã lưu**; mục **New Part** tạo chi tiết mới tại chỗ.
3. **Toggle Grounded** (`G`): ghim chi tiết đế. Chi tiết chèn đầu tiên thường được hỏi ghim luôn.
4. Chọn lần lượt hai mặt/cạnh của hai chi tiết → chọn khớp. 5. Kéo chuột thử; còn trôi thì thêm khớp.

> Mỗi khớp dựng trên **hệ toạ độ** của chỗ click: trục Z là trục xoay/trượt. Click cạnh tròn → gốc ở tâm, Z dọc trục. Sai chiều: bấm *Reverse*. Lệch: nhập *Offset*, *Rotation*.

## 9.2 Đủ 13 khớp

| Khớp | Phím | Còn tự do | Ví dụ |
|---|---|---|---|
| Fixed Joint | `F` | 0 | Bắt chặt |
| Revolute Joint | `R` | xoay 1 trục | Bản lề, ổ bi |
| Slider Joint | `S` | trượt 1 trục | Ray, xi lanh |
| Cylindrical Joint | `C` | xoay + trượt cùng trục | Trục trong lỗ trơn |
| Ball Joint | `B` | xoay 3 trục | Khớp cầu, rotuyn |
| Distance Joint | `D` | tuỳ cặp mặt | Mặt–mặt cách 12 mm, trụ–trụ, cầu–mặt |
| Parallel Joint | `N` | | Hai trục Z song song |
| Perpendicular Joint | `M` | | Hai trục Z vuông góc |
| Angle Joint | `X` | | Hai trục Z lệch 30° |
| Rack and Pinion Joint | `Q` | | Xoay ↔ trượt, nhập *bán kính lăn* |
| Screw Joint | `W` | | Xoay ↔ trượt, nhập *bước vít* |
| Gears Joint | | | Hai trục quay **ngược** chiều, nhập 2 bán kính |
| Belt Joint | | | Hai trục quay **cùng** chiều |

Bốn khớp truyền động (Rack and Pinion, Screw, Gears, Belt) **không tự giữ chi tiết**: phải có sẵn Revolute/Slider cho từng chi tiết rồi mới thêm.

Giới hạn hành trình: bấm đúp Revolute, Slider, Cylindrical → tick *Limits* → min / max.

## 9.3 Mô phỏng (Simulation, phím `V`)

![Giao diện Assembly](../img/full/assembly-ui.png)

1. **Simulation** → **Add motion**: chọn khớp Revolute/Slider/Cylindrical, nhập công thức theo `time`.
2. Nhập thời gian đầu/cuối, bước. 3. **Generate** → kéo thanh trượt hoặc bấm Play.

| Muốn | Công thức |
|---|---|
| Quay đều 1 vòng / 2π giây | `time` (rad) |
| Lắc ±45°, chu kỳ 2 s | `0.785 * sin(3.1416 * time)` |
| Trượt đều 10 mm/s | `10 * time` |

> Công thức là **vị trí tuyệt đối** của khớp, tính từ lúc hai gốc khớp trùng nhau, không phải quãng đường đi thêm. Con trượt đang ở 30 mm thì viết `30 + 10 * time`; viết `10 * time` là nó nhảy về 0, hoặc Simulation chỉ ra 1 khung hình vì cơ cấu không theo kịp.

| Mẫu | Quan hệ đã kiểm |
|---|---|
| `01-tay-quay-con-truot` | x = r·cosθ + √(l² − r²·sin²θ), r = 20, l = 60 |
| `02-bon-khau` | khoảng cách BC luôn = 60 |
| `03-banh-rang` / `04-day-dai` | θ₂ = −θ₁·15/30 / θ₂ = +θ₁·15/30 |
| `05-thanh-rang` | s = 15·θ |
| `06-vit-me` | z = 5 mm mỗi vòng |

Cả 6 mẫu đã chạy và so với công thức trên 1.1.3 và 26.3, sai số dưới 10⁻⁸. Các khớp Fixed, Cylindrical, Ball, Distance, Parallel, Perpendicular, Angle nằm trong `07-cac-khop-con-lai`.

## 9.4 Lệnh còn lại

| Lệnh | Việc |
|---|---|
| Solve Assembly `Z` | Tính lại vị trí |
| **Exploded View** `E` | Hình bung, có đường gióng, đưa được vào TechDraw |
| **Bill of Materials** `O` | Bảng kê, xuất ra bảng tính / TechDraw |
| Create Rigid Group `Y` (từ 26.3) | Khoá cứng một cụm chi tiết |
| Snapshot (từ 26.3) | Lưu vị trí hiện tại, bấm đúp để quay lại |
| Link Arrays (từ 26.3) | Rải bu lông |
| Select Component Joints, Select Components With DoFs (từ 26.3) | Tìm khớp của chi tiết / chi tiết còn trôi |
| Go to Linked Assembly, Export ASMT File | Mở cụm con / xuất cho bộ giải Ondsel |

**Cụm con:** chèn một Assembly vào Assembly khác. Property *Rigid* = true: cả cụm cứng. False: khớp bên trong vẫn chạy.

## 9.5 Lỗi thường gặp

| Triệu chứng | Nguyên nhân |
|---|---|
| Kéo thì cả cụm đi theo | Chưa Toggle Grounded chi tiết nào |
| Solver báo thừa/mâu thuẫn | Hai khớp cùng khoá một bậc. Tắt từng khớp (*Suppressed*) để tìm |
| Bánh răng quay cùng chiều | Dùng nhầm Belt, hoặc hai trục Z ngược nhau: bấm Reverse |
| Simulation đứng yên hoặc chỉ có 1 khung hình | Quên Generate lại; công thức không khớp vị trí đầu; hoặc đẩy con trượt đúng lúc tay quay ở điểm chết |

## Bài tập

1. Mở `01`, đổi công thức motion thành `0.785 * sin(3.1416 * time)`, Generate lại. Tay quay phải lắc từ −45° tới +45°.
2. Lắp bu lông + đai ốc (bài 4) vào mặt bích (bài 2) bằng Fixed Joint, rải 6 bộ, xuất BOM.
3. Ghép hai bánh răng 24 và 48 răng, m = 2 (khoảng cách trục 72 mm), cho quay.
4. Làm cơ cấu Geneva hoặc cam bằng *Distance Joint* giữa hai mặt trụ.

Đưa bản lắp ráp sang URDF và MuJoCo: [chương 14](../14-robot-cua-ban.md). Robot nhiều khớp có slider: [chương 6](../06-chuyen-dong-freecad.md).

[← F8](08-bang-tinh-bieu-thuc-link.md) · [F10. TechDraw →](10-techdraw.md)
