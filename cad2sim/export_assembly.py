"""Assembly bất kỳ trong FreeCAD -> package URDF/Xacro + mesh (mét) + robot.json.

Trong FreeCAD : mở file lắp ráp, Macro > Macros... > export_assembly.py > Execute
Không giao diện: freecadcmd robot.FCStd export_assembly.py

Quy ước:
  * mỗi chi tiết trong Assembly = một link, mỗi khớp = một joint
  * chi tiết được Toggle Grounded = link gốc, hệ trục của nó là hệ trục của Assembly (X trước, Z lên)
  * tư thế đang thấy trên màn hình = tư thế 0 của mọi khớp
  * thứ CAD không biết (lực, ma sát, vật liệu chưa gán...) nằm trong robot.json: script tạo lần đầu,
    những lần xuất sau giữ nguyên số bạn đã sửa
"""
import json
import math
import os
import re
import unicodedata

import FreeCAD as App
import MeshPart
import Part

import UtilsAssembly as UA

V, X, Z = App.Vector, App.Vector(1, 0, 0), App.Vector(0, 0, 1)
MM = 1e-3
VISUAL = dict(LinearDeflection=0.05, AngularDeflection=0.25)  # mm, rad
COLLISION = dict(LinearDeflection=0.5, AngularDeflection=0.6)
KINDS = {"Revolute": "revolute", "Slider": "prismatic", "Fixed": "fixed"}
PALETTE = [(.35, .37, .42), (.95, .55, .15), (.2, .5, .8), (.85, .85, .88), (.15, .7, .45), (.75, .3, .35)]


class Stop(Exception):
    """Lỗi do cách dựng model: thông báo nói rõ phải sửa gì trong FreeCAD."""


LINES = []


def log(*a):
    LINES.append(" ".join(str(x) for x in a))
    App.Console.PrintMessage(LINES[-1] + "\n")


def r(x, n=9):
    return round(float(x), n) + 0.0


def slug(label):
    """'Bánh trái' -> 'banh_trai': tên hợp lệ cho URDF, ROS và MuJoCo."""
    s = unicodedata.normalize("NFD", label.replace("đ", "d").replace("Đ", "D"))
    s = re.sub(r"[^0-9a-zA-Z]+", "_", s.encode("ascii", "ignore").decode()).strip("_").lower()
    return "x" + s if not s or s[0].isdigit() else s


def unique_names(objs):
    out, used = {}, set()
    for o in objs:
        n = base = slug(o.Label)
        i = 2
        while n in used:
            n, i = "%s_%d" % (base, i), i + 1
        used.add(n)
        out[o.Name] = n
    return out


# ------------------------------------------------------------------ đọc Assembly
def find_assembly(doc):
    if doc is None:
        raise Stop("Chưa mở file nào. Mở file lắp ráp trước, hoặc: freecadcmd robot.FCStd export_assembly.py")
    asm = [o for o in doc.Objects if o.TypeId == "Assembly::AssemblyObject" and not o.getParentGeoFeatureGroup()]
    if len(asm) != 1:
        raise Stop("Cần đúng 1 Assembly ở mức ngoài cùng, đang có %d" % len(asm))
    return asm[0]


def read_joints(asm):
    """Trả về (chi tiết đế, danh sách khớp đang bật)."""
    ground, joints = [], []
    for o in [m for g in asm.Group if g.TypeId == "Assembly::JointGroup" for m in g.Group]:
        if getattr(o, "Suppressed", False):
            continue
        if hasattr(o, "ObjectToGround"):
            ground.append(o.ObjectToGround)
        elif hasattr(o, "ObjectsToRigidGroup"):  # Rigid Group, từ 26.3
            m = o.ObjectsToRigidGroup
            joints += [dict(kind="Fixed", name=o.Label + str(i), a=m[0], b=b, obj=None) for i, b in enumerate(m[1:])]
        elif hasattr(o, "JointType"):
            if not (o.Reference1 and o.Reference2):
                raise Stop("Khớp '%s' chưa chọn đủ 2 chi tiết" % o.Label)
            joints.append(dict(kind=o.JointType, name=o.Label, a=o.Reference1[0], b=o.Reference2[0], obj=o))
    if len(ground) != 1:
        raise Stop("Cần ghim đúng 1 chi tiết bằng Toggle Grounded, đang có %d" % len(ground))
    return ground[0], joints


