"""Bản vẽ kỹ thuật của mặt bích (bài 2) -> samples/10-techdraw.FCStd + PDF/SVG/DXF. Chạy trong giao diện FreeCAD."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403
import FreeCADGui as Gui  # noqa: E402
import TechDraw  # noqa: E402
import TechDrawGui  # noqa: E402
from PySide import QtWidgets  # noqa: E402

OUT = os.environ.get("SAMPLES_OUT", ROOT)
src = App.openDocument(os.path.join(OUT, "bai-ve", "02-mat-bich.FCStd"), True)
doc = App.newDocument("techdraw")
b = doc.addObject("Part::Feature", "mat_bich"); b.Shape = src.getObject("mat_bich").Shape; App.closeDocument(src.Name); App.setActiveDocument(doc.Name)
page = doc.addObject("TechDraw::DrawPage", "BanVe"); tpl = doc.addObject("TechDraw::DrawSVGTemplate", "Khung")
base = os.path.join(App.getResourceDir(), "Mod", "TechDraw", "Templates", "ISO"); tpl.Template = os.path.join(base, "A3_Landscape_TD.svg"); page.Template = tpl
Gui.activateWorkbench("TechDrawWorkbench"); page.ViewObject.show()


def wait(*views):
    """TechDraw tính nét khuất ở luồng nền: chờ tới khi view có cạnh."""
    import time
    doc.recompute(); t = time.time()
    while time.time() - t < 15 and not all(v.getVisibleEdges() for v in views): QtWidgets.QApplication.processEvents(); time.sleep(.02)


def view(kind, name, x, y, d, **p):
    v = doc.addObject("TechDraw::" + kind, name); page.addView(v)
    if "BaseView" not in p: v.Source = [b]
    for k, q in p.items(): setattr(v, k, q)
    v.ScaleType, v.Scale, v.X, v.Y = "Custom", p.get("Scale", 1.0), x, y
    if d: v.Direction = d
    return v


top = view("DrawViewPart", "HinhBang", 100, 185, V(0, 0, 1), XDirection=V(1, 0, 0)); wait(top)
sec = view("DrawViewSection", "MatCat_AA", 235, 185, None, BaseView=top, Source=[b], SectionSymbol="A", SectionNormal=V(0, -1, 0), SectionOrigin=V(0, 0, 20), Direction=V(0, -1, 0), XDirection=V(1, 0, 0)); sec.SectionDirection = "Down" if False else sec.SectionDirection
det = view("DrawViewDetail", "ChiTiet_B", 340, 190, None, BaseView=top, Source=[b], Scale=2.0, Reference="B", AnchorPoint=V(37.5, 0, 0), Radius=10.); det.Direction = V(0, 0, 1)
iso = view("DrawViewPart", "HinhChieuTruc", 330, 95, V(1, -1, 1), Scale=.8); wait(top, sec, iso)


def edge(v, test):
    for i, e in enumerate(v.getVisibleEdges()):
        if test(e): return "Edge%d" % i


def dim(kind, name, v, refs, x, y, fmt=None):
    d = doc.addObject("TechDraw::DrawViewDimension", name); d.Type = kind; d.References2D = [(v, r) for r in refs]; page.addView(d); d.X, d.Y = x, y
    if fmt: d.FormatSpec = fmt
    return d


rad = lambda r: lambda e: hasattr(e.Curve, "Radius") and abs(e.Curve.Radius - r) < .01  # noqa: E731
D = [dim("Diameter", "D_ngoai", top, [edge(top, rad(50))], 48, 48), dim("Diameter", "D_lo_truc", top, [edge(top, rad(15))], -45, 22), dim("Diameter", "D_bac_lo", top, [edge(top, rad(7.5))], -55, -45, "6x ⌀%.1f")]
ln = lambda L, vert: lambda e: abs(e.Length - L) < .01 and (e.BoundBox.XLength < 1e-6) == vert  # noqa: E731
eh = edge(sec, ln(12, True)); D.append(dim("DistanceY", "Cao_bich", sec, [eh], 62, -14)) if eh else log("  khong thay canh 12")
bb = [e.BoundBox for e in sec.getVisibleEdges()]; W = max(x.XMax for x in bb) - min(x.XMin for x in bb); H = max(x.YMax for x in bb) - min(x.YMin for x in bb)
try: h = TechDraw.makeExtentDim(sec, [], 1); page.addView(h) if h and h not in page.Views else None
except Exception as e: log("  extent", e)
bl = doc.addObject("TechDraw::DrawViewBalloon", "SoThuTu"); bl.SourceView = iso; bl.Text = "1"; bl.OriginX, bl.OriginY = 20, 10; page.addView(bl); bl.X, bl.Y = 45, 40
an = doc.addObject("TechDraw::DrawViewAnnotation", "GhiChu"); an.Text = ["Vật liệu: C45", "Vát mép 0.5x45°"]; page.addView(an); an.X, an.Y = 90, 70; an.TextSize = 5
wait(top, sec, iso, det)
txt = tpl.EditableTexts; keys = list(txt); log("  o chu trong khung:", keys[:12])
for k in keys:
    if "TITLE" in k.upper() and "SUB" not in k.upper(): txt[k] = "MẶT BÍCH"
tpl.EditableTexts = txt; doc.recompute()
got = {d.Name: round(d.getRawValue(), 3) for d in D}; log("  kich thuoc do duoc:", got, "mat cat %.2f x %.2f" % (W, H))
bad = sum(abs(got.get(k, 0) - v) > .01 for k, v in dict(D_ngoai=100, D_lo_truc=30, D_bac_lo=15, Cao_bich=12).items()) + (abs(W - 100) > .01) + (abs(H - 40) > .01)
bad += save(doc, "10-techdraw.FCStd")
TechDrawGui.exportPageAsPdf(page, os.path.join(OUT, "10-techdraw.pdf")); TechDrawGui.exportPageAsSvg(page, os.path.join(OUT, "10-techdraw.svg")); TechDraw.writeDXFPage(page, os.path.join(OUT, "10-techdraw.dxf"))
for e in ("pdf", "svg", "dxf"): log("  ", e, os.path.getsize(os.path.join(OUT, "10-techdraw." + e)), "byte")
log("KET QUA techdraw:", "OK" if not bad else "%d LOI" % bad)
