"""Dựng 2 robot mẫu của chương 14 bằng đúng các bước làm tay: vẽ Body -> chèn vào Assembly -> đặt khớp trên cạnh.

  freecadcmd build_samples.py      (chạy trong giao diện thì file lưu cả màu)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "samples", "src"))
os.environ.setdefault("SAMPLES_OUT", HERE)
from lib import *  # noqa: E402,F403
import JointObject  # noqa: E402
import Materials  # noqa: E402

GREY, ORANGE, WHITE = (.35, .37, .42), (.95, .55, .15), (.85, .85, .88)


class Robot:
    def __init__(self, name):
        self.doc, self.color = App.newDocument(name), {}

    def body(self, name, material="PLA-Generic", color=None):
        b = body(self.doc, name)
        b.ShapeMaterial = next(m for m in Materials.MaterialManager().Materials.values() if m.Name == material)
        if color:  # nhôm: giữ màu có sẵn của vật liệu
            self.color[b] = color
        return b

    def assemble(self):
        self.doc.recompute()
        for b, c in self.color.items() if App.GuiUp else ():
            b.ViewObject.ShapeColor = c
        self.asm = self.doc.addObject("Assembly::AssemblyObject", "Assembly")
        self.asm.Type = "Assembly"
        self.joints = self.asm.newObject("Assembly::JointGroup", "Joints")

    def insert(self, b, label, pos=(0, 0, 0)):
        """Insert Component: một App::Link trong Assembly, body gốc ẩn đi."""
        o = self.asm.newObject("App::Link", b.Name + "_link")
        o.LinkedObject, o.Label, o.Placement.Base = b, label, V(*pos)
        b.Visibility = False
        return o

    def ground(self, o):
        g = self.joints.newObject("App::FeaturePython", "GroundedJoint")
        JointObject.GroundedJoint(g, o)
        if App.GuiUp:
            JointObject.ViewProviderGroundedJoint(g.ViewObject)

    def joint(self, kind, label, a, ea, b, eb, lim=None, offset=0):
        """ea, eb: hàm chọn cạnh, như click chuột lên cạnh đó."""
        j = self.joints.newObject("App::FeaturePython", "Joint")
        JointObject.Joint(j, JointObject.JointTypes.index(kind))
        if App.GuiUp:
            JointObject.ViewProviderJoint(j.ViewObject)
        j.Label = label
        self.doc.recompute()
        ref = []
        for o, pick in ((a, ea), (b, eb)):
            e = pick(o.LinkedObject)[0]
            ref.append([o, [e, e]])
        j.Proxy.setJointConnectors(j, ref)
        if offset:
            j.Offset2 = App.Placement(V(0, 0, offset), App.Rotation())
        if lim:
            k = "Angle" if kind == "Revolute" else "Length"
            for e, v in zip(("Min", "Max"), lim):
                setattr(j, "Enable" + k + e, True)
                setattr(j, k + e, v)
        self.doc.recompute()
        self.asm.solve()
        return j


def ring(rad, **at):
    """Cạnh tròn bán kính rad có tâm ở toạ độ cho trước."""
    return lambda b: edges(b, lambda e: not e.Degenerated and isinstance(e.Curve, Part.Circle) and abs(e.Curve.Radius - rad) < 1e-6
                           and all(abs(getattr(e.Curve.Location, k) - v) < 1e-6 for k, v in at.items()))


bad = 0
# ================================================================== 1. xe 2 bánh: bánh quay không giới hạn, thân tự do
m = Robot("xe_2_banh")
b = m.body("khung", color=GREY)
s = sketch(b, "khung_sk", z=-15); rect(s, 150, 80, -35, 0); feat(b, "Pad", "khung_pad", s, Length=30)
s = sketch(b, "truc_sk", "XZ"); circle(s, 0, 0, 8); feat(b, "Pocket", "lo_truc", s, Length=100, side="Symmetric")
s = sketch(b, "khoang_sk", z=15); rect(s, 90, 60, -55, 0); feat(b, "Pocket", "khoang_pin", s, Length=24)
s = sketch(b, "vit_sk", z=-15); circle(s, -90, 0, 5); feat(b, "Pocket", "lo_vit", s, Length=60, side="Symmetric")
b = m.body("banh", color=ORANGE)
s = sketch(b, "banh_sk", "XZ"); circle(s, 0, 0, 70); p = feat(b, "Pad", "banh_pad", s, Length=16, side="Symmetric")
s = sketch(b, "lo_sk", "XZ"); circle(s, 0, 0, 8); p = feat(b, "Pocket", "lo", s, Length=40, side="Symmetric")
s = sketch(b, "lo_nho_sk", "XZ"); circle(s, 0, 22, 12); p = feat(b, "Pocket", "lo_nho", s, Length=40, side="Symmetric")
feat(b, "PolarPattern", "5_lo", Originals=[p], Axis=(origin(b, "Y_Axis"), [""]), Angle=360, Occurrences=5)
b = m.body("bi", color=WHITE)
s = sketch(b, "bi_sk", "XZ")  # nửa tiết diện: chân trụ R8 nối với bi R10, tâm bi ở z = -10
a = s.addGeometry(Part.ArcOfCircle(Part.Circle(V(0, -10, 0), V(0, 0, 1), 10), -math.pi / 2, math.asin(.6)))
l = [s.addGeometry(Part.LineSegment(V(*p, 0), V(*q, 0))) for p, q in (((8, -4), (8, 0)), ((8, 0), (0, 0)), ((0, 0), (0, -20)))]
s.addConstraint([C("Coincident", a, 2, l[0], 1), C("Coincident", l[0], 2, l[1], 1), C("Coincident", l[1], 2, l[2], 1), C("Coincident", l[2], 2, a, 1),
                 C("Coincident", l[1], 2, -1, 1), C("Horizontal", l[1]), C("Vertical", l[0]), C("PointOnObject", a, 3, -2), C("PointOnObject", a, 1, -2),
                 C("DistanceX", l[1], 2, l[1], 1, 8), C("Radius", a, 10), C("DistanceY", a, 3, -1, 1, 10)])
feat(b, "Revolution", "bi_xoay", s, ReferenceAxis=(s, ["V_Axis"]), Angle=360)
m.assemble()
k, t, p, c = m.insert(m.doc.khung, "Khung"), m.insert(m.doc.banh, "Bánh trái", (0, 60, 0)), m.insert(m.doc.banh, "Bánh phải", (0, -60, 0)), m.insert(m.doc.bi, "Bi đỡ", (-90, 0, -15))
m.ground(k)
m.joint("Revolute", "Khớp trái", k, ring(4, y=40), t, ring(4, y=-8), offset=2)
m.joint("Revolute", "Khớp phải", k, ring(4, y=-40), p, ring(4, y=8), offset=-2)
m.joint("Fixed", "Gắn bi", k, ring(2.5, z=-15), c, ring(8, z=0))
bad += save(m.doc, "xe_2_banh/xe_2_banh.FCStd")

# ================================================================== 2. cần trục: đế cố định, 2 khớp xoay + 1 khớp trượt
m = Robot("can_truc")
b = m.body("de", "Aluminum-6061-T6")
s = sketch(b, "de_sk"); circle(s, 0, 0, 100); feat(b, "Pad", "de_pad", s, Length=20)
s = sketch(b, "tru_sk", z=20); circle(s, 0, 0, 30); feat(b, "Pad", "tru_pad", s, Length=100)
b = m.body("can", color=ORANGE)
s = sketch(b, "o_sk"); circle(s, 0, 0, 40); feat(b, "Pad", "o_pad", s, Length=30)
s = sketch(b, "can_sk", z=5); rect(s, 150, 20, 75, 0); feat(b, "Pad", "can_pad", s, Length=20)
s = sketch(b, "dau_sk", z=5); circle(s, 150, 0, 30); feat(b, "Pad", "dau_pad", s, Length=20)
s = sketch(b, "lo_sk", z=5); circle(s, 150, 0, 16); feat(b, "Pocket", "lo", s, Length=60, side="Symmetric")
b = m.body("truc", "Aluminum-6061-T6")
s = sketch(b, "truc_sk"); circle(s, 0, 0, 15.6); feat(b, "Pad", "truc_pad", s, Length=120)
s = sketch(b, "chan_sk"); circle(s, 0, 0, 24); feat(b, "Pad", "chan_pad", s, Length=6)
m.assemble()
de, ca, tr = m.insert(m.doc.de, "Đế"), m.insert(m.doc.can, "Cần", (0, 0, 130)), m.insert(m.doc.truc, "Trục Z", (150, 0, 119))
m.ground(de)
m.joint("Revolute", "Xoay", de, ring(15, z=120), ca, ring(20, z=0), (-120, 120))
m.joint("Slider", "Nâng", ca, ring(8, z=5), tr, ring(7.8, z=6), (-70, 0))
bad += save(m.doc, "can_truc/can_truc.FCStd")
log("KET QUA build_samples:", "OK" if not bad else "%d LOI" % bad)
