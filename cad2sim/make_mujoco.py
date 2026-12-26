"""<robot>_description/ -> <robot>.xml (MuJoCo): thêm sàn, đèn, motor, sensor, va chạm; tự kiểm rồi mở xem.

  pip install "mujoco>=3.5"
  python make_mujoco.py xe_2_banh/xe_2_banh_description          # tạo file và tự kiểm
  python make_mujoco.py xe_2_banh/xe_2_banh_description --view   # mở cửa sổ, kéo thanh Control
"""
import argparse
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import mujoco
import numpy as np

SLIDE = mujoco.mjtJoint.mjJNT_SLIDE


def lowest(model, data):
    """Điểm thấp nhất của robot (theo mesh visual) trong hệ world."""
    z = math.inf
    for g in range(model.ngeom):
        m = model.geom_dataid[g]
        if m >= 0:
            v = model.mesh_vert[model.mesh_vertadr[m]:model.mesh_vertadr[m] + model.mesh_vertnum[m]]
            z = min(z, (data.geom_xpos[g] + v @ data.geom_xmat[g].reshape(3, 3).T)[:, 2].min())
    return z


def scenery(spec):
    spec.add_texture(name="grid", type=mujoco.mjtTexture.mjTEXTURE_2D, width=300, height=300,
                     builtin=mujoco.mjtBuiltin.mjBUILTIN_CHECKER, rgb1=[.86, .88, .90], rgb2=[.78, .80, .83])
    spec.add_texture(name="sky", type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, width=256, height=1536,
                     builtin=mujoco.mjtBuiltin.mjBUILTIN_GRADIENT, rgb1=[1, 1, 1], rgb2=[.65, .75, .88])
    mat = spec.add_material(name="grid", texrepeat=[5, 5], texuniform=True)
    mat.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = "grid"
    # MuJoCo lấy ma sát lớn hơn trong hai vật: để sàn thấp thì contact_friction của link quyết định
    spec.worldbody.add_geom(name="floor", type=mujoco.mjtGeom.mjGEOM_PLANE, size=[0, 0, .05], material="grid", friction=[.01, .005, .0001])
    spec.worldbody.add_light(pos=[.4, -.6, 1.5], dir=[-.2, .35, -1], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL)


def build(pkg):
    pkg = Path(pkg).resolve()
    cfg = json.loads((pkg / "robot.json").read_text(encoding="utf-8"))
    urdf = next(p for p in (pkg / "urdf").glob("*.urdf"))
    name, limits = urdf.stem, {j.get("name"): j.find("limit") for j in ET.parse(urdf).getroot().iter("joint")}
    spec = mujoco.MjSpec.from_file(str(urdf))
    spec.option.timestep = .002
    spec.option.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    root = spec.worldbody.first_body()
    floating = cfg["base"] == "floating"

    # nhóm 2 = visual, 3 = va chạm (viewer ẩn nhóm 3; bấm phím 3 để xem)
    for g in spec.geoms:
        g.group = 2 if g.contype == 0 else 3
        if g.contype:
            g.friction = [cfg["links"][g.parent.name]["contact_friction"], .005, .0001]
    if floating:
        root.add_freejoint(name="floating_base")
    else:  # MuJoCo tự bỏ va chạm cha-con, TRỪ khi cha đứng yên so với world -> khai báo tay
        for b in root.bodies:
            spec.add_exclude(bodyname1=root.name, bodyname2=b.name)

    # mimic: MuJoCo mới tự đổi <mimic> thành equality, bản cũ thì tự thêm
    mimic = {j.get("name"): j.find("mimic") for j in ET.parse(urdf).getroot().iter("joint") if j.find("mimic") is not None}
    have = {e.name1 for e in spec.equalities}
    for j, m in mimic.items():
        if j not in have:
            e = spec.add_equality(type=mujoco.mjtEq.mjEQ_JOINT, name1=j, name2=m.get("joint"))
            e.data[:5] = [float(m.get("offset")), float(m.get("multiplier")), 0, 0, 0]
    # vòng kín: URDF chỉ là cây, nối lại chỗ hở bằng một điểm chung
    for lp in cfg["loops"]:
        e = spec.add_equality(type=mujoco.mjtEq.mjEQ_CONNECT, name1=lp["a"], name2=lp["b"], objtype=mujoco.mjtObj.mjOBJ_BODY)
        e.data[:3] = lp["pos"]
        e.solref = [2 * spec.option.timestep, 1]  # cứng nhất mà vẫn ổn định
        spec.add_exclude(bodyname1=lp["a"], bodyname2=lp["b"])

    # đặt robot vừa chạm sàn
    model = spec.compile()
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    root.pos = [0, 0, -lowest(model, data)]
    diag = {}  # quán tính nhìn từ mỗi khớp, để chọn giảm chấn
    for j in range(model.njnt):
        e, out = np.zeros(model.nv), np.zeros(model.nv)
        e[model.jnt_dofadr[j]] = 1
        mujoco.mj_mulM(model, data, out, e)
        diag[model.joint(j).name] = out[model.jnt_dofadr[j]]
    scenery(spec)

    # motor: position = servo góc/vị trí, velocity = động cơ DC giữ tốc độ
    for n, c in cfg["joints"].items():
        j = spec.joint(n)
        j.armature = .05 * c["effort"] / 50 if j.type == SLIDE else .001 * c["effort"]  # quán tính rotor + hộp số
        if c["actuator"] == "none" or n in mimic:
            continue
        a = spec.add_actuator(name=n, target=n, trntype=mujoco.mjtTrn.mjTRN_JOINT)
        a.forcerange, a.forcelimited = [-c["effort"], c["effort"]], True
        a.ctrllimited = True
        if c["actuator"] == "velocity":
            a.set_to_velocity(kv=c.get("kv", 10 * c["effort"] / c["velocity"]))
            a.ctrlrange = [-c["velocity"], c["velocity"]]
        else:
            kp = c.get("kp", c["effort"] / (.002 if j.type == SLIDE else .05))  # sai .05 rad (2 mm) là dùng hết lực
            a.set_to_position(kp=kp, kv=c.get("kv", 2 * math.sqrt(kp * (diag[n] + j.armature))))
            a.ctrlrange = list(j.range) if limits[n].get("lower") else [-math.pi, math.pi]
        spec.add_sensor(name=n + "_pos", type=mujoco.mjtSensor.mjSENS_JOINTPOS, objtype=mujoco.mjtObj.mjOBJ_JOINT, objname=n)
        spec.add_sensor(name=n + "_vel", type=mujoco.mjtSensor.mjSENS_JOINTVEL, objtype=mujoco.mjtObj.mjOBJ_JOINT, objname=n)

    model = spec.compile()
    out = pkg / "mujoco" / (name + ".xml")
    out.parent.mkdir(exist_ok=True)
    out.write_text(spec.to_xml(), encoding="utf-8")
    return out, cfg


