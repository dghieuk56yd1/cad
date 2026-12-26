"""python -m pytest cad2sim   (từ gốc repo; không cần FreeCAD)"""
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

import mujoco
import numpy as np
import pytest

import make_mujoco

HERE = Path(__file__).parent


@pytest.fixture(params=["xe_2_banh", "can_truc"])
def robot(request, tmp_path):
    n = request.param
    pkg = shutil.copytree(HERE / n / (n + "_description"), tmp_path / n)
    return n, pkg, *make_mujoco.build(pkg)


def test_self_check(robot):
    _, _, xml, cfg = robot
    assert make_mujoco.check(xml, cfg)


def test_same_as_urdf(robot):
    """Khối lượng và vị trí khớp trong MuJoCo = URDF."""
    n, pkg, xml, _ = robot
    m = mujoco.MjModel.from_xml_path(str(xml))
    u = ET.parse(pkg / "urdf" / (n + ".urdf")).getroot()
    for link in u.iter("link"):
        assert m.body(link.get("name")).mass[0] == pytest.approx(float(link.find("inertial/mass").get("value")), rel=1e-4)
    for j in u.iter("joint"):
        xyz = [float(v) for v in j.find("origin").get("xyz").split()]
        assert m.body(j.find("child").get("link")).pos == pytest.approx(xyz, abs=1e-6)
        if j.find("axis") is not None:
            assert m.joint(j.get("name")).axis == pytest.approx([float(v) for v in j.find("axis").get("xyz").split()], abs=1e-6)


def test_committed_xml_is_current(robot):
    n, _, xml, _ = robot
    a = mujoco.MjModel.from_xml_path(str(xml))
    b = mujoco.MjModel.from_xml_path(str(HERE / n / (n + "_description") / "mujoco" / (n + ".xml")))
    assert np.allclose(a.body_mass, b.body_mass) and np.allclose(a.body_pos, b.body_pos) and np.allclose(a.actuator_ctrlrange, b.actuator_ctrlrange)


def test_car_drives_forward():
    """Lệnh dương -> xe đi về +X với v = omega * r."""
    m = mujoco.MjModel.from_xml_path(str(HERE / "xe_2_banh/xe_2_banh_description/mujoco/xe_2_banh.xml"))
    d = mujoco.MjData(m)
    d.ctrl[:] = 5
    for _ in range(500):
        mujoco.mj_step(m, d)
    x0 = d.qpos[0]
    for _ in range(1000):
        mujoco.mj_step(m, d)
    assert d.qpos[0] - x0 == pytest.approx(5 * .035 * 2, rel=.03) and abs(d.qpos[1]) < .01
