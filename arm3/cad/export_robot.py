"""Xuất arm3 từ FreeCAD: STL (mét) + config/cad.yaml (khối lượng, quán tính, gốc/trục khớp).

  freecadcmd export_robot.py            # hoặc chạy như macro khi arm3.FCStd đang mở

Không hỏng model: mọi biến khớp trong VarSet "Q" được trả về giá trị cũ sau khi đo.
Đơn vị FreeCAD là mm / độ; mọi thứ ghi ra ở SI (m, kg, rad) vì URDF và MuJoCo dùng SI.
"""
import json
import math
import os

import FreeCAD as App
import MeshPart
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.normpath(os.path.join(HERE, "..", "arm3_description"))
MM = 1e-3
VISUAL = dict(LinearDeflection=0.05, AngularDeflection=0.25)  # mm, rad
COLLISION = dict(LinearDeflection=0.5, AngularDeflection=0.6)


def log(msg):
    App.Console.PrintMessage(msg + "\n")


def r(x, n=9):
    """Làm tròn cho file gọn và diff git sạch (không đổi -0.0 / nhiễu 1e-17)."""
    return round(float(x), n) + 0.0


def open_doc():
    for d in App.listDocuments().values():
        if d.getObject("Q") and d.getObject("base_link"):
            return d
    return App.openDocument(os.path.join(HERE, "arm3.FCStd"))


# ------------------------------------------------------------------ khối lượng & quán tính
def density(body):
    mat = body.ShapeMaterial
    if mat.Name == "Default":
        raise RuntimeError(f"{body.Label}: chưa gán vật liệu (Default có density 1 kg/m3!)")
    return mat.getPhysicalValue("Density").getValueAs("kg/m^3").Value


def inertial(bodies):
    """Gộp nhiều body/vật liệu: tổng khối lượng, trọng tâm, ma trận quán tính tại trọng tâm."""
    items = []
    for b in bodies:
        rho = density(b)
        for s in b.Shape.Solids:
            m = rho * s.Volume * MM**3
            c = [v * MM for v in s.CenterOfMass]
            a = s.MatrixOfInertia.A  # mm^5, tại trọng tâm của solid, trục song song gốc link
            I = [[rho * a[4 * i + j] * MM**5 for j in range(3)] for i in range(3)]
            items.append((m, c, I))
    M = sum(m for m, _, _ in items)
    C = [sum(m * c[k] for m, c, _ in items) / M for k in range(3)]
    T = [[0.0] * 3 for _ in range(3)]
    for m, c, I in items:  # định lý trục song song
        d = [c[k] - C[k] for k in range(3)]
        d2 = sum(x * x for x in d)
        for i in range(3):
            for j in range(3):
                T[i][j] += I[i][j] + m * ((d2 if i == j else 0) - d[i] * d[j])
    check_inertia(M, T, bodies[0].Label)
    return M, C, T


def check_inertia(m, I, name):
    a, b, c = I[0][0], I[1][1], I[2][2]
    if not (m > 0 and min(a, b, c) > 0 and a + b >= c and b + c >= a and a + c >= b):
        raise RuntimeError(f"{name}: quán tính không hợp lệ m={m} I={I}")


# ------------------------------------------------------------------ khớp
def measure_joints(doc, cfg):
    """Đo gốc khớp tại q = 0 và trục khớp bằng cách nhích từng biến trong Q."""
    q = doc.Q
    saved = {n: getattr(q, n).Value for n in q.PropertiesList if n in cfg["joints"]}
    part = {j: doc.getObject(c["child"]) for j, c in cfg["joints"].items()}
    out = {}
    try:
        for n in saved:
            setattr(q, n, 0)
        doc.recompute()
        zero = {j: App.Placement(p.Placement) for j, p in part.items()}
        for j, c in cfg["joints"].items():
            driver = c.get("mimic", {}).get("joint", j)
            setattr(q, driver, 10)  # 10 độ hoặc 10 mm
            doc.recompute()
            delta = zero[j].inverse() * part[j].Placement
            setattr(q, driver, 0)
            out[j] = describe(j, c, part[j], zero[j], delta)
    finally:
        for n, v in saved.items():
            setattr(q, n, v)
        doc.recompute()
    return out


