# Reads cvjack.kicad_pcb back: every pad against expected_nets.json; jack order CV1, Gate1, CV2 ... behind GP1-16 and
# the ribbon pinout identical to the CV board's J4 (cv/build_cv.py); per CV a bicolour LED from the jack node through
# 4.7k and the uni/bipolar switch (common = BIP, pins 1/4 = VREF10 on the left, 3/6 = GND); per gate a yellow LED behind
# a 74HC14 pulse stretcher; LEDs and switch knobs on the positions the case model cuts into the strip.
import json, os, sys, pcbnew
D = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.LoadBoard(os.path.join(D, "cvjack.kicad_pcb"))
exp = json.load(open(os.path.join(D, "expected_nets.json")))
got = {"%s.%s" % (f.GetReference(), p.GetNumber()): p.GetNetname() for f in b.GetFootprints() for p in f.Pads() if p.GetNumber()}
cvj = json.load(open(os.path.join(D, "..", "cv", "expected_nets.json")))
err = 0
def fail(*a):
    global err
    print(*a); err += 1
for k, v in exp.items():
    if got.get(k) != v: fail("MISMATCH", k, v, got.get(k))
gp = json.load(open(os.path.join(D, "..", "case", "cv_layout.json")))["gp_x"]
x0 = b.GetBoardEdgesBoundingBox().GetLeft() / 1e6 + 0.05     # edge bbox includes half the 0.1 mm line
for k in range(16):
    ref = "J%d" % (k + 1)
    want = ("CV%d" if k % 2 == 0 else "GATE%d") % (k // 2 + 1)
    if got[ref + ".T"] != want or got[ref + ".S"] != "GND": fail(ref, "tip/sleeve", got[ref + ".T"], got[ref + ".S"])
    f = b.FindFootprintByReference(ref)
    bush = (f.FindPadByNumber("S").GetPosition().x / 1e6 + 6.48) - x0 + json.load(open(os.path.join(D, '..', 'case', 'cv_layout.json')))['jack_board_x'][0]
    if abs(bush - gp[k]) > 0.01: fail(ref, "bushing at X %.2f, GP column %.2f" % (bush, gp[k]))
L = json.load(open(os.path.join(D, '..', 'case', 'cv_layout.json')))
yr = b.GetBoardEdgesBoundingBox().GetTop() / 1e6 + 0.05
def case_xy(f):                                     # courtyard centre -> case X, Y
    c = f.GetCourtyard(pcbnew.F_CrtYd).BBox().Centre()
    return c.x / 1e6 - x0 + L["jack_board_x"][0], (L["strip"][3] - 0.5) - (c.y / 1e6 - yr)
val = {f.GetReference(): f.GetValue() for f in b.GetFootprints()}
def two(r): return {got.get(r + ".1"), got.get(r + ".2")}
def part(prefix, a, b_, v): return [r for r in val if r.startswith(prefix) and two(r) == {a, b_} and val[r].split()[0] == v]
for ch in range(1, 9):
    d, sw = "D%d" % ch, "SW%d" % ch
    if (got[d + ".1"], got[d + ".2"]) != ("CV%d_LED" % ch, "GND") or not part("R", "CV%d" % ch, "CV%d_LED" % ch, "4.7k"): fail("CV LED", ch)
    sn = {"1": "VREF10", "4": "VREF10", "2": "CV%d_BIP" % ch, "5": "CV%d_BIP" % ch, "3": "GND", "6": "GND"}
    if any(got[sw + "." + k] != v for k, v in sn.items()): fail("switch", ch)
    f = b.FindFootprintByReference(sw)
    if not f.FindPadByNumber("1").GetPosition().x < f.FindPadByNumber("3").GetPosition().x: fail("switch", ch, "VREF10 side not left")
    x, y = case_xy(f)
    if abs(x - L["switch_x"][ch - 1]) > 0.05 or abs(y - L["led_y"]) > 0.05: fail("switch", ch, "at %.2f %.2f" % (x, y))
for k in range(16):
    f = b.FindFootprintByReference("D%d" % (k // 2 + 1 + (8 if k % 2 else 0)))
    x, y = case_xy(f)
    if abs(x - gp[k]) > 0.05 or abs(y - L["led_y"]) > 0.05: fail("LED of jack", k + 1, "at %.2f %.2f" % (x, y))
# gates: GATE -10k- G_IN -> inv -> G_INV -220R- G_D -diode(K=1)- G_X (470k to +5V, 100nF to GND) -> inv -> G_DRV -1k- G_LED -> LED -> GND
INV = {"1": "2", "3": "4", "5": "6", "13": "12", "11": "10", "9": "8"}
inv = {}
for u in ("U1", "U2", "U3"):
    if got[u + ".7"] != "GND" or got[u + ".14"] != "+5V" or val[u] != "74HC14": fail(u, "supply/type")
    for a, y_ in INV.items(): inv[got[u + "." + a]] = got[u + "." + y_]
for g in range(1, 9):
    d = "D%d" % (16 + g)
    ok = inv.get("G%d_IN" % g) == "G%d_INV" % g and part("R", "GATE%d" % g, "G%d_IN" % g, "10k") and inv.get("G%d_X" % g) == "G%d_DRV" % g and \
         (got[d + ".1"], got[d + ".2"]) == ("G%d_D" % g, "G%d_X" % g) and part("R", "G%d_D" % g, "G%d_INV" % g, "220") and \
         part("R", "+5V", "G%d_X" % g, "470k") and part("C", "G%d_X" % g, "GND", "100nF") and \
         part("R", "G%d_DRV" % g, "G%d_LED" % g, "1k") and (got["D%d.1" % (8 + g)], got["D%d.2" % (8 + g)]) == ("GND", "G%d_LED" % g)
    if not ok: fail("gate LED chain", g)
for pin in range(1, 41):
    if got.get("J17.%d" % pin) != cvj.get("J4.%d" % pin): fail("ribbon pin", pin, got.get("J17.%d" % pin), cvj.get("J4.%d" % pin))
print("checked", len(exp), "pads ->", "OK" if err == 0 else "%d ERRORS" % err)
sys.exit(1 if err else 0)
