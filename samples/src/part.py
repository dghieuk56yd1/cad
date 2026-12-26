"""Workbench Part: CSG, dựng khối, cắt ghép -> samples/05-part.FCStd"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403
import BOPTools.JoinFeatures as JF  # noqa: E402
import BOPTools.SplitFeatures as SF  # noqa: E402

doc = App.newDocument("part")
bad = 0
cell = [0, 0]


def at(o, i, j, dx=0, dy=0, dz=0):
    o.Placement.Base = V(90 * i + dx, -90 * j + dy, dz)
    return o


def mk(t, name, **p):
    o = doc.addObject(t, name)
    for k, v in p.items(): setattr(o, k, v)
    return o


def box(n, l, w, h): return mk("Part::Box", n, Length=l, Width=w, Height=h)
def cyl(n, r, h, a=360): return mk("Part::Cylinder", n, Radius=r, Height=h, Angle=a)


# khối nguyên thuỷ
at(box("Cube", 30, 20, 15), 0, 0); at(cyl("Cylinder", 10, 25), 0, 0, 50); at(mk("Part::Sphere", "Sphere", Radius=11), 1, 0, 10, 10, 11)
at(mk("Part::Cone", "Cone", Radius1=12, Radius2=4, Height=24), 1, 0, 45, 10); at(mk("Part::Torus", "Torus", Radius1=14, Radius2=4), 2, 0, 18, 10, 4)
at(mk("Part::Prism", "Prism", Polygon=5, Circumradius=12, Height=20), 2, 0, 55, 10); at(mk("Part::Wedge", "Wedge", Xmin=0, Ymin=0, Zmin=0, X2min=6, Z2min=6, Xmax=24, Ymax=18, Zmax=24, X2max=18, Z2max=18), 3, 0)
at(mk("Part::Ellipsoid", "Ellipsoid", Radius1=8, Radius2=16, Radius3=11), 3, 0, 55, 10, 8)

# boolean
def pair(n, i, j):
    a, b = at(box(n + "_A", 30, 30, 20), i, j), at(cyl(n + "_B", 11, 34), i, j, 28, 15, -7); return a, b


a, b = pair("cut", 0, 1); r = mk("Part::Cut", "Cut", Base=a, Tool=b)
a, b = pair("fuse", 1, 1); mk("Part::MultiFuse", "Union", Shapes=[a, b])
a, b = pair("common", 2, 1); mk("Part::MultiCommon", "Intersection", Shapes=[a, b])
a, b = pair("section", 3, 1); mk("Part::Section", "Section", Base=a, Tool=b)

# join / split
def tubes(n, i, j):
    o = at(cyl(n + "_o1", 10, 50), i, j, 0, 15); p = at(cyl(n + "_i1", 8, 50), i, j, 0, 15); doc.recompute(); t1 = mk("Part::Cut", n + "_ong1", Base=o, Tool=p)
    R = App.Rotation(V(0, 1, 0), 90); o = cyl(n + "_o2", 7, 30); p = cyl(n + "_i2", 5, 30)
    for q in (o, p): q.Placement = App.Placement(V(90 * i, -90 * j + 15, 25), R)
    return t1, mk("Part::Cut", n + "_ong2", Base=o, Tool=p)


t1, t2 = tubes("con", 0, 2); c = JF.makeConnect("Connect"); c.Objects = [t1, t2]
t1, t2 = tubes("emb", 1, 2); c = JF.makeEmbed("Embed"); c.Base, c.Tool = t1, t2
t1, t2 = tubes("cto", 2, 2); c = JF.makeCutout("Cutout"); c.Base, c.Tool = t1, t2
a, b = pair("bf", 3, 2); c = SF.makeBooleanFragments("BooleanFragments"); c.Objects = [a, b]
a, b = pair("xor", 0, 3); c = SF.makeXOR("XOR"); c.Objects = [a, b]
a = at(box("sl_A", 30, 30, 20), 1, 3); b = at(mk("Part::Plane", "sl_dao", Length=50, Width=50), 1, 3, -10, -10, 8); c = SF.makeSlice("Slice"); c.Base = a; c.Tools = [b]; c.Mode = "Split"

# dựng từ đường / sketch
def sq(n, w, i, j, z, round_=False):
    s = doc.addObject("Sketcher::SketchObject", n); (circle(s, 0, 0, w) if round_ else rect(s, w, w)); s.Placement.Base = V(90 * i + 20, -90 * j + 20, z); return s


s = sq("ex_sk", 24, 2, 3, 0); mk("Part::Extrusion", "Extrude", Base=s, DirMode="Normal", LengthFwd=25, Solid=True, TaperAngle=5)
s = doc.addObject("Sketcher::SketchObject", "rv_sk"); poly(s, [(8, 0), (18, 0), (14, 20), (8, 20)]); s.Placement = App.Placement(V(290, -250, 0), App.Rotation(V(1, 0, 0), 90)); mk("Part::Revolution", "Revolve", Source=s, Base=V(290, -250, 0), Axis=V(0, 0, 1), Angle=240, Solid=True)
a, b = sq("lo_a", 30, 0, 4, 0), sq("lo_b", 16, 0, 4, 30, True); mk("Part::Loft", "Loft", Sections=[a, b], Solid=True)
p = mk("Part::Helix", "sw_duong", Pitch=10, Height=30, Radius=12); p.Placement.Base = V(110, -340, 0); q = mk("Part::Circle", "sw_tietdien", Radius=2.5); q.Placement = App.Placement(V(122, -340, 0), App.Rotation(V(1, 0, 0), 90)); doc.recompute(); mk("Part::Sweep", "Sweep", Sections=[q], Spine=(p, ["Edge1"]), Solid=True, Frenet=True)
a = mk("Part::Line", "rs_1", X1=0, Y1=0, Z1=0, X2=30, Y2=0, Z2=0); b = mk("Part::Line", "rs_2", X1=0, Y1=20, Z1=0, X2=30, Y2=25, Z2=20)
for o in (a, b): o.Placement.Base = V(180, -350, 0)
mk("Part::RuledSurface", "RuledSurface", Curve1=(a, [""]), Curve2=(b, [""]))
s = sq("fc_ngoai", 30, 3, 4, 0); t = sq("fc_trong", 12, 3, 4, 0, True); mk("Part::Face", "FaceFromWires", Sources=[s, t], FaceMakerClass="Part::FaceMakerBullseye")

# hoàn thiện
a = at(box("fl_A", 30, 30, 20), 0, 5); doc.recompute(); mk("Part::Fillet", "Fillet", Base=a, Edges=[(i + 1, 5, 5) for i, e in enumerate(a.Shape.Edges) if e.BoundBox.ZLength > 1])
a = at(box("ch_A", 30, 30, 20), 1, 5); doc.recompute(); mk("Part::Chamfer", "Chamfer", Base=a, Edges=[(i + 1, 3, 3) for i, e in enumerate(a.Shape.Edges) if e.BoundBox.ZMin > 19])
a = at(box("th_A", 30, 30, 20), 2, 5); doc.recompute(); mk("Part::Thickness", "Thickness", Faces=(a, ["Face6"]), Value=-2, Join=2)
a = at(box("of_A", 24, 24, 16), 3, 5); mk("Part::Offset", "Offset3D", Source=a, Value=4)
s = sq("o2_sk", 24, 0, 6, 0); mk("Part::Offset2D", "Offset2D", Source=s, Value=5)
a = at(mk("Part::Wedge", "mi_A", Xmax=20, Ymax=20, Zmax=20), 1, 6); mk("Part::Mirroring", "Mirror", Source=a, Base=V(85, 0, 0), Normal=V(1, 0, 0))
a = at(box("sc_A", 12, 12, 12), 2, 6); mk("Part::Scale", "Scale", Base=a, Uniform=False, XScale=2, YScale=1, ZScale=.5)
a = at(box("pj_A", 40, 30, 10), 3, 6); doc.recompute(); s = sq("pj_sk", 12, 3, 6, 40, True)
mk("Part::ProjectOnSurface", "ProjectOnSurface", Projection=[(s, ["Edge1"])], SupportFace=(a, ["Face6"]), Direction=V(0, 0, -1), Mode="All")
a, b = at(box("cp_A", 12, 30, 8), 0, 7), at(box("cp_B", 12, 30, 20), 0, 7, 24); mk("Part::Compound", "Compound", Links=[a, b])
doc.recompute()

for o in doc.Objects:
    if o.TypeId.startswith("Part::") and not o.InList:
        ok = not o.Shape.isNull() and o.Shape.isValid(); bad += not ok
        log("  %-18s %9.1f mm3  solids=%d faces=%d %s" % (o.Name, o.Shape.Volume, len(o.Shape.Solids), len(o.Shape.Faces), "" if ok else "<-- LOI"))
if App.GuiUp:
    for o in doc.Objects:
        if o.InList and hasattr(o, "Shape"): o.ViewObject.Visibility = False
bad += save(doc, "05-part.FCStd")
log("KET QUA part:", "OK" if not bad else "%d LOI" % bad)