def frames(asm, j):
    """Hai hệ trục của khớp, tính trong hệ trục Assembly."""
    inv = asm.getGlobalPlacement().inverse()
    if j["obj"] is None:
        return j["a"].Placement, j["b"].Placement
    o = j["obj"]
    return (inv * UA.getJcsGlobalPlc(o.Placement1, o.Reference1), inv * UA.getJcsGlobalPlc(o.Placement2, o.Reference2))


def position(j, f1, f2):
    """Vị trí hiện tại của khớp (độ hoặc mm), kèm kiểm tra khớp đã được giải khít."""
    d = f1.inverse() * f2
    tilt = d.Rotation.multVec(Z).getAngle(Z)
    side = math.hypot(d.Base.x, d.Base.y)
    if min(tilt, math.pi - tilt) > 1e-3 or side > 1e-2 or (j["kind"] == "Revolute" and abs(d.Base.z) > 1e-2):
        raise Stop("Khớp '%s' chưa khít (lệch %.2f mm, %.1f độ): bấm Solve Assembly rồi xuất lại"
                   % (j["name"], d.Base.Length, math.degrees(min(tilt, math.pi - tilt))))
    x = d.Rotation.multVec(X)
    return math.degrees(math.atan2(x.y, x.x)) if j["kind"] == "Revolute" else d.Base.z


def limits(j, q0):
    """Giới hạn của Assembly tính từ gốc khớp; đổi sang tính từ tư thế đang thấy."""
    o, kind = j["obj"], "Angle" if j["kind"] == "Revolute" else "Length"
    lo = getattr(o, kind + "Min").Value - q0 if getattr(o, "Enable" + kind + "Min") else None
    hi = getattr(o, kind + "Max").Value - q0 if getattr(o, "Enable" + kind + "Max") else None
    if kind == "Length" and (lo is None or hi is None):
        raise Stop("Khớp trượt '%s' phải có giới hạn: bấm đúp khớp, tick Limits, nhập min và max" % j["name"])
    if (lo is None) != (hi is None):
        raise Stop("Khớp '%s' mới có 1 đầu giới hạn: nhập cả min và max, hoặc bỏ cả hai" % j["name"])
    k = math.pi / 180 if kind == "Angle" else MM
    return (None, None) if lo is None else (r(lo * k, 6), r(hi * k, 6))


def build_tree(asm, ground, joints, link, user):
    """Đi từ đế ra ngoài: mỗi link nhận đúng 1 khớp cha. Khớp còn thừa là vòng kín."""
    origin = {ground.Name: V()}
    tree, loops, coupling, todo = [], [], [], list(joints)
    names = unique_names([j["obj"] for j in joints if j["obj"]])
    # Fixed và Slider vào cây trước, để khớp đóng vòng kín là Revolute (MuJoCo nối lại bằng 1 điểm)
    order = sorted(joints, key=lambda j: ("Fixed", "Slider", "Revolute").index(j["kind"]) if j["kind"] in KINDS else 9)
    while True:
        j = next((j for j in order if j in todo and j["kind"] in KINDS and (j["a"].Name in origin or j["b"].Name in origin)), None)
        if j is None:
            break
        todo.remove(j)
        ia, ib = j["a"].Name in origin, j["b"].Name in origin
        f1, f2 = frames(asm, j)
        if ia and ib:
            if j["kind"] != "Revolute":
                raise Stop("Khớp '%s' đóng vòng kín nhưng là %s: đổi cách lắp để khớp cuối của vòng là Revolute" % (j["name"], j["kind"]))
            loops.append({"a": link[j["a"].Name], "b": link[j["b"].Name], "pos": [r(v * MM) for v in f1.Base - origin[j["a"].Name]]})
            continue
        parent, child = (j["a"], j["b"]) if ia else (j["b"], j["a"])
        at = (f2 if ia else f1).Base  # gốc link con đặt trên trục khớp
        d = {"name": names[j["obj"].Name] if j["obj"] else slug(j["name"]), "type": KINDS[j["kind"]],
             "parent": link[parent.Name], "child": link[child.Name],
             "xyz": [r(v * MM) for v in at - origin[parent.Name]], "_i": joints.index(j)}
        if d["type"] != "fixed":
            axis = f1.Rotation.multVec(Z) * (1 if ia else -1)  # khớp đo chi tiết 2 so với chi tiết 1
            d["axis"] = [r(v, 6) for v in axis]
            d["lower"], d["upper"] = limits(j, position(j, f1, f2))
            d["type"] = "continuous" if d["lower"] is None else d["type"]
            if user.get(d["name"], {}).get("reverse"):  # đổi chiều dương của khớp
                d["axis"] = [-v + 0.0 for v in d["axis"]]
                if d["lower"] is not None:
                    d["lower"], d["upper"] = -d["upper"] + 0.0, -d["lower"] + 0.0
        origin[child.Name] = V(at)
        tree.append(d)
    tree.sort(key=lambda d: d.pop("_i"))
    for j in todo:
        if j["kind"] in ("Gears", "Belt"):
            coupling.append(j)
        elif j["kind"] in ("Cylindrical", "Ball"):
            raise Stop("Khớp '%s' (%s): URDF chỉ có khớp 1 bậc. Tách thành nhiều khớp Revolute/Slider qua chi tiết trung gian" % (j["name"], j["kind"]))
        elif j["kind"] not in KINDS:
            log("  BỎ QUA khớp '%s' (%s): URDF không có loại này" % (j["name"], j["kind"]))
    return tree, loops, coupling, origin


