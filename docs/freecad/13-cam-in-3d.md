# F13. CAM (phay CNC) và in 3D

**Mục tiêu:** từ khối 3D ra G-code phay, và ra file in 3D đúng. File mẫu: [`samples/13-cam.FCStd`](../../samples/13-cam.FCStd), kết quả [`13-cam.ngc`](../../samples/13-cam.ngc).

![CAM](../img/full/cam.png)

> **An toàn:** G-code mẫu chỉ để học, **chưa chạy trên máy thật**. Trước khi cắt: mô phỏng → chạy không phôi, Z nâng cao → tay để sẵn nút dừng khẩn.

## 13.1 Bài mẫu: tấm 80 × 50 × 10

| # | Lệnh | Thiết lập |
|---|---|---|
| 1 | **New Job** (`P` `J`) | Chọn khối. *Setup*: phôi lớn hơn 1 mm mỗi phía, gốc X0 Y0 Z0. *Output*: post processor |
| 2 | Tab **Tools** / **Add Toolbit…** (`P` `T`) | T1 dao ngón Ø5, 600 mm/ph, 12000 v/ph. T2 mũi khoan Ø5, 3000 v/ph |
| 3 | **Pocket Shape** | Đáy hốc, *Step down* 2.5 |
| 4 | **Drilling** | 4 lỗ, T2, bật *Peck* khi sâu > 3 lần đường kính |
| 5 | **Profile** | Biên ngoài, *Step down* 3 |
| 6 | **CAM Simulator** (`P` `N`) | Xem vật liệu bị cắt |
| 7 | **Sanity Check** (`P` `S`) → **Post Process** (`P` `P`) | Ra file G-code |

Kiểm file mẫu bằng mắt: X chạy ±42.5 = nửa tấm 40 + bán kính dao 2.5. Z thấp nhất −1.00: Profile cắt lố xuống bàn 1 mm, vì phôi dày hơn chi tiết 1 mm. **Phải lót ván hy sinh**, hoặc sửa *Final Depth* = 0.

## 13.2 Toàn bộ lệnh

| Nhóm | Lệnh |
|---|---|
| Chuẩn bị | New Job, Work Plane (từ 26.3), Export Template, Toolbit Library Manager, Property Bag |
| 2.5D | **Profile**, **Pocket Shape**, **Adaptive** (ăn dao đều, nhanh, ít gãy), Mill Facing (1.1 gọi là *Face*), Helix (khoét lỗ to), Slot |
| Lỗ | **Drilling**, Thread Milling |
| Khắc | Engrave (theo nét), **Vcarve** (chữ bằng dao V), Deburr (vát mép) |
| 3D | 3D Pocket. 3D Surface và Waterline phải bật tính năng thử nghiệm và cài OpenCamLib |
| Lặp | Copy Operation, Array, Simple Copy, Toggle Operation, Finish Selecting Loop |
| Phụ | Comment, Stop, Custom (G-code tự gõ), Probe |
| Kiểm | CAM Simulator, Legacy CAM Simulator, Inspect Toolpath, Sanity Check |
| Xuất | Post Process, Post Process Selected (từ 26.3) |

**Dressup** (thêm vào một nguyên công có sẵn):

| | Việc |
|---|---|
| **Tag** | Chừa vấu giữ để chi tiết không văng khi cắt đứt |
| **Ramp Entry**, Lead In/Out | Vào dao xiên / tiếp tuyến, đỡ gãy dao |
| **Dogbone** | Khoét góc trong cho mộng vuông lắp khít |
| Boundary, Boundary2, Mirror, Array, Axis Map, Drag Knife, Plunge Milling, Z Depth Correction | Giới hạn vùng, lật, lặp, quấn trục xoay, dao kéo, bù độ cong mặt bàn |

## 13.3 Tốc độ cắt

```
n (v/ph) = 1000 · Vc / (π · D)          F (mm/ph) = n · số lưỡi · fz
```

| Vật liệu (dao hợp kim) | Vc m/ph | fz với D 3–6 mm |
|---|---|---|
| Gỗ, MDF | 200–400 | 0.05–0.15 |
| Mica, POM | 100–300 | 0.05–0.10 |
| Nhôm | 100–250 | 0.02–0.05 |
| Thép thường | 60–120 | 0.01–0.03 |

Đây là khoảng tham khảo để bắt đầu; ưu tiên số của hãng dao và giảm một nửa cho máy hobby.

## 13.4 Post processor

| Bộ điều khiển | Post |
|---|---|
| GRBL (CNC mini, 3018) | `grbl` |
| LinuxCNC | `linuxcnc` |
| Mach3/4 | `mach3_mach4` |
| Marlin | `marlin` |
| Fanuc, Heidenhain… | `fanuc`, `heidenhain`… |

Bản 26.3 đổi tên post cũ thành `…_legacy`, post mới cần khai báo *Machine* trước.

## 13.5 In 3D

1. **Check Geometry** → 2. Chọn vật → **Export… > 3MF** (giữ đơn vị, tốt hơn STL) hoặc STL qua *Mesh From Shape* 0.05 mm → 3. Mở bằng PrusaSlicer, OrcaSlicer, Cura.

| Quy tắc (đầu phun 0.4) | Giá trị |
|---|---|
| Thành mỏng nhất | 0.8–1.2 mm (bội của 0.4) |
| Khe lắp trượt / lắp chặt | 0.2–0.3 / 0.1 mm mỗi bên |
| Lỗ thẳng đứng | In ra nhỏ hơn 0.1–0.3 mm, vẽ bù lên |
| Nhô ra không cần đỡ | ≤ 45° |
| Vít tự ren M3 vào nhựa | lỗ Ø2.5 |
| Insert nhiệt M3 | theo hãng, thường Ø4.0–4.2 |
| Hướng in | Lực kéo **dọc** lớp, không tách lớp |

Chamfer ở cạnh úp bàn, đừng Fillet (Fillet ở đáy bị nhô ngang).

## Bài tập

1. Mở mẫu, đổi *Final Depth* của `Bien_dang` thành 0, thêm 4 *Tag*, mô phỏng lại.
2. Vcarve tên mình lên tấm: Draft *Shape From Text* → Vcarve, dao V 60°.
3. In thử hộp + nắp (bài 3). Nắp chặt quá thì giảm gờ 0.1 mm mỗi bên.

[← F12](12-fem.md) · [F14. Workbench còn lại →](14-workbench-khac.md)
