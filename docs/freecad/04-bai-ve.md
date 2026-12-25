# F4. Mười bài vẽ từ dễ tới khó

**Mục tiêu:** tự vẽ 10 chi tiết, mỗi bài thêm vài lệnh mới. Không bài nào dính tới robot.

![Mười bài](../img/full/bai-ve.png)

Cách làm: tự vẽ theo bảng → so **thể tích** (Measure) → chỉ mở file mẫu trong [`samples/bai-ve/`](../../samples/bai-ve) khi bí.

| Bài | Lệnh mới | Thể tích phải ra |
|---|---|---|
| 1. Giá đỡ chữ L | Pad, Pocket, Fillet | 26.67 cm³ |
| 2. Mặt bích | Revolve, Hole, Polar Pattern | 112.27 cm³ |
| 3. Hộp điện | Thickness, Multi-Transform, nhiều Body | hộp 42.83, nắp 19.14 cm³ |
| 4. Bu lông + đai ốc M10 | Groove, Subtractive Helix, ren thật | bu lông 4.21, đai ốc 1.25 cm³ |
| 5. Lò xo | Additive Helix | 4.20 cm³ |
| 6. Chai | Loft, Thickness trên mặt cong | 48.74 cm³ |
| 7. Khuỷu ống | Pipe, Subtractive Pipe | 90.89 cm³ |
| 8. Bánh răng | Involute Gear | 26.47 cm³ |
| 9. Núm vặn | Taper, hoạ tiết khía, lỗ chữ D | 16.77 cm³ |
| 10. Cánh quạt | Loft xoắn, pattern cánh | 16.54 cm³ |

Quy ước bảng dưới: toạ độ tính bằng mm, `(x, y)` là toạ độ **trong sketch**. "XY, z = 12" nghĩa là gắn sketch lên XY-plane với *Attachment offset* Z = 12.

## Bài 1. Giá đỡ chữ L

| # | Sketch | Feature |
|---|---|---|
| 1 | XZ: đường gấp khúc kín (0,0) (60,0) (60,6) (6,6) (6,50) (0,50) | Pad 40, Symmetric |
| 2 | XZ: tam giác (6,6) (36,6) (6,36) | Pad 6, Symmetric → gân |
| 3 | XY, z = 6: 2 lỗ Ø6.6 tại (48, ±12) | Pocket Through all |
| 4 | YZ, z = 6: 2 lỗ Ø6.6 tại (±12, 42) | Pocket Through all |
| 5 | | Fillet 8 ở 2 cạnh đứng ngoài cùng của đế |

Sai hay gặp: gân hở khỏi thành 1 chút là ra 2 khối rời mà không có báo lỗi. Kiểm bằng *Check Geometry*, hoặc tắt *Allow Compound* của Body.

## Bài 2. Mặt bích

| # | Sketch | Feature |
|---|---|---|
| 1 | XZ: nửa tiết diện (15,0) (50,0) (50,12) (25,12) (25,40) (15,40) | Revolve 360° quanh trục đứng |
| 2 | XY, z = 12: 1 đường tròn tâm (37.5, 0) | Hole M8, bỏ Threaded, Counterbore Ø15 sâu 5, Through all |
| 3 | | Polar Pattern × 6 quanh trục Z |
| 4 | | Fillet 3 ở chân cổ |
| 5 | XY, z = 40: chữ nhật 4 × 8 tâm (16, 0) | Pocket Through all → rãnh then |

Vẽ **một** lỗ rồi Pattern, đừng vẽ 6 lỗ: sau này đổi số lỗ chỉ sửa 1 số.

## Bài 3. Hộp điện có nắp

| # | Sketch | Feature |
|---|---|---|
| 1 | XY: 100 × 70 tâm ở gốc | Pad 30 |
| 2 | | Fillet 8 ở 4 cạnh đứng |
| 3 | | Thickness 2.5, chọn mặt trên, làm dày vào trong |
| 4 | XY: tròn Ø8 tại (38, 23) | Pad 26 → trụ |
| 5 | XY, z = 26: tròn Ø2.5 tại (38, 23) | Pocket 20 → lỗ vít |
| 6 | Chọn cả trụ + lỗ | Multi-Transform: Mirror YZ, Mirror XZ → 4 trụ |
| 7 | XZ, z = 30: chữ nhật 13 × 7 tâm (0, 12) | Pocket Through all → cổng USB |
| 8 | YZ, z = 40: chữ nhật 3 × 14 tâm (−12, 15) | Pocket, Reversed → Linear Pattern 5 khe / 24 mm theo Y |
| Nắp | **New Body**: 100 × 70 | Pad 2.5, Fillet 8 |
| | hai chữ nhật 94.6 × 64.6 và 90.6 × 60.6 | Pad 3, Reversed → gờ cài (hở 0.2 mm mỗi bên) |
| | 4 lỗ Ø3.2 tại (±38, ±23) | Pocket |

