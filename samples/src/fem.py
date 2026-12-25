"""Dầm công-xôn thép, so với công thức sức bền -> samples/12-fem.FCStd. Cần CalculiX (ccx) và gmsh."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403
import ObjectsFem  # noqa: E402
from femmesh.gmshtools import GmshTools  # noqa: E402
from femtools import ccxtools  # noqa: E402

if os.environ.get("CCX"): App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/Ccx").SetString("ccxBinaryPath", os.environ["CCX"]); App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/Ccx").SetBool("UseStandardCcxLocation", False)
L, B, H, F, E = 100., 10., 10., 200., 210000.
doc = App.newDocument("fem"); box = doc.addObject("Part::Box", "dam"); box.Length, box.Width, box.Height = L, B, H; doc.recompute()
an = ObjectsFem.makeAnalysis(doc, "Analysis"); so = ObjectsFem.makeSolverCalculiXCcxTools(doc, "SolverCcxTools"); an.addObject(so); so.AnalysisType = "static"
mt = ObjectsFem.makeMaterialSolid(doc, "Thep"); m = mt.Material; m.update({"Name": "Thep", "YoungsModulus": "210000 MPa", "PoissonRatio": "0.30", "Density": "7850 kg/m^3"}); mt.Material = m; an.addObject(mt)
fx = ObjectsFem.makeConstraintFixed(doc, "Ngam"); fx.References = [(box, "Face1")]; an.addObject(fx)
fo = ObjectsFem.makeConstraintForce(doc, "Luc"); fo.References = [(box, "Face2")]; fo.Force = "%g N" % F; fo.Direction = (box, ["Edge1"]); fo.Reversed = True; an.addObject(fo)
ms = ObjectsFem.makeMeshGmsh(doc, "Luoi"); ms.Shape = box; ms.CharacteristicLengthMax = 4.; ms.ElementOrder = "2nd"; an.addObject(ms); doc.recompute()
er = GmshTools(ms).create_mesh(); log("  luoi: %d nut, %d phan tu" % (ms.FemMesh.NodeCount, ms.FemMesh.VolumeCount), er or "")
fe = ccxtools.FemToolsCcx(an, so); fe.update_objects(); fe.setup_working_dir(); fe.setup_ccx(); w = fe.check_prerequisites(); bad = 0
if w: log("  THIEU:", w); bad = 1
else:
    fe.purge_results(); fe.write_inp_file(); fe.ccx_run(); fe.load_results()
    rs = next(o for o in an.Group if o.isDerivedFrom("Fem::FemResultObject")); u = max(rs.DisplacementLengths); I = B * H ** 3 / 12; u0 = F * L ** 3 / (3 * E * I); vm = rs.vonMises
    mid = [abs(s) for (n, s) in zip(rs.NodeNumbers, vm) if abs(rs.Mesh.FemMesh.Nodes[n].x - 50) < 2.5]
    log("  chuyen vi: FEM %.4f mm, cong thuc PL3/3EI = %.4f mm (lech %.1f%%)" % (u, u0, 100 * (u / u0 - 1))); log("  ung suat giua dam: FEM %.1f MPa, cong thuc M*c/I = %.1f MPa; tai ngam FEM %.1f, cong thuc %.1f" % (max(mid), F * 50 * H / 2 / I, max(vm), F * L * H / 2 / I)); bad = abs(u / u0 - 1) > .03
bad += save(doc, "12-fem.FCStd"); log("KET QUA fem:", "OK" if not bad else "%d LOI" % bad)
