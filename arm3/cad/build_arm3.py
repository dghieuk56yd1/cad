"""Dựng tay máy mẫu arm3 trong FreeCAD (>= 1.0) và lưu thành arm3.FCStd.

Chạy không giao diện:  freecadcmd build_arm3.py
Chạy trong FreeCAD  :  Macro > Macros... > chọn file này > Execute

Quy ước xuyên suốt (chương 5):
  * mỗi link  = một App::Part tên <ten>_link, gốc của Part nằm ĐÚNG trên trục khớp
  * cây App::Part lồng nhau = cây link của URDF = cây body của MJCF
  * mọi kích thước nằm trong VarSet "Dim", mọi góc khớp nằm trong VarSet "Q"
"""
import json
import os

import FreeCAD as App
import Materials
import Part
import Sketcher

HERE = os.path.dirname(os.path.abspath(__file__))
V = App.Vector
with open(os.path.join(HERE, "robot.json"), encoding="utf-8") as fh:
    CFG = json.load(fh)  # màu, vật liệu, giới hạn khớp

DIM = {  # tên: (giá trị mm, mô tả)
    "BaseD": (120, "Đường kính đế"),
    "BaseH": (40, "Chiều cao đế = vị trí joint1"),
    "TurretD": (80, "Đường kính mâm xoay"),
    "TurretT": (12, "Chiều dày mâm xoay"),
    "ShoulderH": (50, "Từ mặt đế tới trục joint2"),
    "ClevisW": (48, "Bề rộng ngoài của càng chữ U"),
    "ArmT": (30, "Chiều dày cánh tay trên"),
    "ArmW": (40, "Bề rộng cánh tay trên"),
    "L1": (150, "Khoảng cách joint2 - joint3"),
    "L2": (120, "Khoảng cách joint3 - lòng bàn kẹp"),
    "ForeT": (14, "Chiều dày cẳng tay"),
    "ForeW": (30, "Bề rộng cẳng tay"),
    "PinD": (12, "Đường kính chốt khớp"),
    "PalmW": (64, "Bề ngang bàn kẹp"),
    "PalmT": (12, "Chiều dày bàn kẹp"),
    "FingerH": (45, "Chiều dài ngón"),
    "FingerT": (10, "Chiều dày ngón"),
    "Gap": (1, "Khe hở lắp ghép mỗi bên"),
}
Q = {  # tên khớp: (kiểu property, mô tả)
    "joint1": ("App::PropertyAngle", "Xoay đế quanh Z"),
    "joint2": ("App::PropertyAngle", "Gập vai quanh Y"),
    "joint3": ("App::PropertyAngle", "Gập khuỷu quanh Y"),
    "finger_left": ("App::PropertyDistance", "Độ mở ngón trái"),
}


def log(*args):
    """In ra Report view (GUI) hoặc terminal (freecadcmd), luôn an toàn với tiếng Việt."""
    App.Console.PrintMessage(" ".join(str(a) for a in args) + "\n")


# --------------------------------------------------------------------------- tiện ích
def varset(doc, name, items):
    vs = doc.addObject("App::VarSet", name)
    for key, (ptype, value, tip) in items.items():
        vs.addProperty(ptype, key, name, tip)
        setattr(vs, key, value)
    return vs


def link_part(doc, name, parent=None):
    part = doc.addObject("App::Part", name)
    if parent:
        parent.addObject(part)
    return part


def body_in(doc, part, name):
    body = doc.addObject("PartDesign::Body", name)
    part.addObject(body)
    want = CFG["links"][part.Name]["material"]
    mats = Materials.MaterialManager().Materials.values()
    body.ShapeMaterial = next(m for m in mats if m.Name == want)
    return body


def sketch(body, plane, name, z_expr=None):
    """Sketch gắn vào mặt phẳng gốc của Body (XY_Plane / XZ_Plane / YZ_Plane)."""
    sk = body.newObject("Sketcher::SketchObject", name)
    origin = next(o for o in body.Origin.OriginFeatures if o.Role == plane)
    sk.AttachmentSupport = (origin, [""])
    sk.MapMode = "FlatFace"
    if z_expr:  # dời sketch dọc pháp tuyến bằng biểu thức
        sk.setExpression("AttachmentOffset.Base.z", z_expr)
    return sk


