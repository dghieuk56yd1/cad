"""Mỗi lệnh Part Design một Body riêng -> samples/03-part-design.FCStd (và bản _26 cho lệnh chỉ có từ 26.3)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403

doc = App.newDocument("part_design")


def block(name, w=40, d=30, h=20, label=None):
    b = body(doc, name, label)
    s = sketch(b, name + "_sk")
    rect(s, w, d)
    return b, feat(b, "Pad", name + "_pad", s, Length=h)


vert = lambda e: abs(e.BoundBox.ZLength) > 1 and e.BoundBox.XLength < 1e-6 and e.BoundBox.YLength < 1e-6  # noqa: E731

# ---- thêm vật liệu
b = body(doc, "pad"); s = sketch(b, "pad_sk"); rect(s, 40, 30); circle(s, 0, 0, 12); feat(b, "Pad", "pad_1", s, Length=15)
b = body(doc, "pad_taper"); s = sketch(b, "pad_taper_sk"); rect(s, 40, 30); feat(b, "Pad", "pad_taper_1", s, Length=20, TaperAngle=-15)
b = body(doc, "pad_two_sides"); s = sketch(b, "pad_two_sk"); circle(s, 0, 0, 30)
f = feat(b, "Pad", "pad_two_1", s, side="Two sides", Length=25, Length2=8); f.TaperAngle2 = -20
b = body(doc, "revolve"); s = sketch(b, "revolve_sk", "XZ"); poly(s, [(5, 0), (22, 0), (22, 6), (12, 6), (9, 28), (5, 28)])
feat(b, "Revolution", "revolve_1", s, ReferenceAxis=(s, ["V_Axis"]), Angle=270)
b = body(doc, "loft"); s = sketch(b, "loft_a"); rect(s, 40, 40); t = sketch(b, "loft_b", z=35); circle(t, 0, 0, 22)
feat(b, "AdditiveLoft", "loft_1", s, Sections=[t])
b = body(doc, "pipe"); p = sketch(b, "pipe_path", "XZ")
g = p.addGeometry([Part.LineSegment(V(0, 0, 0), V(0, 20, 0)), Part.Arc(V(0, 20, 0), V(4.393, 30.607, 0), V(15, 35, 0)), Part.LineSegment(V(15, 35, 0), V(40, 35, 0))])
for c in (C("Coincident", 0, 1, -1, 1), C("Vertical", 0), C("Tangent", 0, 2, 1, 2), C("Tangent", 1, 1, 2, 1), C("Horizontal", 2), C("Radius", 1, 15), C("DistanceY", -1, 1, 2, 2, 35), C("DistanceX", -1, 1, 2, 2, 40)): p.addConstraint(c)
s = sketch(b, "pipe_sk"); circle(s, 0, 0, 16); circle(s, 0, 0, 11); feat(b, "AdditivePipe", "pipe_1", s, Spine=(p, ["Edge1", "Edge2", "Edge3"]))
b = body(doc, "helix"); s = sketch(b, "helix_sk", "XZ"); circle(s, 14, 0, 4)
feat(b, "AdditiveHelix", "helix_1", s, ReferenceAxis=(s, ["V_Axis"]), Mode="pitch-turns-angle", Pitch=7, Turns=5)
b = body(doc, "primitives")
feat(b, "AdditiveBox", "prim_box", Length=40, Width=30, Height=12)
feat(b, "AdditiveCylinder", "prim_cyl", Radius=8, Height=25, Placement=App.Placement(V(12, 15, 0), App.Rotation()))
feat(b, "SubtractiveSphere", "prim_sphere", Radius=9, Placement=App.Placement(V(31, 15, 12), App.Rotation()))

# ---- bớt vật liệu
b, f = block("pocket"); s = sketch(b, "pocket_sk", z=20); rect(s, 24, 14); feat(b, "Pocket", "pocket_1", s, Length=8)
s = sketch(b, "pocket_sk2", z=20); circle(s, 0, 0, 8); feat(b, "Pocket", "pocket_through", s, Type="ThroughAll")
b, f = block("hole", 60, 30, 16); s = sketch(b, "hole_sk", z=16); circle(s, -18, 0, 5)
feat(b, "Hole", "hole_counterbore", s, ThreadType="ISOMetricProfile", ThreadSize="M6x1.0", Threaded=False, HoleCutType="Counterbore", DepthType="ThroughAll")
s = sketch(b, "hole_sk2", z=16); circle(s, 0, 0, 5)
feat(b, "Hole", "hole_countersink", s, ThreadType="ISOMetricProfile", ThreadSize="M6x1.0", Threaded=False, HoleCutType="Countersink", DepthType="ThroughAll")
s = sketch(b, "hole_sk3", z=16); circle(s, 18, 0, 5)
feat(b, "Hole", "hole_thread", s, ThreadType="ISOMetricProfile", ThreadSize="M8x1.25", Threaded=True, ModelThread=True, DepthType="Dimension", Depth=12, ThreadDepthType="Hole Depth")
b = body(doc, "groove"); s = sketch(b, "groove_sk"); circle(s, 0, 0, 40); feat(b, "Pad", "groove_pad", s, Length=24)
s = sketch(b, "groove_sk2", "XZ"); poly(s, [(20, 6), (14, 10), (14, 14), (20, 18)]); feat(b, "Groove", "groove_1", s, ReferenceAxis=(s, ["V_Axis"]), Angle=360)
b, f = block("sub_loft", 40, 40, 25); s = sketch(b, "sub_loft_a", z=25); rect(s, 32, 32); t = sketch(b, "sub_loft_b", z=5); circle(t, 0, 0, 14); feat(b, "SubtractiveLoft", "sub_loft_1", s, Sections=[t])
b, f = block("sub_pipe", 60, 40, 14); p = sketch(b, "sub_pipe_path", z=14); g = p.addGeometry([Part.LineSegment(V(-30, -10, 0), V(0, -10, 0)), Part.Arc(V(0, -10, 0), V(7.071, -7.071, 0), V(10, 0, 0)), Part.LineSegment(V(10, 0, 0), V(10, 20, 0))])
for c in (C("Horizontal", 0), C("Tangent", 0, 2, 1, 1), C("Tangent", 1, 2, 2, 1), C("Vertical", 2), C("Radius", 1, 10), C("DistanceX", 0, 1, -1, 1, 30), C("DistanceY", 0, 1, -1, 1, 10), C("DistanceX", -1, 1, 2, 2, 10), C("DistanceY", -1, 1, 2, 2, 20)): p.addConstraint(c)
s = sketch(b, "sub_pipe_sk", "YZ", z=-30); circle(s, -10, 14, 8); feat(b, "SubtractivePipe", "sub_pipe_1", s, Spine=(p, ["Edge1", "Edge2", "Edge3"]))
b = body(doc, "sub_helix"); s = sketch(b, "sub_helix_sk"); circle(s, 0, 0, 20); feat(b, "Pad", "sub_helix_pad", s, Length=40)
s = sketch(b, "sub_helix_sk2", "XZ"); poly(s, [(11, -1.6), (8.2, -0.35), (8.2, 0.35), (11, 1.6)]); feat(b, "SubtractiveHelix", "sub_helix_1", s, ReferenceAxis=(s, ["V_Axis"]), Mode="pitch-height-angle", Pitch=4, Height=44)

# ---- hoàn thiện
b, f = block("fillet"); feat(b, "Fillet", "fillet_1", Base=(f, edges(f, vert)), Radius=6)
b, f = block("chamfer"); feat(b, "Chamfer", "chamfer_1", Base=(f, top(f)), Size=3)
b, f = block("draft"); feat(b, "Draft", "draft_1", Base=(f, faces(f, lambda a: a.BoundBox.ZLength > 1)), NeutralPlane=(origin(b, "XY_Plane"), [""]), Angle=10, Reversed=True)
b, f = block("thickness"); feat(b, "Thickness", "thickness_1", Base=(f, top(f)), Value=2, Reversed=True, Join="Intersection")

# ---- nhân bản
b, f = block("mirror", 50, 30, 8); s = sketch(b, "mirror_sk", z=8); circle(s, 17, 8, 7); h = feat(b, "Pad", "mirror_boss", s, Length=10); feat(b, "Mirrored", "mirror_1", Originals=[h], MirrorPlane=(origin(b, "YZ_Plane"), [""]))
b, f = block("linear", 60, 24, 8); s = sketch(b, "linear_sk", z=8); circle(s, -24, 0, 6); h = feat(b, "Pocket", "linear_hole", s, Type="ThroughAll"); feat(b, "LinearPattern", "linear_1", Originals=[h], Direction=(origin(b, "X_Axis"), [""]), Length=48, Occurrences=5)
b = body(doc, "polar"); s = sketch(b, "polar_sk"); circle(s, 0, 0, 50); feat(b, "Pad", "polar_pad", s, Length=8); s = sketch(b, "polar_sk2", z=8); circle(s, 18, 0, 7); h = feat(b, "Pocket", "polar_hole", s, Type="ThroughAll"); feat(b, "PolarPattern", "polar_1", Originals=[h], Axis=(origin(b, "Z_Axis"), [""]), Angle=360, Occurrences=6)
b, f = block("multi", 70, 50, 6); s = sketch(b, "multi_sk", z=6); circle(s, 10, 17, 5); h = feat(b, "Pocket", "multi_hole", s, Type="ThroughAll")
m = b.newObject("PartDesign::MultiTransform", "multi_1"); m.Originals = [h]
l = b.newObject("PartDesign::LinearPattern", "multi_linear"); l.Direction = (origin(b, "X_Axis"), [""]); l.Length = 18; l.Occurrences = 3
r1 = b.newObject("PartDesign::Mirrored", "multi_mx"); r1.MirrorPlane = (origin(b, "YZ_Plane"), [""]); r2 = b.newObject("PartDesign::Mirrored", "multi_my"); r2.MirrorPlane = (origin(b, "XZ_Plane"), [""])
m.Transformations = [l, r1, r2]; b.Tip = m

# ---- boolean, binder, datum
tool, _ = block("boolean_tool", 20, 50, 10, "boolean_tool (dụng cụ cắt)"); tool.Placement.Base = V(0, 0, 10)
b, f = block("boolean", 50, 30, 20); o = b.newObject("PartDesign::Boolean", "boolean_1"); o.Type = "Cut"; o.setObjects([tool])
b, f = block("datum", 40, 40, 20); d = b.newObject("PartDesign::Plane", "datum_plane"); d.AttachmentSupport = [(origin(b, "XY_Plane"), "")]; d.MapMode = "FlatFace"; d.AttachmentOffset = App.Placement(V(0, 0, 20), App.Rotation(V(1, 0, 0), 30)); doc.recompute()
s = sketch(b, "datum_sk", support=[(d, "")]); circle(s, 0, 0, 14); feat(b, "Pad", "datum_boss", s, Length=18, side="Symmetric")

# "boolean" giữ nguyên ở gốc: FreeCAD 26.3 cắt theo vị trí thật của hai Body, bản 1.1 thì bỏ qua Placement của Body đích
N = [o for o in doc.Objects if o.TypeId == "PartDesign::Body" and o.Name not in ("boolean", "boolean_tool")]
for i, b in enumerate(N, 1): b.Placement.Base = V(80 * (i % 6), -80 * (i // 6), 0)
bad = save(doc, "03-part-design.FCStd")

if NEW:  # các lệnh chỉ có từ FreeCAD 26.3
    doc = App.newDocument("part_design_26")
    b = body(doc, "circular"); s = sketch(b, "c_sk"); circle(s, 0, 0, 70); feat(b, "Pad", "c_pad", s, Length=6); s = sketch(b, "c_sk2", z=6); circle(s, 0, 0, 5); h = feat(b, "Pocket", "c_hole", s, Type="ThroughAll")
    feat(b, "CircularPattern", "circular_1", Originals=[h], Axis=(origin(b, "Z_Axis"), [""]), RadialDistance=13, TangentialDistance=12, NumberCircles=3, Symmetry=6)
    b, f = block("path", 80, 40, 6); p = sketch(b, "p_path", z=6); g = p.addGeometry(Part.Arc(V(-30, -10, 0), V(0, 12, 0), V(30, -10, 0)))
    for c in (C("Symmetric", 0, 1, 0, 2, -2), C("DistanceX", 0, 2, 0, 1, 60), C("DistanceY", 0, 1, -1, 1, 10), C("Radius", 0, p.Geometry[0].Radius)): p.addConstraint(c)
    x, y = -30, -10; s = sketch(b, "p_sk", z=6); circle(s, x, y, 6); h = feat(b, "Pocket", "p_hole", s, Type="ThroughAll")
    feat(b, "PathPattern", "path_1", Originals=[h], Path=(p, [""]), Count=7, RelativeToFirst=True)
    b, f = block("point", 70, 50, 6); p = sketch(b, "pt_points", z=6)
    pts = [(-25, -15), (-10, 12), (5, -5), (20, 15), (27, -12)]
    for q in pts: pin(p, p.addGeometry(Part.Point(V(*q, 0))), 1, *q)
    s = sketch(b, "pt_sk", z=6); circle(s, *pts[0], 6); h = feat(b, "Pocket", "pt_hole", s, Type="ThroughAll"); feat(b, "PointPattern", "point_1", Originals=[h], PointObject=p, RelativeToFirst=False)
    b, f = block("defeature"); f = feat(b, "Fillet", "df_fillet", Base=(f, edges(f, vert)), Radius=5); s = sketch(b, "df_sk", z=20); circle(s, 0, 0, 10); f = feat(b, "Pocket", "df_hole", s, Type="ThroughAll")
    feat(b, "Defeaturing", "defeaturing_1", Base=(f, faces(f, lambda a: "Cylinder" in a.Surface.TypeId and abs(a.Surface.Radius - 5) < 1e-6 and a.Area > 300)))
    for i, b in enumerate(o for o in doc.Objects if o.TypeId == "PartDesign::Body"): b.Placement.Base = V(90 * i, 0, 0)
    bad += save(doc, "03-part-design-26.FCStd")
log("KET QUA part_design:", "OK" if not bad else "%d LOI" % bad)
