# Chương 4. Thiết kế tham số

**Mục tiêu:** đổi `L1` từ 150 thành 170 một lần, mọi thứ từ bản vẽ tới mô phỏng đổi theo.

> Chương này chỉ dạy phần đủ để vẽ robot. Đầy đủ bảng tính, biểu thức, Link: [F8](freecad/08-bang-tinh-bieu-thuc-link.md).

## 4.1 VarSet – hộp chứa biến

**Edit > Create > Variable Set** (hoặc nút `{}` trên toolbar) → đặt tên `Dim` → thêm biến:

| Tên | Kiểu | Giá trị |
|---|---|---|
| `L1` | `App::PropertyLength` | 150 mm |
| `ArmW` | `App::PropertyLength` | 40 mm |
| `ArmT` | `App::PropertyLength` | 30 mm |
| `PinD` | `App::PropertyLength` | 12 mm |

VarSet có từ FreeCAD 1.0. Spreadsheet làm được việc tương tự và hợp khi cần bảng tính, nhưng VarSet nhẹ hơn và có kiểu dữ liệu rõ ràng.

## 4.2 Gắn biến vào kích thước

Ở mọi ô nhập số, bấm nút **ƒx** (hoặc gõ `=`) rồi gõ biểu thức:

```
Dim.L1
Dim.ArmW - 4 mm
Dim.BaseD / 2 - 10 mm
Dim.ArmT + 2 * Dim.Gap
```

Quy tắc:
- Tên đối tượng + `.` + tên biến. Nếu dùng Label thì viết `<<nhãn>>.L1`.
- **Luôn ghi đơn vị** khi cộng trừ hằng số: `Dim.ArmW - 4 mm`, không viết `Dim.ArmW - 4`.
- Trong sketch: đặt tên cho ràng buộc (ví dụ `length`) thì nơi khác gọi được `sk_arm.Constraints.length`.

## 4.3 Bộ biến của arm3

| Biến | mm | Ý nghĩa | Biến | mm | Ý nghĩa |
|---|---|---|---|---|---|
| `BaseD` | 120 | Ø đế | `L2` | 120 | khuỷu → lòng bàn kẹp |
| `BaseH` | 40 | cao đế = vị trí joint1 | `ForeT` | 14 | dày cẳng tay |
| `TurretD` | 80 | Ø mâm xoay | `ForeW` | 30 | rộng cẳng tay |
| `TurretT` | 12 | dày mâm | `PinD` | 12 | Ø lỗ trục |
| `ShoulderH` | 50 | mặt đế → trục vai | `PalmW` | 64 | rộng bàn kẹp |
| `ClevisW` | 48 | bề rộng càng | `PalmT` | 12 | dày bàn kẹp |
| `ArmT` | 30 | dày cánh tay | `FingerH` | 45 | dài ngón |
| `ArmW` | 40 | rộng cánh tay | `FingerT` | 10 | dày ngón |
| `L1` | 150 | vai → khuỷu | `Gap` | 1 | khe hở mỗi bên |

Chỉ tạo biến cho thứ **dùng từ 2 nơi trở lên** hoặc **sẽ muốn đổi**. Biến hoá mọi con số làm model khó đọc.

## Bài tập

1. Mở `arm3.FCStd`, chọn `Dim`, đổi `L1` thành `170 mm`, bấm `F5`. Cẳng tay và gripper phải tự dời lên.
2. Đổi `ArmT` thành 46. FreeCAD không báo lỗi gì, nhưng hai má đỡ của mâm xoay biến mất. Vì sao? (Gợi ý: khe = `ArmT + 2*Gap`, so với `ClevisW`. Hãy sửa bằng cách cho `ClevisW` là biểu thức của `ArmT`.)
3. Đóng file **không lưu**, hoặc trả giá trị về như cũ.

[← Chương 3](03-part-design.md) · [Chương 5 →](05-cau-truc-robot.md)
