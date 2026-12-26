# F12. FEM – tính bền, nhiệt

**Mục tiêu:** biết chi tiết có gãy, cong bao nhiêu, và tự kiểm kết quả bằng công thức. File mẫu: [`samples/12-fem.FCStd`](../../samples/12-fem.FCStd).

![FEM](../img/full/fem.png)

**Cài:** Windows/macOS/AppImage có sẵn CalculiX và Gmsh. Cài qua `apt`: thêm `calculix-ccx gmsh`. Trỏ đường dẫn ở **Preferences > FEM**.

## 12.1 Bài mẫu: dầm công-xôn

Dầm thép 100 × 10 × 10 mm, ngàm một đầu, đẩy 200 N ở đầu kia.

| # | Làm | Nhập |
|---|---|---|
| 1 | Chọn khối → **New Analysis** (`S` `A`) | Tự tạo solver CalculiX |
| 2 | **Solid Material** (`M` `S`) | E = 210000 MPa, ν = 0.3 |
| 3 | **Fixed Boundary Condition** | Mặt đầu dầm |
| 4 | **Force Load** | Mặt cuối, 200 N, hướng theo cạnh đứng |
| 5 | **Mesh From Shape by Gmsh** | Max size 4 mm, **2nd order** |
| 6 | **Solver Job Control** → Write, Run (hoặc **Run Solver** `S` `R`) | |
| 7 | **Show Result** (`R` `S`) | Displacement, von Mises |

| | FEM | Công thức |
|---|---|---|
| Chuyển vị đầu dầm | 0.382 mm | FL³/3EI = 0.381 mm |
| Ứng suất giữa dầm | 62.6 MPa | M·c/I = 60 MPa |
| Ứng suất tại ngàm | 120.0 MPa | 120 MPa |

## 12.2 Đọc kết quả

- **Hệ số an toàn** = giới hạn chảy / von Mises lớn nhất. Thép CT3 ~240 MPa → 240 / 120 = **2**. Thường cần ≥ 1.5 tải tĩnh, ≥ 3 khi rung, va đập.
- Tham khảo: nhôm 6061-T6 ~275 MPa, PLA in 3D ~40–50 MPa dọc lớp, chỉ còn khoảng một nửa ngang lớp.
- Góc trong nhọn cho ứng suất tăng mãi khi chia lưới nhỏ: đó là điểm kỳ dị, không phải ứng suất thật. Bo góc hoặc đọc cách đó vài phần tử.
- **Kiểm hội tụ:** giảm cỡ lưới một nửa, kết quả đổi < 5 % là đủ mịn.

## 12.3 Toàn bộ lệnh theo nhóm

| Nhóm | Lệnh |
|---|---|
| Vật liệu, phần tử | Solid Material, Fluid Material, Non-Linear Mechanical Material, Reinforced Material (Concrete), Material Editor, Beam Cross Section, Beam Rotation, Shell Plate Thickness, Fluid Section for 1D Flow |
| Liên kết | **Fixed**, Displacement, Spring, Rigid Body Constraint, **Contact**, Tie Constraint (dán hai chi tiết) |
| Tải | **Force**, **Pressure**, Gravity, Centrifugal |
| Nhiệt | Initial Temperature, Temperature Boundary Condition, Heat Flux Load, Body Heat Source |
| Điện từ | Electromagnetic (1.1 gọi là Electrostatic Potential), Current Density, Magnetization Boundary Condition, Electric Charge Density |
| Dòng chảy | Initial Flow Velocity, Initial Pressure, Flow Velocity Boundary Condition |
| Hình học | Plane Multi-Point Constraint, Section Print Feature, Local Coordinate System |
| Lưới | Mesh From Shape by Netgen / Gmsh, **Mesh Refinement** (mịn cục bộ), Mesh Boundary Layer, Mesh Group, FEM Mesh to Mesh. **GMSH Refinements** (từ 26.3): Distance-Based, Shape-Based, 2D Boundary Layer, Manipulate Refinement, Advanced Refinement Types, Structured Transfinite Curve / Surface / Volume |
| Bộ giải | **CalculiX** (cơ, nhiệt), **Elmer** (đa vật lý), Mystran, Z88 |
| Phương trình Elmer | Elasticity, Deformation, Electrostatic, Electricforce, Magnetodynamic, Magnetodynamic 2D, Static Current, Flow, Flux, Heat |
| Hậu xử lý | Show Result, Purge Results, **Post Pipeline From Result** → Pipeline Branch, Apply Changes to Pipeline, Warp, Scalar Clip, Function Cut, Region Clip, Contours, Glyph, Line Clip, Data at Point Clip, Calculator Filter, Stress Linearization Plot, Create Lineplot / Histogram / Table; Filter Functions: Plane, Sphere, Cylinder, Box |
| Tiện ích | Clipping Plane on Face, Remove All Clipping Planes, **FEM Examples** (hàng chục bài giải sẵn) |

## 12.4 Loại bài toán (property *Analysis Type* của CalculiX)

| Loại | Trả lời câu hỏi |
|---|---|
| `static` | Có gãy, cong không |
| `frequency` | Tần số dao động riêng. Tránh trùng tốc độ motor |
| `buckling` | Thanh mảnh có mất ổn định khi nén. Hệ số < 1 là oằn |
| `thermomech` | Nhiệt độ, giãn nở. Cần Initial Temperature |
| `check` | Chỉ kiểm lưới |

## 12.5 Lỗi thường gặp

| Triệu chứng | Cách xử lý |
|---|---|
| Chuyển vị khổng lồ, `zero pivot` | Vật chưa bị giữ hết 6 bậc: thêm ngàm |
| `nonpositive jacobian` | Phần tử méo: giảm cỡ lưới, xoá mặt vụn (Defeaturing, Refine Shape) |
| Kết quả sai nhiều lần | Lưới bậc 1 quá cứng. Dùng 2nd order, ít nhất 2–3 lớp qua bề dày |
| Nhiều chi tiết rời nhau | Boolean Fragments + Compound Filter, hoặc Tie/Contact |

## Bài tập

1. Đổi dầm thành cao 20 mm. Công thức nói chuyển vị giảm **8 lần** (I ∝ h³), FEM ra 7.8 lần vì dầm ngắn có thêm biến dạng cắt.
2. Tính giá đỡ chữ L (bài 1): ngàm 2 lỗ trên thành đứng, 300 N xuống đế. Thử bỏ gân, so ứng suất.
3. Vẫn dầm cao 20 mm, chạy `frequency`. Công thức f = 0.1615·(h/L²)·√(E/ρ): lắc ngang (h = 10) 835 Hz, lắc đứng (h = 20) 1671 Hz. FEM ra 837 và 1632.

> Dầm vuông 10 × 10 có hai tần số trùng nhau; FreeCAD 1.1.3 báo `Values need to be unique` khi nạp kết quả, 26.3 thì không.

[← F11](11-mesh-scan.md) · [F13. CAM →](13-cam-in-3d.md)