def circle(sk, dia_expr, y_expr=None):
    """Đường tròn tâm nằm trên trục Y của sketch, ràng buộc đủ (0 DoF)."""
    i = sk.addGeometry(Part.Circle(V(0, 1 if y_expr else 0, 0), V(0, 0, 1), 5))
    if y_expr:
        sk.addConstraint(Sketcher.Constraint("PointOnObject", i, 3, -2))
        c = sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, i, 3, 1))
        sk.setExpression(f"Constraints[{c}]", y_expr)
    else:
        sk.addConstraint(Sketcher.Constraint("Coincident", i, 3, -1, 1))
    c = sk.addConstraint(Sketcher.Constraint("Diameter", i, 10))
    sk.setExpression(f"Constraints[{c}]", dia_expr)
    return i


def rect(sk, w_expr, h_expr, y0_expr=None):
    """Hình chữ nhật đối xứng qua trục Y, cạnh đáy ở y0 (mặc định 0)."""
    p = [V(-5, 1, 0), V(5, 1, 0), V(5, 9, 0), V(-5, 9, 0)]
    g = [sk.addGeometry(Part.LineSegment(p[k], p[(k + 1) % 4])) for k in range(4)]
    con = [Sketcher.Constraint("Coincident", g[k], 2, g[(k + 1) % 4], 1) for k in range(4)]
    # Symmetric qua trục Y đã ép cạnh đáy nằm ngang -> thêm Horizontal cho g[0] là thừa
    con += [Sketcher.Constraint("Horizontal", g[2]),
            Sketcher.Constraint("Vertical", g[1]), Sketcher.Constraint("Vertical", g[3]),
            Sketcher.Constraint("Symmetric", g[0], 1, g[0], 2, -2)]
    if not y0_expr:
        con.append(Sketcher.Constraint("PointOnObject", g[0], 1, -1))
    sk.addConstraint(con)
    c = sk.addConstraint(Sketcher.Constraint("DistanceX", g[0], 1, g[0], 2, 10))
    sk.setExpression(f"Constraints[{c}]", w_expr)
    c = sk.addConstraint(Sketcher.Constraint("DistanceY", g[1], 1, g[1], 2, 8))
    sk.setExpression(f"Constraints[{c}]", h_expr)
    if y0_expr:
        c = sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, g[0], 1, 1))
        sk.setExpression(f"Constraints[{c}]", y0_expr)
    return g


def slot(sk, width_expr, length_expr):
    """Rãnh/stadium dọc trục Y: tâm dưới ở gốc, tâm trên cách length."""
    r, L = 5.0, 20.0
    pi = 3.141592653589793
    a0 = sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(0, 0, 0), V(0, 0, 1), r), pi, 2 * pi))
    a1 = sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(0, L, 0), V(0, 0, 1), r), 0, pi))
    l0 = sk.addGeometry(Part.LineSegment(V(r, 0, 0), V(r, L, 0)))
    l1 = sk.addGeometry(Part.LineSegment(V(-r, L, 0), V(-r, 0, 0)))
    sk.addConstraint([
        Sketcher.Constraint("Tangent", a0, 2, l0, 1), Sketcher.Constraint("Tangent", l0, 2, a1, 1),
        Sketcher.Constraint("Tangent", a1, 2, l1, 1), Sketcher.Constraint("Tangent", l1, 2, a0, 1),
        Sketcher.Constraint("Coincident", a0, 3, -1, 1),
        Sketcher.Constraint("PointOnObject", a1, 3, -2),
        Sketcher.Constraint("Equal", a0, a1),
    ])
    c = sk.addConstraint(Sketcher.Constraint("Diameter", a0, 2 * r))
    sk.setExpression(f"Constraints[{c}]", width_expr)
    c = sk.addConstraint(Sketcher.Constraint("DistanceY", a0, 3, a1, 3, L))
    sk.setExpression(f"Constraints[{c}]", length_expr)


def pad(body, sk, len_expr, name, sym=False):
    f = body.newObject("PartDesign::Pad", name)
    f.Profile = sk
    _sym(f, sym)
    f.setExpression("Length", len_expr)
    sk.Visibility = False
    return f


def pocket(body, sk, name, len_expr=None, sym=False):
    f = body.newObject("PartDesign::Pocket", name)
    f.Profile = sk
    _sym(f, sym)
    if len_expr:
        f.setExpression("Length", len_expr)
    else:
        f.Type = "ThroughAll"
    sk.Visibility = False
    return f


def _sym(f, sym):
    if not sym:
        return
    if "SideType" in f.PropertiesList:  # FreeCAD >= 1.1
        f.SideType = "Symmetric"
    else:  # FreeCAD 1.0
        f.Midplane = True


