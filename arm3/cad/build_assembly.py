"""Bản lắp ráp của arm3 bằng Assembly workbench (FreeCAD >= 1.0): kéo chuột là tay chạy.

  freecadcmd build_assembly.py    # cần arm3.FCStd đã có sẵn

Các chi tiết là App::Link tới Body trong arm3.FCStd: sửa bản vẽ gốc thì bản lắp đổi theo.
"""
import json
import os

import FreeCAD as App
import JointObject

HERE = os.path.dirname(os.path.abspath(__file__))
V = App.Vector
with open(os.path.join(HERE, "robot.json"), encoding="utf-8") as fh:
    CFG = json.load(fh)


def log(msg):
    App.Console.PrintMessage(msg + "\n")


def joint_frame(axis):
    """Assembly xoay/trượt quanh trục Z của hệ khớp -> xoay Z trùng trục mong muốn."""
    return App.Rotation(V(0, 0, 1), V(*axis))


def world(part):
    """Placement toàn cục: nhân dồn từ link gốc xuống, y hệt chuỗi TF."""
    p = part.Placement
    while part.getParentGeoFeatureGroup():
        part = part.getParentGeoFeatureGroup()
        p = part.Placement * p
    return p


def build():
    src = App.openDocument(os.path.join(HERE, "arm3.FCStd"))
    doc = App.newDocument("arm3_assembly")
    doc.saveAs(os.path.join(HERE, "arm3_assembly.FCStd"))  # phải có đường dẫn mới link ngoài được
    asm = doc.addObject("Assembly::AssemblyObject", "Assembly")
    asm.Type = "Assembly"
    group = asm.newObject("Assembly::JointGroup", "Joints")

    links = {}
    for name in CFG["links"]:
        part = src.getObject(name)
        body = next(o for o in part.Group if o.TypeId == "PartDesign::Body")
        ln = asm.newObject("App::Link", name)
        ln.LinkedObject = body
        ln.Placement = world(part)  # bắt đầu từ tư thế q = 0
        links[name] = ln
    doc.recompute()

    ground = group.newObject("App::FeaturePython", "GroundedJoint")
    JointObject.GroundedJoint(ground, links[CFG["root"]])

    joints = {}
    for name, c in CFG["joints"].items():
        part = src.getObject(c["child"])
        parent = part.getParentGeoFeatureGroup().Name
        axis = {"joint1": (0, 0, 1), "finger_right": (0, -1, 0)}.get(name, (0, 1, 0))
        kind = "Slider" if c["type"] == "prismatic" else "Revolute"
        j = group.newObject("App::FeaturePython", name)
        JointObject.Joint(j, JointObject.JointTypes.index(kind))
        if App.GuiUp:
            JointObject.ViewProviderJoint(j.ViewObject)
        rot = joint_frame(axis)
        j.Offset1 = App.Placement(part.Placement.Base, rot)  # hệ khớp trên link cha
        j.Offset2 = App.Placement(V(), rot)                  # hệ khớp trên link con (= gốc link)
        # trỏ thẳng vào chi tiết (trỏ vào asm sẽ báo "graph must be a DAG");
        # phần tử rỗng "" = dùng chính gốc toạ độ của chi tiết
        j.Reference1 = [links[parent], ["", ""]]
        j.Reference2 = [links[c["child"]], ["", ""]]
        if kind == "Revolute":
            j.EnableAngleMin = j.EnableAngleMax = True
            j.AngleMin, j.AngleMax = c["lower"], c["upper"]
        else:
            j.EnableLengthMin = j.EnableLengthMax = True
            j.LengthMin, j.LengthMax = c["lower"], c["upper"]
        joints[name] = j
    if App.GuiUp:
        JointObject.ViewProviderGroundedJoint(ground.ViewObject)
    doc.recompute()
    log(f"solve() = {asm.solve()}  (0 = giải được)")
    if App.GuiUp:  # module Simulation chỉ import được khi có giao diện
        add_simulation(asm, joints)
    doc.recompute()
    doc.save()
    return doc, asm, links


def add_simulation(asm, joints):
    """Đối tượng Simulation có sẵn chuyển động hình sin; bấm đúp trong cây để phát."""
    import CommandCreateSimulation as Sim

    group = asm.newObject("Assembly::SimulationGroup", "Simulations")
    sim = group.newObject("App::FeaturePython", "Simulation")
    Sim.Simulation(sim)
    sim.bTimeEnd, sim.cTimeStepOutput = 6.283, 0.05
    motions = []
    # Mỗi bậc tự do cần một Motion; khớp nào bỏ trống sẽ trôi tự do khi phát
    formulas = {"joint1": "0.8*sin(time)", "joint2": "0.6*sin(2*time)", "joint3": "1.0*sin(time)",
                "finger_left": "8*(1-cos(2*time))", "finger_right": "8*(1-cos(2*time))"}
    for name, formula in formulas.items():
        m = asm.newObject("App::FeaturePython", "Motion_" + name)
        kind = "Linear" if joints[name].JointType == "Slider" else "Angular"
        Sim.Motion(m, kind, joints[name], formula)
        motions.append(m)
    sim.Group = motions
    Sim.ViewProviderSimulation(sim.ViewObject)
    for m in motions:
        Sim.ViewProviderMotion(m.ViewObject)
    return sim


doc, asm, links = build()
