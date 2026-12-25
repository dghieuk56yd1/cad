"""Phay tấm: biên dạng + hốc + khoan -> samples/13-cam.FCStd và G-code 13-cam.ngc"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403
import Path  # noqa: E402
import Path.Main.Job as Job  # noqa: E402
import Path.Op.Drilling as Drilling  # noqa: E402
import Path.Op.PocketShape as Pocket  # noqa: E402
import Path.Op.Profile as Profile  # noqa: E402
import Path.Tool.Controller as TC  # noqa: E402
from Path.Post.Processor import PostProcessorFactory  # noqa: E402
from Path.Tool.toolbit import ToolBit  # noqa: E402

doc = App.newDocument("cam"); b = body(doc, "tam")
s = sketch(b, "tam_sk"); rect(s, 80, 50); feat(b, "Pad", "khoi", s, Length=10)
s = sketch(b, "hoc_sk", z=10); rect(s, 40, 20); feat(b, "Pocket", "hoc", s, Length=5)
s = sketch(b, "lo_sk", z=10); [circle(s, x * 32, y * 18, 5) for x in (1, -1) for y in (1, -1)]; feat(b, "Pocket", "lo", s, Type="ThroughAll"); doc.recompute()
job = Job.Create("Job", [b], None); model = job.Model.Group[0]; doc.recompute()
if App.GuiUp:
    import Path.Main.Gui.Job as JG; job.ViewObject.Proxy = JG.ViewProvider(job.ViewObject)
t1 = job.Tools.Group[0]; log("  dao mac dinh:", t1.Label, getattr(t1.Tool, "Diameter", "?")); t1.HorizFeed, t1.VertFeed, t1.SpindleSpeed = "600 mm/min", "200 mm/min", 12000


def op(mod, name, tc, base=None):
    o = mod.Create(name, None, job); o.ToolController = tc
    if o not in job.Operations.Group: job.Proxy.addOperation(o)
    if base is not None: o.Base = base
    return o


sh = model.Shape
z = lambda v: [("Face%d" % (i + 1)) for i, f in enumerate(sh.Faces) if abs(f.BoundBox.ZMax - v) < 1e-6 and f.BoundBox.ZLength < 1e-6]  # noqa: E731
holes = ["Face%d" % (i + 1) for i, f in enumerate(sh.Faces) if "Cylinder" in f.Surface.TypeId]
o1 = op(Pocket, "Hoc", t1, [(model, tuple(z(5)))]); o1.StepDown = 2.5
o2 = op(Drilling, "Khoan_4_lo", t1, [(model, tuple(holes))])
o3 = op(Profile, "Bien_dang", t1); o3.StepDown = 3.
# thêm mũi khoan sau cùng: bản 1.1 lỗi nếu tạo nguyên công khi Job đã có 2 dao mà không có giao diện
bit = ToolBit.from_shape_id("drill.fcstd"); tool = bit.attach_to_doc(doc); tool.Diameter = "5 mm"; t2 = TC.Create("TC: Mui khoan 5", tool, 2); job.Proxy.addToolController(t2); t2.VertFeed, t2.SpindleSpeed = "100 mm/min", 3000
o2.ToolController = t2
doc.recompute(); bad = 0
for o in (o1, o2, o3):
    P = [c.Parameters for c in o.Path.Commands if c.Name in ("G1", "G2", "G3", "G01", "G02", "G03", "G81", "G83", "G73")]; bb = o.Path.BoundBox
    zs = [p["Z"] for p in P if "Z" in p]; log("  %-12s lenh=%d Z sau nhat=%.2f  X %.2f..%.2f" % (o.Name, len(o.Path.Commands), min(zs), bb.XMin, bb.XMax)); bad += not P
names = job.getEnumerationsOfProperty("PostProcessor") or []; pp = next(n for n in ("linuxcnc", "linuxcnc_legacy", "generic") if n in names); log("  post co san:", names); job.PostProcessor = pp
if hasattr(job, "PostProcessorArgs"): job.PostProcessorArgs = "--no-show-editor"
post = PostProcessorFactory.get_post_processor(job, pp)
res = post.export(); g = "\n".join(x[1] if isinstance(x, (tuple, list)) else str(x) for x in res)
xy = [float(m) for m in re.findall(r"X(-?[\d.]+)", g)]; z_ = [float(m) for m in re.findall(r"Z(-?[\d.]+)", g)]
log("  G-code %d dong, X %.2f..%.2f, Z thap nhat %.2f, doi dao: %s" % (g.count("\n"), min(xy), max(xy), min(z_), re.findall(r"T\d+", g))); bad += abs(max(xy) - 42.5) > .01
out = os.environ.get("SAMPLES_OUT", ROOT); open(os.path.join(out, "13-cam.ngc"), "w").write(g)
bad += save(doc, "13-cam.FCStd"); log("KET QUA cam:", "OK" if not bad else "%d LOI" % bad)
