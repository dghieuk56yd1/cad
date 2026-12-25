"""Hàm dùng chung cho các script dựng file mẫu. Mọi sketch tạo ra đều ràng buộc đủ (DoF = 0)."""
import math
import os

import FreeCAD as App
import Part
import Sketcher

V = App.Vector
C = Sketcher.Constraint
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VER = tuple(int(x) for x in App.Version()[:2])
NEW = VER[0] >= 26  # bản đánh số theo năm (26.3 trở đi)


def log(*a):
    App.Console.PrintMessage(" ".join(str(x) for x in a) + "\n")


def body(doc, name, label=None):
    b = doc.addObject("PartDesign::Body", name)
    b.Label = label or name
    return b


def origin(b, role):
    """role: XY_Plane, XZ_Plane, YZ_Plane, X_Axis, Y_Axis, Z_Axis"""
    return next(f for f in b.Origin.OriginFeatures if f.Role == role)


def sketch(b, name, plane="XY", z=0, support=None, mode="FlatFace"):
    s = b.newObject("Sketcher::SketchObject", name)
    s.AttachmentSupport = support or [(origin(b, plane + "_Plane"), "")]
    s.MapMode = mode
    s.AttachmentOffset = App.Placement(V(0, 0, z), App.Rotation())
    return s


def pin(s, geo, pos, x, y):
    """Khoá một điểm vào toạ độ (x, y) bằng ràng buộc tới gốc / trục / kích thước dương."""
    if abs(x) < 1e-9 and abs(y) < 1e-9:
        s.addConstraint(C("Coincident", geo, pos, -1, 1))
        return
    if abs(x) < 1e-9:
        s.addConstraint(C("PointOnObject", geo, pos, -2))
    else:
        s.addConstraint(C("DistanceX", -1, 1, geo, pos, x) if x > 0 else C("DistanceX", geo, pos, -1, 1, -x))
    if abs(y) < 1e-9:
        s.addConstraint(C("PointOnObject", geo, pos, -1))
    else:
        s.addConstraint(C("DistanceY", -1, 1, geo, pos, y) if y > 0 else C("DistanceY", geo, pos, -1, 1, -y))


def circle(s, x, y, d):
    g = s.addGeometry(Part.Circle(V(x, y, 0), V(0, 0, 1), d / 2))
    pin(s, g, 3, x, y)
    s.addConstraint(C("Diameter", g, d))
    return g


def poly(s, pts, closed=True):
    n = len(pts)
    last = n if closed else n - 1
    gs = [s.addGeometry(Part.LineSegment(V(*pts[i], 0), V(*pts[(i + 1) % n], 0))) for i in range(last)]
    for i in range(last - (0 if closed else 1)):
        s.addConstraint(C("Coincident", gs[i], 2, gs[(i + 1) % n], 1))
    for i, g in enumerate(gs):
        pin(s, g, 1, *pts[i])
    if not closed:
        pin(s, gs[-1], 2, *pts[-1])
    return gs


def rect(s, w, h, cx=0, cy=0):
    x0, y0 = cx - w / 2, cy - h / 2
    return poly(s, [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)])


def hexagon(s, flat):
    r = flat / math.sqrt(3)
    c = s.addGeometry(Part.Circle(V(), V(0, 0, 1), r), True)
    s.addConstraint(C("Coincident", c, 3, -1, 1))
    p = [V(r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i)), 0) for i in range(6)]
    g = [s.addGeometry(Part.LineSegment(p[i], p[(i + 1) % 6])) for i in range(6)]
    for i in range(6):
        s.addConstraint(C("Coincident", g[i], 2, g[(i + 1) % 6], 1))
    for i in range(5):
        s.addConstraint(C("Equal", g[i], g[i + 1]))
    for i in range(6):
        s.addConstraint(C("PointOnObject", g[i], 1, c))
    s.addConstraint(C("Horizontal", g[1]))
    s.addConstraint(C("Distance", g[1], 1, g[4], flat))
    return g


def feat(b, kind, name, profile=None, **props):
    """Thêm một feature Part Design rồi gán property. side='Symmetric'/'Two sides' chạy được cả 1.0."""
    f = b.newObject("PartDesign::" + kind, name)
    if profile is not None:
        f.Profile = profile
        try:
            profile.Visibility = False
        except AttributeError:
            pass
    side = props.pop("side", None)
    if side == "Symmetric" and "SideType" not in f.PropertiesList:
        f.Midplane = True
    elif side:
        f.SideType = side
    for k, v in props.items():
        setattr(f, k, v)
    b.Tip = f  # lệnh nhân bản không tự thành Tip khi tạo bằng script
    b.Document.recompute()
    return f


def edges(f, test):
    """Tên các cạnh của feature thoả test(edge) – thay cho việc click chọn cạnh."""
    return ["Edge%d" % (i + 1) for i, e in enumerate(f.Shape.Edges) if test(e)]


def faces(f, test):
    return ["Face%d" % (i + 1) for i, e in enumerate(f.Shape.Faces) if test(e)]


def top(f):
    z = f.Shape.BoundBox.ZMax
    return faces(f, lambda a: abs(a.BoundBox.ZMin - z) < 1e-6 and abs(a.BoundBox.ZMax - z) < 1e-6)


def report(doc):
    """Kiểm tra: không feature lỗi, body là 1 solid hợp lệ, sketch đủ ràng buộc. Trả về số lỗi."""
    doc.recompute()
    bad = 0
    for o in doc.Objects:
        if "Invalid" in o.State or "Error" in o.State:
            log("  LOI", o.Name, o.TypeId, o.getStatusString())
            bad += 1
        if o.TypeId == "Sketcher::SketchObject" and o.GeometryCount and "free" not in o.Label:
            dof = o.solve() or o.getDoF() if hasattr(o, "getDoF") else 0
            if dof:
                log("  LOI sketch con", dof, "DoF:", o.Name)
                bad += 1
        if o.TypeId == "PartDesign::Body":
            sh = o.Shape
            ok = sh.isValid() and len(sh.Solids) == 1
            log("  %-22s %10.2f cm3  solids=%d %s" % (o.Name, sh.Volume / 1000, len(sh.Solids), "" if ok else "<-- LOI"))
            bad += not ok
    return bad


def save(doc, rel):
    bad = report(doc)
    if App.GuiUp:
        import FreeCADGui as Gui

        for o in doc.Objects:
            if o.TypeId in ("Sketcher::SketchObject",) or o.TypeId.startswith("App::Origin"):
                o.ViewObject.Visibility = False
        v = Gui.getDocument(doc.Name).ActiveView
        if hasattr(v, "viewIsometric"):  # trang TechDraw không có góc nhìn 3D
            v.viewIsometric()
            v.fitAll()
    path = os.path.join(os.environ.get("SAMPLES_OUT", ROOT), rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    doc.saveAs(path)
    log("%s -> %s, %d loi" % ("OK " if not bad else "HONG", rel, bad))
    return bad
