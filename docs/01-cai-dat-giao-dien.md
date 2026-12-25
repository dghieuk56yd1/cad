# Chương 1. Cài đặt & giao diện

**Mục tiêu:** cài FreeCAD, di chuyển trong không gian 3D, hiểu 3 khái niệm Document – Body – Feature.

> Chương này chỉ dạy phần đủ để vẽ robot. Đầy đủ thao tác chung (đo, datum, xuất nhập): [F1](freecad/01-thao-tac-chung.md).

## 1.1 Cài đặt

Cần FreeCAD **1.0 trở lên** (có Assembly workbench và VarSet).

- **Windows / macOS / Linux AppImage:** tải từ [freecad.org/downloads](https://www.freecad.org/downloads.php).
- **Conda** (mọi hệ điều hành, tiện nhất nếu muốn chạy script):

```bash
conda create -n freecad -c conda-forge freecad
```

Từ sau 1.1, FreeCAD đánh số theo năm: 1.1 → 26.3 → 27.1. Không có bản nào bị nhảy cóc.

Hai chương trình đi kèm:

| Lệnh | Dùng để |
|---|---|
| `freecad` | Giao diện đầy đủ |
| `freecadcmd` | Chạy script không cần màn hình (chương 7) |

## 1.2 Giao diện

![Giao diện](img/ui.png)

- **Trái trên – Model tree:** mọi thứ trong file. Con mắt = ẩn/hiện (phím `Space`).
- **Trái dưới – Property editor:** tab **Data** (kích thước, vị trí) và **View** (màu, kiểu hiển thị).
- **Giữa – 3D view.** Phải: bảng **Tasks** hiện ra khi đang làm một lệnh.
- **Ô chọn Workbench** trên toolbar: mỗi workbench là một bộ công cụ. Giáo trình này chỉ cần 3 cái:

| Workbench | Việc |
|---|---|
| Sketcher | Vẽ 2D |
| Part Design | Biến 2D thành khối |
| Assembly | Lắp ráp, chuyển động |

## 1.3 Chuột (kiểu "CAD" mặc định)

| Thao tác | Chuột |
|---|---|
| Pan | Giữ nút giữa + rê |
| Zoom | Lăn nút giữa |
| Xoay | Giữ nút giữa, bấm giữ thêm nút trái, rê |
| Chọn / chọn thêm | Click trái / `Ctrl` + click |

Phím tắt: `0` isometric, `1` front, `2` top, `3` right, `V` rồi `F` để vừa khung, `F5` recompute.

Đổi kiểu chuột ở góc phải dưới cửa sổ (biểu tượng con chuột, chữ **CAD**).

## 1.4 Ba khái niệm phải nắm

```
Document (.FCStd)
└── Body              = MỘT khối đặc liền
    ├── Origin        = hệ trục XYZ và 3 mặt phẳng gốc của riêng Body
    ├── Sketch        = hình 2D
    ├── Pad           = kéo sketch thành khối
    └── Pocket        = khoét bớt          <- "Tip": feature cuối, là hình dạng của Body
```

- Mỗi feature xây trên feature trước. Sửa feature đầu, các feature sau tự tính lại.
- Một **Body = một khối đặc**. Hai chi tiết rời nhau thì phải là hai Body.
- FreeCAD luôn lưu theo **mm** và **độ**. URDF và MuJoCo dùng **mét** và **radian**. Nhớ kỹ, chương 8 sẽ quay lại.

## Bài tập

1. Mở `arm3/cad/arm3.FCStd`. Bấm `0`, `V F`, xoay một vòng quanh robot.
2. Mở rộng cây tới `upper_arm_body`. Ẩn/hiện từng feature bằng `Space` để xem khối được xây dần.
3. Bấm đúp vào `pad_arm`, xem thông số, rồi **Cancel**.

[Chương 2 →](02-sketch.md)
