# CV plate as a PCB (FR4, black solder mask, white legends) for case v2 (2026-12-28): one piece (no seam), FLAT (no bosses):
# the jack board is screwed to the case and the 16 jack nuts clamp this plate onto it (Eurorack style). Holes from the case
# model (case/cvplaat_layout_print2.json, written by gen_solidcraft.py print2): jacks d6.2, LEDs d3.1, uni/bi slide switch
# slots 4.6 x 4.2; legends CV n / GATE n behind every jack in Avenir Next Condensed (as the printed plates). Order 2.0 mm
# thick: flush with the case top (rebate 2.0 deep). Run with KiCad's Python; gerbers with kicad-cli (see BESTELLEN_JLCPCB.md).
import os, sys, json, pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from boardlib import OX, OY
D = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(D, "..", "case", "cvplaat_layout_print2.json")))
SX0, Y0, SX1, Y1 = L["strip"]
W, H = SX1 - SX0, Y1 - Y0
bx = lambda X: X - SX0                     # board x (case X - plate start)
by = lambda Y: Y1 - Y                      # board y down = towards the player (rear edge at the top)
b = pcbnew.BOARD()
def seg(x1, y1, x2, y2, layer=pcbnew.Edge_Cuts):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I_MM(OX + x1, OY + y1)); s.SetEnd(pcbnew.VECTOR2I_MM(OX + x2, OY + y2)); s.SetLayer(layer); s.SetWidth(pcbnew.FromMM(0.1)); b.Add(s)
def arc(cx, cy, r, a1, a2):
    import math
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetCenter(pcbnew.VECTOR2I_MM(OX + cx, OY + cy)); s.SetStart(pcbnew.VECTOR2I_MM(OX + cx + r * math.cos(math.radians(a1)), OY + cy + r * math.sin(math.radians(a1))))
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(a2 - a1, pcbnew.DEGREES_T)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.1)); b.Add(s)
def rrect(cx, cy, w, h, r):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    seg(x0 + r, y0, x1 - r, y0); seg(x1, y0 + r, x1, y1 - r); seg(x1 - r, y1, x0 + r, y1); seg(x0, y1 - r, x0, y0 + r)
    arc(x1 - r, y0 + r, r, -90, 0); arc(x1 - r, y1 - r, r, 0, 90); arc(x0 + r, y1 - r, r, 90, 180); arc(x0 + r, y0 + r, r, 180, 270)
def circle(cx, cy, d):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_CIRCLE); s.SetCenter(pcbnew.VECTOR2I_MM(OX + cx, OY + cy))
    s.SetEnd(pcbnew.VECTOR2I_MM(OX + cx + d / 2, OY + cy)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.1)); b.Add(s)
FONT, TT_SIZE = "Avenir Next Condensed", 1.043      # as build_panel.py
def text(s_, x, y, cap):
    t = pcbnew.PCB_TEXT(b); t.SetText(s_); t.SetPosition(pcbnew.VECTOR2I_MM(OX + x, OY + y)); t.SetLayer(pcbnew.F_SilkS)
    t.SetUnresolvedFontName(FONT); t.ResolveFont(None); t.SetBold(True)
    t.SetTextSize(pcbnew.VECTOR2I_MM(cap * TT_SIZE, cap * TT_SIZE)); b.Add(t)
rrect(W / 2, H / 2, W, H, 0.5)                                       # outline (the case rebate is 0.2 larger all round)
for k, X in enumerate(L["gp_x"]):
    circle(bx(X), by(L["jack_y"]), 6.2)                               # Thonkiconn PJ398SM bushing (M6)
    circle(bx(X), by(L["led_y"]), 3.1)                                # 3 mm LED
    text(("CV %d" if k % 2 == 0 else "GATE %d") % (k // 2 + 1), bx(X), by(L["jack_y"] + 9.0), 2.5)
for X in L["switch_x"]:
    rrect(bx(X), by(L["led_y"]), 4.6, 4.2, 0.5)                      # uni / bi slide switch knob slot
b.GetDesignSettings().m_CopperEdgeClearance = pcbnew.FromMM(0.5)
b.Save(os.path.join(D, "cvplate.kicad_pcb"))
print("CV plate %.1f x %.1f mm, %d jacks, %d LEDs, %d switch slots" % (W, H, len(L["gp_x"]), len(L["gp_x"]), len(L["switch_x"])))
