"""Draft -> samples/06-draft.FCStd ; Surface -> samples/07-surface.FCStd"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403
import Draft  # noqa: E402

V2D = getattr(Draft, "make_shape_2d_view", None) or Draft.make_shape2dview
BEZ = getattr(Draft, "make_bez_curve", None) or Draft.make_bezcurve  # tên đổi từ 26.3
STR = getattr(Draft, "make_shape_string", None) or Draft.make_shapestring
doc = App.newDocument("draft")
P = lambda i, j, a=0: App.Placement(V(100 * i, -80 * j, 0), App.Rotation(V(0, 0, 1), a))  # noqa: E731
A = lambda i, j, x=0, y=0, z=0: V(100 * i + x, -80 * j + y, z)  # noqa: E731


def name(o, n):
    o.Label = n
    return o


# vẽ
name(Draft.make_line(A(0, 0), A(0, 0, 40, 30)), "Line")
name(Draft.make_wire([A(1, 0), A(1, 0, 25), A(1, 0, 25, 25), A(1, 0, 50, 25)], closed=False), "Polyline")
name(Draft.make_circle(20, P(2, 0)), "Circle"); name(Draft.make_circle(28, P(2, 0), startangle=20, endangle=160), "Arc")
name(Draft.make_ellipse(25, 14, P(3, 0)), "Ellipse"); r = name(Draft.make_rectangle(50, 30, P(4, 0)), "Rectangle"); r.FilletRadius = 6
name(Draft.make_polygon(6, 20, True, P(5, 0)), "Polygon")
name(Draft.make_bspline([A(0, 1), A(0, 1, 15, 25), A(0, 1, 35, 5), A(0, 1, 55, 28)]), "BSpline")
name(BEZ([A(1, 1), A(1, 1, 5, 35), A(1, 1, 45, 35), A(1, 1, 50, 0)], degree=3), "CubicBezier")
name(Draft.make_point(*A(2, 1)), "Point")
a, b = Draft.make_line(A(3, 1), A(3, 1, 40, 0)), Draft.make_line(A(3, 1, 40, 0), A(3, 1, 40, 30)); doc.recompute(); name(Draft.make_fillet([a.Shape.Edges[0], b.Shape.Edges[0]], 10), "Fillet")
font = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf", "/Library/Fonts/Arial Bold.ttf") if os.path.exists(f)), None)
if font:
    t = name(STR("FreeCAD", font, 16), "ShapeString"); t.Placement = P(4, 1); doc.recompute()
    e = doc.addObject("Part::Extrusion", "Chu_noi"); e.Base = t; e.DirMode = "Normal"; e.LengthFwd = 4; e.Solid = True
# sửa / nhân bản
k = Draft.make_rectangle(8, 8, P(0, 2)); doc.recompute(); name(Draft.make_ortho_array(k, V(14, 0, 0), V(0, 14, 0), V(0, 0, 10), 4, 3, 1, use_link=False), "OrthoArray")
k = Draft.make_rectangle(6, 6, P(1, 2)); k.Placement.Base += V(20, 0, 0); doc.recompute(); name(Draft.make_polar_array(k, 8, 360, A(1, 2), use_link=False), "PolarArray")
k = Draft.make_circle(3, P(2, 2)); doc.recompute(); name(Draft.make_circular_array(k, 12, 12, 3, 6, V(0, 0, 1), A(2, 2), use_link=False), "CircularArray")
w = Draft.make_bspline([A(3, 2), A(3, 2, 20, 25), A(3, 2, 60, 10)]); k = Draft.make_rectangle(4, 8, App.Placement()); doc.recompute(); name(Draft.make_path_array(k, w, 8, align=True), "PathArray")
pts = Draft.make_block([Draft.make_point(*A(4, 2, *q)) for q in ((0, 0), (20, 15), (40, 0), (25, -15))]) if hasattr(Draft, "make_block") else None
k = Draft.make_circle(4, App.Placement()); doc.recompute()
if pts: name(Draft.make_point_array(k, pts), "PointArray")
k = Draft.make_rectangle(30, 20, P(5, 2)); doc.recompute(); name(Draft.offset(k, V(0, -6, 0), copy=True), "Offset")
s = Draft.make_wire([A(0, 3), A(0, 3, 25, 0), A(0, 3, 10, 25)], closed=True, face=False); doc.recompute(); name(Draft.mirror(s, A(0, 3, 30, 0), A(0, 3, 30, 30)), "Mirror")
s = Draft.make_wire([A(1, 3), A(1, 3, 40), A(1, 3, 40, 25), A(1, 3, 0, 25)], closed=True); doc.recompute(); name(Draft.make_sketch([s], autoconstraints=True), "Draft_to_Sketch")
c = name(Draft.make_clone(s), "Clone"); c.Placement.Base += V(100, 0, 0); c.Scale = V(.5, .5, 1)
bx = doc.addObject("Part::Box", "hop"); bx.Placement = P(3, 3); bx.Length, bx.Width, bx.Height = 40, 25, 15; doc.recompute(); v = name(V2D(bx, V(0, -1, 0)), "Shape2DView"); v.Placement.Base += V(0, 40, 0)
u, _ = Draft.upgrade([Draft.make_line(A(4, 3), A(4, 3, 30)), Draft.make_line(A(4, 3, 30), A(4, 3, 30, 20)), Draft.make_line(A(4, 3, 30, 20), A(4, 3))], delete=True); [name(o, "Upgrade") for o in u]
# ghi chú
name(Draft.make_linear_dimension(A(0, 4), A(0, 4, 50), A(0, 4, 25, 10)), "Dimension"); name(Draft.make_text(["Ghi chú", "nhiều dòng"], A(1, 4)), "Text")
name(Draft.make_label(target_point=A(2, 4), placement=App.Placement(A(2, 4, 30, 20), App.Rotation()), custom_text="Nhãn", label_type="Custom"), "Label")
ly = Draft.make_layer("Lop_1"); doc.recompute()
bad = sum(1 for o in doc.Objects if "Invalid" in o.State)
for o in doc.Objects:
    if hasattr(o, "Shape") and not o.InList: log("  %-18s %-22s edges=%d" % (o.Label, Draft.get_type(o), len(o.Shape.Edges)))
bad += save(doc, "06-draft.FCStd")

doc = App.newDocument("surface")


def f(t, n, sh=None, **p):
    o = doc.addObject(t, n)
    if sh: o.Shape = sh
    for k, v in p.items(): setattr(o, k, v)
    return o


def spl(*pts):
    c = Part.BSplineCurve(); c.interpolate([V(*p) for p in pts]); return c.toShape()


c1, c2 = f("Part::Feature", "c1", spl((0, 0, 0), (30, 0, 15), (60, 0, 0))), f("Part::Feature", "c2", spl((60, 0, 0), (60, 25, 10), (60, 50, 0)))
c3, c4 = f("Part::Feature", "c3", spl((60, 50, 0), (30, 50, 20), (0, 50, 0))), f("Part::Feature", "c4", spl((0, 50, 0), (0, 25, 10), (0, 0, 0)))
B = [(c, ["Edge1"]) for c in (c1, c2, c3, c4)]; doc.recompute()
o = f("Surface::Filling", "Filling", BoundaryEdges=B, BoundaryOrder=[0] * 4, BoundaryFaces=[""] * 4)
pt = f("Part::Vertex", "diem_ep", X=30, Y=25, Z=28); doc.recompute(); o.Points = [(pt, ["Vertex1"])]
g = f("Surface::GeomFillSurface", "FillBoundaryCurves", BoundaryList=B, FillType="Stretched")  # Coons báo "Curves are disjoint" với cạnh B-spline; g.Placement.Base = V(80, 0, 0)
S3 = [f("Part::Feature", "s%d" % i, spl((160, 25 * i, 0), (185, 25 * i, 10 + 8 * (i % 2)), (210, 25 * i, 0))) for i in range(4)]; doc.recompute(); f("Surface::Sections", "Sections", NSections=[(s, ["Edge1"]) for s in S3])
doc.recompute(); e = f("Surface::Extend", "ExtendFace", Face=(g, ["Face1"]), ExtendUPos=.2, ExtendVNeg=.2); e.Placement.Base = V(0, 80, 0)
l1, l2 = f("Part::Line", "l1", X1=160, Y1=110, Z1=0, X2=180, Y2=110, Z2=0), f("Part::Line", "l2", X1=230, Y1=140, Z1=20, X2=210, Y2=140, Z2=20); doc.recompute()
try: f("Surface::FeatureBlendCurve", "BlendCurve", StartEdge=(l1, ["Edge1"]), EndEdge=(l2, ["Edge1"]), StartParameter=1.0, EndParameter=1.0, StartContinuity=2, EndContinuity=2, StartSize=1.0, EndSize=1.0)
except Exception as x: log("blend", x)
# mặt -> khối: 6 mặt kín thành solid, rồi làm dày một mặt cong
doc.recompute(); k = f("Part::Offset", "Day_2mm", Source=o, Value=2, Fill=True); k.Placement.Base = V(0, 160, 0); doc.recompute()
for o in doc.Objects:
    if o.TypeId.startswith(("Surface::", "Part::Offset")): log("  %-20s area=%.1f vol=%.1f valid=%s solids=%d" % (o.Name, o.Shape.Area, o.Shape.Volume, o.Shape.isValid(), len(o.Shape.Solids)))
bad += save(doc, "07-surface.FCStd")
log("KET QUA draft_surface:", "OK" if not bad else "%d LOI" % bad)
