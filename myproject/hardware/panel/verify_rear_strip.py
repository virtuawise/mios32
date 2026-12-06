# Checks rear.kicad_pcb and strip.kicad_pcb against the real boards, not against build_rear_strip.py's own numbers:
#  - strip: every jack bushing, LED, slide switch and standoff hole of ../cvjack/cvjack.kicad_pcb (moved into case
#    coordinates) must sit in a strip cut-out of the right size;
#  - rear plate: every IO-board footprint that reaches the rear edge (connectors, LEDs, switch) must have a plate hole
#    whose X range covers it.  Run with KiCad's Python.
import json, os, sys, pcbnew
D = os.path.dirname(os.path.abspath(__file__)); H = os.path.join(D, "..")
CL = json.load(open(os.path.join(H, "case", "cv_layout.json"))); RL = json.load(open(os.path.join(H, "case", "rear_layout.json")))
err = 0
def fail(*a):
    global err
    print(*a); err += 1
def cuts(b):
    """Edge.Cuts contours -> (inner cut-outs as (cx, cy, w, h) in board mm, outline box); loops found by shared end points"""
    out, items = [], []
    for g in b.GetDrawings():
        if g.GetLayer() != pcbnew.Edge_Cuts: continue
        if g.GetShape() == pcbnew.SHAPE_T_CIRCLE:
            c = g.GetCenter(); r = g.GetRadius() / 1e6
            out.append((c.x / 1e6, c.y / 1e6, 2 * r, 2 * r))
        else:
            bb = g.GetBoundingBox()
            items.append(([(round(g.GetStart().x / 1e4), round(g.GetStart().y / 1e4)), (round(g.GetEnd().x / 1e4), round(g.GetEnd().y / 1e4))],
                          [bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6]))
    parent = list(range(len(items)))
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    owner = {}
    for i, (ends, _) in enumerate(items):
        for e in ends:
            if e in owner: parent[find(i)] = find(owner[e])
            else: owner[e] = i
    loops = {}
    for i, (_, bb) in enumerate(items):
        l = loops.setdefault(find(i), list(bb))
        l[:] = [min(l[0], bb[0]), min(l[1], bb[1]), max(l[2], bb[2]), max(l[3], bb[3])]
    groups = list(loops.values())
    outline = max(groups, key=lambda g: (g[2] - g[0]) * (g[3] - g[1]))
    out += [((g[0] + g[2]) / 2, (g[1] + g[3]) / 2, g[2] - g[0] - 0.1, g[3] - g[1] - 0.1) for g in groups if g is not outline]
    return out, [outline[0] + 0.05, outline[1] + 0.05, outline[2] - 0.05, outline[3] - 0.05]   # boxes include half the 0.1 line

# ---- CV strip vs jack board ----
s = pcbnew.LoadBoard(os.path.join(D, "strip.kicad_pcb"))
sc, so = cuts(s)
SX0, SY0, SX1, SY1 = CL["strip"]
strip_case = [(SX0 + (cx - so[0]), SY1 - (cy - so[1]), w, h) for cx, cy, w, h in sc]
j = pcbnew.LoadBoard(os.path.join(H, "cvjack", "cvjack.kicad_pcb"))
e = j.GetBoardEdgesBoundingBox(); jx0, jy0 = e.GetLeft() / 1e6 + 0.05, e.GetTop() / 1e6 + 0.05
XL = CL["jack_board_x"][0]; YR = SY1 - 0.5
def jcase(p): return XL + (p.x / 1e6 - jx0), YR - (p.y / 1e6 - jy0)
def need(what, x, y, wmin, wmax):
    hit = [c for c in strip_case if abs(c[0] - x) < 0.05 and abs(c[1] - y) < 0.05]
    if not hit: fail("strip: no cut-out at", what, "%.2f %.2f" % (x, y))
    elif not (wmin <= hit[0][2] <= wmax): fail("strip:", what, "cut-out %.2f wide, want %.1f-%.1f" % (hit[0][2], wmin, wmax))
n = 0
for f in j.GetFootprints():
    r = f.GetReference()
    if r.startswith("J") and r != "J17":           # jack: bushing = F.Fab circle centre, M6 thread
        c = [g for g in f.GraphicalItems() if g.GetLayer() == pcbnew.F_Fab and isinstance(g, pcbnew.PCB_SHAPE) and g.GetShape() == pcbnew.SHAPE_T_CIRCLE][0].GetCenter()
        need(r, *jcase(c), 6.1, 6.5); n += 1
    elif r.startswith("D") and f.GetValue() != "1N4148W":
        need(r, *jcase(f.GetCourtyard(pcbnew.F_CrtYd).BBox().Centre()), 3.05, 3.3); n += 1
    elif r.startswith("SW"):
        need(r, *jcase(f.GetPosition()), 4.4, 4.8); n += 1
    elif r.startswith("H"):
        need(r, *jcase(f.GetPosition()), 3.1, 3.4); n += 1
if n != 16 + 16 + 8 + 5: fail("strip: checked", n, "parts, expected 45")
if abs((so[2] - so[0]) - (SX1 - SX0)) > 0.01 or abs((so[3] - so[1]) - (SY1 - SY0)) > 0.01: fail("strip outline")

# ---- rear plate vs IO board ----
r_ = pcbnew.LoadBoard(os.path.join(D, "rear.kicad_pcb"))
rc, ro = cuts(r_)
X0, Z0, X1, Z1 = RL["rear_plate"]
rear_x = [(X1 - (cx - ro[0]), w) for cx, cy, w, h in rc if w > 3.3]          # connector holes (not the M3 holes)
io = pcbnew.LoadBoard(os.path.join(H, "io", "io.kicad_pcb"))
ie = io.GetBoardEdgesBoundingBox(); ix0, iy0 = ie.GetLeft() / 1e6 + 0.05, ie.GetTop() / 1e6 + 0.05
m = 0
for f in io.GetFootprints():
    bb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    if bb.GetWidth() == 0 or bb.GetTop() / 1e6 - iy0 > 0.5: continue          # only parts at / over the rear edge
    x = RL["io_x0"] + (bb.Centre().x / 1e6 - ix0)
    if not any(abs(x - hx) < hw / 2 for hx, hw in rear_x): fail("rear plate: no hole for", f.GetReference(), f.GetValue(), "at X %.2f" % x)
    m += 1
if len(rear_x) != len(RL["items"]): fail("rear plate: %d connector holes, %d items" % (len(rear_x), len(RL["items"])))
print("strip: %d parts in their cut-outs; rear plate: %d edge parts covered, %d holes ->" % (n, m, len(rear_x)), "OK" if err == 0 else "%d ERRORS" % err)
sys.exit(1 if err else 0)