def mimics(tree, coupling, link):
    """Gears/Belt -> <mimic>: bánh bị dẫn quay theo tỉ số bán kính."""
    by_child = {d["child"]: d for d in tree}
    for j in coupling:
        a, b = by_child.get(link[j["a"].Name]), by_child.get(link[j["b"].Name])
        if not a or not b or "axis" not in a or "axis" not in b or a["parent"] != b["parent"]:
            log("  BỎ QUA '%s': hai bánh phải có khớp Revolute riêng trên cùng một chi tiết" % j["name"])
            continue
        same = 1 if V(*a["axis"]).dot(V(*b["axis"])) > 0 else -1
        k = j["obj"].Distance.Value / j["obj"].Distance2.Value * same * (-1 if j["kind"] == "Gears" else 1)
        b["mimic"] = {"joint": a["name"], "multiplier": r(k, 6), "offset": 0.0}


# ------------------------------------------------------------------ khối lượng, hình va chạm
def material_density(obj):
    """Khối lượng riêng đã gán bằng View > Material; None nếu còn để Default."""
    seen = [obj, obj.getLinkedObject(True)]
    for o in seen:
        seen += [c for c in getattr(o, "Group", []) if c not in seen]
        mat = getattr(o, "ShapeMaterial", None)
        if mat and mat.Name != "Default" and mat.hasPhysicalProperty("Density"):
            return mat.getPhysicalValue("Density").getValueAs("kg/m^3").Value
    return None


def inertial(shape, rho, mass, name):
    items = []
    for s in shape.Solids:
        a = s.MatrixOfInertia.A  # mm^5, tại trọng tâm solid
        items.append((rho * s.Volume * MM**3, s.CenterOfMass * MM,
                      [[rho * a[4 * i + j] * MM**5 for j in range(3)] for i in range(3)]))
    m = sum(i[0] for i in items)
    if not m > 0:
        raise Stop("Chi tiết '%s' không phải khối đặc (chỉ có mặt/lưới): dùng Part > Convert to Solid" % name)
    c = sum((i[1] * i[0] for i in items), V()) * (1 / m)
    I = [[0.0] * 3 for _ in range(3)]
    for mi, ci, Ii in items:  # định lý trục song song
        d = ci - c
        for i in range(3):
            for j in range(3):
                I[i][j] += Ii[i][j] + mi * ((d.dot(d) if i == j else 0) - d[i] * d[j])
    k = mass / m if mass else 1.0  # khối lượng cân được thì nhân cả quán tính theo
    return m * k, [r(v) for v in c], [[r(v * k, 15) for v in row] for row in I]


def fit(shape, axis):
    """Hộp bao của shape sau khi quay axis về trục Z: (tâm trong hệ link, kích thước theo hệ quay)."""
    rot = App.Rotation(axis, Z)
    s = shape.copy()
    s.Placement = App.Placement(V(), rot) * s.Placement
    b = s.optimalBoundingBox(False, False)
    return rot.inverted().multVec(b.Center), V(b.XLength, b.YLength, b.ZLength), rot.inverted()