Thứ tự 2 → 3 quan trọng: bo trước, rỗng sau thì thành hộp dày đều cả ở góc.

## Bài 4. Bu lông M10 × 40 và đai ốc

| # | Sketch | Feature |
|---|---|---|
| 1 | XY: lục giác, hai mặt cách 16 | Pad 6.4, Reversed |
| 2 | XZ: tam giác (8,−6.4) (10,−6.4) (10,−5.245) | Groove 360° → vát góc đầu |
| 3 | XY: tròn Ø10 | Pad 40 → Chamfer 1 ở mũi |
| 4 | XZ: hình thang (5.2,13.05) (4.08,13.7) (4.08,13.9) (5.2,14.55) | Subtractive Helix: trục đứng, pitch 1.5, height 30 |
| Đai ốc | lục giác 16, Pad 8 | Hole M10x1.5, Threaded + **Model thread** |

Tiết diện ren cao 1.5 = đúng bước ren. Lớn hơn nữa là hai vòng chạm nhau và Helix báo lỗi. Khi chỉ cần bản vẽ hoặc mô phỏng thì bỏ ren, vẽ trụ trơn.

## Bài 5. Lò xo nén

1. XZ: tròn Ø3 tại (12, 0) → Additive Helix, trục đứng, pitch 6, turns 8.
2. XZ: hai chữ nhật 40 × 10, tâm (0, −5) và (0, 53) → Pocket 40 Symmetric → mài phẳng 2 đầu.

## Bài 6. Chai

1. XY: Ø64 → Pad 110. 2. Loft vai: Ø64 (z = 110) → Ø50 (z = 130) → Ø28 (z = 150). 3. Pad cổ Ø28 cao 22 từ z = 150.
4. Fillet 8 ở đáy. 5. **Thickness 1.5**, chọn mặt miệng, vào trong. 6. Ren cổ: XZ, hình thang (13.6,156) (15.5,156.8) (15.5,157.6) (13.6,158.4) → Additive Helix pitch 4, 2.5 vòng.

Chân ren vẽ lấn vào thành 0.4 mm (13.6 thay vì 14) để chắc chắn dính liền.

## Bài 7. Khuỷu ống có bích

1. XZ: đường dẫn: đứng 30, cung R40, ngang 30, tới (70, 70). 2. XY: tròn Ø34 → **Additive Pipe** theo đường dẫn.
3. XY: Ø70 + 4 lỗ Ø7 trên vòng R26 → Pad 8. 4. YZ, z = 70: bích thứ hai, Pad 8 Reversed.
5. XY: tròn Ø26 → **Subtractive Pipe** theo *cùng* đường dẫn.

Khoét lòng ống **sau cùng** để nó xuyên luôn qua hai mặt bích.

## Bài 8. Bánh răng trụ m = 2, z = 24

1. **Part Design > Involute Gear**: 24 răng, module 2, góc áp lực 20° → Pad 16. 2. Moay-ơ Ø24, Pad 10 trên mặt răng.
3. Hai đường tròn Ø38 và Ø24 trên mặt răng → Pocket 5 → lõm giảm khối lượng. 4. Lỗ trục Ø12, rãnh then rộng 4.

Đường kính chia = m × z = 48. Khoảng cách trục của cặp bánh răng = m × (z1 + z2) / 2.

## Bài 9. Núm vặn

1. Ø36 → Pad 18, **Taper −3°** (nhỏ dần lên trên). 2. Fillet 2 mép trên. 3. Tròn Ø3 tại (18.5, 0), z = 18 → Pocket 15 → Polar Pattern × 24.
4. Lỗ trục chữ D: cung R3 + dây cung cách tâm 1.5 → Pocket 12 từ đáy, Reversed. 5. Chữ nhật 9 × 1.6 → Pocket 0.8 → vạch chỉ.

Thêm chữ: Draft **Shape From Text** (F6) → kéo vào Body → Pocket 0.5.

## Bài 10. Cánh quạt 5 cánh

1. Moay-ơ Ø24 cao 16. 2. Ba tiết diện trên mặt YZ, mỗi cái là chữ nhật xoay nghiêng, tâm ở độ cao 8:

| Cách trục | Rộng × dày | Góc nghiêng |
|---|---|---|
| 9 | 14 × 3 | 40° |
| 35 | 22 × 2 | 28° |
| 60 | 16 × 1.2 | 18° |

3. **Additive Loft** qua 3 tiết diện → **Polar Pattern** × 5. 4. Lỗ trục Ø5.

Tiết diện gốc đặt ở 9 mm, *bên trong* moay-ơ R12, nhờ vậy cánh dính liền.

## Bài tập tự ra đề

Lấy một món đồ thật trên bàn (kẹp giấy, nắp chai, ổ cắm), đo bằng thước kẹp, vẽ lại. Cân vật thật rồi so với *Mass Properties* của bản vẽ.

[← F3](03-part-design.md) · [F5. Part →](05-part.md)
