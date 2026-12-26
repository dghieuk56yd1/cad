# Chương 14. Đưa robot bạn tự vẽ vào URDF và MuJoCo

**Mục tiêu:** vẽ robot bất kỳ, bấm một macro ra URDF/Xacro, chạy một lệnh ra MuJoCo. Không phải gõ số nào từ CAD sang.

![Trái: FreeCAD. Phải: MuJoCo](img/robot-cua-ban.png)

```
vẽ chi tiết ──> lắp bằng Assembly ──> export_assembly.py ──> <tên>_description/  URDF + Xacro + STL
                                                                    │
                                                                    └─> make_mujoco.py ──> <tên>.xml (MuJoCo)
```

Cần biết trước: vẽ Body ([chương 3](03-part-design.md)), gán vật liệu ([8.1](08-khoi-luong-mesh.md#81-gán-vật-liệu)), lắp ráp ([F9](freecad/09-assembly.md)). Mọi file của chương nằm trong [`cad2sim/`](../cad2sim).

## 14.1 FreeCAD hiểu thành robot thế nào

| Trong FreeCAD | Trong URDF / MuJoCo |
|---|---|
| Chi tiết trong Assembly (Body, Part, Link, cụm con *Rigid*) | link |
| Chi tiết được **Toggle Grounded** | link gốc |
| Revolute **có** Limits | `revolute` |
| Revolute **không** Limits | `continuous` (bánh xe) |
| Slider (bắt buộc có Limits) | `prismatic` |
| Fixed, Rigid Group | `fixed` |
| Gears, Belt | `<mimic>` |
| **Tư thế đang thấy trên màn hình** | mọi khớp = 0 |
| **Label** của chi tiết, khớp | tên (`Bánh trái` → `banh_trai`) |

Hướng: dựng robot sao cho **mặt trước nhìn về +X, trên là +Z**. ROS và MuJoCo đều theo quy ước này.

## 14.2 Vẽ xe 2 bánh

Đơn vị mm. Gốc toạ độ của khung = tâm trục bánh.

**Body `khung`**, vật liệu `PLA-Generic`

| # | Mặt | Hình | Lệnh |
|---|---|---|---|
| 1 | XY | Chữ nhật 150 × 80, tâm (−35, 0) | Pad 30, *Symmetric* |
| 2 | XZ | Tròn Ø8 tại gốc | Pocket *Through all*, *Symmetric* |
| 3 | mặt trên | Chữ nhật 90 × 60, tâm (−55, 0) | Pocket 24 (khoang pin) |
| 4 | XY | Tròn Ø5 tại (−90, 0) | Pocket *Through all*, *Symmetric* (lỗ vít bi) |

**Body `banh`**, `PLA-Generic`

| # | Mặt | Hình | Lệnh |
|---|---|---|---|
| 1 | XZ | Tròn Ø70 tại gốc | Pad 16, *Symmetric* |
| 2 | XZ | Tròn Ø8 tại gốc | Pocket *Through all*, *Symmetric* |
| 3 | XZ | Tròn Ø12, cao 22 | như trên, rồi PolarPattern 5 lỗ quanh trục Y |

**Body `bi`**, `PLA-Generic`: sketch XZ nửa tiết diện (0,0) → (8,0) → (8,−4) → cung R10 tâm (0,−10) → (0,−20) → về gốc. **Revolution** quanh trục đứng.

Bánh và bi cùng chạm sàn ở z = −35: 35 (bán kính bánh) = 15 (nửa khung) + 20 (bi).

**Lưu file** tên `xe_2_banh.FCStd`. Tên file thành tên robot.

## 14.3 Lắp

1. Workbench **Assembly** → **New Assembly**.
2. **Insert Component**: `khung` 1 lần, `banh` 2 lần, `bi` 1 lần. Hỏi ghim chi tiết đầu tiên thì chọn Yes; không hỏi thì chọn khung → **Toggle Grounded** (`G`).
3. Đổi Label (`F2`): `Khung`, `Bánh trái`, `Bánh phải`, `Bi đỡ`. Kéo các chi tiết ra xa nhau cho dễ click.
4. Tạo khớp: click **cạnh tròn** thứ nhất, giữ `Ctrl` click cạnh thứ hai, rồi bấm lệnh.

| Khớp (đổi Label) | Lệnh | Click trước | Click sau | Offset |
|---|---|---|---|---|
| `Khớp trái` | Revolute `R` | Khung: miệng lỗ trục bên +Y | Bánh trái: miệng lỗ Ø8 phía trong | 2 |
| `Khớp phải` | Revolute `R` | Khung: miệng lỗ trục bên −Y | Bánh phải: miệng lỗ Ø8 phía trong | −2 |
| `Gắn bi` | Fixed `F` | Khung: miệng lỗ vít Ø5 mặt dưới | Bi đỡ: cạnh tròn trên cùng | |

- *Offset* 2 mm là khe hở. Bánh lún vào khung thì đổi dấu Offset. Bánh quay ngược mặt ra ngoài thì bấm **Reverse**.
- Kéo thử bằng chuột: bánh phải quay, khung đứng yên.
- Lưu file.

> **Click chi tiết đế trước, chi tiết đi theo sau.** Chiều dương của khớp là chiều chi tiết thứ hai quay so với chi tiết thứ nhất. Click ngược thì robot vẫn đúng, chỉ đổi dấu.

## 14.4 Xuất URDF

**Macro > Macros…** → chọn thư mục `cad2sim` ở ô *User macros location* → `export_assembly.py` → **Execute**. Hoặc không mở giao diện:

```bash
cd cad2sim && freecadcmd xe_2_banh/xe_2_banh.FCStd export_assembly.py
```

Hộp thoại báo nơi ghi và các chỗ đáng ngờ. Bảng đầy đủ ở **View > Panels > Report view**:

```
link                    gram  va chạm   vật liệu
khung                  280.6  mesh      1240 kg/m3
banh_trai               64.1  cylinder  1240 kg/m3
...
khop_trai          continuous khung -> banh_trai  trục [0.0, -1.0, 0.0]  không giới hạn
```

Bên cạnh file `.FCStd` có thêm một **package ROS 2** hoàn chỉnh:

```
xe_2_banh_description/
├── robot.json                 thứ CAD không biết: lực, ma sát, kiểu motor  ← bạn sửa
├── urdf/
│   ├── xe_2_banh.urdf         URDF phẳng, MuJoCo đọc thẳng                 sinh lại mỗi lần
│   ├── xe_2_banh.macro.xacro  cùng nội dung, dạng macro có prefix          sinh lại mỗi lần
│   └── xe_2_banh.urdf.xacro   file chính cho ROS                           ← bạn sửa
├── meshes/visual, collision   STL đơn vị mét                               sinh lại mỗi lần
├── launch/display.launch.py   mở RViz                                      ← bạn sửa
└── package.xml, CMakeLists.txt                                             ← bạn sửa
```

File có dấu ← chỉ tạo **lần đầu**. Xuất lại 100 lần cũng không mất phần bạn sửa.

## 14.5 Đưa vào MuJoCo

```bash
pip install "mujoco>=3.5"
```
```bash
cd cad2sim && python make_mujoco.py xe_2_banh/xe_2_banh_description
```

Script thêm sàn, đèn, motor, sensor, đặt robot chạm sàn, rồi **tự kiểm**. Với xe vừa vẽ, lần đầu sẽ thấy:

```
  OK  không link nào đâm nhau ở tư thế 0
  OK  đứng yên 2 giây (vận tốc còn lại 0.000)
  LỖI khop_trai: đặt 3, đạt 0 rad/s hoặc m/s  -> robot là xe thì đổi base thành floating
```

Khung đang bị gắn chặt vào thế giới nên bánh cọ sàn không quay được. Sửa 3 chỗ trong `robot.json`:

```json
"base": "floating",
```
```json
"bi_do": { ..., "collision": "sphere", "contact_friction": 0.01},
```
```json
"khop_trai": { ..., "reverse": true},
"khop_phai": { ..., "reverse": true}
```

| Sửa | Vì sao |
|---|---|
| `floating` | Xe tự do, không gắn vào sàn |
| `sphere`, `0.01` | Bi trượt mọi hướng. Để `mesh`, ma sát 1.0 thì bi ghì xe lại |
| `reverse` | Trục đang là −Y nên lệnh dương làm xe **lùi**. Đảo để dương = tiến |

Chạy lại macro trong FreeCAD, rồi:

```bash
python make_mujoco.py xe_2_banh/xe_2_banh_description --view
```

Mọi dòng `OK`. Trong cửa sổ, mở mục **Control**, kéo hai thanh bằng nhau: xe đi thẳng. Lệch nhau: xe rẽ. macOS: thay `python` bằng `mjpython`.

Kiểm bằng công thức: ω = 5 rad/s, r = 35 mm → v = 0.175 m/s. MuJoCo đo được 0.174.

## 14.6 Bảng tra `robot.json`

| Khoá | Giá trị | Ý nghĩa |
|---|---|---|
| `base` | `fixed` / `floating` | Tay máy gắn bàn / xe, robot chân, drone |
| `density` | kg/m³, `null` | `null` = lấy từ vật liệu CAD. Chưa gán vật liệu thì script điền 1240 (PLA) và cảnh báo |
| `mass` | kg, `null` | Khối lượng **cân thật**; quán tính tự nhân theo |
| `color` | `[r, g, b]` 0–1 | |
| `collision` | `mesh` `box` `cylinder` `sphere` `none` | Script tự đoán. `mesh` trong MuJoCo là **bao lồi**: lỗ và hốc bị lấp |
| `contact_friction` | 0–2 | Cao su ≈ 1, nhựa ≈ 0.3. Sàn đã để rất thấp nên số này quyết định |
| `effort` | N·m, N | Lực tối đa, lấy từ datasheet motor |
| `velocity` | rad/s, m/s | Tốc độ tối đa |
| `actuator` | `position` `velocity` `none` | Servo góc / motor bánh xe / khớp thả tự do |
| `reverse` | `true` / `false` | Đảo chiều dương |
| `damping`, `friction` | | Ma sát nhớt, ma sát khô trong khớp |
| `mimic` *(tự thêm)* | `{"joint": "a", "multiplier": -1, "offset": 0}` | Khớp này chạy theo khớp `a` |
| `kp`, `kv` *(tự thêm)* | | Đè độ cứng servo script tự tính |

Sửa `base`, `contact_friction`, `actuator`, `kp`, `kv`: chỉ cần chạy lại `make_mujoco.py`. Các khoá khác: chạy lại **cả hai** script.

## 14.7 Mở bằng ROS 2

Chép (hoặc symlink) `xe_2_banh_description` vào `src/` của workspace:

```bash
colcon build && . install/setup.sh
```
```bash
ros2 launch xe_2_banh_description display.launch.py
```

`base_footprint` trong `xe_2_banh.urdf.xacro` là điểm trên sàn ngay dưới gốc robot, hay dùng làm `robot_base_frame` cho Nav2. Thêm cảm biến ngay trong file đó, dưới dòng gọi macro:

```xml
<link name="lidar"/>
<joint name="lidar_joint" type="fixed">
  <parent link="khung"/> <child link="lidar"/>
  <origin xyz="0.02 0 0.03"/>
</joint>
```

Hai robot trong một cảnh: tạo file xacro mới, gọi macro hai lần với `prefix` khác nhau.

```xml
<robot name="hai_xe" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <xacro:include filename="xe_2_banh.macro.xacro"/>
  <link name="world"/>
  <xacro:macro name="dat_xe" params="p y">
    <xacro:xe_2_banh prefix="${p}"/>
    <joint name="${p}dat" type="fixed">
      <parent link="world"/> <child link="${p}${xe_2_banh_root}"/>
      <origin xyz="0 ${y} ${xe_2_banh_z}"/>
    </joint>
  </xacro:macro>
  <xacro:dat_xe p="r1_" y="0"/>
  <xacro:dat_xe p="r2_" y="0.3"/>
</robot>
```

## 14.8 Robot gắn bàn, có khớp trượt: cần trục

| Body | Vật liệu | Kích thước |
|---|---|---|
| `de` | `Aluminum-6061-T6` | Trụ Ø100 × 20, trên đó trụ Ø30 × 100 |
| `can` | `PLA-Generic` | Trụ Ø40 × 30 tại gốc. Cánh 150 × 20 dày 20, từ z = 5. Đầu Ø30 tại x = 150, khoét lỗ Ø16 |
| `truc` | `Aluminum-6061-T6` | Trụ Ø15.6 × 120, chân Ø24 × 6 |

| Khớp | Lệnh | Click trước | Click sau | Limits |
|---|---|---|---|---|
| `Xoay` | Revolute | Đế: cạnh trên trụ Ø30 | Cần: cạnh dưới Ø40 | −120° … 120° |
| `Nâng` | Slider | Cần: miệng **dưới** lỗ Ø16 | Trục: cạnh Ø15.6 chỗ gặp chân | −70 … 0 mm |

Limits: bấm đúp khớp trong cây → tick *Min*, *Max* → nhập số. Trục chạy lên thay vì xuống thì nhập 0 … 70.

Để nguyên `base: fixed`, không phải sửa gì trong `robot.json`:

```
  OK  xoay: đặt 0.628, đạt 0.628 rad hoặc m
  OK  nang: đặt -0.021, đạt -0.021 rad hoặc m
```

> **Giới hạn được dịch theo tư thế 0.** Nếu lúc xuất cần đang quay 30°, URDF ghi −150° … 90°. Robot vẫn dừng đúng chỗ cũ. Muốn số tròn thì đưa mọi khớp về 0 trước khi xuất.

## 14.9 Bánh răng, dây đai, cơ cấu kín

- **Gears / Belt**: mỗi bánh phải có Revolute riêng **trên cùng một chi tiết đế**. Xuất ra `<mimic>` với tỉ số bán kính.
- **Vòng kín** (4 khâu, tay quay – con trượt): URDF chỉ chứa được cây, nên khớp thừa được ghi vào `loops` của `robot.json`. `make_mujoco.py` nối lại bằng `equality/connect`; hở lớn nhất đo được 0.14 mm. Chỉ khớp đầu tiên có motor. RViz sẽ **không** đóng vòng.

Thử với file có sẵn: [`samples/lap-rap/02-bon-khau.FCStd`](../samples/lap-rap), [`03-banh-rang.FCStd`](../samples/lap-rap).

## 14.10 Khi sửa model

```
sửa kích thước / thêm chi tiết ──> lưu ──> chạy macro ──> python make_mujoco.py ... ──> xem dòng OK / LỖI
```

- Thêm link, khớp mới: `robot.json` tự có thêm dòng, dòng cũ giữ nguyên.
- Đổi **Label** = link/khớp mới: các số đã sửa cho tên cũ bị bỏ.
- Đổi chi tiết được ghim: gốc robot đổi theo.

**Khi nào dùng cách của arm3 (chương 5–8)?** Khi muốn cả robot đổi theo vài tham số, hoặc cần slider/animation và nối trực tiếp với MuJoCo (chương 12). Còn lại dùng chương này.

## 14.11 Lỗi thường gặp

| Thông báo | Sửa |
|---|---|
| *Cần ghim đúng 1 chi tiết* | Chọn đế → Toggle Grounded |
| *Chi tiết chưa nối khớp với đế: X* | Thêm khớp; ốc vít trang trí thì dùng Fixed |
| *Khớp trượt … phải có giới hạn* | Tick cả Min và Max |
| *Khớp … chưa khít* | **Solve Assembly** (`Z`); vẫn lệch thì hai khớp đang mâu thuẫn ([F9.5](freecad/09-assembly.md#95-lỗi-thường-gặp)) |
| *… (Cylindrical/Ball): URDF chỉ có khớp 1 bậc* | Thay bằng Revolute + Slider qua một chi tiết trung gian |
| *CHÚ Ý: A và B chồng nhau* | Sửa Offset, hoặc hình vẽ. Trục trong lỗ phải có khe hở |
| *không phải khối đặc* | STL nhập vào: đổi sang solid ([F11](freecad/11-mesh-scan.md)) |
| *đâm nhau ở tư thế 0* | Bao lồi lấp mất hốc: đổi `collision` sang `box`/`cylinder`, hoặc `none` |
| *đặt …, đạt 0* | Tăng `effort`; xe thì `floating` |
| Khớp không có trong URDF, *BỎ QUA* | Distance, Parallel, Angle, Rack, Screw không có tương đương |

## Bài tập

1. Đổi bánh Ø70 → Ø80 và chỉnh bi để xe vẫn nằm ngang. Xuất lại, đo tốc độ ở ω = 5. (Đáp số: 0.200 m/s)
2. Thêm nắp khoang pin (hộp 90 × 60 × 3) bằng Fixed. `make_mujoco.py` phải báo 5 link.
3. Cần trục: thêm kẹp 2 ngón bằng 2 Slider, cho ngón phải `mimic` ngón trái.
4. Vẽ robot của riêng bạn, tối thiểu 3 khớp, đưa tới khi mọi dòng đều `OK`.

[← Chương 13](13-nang-cao-sua-loi.md) · [Mục lục](../README.md)
