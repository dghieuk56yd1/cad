"""Đủ 13 loại khớp Assembly -> samples/lap-rap/*.FCStd. Chạy trong giao diện FreeCAD (Simulation cần GUI)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403
import JointObject  # noqa: E402

R = App.Rotation
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
bad = 0


class Mech:
    def __init__(self, name):
        self.doc = App.newDocument(name)
        self.asm = self.doc.addObject("Assembly::AssemblyObject", "Assembly")
        self.asm.Type = "Assembly"
        self.group = self.asm.newObject("Assembly::JointGroup", "Joints")
        self.motions = []

    def part(self, name, shape, pos=V(), color=(.3, .55, .8), rot=R()):
        o = self.asm.newObject("Part::Feature", name)
        o.Shape, o.Placement = shape, App.Placement(pos, rot)
        if App.GuiUp: o.ViewObject.ShapeColor = color
        return o

    def ground(self, o):
        g = self.group.newObject("App::FeaturePython", "GroundedJoint")
        JointObject.GroundedJoint(g, o)
        if App.GuiUp: JointObject.ViewProviderGroundedJoint(g.ViewObject)

    def joint(self, kind, name, a, b, pa=V(), pb=V(), axis=Z, axis_b=None, **p):
        """pa/pb: điểm khớp trong toạ độ của chi tiết a/b; axis: trục khớp."""
        j = self.group.newObject("App::FeaturePython", name)
        JointObject.Joint(j, JointObject.JointTypes.index(kind))
        if App.GuiUp: JointObject.ViewProviderJoint(j.ViewObject)
        j.Offset1, j.Offset2 = App.Placement(pa, R(Z, axis)), App.Placement(pb, R(Z, axis_b or axis))
        j.Reference1, j.Reference2 = [a, ["", ""]], [b, ["", ""]]
        for k, v in p.items(): setattr(j, k, v)
        return j

    def run(self, formulas, t_end=2 * math.pi, dt=.1):
        """Tạo Simulation rồi trả về hàm chạy tới từng khung hình."""
        if not App.GuiUp: return None
        import CommandCreateSimulation as Sim

        sim = self.asm.newObject("Assembly::SimulationGroup", "Simulations").newObject("App::FeaturePython", "Simulation")
        Sim.Simulation(sim); sim.bTimeEnd, sim.cTimeStepOutput = t_end, dt
        for j, kind, f in formulas:
            m = self.asm.newObject("App::FeaturePython", "Motion_" + j.Name); Sim.Motion(m, kind, j, f); Sim.ViewProviderMotion(m.ViewObject); self.motions.append(m)
        sim.Group = self.motions; Sim.ViewProviderSimulation(sim.ViewObject)
        return sim

    def end(self, rel, check=None, sim=None, out=None):
        """check(): sai số so với công thức; out: chi tiết bị dẫn, phải thật sự chuyển động."""
        global bad
        self.doc.recompute(); r = self.asm.solve(); err, n, moved = 0., 0, 0.
        if sim:
            self.asm.generateSimulation(sim)  # gọi sau solve(): solve() xoá các khung hình đã tính
            n = self.asm.numberOfFrames(); self.asm.updateForFrame(0); p0 = out.Placement
            for i in range(0, n, 3):
                self.asm.updateForFrame(i); err = max(err, abs(check())); d = p0.inverse() * out.Placement
                moved = max(moved, d.Base.Length, math.degrees(d.Rotation.Angle))
            self.asm.updateForFrame(0)
        ok = r == 0 and err < 1e-3 and (moved > 5 or not sim); bad += not ok
        log("  %-22s solve=%s khung hinh=%d di chuyen=%.1f sai so=%.1e %s" % (rel, r, n, moved, err, "OK" if ok else "<-- LOI")); bad += save(self.doc, "lap-rap/%s.FCStd" % rel)


def bar(l, w=8, t=4, d=4):
    s = Part.makeBox(l, w, t, V(0, -w / 2, 0)).fuse([Part.makeCylinder(w / 2, t), Part.makeCylinder(w / 2, t, V(l, 0, 0))])
    return s.cut(Part.makeCompound([Part.makeCylinder(d / 2, t), Part.makeCylinder(d / 2, t, V(l, 0, 0))])).removeSplitter()


def disc(r, t=6, hole=4): return Part.makeCylinder(r, t).cut(Part.makeCylinder(hole / 2, t)).cut(Part.makeCylinder(1.5, t, V(r - 4, 0, 0)))
def ang(o): return o.Placement.Rotation.multVec(X)


# 1. Tay quay - con trượt: Revolute x3 + Slider
m = Mech("tay_quay_con_truot"); r, l = 20., 60.
de = m.part("de", Part.makeBox(130, 30, 4, V(-30, -15, -4)), color=(.6, .6, .6)); tq = m.part("tay_quay", bar(r)); tt = m.part("thanh_truyen", bar(l), V(r, 0, 4), (.9, .6, .2)); pt = m.part("con_truot", Part.makeBox(20, 20, 12, V(-10, -10, 0)).cut(Part.makeCylinder(2, 12)), V(r + l, 0, 0), (.4, .7, .4))
m.ground(de); j = m.joint("Revolute", "khop_goc", de, tq); m.joint("Revolute", "khop_giua", tq, tt, V(r, 0, 4)); m.joint("Revolute", "khop_chot", tt, pt, V(l, 0, 0), V(0, 0, 4)); m.joint("Slider", "ray_truot", de, pt, axis=X)


def f():
    a = ang(tq); c, s = a.x, a.y
    return pt.Placement.Base.x - (r * c + math.sqrt(l * l - r * r * s * s))


m.end("01-tay-quay-con-truot", f, m.run([(j, "Angular", "time")]), pt)

# 2. Bốn khâu
m = Mech("bon_khau"); L = (70., 25., 60., 45.)
de = m.part("gia", bar(L[0]), color=(.6, .6, .6)); x = (L[0] ** 2 + L[1] ** 2 - 2 * L[0] * L[1]) ** .5
a = V(L[1], 0, 0); dx = L[0] - L[1]; u = (dx * dx + L[2] ** 2 - L[3] ** 2) / (2 * dx); h = math.sqrt(L[2] ** 2 - u * u); q = V(L[1] + u, h, 0)
k1 = m.part("tay_quay", bar(L[1]), V(0, 0, 4)); k2 = m.part("thanh_noi", bar(L[2]), a + V(0, 0, 8), (.9, .6, .2), R(X, q - a)); k3 = m.part("can_lac", bar(L[3]), V(L[0], 0, 4), (.4, .7, .4), R(X, q - V(L[0], 0, 0)))
m.ground(de); j = m.joint("Revolute", "A", de, k1, V(0, 0, 4)); m.joint("Revolute", "B", k1, k2, V(L[1], 0, 4)); m.joint("Revolute", "C", k2, k3, V(L[2], 0, -4), V(L[3], 0, 0)); m.joint("Revolute", "D", de, k3, V(L[0], 0, 4))
m.end("02-bon-khau", lambda: (k1.Placement.multVec(V(L[1], 0, 0)) - k3.Placement.multVec(V(L[3], 0, 0))).Length - L[2], m.run([(j, "Angular", "time")]), k3)

# 3. Bánh răng, đai: tỉ số truyền
for kind, rel, dist, sign in (("Gears", "03-banh-rang", 45., -1), ("Belt", "04-day-dai", 80., 1)):
    m = Mech(kind.lower()); de = m.part("de", Part.makeBox(150, 70, 4, V(-35, -35, -4)), color=(.6, .6, .6)); g1 = m.part("banh_dan", disc(15)); g2 = m.part("banh_bi_dan", disc(30), V(dist, 0, 0), (.9, .6, .2))
    m.ground(de); j1 = m.joint("Revolute", "truc_1", de, g1); j2 = m.joint("Revolute", "truc_2", de, g2, V(dist, 0, 0)); m.joint(kind, "truyen_dong", g1, g2, Distance=15., Distance2=30.)
    m.end(rel, lambda: math.sin(.5 * math.atan2(ang(g1).y, ang(g1).x) - sign * math.atan2(ang(g2).y, ang(g2).x)), m.run([(j1, "Angular", "time")], 3.0), g2)

# 5. Bánh răng - thanh răng
m = Mech("thanh_rang"); de = m.part("de", Part.makeBox(160, 60, 4, V(-80, -30, -4)), color=(.6, .6, .6)); g1 = m.part("banh_rang", disc(15)); tr = m.part("thanh_rang", Part.makeBox(100, 8, 6, V(-50, -4, 0)), V(0, -19, 0), (.9, .6, .2))
m.ground(de); j1 = m.joint("Revolute", "truc", de, g1); m.joint("Slider", "ray", de, tr, V(0, -19, 0), axis=X); m.joint("RackPinion", "an_khop", tr, g1, axis=X, axis_b=Z, Distance=15.)
m.end("05-thanh-rang", lambda: abs(tr.Placement.Base.x) - 15 * abs(math.atan2(ang(g1).y, ang(g1).x)), m.run([(j1, "Angular", "time")], 2.0), tr)

# 6. Vít me: Revolute (trục) + Slider (đai ốc) + Screw
m = Mech("vit_me"); de = m.part("de", Part.makeBox(20, 40, 4, V(-10, -20, -4)), color=(.6, .6, .6)); vm = m.part("truc_vit", Part.makeCylinder(4, 80)); dc = m.part("dai_oc", Part.makeBox(24, 24, 10, V(-12, -12, 0)).cut(Part.makeCylinder(4, 10)), V(0, 0, 30), (.9, .6, .2))
m.ground(de); j1 = m.joint("Revolute", "o_bi", de, vm); m.joint("Slider", "dan_huong", de, dc); m.joint("Screw", "ren", vm, dc, Distance=5.)
turn = [0., 0.]  # cộng dồn góc để vượt qua 360 độ


def f():
    a = math.atan2(ang(vm).y, ang(vm).x); turn[0] += (a - turn[1] + math.pi) % (2 * math.pi) - math.pi; turn[1] = a
    return abs(dc.Placement.Base.z - 30) - 5 * abs(turn[0]) / (2 * math.pi)


m.end("06-vit-me", f, m.run([(j1, "Angular", "time")], 12.566), dc)

# 7. Các khớp còn lại, mỗi khớp một cặp chi tiết trên cùng tấm đế
m = Mech("cac_khop"); de = m.part("de", Part.makeBox(330, 60, 4, V(-20, -30, -4)), color=(.6, .6, .6)); m.ground(de); blk = Part.makeBox(16, 16, 8, V(-8, -8, 0))
J = {}
for i, (k, p) in enumerate((("Fixed", {}), ("Cylindrical", {}), ("Ball", {}), ("Distance", dict(Distance=12.)), ("Parallel", {}), ("Perpendicular", dict(axis_b=X)), ("Angle", dict(Angle=30.)))):
    o = m.part("mau_" + k, blk if k != "Ball" else Part.makeSphere(8), V(45 * i, 0, 12 if k == "Distance" else 0), (.9, .6, .2) if i % 2 else (.3, .55, .8))
    try: J[k] = m.joint(k, k, de, o, V(45 * i, 0, 0), **p)
    except Exception as e: log("  ", k, e)
m.end("07-cac-khop-con-lai"); log("  Angle:", "goc giua hai truc Z = %.2f" % math.degrees(m.doc.getObject("mau_Angle").Placement.Rotation.multVec(Z).getAngle(Z)), "| Distance z =", round(m.doc.getObject("mau_Distance").Placement.Base.z, 3))
log("KET QUA assembly:", "OK" if not bad else "%d LOI" % bad)
