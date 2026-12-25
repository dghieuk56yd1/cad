# Chương 7. Python trong FreeCAD

**Mục tiêu:** đọc/sửa model bằng code, chạy được không cần giao diện.

## 7.1 Học API bằng cách nhìn FreeCAD tự viết

- Bật **View > Panels > Python console**: mỗi thao tác GUI in ra lệnh Python tương ứng.
- **Macro > Record Macro** để ghi lại thành file.

## 7.2 Mười dòng cần nhớ

```python
import FreeCAD as App

doc = App.openDocument("arm3.FCStd")
doc.Dim.L1 = 170                       # gán số: hiểu là mm
doc.Q.joint2 = 40                      # độ
doc.recompute()                        # không gọi thì hình chưa đổi

body = doc.getObject("upper_arm_body")
print(body.Shape.Volume)               # mm3
print(doc.Dim.L1.Value)                # .Value để lấy float, bỏ đơn vị
part = doc.getObject("forearm_link")
print(part.Placement)                  # so với link CHA, không phải world
doc.save()
```

Lấy vị trí trong world thì nhân dồn từ gốc xuống, đúng như chuỗi TF:

```python
def world(part):
    p = part.Placement
    while part.getParentGeoFeatureGroup():
        part = part.getParentGeoFeatureGroup()
        p = part.Placement * p
    return p
```

## 7.3 Placement = phép biến đổi 4×4

```python
T = App.Placement(App.Vector(0, 0, 150), App.Rotation(App.Vector(0, 1, 0), 30))
T * App.Placement()          # ghép biến đổi
T.inverse()                  # nghịch đảo
T.multVec(App.Vector(1, 0, 0))
yaw, pitch, roll = T.Rotation.toEuler()   # CHÚ Ý thứ tự; URDF cần (roll, pitch, yaw)
x, y, z, w = T.Rotation.Q                 # CHÚ Ý: MuJoCo cần (w, x, y, z)
```

## 7.4 Chạy không giao diện

```bash
freecadcmd arm3/cad/export_robot.py
```

Bốn bẫy đã gặp khi làm giáo trình này:

| Bẫy | Hậu quả | Cách xử lý |
|---|---|---|
| `freecadcmd` **import** script, nên `__name__` là tên file chứ không phải `"__main__"` | Khối `if __name__ == "__main__":` không chạy, im lặng | Gọi thẳng `main()` ở cuối file |
| Script lỗi vẫn trả **exit code 0** | CI báo xanh dù hỏng | Tìm chữ `Exception while processing file` trong log, hoặc kiểm tra file kết quả |
| Script lỗi bị chạy **lần thứ hai** | Log lặp đôi, dễ hiểu nhầm | Chỉ đọc lỗi cuối cùng |
| `print` tiếng Việt lỗi `ascii codec` khi locale là `C` | Script chết giữa chừng | Dùng `App.Console.PrintMessage(...)` hoặc đặt `LC_ALL=C.UTF-8` |

Không có `ViewObject` khi chạy headless: mọi thứ về màu sắc phải nằm trong `if App.GuiUp:`.

## Bài tập

1. Viết macro quét `joint2` từ −100° tới 100°, in độ cao đầu gắp (`world(left_finger_link).Base.z`).
2. Viết macro đặt `L1` = 130, 150, 170 và in khối lượng cánh tay từng trường hợp.

[← Chương 6](06-chuyen-dong-freecad.md) · [Chương 8 →](08-khoi-luong-mesh.md)