def check(path, cfg):
    """Những lỗi hay gặp nhất, bắt ngay bằng máy thay vì nhìn robot nổ tung trong viewer."""
    model = mujoco.MjModel.from_xml_path(str(path))
    data = mujoco.MjData(model)
    ok = True

    def say(good, text):
        nonlocal ok
        ok &= bool(good)
        print("  %s %s" % ("OK " if good else "LỖI", text))

    mujoco.mj_forward(model, data)
    deep = [(model.body(model.geom_bodyid[c.geom1]).name, model.body(model.geom_bodyid[c.geom2]).name, -c.dist * 1000)
            for c in data.contact if c.dist < -5e-4 and c.geom1 != model.geom("floor").id]
    say(not deep, "không link nào đâm nhau ở tư thế 0" if not deep else
        "đâm nhau ở tư thế 0: " + ", ".join("%s-%s %.1f mm" % d for d in deep) + "  -> đổi collision trong robot.json")
    for _ in range(int(2 / model.opt.timestep)):
        mujoco.mj_step(model, data)
    say(np.isfinite(data.qpos).all() and not data.warning.number.any() and abs(data.qvel).max() < .5,
        "đứng yên 2 giây (vận tốc còn lại %.3f)" % abs(data.qvel).max())
    for i in range(model.nu):
        n = model.actuator(i).name
        lo, hi = model.actuator_ctrlrange[i]
        vel = cfg["joints"][n]["actuator"] == "velocity"
        mujoco.mj_resetData(model, data)
        goal = .3 * hi if vel or hi > 1e-9 else .3 * lo
        data.ctrl[i] = goal
        for _ in range(int(1.5 / model.opt.timestep)):
            mujoco.mj_step(model, data)
        got = data.sensor(n + ("_vel" if vel else "_pos")).data[0]
        good = abs(got - goal) < .15 * abs(goal)
        hint = "" if good else "  -> robot là xe thì đổi base thành floating" if vel and cfg["base"] == "fixed" else "  -> tăng effort, hoặc khớp bị vướng"
        say(good, "%s: đặt %.3g, đạt %.3g %s%s" % (n, goal, got, "rad/s hoặc m/s" if vel else "rad hoặc m", hint))
    print("%s: %d link, %d khớp, %d motor, %.0f g" % (path.name, model.nbody - 1, model.njnt - (cfg["base"] == "floating"), model.nu, model.body_mass.sum() * 1000))
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("package")
    ap.add_argument("--view", action="store_true")
    a = ap.parse_args()
    xml, conf = build(a.package)
    good = check(xml, conf)
    print("Đã ghi", xml)
    if a.view:
        from mujoco import viewer
        viewer.launch(mujoco.MjModel.from_xml_path(str(xml)))
    sys.exit(not good)