def describe(name, c, part, zero, delta):
    linear = c["type"] == "prismatic"
    vec = App.Vector(delta.Base if linear else delta.Rotation.Axis)
    amount = delta.Base.Length if linear else math.degrees(delta.Rotation.Angle)
    ratio = abs(c.get("mimic", {}).get("multiplier", 1.0))
    if abs(amount - 10 * ratio) > 1e-6:
        raise RuntimeError(f"{name}: Q nhích 10 nhưng link đi {amount}; kiểm tra expression Placement")
    vec.normalize()
    k = MM if linear else math.pi / 180
    yaw, pitch, roll = zero.Rotation.toEuler()  # FreeCAD trả (yaw, pitch, roll) theo độ
    d = {
        "type": c["type"],
        "parent": part.getParentGeoFeatureGroup().Name,
        "child": part.Name,
        "xyz": [r(v * MM) for v in zero.Base],
        "rpy": [r(math.radians(a)) for a in (roll, pitch, yaw)],
        "axis": [r(v, 6) for v in vec],
        "lower": r(c["lower"] * k, 6), "upper": r(c["upper"] * k, 6),
        "effort": c["effort"], "velocity": c["velocity"],
        "damping": c["damping"], "friction": c["friction"],
    }
    if "mimic" in c:
        d["mimic"] = c["mimic"]
    return d


# ------------------------------------------------------------------ mesh
def write_mesh(bodies, path, quality):
    mesh = None
    for b in bodies:
        m = MeshPart.meshFromShape(Shape=b.Shape, Relative=False, **quality)
        mesh = m if mesh is None else mesh.unite(m)
    scale = App.Matrix()
    scale.scale(MM, MM, MM)
    mesh.transform(scale)
    if not mesh.isSolid():
        raise RuntimeError(f"{path}: lưới hở, kiểm tra Body")
    mesh.write(path)  # .stl => STL nhị phân
    return mesh.CountFacets


def main():
    with open(os.path.join(HERE, "robot.json"), encoding="utf-8") as fh:
        cfg = json.load(fh)
    doc = open_doc()
    joints = measure_joints(doc, cfg)
    for sub in ("config", "meshes/visual", "meshes/collision"):
        os.makedirs(os.path.join(PKG, sub), exist_ok=True)

    links = {}
    for name, info in cfg["links"].items():
        bodies = [o for o in doc.getObject(name).Group if o.TypeId == "PartDesign::Body"]
        m, c, I = inertial(bodies)
        links[name] = {
            "mass": r(m, 6), "com": [r(v, 6) for v in c],
            "inertia": {"ixx": r(I[0][0], 12), "ixy": r(I[0][1], 12), "ixz": r(I[0][2], 12),
                        "iyy": r(I[1][1], 12), "iyz": r(I[1][2], 12), "izz": r(I[2][2], 12)},
            "rgba": info["color"] + [1.0],
        }
        nv = write_mesh(bodies, os.path.join(PKG, "meshes/visual", name + ".stl"), VISUAL)
        nc = write_mesh(bodies, os.path.join(PKG, "meshes/collision", name + ".stl"), COLLISION)
        log(f"  {name:18s} {m * 1000:8.1f} g   visual {nv:5d} tam giác   collision {nc:4d}")
    for j, d in joints.items():
        log(f"  {j:13s} {d['parent']} -> {d['child']}  xyz={d['xyz']} axis={d['axis']}")

    out = os.path.join(PKG, "config", "cad.yaml")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("# FILE SINH TỰ ĐỘNG bởi cad/export_robot.py - đừng sửa tay\n")
        yaml.safe_dump({"name": cfg["name"], "root": cfg["root"], "links": links, "joints": joints},
                       fh, sort_keys=False, default_flow_style=None, width=120)
    log(f"Đã ghi {out}")


main()