def guess_collision(shape, axis):
    """Hình đơn giản nào khớp với chi tiết? Không có thì dùng mesh (MuJoCo lấy bao lồi)."""
    vol = shape.Volume
    c, s, _ = fit(shape, Z)
    if vol > .95 * s.x * s.y * s.z:
        return "box"
    if abs(s.x - s.y) + abs(s.x - s.z) < .01 * s.x and abs(vol / (math.pi / 6 * s.x**3) - 1) < .05:
        return "sphere"
    if axis:
        c, s, _ = fit(shape, axis)
        if abs(s.x - s.y) < .02 * s.x and vol > .8 * math.pi / 4 * s.x**2 * s.z:
            return "cylinder"
    return "mesh"


def collision_geom(kind, shape, axis, name):
    """(chuỗi <geometry>, xyz, rpy) theo mét."""
    c, s, rot = fit(shape, axis if kind == "cylinder" else Z)
    xyz, rpy = [r(v * MM, 6) for v in c], [0.0, 0.0, 0.0]
    if kind == "box":
        return '<box size="%s"/>' % num([v * MM for v in s]), xyz, rpy
    if kind == "sphere":
        return '<sphere radius="%s"/>' % num([min(s) / 2 * MM]), xyz, rpy
    if kind == "cylinder":
        yaw, pitch, roll = rot.toEuler()
        return ('<cylinder radius="%s" length="%s"/>' % (num([max(s.x, s.y) / 2 * MM]), num([s.z * MM])),
                xyz, [r(math.radians(a), 6) for a in (roll, pitch, yaw)])
    return '<mesh filename="@MESH@/collision/%s.stl"/>' % name, [0.0] * 3, rpy


def write_mesh(shape, path, quality):
    mesh = MeshPart.meshFromShape(Shape=shape, Relative=False, **quality)
    k = App.Matrix()
    k.scale(MM, MM, MM)
    mesh.transform(k)
    mesh.write(path)
    return mesh.CountFacets


def overlaps(shapes, origin):
    """Chi tiết chồng lên nhau trong CAD: sang mô phỏng sẽ kẹt hoặc bật tung."""
    w = {}
    for n, s in shapes.items():
        w[n] = s.copy()
        w[n].translate(origin[n])
    names = list(w)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if w[a].BoundBox.intersect(w[b].BoundBox):
                v = w[a].common(w[b]).Volume
                if v > 1:
                    log("CHÚ Ý: %s và %s chồng nhau %.0f mm3, kiểm tra Offset của khớp" % (a, b, v))


def color_of(obj, i):
    if App.GuiUp:
        vo = obj.ViewObject
        if obj.isDerivedFrom("App::Link") and not vo.OverrideMaterial:
            vo = obj.getLinkedObject(True).ViewObject
        if hasattr(vo, "ShapeColor"):
            return [r(v, 3) for v in vo.ShapeColor[:3]]
    return list(PALETTE[i % len(PALETTE)])


# ------------------------------------------------------------------ robot.json: chỉ thêm, không đè
def merge(old, new):
    """Giữ mọi giá trị người dùng đã sửa trong old, bổ sung khoá mới từ new."""
    return {k: merge(old[k], v) if isinstance(v, dict) and isinstance(old.get(k), dict) else old.get(k, v)
            for k, v in new.items()}


def load_config(path):
    if not os.path.exists(path):
        return {}
    try:
        cfg = json.load(open(path, encoding="utf-8"))
    except ValueError as e:
        raise Stop("robot.json sai cú pháp: %s" % e)
    ok = {"base": ("fixed", "floating"), "collision": ("mesh", "box", "cylinder", "sphere", "none"), "actuator": ("position", "velocity", "none")}
    for where, d in [("", cfg), *cfg.get("links", {}).items(), *cfg.get("joints", {}).items()]:
        for k, v in ok.items():
            if k in d and d[k] not in v:
                raise Stop("robot.json, %s: %s = '%s' không hợp lệ, chỉ nhận %s" % (where or "đầu file", k, d[k], " / ".join(v)))
    return cfg


