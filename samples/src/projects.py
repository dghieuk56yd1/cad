"""10 bài vẽ thật (chương 4) -> samples/bai-ve/*.FCStd"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403

bad = 0
isv = lambda e: e.BoundBox.ZLength > 1 and e.BoundBox.XLength < 1e-6 and e.BoundBox.YLength < 1e-6  # noqa: E731


def new(n):
    d = App.newDocument(n)
    return d, body(d, n)


def done(d, rel):
    global bad
    bad += save(d, "bai-ve/%s.FCStd" % rel)


# 1 ---- Giá đỡ chữ L
d, b = new("gia_do_L")
s = sketch(b, "bien_dang_L", "XZ"); poly(s, [(0, 0), (60, 0), (60, 6), (6, 6), (6, 50), (0, 50)])
p = feat(b, "Pad", "than", s, Length=40, side="Symmetric")
s = sketch(b, "gan_sk", "XZ"); poly(s, [(6, 6), (36, 6), (6, 36)]); g = feat(b, "Pad", "gan", s, Length=6, side="Symmetric")
s = sketch(b, "lo_day_sk", z=6); circle(s, 48, 12, 6.6); circle(s, 48, -12, 6.6); feat(b, "Pocket", "lo_day", s, Type="ThroughAll")
s = sketch(b, "lo_dung_sk", "YZ", z=6); circle(s, 12, 42, 6.6); circle(s, -12, 42, 6.6); f = feat(b, "Pocket", "lo_dung", s, Type="ThroughAll")
feat(b, "Fillet", "bo_goc", Base=(f, edges(f, lambda e: abs(e.BoundBox.ZLength - 6) < 1e-6 and e.BoundBox.XMin > 59 and e.BoundBox.YLength < 1e-6)), Radius=8)
done(d, "01-gia-do-L")

# 2 ---- Mặt bích
d, b = new("mat_bich")
s = sketch(b, "tiet_dien", "XZ"); poly(s, [(15, 0), (50, 0), (50, 12), (25, 12), (25, 40), (15, 40)]); feat(b, "Revolution", "than_xoay", s, ReferenceAxis=(s, ["V_Axis"]), Angle=360)
s = sketch(b, "lo_sk", z=12); circle(s, 37.5, 0, 9); h = feat(b, "Hole", "lo_M8", s, ThreadType="ISOMetricProfile", ThreadSize="M8x1.25", Threaded=False, HoleCutType="Counterbore", DepthType="ThroughAll", HoleCutCustomValues=True); h.HoleCutDiameter = 15; h.HoleCutDepth = 5
f = feat(b, "PolarPattern", "6_lo", Originals=[h], Axis=(origin(b, "Z_Axis"), [""]), Angle=360, Occurrences=6)
f = feat(b, "Fillet", "bo_co", Base=(f, edges(f, lambda e: hasattr(e.Curve, "Radius") and abs(e.Curve.Radius - 25) < 1e-6 and abs(e.BoundBox.ZMax - 12) < 1e-6)), Radius=3)
s = sketch(b, "then_sk", z=40); rect(s, 4, 8, 16, 0); feat(b, "Pocket", "ranh_then", s, Type="ThroughAll")
done(d, "02-mat-bich")

# 3 ---- Hộp mạch điện có nắp
d, b = new("hop_dien")
s = sketch(b, "day_sk"); rect(s, 100, 70); f = feat(b, "Pad", "khoi", s, Length=30)
f = feat(b, "Fillet", "bo_dung", Base=(f, edges(f, isv)), Radius=8)
f = feat(b, "Thickness", "rong_ruot", Base=(f, top(f)), Value=2.5, Reversed=True, Join="Arc")
s = sketch(b, "tru_sk"); circle(s, 38, 23, 8); t = feat(b, "Pad", "tru", s, Length=26)
s = sketch(b, "tru_lo_sk", z=26); circle(s, 38, 23, 2.5); h = feat(b, "Pocket", "tru_lo", s, Length=20)
m = b.newObject("PartDesign::MultiTransform", "4_tru"); m.Originals = [t, h]
a1 = b.newObject("PartDesign::Mirrored", "guong_x"); a1.MirrorPlane = (origin(b, "YZ_Plane"), [""]); a2 = b.newObject("PartDesign::Mirrored", "guong_y"); a2.MirrorPlane = (origin(b, "XZ_Plane"), [""]); m.Transformations = [a1, a2]; b.Tip = m; d.recompute()
s = sketch(b, "usb_sk", "XZ", z=30); rect(s, 13, 7, 0, 12); feat(b, "Pocket", "lo_usb", s, Type="ThroughAll")
s = sketch(b, "khe_sk", "YZ", z=40); rect(s, 3, 14, -12, 15); k = feat(b, "Pocket", "khe", s, Type="ThroughAll", Reversed=True)
feat(b, "LinearPattern", "5_khe", Originals=[k], Direction=(origin(b, "Y_Axis"), [""]), Length=24, Occurrences=5)
n = body(d, "nap"); s = sketch(n, "nap_sk"); rect(s, 100, 70); f = feat(n, "Pad", "tam_nap", s, Length=2.5); f = feat(n, "Fillet", "nap_bo", Base=(f, edges(f, isv)), Radius=8)
s = sketch(n, "gan_nap_sk"); rect(s, 94.6, 64.6); rect(s, 90.6, 60.6); g = feat(n, "Pad", "go_nap", s, Length=3, Reversed=True)
s = sketch(n, "lo_nap_sk", z=2.5); [circle(s, x * 38, y * 23, 3.2) for x in (1, -1) for y in (1, -1)]; feat(n, "Pocket", "lo_nap", s, Length=2.5)
n.Placement.Base = V(0, 0, 50); done(d, "03-hop-dien")

# 4 ---- Bu lông M10 x 40 + đai ốc
d, b = new("bu_long")
s = sketch(b, "luc_giac"); hexagon(s, 16); f = feat(b, "Pad", "dau", s, Length=6.4, Reversed=True)
s = sketch(b, "vat_sk", "XZ"); poly(s, [(8, -6.4), (10, -6.4), (10, -5.245)]); feat(b, "Groove", "vat_dau", s, ReferenceAxis=(s, ["V_Axis"]), Angle=360)
s = sketch(b, "than_sk"); circle(s, 0, 0, 10); f = feat(b, "Pad", "than", s, Length=40)
f = feat(b, "Chamfer", "vat_mui", Base=(f, edges(f, lambda e: abs(e.BoundBox.ZMin - 40) < 1e-6)), Size=1)
s = sketch(b, "ren_sk", "XZ"); poly(s, [(5.2, 13.05), (4.08, 13.7), (4.08, 13.9), (5.2, 14.55)]); feat(b, "SubtractiveHelix", "ren_M10", s, ReferenceAxis=(s, ["V_Axis"]), Mode="pitch-height-angle", Pitch=1.5, Height=30)
n = body(d, "dai_oc"); s = sketch(n, "oc_sk"); hexagon(s, 16); feat(n, "Pad", "than_oc", s, Length=8)
s = sketch(n, "oc_lo_sk", z=8); circle(s, 0, 0, 8); feat(n, "Hole", "lo_ren", s, ThreadType="ISOMetricProfile", ThreadSize="M10x1.5", Threaded=True, ModelThread=True, DepthType="ThroughAll")
n.Placement.Base = V(25, 0, 0); done(d, "04-bu-long-dai-oc")

# 5 ---- Lò xo nén, mài phẳng hai đầu
d, b = new("lo_xo")
s = sketch(b, "day_sk", "XZ"); circle(s, 12, 0, 3); feat(b, "AdditiveHelix", "vong_xoan", s, ReferenceAxis=(s, ["V_Axis"]), Mode="pitch-turns-angle", Pitch=6, Turns=8)
s = sketch(b, "mai_sk", "XZ"); rect(s, 40, 10, 0, -5); rect(s, 40, 10, 0, 53); feat(b, "Pocket", "mai_dau", s, Length=40, side="Symmetric")
done(d, "05-lo-xo")

# 6 ---- Chai
d, b = new("chai")
s = sketch(b, "day"); circle(s, 0, 0, 64); f = feat(b, "Pad", "than", s, Length=110)
t = sketch(b, "vai_duoi", z=110); circle(t, 0, 0, 64); u = sketch(b, "vai_giua", z=130); circle(u, 0, 0, 50); w = sketch(b, "vai_tren", z=150); circle(w, 0, 0, 28); feat(b, "AdditiveLoft", "vai", t, Sections=[u, w])
s = sketch(b, "co_sk", z=150); circle(s, 0, 0, 28); f = feat(b, "Pad", "co", s, Length=22)
f = feat(b, "Fillet", "bo_day", Base=(f, edges(f, lambda e: e.BoundBox.ZMax < 1e-6)), Radius=8)
f = feat(b, "Thickness", "rong_ruot", Base=(f, top(f)), Value=1.5, Reversed=True)
s = sketch(b, "ren_sk", "XZ"); poly(s, [(13.6, 156), (15.5, 156.8), (15.5, 157.6), (13.6, 158.4)]); feat(b, "AdditiveHelix", "ren_co", s, ReferenceAxis=(s, ["V_Axis"]), Mode="pitch-turns-angle", Pitch=4, Turns=2.5)
done(d, "06-chai")

# 7 ---- Khuỷu ống có bích
d, b = new("khuyu_ong")
p = sketch(b, "duong_dan", "XZ"); p.addGeometry([Part.LineSegment(V(0, 0, 0), V(0, 30, 0)), Part.Arc(V(0, 30, 0), V(11.716, 58.284, 0), V(40, 70, 0)), Part.LineSegment(V(40, 70, 0), V(70, 70, 0))])
for c in (C("Coincident", 0, 1, -1, 1), C("Vertical", 0), C("Tangent", 0, 2, 1, 2), C("Tangent", 1, 1, 2, 1), C("Horizontal", 2), C("Radius", 1, 40), C("DistanceY", -1, 1, 2, 2, 70), C("DistanceX", -1, 1, 2, 2, 70)): p.addConstraint(c)
P3 = (p, ["Edge1", "Edge2", "Edge3"])
s = sketch(b, "ngoai_sk"); circle(s, 0, 0, 34); feat(b, "AdditivePipe", "ong_ngoai", s, Spine=P3)
s = sketch(b, "bich1_sk"); circle(s, 0, 0, 70); [circle(s, 26 * x, 26 * y, 7) for x, y in ((.70710678, .70710678), (-.70710678, .70710678), (-.70710678, -.70710678), (.70710678, -.70710678))]; feat(b, "Pad", "bich_1", s, Length=8)
s = sketch(b, "bich2_sk", "YZ", z=70); circle(s, 0, 70, 70); [circle(s, 18.385 * x, 70 + 18.385 * y, 7) for x in (1, -1) for y in (1, -1)]; feat(b, "Pad", "bich_2", s, Length=8, Reversed=True)
s = sketch(b, "trong_sk"); circle(s, 0, 0, 26); feat(b, "SubtractivePipe", "long_ong", s, Spine=P3)
done(d, "07-khuyu-ong")

# 8 ---- Bánh răng trụ m2 z24
d, b = new("banh_rang")
from PartDesign import InvoluteGearFeature  # noqa: E402

g = InvoluteGearFeature.makeInvoluteGear("bien_dang_rang") if hasattr(InvoluteGearFeature, "makeInvoluteGear") else InvoluteGearFeature.makeInvoluteGear("bien_dang_rang")
g.NumberOfTeeth = 24; g.Modules = 2; g.PressureAngle = 20
if g.getParentGeoFeatureGroup() is not b: b.addObject(g)
d.recompute(); feat(b, "Pad", "vanh_rang", g, Length=16)
s = sketch(b, "moay_o_sk", z=16); circle(s, 0, 0, 24); feat(b, "Pad", "moay_o", s, Length=10)
s = sketch(b, "lom_sk", z=16); circle(s, 0, 0, 38); circle(s, 0, 0, 24); feat(b, "Pocket", "lom_mat", s, Length=5)
s = sketch(b, "truc_sk", z=26); circle(s, 0, 0, 12); feat(b, "Pocket", "lo_truc", s, Type="ThroughAll")
s = sketch(b, "then_sk", z=26); rect(s, 3.8, 4, 5.9, 0); feat(b, "Pocket", "ranh_then", s, Type="ThroughAll")
done(d, "08-banh-rang")

# 9 ---- Núm vặn có khía và chữ
d, b = new("num_van")
s = sketch(b, "than_sk"); circle(s, 0, 0, 36); f = feat(b, "Pad", "than", s, Length=18, TaperAngle=-3)
f = feat(b, "Fillet", "bo_tren", Base=(f, edges(f, lambda e: abs(e.BoundBox.ZMin - 18) < 1e-6)), Radius=2)
s = sketch(b, "khia_sk", z=18); circle(s, 18.5, 0, 3); k = feat(b, "Pocket", "khia", s, Length=15)
feat(b, "PolarPattern", "24_khia", Originals=[k], Axis=(origin(b, "Z_Axis"), [""]), Angle=360, Occurrences=24)
s = sketch(b, "lo_D_sk"); r = 3.0; y = 1.5; x = math.sqrt(r * r - y * y)
a = s.addGeometry(Part.ArcOfCircle(Part.Circle(V(), V(0, 0, 1), r), math.atan2(y, -x), 2 * math.pi + math.atan2(y, x))); l = s.addGeometry(Part.LineSegment(V(x, y, 0), V(-x, y, 0)))
for c in (C("Coincident", a, 3, -1, 1), C("Coincident", a, 2, l, 1), C("Coincident", l, 2, a, 1), C("Horizontal", l), C("Radius", a, r), C("DistanceY", -1, 1, l, 1, y)): s.addConstraint(c)
feat(b, "Pocket", "lo_truc_D", s, Length=12, Reversed=True)
s = sketch(b, "vach_sk", z=18); rect(s, 9, 1.6, 9.5, 0); feat(b, "Pocket", "vach_chi", s, Length=0.8)
done(d, "09-num-van")

# 10 ---- Cánh quạt
d, b = new("canh_quat")
s = sketch(b, "moay_o_sk"); circle(s, 0, 0, 24); feat(b, "Pad", "moay_o", s, Length=16)


def blade(name, x, w, t, deg):
    sk = sketch(b, name, "YZ", z=x); c0, s0 = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    pts = [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)]
    poly(sk, [(p * c0 - q * s0, 8 + p * s0 + q * c0) for p, q in pts])
    return sk


a, m, e = blade("canh_goc", 9, 14, 3, 40), blade("canh_giua", 35, 22, 2, 28), blade("canh_mui", 60, 16, 1.2, 18)
l = feat(b, "AdditiveLoft", "canh", a, Sections=[m, e]); feat(b, "PolarPattern", "5_canh", Originals=[l], Axis=(origin(b, "Z_Axis"), [""]), Angle=360, Occurrences=5)
s = sketch(b, "lo_sk", z=16); circle(s, 0, 0, 5); feat(b, "Pocket", "lo_truc", s, Type="ThroughAll")
done(d, "10-canh-quat")
log("KET QUA projects:", "OK" if not bad else "%d LOI" % bad)
