"""arm3.urdf.xacro -> arm3.xml (MJCF) + scene: sàn, đèn, actuator, sensor, keyframe, vật để gắp.

  pip install mujoco xacro
  python build_mjcf.py
"""
import math
from pathlib import Path

import mujoco
import xacro
import yaml

HERE = Path(__file__).resolve().parent
PKG = HERE.parent / "arm3_description"
KP = {"joint1": 40, "joint2": 60, "joint3": 30, "finger_left": 400}
KV = {"joint1": 2.0, "joint2": 3.0, "joint3": 1.0, "finger_left": 20}


def urdf_text():
    doc = xacro.process_file(str(PKG / "urdf" / "arm3.urdf.xacro"),
                             mappings={"mesh_dir": "../arm3_description/meshes"})
    # Khối <mujoco> chỉ MuJoCo hiểu. discardvisual=false để giữ mesh đẹp cho hiển thị,
    # fusestatic=false để giữ base_link thành body riêng.
    text = doc.toxml()
    opts = '<mujoco><compiler discardvisual="false" fusestatic="false" strippath="false"/></mujoco>'
    return text.replace("</robot>", opts + "</robot>")


def build():
    urdf = HERE / "arm3.urdf"
    urdf.write_text(urdf_text(), encoding="utf-8")
    spec = mujoco.MjSpec.from_file(str(urdf))
    spec.option.timestep = 0.002
    spec.option.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST

    # --- quy ước group như mujoco_menagerie: 2 = visual, 3 = collision (viewer ẩn 3 mặc định)
    for g in spec.geoms:
        g.group = 2 if g.contype == 0 else 3
    # --- ngón kẹp là hình hộp -> dùng box khớp theo mesh: tiếp xúc phẳng, gắp chắc hơn mesh
    for name in ("left_finger_link", "right_finger_link"):
        for g in spec.body(name).geoms:
            if g.contype:
                g.type = mujoco.mjtGeom.mjGEOM_BOX

    # --- MuJoCo tự bỏ va chạm cha-con, TRỪ khi cha đứng yên với world (base_link) -> phải khai báo
    spec.add_exclude(name="base_turret", bodyname1="base_link", bodyname2="turret_link")

    # --- cảnh
    spec.add_texture(name="grid", type=mujoco.mjtTexture.mjTEXTURE_2D, width=300, height=300,
                     builtin=mujoco.mjtBuiltin.mjBUILTIN_CHECKER, rgb1=[.86, .88, .90], rgb2=[.78, .80, .83])
    spec.add_texture(name="sky", type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, width=256, height=1536,
                     builtin=mujoco.mjtBuiltin.mjBUILTIN_GRADIENT, rgb1=[1, 1, 1], rgb2=[.65, .75, .88])
    mat = spec.add_material(name="grid", texrepeat=[8, 8], texuniform=True)
    mat.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = "grid"
    w = spec.worldbody
    w.add_geom(name="floor", type=mujoco.mjtGeom.mjGEOM_PLANE, size=[1, 1, .05], material="grid")
    w.add_light(pos=[0.4, -0.6, 1.5], dir=[-0.2, 0.35, -1], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL)
    cube = w.add_body(name="cube", pos=[0.127, 0, 0.0151])
    cube.add_freejoint(name="cube_free")
    cube.add_geom(type=mujoco.mjtGeom.mjGEOM_BOX, size=[.012, .012, .015], mass=.02,
                  rgba=[.85, .2, .2, 1], friction=[1.0, .01, .0001], condim=4)

    # --- actuator vị trí (servo): lực = kp*(ctrl - q) - kv*qvel, bị chặn bởi effort của URDF
    for name in KP:
        j = spec.joint(name)
        a = spec.add_actuator(name=name, target=name, trntype=mujoco.mjtTrn.mjTRN_JOINT)
        a.set_to_position(kp=KP[name], kv=KV[name])
        a.ctrlrange, a.ctrllimited = list(j.range), True
        spec.add_sensor(name=name + "_pos", type=mujoco.mjtSensor.mjSENS_JOINTPOS,
                        objtype=mujoco.mjtObj.mjOBJ_JOINT, objname=name)
        j.armature = 0.005 if j.type == mujoco.mjtJoint.mjJNT_HINGE else 0.05

    # --- mimic: MuJoCo mới tự đổi <mimic> thành equality; bản cũ thì tự thêm
    if not any(e.name1 == "finger_right" for e in spec.equalities):
        e = spec.add_equality(type=mujoco.mjtEq.mjEQ_JOINT, name1="finger_right", name2="finger_left")
        e.data[:5] = [0, 1, 0, 0, 0]

    # --- điểm TCP giữa hai ngón, dùng cho IK và đối chiếu động học
    cad = yaml.safe_load((PKG / "config" / "cad.yaml").read_text(encoding="utf-8"))
    palm = cad["joints"]["finger_left"]["xyz"][2]
    spec.body("forearm_link").add_site(name="tcp", pos=[0, 0, palm + .035], size=[.004] * 3, rgba=[1, 0, 0, 1])

    model = spec.compile()
    q = {"joint1": 0, "joint2": 0, "joint3": math.radians(90), "finger_left": .015}
    qpos = model.qpos0.copy()
    for n, v in {**q, "finger_right": .015}.items():
        qpos[model.joint(n).qposadr[0]] = v
    spec.add_key(name="home", qpos=qpos, ctrl=[q[n] for n in KP])
    model = spec.compile()
    (HERE / "arm3.xml").write_text(spec.to_xml(), encoding="utf-8")
    return model


if __name__ == "__main__":
    m = build()
    print(f"arm3.xml: nbody={m.nbody} nq={m.nq} nu={m.nu} neq={m.neq} khối lượng tay={sum(m.body_mass[1:7]):.3f} kg")