def default_joint(d):
    if d["type"] == "prismatic":
        return {"effort": 50.0, "velocity": 0.2, "damping": 1.0, "friction": 0.1, "actuator": "position", "reverse": False}
    drive = "velocity" if d["type"] == "continuous" else "position"
    return {"effort": 2.0, "velocity": 10.0 if drive == "velocity" else 5.0, "damping": 0.01, "friction": 0.01, "actuator": drive, "reverse": False}


# ------------------------------------------------------------------ ghi URDF / Xacro / package ROS 2
def num(v):
    return " ".join("%.6g" % (x + 0.0) for x in v)


def urdf_body(links, tree, cfg):
    t = []
    for n, k in links.items():
        I = k["inertia"]
        t.append("""  <link name="@P@%s">
    <inertial>
      <origin xyz="%s" rpy="0 0 0"/>
      <mass value="%.6g"/>
      <inertia ixx="%.6g" ixy="%.6g" ixz="%.6g" iyy="%.6g" iyz="%.6g" izz="%.6g"/>
    </inertial>
    <visual>
      <geometry><mesh filename="@MESH@/visual/%s.stl"/></geometry>
      <material name="@P@%s_mat"><color rgba="%s 1"/></material>
    </visual>""" % (n, num(k["com"]), k["mass"], I[0][0], I[0][1], I[0][2], I[1][1], I[1][2], I[2][2], n, n, num(k["color"])))
        if k["geom"]:
            t.append("""    <collision>
      <origin xyz="%s" rpy="%s"/>
      <geometry>%s</geometry>
    </collision>""" % (num(k["geom"][1]), num(k["geom"][2]), k["geom"][0]))
        t.append("  </link>")
    for d in tree:
        t.append("""  <joint name="@P@%s" type="%s">
    <parent link="@P@%s"/>
    <child link="@P@%s"/>
    <origin xyz="%s" rpy="0 0 0"/>""" % (d["name"], d["type"], d["parent"], d["child"], num(d["xyz"])))
        if d["type"] != "fixed":
            c = cfg["joints"][d["name"]]
            lim = "" if d["lower"] is None else 'lower="%.6g" upper="%.6g" ' % (d["lower"], d["upper"])
            t.append("""    <axis xyz="%s"/>
    <limit %seffort="%g" velocity="%g"/>
    <dynamics damping="%g" friction="%g"/>""" % (num(d["axis"]), lim, c["effort"], c["velocity"], c["damping"], c["friction"]))
            m = c.get("mimic") or d.get("mimic")
            if m:
                t.append('    <mimic joint="@P@%s" multiplier="%g" offset="%g"/>' % (m["joint"], m["multiplier"], m["offset"]))
        t.append("  </joint>")
    return "\n".join(t)


