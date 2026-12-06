# Reads cvjack.kicad_pcb back: every pad against expected_nets.json; jack order CV1, Gate1, CV2 ... behind GP1-16 and
# the ribbon pinout identical to the CV board's J4 (cv/build_cv.py).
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
for pin in range(1, 27):
    if got.get("J17.%d" % pin) != cvj.get("J4.%d" % pin): fail("ribbon pin", pin, got.get("J17.%d" % pin), cvj.get("J4.%d" % pin))
print("checked", len(exp), "pads ->", "OK" if err == 0 else "%d ERRORS" % err)
sys.exit(1 if err else 0)
