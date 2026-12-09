# Rear connector plate and CV strip: black FR4 panels from JLCPCB (black solder mask, white legends, no copper), built
# from the case model's numbers (../case/rear_layout.json, ../case/cv_layout.json written by gen_solidcraft.py).
#   rear.kicad_pcb  - 2.0 mm (also the drawing for a metal rear panel), seen from OUTSIDE (behind the case: case X runs right -> left), inside the rear wall,
#                     screwed to the wall from the inside (M3 pan heads); every connector passes through its hole.
#   strip.kicad_pcb - 2.0 mm, seen from above (player at the bottom edge); jacks (6.2), LEDs (3.1), uni/bi switch slots,
#                     5 M3 holes to the jack board standoffs and 2 x 2 M2 holes in the end tabs: COUNTERSINK all of
#                     them (JLCPCB option "countersunk holes", 90 deg: M3 head d 6.0, M2 head d 3.8).
# Run with KiCad's Python; verify_rear_strip.py checks the result against the json files and the jack board.
import json, os, sys, pcbnew
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, ".."))
from boardlib import OX, OY, set_paper
RL = json.load(open(os.path.join(D, "..", "case", "rear_layout.json")))
CL = json.load(open(os.path.join(D, "..", "case", "cv_layout.json")))

def seg(b, x1, y1, x2, y2, layer=pcbnew.Edge_Cuts, w=0.1):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I_MM(OX + x1, OY + y1)); s.SetEnd(pcbnew.VECTOR2I_MM(OX + x2, OY + y2))
    s.SetLayer(layer); s.SetWidth(pcbnew.FromMM(w)); b.Add(s)
def arc(b, cx, cy, r, a1, a2, layer=pcbnew.Edge_Cuts, w=0.1):
    import math
    p = lambda a: pcbnew.VECTOR2I_MM(OX + cx + r * math.cos(math.radians(a)), OY + cy + r * math.sin(math.radians(a)))
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(p(a1), p((a1 + a2) / 2), p(a2))
    s.SetLayer(layer); s.SetWidth(pcbnew.FromMM(w)); b.Add(s)
def rrect(b, cx, cy, w, h, r):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    seg(b, x0 + r, y0, x1 - r, y0); seg(b, x1, y0 + r, x1, y1 - r); seg(b, x1 - r, y1, x0 + r, y1); seg(b, x0, y1 - r, x0, y0 + r)
    arc(b, x1 - r, y0 + r, r, 270, 360); arc(b, x1 - r, y1 - r, r, 0, 90); arc(b, x0 + r, y1 - r, r, 90, 180); arc(b, x0 + r, y0 + r, r, 180, 270)
def rect(b, x0, y0, x1, y1):
    seg(b, x0, y0, x1, y0); seg(b, x1, y0, x1, y1); seg(b, x1, y1, x0, y1); seg(b, x0, y1, x0, y0)
def circle(b, cx, cy, d):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_CIRCLE)
    s.SetCenter(pcbnew.VECTOR2I_MM(OX + cx, OY + cy)); s.SetEnd(pcbnew.VECTOR2I_MM(OX + cx + d / 2, OY + cy))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.1)); s.SetFilled(False); b.Add(s)
def text(b, s, x, y, h=1.6, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(pcbnew.VECTOR2I_MM(OX + x, OY + y)); t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I_MM(h, h)); t.SetTextThickness(pcbnew.FromMM(h * 0.16)); b.Add(t)
def finish(b, name, thick):
    ds = b.GetDesignSettings(); ds.SetBoardThickness(pcbnew.FromMM(thick))
    path = os.path.join(D, name + ".kicad_pcb"); b.Save(path); set_paper(path, "A3")
    return path

# ================================ rear plate ================================
X0, Z0, X1, Z1 = RL["rear_plate"]
R = pcbnew.BOARD()
bx = lambda x: X1 - x                              # seen from outside: high case X on the left
by = lambda z: Z1 - z
rect(R, 0, 0, X1 - X0, Z1 - Z0)
LABEL = {"Power": "POWER", "DC 12V": "12V DC", "USB": "USB", "SD": "SD CARD", "USBH1": "HOST 1", "USBH2": "HOST 2", "USBH3": "HOST 3", "USBH4": "HOST 4", "IN4 PWR": "IN 4 / BLM", "OUT4 BLM": "OUT 4 / BLM",
         "Footswitch": "FOOTSW.", "Reset": "RESET", "LED MIDI out": "OUT", "LED MIDI in": "IN", "LED Beat": "BEAT", "LED Power": "PWR"}
for it in RL["items"]:
    x, z, h = bx(it["x"]), by(it["z"]), it["hole"]
    if "d" in h:
        circle(R, x, z, h["d"]); top = z - h["d"] / 2
    else:
        r = 0.5 if min(h["w"], h["h"]) < 6 else 1.0
        rrect(R, x, z, h["w"], h["h"], r); top = z - h["h"] / 2
    lab = LABEL.get(it["name"], it["name"].replace("IIC", "IIC ").replace("IN", "IN ").replace("OUT", "OUT ").replace("  ", " "))
    text(R, lab, x, top - 2.2, 1.5 if it["kind"] != "led" else 1.2)
for x, z in RL["rear_screws"]:
    circle(R, bx(x), by(z), 3.2)
p = finish(R, "rear", 2.0)
print("rear plate %.1f x %.1f mm, %d connector holes, %d M3" % (X1 - X0, Z1 - Z0, len(RL["items"]), len(RL["rear_screws"])))

# ================================ CV strip ================================
SX0, SY0, SX1, SY1 = CL["strip"]
S = pcbnew.BOARD()
sx = lambda x: x - SX0
sy = lambda y: SY1 - y                             # seen from above, player (front, small Y) at the bottom
rect(S, 0, 0, SX1 - SX0, SY1 - SY0)
JY, LY = sy(CL["jack_y"]), sy(CL["led_y"])
for k, gx in enumerate(CL["gp_x"]):
    x = sx(gx)
    circle(S, x, JY, 6.2)                          # WQP-518MA bushing (M6)
    circle(S, x, LY, 3.1)                          # 3 mm LED
    text(S, ("CV %d" if k % 2 == 0 else "GATE %d") % (k // 2 + 1), x, (JY + LY) / 2 + 0.6, 1.4)
for x in CL["switch_x"]:
    rrect(S, sx(x), LY, 4.6, 4.2, 0.5)             # SLW-111629-7A-D knob 2 x 3.8, travel 2.2 along X
    text(S, "±5V", sx(x) - 5.5, LY, 1.1); text(S, "10V", sx(x) + 5.5, LY, 1.1)
for x in CL["jack_standoffs_x"]:
    circle(S, sx(x), JY, 3.2)                      # M3 countersunk to the jack board standoffs
for x, y in CL["strip_screws"]:
    circle(S, sx(x), sy(y), 2.4)                   # M2 countersunk into the case
finish(S, "strip", 2.0)
print("CV strip %.1f x %.1f mm" % (SX1 - SX0, SY1 - SY0))
