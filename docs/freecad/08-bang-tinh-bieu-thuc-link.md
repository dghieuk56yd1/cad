# F8. Bảng tính, biểu thức, VarSet, Link

**Mục tiêu:** một file ra nhiều cỡ sản phẩm; dùng lại chi tiết mà file vẫn nhẹ. File mẫu: [`samples/08-bang-tinh-link.FCStd`](../../samples/08-bang-tinh-link.FCStd).

![Bảng tính](../img/full/spreadsheet.png)

## 8.1 Chọn chỗ để số

| Cách | Dùng khi |
|---|---|
| Tên ràng buộc trong sketch (`Constraints.rong`) | Vài số, dùng nội bộ một sketch |
| **Variable Set** (nhóm Structure) | Chục biến, có kiểu dữ liệu rõ, sửa ngay trong bảng property |
| **Spreadsheet** | Bảng nhiều cỡ, có công thức trung gian |

## 8.2 Spreadsheet

| Lệnh | Ghi chú |
|---|---|
| New Spreadsheet, Import Spreadsheet, Export Spreadsheet | Nhập/xuất CSV; mở XLSX bằng **File > Import…** |
| Merge Cells, Split Cell | Gộp / tách ô |
| Align Left, Align Horizontal Center, Align Right, Align Top, Align Vertical Center, Align Bottom | Canh chữ |
| Bold Text, Italic Text, Underline Text | `Ctrl+B/I/U` |
| **Set Alias** | `Ctrl+Shift+A`: đặt tên cho ô, vd `B3` → `dai` |

- Ô công thức bắt đầu bằng `=`: `=40 mm`, `=B3 * 2`, `=sum(B3:B7)`.
- **Luôn ghi đơn vị** trong ô (`=40 mm`), nếu không ô kích thước sẽ báo sai đơn vị ở vài công thức.
- Alias không được trùng tên ô (`A1`), tên hàm hay đơn vị (`mm`, `m`, `N`).

## 8.3 Gắn vào model

Trong ô số bất kỳ, bấm biểu tượng **ƒx** (hoặc gõ `=`), nhập biểu thức:

| Trỏ tới | Viết |
|---|---|
| Ô bảng tính `KT` | `KT.dai` |
| VarSet `Bien` | `Bien.goc` |
| Property vật khác | `Pad.Length`, `Box.Shape.Volume` |
| Ràng buộc trong sketch | `Sketch.Constraints.rong` |
| Theo Label (tên có dấu, có cách) | `<<Tấm đế>>.Length` |
| Vật ở file khác | `ten_file#KT.dai` (file kia phải đang mở và đã lưu) |

## 8.4 Cú pháp biểu thức (đã chạy thử trên 1.1.3 và 26.3)

| Viết | Ra |
|---|---|
| `25.4 mm + 1 in` | 50.8 mm |
| `sqrt(16 mm^2)` | 4 mm |
| `5 mm > 3 mm ? 1 : 0` | 1 (điều kiện) |
| `max(1 mm; 2 mm)` | 2 mm. Tham số cách nhau bằng dấu `;` |
| `pow(2; 3)`, `mod(7; 3)`, `hypot(3; 4)`, `round(2.6)` | 8, 1, 5, 3 |
| `cos(60 deg)`, `atan2(1; 1)` | 0.5, 45° |
| `average(1; 2; 6)` | 3 |
| `create(<<vector>>; 1; 2; 3)` | Vector |

> **Bẫy đơn vị:** `1/2 in` được hiểu là `1 / (2 in)`, ra 0.0197 **1/mm**. Muốn nửa inch thì viết `(1/2) * 1 in` hoặc `0.5 in`.

## 8.5 Một bảng, ba cỡ

Mẫu `KT`: ô `B1` chọn cỡ, cột F lấy cỡ đang dùng:

```
F3 (alias dai)  =co == 1 ? B3 : (co == 2 ? C3 : D3)
```

`tam_pad.Length = KT.day`, số lỗ của Linear Pattern = `KT.solo`, dài pattern = `KT.dai - 16 mm`.

| B1 | Cỡ | Thể tích phải ra |
|---|---|---|
| 1 | S 40 × 20 × 5, 2 lỗ | 3717.3 mm³ |
| 2 | M 60 × 30 × 6, 3 lỗ | 10291.1 mm³ |
| 3 | L 90 × 40 × 8, 5 lỗ | 27669.0 mm³ |

Tự động hơn: chuột phải vào ô → **Configuration Table…**, cho danh sách thả xuống ngay trong property.

## 8.6 Link: bản sao nhẹ

| Lệnh | Việc |
|---|---|
| **Make Link** | Bản sao tham chiếu, sửa gốc thì mọi bản đổi. Đặt `Element Count` > 0 thành **mảng** |
| Make Sub-Link | Link tới một phần tử con |
| Replace With Link | Thay bản sao nặng bằng link |
| Unlink, Import Links, Import All Links | Tách ra, kéo vật từ file ngoài vào file này |
| Go to Linked Object, Go to Deepest Linked Object, Select All Links | Tìm về gốc / tìm mọi bản |
| Linear / Polar / Circular / Path / Point Link Array (từ 26.3) | Mảng link có sẵn tham số |

| | Copy | Clone | Link |
|---|---|---|---|
| Sửa gốc thì đổi theo | không | có | có |
| Nặng file | nhiều | nhiều | gần như không |
| Đổi màu riêng | có | có | có (*Override Material*) |
| Cắt/bo tiếp được | có | có | không trực tiếp |

## Lỗi thường gặp

| Triệu chứng | Cách xử lý |
|---|---|
| *Cyclic reference* | Bảng tính đọc kích thước từ Pad, Pad lại đọc từ bảng. Tách thành 2 bảng |
| Ô viền đỏ / `ERR` | Sai tên alias hoặc sai đơn vị |
| Link ra dấu `!` | File gốc bị dời. Mở file gốc trước |

## Bài tập

1. Thêm cỡ XL 120 × 50 × 10, 7 lỗ vào mẫu. Tính tay thể tích rồi so.
2. Đưa kích thước hộp ở bài 3 (F4) vào VarSet: `dai`, `rong`, `cao`, `day_thanh`. Đổi `day_thanh` thành 3, nắp phải tự khớp.

[← F7](07-surface.md) · [F9. Assembly →](09-assembly.md)
