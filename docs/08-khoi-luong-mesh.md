# Chương 8. Khối lượng, quán tính, mesh

**Mục tiêu:** xuất từ FreeCAD đúng thứ mà URDF và MuJoCo cần, đúng đơn vị.

## 8.1 Gán vật liệu

Chọn Body → **View > Material** → chọn (ví dụ `PLA-Generic`, `Aluminum-6061-T6`).

> **Bẫy lớn:** vật liệu `Default` có khối lượng riêng **1 kg/m³**, nhẹ hơn nhựa hơn 1000 lần. Quên gán thì robot nhẹ như không khí và mô phỏng rung bần bật. `export_robot.py` từ chối xuất nếu gặp `Default`.

In 3D không đặc 100%: cân chi tiết thật, rồi tạo vật liệu riêng có density = khối lượng cân được / thể tích CAD.

## 8.2 Đơn vị

| Đại lượng | FreeCAD | URDF / MuJoCo | Nhân với |
|---|---|---|---|
| Chiều dài | mm | m | `1e-3` |
| Khối lượng | mm³ × ρ | kg | `ρ[kg/m³] · 1e-9` |
| Quán tính | mm⁵ (`MatrixOfInertia`) | kg·m² | `ρ[kg/m³] · 1e-15` |
| Góc | độ | rad | `π/180` |

```python
s = body.Shape.Solids[0]           # Body.Shape là Compound: phải lấy từng Solid
rho = body.ShapeMaterial.getPhysicalValue("Density").getValueAs("kg/m^3").Value
m   = rho * s.Volume * 1e-9
com = [v * 1e-3 for v in s.CenterOfMass]
Ixx = rho * s.MatrixOfInertia.A11 * 1e-15     # đã tính tại trọng tâm
```

Kiểm tra nhanh bằng công thức hộp `m(y² + z²)/12`. Ngón kẹp 20 × 10 × 45 mm bằng PLA: m = 11.16 g, Ixx = 1.976e-6. Script ra đúng số này.

Quán tính hợp lệ khi: `m > 0`, ba giá trị chính `> 0`, và tổng hai cái bất kỳ `≥` cái còn lại.

## 8.3 Mesh

- URDF và MuJoCo đọc **STL nhị phân**. STL không lưu đơn vị, nên hãy scale sang mét ngay lúc xuất. Khi đó URDF không cần `scale="0.001 0.001 0.001"` và không ai quên được.
- Xuất trong **hệ trục của link**, không phải world.
- Hai bộ mesh:

| | visual | collision |
|---|---|---|
| Để | Nhìn | Tính va chạm |
| Sai số (`LinearDeflection`) | 0.05 mm | 0.5 mm |

## 8.4 Xuất tự động

```bash
freecadcmd arm3/cad/export_robot.py
```

```
  base_link            1204.7 g   visual  1478 tam giác   collision  556
  turret_link           115.2 g   visual  1050 tam giác   collision  410
  ...
  joint3        upper_arm_link -> forearm_link  xyz=[0.0, 0.0, 0.15] axis=[0.0, 1.0, 0.0]
```

Kết quả: `meshes/visual/*.stl`, `meshes/collision/*.stl` và `config/cad.yaml`.

Script **đo** khớp chứ không hỏi bạn:

1. Đặt mọi biến trong `Q` về 0 → `Placement` của link chính là `<origin>`.
2. Nhích từng khớp 10° (hoặc 10 mm) → phần chênh lệch cho ra `<axis>`.
3. Trả `Q` về như cũ.

Vì vậy trục khớp trong URDF không thể lệch với thứ bạn thấy trong FreeCAD. `robot.json` chỉ giữ những gì CAD không biết: giới hạn, lực, ma sát, mimic.

## 8.5 Áp dụng cho robot của bạn

**Cách dễ:** lắp bằng Assembly rồi bấm một macro, không phải sửa script: [chương 14](14-robot-cua-ban.md).

**Cách của arm3** (model tham số, có slider):

1. Dựng cây Part + `Dim` + `Q` như chương 5.
2. Sửa `robot.json`: `links` (tên Part, màu, vật liệu) và `joints` (tên biến trong `Q`, link con, giới hạn).
3. Đổi tên file `arm3.FCStd` và thư mục `PKG` trong `export_robot.py`.

## Bài tập

1. Đổi vật liệu cẳng tay sang nhôm, xuất lại, xem `git diff` của `cad.yaml`.
2. Tính tay khối lượng đế (446.2 cm³, nhôm 2700 kg/m³), so với `cad.yaml`.

[← Chương 7](07-python.md) · [Chương 9 →](09-urdf.md)