# --------------------------------------------------------------------------- các link
def make_base(doc, part):
    b = body_in(doc, part, "base_body")
    sk = sketch(b, "XY_Plane", "sk_base")
    circle(sk, "Dim.BaseD")
    pad(b, sk, "Dim.BaseH", "pad_base")
    # 4 lỗ bắt vít: vẽ 1 lỗ rồi Polar Pattern
    sk = sketch(b, "XY_Plane", "sk_bolt")
    circle(sk, "6 mm", "Dim.BaseD / 2 - 10 mm")
    hole = pocket(b, sk, "bolt_hole")
    hole.Reversed = True
    pp = b.newObject("PartDesign::PolarPattern", "bolt_pattern")
    pp.Originals = [hole]
    pp.Axis = (sk, ["N_Axis"])
    pp.Angle, pp.Occurrences = 360, 4
    b.Tip = pp
    doc.recompute()
    # vát mép trên: tìm cạnh tròn lớn nhất ở z = BaseH
    top = [f"Edge{i}" for i, e in enumerate(pp.Shape.Edges, 1)
           if isinstance(e.Curve, Part.Circle) and abs(e.Curve.Location.z - doc.Dim.BaseH.Value) < 1e-6
           and abs(e.Curve.Radius - doc.Dim.BaseD.Value / 2) < 1e-6]
    ch = b.newObject("PartDesign::Chamfer", "chamfer_top")
    ch.Base = (pp, top)
    ch.Size = 3
    pp.Visibility = False
    b.Tip = ch


def make_turret(doc, part):
    b = body_in(doc, part, "turret_body")
    sk = sketch(b, "XY_Plane", "sk_disk")
    circle(sk, "Dim.TurretD")
    pad(b, sk, "Dim.TurretT", "pad_disk")
    sk = sketch(b, "XZ_Plane", "sk_cheek")  # hai má đỡ, vẽ như một khối rồi khoét giữa
    slot(sk, "Dim.ArmW", "Dim.ShoulderH")
    pad(b, sk, "Dim.ClevisW", "pad_cheek", sym=True)
    sk = sketch(b, "XY_Plane", "sk_trim")  # cắt phần thò xuống dưới mâm
    circle(sk, "Dim.TurretD * 2")
    pocket(b, sk, "trim_below")
    sk = sketch(b, "XZ_Plane", "sk_gap")  # khoét khe cho cánh tay
    rect(sk, "Dim.TurretD", "Dim.ShoulderH + Dim.ArmW", "Dim.TurretT")
    pocket(b, sk, "gap", "Dim.ArmT + 2 * Dim.Gap", sym=True)
    sk = sketch(b, "XZ_Plane", "sk_pin")
    circle(sk, "Dim.PinD", "Dim.ShoulderH")
    pocket(b, sk, "pin_hole", "Dim.ClevisW * 2", sym=True)


def make_upper_arm(doc, part):
    b = body_in(doc, part, "upper_arm_body")
    sk = sketch(b, "XZ_Plane", "sk_arm")
    slot(sk, "Dim.ArmW - 4 mm", "Dim.L1")
    pad(b, sk, "Dim.ArmT", "pad_arm", sym=True)
    sk = sketch(b, "XZ_Plane", "sk_fork")  # chẻ đầu trên thành càng để ôm cẳng tay
    rect(sk, "Dim.ArmW * 2", "Dim.ForeW * 2", "Dim.L1 - Dim.ForeW")
    pocket(b, sk, "fork", "Dim.ForeT + 2 * Dim.Gap", sym=True)
    sk = sketch(b, "XZ_Plane", "sk_elbow_hole")
    circle(sk, "Dim.PinD", "Dim.L1")
    pocket(b, sk, "elbow_hole", "Dim.ClevisW * 2", sym=True)
    sk = sketch(b, "XZ_Plane", "sk_shoulder_pin")
    circle(sk, "Dim.PinD - 0.4 mm")
    pad(b, sk, "Dim.ClevisW", "shoulder_pin", sym=True)


