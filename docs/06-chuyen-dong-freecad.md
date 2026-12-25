# Chương 6. Chuyển động ngay trong FreeCAD

**Mục tiêu:** làm robot cử động trong FreeCAD bằng 4 cách.

| Cách | Khi nào dùng | Cần code? |
|---|---|---|
| A. Sửa VarSet `Q` | Xem nhanh một tư thế | Không |
| B. Bảng slider | Dò tầm với, demo, nối MuJoCo | Có sẵn |
| C. Assembly, kéo chuột | Kiểm tra lắp ráp, va chạm bằng mắt | Không |
| D. Assembly Simulation | Phát animation, xuất video | Không |

A và B dùng `arm3.FCStd` (cây Part lồng nhau). C và D dùng `arm3_assembly.FCStd` (solver ràng buộc).

## 6.1 Cách A – sửa `Q`

Chọn `Q` trong cây, đổi `joint2` = `40`, bấm `F5`.

## 6.2 Cách B – bảng slider

1. Mở `arm3/cad/arm3.FCStd`.
2. **Macro > Macros**, trỏ thư mục macro tới `arm3/cad`, chọn `robot_panel.py`, **Execute**.

- Mỗi khớp một slider, giới hạn lấy từ `robot.json`.
- **Chạy thử**: các khớp tự lắc hình sin.
- Ô chọn chế độ: xem chương 12.

Lõi chỉ có vậy, phần còn lại do biểu thức ở chương 5 lo:

```python
doc.Q.joint2 = 40      # độ
doc.recompute()        # 1–2 ms với arm3
```

Nhanh vì chỉ Placement đổi, khối đặc không phải tính lại. Nếu thấy giật, lưu rồi mở lại file: document vừa dựng trong cùng phiên có thể chậm hơn nhiều (đo được ~85 ms trên bản 26.3).

## 6.3 Cách C – Assembly, kéo bằng chuột

Mở `arm3_assembly.FCStd`, **bấm đúp** `Assembly` trong cây để kích hoạt, rồi giữ chuột trái vào cẳng tay và kéo.

![Assembly](img/assembly.png)

Tự lắp từ đầu:

1. Tạo document mới, **lưu lại trước** (chưa lưu thì không link file ngoài được). Mở sẵn `arm3.FCStd`.
2. Workbench **Assembly** → **New Assembly** (`A`).
3. **Insert Component** → thêm lần lượt các Body. Chọn `base_body` → **Toggle Grounded** (`G`).
4. **Revolute Joint** (`R`), chọn hai cạnh tròn đồng tâm:

| Khớp | Cạnh thứ nhất | Cạnh thứ hai |
|---|---|---|
| joint1 | Cạnh tròn trong cùng mặt trên của đế | Cạnh tròn đáy mâm xoay |
| joint2 | Lỗ Ø12, mặt **ngoài** của má mâm xoay | Mặt đầu chốt vai, cùng phía |
| joint3 | Lỗ Ø12, mặt **ngoài** của cánh tay | Mặt đầu chốt khuỷu, cùng phía |

5. Trong bảng của khớp, bật **giới hạn góc** min/max.
6. Ngón kẹp dùng **Slider Joint** (`S`). Xem `build_assembly.py` nếu khó chọn đúng mặt.

**Tự kiểm tra bằng số DoF.** Tasks hiện *Under-constrained: N Degrees of Freedom*. N phải bằng tổng số khớp: arm3 là **5**. Mỗi khớp quay/trượt bị quên sẽ cộng thêm 5.

## 6.4 Cách D – Simulation

Trong Assembly đang kích hoạt: nút **Simulation** (`V`) → thêm **Motion** cho từng khớp → công thức theo `time`:

```
0.8*sin(time)          khớp quay: radian
8*(1-cos(2*time))      khớp trượt: mm
```

Bấm phát; bản 26.3 có nút lưu animation. `arm3_assembly.FCStd` có sẵn đối tượng `Simulation`, bấm đúp để mở.

> **Mọi bậc tự do đều phải có Motion.** Khớp bị bỏ trống sẽ trôi tự do khi phát: ngón kẹp bay khỏi bàn tay. Khớp muốn đứng yên thì cho công thức `0`.

## 6.5 Assembly hay cây Part?

| | Cây Part + `Q` | Assembly |
|---|---|---|
| Biết trước góc khớp | Đọc/ghi trực tiếp | Phải suy ra từ Placement |
| Chuyển sang URDF | 1–1 | Phải quy đổi |
| Cơ cấu kín (4 khâu) | Không | **Được** |
| Kéo chuột | Không | **Được** |

Nên giữ **cây Part làm bản gốc**, Assembly là bản phụ link tới cùng các Body.

## Bài tập

1. Dùng slider tìm tư thế gripper chúc thẳng xuống đất. Ghi lại `joint2 + joint3`. (Đáp án: 180°.)
2. Thêm Motion cho khớp thứ hai để vẽ một vòng tròn ở đầu gắp.

[← Chương 5](05-cau-truc-robot.md) · [Chương 7 →](07-python.md)
