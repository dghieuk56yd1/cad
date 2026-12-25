"""Mỗi nhóm công cụ Sketcher một sketch -> samples/02-sketcher.FCStd"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403

doc = App.newDocument("sketcher")
Z = V(0, 0, 1)


def sk(name, i, j):
    s = doc.addObject("Sketcher::SketchObject", name)
    s.Placement.Base = V(90 * i, -90 * j, 0)
    return s


L = lambda a, b: Part.LineSegment(V(*a, 0), V(*b, 0))  # noqa: E731

# hàng 1: hình cơ bản (nhãn "free" = cố ý để tự do cho bạn tập ràng buộc)
s = sk("hinh_co_ban", 0, 0); s.Label = "hinh_co_ban (free)"
s.addGeometry([Part.Point(V(-30, 30, 0)), L((-20, 30), (0, 30)), Part.Circle(V(20, 25, 0), Z, 8),
               Part.Arc(V(-30, 5, 0), V(-22, 13, 0), V(-14, 5, 0)), Part.Ellipse(V(10, 5, 0), 14, 7)])
s.exposeInternalGeometry(4)
s = sk("conic", 1, 0); s.Label = "conic (free)"
s.addGeometry([Part.ArcOfEllipse(Part.Ellipse(V(-15, 15, 0), 16, 9), 0.3, 3.5), Part.ArcOfHyperbola(Part.Hyperbola(V(0, -20, 0), 8, 6), -1.2, 1.2), Part.ArcOfParabola(Part.Parabola(V(-25, -20, 0), V(-28, -20, 0), Z), -14, 14)])
s = sk("polyline_tiep_tuyen", 2, 0)
s.addGeometry([L((0, 0), (30, 0)), Part.ArcOfCircle(Part.Circle(V(30, 10, 0), Z, 10), -math.pi / 2, math.pi / 2), L((30, 20), (0, 20)), L((0, 20), (0, 0))])
for c in (C("Tangent", 0, 2, 1, 1), C("Tangent", 1, 2, 2, 1), C("Coincident", 2, 2, 3, 1), C("Coincident", 3, 2, 0, 1), C("Coincident", 0, 1, -1, 1), C("Horizontal", 0), C("Horizontal", 2), C("Vertical", 3), C("DistanceX", 0, 1, 0, 2, 30), C("Radius", 1, 10)):
    s.addConstraint(c)
s = sk("da_giac", 3, 0); hexagon(s, 40)

# hàng 2: mỗi ràng buộc một ví dụ
s = sk("rb_hinh_hoc", 0, 1)  # hình bình hành: Parallel, Perpendicular, Symmetric (trung điểm)
s.addGeometry([L((0, 0), (40, 0)), L((40, 0), (50, 25)), L((50, 25), (10, 25)), L((10, 25), (0, 0)), L((20, 0), (20, 25))])
for i in range(4): s.addConstraint(C("Coincident", i, 2, (i + 1) % 4, 1))
for c in (C("Coincident", 0, 1, -1, 1), C("Horizontal", 0), C("Parallel", 0, 2), C("Parallel", 1, 3), C("DistanceX", 0, 1, 0, 2, 40), C("DistanceY", 0, 1, 2, 2, 25), C("Angle", 0, 1, 3, 2, math.radians(68)), C("PointOnObject", 4, 2, 2), C("Perpendicular", 0, 4), C("Symmetric", 0, 1, 0, 2, 4, 1)): s.addConstraint(c)
s.toggleConstruction(4)
s = sk("rb_kich_thuoc", 1, 1)  # đủ loại kích thước, 1 kích thước tham chiếu
s.addGeometry([L((0, 0), (50, 0)), L((50, 0), (50, 15)), L((50, 15), (30, 35)), L((30, 35), (0, 35)), L((0, 35), (0, 0)), Part.Circle(V(15, 17, 0), Z, 6)])
for i in range(5): s.addConstraint(C("Coincident", i, 2, (i + 1) % 5, 1))
for c in (C("Coincident", 0, 1, -1, 1), C("Horizontal", 0), C("Vertical", 1), C("Horizontal", 3), C("Vertical", 4), C("DistanceX", 0, 1, 0, 2, 50), C("DistanceY", 4, 2, 4, 1, 35), C("DistanceY", 1, 1, 1, 2, 15), C("Angle", 1, 2, 2, 1, math.radians(135)), C("Diameter", 5, 12), C("DistanceX", -1, 1, 5, 3, 15), C("DistanceY", -1, 1, 5, 3, 17)): s.addConstraint(c)
i = s.addConstraint(C("Distance", 2, 1, 2, 2, 28.28)); s.setDriving(i, False)
s.renameConstraint(5, "goc"); s.renameConstraint(10, "rong"); s.renameConstraint(11, "cao"); s.setExpression("Constraints.cao", ".Constraints.rong * 0.7")

# hàng 2-3: công cụ sửa
s = sk("fillet_chamfer", 2, 1); s.Label = "fillet_chamfer (free)"
g = [s.addGeometry(x) for x in (L((0, 0), (40, 0)), L((40, 0), (40, 30)), L((40, 30), (0, 30)), L((0, 30), (0, 0)))]
for i in range(4): s.addConstraint(C("Coincident", i, 2, (i + 1) % 4, 1))
s.fillet(1, 2, 8, True)
s = sk("mang_dung", 3, 1); s.Label = "mang (free)"
s.addGeometry(Part.Circle(V(0, 0, 0), Z, 4)); s.addRectangularArray([0], V(14, 0, 0), False, 3, 4, True)
s = sk("doi_xung", 0, 2); s.Label = "doi_xung (free)"
s.addGeometry([L((5, 0), (25, 5)), L((25, 5), (18, 28)), L((0, -5), (0, 35))]); s.toggleConstruction(2); s.addSymmetric([0, 1], 2)
s = sk("trim", 1, 2); s.Label = "trim (free)"
s.addGeometry([Part.Circle(V(0, 0, 0), Z, 18), Part.Circle(V(20, 0, 0), Z, 18)]); s.trim(0, V(18, 0, 0)); s.trim(1, V(2, 0, 0))

# hàng 3: B-spline
s = sk("bspline", 2, 2); s.Label = "bspline (free)"
b = Part.BSplineCurve(); b.buildFromPoles([V(-30, 0, 0), V(-20, 30, 0), V(0, -20, 0), V(20, 30, 0), V(30, 0, 0)], False, 3)
i = s.addGeometry(b); s.exposeInternalGeometry(i); s.modifyBSplineKnotMultiplicity(i, 2, 1)
s = sk("bspline_kin", 3, 2); s.Label = "bspline_kin (free)"
b = Part.BSplineCurve(); b.buildFromPoles([V(25 * math.cos(a), 18 * math.sin(a), 0) for a in [k * math.pi / 4 for k in range(8)]], True, 3); s.addGeometry(b)

# External geometry + Carbon copy
bd = body(doc, "tham_chieu"); q = sketch(bd, "goc_sk"); rect(q, 50, 30); f = feat(bd, "Pad", "khoi", q, Length=10); q.Visibility = False
t = sketch(bd, "chieu_canh", z=10)
t.addExternal(f.Name, edges(f, lambda e: abs(e.BoundBox.ZMin - 10) < 1e-6 and abs(e.BoundBox.YMin - 15) < 1e-6)[0])
g = t.addGeometry(Part.Circle(V(0, 5, 0), Z, 5)); t.addConstraint(C("Radius", g, 5)); t.addConstraint(C("PointOnObject", g, 3, -2)); t.addConstraint(C("Tangent", g, -3))
feat(bd, "Pad", "mau", t, Length=6)
bd.Placement.Base = V(0, -300, 0)
bad = save(doc, "02-sketcher.FCStd")
log("KET QUA sketcher:", "OK" if not bad else "%d LOI" % bad)
