# CV jack board (branch io-board): 16x 3.5 mm jacks (QingPu WQP-518MA black, the PJ398SM footprint) in one row under the
# black FR4 CV strip on top of the case, each one straight behind its GP key: GP1 = CV1, GP2 = Gate1, GP3 = CV2 ...
# In front of the jacks (player side) a row with a 3 mm LED per jack and, between the CV and gate LED, the uni/bipolar
# slide switch of that CV (Same Sky SLW-111629-7A-D: knob top 12.5 mm above the board = flush with the strip top).
#   CV LED: 2-lead red/green bicolour from the jack node through 4.7k (positive = green, negative = red; < 1.3 mA,
#           inside the CV board's feedback loop, so no pitch error).
#   Switch: slides left/right; common = CVk_BIP (CV board, 29.4k to the op-amp's -in); knob left = VREF10 = bipolar
#           -5.2..+5.5 V, knob right = GND = unipolar 0..10.7 V. Both poles in parallel.
#   Gate LED: yellow, driven by 74HC14 (input through 10k: survives a CV / +-12 V patched into the gate jack) (Schmitt: the gate edges are slowed to ~1 us by the CV board's 1 nF) with a
#           pulse stretcher, so a 1 ms trigger still shows for ~35 ms: GATE -> inv1 -> diode + 220R discharge 100 nF,
#           470k recharges it -> inv2 -> 1k -> LED.
# Strip + this board are one module, independent of the case material: 5 M3 standoffs (length = jack depth) from this
# board up to the strip (left of jack 1, the 3 gaps between the groups, right of jack 16), the jack nuts clamp the strip
# too; only the strip's end tabs are screwed to the case. All SMD parts on the bottom side; the top only carries the
# jacks, LEDs and switches. The board reaches left under the case top for the 2x20 ribbon header (bottom side, to the
# CV board J4). Positions from ../case/cv_layout.json. Board coordinates: x from the left end (case X - XL), y from the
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
def bx(x): return round(x - XL, 3)               # case X -> board x
JY = round(YR - CVL["jack_y"], 3)                # jack bushing centre line on the board
LY = round(YR - CVL["led_y"], 3)                 # LED / switch row (front)
R0603, C0603 = ("Resistor_SMD", "R_0603_1608Metric"), ("Capacitor_SMD", "C_0603_1608Metric")
cnt = {}
def nref(p):
    cnt[p] = cnt.get(p, 0) + 1
    return "%s%d" % (p, cnt[p])
def R(x, y, a, b, val, rot=90):
    return P(*R0603, nref("R"), x, y, rot=rot, back=True, padnets={"1": a, "2": b}, value=val)
def C(x, y, a, b, val, rot=90):
    return P(*C0603, nref("C"), x, y, rot=rot, back=True, padnets={"1": a, "2": b}, value=val)
def centre_on(f, x, y, layer=pcbnew.F_CrtYd):
    c = f.GetCourtyard(layer).BBox().Centre()
    f.Move(pcbnew.VECTOR2I(V(x, y).x - c.x, V(x, y).y - c.y))

# ---- jacks: footprint origin = sleeve pad; moved so that the bushing (fab circle centre) lands on the GP column ----
GX = [bx(x) for x in CVL["gp_x"]]
for k, gx in enumerate(GX):
    ch = k // 2 + 1
    net = ("CV%d" if k % 2 == 0 else "GATE%d") % ch
    f = P("Connector_Audio", "Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles", "J%d" % (k + 1), 0, 0, rot=90,
          value=("CV%d" if k % 2 == 0 else "Gate%d") % ch, padnets={"T": net, "S": "GND"})
    circ = [g for g in f.GraphicalItems() if g.GetLayer() == pcbnew.F_Fab and isinstance(g, pcbnew.PCB_SHAPE) and g.GetShape() == pcbnew.SHAPE_T_CIRCLE]
    c = circ[0].GetCenter(); tgt = V(gx, JY)
    f.Move(pcbnew.VECTOR2I(tgt.x - c.x, tgt.y - c.y))

# ---- CV row: bicolour LED (pad 1 = the lead that lights green when positive - check with a 3 V cell) + uni/bi switch ----
for ch in range(1, 9):
    xc, xg = GX[2 * ch - 2], GX[2 * ch - 1]
    P("LED_THT", "LED_D3.0mm", "D%d" % ch, 0, 0, value="bicolour R/G", padnets={"1": "CV%d_LED" % ch, "2": "GND"})
    centre_on(B.b.FindFootprintByReference("D%d" % ch), xc, LY)
    R(xc - 3.2, LY, "CV%d" % ch, "CV%d_LED" % ch, "4.7k")
    sx = bx(CVL["switch_x"][ch - 1])
    f = P("seq4oled", "SW_SameSky_SLW-111629-7A-D", "SW%d" % ch, sx, LY, rot=0, value="UNI/BI %d" % ch,
          padnets={"1": "VREF10", "4": "VREF10", "2": "CV%d_BIP" % ch, "5": "CV%d_BIP" % ch, "3": "GND", "6": "GND", "MP": "GND"})
    # the knob towards pins 1/4 (VREF10 = bipolar) = to the left (small x)
    assert [p for p in f.Pads() if p.GetNumber() == "1"][0].GetPosition().x < V(sx, LY).x

