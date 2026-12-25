"""Spreadsheet + expression + Link array + cấu hình -> samples/08-bang-tinh-link.FCStd ; Mesh -> samples/11-mesh.FCStd"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403
import Mesh  # noqa: E402
import MeshPart  # noqa: E402

doc = App.newDocument("bang_tinh")
t = doc.addObject("Spreadsheet::Sheet", "KT")
rows = [("Tên", "S", "M", "L"), ("dài", "=40 mm", "=60 mm", "=90 mm"), ("rộng", "=20 mm", "=30 mm", "=40 mm"), ("dày", "=5 mm", "=6 mm", "=8 mm"), ("số lỗ", "2", "3", "5")]
for i, r in enumerate(rows):
    for j, c in enumerate(r): t.set("ABCD"[j] + str(i + 2), c)
t.set("A1", "Cỡ (đổi ô B1: 1=S 2=M 3=L)"); t.set("B1", "2"); t.setAlias("B1", "co"); doc.recompute()
for i, al in enumerate(("dai", "rong", "day", "solo")):
    r = i + 3; t.set("F%d" % r, "=co == 1 ? B%d : (co == 2 ? C%d : D%d)" % (r, r, r)); t.setAlias("F%d" % r, al); t.set("E%d" % r, "dùng →")
t.set("F2", "ĐANG DÙNG"); doc.recompute()
b = body(doc, "tam"); s = sketch(b, "tam_sk"); g = poly(s, [(0, 0), (60, 0), (60, 30), (0, 30)])
for i, c in enumerate(s.Constraints):
    if c.Type in ("DistanceX", "DistanceY"): s.setExpression("Constraints[%d]" % i, "KT.dai" if c.Type == "DistanceX" else "KT.rong")
p = feat(b, "Pad", "tam_pad", s); p.setExpression("Length", "KT.day")
s = sketch(b, "lo_sk"); c = circle(s, 8, 15, 6)
i = next(i for i, c in enumerate(s.Constraints) if c.Type == "DistanceY"); s.setExpression("Constraints[%d]" % i, "KT.rong / 2")
h = feat(b, "Pocket", "lo", s, Type="ThroughAll", Reversed=True); l = feat(b, "LinearPattern", "day_lo", Originals=[h], Direction=(origin(b, "X_Axis"), [""]), Length=44, Occurrences=3)
l.setExpression("Length", "KT.dai - 16 mm"); l.setExpression("Occurrences", "KT.solo"); doc.recompute()
bad = 0
for co, want in ((1, 40 * 20 * 5 - 2 * math.pi * 9 * 5), (3, 90 * 40 * 8 - 5 * math.pi * 9 * 8), (2, 60 * 30 * 6 - 3 * math.pi * 9 * 6)):
    t.set("B1", str(co)); doc.recompute(); ok = abs(b.Shape.Volume - want) < .1; bad += not ok; log("  co", co, "V=%.1f, tinh tay %.1f" % (b.Shape.Volume, want), "OK" if ok else "LOI")
k = doc.addObject("App::Link", "Link_don"); k.LinkedObject = b; k.Placement.Base = V(0, 60, 0)
k = doc.addObject("App::Link", "Link_mang"); k.LinkedObject = b; k.ElementCount = 4; k.ShowElement = False; k.PlacementList = [App.Placement(V(100 + 70 * i, 0, 0), App.Rotation(V(0, 0, 1), 15 * i)) for i in range(4)]
gr = doc.addObject("App::DocumentObjectGroup", "Nhom"); vs = doc.addObject("App::VarSet", "Bien")
for ty, n, v in (("Length", "a", 25), ("Angle", "goc", 30), ("Float", "he_so", 1.5), ("Bool", "bat", True), ("Integer", "dem", 4), ("String", "ten", "M6")): vs.addProperty("App::Property" + ty, n, "Bien", ""); setattr(vs, n, v)
bx = doc.addObject("Part::Box", "hop_bieu_thuc"); bx.Placement.Base = V(0, -80, 0); bx.setExpression("Length", "Bien.a * Bien.he_so"); bx.setExpression("Width", "Bien.bat ? Bien.a : 10 mm"); bx.setExpression("Height", "max(5 mm; Bien.a * sin(Bien.goc))"); bx.setExpression("Placement.Rotation.Angle", "Bien.goc / 2")
doc.recompute(); ok = abs(bx.Shape.Volume - 37.5 * 25 * 12.5) < .01; bad += not ok; log("  bieu thuc", bx.Shape.Volume, "OK" if ok else "LOI")
bad += save(doc, "08-bang-tinh-link.FCStd")

doc = App.newDocument("mesh")
sh = Part.makeBox(40, 30, 20).fuse(Part.makeCylinder(9, 34, V(20, 15, 0))).cut(Part.makeCylinder(5, 40, V(20, 15, 0))); src = doc.addObject("Part::Feature", "goc_CAD"); src.Shape = sh.removeSplitter()


def mesh(n, m, i, j=0): o = doc.addObject("Mesh::Feature", n); o.Mesh = m; o.Placement.Base = V(70 * i, -60 * j, 0); log("  %-14s dinh=%d tamgiac=%d kin=%s V=%.0f" % (n, m.CountPoints, m.CountFacets, m.isSolid(), m.Volume)); return o


tho, min_ = MeshPart.meshFromShape(Shape=src.Shape, LinearDeflection=2, AngularDeflection=1.0), MeshPart.meshFromShape(Shape=src.Shape, LinearDeflection=.05, AngularDeflection=.2)
mesh("tho_2mm", tho, 1); mesh("min_0_05mm", min_, 2)
import random  # noqa: E402

random.seed(1); scan = Mesh.createSphere(14.0, 60)  # giả làm dữ liệu quét: mặt cầu có nhiễu
pts, tri = scan.Topology; pts = [tuple(c * k for c in p) for p, k in ((p, 1 + random.uniform(-.02, .02)) for p in pts)]
scan = Mesh.Mesh([[pts[i] for i in f] for f in tri]); mesh("quet_nhieu", scan, 0, 2)
r = scan.copy(); r.smooth("Taubin", 10); mesh("smooth", r, 1, 2); d = r.copy(); d.decimate(.5, .8); mesh("decimate", d, 2, 2); bad += not d.isSolid()
h = tho.copy(); h.removeFacets([f.Index for f in h.Facets if f.Normal.y < -.99][:1]); mesh("thung_lo", h, 0, 1); f = h.copy(); f.fillupHoles(1000); f.harmonizeNormals(); mesh("va_lo", f, 1, 1)
# Cắt mesh: không dùng Mesh.difference() (kết quả sai thể tích), mà đổi sang solid, cắt bằng Part, rồi tạo lưới lại
hop = Part.Shape(); hop.makeShapeFromMesh(Mesh.createBox(30, 30, 20).Topology, .05); cat = Part.Solid(hop).removeSplitter().cut(Part.makeCylinder(8, 40, V(-20, 0, 0), V(1, 0, 0)))
c = MeshPart.meshFromShape(Shape=cat, LinearDeflection=.05, AngularDeflection=.2); mesh("mesh_cut", c, 2, 1); bad += not c.isSolid() or abs(c.Volume - (18000 - 30 * math.pi * 64)) > 20
q = Part.Shape(); q.makeShapeFromMesh(min_.Topology, .05); so = Part.Solid(q).removeSplitter(); o = doc.addObject("Part::Feature", "mesh_thanh_solid"); o.Shape = so; o.Placement.Base = V(210, 0, 0); log("  mesh->solid faces=%d V=%.0f, goc CAD V=%.0f" % (len(so.Faces), so.Volume, sh.Volume))
bad += abs(so.Volume - sh.Volume) / sh.Volume > .01
bad += save(doc, "11-mesh.FCStd")
log("KET QUA data_mesh:", "OK" if not bad else "%d LOI" % bad)