def make_forearm(doc, part):
    b = body_in(doc, part, "forearm_body")
    sk = sketch(b, "XZ_Plane", "sk_fore")
    slot(sk, "Dim.ForeW", "Dim.L2 - Dim.ForeW / 2")
    pad(b, sk, "Dim.ForeT", "pad_fore", sym=True)
    sk = sketch(b, "YZ_Plane", "sk_palm")
    rect(sk, "Dim.PalmW", "Dim.PalmT", "Dim.L2 - Dim.PalmT")
    pad(b, sk, "Dim.ForeW", "pad_palm", sym=True)
    sk = sketch(b, "XZ_Plane", "sk_elbow_pin")
    circle(sk, "Dim.PinD - 0.4 mm")
    pad(b, sk, "Dim.ArmT", "elbow_pin", sym=True)


def make_finger(doc, part, side):
    """side = +1 ngón trái (thân nằm về +Y), -1 ngón phải (về -Y). Mặt kẹp ở y = 0."""
    name = "left_finger" if side > 0 else "right_finger"
    b = body_in(doc, part, name + "_body")
    sk = sketch(b, "XZ_Plane", "sk_" + name)
    rect(sk, "Dim.ForeW - 10 mm", "Dim.FingerH")
    f = pad(b, sk, "Dim.FingerT", "pad_" + name)
    f.Reversed = side > 0  # pháp tuyến của XZ_Plane là -Y


def drive(part, base, axis=None, angle=None):
    """Gắn Placement của link vào Dim (gốc khớp) và Q (biến khớp) bằng expression."""
    if axis:
        part.Placement = App.Placement(V(), App.Rotation(V(*axis), 0))
        for k, a in zip("xyz", axis):
            part.setExpression(f"Placement.Rotation.Axis.{k}", str(a))
        part.setExpression("Placement.Rotation.Angle", angle)
    for k, expr in zip("xyz", base):
        if expr:
            part.setExpression(f"Placement.Base.{k}", expr)


def build():
    doc = App.newDocument("arm3")
    varset(doc, "Dim", {k: ("App::PropertyLength", v, t) for k, (v, t) in DIM.items()})
    varset(doc, "Q", {k: (p, 0, t) for k, (p, t) in Q.items()})

    base = link_part(doc, "base_link")
    turret = link_part(doc, "turret_link", base)
    upper = link_part(doc, "upper_arm_link", turret)
    fore = link_part(doc, "forearm_link", upper)
    left = link_part(doc, "left_finger_link", fore)
    right = link_part(doc, "right_finger_link", fore)

    make_base(doc, base)
    make_turret(doc, turret)
    make_upper_arm(doc, upper)
    make_forearm(doc, fore)
    make_finger(doc, left, +1)
    make_finger(doc, right, -1)

    drive(turret, (None, None, "Dim.BaseH"), (0, 0, 1), "Q.joint1")
    drive(upper, (None, None, "Dim.ShoulderH"), (0, 1, 0), "Q.joint2")
    drive(fore, (None, None, "Dim.L1"), (0, 1, 0), "Q.joint3")
    drive(left, (None, "Dim.Gap + Q.finger_left", "Dim.L2"))
    drive(right, (None, "-Dim.Gap - Q.finger_left", "Dim.L2"))
    doc.recompute()

    if App.GuiUp:
        import FreeCADGui as Gui
        for link, info in CFG["links"].items():
            for body in doc.getObject(link).Group:
                if body.TypeId == "PartDesign::Body":
                    body.ViewObject.ShapeColor = tuple(info["color"])
        view = Gui.activeDocument().activeView()
        view.viewIsometric()
        view.fitAll()
    return doc


def check(doc):
    """Báo lỗi sớm: feature hỏng, sketch chưa ràng buộc đủ, body không phải một khối."""
    bad = [o.Label for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    loose = []
    for o in doc.Objects:
        if o.isDerivedFrom("Sketcher::SketchObject") and o.solve() == 0 and not o.FullyConstrained:
            loose.append(o.Label)
    for o in doc.Objects:
        if o.TypeId == "PartDesign::Body":
            ok = o.Shape.isValid() and len(o.Shape.Solids) == 1
            log(f"  {o.Label:20s} V={o.Shape.Volume / 1000:8.2f} cm3  solids={len(o.Shape.Solids)}  {'OK' if ok else 'LỖI'}")
            if not ok:
                bad.append(o.Label)
    log("  feature lỗi:", bad or "không", "| sketch chưa đủ ràng buộc:", loose or "không")
    return not bad and not loose


_doc = build()
_ok = check(_doc)
_doc.saveAs(os.path.join(HERE, "arm3.FCStd"))
log("Đã lưu", _doc.FileName, "=> OK" if _ok else "=> CÓ LỖI, xem ở trên")