def write(path, text, keep=False):
    if keep and os.path.exists(path):  # file người dùng có thể đã sửa
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def write_package(pkg, name, body, root, ground_z):
    head, note = '<?xml version="1.0"?>\n', "<!-- SINH TỰ ĐỘNG bởi export_assembly.py - đừng sửa tay -->\n"
    # <mujoco> chỉ MuJoCo đọc, ROS bỏ qua: giữ mesh visual, giữ link nối bằng khớp fixed
    mj = '  <mujoco><compiler discardvisual="false" fusestatic="false" strippath="false"/></mujoco>\n'
    write(os.path.join(pkg, "urdf", name + ".urdf"), head + note + '<robot name="%s">\n%s%s\n</robot>\n'
          % (name, mj, body.replace("@P@", "").replace("@MESH@", "../meshes")))
    write(os.path.join(pkg, "urdf", name + ".macro.xacro"), head + note
          + '<robot xmlns:xacro="http://www.ros.org/wiki/xacro">\n<xacro:property name="%s_root" value="%s"/>\n<xacro:property name="%s_z" value="%.6g"/>\n<xacro:macro name="%s" params="prefix:=\'\' mesh_dir:=\'package://%s/meshes\'">\n%s\n</xacro:macro>\n</robot>\n'
          % (name, root, name, ground_z, name, os.path.basename(pkg), body.replace("@P@", "${prefix}").replace("@MESH@", "${mesh_dir}")))
    write(os.path.join(pkg, "urdf", name + ".urdf.xacro"), head + """<!-- File của bạn: script chỉ tạo lần đầu, không ghi đè. Thêm cảm biến, bàn, robot thứ hai ở đây. -->
<robot name="%s" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <xacro:arg name="mesh_dir" default="package://%s/meshes"/>
  <xacro:include filename="%s.macro.xacro"/>
  <!-- base_footprint: điểm trên sàn ngay dưới gốc robot -->
  <link name="base_footprint"/>
  <joint name="base_footprint_joint" type="fixed">
    <parent link="base_footprint"/>
    <child link="${%s_root}"/>
    <origin xyz="0 0 ${%s_z}" rpy="0 0 0"/>
  </joint>
  <xacro:%s mesh_dir="$(arg mesh_dir)"/>
</robot>
""" % (name, os.path.basename(pkg), name, name, name, name), keep=True)
    write(os.path.join(pkg, "package.xml"), head + """<package format="3">
  <name>%s</name>
  <version>0.1.0</version>
  <description>URDF/Xacro sinh từ FreeCAD Assembly</description>
  <maintainer email="you@example.com">you</maintainer>
  <license>MIT</license>
  <buildtool_depend>ament_cmake</buildtool_depend>
  <exec_depend>robot_state_publisher</exec_depend>
  <exec_depend>joint_state_publisher_gui</exec_depend>
  <exec_depend>rviz2</exec_depend>
  <exec_depend>xacro</exec_depend>
  <export><build_type>ament_cmake</build_type></export>
</package>
""" % os.path.basename(pkg), keep=True)
    write(os.path.join(pkg, "CMakeLists.txt"), """cmake_minimum_required(VERSION 3.8)
project(%s)
find_package(ament_cmake REQUIRED)
install(DIRECTORY launch meshes urdf DESTINATION share/${PROJECT_NAME})
ament_package()
""" % os.path.basename(pkg), keep=True)
    write(os.path.join(pkg, "launch", "display.launch.py"), '''from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    xacro_file = PathJoinSubstitution([FindPackageShare("%s"), "urdf", "%s.urdf.xacro"])
    urdf = ParameterValue(Command(["xacro ", xacro_file]), value_type=str)
    gui = IfCondition(LaunchConfiguration("gui"))
    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true"),
        Node(package="robot_state_publisher", executable="robot_state_publisher", parameters=[{"robot_description": urdf}]),
        Node(package="joint_state_publisher_gui", executable="joint_state_publisher_gui", condition=gui),
        Node(package="rviz2", executable="rviz2", arguments=["-f", "base_footprint"], condition=gui),
    ])
''' % (os.path.basename(pkg), name), keep=True)


