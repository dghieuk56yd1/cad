# Chương 12. Nối trực tiếp FreeCAD ↔ MuJoCo

**Mục tiêu:** kéo slider trong FreeCAD, robot trong MuJoCo chạy theo, và ngược lại.

## 12.1 Kiến trúc

```
        FreeCAD (robot_panel.py)                         MuJoCo (sim.py)
  slider ──> VarSet Q ──> UDP :9870 {"q": {...}} ──────> data.ctrl  (góc ĐẶT)
  VarSet Q <── hiển thị <───── UDP :9871 {"q": {...}} <─ data.qpos  (góc THẬT)
```

Vì sao dùng UDP mà không import `mujoco` thẳng vào FreeCAD:

- FreeCAD có Python riêng, thường khác phiên bản với Python cài MuJoCo.
- MuJoCo chạy 500 Hz, FreeCAD 30 Hz. Tách tiến trình thì không bên nào làm đứng bên kia.
- Gói mới nhất là đủ. Mất một gói không sao, nên không cần TCP.

## 12.2 Lái MuJoCo từ FreeCAD

1. Terminal:

```bash
cd arm3/mujoco && python sim.py
```

2. FreeCAD: mở `arm3.FCStd`, chạy `robot_panel.py`, chọn **Gửi lệnh tới MuJoCo**, kéo slider.

Trên macOS, thay `python` bằng `mjpython` khi dùng viewer.

## 12.3 FreeCAD chạy theo MuJoCo

Chọn **Đi theo MuJoCo**, rồi:

```bash
python sim.py --pick
```

Model CAD chi tiết sẽ diễn lại đúng chuyển động **sau vật lý**: có trễ, có võng do trọng lực, có dừng khi chạm vật. Đây là cách kiểm tra bố trí dây, vỏ, vít có vướng khi robot chạy thật hay không.

## 12.4 Ba chi tiết khiến nó chạy mượt

```python
while True:                      # 1. đọc hết hàng đợi, chỉ giữ gói cuối: không bị trễ dồn
    try:
        msg = rx.recv(4096)
    except OSError:
        break
```

2. `self.busy` chặn vòng lặp: `Q` đổi → slider đổi → `Q` đổi…
3. `np.clip(..., ctrlrange)`: không tin dữ liệu từ mạng, kể cả mạng nội bộ.

Đơn vị trên dây luôn là **SI** (rad, m). Chỉ `robot_panel.py` đổi sang độ/mm.

## 12.5 Thay MuJoCo bằng robot thật

Giao thức chỉ là JSON trên UDP, nên phía bên kia có thể là bất cứ gì. Khung cho ROS 2 (chưa kiểm chứng trên robot thật):

```python
def on_joint_state(msg):         # subscriber của /joint_states
    q = dict(zip(msg.name, msg.position))
    sock.sendto(json.dumps({"q": q}).encode(), ("127.0.0.1", 9871))
```

Chiều **gửi lệnh** ra robot thật thì phải thêm giới hạn tốc độ và dừng khi mất gói. Panel này không có các cơ chế đó.

## 12.6 Không thấy chạy?

| Triệu chứng | Kiểm tra |
|---|---|
| FreeCAD báo *Cổng 9871 đang bận* | Đang mở hai FreeCAD cùng có panel. Đóng một cái, chạy lại macro |
| MuJoCo báo *Address already in use* | `sim.py` cũ còn chạy |
| Slider kéo nhưng MuJoCo đứng im | Chế độ đang là *Chỉ FreeCAD*, hoặc đang chạy `--pick` (kế hoạch gắp ghi đè lệnh) |
| Hai máy khác nhau | Mã nguồn chỉ dùng `127.0.0.1`. Đổi địa chỉ ở cả hai file |

## Bài tập

1. Thêm nút **Ghi điểm** vào panel: lưu `Q` hiện tại vào danh sách, rồi phát lại (teach & repeat).
2. Gửi thêm vị trí khối đỏ từ `sim.py` và hiện một hộp tương ứng trong FreeCAD.

[← Chương 11](11-mujoco.md) · [Chương 13 →](13-nang-cao-sua-loi.md)
