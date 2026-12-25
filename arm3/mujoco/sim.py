"""Mô phỏng arm3 trong MuJoCo và nối trực tiếp với FreeCAD qua UDP (JSON, rad/m).

  python build_mjcf.py                 # một lần, sau mỗi lần export từ FreeCAD
  python sim.py                        # mở viewer, nhận lệnh từ slider FreeCAD
  python sim.py --pick                 # tay tự gắp khối đỏ, FreeCAD xem theo
  python sim.py --headless --seconds 8 # không cần màn hình

  FreeCAD -> MuJoCo : 127.0.0.1:9870  {"q": {...}}  = góc đặt cho servo
  MuJoCo -> FreeCAD : 127.0.0.1:9871  {"q": {...}}  = góc thực tế sau vật lý
"""
import argparse
import json
import math
import socket
import time
from pathlib import Path

import mujoco
import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
CTRL_PORT, STATE_PORT = 9870, 9871

# Kích thước lấy từ CAD: đổi bản vẽ -> export lại -> IK tự đúng theo
J = yaml.safe_load((HERE.parent / "arm3_description/config/cad.yaml").read_text(encoding="utf-8"))["joints"]
TCP = 0.035  # từ lòng bàn kẹp tới điểm gắp
Z_SHOULDER = J["joint1"]["xyz"][2] + J["joint2"]["xyz"][2]
L1 = J["joint3"]["xyz"][2]
L2 = J["finger_left"]["xyz"][2] + TCP


class Bridge:
    def __init__(self, model):
        self.model = model
        self.names = [model.actuator(i).name for i in range(model.nu)]
        self.adr = [model.joint(n).qposadr[0] for n in self.names]
        self.rx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.rx.bind(("127.0.0.1", CTRL_PORT))
        self.rx.setblocking(False)
        self.tx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def receive(self, data):
        """Đọc hết hàng đợi, chỉ dùng gói mới nhất; kẹp trong ctrlrange."""
        msg = None
        while True:
            try:
                msg = self.rx.recv(4096)
            except BlockingIOError:
                break
        if msg:
            q = json.loads(msg)["q"]
            for i, n in enumerate(self.names):
                if n in q:
                    data.ctrl[i] = np.clip(float(q[n]), *self.model.actuator_ctrlrange[i])

    def send(self, data):
        q = {n: float(data.qpos[a]) for n, a in zip(self.names, self.adr)}
        self.tx.sendto(json.dumps({"q": q}).encode(), ("127.0.0.1", STATE_PORT))


def ik(x, y, z):
    """IK giải tích đưa TCP tới (x, y, z), nghiệm khuỷu hướng lên (định lý cos)."""
    r, h = math.hypot(x, y), z - Z_SHOULDER
    c3 = (r * r + h * h - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    if abs(c3) > 1:
        raise ValueError(f"Ngoài tầm với: ({x}, {y}, {z})")
    q3 = math.acos(c3)
    q2 = math.atan2(r, h) - math.atan2(L2 * math.sin(q3), L1 + L2 * c3)
    return [math.atan2(y, x), q2, q3]


def pick_plan():
    """(thời điểm, [q1, q2, q3, độ mở ngón]) - tay 3 khớp nên hạ xuống theo cung tròn quanh vai."""
    grasp = ik(0.127, 0, 0.015)
    above = [grasp[0], grasp[1] - 0.45, grasp[2]]
    turn = [math.radians(90), above[1], above[2]]
    place = [turn[0], grasp[1], grasp[2]]
    return [(0.0, above + [.018]), (1.5, grasp + [.018]), (2.5, grasp + [.002]), (3.5, above + [.002]),
            (5.0, turn + [.002]), (6.5, place + [.002]), (7.2, place + [.018]), (8.2, turn + [.018])]


def interpolate(plan, t):
    ts = [p[0] for p in plan]
    return [np.interp(t, ts, [p[1][k] for p in plan]) for k in range(4)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--headless", action="store_true")
    ap.add_argument("--pick", action="store_true")
    ap.add_argument("--seconds", type=float, default=math.inf)
    a = ap.parse_args()

    model = mujoco.MjModel.from_xml_path(str(HERE / "arm3.xml"))
    data = mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(model, data, model.key("home").id)
    bridge, plan = Bridge(model), pick_plan()
    per_frame = round(1 / 60 / model.opt.timestep)

    def frame():
        bridge.receive(data)
        for _ in range(per_frame):
            if a.pick:
                data.ctrl[:] = interpolate(plan, data.time - 1.0)
            mujoco.mj_step(model, data)
        bridge.send(data)

    def loop(alive, sync):
        start = time.perf_counter()
        while alive() and data.time < a.seconds:
            frame()
            sync()
            time.sleep(max(0, data.time - (time.perf_counter() - start)))

    if a.headless:
        loop(lambda: True, lambda: None)
    else:
        from mujoco import viewer
        with viewer.launch_passive(model, data) as v:
            loop(v.is_running, v.sync)
    names = bridge.names
    print("q cuối:", {n: round(float(data.qpos[i]), 4) for n, i in zip(names, bridge.adr)})
    print("vị trí khối:", data.body("cube").xpos.round(3))


if __name__ == "__main__":
    main()
