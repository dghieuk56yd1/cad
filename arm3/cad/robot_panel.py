"""Bảng điều khiển khớp trong FreeCAD: kéo slider là robot chạy, nối 2 chiều với MuJoCo.

Mở arm3.FCStd, rồi Macro > Macros... > robot_panel.py > Execute.
Chỉ ghi vào VarSet "Q"; phần còn lại do expression của Placement lo.
"""
import json
import math
import os
import socket

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtWidgets

HERE = os.path.dirname(os.path.abspath(__file__))
CTRL_PORT, STATE_PORT = 9870, 9871  # khớp với mujoco/sim.py
STEPS = 1000


class RobotPanel(QtWidgets.QDockWidget):
    def __init__(self, doc):
        super().__init__("Robot: " + doc.Label, Gui.getMainWindow())
        self.setObjectName("RobotPanel")
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.doc_name, self.t, self.busy = doc.Name, 0.0, False
        with open(os.path.join(HERE, "robot.json"), encoding="utf-8") as fh:
            joints = json.load(fh)["joints"]
        self.joints = {n: j for n, j in joints.items() if "mimic" not in j}

        box = QtWidgets.QWidget()
        grid = QtWidgets.QGridLayout(box)
        self.sliders, self.labels = {}, {}
        for row, (name, j) in enumerate(self.joints.items()):
            s = QtWidgets.QSlider(QtCore.Qt.Horizontal)
            s.setRange(0, STEPS)
            s.valueChanged.connect(lambda v, n=name: self.on_slider(n, v))
            lab = QtWidgets.QLabel()
            lab.setMinimumWidth(70)
            grid.addWidget(QtWidgets.QLabel(name), row, 0)
            grid.addWidget(s, row, 1)
            grid.addWidget(lab, row, 2)
            self.sliders[name], self.labels[name] = s, lab

        self.mode = QtWidgets.QComboBox()
        self.mode.addItems(["Chỉ FreeCAD", "Gửi lệnh tới MuJoCo", "Đi theo MuJoCo"])
        self.anim = QtWidgets.QPushButton("Chạy thử")
        self.anim.setCheckable(True)
        home = QtWidgets.QPushButton("Về 0")
        home.clicked.connect(lambda: self.set_q({n: 0.0 for n in self.joints}))
        n = len(self.joints)
        grid.addWidget(self.mode, n, 0, 1, 3)
        grid.addWidget(self.anim, n + 1, 0, 1, 2)
        grid.addWidget(home, n + 1, 2)
        grid.setRowStretch(n + 2, 1)
        self.setWidget(box)

        self.tx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.rx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.rx.setblocking(False)
        try:
            self.rx.bind(("127.0.0.1", STATE_PORT))
        except OSError:
            App.Console.PrintError(f"Cổng {STATE_PORT} đang bận (FreeCAD khác đang mở panel?): "
                                   "không nhận được trạng thái từ MuJoCo\n")
        self.show_q(self.get_q())
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(33)

    # ------------------------------------------------------- đọc/ghi VarSet Q (độ, mm)
    @property
    def q(self):
        return App.getDocument(self.doc_name).Q

    def get_q(self):
        return {n: getattr(self.q, n).Value for n in self.joints}

    def set_q(self, values):
        doc = App.getDocument(self.doc_name)
        for n, v in values.items():
            j = self.joints[n]
            setattr(doc.Q, n, min(max(v, j["lower"]), j["upper"]))
        doc.recompute()
        self.show_q(self.get_q())

    def show_q(self, values):
        self.busy = True  # chặn vòng lặp slider -> Q -> slider
        for n, v in values.items():
            j = self.joints[n]
            self.sliders[n].setValue(round((v - j["lower"]) / (j["upper"] - j["lower"]) * STEPS))
            self.labels[n].setText(f"{v:.1f} " + ("mm" if j["type"] == "prismatic" else "°"))
        self.busy = False

    def on_slider(self, name, value):
        if not self.busy:
            j = self.joints[name]
            self.set_q({name: j["lower"] + value / STEPS * (j["upper"] - j["lower"])})

    # ------------------------------------------------------- vòng lặp 30 Hz
    def scale(self, name):  # đơn vị FreeCAD -> SI
        return 1e-3 if self.joints[name]["type"] == "prismatic" else math.pi / 180

    def tick(self):
        if self.doc_name not in App.listDocuments():
            self.close()
            return
        msg = None
        while True:  # luôn đọc hết hàng đợi để không bị trễ
            try:
                msg = self.rx.recv(4096)
            except OSError:
                break
        if self.mode.currentIndex() == 2:
            if msg:
                q = json.loads(msg)["q"]
                self.set_q({n: q[n] / self.scale(n) for n in self.joints if n in q})
            return
        if self.anim.isChecked():
            self.t += 0.033
            self.set_q({n: (j["lower"] + j["upper"]) / 2 + 0.35 * (j["upper"] - j["lower"])
                        * math.sin(self.t + i) for i, (n, j) in enumerate(self.joints.items())})
        if self.mode.currentIndex() == 1:
            q = {n: v * self.scale(n) for n, v in self.get_q().items()}
            self.tx.sendto(json.dumps({"q": q}).encode(), ("127.0.0.1", CTRL_PORT))

    def closeEvent(self, event):
        self.timer.stop()
        self.rx.close()
        self.tx.close()
        super().closeEvent(event)


def show():
    doc = App.ActiveDocument
    if not doc or not doc.getObject("Q"):
        doc = App.openDocument(os.path.join(HERE, "arm3.FCStd"))
    win = Gui.getMainWindow()
    for old in win.findChildren(QtWidgets.QDockWidget, "RobotPanel"):
        old.close()
        old.setObjectName("")
    panel = RobotPanel(doc)
    win.addDockWidget(QtCore.Qt.RightDockWidgetArea, panel)
    panel.show()
    return panel


panel = show()