# ---- gate row: yellow LED, 74HC14 + pulse stretcher (bottom side) ----
# 74HC14 SOIC-14: nA in / nY out: 1->2, 3->4, 5->6, 13->12, 11->10, 9->8; 7 GND, 14 VCC
INV = [("1", "2"), ("3", "4"), ("5", "6"), ("13", "12"), ("11", "10"), ("9", "8")]
CHIPS = {"U1": (1, 2, 3), "U2": (4, 5), "U3": (6, 7, 8)}
gaps = CVL["jack_standoffs_x"][1:4]                 # the 3 group gaps: one 74HC14 in each
for (u, gates), gxc in zip(CHIPS.items(), gaps):
    pn = {"7": "GND", "14": "+5V"}
    for i, g in enumerate(gates):
        a1, y1 = INV[2 * i]; a2, y2 = INV[2 * i + 1]
        pn.update({a1: "G%d_IN" % g, y1: "G%d_INV" % g, a2: "G%d_X" % g, y2: "G%d_DRV" % g})
    for i in range(2 * len(gates), 6):              # unused inverters: input to GND
        pn[INV[i][0]] = "GND"
    P("Package_SO", "SOIC-14_3.9x8.7mm_P1.27mm", u, bx(gxc), LY - 1.0, back=True, value="74HC14", padnets=pn)
    C(bx(gxc) + 5.0, LY - 1.0, "+5V", "GND", "100nF")
for g in range(1, 9):
    xg = GX[2 * g - 1]
    P("LED_THT", "LED_D3.0mm", "D%d" % (8 + g), 0, 0, value="yellow", padnets={"1": "GND", "2": "G%d_LED" % g})
    centre_on(B.b.FindFootprintByReference("D%d" % (8 + g)), xg, LY)
    x0 = xg + 3.4
    P("Diode_SMD", "D_SOD-123", "D%d" % (16 + g), x0 + 1.2, LY - 4.6, rot=0, back=True, value="1N4148W",
      padnets={"1": "G%d_D" % g, "2": "G%d_X" % g})                    # 1 = cathode
    R(x0, LY - 1.4, "G%d_D" % g, "G%d_INV" % g, "220")
    R(x0 + 4.0, LY - 1.4, "GATE%d" % g, "G%d_IN" % g, "10k")          # input protection: a CV or +-12 V patched into a gate jack
    R(x0 + 2.0, LY - 1.4, "+5V", "G%d_X" % g, "470k")
    C(x0, LY + 2.2, "G%d_X" % g, "GND", "100nF")
    R(x0 + 2.0, LY + 2.2, "G%d_DRV" % g, "G%d_LED" % g, "1k")

# ---- ribbon header (bottom side, pointing down): same 2x20 pinout as cv/build_cv.py J4 ----
j = {}
for k in range(1, 9):
    j[str(2 * k - 1)] = "CV%d" % k; j[str(2 * k)] = "GND"
    j[str(16 + k)] = "GATE%d" % k
    j[str(25 + k)] = "CV%d_BIP" % k
j.update({"25": "GND", "34": "GND", "35": "VREF10", "36": "GND", "37": "+5V", "38": "GND", "39": "+5V", "40": "GND"})
f = P("Connector_IDC", "IDC-Header_2x20_P2.54mm_Vertical", "J17", 0, 0, rot=90, back=True, padnets=j, value="CV/GATE < CV BOARD J4")
bb = f.GetCourtyard(pcbnew.B_CrtYd).BBox(); c = bb.Centre()
tgt = V(2.5 + bb.GetWidth() / 2e6, JY + 1.5)
f.Move(pcbnew.VECTOR2I(tgt.x - c.x, tgt.y - c.y))
C(5.0, H - 2.5, "+5V", "GND", "10uF", rot=0).SetValue("10uF")
for i, sx in enumerate(CVL["jack_standoffs_x"]):     # M3 standoffs to the strip (module)
    P("MountingHole", "MountingHole_3.2mm_M3", "H%d" % (i + 1), bx(sx), JY, value="M3 > strip")
    B.keepout(bx(sx), JY, 3.5, 3.5, nofill=True, round_=True)

s = pcbnew.PCB_TEXT(B.b); s.SetText("SEQ4 CV JACKS - CV1 GATE1 ... CV8 GATE8"); s.SetLayer(pcbnew.B_SilkS)
s.SetPosition(V(40.0, H - 1.6)); s.SetTextSize(pcbnew.VECTOR2I_MM(0.8, 0.8)); s.SetTextThickness(pcbnew.FromMM(0.12))
s.SetMirrored(True); B.b.Add(s)
for f_ in B.b.GetFootprints():                      # boardlib puts 0603 references on B_Fab before the flip -> back to B_Fab
    if f_.IsFlipped() and f_.Reference().GetLayer() == pcbnew.F_Fab: f_.Reference().SetLayer(pcbnew.B_Fab)
    if (f_.GetReference().startswith("D") and f_.GetValue() != "1N4148W") or f_.GetReference().startswith("SW"):   # LED / switch GND: solid
        for p in f_.Pads():
            if p.GetNetname() == "GND": p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
ds = B.b.GetDesignSettings(); ds.m_TrackMinWidth = pcbnew.FromMM(0.127)
B.save(OUT)
print("board %.1f x %.1f, jack line y %.2f, LED line y %.2f" % (W, H, JY, LY))

pro = json.load(open(os.path.join(D, "..", "core", "core.kicad_pro")))
cls = lambda n, w, cl, vd, vdr: {"clearance": cl, "name": n, "pcb_color": "rgba(0, 0, 0, 0.000)", "priority": -1,
                                 "schematic_color": "rgba(0, 0, 0, 0.000)", "track_width": w, "tuning_profile": "",
                                 "via_diameter": vd, "via_drill": vdr}
pro["net_settings"]["classes"] = [cls("Default", 0.25, 0.2, 0.6, 0.3), cls("GND", 0.5, 0.2, 0.8, 0.4)]
pro["net_settings"]["netclass_patterns"] = [{"netclass": "GND", "pattern": "GND"}]
pro["meta"]["filename"] = "cvjack.kicad_pro"
json.dump(pro, open(os.path.join(D, "cvjack.kicad_pro"), "w"), indent=2)
