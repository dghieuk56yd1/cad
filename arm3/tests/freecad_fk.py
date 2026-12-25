"""Ghi vị trí mọi link do chính FreeCAD tính ở vài tư thế -> fk_freecad.json (rad, m).

  freecadcmd freecad_fk.py
"""
import json
import math
import os
import random

import FreeCAD as App

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(HERE, "..", "cad")
with open(os.path.join(CAD, "robot.json"), encoding="utf-8") as fh:
    CFG = json.load(fh)
doc = App.openDocument(os.path.join(CAD, "arm3.FCStd"))
random.seed(1)
poses = []
for k in range(8):
    q = {}
    for n, j in CFG["joints"].items():
        if "mimic" in j:
            continue
        v = 0.0 if k == 0 else random.uniform(j["lower"], j["upper"])
        setattr(doc.Q, n, v)
        q[n] = v * (1e-3 if j["type"] == "prismatic" else math.pi / 180)
    doc.recompute()
    links, stack = {}, [(doc.getObject(CFG["root"]), App.Placement())]
    while stack:
        part, parent = stack.pop()
        world = parent * part.Placement
        x, y, z, w = world.Rotation.Q
        links[part.Name] = {"pos": [c * 1e-3 for c in world.Base], "quat_wxyz": [w, x, y, z]}
        stack += [(o, world) for o in part.Group if o.TypeId == "App::Part"]
    poses.append({"q": q, "links": links})
with open(os.path.join(HERE, "fk_freecad.json"), "w", encoding="utf-8") as fh:
    json.dump(poses, fh, indent=1)
App.Console.PrintMessage(f"Đã ghi {len(poses)} tư thế\n")
App.closeDocument(doc.Name)  # không lưu
