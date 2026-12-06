# CV jack board (branch io-board): 16x 3.5 mm jacks (QingPu WQP-518MA black, the PJ398SM footprint) in one row under the
# black FR4 CV strip on top of the case, each one straight behind its GP key: GP1 = CV1, GP2 = Gate1, GP3 = CV2 ...
# Strip + this board are one module, independent of the case material: 5 M3 standoffs (length = jack depth) from this
# board up to the strip (left of jack 1, the 3 gaps between the groups, right of jack 16), the jack nuts clamp the strip
# too; only the strip's end tabs are screwed to the case. The board reaches left under the case top for the 2x13 ribbon
# header (bottom side, to the CV board J4). Positions from ../case/cv_layout.json. Board coordinates: x from the left end (case X - XL), y from the
# rear edge (case Y = strip Y1 - 0.5). Run with KiCad's Python (../route.sh cvjack).
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import pcbnew
from boardlib import Board, OX, OY

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "cvjack.kicad_pcb")
CVL = json.load(open(os.path.join(D, "..", "case", "cv_layout.json")))
SX0, SY0, SX1, SY1 = CVL["strip"]
XL, XR = CVL["jack_board_x"]                     # board X range in the case (gen_solidcraft.py "CV jack PCB")
YR, YF = SY1 - 0.5, SY0 + 0.5                    # rear / front edge in the case
W, H = round(XR - XL, 3), round(YR - YF, 3)
B = Board(W, H)
P = B.place
def V(x, y): return pcbnew.VECTOR2I_MM(OX + x, OY + y)
JY = round(YR - CVL["jack_y"], 3)                # jack bushing centre line on the board

# footprint origin = sleeve pad; the bushing centre is 6.48 mm from it along the footprint's y axis. Rotated 90 deg the
# pads run along x (sleeve on the left), so the bushing sits at origin + (6.48, 0).
for k, gx in enumerate(CVL["gp_x"]):
    ch = k // 2 + 1
    net = ("CV%d" if k % 2 == 0 else "GATE%d") % ch
    f = P("Connector_Audio", "Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles", "J%d" % (k + 1), 0, 0, rot=90,
          value=("CV%d" if k % 2 == 0 else "Gate%d") % ch, padnets={"T": net, "S": "GND"})
    # rotation direction check: move the footprint so that the bushing (fab circle centre) lands on the GP column
    circ = [g for g in f.GraphicalItems() if g.GetLayer() == pcbnew.F_Fab and isinstance(g, pcbnew.PCB_SHAPE) and g.GetShape() == pcbnew.SHAPE_T_CIRCLE]
    c = circ[0].GetCenter()
    tgt = V(gx - XL, JY)
    f.Move(pcbnew.VECTOR2I(tgt.x - c.x, tgt.y - c.y))

# ribbon header on the bottom side, pointing down; same pinout as cv/build_cv.py J4
j = {}
for k in range(1, 9):
    j[str(2 * k - 1)] = "CV%d" % k; j[str(2 * k)] = "GND"
for g in range(1, 9):
    j[str(16 + g)] = "GATE%d" % g
j["25"] = j["26"] = "GND"
f = P("Connector_IDC", "IDC-Header_2x13_P2.54mm_Vertical", "J17", 0, 0, rot=90, back=True, padnets=j, value="CV/GATE < CV BOARD J4")
bb = f.GetCourtyard(pcbnew.B_CrtYd).BBox(); c = bb.Centre()
tgt = V(4.5 + bb.GetWidth() / 2e6, JY)        # ends 3.5 mm before the first standoff's keep-out
f.Move(pcbnew.VECTOR2I(tgt.x - c.x, tgt.y - c.y))
for i, sx in enumerate(CVL["jack_standoffs_x"]):     # M3 standoffs to the strip (module)
    P("MountingHole", "MountingHole_3.2mm_M3", "H%d" % (i + 1), round(sx - XL, 3), JY, value="M3 > strip")
    B.keepout(round(sx - XL, 3), JY, 3.5, 3.5, nofill=True, round_=True)

s = pcbnew.PCB_TEXT(B.b); s.SetText("SEQ4 CV JACKS - CV1 GATE1 ... CV8 GATE8"); s.SetLayer(pcbnew.B_SilkS)
s.SetPosition(V(28.0, H - 1.6)); s.SetTextSize(pcbnew.VECTOR2I_MM(0.8, 0.8)); s.SetTextThickness(pcbnew.FromMM(0.12))
s.SetMirrored(True); B.b.Add(s)
ds = B.b.GetDesignSettings(); ds.m_TrackMinWidth = pcbnew.FromMM(0.127)
B.save(OUT)
print("board %.1f x %.1f, jack line y %.2f" % (W, H, JY))

pro = json.load(open(os.path.join(D, "..", "core", "core.kicad_pro")))
cls = lambda n, w, cl, vd, vdr: {"clearance": cl, "name": n, "pcb_color": "rgba(0, 0, 0, 0.000)", "priority": -1,
                                 "schematic_color": "rgba(0, 0, 0, 0.000)", "track_width": w, "tuning_profile": "",
                                 "via_diameter": vd, "via_drill": vdr}
pro["net_settings"]["classes"] = [cls("Default", 0.25, 0.2, 0.6, 0.3), cls("GND", 0.5, 0.2, 0.8, 0.4)]
pro["net_settings"]["netclass_patterns"] = [{"netclass": "GND", "pattern": "GND"}]
pro["meta"]["filename"] = "cvjack.kicad_pro"
json.dump(pro, open(os.path.join(D, "cvjack.kicad_pro"), "w"), indent=2)
