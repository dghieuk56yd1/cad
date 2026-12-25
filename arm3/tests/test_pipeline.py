"""CAD, URDF và MuJoCo có nói cùng một robot không?

  freecadcmd freecad_fk.py && pytest -q     (pip install pytest mujoco xacro numpy)
"""
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import mujoco
import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mujoco"))
import build_mjcf  # noqa: E402
import sim  # noqa: E402

CAD = yaml.safe_load((ROOT / "arm3_description/config/cad.yaml").read_text(encoding="utf-8"))
POSES = json.loads((ROOT / "tests/fk_freecad.json").read_text())


@pytest.fixture(scope="session")
def model():
    return build_mjcf.build()


def rot(axis, a):
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis)
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def urdf_fk(q):
    """FK tính tay từ URDF: T_con = T_cha * origin * chuyển_động(q)."""
    joints = {j.find("child").get("link"): j for j in ET.fromstring(build_mjcf.urdf_text()).iter("joint")}

    def vec(e, k):
        return np.array([float(v) for v in e.get(k).split()])

    def pose(link):
        if link not in joints:
            return np.zeros(3), np.eye(3)
        j = joints[link]
        p, R = pose(j.find("parent").get("link"))
        o = j.find("origin")
        r, pi, y = vec(o, "rpy")
        p, R = p + R @ vec(o, "xyz"), R @ rot([0, 0, 1], y) @ rot([0, 1, 0], pi) @ rot([1, 0, 0], r)
        if j.get("type") != "fixed":
            m = j.find("mimic")
            v = q[j.get("name")] if m is None else q[m.get("joint")] * float(m.get("multiplier")) + float(m.get("offset"))
            ax = vec(j.find("axis"), "xyz")
            p, R = (p + R @ ax * v, R) if j.get("type") == "prismatic" else (p, R @ rot(ax, v))
        return p, R

    return {n: pose(n) for n in CAD["links"]}


@pytest.mark.parametrize("k", range(len(POSES)))
def test_fk_freecad_urdf_mujoco(model, k):
    q, links = POSES[k]["q"], POSES[k]["links"]
    data = mujoco.MjData(model)
    for n, v in {**q, "finger_right": q["finger_left"]}.items():
        data.qpos[model.joint(n).qposadr[0]] = v
    mujoco.mj_kinematics(model, data)
    urdf = urdf_fk(q)
    for n, ref in links.items():
        R = np.zeros(9)
        mujoco.mju_quat2Mat(R, np.array(ref["quat_wxyz"], float))
        for p, M in (urdf[n], (data.body(n).xpos, data.body(n).xmat.reshape(3, 3))):
            np.testing.assert_allclose(p, ref["pos"], atol=1e-6, err_msg=n)
            np.testing.assert_allclose(M, R.reshape(3, 3), atol=1e-6, err_msg=n)


@pytest.mark.parametrize("link", CAD["links"])
@pytest.mark.parametrize("kind", ["visual", "collision"])
def test_mesh_matches_inertial(link, kind):
    """Trọng tâm tính từ STL phải trùng <inertial>: bắt lỗi mm/m, lệch gốc, mesh lật mặt."""
    raw = (ROOT / f"arm3_description/meshes/{kind}/{link}.stl").read_bytes()
    n = int.from_bytes(raw[80:84], "little")
    tri = np.frombuffer(raw, np.dtype([("n", "<3f4"), ("v", "<(3,3)f4"), ("a", "<u2")]), n, 84)["v"].astype(float)
    vol = np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])) / 6
    com = (vol[:, None] * tri.sum(1) / 4).sum(0) / vol.sum()
    L = CAD["links"][link]
    density = L["mass"] / vol.sum()
    assert 900 < density < 3000, f"mật độ suy ra {density:.0f} kg/m3 vô lý -> sai đơn vị?"
    np.testing.assert_allclose(com, L["com"], atol=5e-4)


def test_mass_reaches_mujoco(model):
    for n, L in CAD["links"].items():
        assert model.body(n).mass[0] == pytest.approx(L["mass"], rel=1e-5)


def test_pick_and_place(model):
    data = mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(model, data, 0)
    plan, top = sim.pick_plan(), 0
    while data.time < 10.5:
        data.ctrl[:] = sim.interpolate(plan, data.time - 1)
        mujoco.mj_step(model, data)
        top = max(top, data.body("cube").xpos[2])
    assert top > 0.06, "khối chưa được nhấc lên"
    np.testing.assert_allclose(data.body("cube").xpos, [0, 0.127, 0.015], atol=6e-3)