# ------------------------------------------------------------------ chính
def export(doc=None):
    doc = doc or App.ActiveDocument
    asm = find_assembly(doc)
    if not doc.FileName:
        raise Stop("Lưu file .FCStd trước đã: thư mục xuất nằm cạnh file đó")
    doc.recompute()
    name = slug(os.path.splitext(os.path.basename(doc.FileName))[0])
    pkg = os.path.join(os.path.dirname(doc.FileName), name + "_description")

    parts = UA.getMovablePartsWithin(asm, True)
    link = unique_names(parts)
    by_name = {o.Name: o for o in parts}
    ground, joints = read_joints(asm)
    for j in joints:
        for o in (j["a"], j["b"]):
            if o.Name not in link:
                raise Stop("Khớp '%s' trỏ vào '%s', không phải chi tiết nằm trực tiếp trong Assembly" % (j["name"], o.Label))
    path = os.path.join(pkg, "robot.json")
    old = load_config(path)
    tree, loops, coupling, origin = build_tree(asm, ground, joints, link, old.get("joints", {}))
    mimics(tree, coupling, link)
    alone = [o.Label for o in parts if o.Name not in origin]
    if alone:
        raise Stop("Chi tiết chưa nối khớp với đế: " + ", ".join(alone))

    # hình dạng trong hệ trục link: gốc trên trục khớp, trục song song với Assembly
    axis = {d["child"]: V(*d["axis"]) for d in tree if "axis" in d}
    shapes = {}
    for o in parts:
        s = Part.getShape(o).copy()
        s.translate(-origin[o.Name])
        shapes[link[o.Name]] = s
    fresh = {"base": "fixed", "links": {}, "joints": {d["name"]: default_joint(d) for d in tree if d["type"] != "fixed"}}
    for i, o in enumerate(parts):
        n = link[o.Name]
        fresh["links"][n] = {"density": None if material_density(o) else 1240.0, "mass": None, "color": color_of(o, i),
                             "collision": guess_collision(shapes[n], axis.get(n)), "contact_friction": 1.0}
    if loops:  # cơ cấu kín: chỉ khớp đầu tiên có motor, các khớp còn lại chạy theo
        for c in list(fresh["joints"].values())[1:]:
            c["actuator"] = "none"
    cfg = merge(old, fresh)
    for j, c in old.get("joints", {}).items():  # khoá tuỳ chọn do người dùng thêm
        if j in cfg["joints"]:
            cfg["joints"][j].update({k: c[k] for k in ("mimic", "kp", "kv") if k in c})
    cfg["loops"] = loops  # đo từ CAD, ghi lại mỗi lần xuất

    links = {}
    for sub in ("visual", "collision"):
        os.makedirs(os.path.join(pkg, "meshes", sub), exist_ok=True)
    log("%-18s %9s  %-9s %s" % ("link", "gram", "va chạm", "vật liệu"))
    for n, o in ((link[o.Name], by_name[o.Name]) for o in parts):
        c, s = cfg["links"][n], shapes[n]
        rho = c["density"] or material_density(o) or 1240.0
        m, com, I = inertial(s, rho, c["mass"], o.Label)
        ax = axis.get(n) or max((X, V(0, 1, 0), Z), key=lambda a: -fit(s, a)[1].x * fit(s, a)[1].y * fit(s, a)[1].z)
        links[n] = {"mass": m, "com": com, "inertia": I, "color": c["color"],
                    "geom": None if c["collision"] == "none" else collision_geom(c["collision"], s, ax, n)}
        write_mesh(s, os.path.join(pkg, "meshes", "visual", n + ".stl"), VISUAL)
        if c["collision"] == "mesh":
            write_mesh(s, os.path.join(pkg, "meshes", "collision", n + ".stl"), COLLISION)
        log("%-18s %9.1f  %-9s %.0f kg/m3%s" % (n, m * 1000, c["collision"], rho, " (CHƯA GÁN, tạm dùng PLA)" if c["density"] == 1240.0 and not material_density(o) else ""))
    for d in tree:
        lim = "" if "axis" not in d else "không giới hạn" if d["lower"] is None else "%.4g .. %.4g" % (d["lower"], d["upper"])
        log("%-18s %-10s %s -> %s  trục %s  %s %s" % (d["name"], d["type"], d["parent"], d["child"], d.get("axis", ""), lim, "mimic " + str(d["mimic"]) if "mimic" in d else ""))
    for lp in loops:
        log("vòng kín: %s - %s (URDF không chứa được; make_mujoco.py sẽ nối lại)" % (lp["a"], lp["b"]))

    overlaps(shapes, {link[k]: v for k, v in origin.items()})
    ground_z = -min((s.BoundBox.ZMin + origin[o.Name].z for o, s in ((o, shapes[link[o.Name]]) for o in parts))) * MM
    text = json.dumps(cfg, indent=2, ensure_ascii=False)
    for _ in range(2):  # mỗi link, mỗi khớp gọn trên một dòng cho dễ sửa
        text = re.sub(r"([\[{])\n\s+([^\[\]{}]*?|[^{}]*?\[[^\[\]{}\n]*\][^{}]*?)\n\s+([\]}])", lambda m: m[1] + re.sub(r"\n\s+", " ", m[2]) + m[3], text)
    write(path, text + "\n")
    write_package(pkg, name, urdf_body(links, tree, cfg), link[ground.Name], ground_z)
    log("Đã ghi", pkg)
    return pkg


try:
    export()
    error = ""
except Stop as e:
    error = str(e)
    App.Console.PrintError("DỪNG: %s\n" % e)
if App.GuiUp:  # Report view thường đang ẩn: báo bằng hộp thoại
    from PySide import QtWidgets
    text = "\n".join(s for s in LINES if s.startswith(("CHÚ Ý", "  BỎ QUA", "vòng", "Đã ghi")) or "CHƯA GÁN" in s)
    (QtWidgets.QMessageBox.critical if error else QtWidgets.QMessageBox.information)(None, "export_assembly", error or text)
