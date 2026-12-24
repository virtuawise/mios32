# Generates SolidCraft batch steps for the complete build (case + PCB stack + panel), from the same numbers as
# panel/build_panel.py and the KiCad boards. World: X along the panel (left -> right), Y = 0 at the front edge
# (player side), Z = 0 at the top of the key PCBs. Run: python3 gen_solidcraft.py OUTDIR
import json, math, os, re, sys
HW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = sys.argv[1]
METAL = len(sys.argv) > 2 and sys.argv[2] == "metal"   # all-aluminium case variant (layout numbers unchanged)
# 3D-printed hybrid case (2026-12-23): the wood geometry, but the floor + front rail + rear block + side walls are ONE printed
# body in 2 halves (bed 256 mm; glued with bowtie keys, seam as invisible as possible), the cheeks are flat 15 mm plates
# (printed now, wood later: only blind M4 insert holes on the inside, screwed from inside through the body's end walls);
# front panel, CV plate and rear plate stay replaceable (printed now, aluminium later). Nothing screwed from outside.
PRINT = len(sys.argv) > 2 and sys.argv[2] == "print"

# ---- panel geometry (copied from panel/build_panel.py) ----
EXT = 2.0
MM = 62 / 19.05
PW, PH = 1545 / MM, 470 / MM
W, H = PW + 2 * EXT, PH + 2 * EXT                 # 478.71 x 148.41 outline
CORNER = 12 / MM
OXg = [360 + g * 91.0 * MM for g in range(4)]
CX = [(OXg[d] + 31 + k * 62) / MM for d in range(4) for k in range(4)]
ROWS = [(203 + 29) / MM, (281 + 29) / MM, (359 + 29) / MM]
ENC_Y = (160 + 17) / MM
LXc = [(22 + k * 62 + 29) / MM for k in range(5)]
SROW = [(174.5 + 29) / MM, (228.5 + 29) / MM, (282.5 + 29) / MM]
TR_Y = (359 + 29) / MM
DW = ((130 + 48) / MM, (28 + 48) / MM)
BEAT = ((266 + 9) / MM, (66 + 9) / MM)
OLED_C = [((OXg[d] + 124) / MM, 50 / MM + 19.18 / 2) for d in range(4)]
SMALL_N = [5, 5, 3]
BOARD_Y = 50 / MM + 19.18 + 12.62 - 44.0
LEFT_X = LXc[0] - 13.0
COL_X = [OLED_C[d][0] - 45.3 for d in range(4)]
LEFT_KX = [13.0 + 19.05 * k for k in range(5)]
LEFT_HOLES = [(24.0, 3.5), (86.0, 3.5), ((LEFT_KX[0] + LEFT_KX[1]) / 2, 84.25), ((LEFT_KX[3] + LEFT_KX[4]) / 2, 84.25), (4.5, 101.5), (100.3 - 4.5, 101.5)]
COL_HOLES = [(3.5, 80.0), (90.6 - 3.5, 80.0), (3.5, 104.0), (90.6 - 3.5, 104.0)]
STACK = [(LEFT_X + x, BOARD_Y + y) for x, y in LEFT_HOLES] + [(COL_X[d] + x, BOARD_Y + y) for d in range(4) for x, y in COL_HOLES]
MARGIN = [(x, (BOARD_Y + 126.0 + PH) / 2) for x in (12.0, 100.0, 194.2, 285.2, 376.2, 462.0)] + [(PW - 3.8, 80.0), (PW - 3.8, 100.0)]
CAP, CUT_M = 18.0, 1.0

def P(x, y):                                       # panel mm (y down from the rear edge) -> world X, Y
    return [round(x + EXT, 3), round(H - (y + EXT), 3)]

# ---- stack heights (README "Stack heights", z = 0 at the top of the key PCBs) ----
Z_PCB, T_PCB = 0.0, 1.6
Z_PLATE0, Z_PLATE1 = 3.5, 5.0
Z_FRONT0, Z_FRONT1 = 10.0, 11.6
# ---- wedge case (wood cheeks, panel tilted towards the player) ----
# The panel stack (front panel, plate, key PCBs and everything on them) is built flat as before (z = 0 at the top of the
# key PCBs, y = 0 at the front edge) and then turned by TILT about the X axis and lifted into the case. World after that:
# z = 0 = underside of the case floor, Y = 0 = front edge of the panel stack before the turn.
TILT = 45.0 if PRINT else 22.0                      # deg, panel slope towards the player (printed case: 45, the user's way of working, 2026-12-23)
FLOOR, CHEEK, BACKW, FRONTW = 6.0, 15.0, 6.0, 10.0  # floor, wooden side cheeks, rear wall, front lip (mm)
SHEET, TS, FEET = 2.0, 1.5, 4.0                   # metal variant: 2 mm tub (floor + sides, floor top stays at FLOOR, 4 mm feet),
                                                   # 1.5 mm hood (front lip + front panel + CV top + rear wall, one bent part)
if METAL: CHEEK, FRONTW = SHEET, -0.5             # (= -GAP) hood's front lip at the panel's front edge
UNDER_FRONT = 40.0 if PRINT else 27.0              # free depth under the front edge of the key PCBs (connectors + ribbons);
                                                   # printed case: 40, room to route the cables (user, 2026-12-23)
REAR_FLAT = 50.0 if PRINT else 40.0                # flat top behind the panel (rear connectors, core; 40: CV strip with LED/switch row)
LIP = 4.0 if PRINT else 2.5                        # cheeks stand this far above the panel surface (printed case: 4, above the front cover's lip)
BEV, RB, ROUND = 6.0, 8.0, 3.0                     # front bevel (45 deg), rear chamfer, rounding of the cheek edges
SQUARE_PANEL = True
GAP = 0.3 if PRINT else 0.5                        # panel edge to cheek; printed case: 0.3 (0.6 side play in total, user 2026-12-23)
CORE_SO = 5.0                                      # core standoffs
# heat-set inserts (user's Bolatus kit, thread x length x OD: M2x4x3.2, M3x4x5, M3x6x5, M4x8x6): hole = OD - 0.4 (M2 - 0.2),
# measured 2026-12-23 with kast_print/insert_test.stl in Bambu PLA Matte on the P2S: the largest of 3 holes fitted best
INS_M2, INS_M3, INS_M4 = 3.0, 4.6, 5.6
FB = 3.0 if PRINT else 0.0                         # printed case: floor bosses (heat-set M3) under the IO posts (3 mm + metal
FLOOR_POSTS = []                                   # M3 F-F 35 mm); core + CV board stand on 5 mm bosses (= their standoffs)
_c, _s = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
PCB_FRONT_Y = (148.41 - (50 / (62 / 19.05) + 19.18 + 12.62 - 44.0 + 126.0 + 2.0))   # local y of the key PCBs' front edge
LIFT = FLOOR - (PCB_FRONT_Y * _s - (T_PCB + UNDER_FRONT) * _c)                       # so that point sits on the floor top
def T(y, z): return y * _c - z * _s, y * _s + z * _c + LIFT                         # local (y, z) -> world (Y, Z)
Z_FLOOR_TOP = FLOOR
Z_CORE = Z_FLOOR_TOP + CORE_SO                     # core underside (flat on the floor, not tilted)
def CORE_POS():                                    # world X, Y of the core's front-left corner: at the back, where the case is highest
    return 120.0, T(H, Z_FRONT1)[0] + REAR_FLAT - 92.0 - 3.0
steps = []; BODIES = []
def s(cmd, **p):
    steps.append({"command": cmd, "params": p})
    if p.get("body_name") and p.get("operation") == "new":   # extrude of n profiles -> "X", "X (2)" ... "X (n)"
        n = layer.count if cmd == "solid.extrude" and p.get("sketch") != None and layer.count else 1
        BODIES.extend([p["body_name"]] + ["%s (%d)" % (p["body_name"], k) for k in range(2, n + 1)])
    if cmd == "solid.extrude": layer.count = 0
def rect(cx, cy, w, h): s("sketch.rectangle.two_point", p0=[round(cx - w / 2, 3), round(cy - h / 2, 3)], p1=[round(cx + w / 2, 3), round(cy + h / 2, 3)])
def circ(cx, cy, d): s("sketch.circle.center", center=[round(cx, 3), round(cy, 3)], radius=round(d / 2, 3))
def sketch(name, z): s("sketch.create", plane="XY", offset=str(round(z, 3)), name=name)
def fin(): s("sketch.finish")

def layer(name, z, items):
    """items: ("r", cx, cy, w, h, n1, s1, n2, s2) or ("c", cx, cy, d, n1, s1, n2, s2), world coordinates; the first
    copy is drawn, the rest is a sketch pattern (+X by s1, -Y by s2). All base shapes come first so their ids are known."""
    sketch(name, z); nl = nc = 0; pats = []
    # number of separate regions = bodies an extrude "new" makes (overlapping shapes merge into one region)
    shapes = []
    for it in items:
        if it[0] == "r": _, cx, cy, w, h, n1, s1, n2, s2 = it
        else: _, cx, cy, w, n1, s1, n2, s2 = it; h = w
        shapes += [(cx + i * s1 - w / 2, cy - j * s2 - h / 2, cx + i * s1 + w / 2, cy - j * s2 + h / 2) for i in range(n1) for j in range(max(n2, 1))]
    par = list(range(len(shapes)))
    def root(i):
        while par[i] != i: i = par[i]
        return i
    for i, a in enumerate(shapes):
        for j in range(i):
            b_ = shapes[j]
            if a[0] < b_[2] and b_[0] < a[2] and a[1] < b_[3] and b_[1] < a[3]: par[root(i)] = root(j)
    layer.count = len({root(i) for i in range(len(shapes))})
    for it in items:
        if it[0] == "r":
            _, cx, cy, w, h, n1, s1, n2, s2 = it; rect(cx, cy, w, h)
            ids = ["l%d" % (nl + k) for k in range(1, 5)]; nl += 4
        else:
            _, cx, cy, d, n1, s1, n2, s2 = it; circ(cx, cy, d)
            nc += 1; ids = ["c%d" % nc]
        if n1 * n2 > 1: pats.append((ids, n1, s1, n2, s2))
    for ids, n1, s1, n2, s2 in pats:
        p = dict(entities=ids, count=n1, spacing=round(s1, 4), dir=[1, 0])
        if n2 > 1: p.update(count2=n2, spacing2=round(s2, 4), dir2=[0, -1])
        s("sketch.pattern.rectangular", **p)
    fin()
layer.count = 0
def box(name, x0, y0, z0, x1, y1, z1, **kw):
    s("solid.box", corner=[round(x0, 3), round(y0, 3), round(z0, 3)], length=round(x1 - x0, 3), width=round(y1 - y0, 3), height=round(z1 - z0, 3), name=name, **kw)

# ---------------- front panel ----------------
box("Front panel", 0, 0, Z_FRONT0, W, H, Z_FRONT1, body_name="Front panel", operation="new")
zf = (Z_FRONT0 + Z_FRONT1) / 2
# square corners: the panel sits between straight cheeks (panel/build_panel.py still draws R = CORNER - change it before ordering)
if not SQUARE_PANEL: s("solid.fillet", edges=[[0, 0, zf], [W, 0, zf], [0, H, zf], [W, H, zf]], radius=round(CORNER, 3), name="Front corners", body="Front panel")
sketch("Front cut-outs", Z_FRONT1)
def row_cut(xs, y):
    x0, x1 = min(xs) - CAP / 2 - CUT_M, max(xs) + CAP / 2 + CUT_M
    c = P((x0 + x1) / 2, y); rect(c[0], c[1], x1 - x0, CAP + 2 * CUT_M)
for d in range(4):
    for y in ROWS: row_cut(CX[4 * d:4 * d + 4], y)
    c = P(OLED_C[d][0], OLED_C[d][1] + 1.5); rect(c[0], c[1], 80.0, 24.0)    # OLED window 80 x 24, 1.5 mm low (2026-12-20, see panel/build_panel.py)
row_cut(LXc, TR_Y)
for r, n in enumerate(SMALL_N):
    for c_ in range(n): c = P(LXc[c_], SROW[r]); rect(c[0], c[1], 11.0, 11.0)
for x in CX: c = P(x, ENC_Y); circ(c[0], c[1], 7.5)
c = P(*DW); circ(c[0], c[1], 7.5)
c = P(*BEAT); circ(c[0], c[1], 3.2)
fin()
s("solid.extrude", sketch="Front cut-outs", distance=Z_FRONT1 - Z_FRONT0, direction="negative", operation="cut", targets=["Front panel"], name="Front cut")

# ---------------- groups (world coordinates of the first copy + pattern) ----------------
SX = 19.05                                         # key pitch
SR = ROWS[1] - ROWS[0]                             # GP row pitch (23.97)
SS = SROW[1] - SROW[0]                             # small key row pitch
def mx_groups(w, h):
    g = [("r",) + tuple(P(CX[4 * d], ROWS[0])) + (w, h, 4, SX, 3, SR) for d in range(4)]
    return g + [("r",) + tuple(P(LXc[0], TR_Y)) + (w, h, 5, SX, 1, 0)]
def small_groups(w, h):
    return [("r",) + tuple(P(LXc[0], SROW[0])) + (w, h, 5, SX, 2, SS), ("r",) + tuple(P(LXc[0], SROW[2])) + (w, h, 3, SX, 1, 0)]
def enc_groups(kind, a, b=None):                    # kind r: a x b square, kind c: diameter a
    out = []
    for d in range(4):
        c = P(CX[4 * d], ENC_Y)
        out.append(("r", c[0], c[1], a, b, 4, SX, 1, 0) if kind == "r" else ("c", c[0], c[1], a, 4, SX, 1, 0))
    c = P(*DW)
    out.append(("r", c[0], c[1], a, b, 1, 0, 1, 0) if kind == "r" else ("c", c[0], c[1], a, 1, 0, 1, 0))
    return out
COLP = COL_X[1] - COL_X[0]                          # 91.0 column PCB pitch
col_stack = [(COL_X[0] + x, BOARD_Y + y) for x, y in COL_HOLES]
left_stack = [(LEFT_X + x, BOARD_Y + y) for x, y in LEFT_HOLES]
def holes(pts_col, pts_single, d):
    return [("c",) + tuple(P(x, y)) + (d, 4, COLP, 1, 0) for x, y in pts_col] + [("c",) + tuple(P(x, y)) + (d, 1, 0, 1, 0) for x, y in pts_single]

# ---------------- switch plate ----------------
PLX = 2.0 if METAL else 0                          # metal: plate 2 mm narrower each side (the hood's side flanges)
box("Switch plate", PLX, 0, Z_PLATE0, W - PLX, H, Z_PLATE1, body_name="Switch plate", operation="new")
zp = (Z_PLATE0 + Z_PLATE1) / 2
s("solid.fillet", edges=[[0, 0, zp], [W, 0, zp], [0, H, zp]], radius=round(CORNER, 3), name="Plate corners", body="Switch plate")
XN, YS, XS, YN = 103.0, 54.0, 110.0, ENC_Y + 6.8
b, c_, d_ = P(XN, YS), P(XS, YS), P(XS, YN)
sketch("Plate notch", Z_PLATE1)
s("sketch.line", points=[[b[0], H + 1], [W + 1, H + 1], [W + 1, d_[1]], d_, c_, b], closed=True)
fin()
s("solid.extrude", sketch="Plate notch", distance=Z_PLATE1 - Z_PLATE0, direction="negative", operation="cut", targets=["Switch plate"], name="Plate notch cut")
dwc = P(*DW); bc = P(*BEAT)
plate_holes = [(x, y) for x, y in col_stack if not (x >= XN and y < YN)]   # columns: only the 2 lower holes of each PCB lie under the plate
plate_single = left_stack + [(x, y) for x, y in MARGIN if not (x >= XN and y < YN)]
layer("Plate cut-outs", Z_PLATE1, mx_groups(14.0, 14.0) + small_groups(10.8, 10.8) +
      [("r", dwc[0], dwc[1], 13.0, 14.0, 1, 0, 1, 0), ("c", bc[0], bc[1], 3.6, 1, 0, 1, 0)] + holes(plate_holes, plate_single, 2.7))
s("solid.extrude", sketch="Plate cut-outs", distance=Z_PLATE1 - Z_PLATE0, direction="negative", operation="cut", targets=["Switch plate"], name="Plate cut")

# ---------------- key PCBs ----------------
def board_rect(px, w, h=126.0):
    a = P(px, BOARD_Y + h); b = P(px + w, BOARD_Y); return a[0], a[1], b[0], b[1]
pcbs = []
x0, y0, x1, y1 = board_rect(LEFT_X, 100.3)
box("Left PCB", x0, y0, Z_PCB - T_PCB, x1, y1, Z_PCB, body_name="Left PCB", operation="new"); pcbs.append("Left PCB")
for d in range(4):
    x0, y0, x1, y1 = board_rect(COL_X[d], 90.6)
    n = "Column PCB %d" % (d + 1)
    box(n, x0, y0, Z_PCB - T_PCB, x1, y1, Z_PCB, body_name=n, operation="new"); pcbs.append(n)
layer("PCB stack holes", Z_PCB, holes(col_stack, left_stack, 2.7))
s("solid.extrude", sketch="PCB stack holes", distance=T_PCB, direction="negative", operation="cut", targets=pcbs, name="PCB holes")

# connectors on the back of the key PCBs (KiCad footprint positions, B.Cu mirrored)
def fp_list(path):
    t = open(path).read(); out = []
    for m in re.finditer(r'\n\t\(footprint "([^"]+)"\s*\n\t\t\(layer "([^"]+)"\)(.*?)\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', t, re.S):
        out.append((m.group(1), m.group(2), float(m.group(4)) - 100, float(m.group(5)) - 100, float(m.group(6) or 0)))
    return out
BODY = {  # footprint: (local centre x, y, size x, y, height)
    "IDC-Header_2x05_P2.54mm_Vertical": (1.27, 5.08, 8.9, 20.3, 9.0),
    "IDC-Header_2x08_P2.54mm_Vertical": (1.27, 8.89, 8.9, 27.9, 9.0),
    "JST_VH_B2P-VH_1x02_P3.96mm_Vertical": (1.98, 1.6, 7.9, 8.0, 11.0),
    "CP_Elec_6.3x7.7": (0, 0, 6.6, 6.6, 7.7),
    "PinHeader_1x03_P2.54mm_Vertical": (0, 2.54, 2.54, 7.62, 8.5),
    "PinHeader_1x02_P2.54mm_Vertical": (0, 1.27, 2.54, 5.08, 8.5),
    "PinSocket_2x25_P2.54mm_Vertical": (-1.27, 30.48, 5.08, 63.5, 8.5),
    "DIP-16_W7.62mm_Socket": (3.81, 8.89, 10.2, 21.0, 4.5),
    "DIP-20_W7.62mm_Socket": (3.81, 11.43, 10.2, 26.0, 4.5),
}
def fp_box(fp, layer_, bx, by, rot):
    lx, ly, sx, sy, h = BODY[fp]
    if layer_ == "B.Cu": lx = -lx
    a = math.radians(rot); ca, sa = round(math.cos(a)), round(math.sin(a))
    cx, cy = bx + lx * ca + ly * sa, by - lx * sa + ly * ca
    if abs(sa) == 1: sx, sy = sy, sx
    return cx, cy, sx, sy, h
items = []
for px, fps, n1 in [(LEFT_X, fp_list(os.path.join(HW, "left/left.kicad_pcb")), 1), (COL_X[0], fp_list(os.path.join(HW, "column/column.kicad_pcb")), 4)]:
    for fp, ly, bx, by, rot in fps:
        if ly == "B.Cu" and fp in BODY:
            cx, cy, sx, sy, h = fp_box(fp, ly, bx, by, rot)
            c = P(px + cx, BOARD_Y + cy); items.append(("r", c[0], c[1], sx, sy, n1, COLP, 1, 0))
layer("Back connectors", Z_PCB - T_PCB, items)
s("solid.extrude", sketch="Back connectors", distance=9.0, direction="negative", operation="new", body_name="Back connectors", name="Back connectors")

# ---------------- core PCB on the case floor ----------------
CX0, CY0 = CORE_POS()
def core_xy(bx, by): return CX0 + bx, CY0 + 92.0 - by
box("Core PCB", CX0, CY0, Z_CORE, CX0 + 140, CY0 + 92, Z_CORE + T_PCB, body_name="Core PCB", operation="new")
c = core_xy(4, 88)  # first copy at the front-left; the pattern goes back (+Y), hence -84
if not PRINT:                                      # printed case: the 5 mm floor bosses ARE the core standoffs (M3 x 8 into the insert)
    layer("Core standoffs", Z_FLOOR_TOP, [("c", c[0], c[1], 5.0, 2, 132.0, 2, -84.0)])
    s("solid.extrude", sketch="Core standoffs", distance=CORE_SO, operation="new", body_name="Core standoffs", name="Core standoffs")
FLOOR_POSTS += [core_xy(bx, by) + (CORE_SO,) for bx in (4, 136) for by in (88, 4)]
items = []; socks = []
for fp, ly, bx, by, rot in fp_list(os.path.join(HW, "core/core.kicad_pcb")):
    if ly == "F.Cu" and fp in BODY:
        cx, cy, sx, sy, h = fp_box(fp, ly, bx, by, rot)
        c = core_xy(cx, cy); items.append(("r", c[0], c[1], sx, sy, 1, 0, 1, 0))
        if fp.startswith("PinSocket"): socks.append((cx, cy))
layer("Core parts", Z_CORE + T_PCB, items)
s("solid.extrude", sketch="Core parts", distance=9.0, operation="new", body_name="Core connectors", name="Core connectors")
# Discovery outline from core/build_core.py (DX, DY = 3, 13; 97 x 66, turned 90 deg): the headers are NOT centred on it
# (they sit ~16 mm towards its OTG edge), so place it from the outline, not from the socket centre
dx, dy = 3.0 + 97.0 / 2, 13.0 + 66.0 / 2
c = core_xy(dx, dy)
box("Discovery", c[0] - 48.5, c[1] - 33, Z_CORE + T_PCB + 11.0, c[0] + 48.5, c[1] + 33, Z_CORE + T_PCB + 12.6, body_name="STM32F4 Discovery", operation="new")

# ---------------- parts on the key PCBs ----------------
def part(name, z, items, dist, body, **kw):
    layer(name, z, items)
    s("solid.extrude", sketch=name, distance=round(dist, 3), operation="new", body_name=body, name=name, **kw)
part("MX lower", Z_PCB, mx_groups(14.0, 14.0), Z_PLATE1 - Z_PCB, "MX switches lower")
part("MX upper", Z_PLATE1, mx_groups(15.6, 15.6), Z_FRONT1 - Z_PLATE1, "MX switches")
part("MX caps", 12.6, mx_groups(18.0, 18.0), 7.0, "MX caps", taper=-7)
part("MEC switches", Z_PCB, small_groups(10.0, 10.0), 7.5, "MEC switches")
part("MEC caps", 7.5, small_groups(10.6, 10.6), 14.9 - 7.5, "MEC caps")
# EC11E: 12 x 12 body 4.5 mm, bushing 7 mm to 11.5 (README, Alps drawing); knob over the 6 mm shaft (top 24.5)
part("Encoder bodies", Z_PCB, enc_groups("r", 12.0, 12.0), 4.5, "Encoders")
part("Encoder bushings", 4.5, enc_groups("c", 7.0), 7.0, "Encoder bushings")
# knobs as designed in ../print/knoppen/knoppen.sc (2026-12-21): encoder knob 12 -> 10.5 mm over 17 mm (2.5 deg), datawheel
# 30 x 14 mm with a 35 mm flared skirt (drawn as its 35 mm envelope; the DATA legend is gone: the knob covers it); both rest
# on the shaft end 1 mm above the panel
part("Knobs", Z_FRONT1 + 1.0, enc_groups("c", 12.0)[:-1], 17.0, "Knobs", taper=-2.5)
part("Datawheel", Z_FRONT1 + 1.0, [("c", dwc[0], dwc[1], 35.0, 1, 0, 1, 0)], 14.0, "Datawheel")
# Newhaven NHD-3.12-25664: 88 x 27.8 module, 6.0 mm thick, z 2.5 - 8.5 (README)
oc = P(*OLED_C[0])
part("OLED boards", 2.5, [("r", oc[0], oc[1], 88.0, 27.8, 4, COLP, 1, 0)], 1.6, "OLED boards")
part("OLED glass", 4.1, [("r", oc[0], oc[1], 82.0, 24.0, 4, COLP, 1, 0)], 8.5 - 4.1, "OLED glass")
part("OLED active", 8.5, [("r", oc[0], oc[1], 76.78, 19.18, 4, COLP, 1, 0)], 0.05, "OLED active area")
part("Beat LED", 5.0, [("c", bc[0], bc[1], 3.0, 1, 0, 1, 0)], 5.3, "Beat LED")
# stack (M2.5): 3.5 mm spacer tubes (OD 5) PCB -> plate, pressed-in M2.5 blind standoffs (OD 4.2) plate -> front panel
part("Spacer tubes", Z_PCB, holes(col_stack, left_stack, 5.0), Z_PLATE0 - Z_PCB, "Spacer tubes")
part("Standoffs", Z_PLATE1, holes(col_stack, left_stack + MARGIN, 4.2), Z_FRONT0 - Z_PLATE1, "Standoffs")


# ---------------- tilt the panel stack, then the wedge case around it ----------------
core_bodies = {"Core PCB", "Core standoffs", "Core connectors", "STM32F4 Discovery"}
s("solid.move", bodies=[b_ for b_ in BODIES if b_.split(" (")[0] not in core_bodies], axis=[1, 0, 0], angle=TILT, origin=[0, 0, 0],
  translate=[0, 0, round(LIFT, 3)], name="Tilt panel")
PF, PR = T(0, Z_FRONT1), T(H, Z_FRONT1)            # front and rear top corners of the tilted front panel
YF0, ZF0 = T(0, Z_FRONT1 + LIP)                    # cheek top line: parallel to the panel, LIP above it
YR0, ZR0 = T(H, Z_FRONT1 + LIP)
slope = (ZR0 - ZF0) / (YR0 - YF0)
z_top = lambda Y: ZF0 + (Y - YF0) * slope
Y_FRONT = PF[0] - GAP - FRONTW                     # outer face of the front rail (= front of the cheeks)
Y_BACK = PR[0] + REAR_FLAT + BACKW                 # outer face of the rear block
# printed 45 deg case: the flat top behind the panel (rear block + CV plate) is raised to the top of the panel lips
# (2.6 mm above the panel, measured square to it) so the top is ONE flat surface without a raised rim (user 2026-12-23)
DZ_TOP = 2.6 * _c if (PRINT and abs(TILT - 45.0) < 1.0) else 0.0
ZTOP = PR[1] + DZ_TOP
Z_REAR = ZTOP + LIP                                # flat top of the cheeks behind the panel
Y_INm = Y_BACK - BACKW                             # outer face of the rear wall (connector fronts are flush with it)
if METAL:
    # TUB (one bent 2 mm sheet, powder coated): floor + both sides, side tops flush with the hood (panel slope, flat rear)
    box("Floor", -GAP - SHEET, Y_FRONT, FLOOR - SHEET, W + GAP + SHEET, Y_INm, FLOOR, body_name="Floor", operation="new")
    # rear lip of the tub, 8 mm, just inside the hood's rear wall: carries the wall's lower edge (plugs, DC jack, rocker)
    # and is the end stop when the hood is slid forward into place
    box("Floor rear lip", 2.0, Y_INm - TS - SHEET, FLOOR, W - 2.0, Y_INm - TS, FLOOR + 8.0, body_name="Floor rear lip", operation="new")   # ends clear the hood's rear tabs
    _cx0 = CORE_POS()[0]                           # cut-out over the core (its rear edge reaches 1 mm past the lip line)
    box("Floor rear lip core cut", _cx0 - 2.0, Y_INm - TS - SHEET - 1.0, FLOOR, _cx0 + 142.0, Y_INm - TS + 1.0, FLOOR + 9.0, operation="cut", targets=["Floor rear lip"])
    side = [[Y_FRONT, FLOOR - SHEET], [Y_FRONT, PF[1]], [PR[0], PR[1]], [Y_INm, PR[1]], [Y_INm, FLOOR - SHEET]]
    for nm, x0 in (("Side left", -GAP - SHEET), ("Side right", W + GAP)):
        s("sketch.create", plane="YZ", offset=str(round(x0, 3)), name=nm + " profile")
        s("sketch.line", points=[[round(a, 3), round(b_, 3)] for a, b_ in side], closed=True)
        fin()
        s("solid.extrude", sketch=nm + " profile", distance=SHEET, operation="new", body_name=nm, name=nm)
    # HOOD (one bent 1.5 mm sheet, powder coated + engraved): front lip, the front panel (body "Front panel"), the flat
    # CV top ("Rear block": the CV cuts target it) and the rear wall ("Rear plate", below). Lowered 3 mm behind its place,
    # then slid forward so the rear connectors enter their holes.
    box("Front wall", -GAP, Y_FRONT, FLOOR, W + GAP, Y_FRONT + TS, PF[1], body_name="Front wall", operation="new")
    box("Rear block", -GAP, PR[0], PR[1] - TS, W + GAP, Y_INm, PR[1], body_name="Rear block", operation="new")
    # side flanges of the hood (bent down under the panel's side edges, M3 press nuts; screws through the tub sides)
    fl = [list(T(10.0, Z_FRONT0)), list(T(H - 6.0, Z_FRONT0)), list(T(H - 6.0, Z_FRONT0 - 12.0)), list(T(10.0, Z_FRONT0 - 12.0))]
    PLAY = 0.75                                    # hood flanges/tabs <-> tub sides: bend tolerance +-0.3..0.5 per part + powder coat;
                                                   # the side screws pull the flanges against the sides
    for nm, x0 in (("Hood flange left", -GAP + PLAY), ("Hood flange right", W + GAP - TS - PLAY)):
        s("sketch.create", plane="YZ", offset=str(round(x0, 3)), name=nm + " profile")
        s("sketch.line", points=[[round(a, 3), round(b_, 3)] for a, b_ in fl], closed=True)
        fin()
        s("solid.extrude", sketch=nm + " profile", distance=TS, operation="new", body_name=nm, name=nm)
    for k, (fx, fy) in enumerate([(30.0, Y_FRONT + 25.0), (W - 30.0, Y_FRONT + 25.0), (30.0, Y_INm - 25.0), (W - 30.0, Y_INm - 25.0)]):
        s("solid.cylinder", base=[round(fx, 3), round(fy, 3), round(FLOOR - SHEET - FEET, 3)], diameter=16.0, height=FEET,
          operation="new" if k == 0 else "join", **({"body_name": "Feet"} if k == 0 else {"targets": ["Feet"]}), name="Foot %d" % k)
    # tabs of the hood: front lip and rear wall bent 90 deg at both ends, along the inside of the tub sides
    for side, x0 in (("left", -GAP + PLAY), ("right", W + GAP - TS - PLAY)):
        box("Hood tab front " + side, x0, Y_FRONT + TS, FLOOR + 6.0, x0 + TS, Y_FRONT + 14.0, PF[1] - 8.0, body_name="Hood tab front " + side, operation="new")
        box("Hood tab rear " + side, x0, Y_INm - 16.0, FLOOR + 6.0, x0 + TS, Y_INm - TS, PR[1] - 8.0, body_name="Hood tab rear " + side, operation="new")
    # hood -> tub: black countersunk M3 x 5 through the tub side into an M3 press nut (flush) in the hood's flange / tabs;
    # 5 per side, the only visible screws. The flange screws sit between the panel and the switch plate (local z 7.5).
    HOOD_SCREWS = [(Y_FRONT + 8.0, (FLOOR + PF[1]) / 2), tuple(T(35.0, 7.5)), tuple(T(H - 30.0, 7.5)),
                   (Y_INm - 9.0, FLOOR + 14.0), (Y_INm - 9.0, PR[1] - 16.0)]
    for side, xo, dirx in (("left", -GAP - SHEET, -1), ("right", W + GAP + SHEET, 1)):
        for k, (sy, sz) in enumerate(HOOD_SCREWS):
            s("solid.cylinder", base=[round(xo, 3), round(sy, 3), round(sz, 3)], axis=[dirx, 0, 0], diameter=5.6, height=0.3,
              operation="new" if (side, k) == ("left", 0) else "join", **({"body_name": "Hood screws"} if (side, k) == ("left", 0) else {"targets": ["Hood screws"]}),
              name="Hood screw %s %d" % (side, k))
            xn = -GAP + PLAY + TS if side == "left" else W + GAP - TS - PLAY
            s("solid.cylinder", base=[round(xn, 3), round(sy, 3), round(sz, 3)], axis=[-dirx, 0, 0], diameter=4.6, height=0.6,
              operation="new" if (side, k) == ("left", 0) else "join", **({"body_name": "Hood press nuts"} if (side, k) == ("left", 0) else {"targets": ["Hood press nuts"]}),
              name="Hood nut %s %d" % (side, k))
    # slotted holes in the tub sides (3.4 x 5 along Y): bend tolerances and the 3 mm slide; black button heads M3 x 5 + washer
    for side, x0 in (("left", -GAP - SHEET), ("right", W + GAP)):
        for k, (sy, sz) in enumerate(HOOD_SCREWS):
            box("Side slot %s %d" % (side, k), x0 - 0.5, sy - 2.5, sz - 1.7, x0 + SHEET + 0.5, sy + 2.5, sz + 1.7, operation="cut",
                targets=["Side " + side])
else:
    # cheek: front face, 45 deg bevel (LIP above the rail's bevel), the slope, flat rear top, rear chamfer, rear face
    c0 = PF[1] - BEV + LIP
    Yr = YF0 + (Z_REAR - ZF0) / slope                                 # slope meets the flat rear top
    if abs(1 - slope) < 0.05:                      # 45 deg (printed case): the front cover's top runs parallel to the panel,
        # the cheek stands LIP proud all round (user 2026-12-23: "overal gelijk uitsteken"): LIP in front of the front cover,
        # LIP above the panel slope and the rear top, LIP behind the rear wall, the rear chamfer parallel at LIP distance
        Yb = Y_FRONT - LIP; c0 = z_top(Yb)
        prof = [[Yb, 0], [Yb, c0], [Yr, Z_REAR], [Y_BACK - RB + 0.414 * LIP, Z_REAR], [Y_BACK + LIP, ZTOP - RB + 0.414 * LIP],
                [Y_BACK + LIP, 0]]
    else:
        Yb = (ZF0 - YF0 * slope - c0 + Y_FRONT) / (1 - slope)        # bevel meets the slope
        prof = [[Y_FRONT, 0], [Y_FRONT, c0], [Yb, z_top(Yb)], [Yr, Z_REAR], [Y_BACK - RB, Z_REAR], [Y_BACK, PR[1] - RB + LIP], [Y_BACK, 0]]
    XL0, XR0 = -GAP - CHEEK, W + GAP
    Ym = (Yb + Yr) / 2
    for nm, x0, xo, xi in (("Cheek left", XL0, XL0, -GAP), ("Cheek right", XR0, XR0 + CHEEK, XR0)):
        s("sketch.create", plane="YZ", offset=str(round(x0, 3)), name=nm + " profile")
        s("sketch.line", points=[[round(a, 3), round(b_, 3)] for a, b_ in prof], closed=True)
        for k in range(1, len(prof) - 1): s("sketch.fillet", a="l%d" % k, b="l%d" % (k + 1), radius=ROUND)   # round the top outline
        fin()
        s("solid.extrude", sketch=nm + " profile", distance=CHEEK, operation="new", body_name=nm, name=nm)
        s("solid.fillet", edges=[[round(xo, 3), round(Ym, 3), round(z_top(Ym), 3)]], radius=ROUND, body=nm, name=nm + " outer edge")
        s("solid.fillet", edges=[[round(xi, 3), round(Ym, 3), round(z_top(Ym), 3)]], radius=1.0, body=nm, name=nm + " inner edge")
    # brass inlay lines on the outer faces: two strips parallel to the slope (decoration, 0.8 mm proud)
    for nm, x0, dirn in (() if PRINT else (("Inlay left", XL0, "negative"), ("Inlay right", XR0 + CHEEK, "positive"))):
        s("sketch.create", plane="YZ", offset=str(round(x0, 3)), name=nm + " sketch")
        for off in (11.0, 15.0):
            a = [Yb + 6.0, z_top(Yb + 6.0) - off]; b2 = [Yr - 4.0, z_top(Yr - 4.0) - off]
            d = math.hypot(b2[0] - a[0], b2[1] - a[1]); nx, ny = -(b2[1] - a[1]) / d * .6, (b2[0] - a[0]) / d * .6
            s("sketch.line", points=[[round(a[0] + nx, 3), round(a[1] + ny, 3)], [round(b2[0] + nx, 3), round(b2[1] + ny, 3)],
                                     [round(b2[0] - nx, 3), round(b2[1] - ny, 3)], [round(a[0] - nx, 3), round(a[1] - ny, 3)]], closed=True)
        fin()
        s("solid.extrude", sketch=nm + " sketch", distance=0.8, direction=dirn, operation="new", body_name=nm, name=nm)
    P45 = PRINT and abs(1 - slope) < 0.05
    CT = 3.0 if P45 else 0.0                       # front cover skin: the floor and the rail start behind it
    CG = 0.2 if P45 else 0.0                       # clearance between the front cover and the rail / floor (printed fit)
    box("Floor", -GAP, Y_FRONT + CT + CG, 0, W + GAP, Y_BACK, FLOOR, body_name="Floor", operation="new")
    # front rail between the cheeks: top flush with the panel, same 45 deg bevel as the cheeks (hides the plate and PCB edges)
    if P45:
        # gutter (2026-12-23, "net als de oude stand"): the front edges of panel + light frame + switch plate stand on the gutter
        # floor (the cover's inner face, local y -0.3), the switch plate's front margin lies on a 6 mm ledge over the full width,
        # the cover's lip (8 mm, 0.1 above the panel) holds the panel's front edge. Rail = the core behind the cover.
        ZB, ZL, ZT, LIPL = Z_PLATE0 - 0.3, Z_FRONT1 + 0.1, Z_FRONT1 + 2.6, 8.0   # cover bottom plane, lip underside / top, lip length
        Yrb = PF[0] - GAP                          # back face of the rail
        yl = lambda Y, z: (Y + z * _s) / _c        # local y where the plane local z crosses world Y
        led0 = T(6.0, Z_PLATE0 - 3.0)
        rail = [[Y_FRONT + CT + CG, 0.0], [Y_FRONT + CT + CG, T(yl(Y_FRONT + CT + CG, ZB - CG), ZB - CG)[1]], list(T(-0.3 + CG, ZB - CG)),
                list(T(-0.3 + CG, Z_PLATE0)),
                list(T(6.0, Z_PLATE0)), list(led0), [led0[0], 0.0]]   # (2026-12-24) solid down to the floor under the ledge: no 45 deg ceiling
        cover = [[Y_FRONT, 0.0], list(T(yl(Y_FRONT, ZT), ZT)), list(T(LIPL, ZT)), list(T(LIPL, ZL)), list(T(-0.3, ZL)), list(T(-0.3, ZB)),
                 [Y_FRONT + CT, T(yl(Y_FRONT + CT, ZB), ZB)[1]], [Y_FRONT + CT, 0.0]]
        s("sketch.create", plane="YZ", offset=str(round(-GAP, 3)), name="Front cover profile")
        s("sketch.line", points=[[round(a, 3), round(b_, 3)] for a, b_ in cover], closed=True)
        fin()
        s("solid.extrude", sketch="Front cover profile", distance=W + 2 * GAP, operation="new", body_name="Front cover", name="Front cover")
    else:
        rail = [[Y_FRONT, FLOOR], [Y_FRONT, PF[1] - BEV], [Y_FRONT + BEV, PF[1]], [PF[0] - GAP, PF[1]], [PF[0] - GAP, FLOOR]]
    s("sketch.create", plane="YZ", offset=str(round(-GAP, 3)), name="Front rail profile")
    s("sketch.line", points=[[round(a, 3), round(b_, 3)] for a, b_ in rail], closed=True)
    fin()
    s("solid.extrude", sketch="Front rail profile", distance=W + 2 * GAP, operation="new", body_name="Front rail", name="Front rail")
    if P45:                                        # support ledge under the panel's top edge (the 2 mm past the light frame /
        rl = [T(146.6, 7.0), T(H + 1.0, 7.0), T(H + 1.0, Z_FRONT0), T(146.6, Z_FRONT0)]   # OLED PCBs, over the full width)
        s("sketch.create", plane="YZ", offset=str(round(-GAP, 3)), name="Rear ledge profile")
        s("sketch.line", points=[[round(a, 3), round(b_, 3)] for a, b_ in rl], closed=True)
        fin()
        s("solid.extrude", sketch="Rear ledge profile", distance=W + 2 * GAP, operation="new", body_name="Rear ledge", name="Rear ledge")
        LIPR = 6.0                                 # 6 mm over the panel (the logo top right starts 8.5 mm below the edge)
        zr_top = T(H, ZT)[1]
        # (2026-12-23, user's choice 2: no hard step to the CV plate, a 45 deg slope down to the rear block top instead)
        rim = [T(H - LIPR, ZL), T(H - LIPR, ZT), T(H, ZT), (PR[0] + 10.0 - 1.0, ZTOP),
               (PR[0] + 10.0 - 1.0, ZTOP - 2.0), (T(H, Z_FRONT0)[0] + 0.5, ZTOP - 2.0), T(H + 0.25, Z_FRONT0), T(H + 0.25, ZL)]   # 0.25 behind the panel   # PR+10 = CV strip start, PR+0.8 = rear block face
        s("sketch.create", plane="YZ", offset=str(round(-GAP, 3)), name="Rear rim profile")
        s("sketch.line", points=[[round(a, 3), round(b_, 3)] for a, b_ in rim], closed=True)
        fin()
        s("solid.extrude", sketch="Rear rim profile", distance=W + 2 * GAP, operation="new", body_name="Rear rim", name="Rear rim")
    # rear block between the cheeks: flat top flush with the panel's rear edge, rear wall, chamfer parallel to the cheeks'
    YRi = (T(H, Z_FRONT0)[0] + 0.5) if P45 else PR[0] + 0.8   # 45 deg: behind the panel end face's lower corner (it leans back more)
    s("sketch.create", plane="YZ", offset=str(round(-GAP, 3)), name="Rear block profile")
    s("sketch.line", points=[[round(a, 3), round(b_, 3)] for a, b_ in [[YRi, ZTOP], [Y_BACK - RB, ZTOP], [Y_BACK, ZTOP - RB], [Y_BACK, FLOOR],
                                                                      [Y_BACK - BACKW, FLOOR], [Y_BACK - BACKW, ZTOP - 6.0], [YRi, ZTOP - 6.0]]], closed=True)
    fin()
    s("solid.extrude", sketch="Rear block profile", distance=W + 2 * GAP, operation="new", body_name="Rear block", name="Rear block")
    if PRINT:                                      # service: the switch plate's rear edge hooks into a slot under the rear block
        hk = [T(H - 4.0, Z_PLATE0 - 0.3), T(H + 4.0, Z_PLATE0 - 0.3), T(H + 4.0, Z_PLATE1 + 0.3), T(H - 4.0, Z_PLATE1 + 0.3)]
        s("sketch.create", plane="YZ", offset=str(round(-GAP - 1.0, 3)), name="Plate hook slot profile")
        s("sketch.line", points=[[round(a, 3), round(b_, 3)] for a, b_ in hk], closed=True)
        fin()
        s("solid.extrude", sketch="Plate hook slot profile", distance=W + 2 * GAP + 2.0, operation="cut", targets=["Rear block"], name="Plate hook slot")
    # cleats on the inside of the cheeks carry the switch plate (screwed from below into the plate's margin). The left one is
    # only 4 mm wide: the left key PCB and its back connectors reach to X 3.95 under the plate (no margin screws on that side)
    # (printed 45 deg case: no cleats - the 3 mm end walls follow the plate line and carry it; a cleat only made a 1 / 5 mm
    #  thickening along the slope there, user 2026-12-23)
    for nm, x0, cw in (() if P45 else (("Cleat left", -GAP, 4.0), ("Cleat right", W + GAP - 8.0, 8.0))):
        a, b2 = T(8.0, Z_PLATE0), T(H - 8.0, Z_PLATE0)
        s("sketch.create", plane="YZ", offset=str(round(x0, 3)), name=nm + " profile")
        s("sketch.line", points=[[round(a[0], 3), round(a[1], 3)], [round(b2[0], 3), round(b2[1], 3)],
                                 [round(b2[0] + 10 * _s, 3), round(b2[1] - 10 * _c, 3)], [round(a[0] + 10 * _s, 3), round(a[1] - 10 * _c, 3)]], closed=True)
        fin()
        s("solid.extrude", sketch=nm + " profile", distance=cw, operation="new", body_name=nm, name=nm)
    if PRINT:
        EW = 3.0                                   # end wall: left key PCB reaches X 3.95 under the plate -> wall X -0.5 .. 2.5
        zf, zr = T(0, Z_PLATE0)[1], T(H, Z_PLATE0)[1]
        Y_EW = Y_BACK - BACKW - 2.0 - 1.0              # 1 mm in front of the rear plate (2 mm, inside the rear wall)
        if P45:                                    # under the front cover's bottom plane (ZB) up to the gutter, then the plate line
            ewp = [[Yrb, 1.0], [Yrb, T(yl(Yrb, ZB - 0.2), ZB - 0.2)[1]], list(T(-0.3, ZB - 0.2)), list(T(-0.3, Z_PLATE0)),
                   list(T(H, Z_PLATE0)), list(T(H + 4.0, Z_PLATE0 - 0.3)), list(T(H + 4.0, Z_PLATE1 + 0.3)),   # around the plate hook slot,
                   [Y_BACK - BACKW + 0.5, T(H + 4.0, Z_PLATE1 + 0.3)[1]], [Y_BACK - BACKW + 0.5, 1.0]]  # up into the rear block and the rear wall: no open slot
        else:
            ewp = [[Y_FRONT + 1.0, 1.0], [Y_FRONT + 1.0, zf], list(T(0, Z_PLATE0)), list(T(H, Z_PLATE0)), [Y_EW, zr], [Y_EW, 1.0]]
        # cheek screws M4: pan head inside, through the end wall, into an M4 insert (printed cheek) / wood insert (wooden cheek)
        CHEEK_SCREWS = [(Y_FRONT + 18.0, 16.0), (60.0, 16.0), (Y_EW - 6.5, 16.0), (Y_EW - 6.5, 66.0), (40.0, 40.0)]   # rear 2: in the rear body piece (behind Y 128)
        for nm, x0 in (("End wall left", -GAP), ("End wall right", W + GAP - EW)):
            s("sketch.create", plane="YZ", offset=str(round(x0, 3)), name=nm + " profile")
            s("sketch.line", points=[[round(a, 3), round(b_, 3)] for a, b_ in ewp], closed=True)
            fin()
            s("solid.extrude", sketch=nm + " profile", distance=EW, operation="new", body_name=nm, name=nm)
            for k, (sy, sz) in enumerate(CHEEK_SCREWS):
                s("solid.cylinder", base=[round(x0 - 0.1, 3), round(sy, 3), round(sz, 3)], axis=[1, 0, 0], diameter=4.5, height=EW + 0.2,
                  operation="cut", targets=[nm], name="%s screw %d" % (nm, k))
        FIX_Y, FIX_X = 8.0, ([] if P45 else [40.0, W - 40.0])   # plate front margin; 45 deg: the front cover holds the unit
        FIX_AX = [0.0, round(_s, 6), round(-_c, 6)]  # local -z: square to the plate, down to the floor
        for k, fx in enumerate(FIX_X):
            yp, zp = T(FIX_Y, Z_PLATE0)
            s("solid.cylinder", base=[round(fx, 3), round(yp, 3), round(zp, 3)], axis=FIX_AX, diameter=9.0,
              height=round((zp - FLOOR) / _c + 1.0, 3), operation="new", body_name="Front post %d" % k, name="Front post %d" % k)
            s("solid.cylinder", base=[round(fx, 3), round(yp + 0.5 * _s, 3), round(zp - 0.5 * _c, 3)], axis=[0.0, round(-_s, 6), round(_c, 6)],
              diameter=3.4, height=3.0, operation="cut", targets=["Switch plate"], name="Switch plate service hole %d" % k)
        for nm, xi, ax in (("Cheek left", -GAP, -1), ("Cheek right", W + GAP, 1)):
            for k, (sy, sz) in enumerate(CHEEK_SCREWS):     # heat-set M4 (5.6 x 8); in wood: M4 wood insert, same position
                s("solid.cylinder", base=[round(xi, 3), round(sy, 3), round(sz, 3)], axis=[ax, 0, 0], diameter=INS_M4, height=8.5,
                  operation="cut", targets=[nm], name="%s insert %d" % (nm, k))
        # tentacle sheen motif on the outer faces (wang_motief.py): 0.2 mm = 1 printed layer (cheek printed outer face up)
        _wm = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wang_motief.json")
        CHEEK_MOTIF = False                        # 2026-12-23: user: cheeks plain (motif kept in wang_motief.py / .svg)
        if CHEEK_MOTIF and os.path.exists(_wm):
            _loops = json.load(open(_wm))["loops"]
            for nm, xo, dirn in (("Cheek left", XL0, "positive"), ("Cheek right", XR0 + CHEEK, "negative")):
                s("sketch.create", plane="YZ", offset=str(round(xo, 3)), name=nm + " motif")
                for lp in _loops:
                    s("sketch.line", points=[[round(a, 3), round(b_, 3)] for a, b_ in lp], closed=True)
                fin()
                s("solid.extrude", sketch=nm + " motif", distance=0.2, direction=dirn, operation="cut", targets=[nm], name=nm + " motif cut")

# ---------------- rear I/O (stage 7): connector plate in a window of the rear wall, IO board above the core, CV board ----------------
# Mock-up blocks for the layout (step 1); the real boards replace them once io/ and cv/ exist. Seen from BEHIND, high X is left.
Y_IN = Y_BACK - BACKW                              # inner face of the rear wall
RP_T = 2.0                                         # rear connector plate (black FR4 like the front panel, from JLCPCB)
Y_F = Y_IN - RP_T                                  # inner face of that plate = front face of every connector
WIN = (8.0, FLOOR + 6.0, W - 8.0, PR[1] - 14.0)    # area the connector row is centred in (the real window follows the row)
def wall_hole(nm, x, z, d=None, w=None, h=None):
    if METAL and not nm.startswith("Rear plate M3"):   # metal hood: 0.5 mm extra all round (the rear wall is two bends away from the
        d = d and d + 1.0; w = w and w + 1.0; h = h and h + 1.0   # panel, the connectors sit on the IO board in the tub)
    if d: s("solid.cylinder", base=[round(x, 3), round(Y_F - 0.5, 3), round(z, 3)], axis=[0, 1, 0], diameter=d, height=RP_T + 1, operation="cut", targets=["Rear plate"], name=nm + " hole")
    else: box(nm + " hole", x - w / 2, Y_F - 0.5, z - h / 2, x + w / 2, Y_IN + 0.5, z + h / 2, operation="cut", targets=["Rear plate"])
# IO board: horizontal, 10 mm above the core (Discovery + parts), carried by long standoffs on the core's rear holes + floor posts
IO_Z = 44.0
IO_DEPTH = 62.0                                    # = io/build_io.py H (62: power supplies, USB hub and Teensy in the front band)
IO_Y0, IO_Y1 = Y_F - 0.5 - IO_DEPTH, Y_F - 0.5
# IO board from case X IO_X0 (10: room for the 4 USB-C host ports at the left end); the holes keep their case positions
# (case X = 20 + the old board x): the CV board's posts below depend on them
IO_X0 = 10.0
# (the three at case X 24 / 95 / 94.2 stand on the CV board and must not move; the floor posts at the rear edge sit in the
# connector gaps IN1|IIC4 and right of the rocker, the y-38 one right of the IIC1 PIC)
IO_HOLES = [(x + 20.0 - IO_X0, y) for x, y in [(4.0, 48.0), (75.0, 48.0), (252.0, 48.0), (354.5, 48.0), (448.0, 48.0),
            (74.2, 8.0), (269.95, 8.0), (365.95, 38.0), (449.0, 8.0)]]
box("IO PCB", IO_X0, IO_Y0, IO_Z, W - 6.0, IO_Y1, IO_Z + T_PCB, body_name="IO PCB", operation="new")
zt = IO_Z + T_PCB
# Teensy 4.1 on 2.5 mm headers (io/build_io.py TX0 = 112: board x 110.7-171.7, y 41.1-58.9), top incl. parts ~2 mm
box("Teensy 4.1", IO_X0 + 110.7, IO_Y1 - 58.9, zt + 2.5, IO_X0 + 171.7, IO_Y1 - 41.1, zt + 2.5 + 1.6 + 2.0, body_name="Teensy 4.1", operation="new")
DIN = (20.5, 20.0, 19.5)                           # right-angle PCB DIN socket (W, D, H) - CUI SDS-50J class, VERIFY
io = [("Power", "sw"), ("DC 12V", "dc"), ("USB", "usb"), ("SD", "sd")] + [("IIC%d" % i, "din5") for i in range(1, 5)] + \
     [(n, "din5") for n in ("IN1", "OUT1", "IN2", "OUT2", "IN3", "OUT3")] + [("IN4 PWR", "din8"), ("OUT4 BLM", "din8")] + \
     [("Reset", "rst"), ("Footswitch", "fs")] + [("USBH%d" % n, "usbh") for n in range(1, 5)]   # 4 USB-C host ports (no rear LEDs)
SPEC = {"sw": (13.0, 18.0, 19.0, dict(w=13.0, h=19.2)),     # snap-in rocker (KCD1 class), wired
        "fs": (18.2, 23.6, 18.2, dict(d=9.5)),              # 6.3 mm jack, PCB mount (footswitch)
        "rst": (7.5, 7.0, 5.0, dict(d=3.5)),                # right-angle tact switch, pushed with a pen
        "led": (5.0, 8.6, 6.0, dict(w=5.3, h=5.3)),         # 5x5 mm square LED (Kingbright L-1553), lying, flush
        "dc": (10.8, 15.5, 10.8, dict(d=8.2)),             # PJ-005A panel jack, 5/16"-32 thread, nut outside, wired
        "usb": (8.95, 9.2, 3.46, dict(w=9.6, h=4.0)),      # USB-C GCT USB4085 (THT), face flush with the plate outside
        "usbh": (8.95, 9.2, 3.46, dict(w=9.6, h=4.0)),     # same receptacle as USB host port (Teensy 4.1 + TUSB2046B hub)
        "sd": (28.0, 30.5, 3.0, dict(w=28.6, h=3.6)),      # full-size SD Hirose DM1AA push-push, face flush with the plate outside
        "din5": DIN + (dict(d=16.0),), "din8": DIN + (dict(d=16.0),)}
FLUSH = {"usb", "usbh", "sd", "led", "fs"}                              # these stick through the plate (front face at Y_IN), the rest stop at Y_F
GROUP_START = {"Power", "IIC1", "IN1", "USBH1"}
POST_X = 94.2                                      # IO post at the rear edge that stands on the CV board (IO_HOLES (74.2, 8) + 20): fixed
POST_GAP = 9.0                                     # Reset | post | Footswitch
GROUP_GAP, ITEM_GAP, LED_PITCH, USBH_PITCH = 7.5, 5.5, 8.5, 13.0   # USB-C plug overmolds are ~12.5 wide
u, prev, pos = 0.0, None, []                       # u = distance from the left end seen from behind (= -X)
for nm, kind in io:
    w = SPEC[kind][0]
    if prev is not None:
        if nm in GROUP_START: u += GROUP_GAP + w / 2
        elif kind.startswith("din") and prev[0].startswith("din"): u += 22.0 - prev[1] / 2      # centre to centre 22
        elif kind == "led" and prev[0] == "led": u += LED_PITCH - prev[1] / 2
        elif kind == "usbh" and prev[0] == "usbh": u += USBH_PITCH - prev[1] / 2
        elif nm == "Footswitch": u += POST_GAP + w / 2
        else: u += ITEM_GAP + w / 2
    else: u = w / 2
    pos.append((nm, kind, u)); u += w / 2; prev = (kind, w)
# the row is placed so that the fixed IO post sits in the middle of the Reset | Footswitch gap
_ur = [uu + SPEC[k][0] / 2 for n, k, uu in pos if n == "Reset"][0]; _uf = [uu - SPEC[k][0] / 2 for n, k, uu in pos if n == "Footswitch"][0]
x0 = POST_X + (_ur + _uf) / 2
# Window in the wood: the connector row + 5 mm at the ends (rocker / LEDs: no plug shells there), Z zt-4 .. zt+24
# (room around the DIN plug shells, ~20 mm); the black
# FR4 rear plate (2 mm, inside the wall) is 10 mm larger all round and screwed to the inside of the wall with M3 pan
# heads (wood screw / insert / nut, independent of the case material); the connectors only pass through its holes.
RWIN = (x0 - u - 5.0, zt - 4.0, x0 + 5.0, zt + 24.0)
RLIP, RLIP_X = 10.0, 8.5                           # lip top/bottom; 8.5 at the ends (the plate must stay between the cheeks)
RPLATE = (RWIN[0] - RLIP_X, RWIN[1] - RLIP, RWIN[2] + RLIP_X, RWIN[3] + RLIP)
if PRINT:   # printed case: the right end wall (3 mm) runs into the rear wall (no open slot), so the plate stops 0.3 mm before it
    RPLATE = (-GAP + 3.0 + 0.3, RPLATE[1], W + GAP - 3.0 - 0.3, RPLATE[3])   # both ends 0.3 mm from the end walls
if METAL:
    box("Rear plate", -GAP, Y_IN - TS, FLOOR, W + GAP, Y_IN, PR[1] - TS, body_name="Rear plate", operation="new")
else:
    box("Rear window", RWIN[0], Y_IN - 1, RWIN[1], RWIN[2], Y_BACK + 1, RWIN[3], operation="cut", targets=["Rear block"])
    box("Rear plate", RPLATE[0], Y_F, RPLATE[1], RPLATE[2], Y_IN, RPLATE[3], body_name="Rear plate", operation="new")
nsx = 6                                            # M3 holes along top and bottom (5 mm from the plate edge) + 1 per end
RSCREWS = [(RPLATE[0] + RLIP_X / 2 + i * (RPLATE[2] - RPLATE[0] - RLIP_X) / (nsx - 1), z) for i in range(nsx) for z in (RPLATE[1] + 5.0, RPLATE[3] - 5.0)]
RSCREWS += [(x, (RPLATE[1] + RPLATE[3]) / 2) for x in ((RPLATE[0] + RLIP_X / 2,) if PRINT else (RPLATE[0] + RLIP_X / 2, RPLATE[2] - RLIP_X / 2))]
# (printed: the right lip is only 6 mm, an insert beside the window would leave 0.7 mm wall; the top/bottom rows hold it)
for k, (x, z) in enumerate([] if METAL else RSCREWS):
    wall_hole("Rear plate M3 %d" % k, x, z, d=3.2)
for nm, kind, uu in pos:
    w, d, h, hole = SPEC[kind]; x = x0 - uu
    yf = Y_IN if kind in FLUSH else Y_F
    z0 = zt + (1.1 if kind == "dc" else 0.0)       # the panel DC jack hangs free above the board
    box(nm, x - w / 2, yf - d, z0, x + w / 2, yf, z0 + h, body_name=nm, operation="new")
    wall_hole(nm, x, z0 + (10.0 if kind.startswith("din") else h / 2), **hole)
if METAL:                                          # ventilation only at the hot spots, rear wall only: 5 slots 3 x 12 mm low (inlet) and
    # 5 high (outlet) behind the buck converters: U11/U12 (LEDs + logic, IO board x 393 + L at +8.9) and U13 (USB, x 37.5)
    # next to the CV board's +-12 V converter
    for spot, xc in (("bucks", IO_X0 + 393.0 + 4.5), ("usb", IO_X0 + 37.5 + 4.5)):
        for row, zc in (("low", FLOOR + 17.0), ("high", PR[1] - TS - 9.0)):
            for k in range(5):
                xv = xc + 8.0 * (k - 2)
                box("Vent %s %s %d" % (spot, row, k), xv - 1.5, Y_IN - TS - 0.5, zc - 6.0, xv + 1.5, Y_IN + 0.5, zc + 6.0, operation="cut", targets=["Rear plate"])
if METAL:                                          # earth: M4 press stud in the floor under the DC jack (ring lug -> IO GND);
    _xd = [x0 - uu for nm, kind, uu in pos if nm == "DC 12V"][0]   # on the tub, so it stays with the IO board when the hood comes off
    s("solid.cylinder", base=[round(_xd, 3), round(Y_IN - 20.0, 3), FLOOR], axis=[0, 0, 1], diameter=4.0, height=10.0,
      operation="new", body_name="Earth stud", name="Earth stud")
if not METAL and not PRINT: json.dump({"rear_plate": [round(v, 3) for v in RPLATE], "rear_window": [round(v, 3) for v in RWIN],
           "rear_screws": [[round(x, 3), round(z, 3)] for x, z in RSCREWS], "y_inner": round(Y_IN, 3), "zt": round(zt, 3),
           "io_depth": IO_DEPTH, "io_holes": IO_HOLES, "io_x0": IO_X0, "io_x1": round(W - 6.0, 3), "io_rear_y": round(IO_Y1, 3), "core_x": [CX0, CX0 + 140.0],
           "items": [{"name": nm, "kind": kind, "x": round(x0 - uu, 3), "z": round(zt + (1.1 if kind == "dc" else 0.0) + (10.0 if kind.startswith("din") else SPEC[kind][2] / 2), 3),
                      "hole": SPEC[kind][3]} for nm, kind, uu in pos]},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rear_layout.json"), "w"), indent=1)
print("rear row %.1f mm long, %.1f mm from the window edges" % (u, (WIN[2] - WIN[0] - u) / 2))
x = x0 - u
IO_X_END = x
# IO mounting holes (board coordinates: x from the left end, y from the rear edge) - M3 posts from the floor, or from the
# CV board where it lies underneath; none over the core (X 120-260). io/build_io.py reads them from rear_layout.json.
CVB = (10.0, 117.0, Y_F - 62.0, Y_F - 2.0)         # CV board X0, X1, Y0, Y1 (see below)
for k, (hx, hy) in enumerate(IO_HOLES):
    px, py = IO_X0 + hx, IO_Y1 - hy
    z0 = FLOOR + 5.0 + T_PCB if CVB[0] < px < CVB[1] and CVB[2] < py < CVB[3] else FLOOR + FB
    if z0 == FLOOR + FB: FLOOR_POSTS.append((px, py, FB))
    s("solid.cylinder", base=[round(px, 3), round(py, 3), round(z0, 3)], diameter=5.5, height=round(IO_Z - z0, 3), operation="new", body_name="IO standoff %d" % (k + 1), name="IO standoff %d" % k)
# CV: 16 jacks in ONE row on the flat top behind the panel, each one straight behind its GP key (CV n / Gate n
# alternate: GP1 = CV1, GP2 = Gate1, ...). Black FR4 strip flush in a window of the wood; Thonkiconn PJ398SM on a narrow
# jack board under it. The DAC / op-amp / +-12 V electronics sit on the CV board on the floor next to the core (ribbon).
TOP_Y0, TOP_Y1 = PR[0] + 10.0, Y_BACK - RB - 3.0   # usable top strip (the key PCBs' rear edge reaches ~PR+8 under it)
LY = TOP_Y0 + 7.0                                  # front row (player side): LEDs + uni/bipolar slide switches
JY = LY + 12.0                                     # jack row behind it (switch half 5.55 + jack half 4.5 + 2)
GPX = [P(x, 0)[0] for x in CX]                     # world X of the 16 GP key columns
# The strip + jack board are ONE module that does not depend on the case material: the jack board hangs under the strip
# on 5 M3 standoffs (left of jack 1, the 3 gaps between the jack groups, right of jack 16; screws from the top through
# the strip), the jack nuts clamp the strip too. Only the strip's two end tabs touch the case: a 2 mm rebate, 2x M2.5
# countersunk per end (wood screw, nut/tapped hole in metal, heat insert in a print). Opening in the top: STRIP_OPEN.
SX0, SX1 = GPX[0] - 23.0, GPX[-1] + 23.0           # strip (end tabs reach 6 mm over the case top)
STRIP_OPEN = (GPX[0] - 15.5, GPX[-1] + 15.0)        # clears the outer standoffs (d 5.5 at -12 / +11.5); end tabs 7.5 / 8 mm
JD = 10.5                                          # WQP-518MA (Thonkiconn) depth below the panel = standoff length, VERIFY
JACK_XL, JACK_XR = 41.0, GPX[-1] + 15.0            # jack board reaches left under the case top (2x20 ribbon header)
JZ1 = ZTOP - 2.0                                  # underside of the strip
gaps = [(GPX[i] + GPX[i + 1]) / 2 - 0.75 for i in range(len(GPX) - 1) if GPX[i + 1] - GPX[i] > 25.0]
JACK_SO = [GPX[0] - 12.0] + gaps + [GPX[-1] + 11.5]  # standoff X (jack pads span bushing -7.5 .. +6.0)
STRIP_SCREWS = [(x, y) for x in ((SX0 + STRIP_OPEN[0]) / 2, (SX1 + STRIP_OPEN[1]) / 2) for y in ((TOP_Y0 + TOP_Y1) / 2 - 6.0, (TOP_Y0 + TOP_Y1) / 2 + 6.0)]   # M2 countersunk (head 3.8) in the middle of the tabs
SKT = "Rear block" if METAL else "CV strip"
if not METAL:
  box("CV strip rebate", SX0, TOP_Y0, ZTOP - 2.0, SX1, TOP_Y1, ZTOP + 1.0, operation="cut", targets=["Rear block"])
  box("CV strip window", STRIP_OPEN[0], TOP_Y0, ZTOP - 7.0, STRIP_OPEN[1], TOP_Y1, ZTOP + 1.0, operation="cut", targets=["Rear block"])
  if PRINT:
    # (2026-12-23) cross ribs over the window at the rebate floor level, in the free columns between the jack groups: they tie
    # the narrow bar in front of the window (it carries the panel's rear ledge and rim and ended free at the centre seam) to
    # the rear wall every 40-50 mm and carry the CV plate (also under its lap). 5 mm wide, >= 1.5 mm from every part.
    for k, xc in enumerate((150.7, 196.2, 242.3, 287.2, 332.7, 378.2, 423.7)):   # 242.3: just right of the seam (239.4), 1.8 mm from CV4
        box("CV rib %d" % k, xc - 2.5, TOP_Y0 - 0.5, ZTOP - 6.0, xc + 2.5, TOP_Y1 + 0.5, ZTOP - 2.0, operation="join", targets=["Rear block"])
  box("CV strip", SX0, TOP_Y0, ZTOP - 2.0, SX1, TOP_Y1, ZTOP, body_name="CV strip", operation="new")
for k, (x, y) in enumerate([] if METAL or PRINT else STRIP_SCREWS):
    s("solid.cylinder", base=[round(x, 3), round(y, 3), round(ZTOP - 2.5, 3)], diameter=2.4, height=3.0, operation="cut", targets=["CV strip"], name="CV strip screw %d" % k)
if PRINT:
    # printed case: nothing screwed on top of the CV plate. The jack board hangs on its 16 jacks (the jack nuts clamp plate
    # and board, as on a Eurorack module: no standoffs / top screws); each end tab gets 2 bosses that sit in holes in the
    # rebate floor, M2 heat-set insert, M2 x 5 + an M3 washer (OD 7, spans the 6.2 hole) from below (reachable with the top
    # unit out). The boss ends 0.3 mm above the rear block's underside so the washer bears on the case, not on the boss.
    # Aluminium plate later: M2 press-in studs (PEM FH-M2) at the same spots, nut + M3 washer from below.
    for k, (x, y) in enumerate(STRIP_SCREWS):
        s("solid.cylinder", base=[round(x, 3), round(y, 3), round(ZTOP - 5.7, 3)], diameter=5.6, height=3.7, operation="join", targets=["CV strip"], name="CV plate boss %d" % k)
        s("solid.cylinder", base=[round(x, 3), round(y, 3), round(ZTOP - 5.8, 3)], diameter=INS_M2, height=4.6, operation="cut", targets=["CV strip"], name="CV plate insert %d" % k)
        s("solid.cylinder", base=[round(x, 3), round(y, 3), round(ZTOP - 7.0, 3)], diameter=6.2, height=6.0, operation="cut", targets=["Rear block"], name="CV plate boss hole %d" % k)
for k, x in enumerate([] if METAL or PRINT else JACK_SO):
    s("solid.cylinder", base=[round(x, 3), round(JY, 3), round(ZTOP - 2.5, 3)], diameter=3.2, height=3.0, operation="cut", targets=["CV strip"], name="CV strip M3 %d" % k)
for k, x in enumerate([] if METAL or PRINT else JACK_SO):    # the black countersunk M3 screws in those holes (flush with the strip)
    s("solid.cylinder", base=[round(x, 3), round(JY, 3), round(ZTOP - 2.0, 3)], diameter=3.2, height=2.0,
      operation="new" if k == 0 else "join", **({"body_name": "CV strip screws"} if k == 0 else {"targets": ["CV strip screws"]}), name="CV strip screw M3 %d" % k)
box("CV jack PCB", JACK_XL, TOP_Y0 + 0.5, JZ1 - JD - T_PCB, JACK_XR, TOP_Y1 - 0.5, JZ1 - JD, body_name="CV jack PCB", operation="new")
for k, xg in enumerate(GPX):
    nm = ("CV%d" if k % 2 == 0 else "Gate%d") % (k // 2 + 1)
    box(nm, xg - 4.5, JY - 4.5, JZ1 - JD, xg + 4.5, JY + 4.5, JZ1, body_name=nm, operation="new")
    s("solid.cylinder", base=[round(xg, 3), round(JY, 3), round(JZ1 - 0.5, 3)], diameter=6.2, height=3.0, operation="cut", targets=[SKT], name=nm + " hole")
    # LED in front of every jack (CV: bicolour red/green, gate: yellow), 3 mm in a 3.1 mm hole, top 0.5 mm under the strip top
    s("solid.cylinder", base=[round(xg, 3), round(LY, 3), round(JZ1 - 0.5, 3)], diameter=3.1, height=3.0, operation="cut", targets=[SKT], name=nm + " LED hole")
    s("solid.cylinder", base=[round(xg, 3), round(LY, 3), round(JZ1 - JD, 3)], diameter=3.0, height=JD + 1.5,
      operation="new", body_name=nm + " LED", name=nm + " LED")
SW_X = [(GPX[2 * i] + GPX[2 * i + 1]) / 2 for i in range(8)]   # uni/bipolar slide switch between the CV and gate LED
for i, x in enumerate(SW_X):                       # Same Sky SLW-111629-7A-D: body 11.1 x 6.2 x 5.5, knob 2 x 3.8 x 7 (flush), slides along X 2.2
    box("CV%d switch" % (i + 1), x - 5.55, LY - 3.1, JZ1 - JD, x + 5.55, LY + 3.1, JZ1 - JD + 5.5, body_name="CV%d switch" % (i + 1), operation="new")
    box("CV%d knob" % (i + 1), x - 1.0, LY - 1.9, JZ1 - JD + 5.5, x + 1.0, LY + 1.9, JZ1 + 2.0, operation="join", targets=["CV%d switch" % (i + 1)])
    box("CV%d slot" % (i + 1), x - 2.3, LY - 2.1, JZ1 - 0.5, x + 2.3, LY + 2.1, JZ1 + 2.5, operation="cut", targets=[SKT])
# CV electronics on the floor left of the core: 8-ch DAC (J19), op-amps 0-10 V, +-12 V DC-DC, gate drivers
box("CV board", CVB[0], CVB[2], FLOOR + 5.0, CVB[1], CVB[3], FLOOR + 5.0 + T_PCB, body_name="CV board", operation="new")
# 5 mm floor standoffs under the CV board's 4 holes (cv/build_cv.py: the IO posts that stand on it + one corner) and the
# 6.5 mm standoff from the jack board's M3 hole up to the wooden top (cvjack/build_cvjack.py H1)
CV_HOLES = [(IO_X0 + hx - CVB[0], CVB[3] - (IO_Y1 - hy)) for hx, hy in IO_HOLES]
CV_HOLES = [(x, y) for x, y in CV_HOLES if 0 < x < CVB[1] - CVB[0] and 0 < y < CVB[3] - CVB[2]] + [(4.0, 4.0)]
for k, (hx, hy) in enumerate(CV_HOLES):           # printed case: 5 mm floor bosses instead (M3 x 8 / the IO post's thread)
    FLOOR_POSTS.append((CVB[0] + hx, CVB[3] - hy, 5.0))
    if PRINT: continue
    s("solid.cylinder", base=[round(CVB[0] + hx, 3), round(CVB[3] - hy, 3), FLOOR], diameter=5.5, height=5.0,
      operation="new" if k == 0 else "join", **({"body_name": "CV standoffs"} if k == 0 else {"targets": ["CV standoffs"]}),
      name="CV standoff %d" % k)
for k, x in enumerate([] if PRINT else JACK_SO):   # jack board -> strip (module), M3 female-female, length JD
    s("solid.cylinder", base=[round(x, 3), round(JY, 3), JZ1 - JD], diameter=5.5, height=JD,
      **({"operation": "new", "body_name": "CV standoffs"} if (PRINT and k == 0) else {"operation": "join", "targets": ["CV standoffs"]}),
      name="CV jack standoff %d" % k)
if not METAL and not PRINT: json.dump({"gp_x": [round(x, 3) for x in GPX], "strip": [round(SX0, 3), round(TOP_Y0, 3), round(SX1, 3), round(TOP_Y1, 3)],
           "jack_y": round(JY, 3), "led_y": round(LY, 3), "switch_x": [round(x, 3) for x in SW_X], "jack_depth": JD, "jack_board_x": [JACK_XL, round(JACK_XR, 3)],
           "jack_standoffs_x": [round(x, 3) for x in JACK_SO], "strip_screws": [[round(x, 3), round(y, 3)] for x, y in STRIP_SCREWS],
           "strip_open_x": [round(x, 3) for x in STRIP_OPEN], "cv_board": [round(v, 3) for v in CVB]},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cv_layout.json"), "w"), indent=1)
print("CV strip X %.1f-%.1f Y %.1f-%.1f (%.1f deep), jack PCB underside Z %.1f, DIN tops Z %.1f" % (
    SX0, SX1, TOP_Y0, TOP_Y1, TOP_Y1 - TOP_Y0, JZ1 - JD - T_PCB, zt + DIN[2]))
print("rear plate X %.1f-%.1f Z %.1f-%.1f; IO board X 10-%.1f (connectors to %.1f) Z %.1f; core top %.1f" % (
    RPLATE[0], RPLATE[2], RPLATE[1], RPLATE[3], W - 6.0, IO_X_END, IO_Z, Z_CORE + T_PCB + 12.6 + 8.0))

# clearance check: underside of the back connectors (local z = -T_PCB - 9) above the core / Discovery (+ ~8 mm parts on it)
core_top = Z_CORE + T_PCB + 12.6 + 8.0
y_core_front = CORE_POS()[1]
conn_under = T(0, -T_PCB - 9.0)
z_at = lambda Y: conn_under[1] + (Y - conn_under[0]) * math.tan(math.radians(TILT))
print("case %.1f x %.1f, front %.1f mm, rear %.1f mm high; core top %.1f, connectors above core front edge at %.1f (clearance %.1f)" % (
    W + 2 * (GAP + CHEEK), Y_BACK - Y_FRONT, PF[1] if METAL else c0, PR[1] if METAL else Z_REAR, core_top, z_at(y_core_front), z_at(y_core_front) - core_top))
if PRINT:
    s("solid.combine", target="Floor", tools=["Front rail", "Rear block"] + ([] if P45 else ["Cleat left", "Cleat right"]) + ["End wall left", "End wall right"]
      + ["Front post %d" % k for k in range(len(FIX_X))] + (["Rear ledge", "Rear rim"] if P45 else []),
      operation="join", name="Body join")
    XS = round(W / 2, 3)                               # centre seam
    s("solid.split_body", body="Floor", plane={"origin": [XS, 0, 0], "normal": [1, 0, 0]}, body_names=["Body L"], name="Body split")
    s("body.rename", bodies=["Floor"], name="Body R")  # the split names the new (left) piece; the right one keeps "Floor"
    # bowtie keys (glued, 0.15 mm clearance): floor underside x2, back of the front rail, inside of the rear wall
    def bowtie(L=30.0, w0=8.0, w1=16.0, c=0.0):
        a, b = L / 2 - c, (w1 / 2) - c
        return [(-a, -b), (-a, b), (0.0, w0 / 2 - c), (a, b), (a, -b), (0.0, -(w0 / 2 - c))]
    DEPTH, KT = 3.2, 3.0
    for k, yk in enumerate((25.0, 120.0)):             # floor, from below
        for nm, c, op in (("Bowtie floor %d pocket" % k, 0.0, "cut"), ("Bowtie floor %d" % k, 0.15, "new")):
            s("sketch.create", plane="XY", offset="0", name=nm + " sketch")
            s("sketch.line", points=[[round(XS + u, 3), round(yk + v, 3)] for u, v in bowtie(c=c)], closed=True); fin()
            kw = dict(operation="cut", targets=["Body L", "Body R"]) if op == "cut" else dict(operation="new", body_name=nm)
            s("solid.extrude", sketch=nm + " sketch", distance=DEPTH if op == "cut" else KT, name=nm, **kw)
    for tag, y0, zc in ():                        # (rail / rear-wall keys dropped 2026-12-23: the screw lugs are there now)
        for nm, c, op in (("Bowtie %s pocket" % tag, 0.0, "cut"), ("Bowtie %s" % tag, 0.15, "new")):
            s("sketch.create", plane="XZ", offset="0", name=nm + " sketch")
            s("sketch.line", points=[[round(XS + u, 3), round(-(zc + v), 3)] for u, v in bowtie(c=c)], closed=True); fin()
            yy = y0 if (tag == "rail" or op == "cut") else y0
            kw = dict(operation="cut", targets=["Body L", "Body R"]) if op == "cut" else dict(operation="new", body_name=nm)
            s("solid.extrude", sketch=nm + " sketch", distance=DEPTH if op == "cut" else KT, start_offset=round(yy, 3), name=nm, **kw)
    # floor bosses under every floor standoff (core 4, CV board 4, IO posts on the floor): 9 x 3 mm, heat-set M3 4.0 x 5.5
    # (boss + floor 9 mm: the floor stays closed underneath, 3.5 mm left); metal M3 standoffs 3 mm shorter than before
    for k, (bx, by, bh) in enumerate(FLOOR_POSTS):
        tgt = ["Body L" if bx < XS else "Body R"]
        s("solid.cylinder", base=[round(bx, 3), round(by, 3), FLOOR], diameter=9.0, height=bh, operation="join", targets=tgt, name="Floor boss %d" % k)
        if P45:     # (2026-12-24) the rear body piece prints standing on its rear wall: a 60 deg chin on the boss's rear side
            #        (its underside in the print) instead of a horizontal cylinder bottom that needs a tall support tree
            nm = "Floor boss chin %d" % k
            s("sketch.create", plane="YZ", offset=str(round(bx - 4.5, 3)), name=nm + " profile")
            s("sketch.line", points=[[round(by, 3), round(FLOOR - 0.5, 3)], [round(by, 3), round(FLOOR + bh, 3)],
                                     [round(by + 4.5, 3), round(FLOOR + bh, 3)],
                                     [round(min(by + 4.5 + bh * 1.732 + 0.5, Y_BACK - 1.5), 3), round(FLOOR - 0.5, 3)]], closed=True)
            fin()
            s("solid.extrude", sketch=nm + " profile", distance=9.0, operation="join", targets=tgt, name=nm)
        s("solid.cylinder", base=[round(bx, 3), round(by, 3), round(FLOOR + bh - 6.5, 3)], diameter=INS_M3, height=6.6, operation="cut", targets=tgt, name="Floor insert %d" % k)
    print("floor bosses:", len(FLOOR_POSTS))
    # service screws: M3 bore through post + floor, counterbore 6.5 x 4 (along the axis) in the underside
    for k, fx in enumerate(FIX_X):
        yp, zp = T(FIX_Y, Z_PLATE0); L = zp / _c       # plate underside -> floor underside along the axis
        tgt = ["Body L" if fx < XS else "Body R"]
        s("solid.cylinder", base=[round(fx, 3), round(yp, 3), round(zp + 0.5, 3)], axis=FIX_AX, diameter=3.4, height=round(L + 2.0, 3),
          operation="cut", targets=tgt, name="Service bore %d" % k)
        ey = yp + _s * (L + 1.0)
        s("solid.cylinder", base=[round(fx, 3), round(ey, 3), round(-_c * 1.0, 3)], axis=[0.0, round(-_s, 6), round(_c, 6)], diameter=6.5,
          height=5.0, operation="cut", targets=tgt, name="Service counterbore %d" % k)
    if P45:
        # front cover: 2 halves (seam = the body seam), 4 x M3 per half from the underside, vertical, through the floor and the
        # rail core into a heat-set M3x6x5 in the cover; the screws next to the seam pull the halves tight against each other
        s("solid.split_body", body="Front cover", plane={"origin": [XS, 0, 0], "normal": [1, 0, 0]}, body_names=["Front cover L"], name="Front cover split")
        s("body.rename", bodies=["Front cover"], name="Front cover R")
        YV = (Y_FRONT + CT + Yrb) / 2 + 0.6          # rail core middle + 0.6: the counterbore keeps 0.9 mm to the floor's front face
        zc = T(yl(YV, ZB), ZB)[1]                     # cover bottom plane above that line
        for k, xv in enumerate([30.0, 95.0, 160.0, XS - 18.0, XS + 18.0, W - 160.0, W - 95.0, W - 30.0]):
            half, ch = ("Body L", "Front cover L") if xv < XS else ("Body R", "Front cover R")
            s("solid.cylinder", base=[round(xv, 3), round(YV, 3), -0.1], diameter=3.4, height=round(zc + 3.0, 3), operation="cut", targets=[half], name="Cover screw bore %d" % k)   # fully through the 45 deg rail top
            s("solid.cylinder", base=[round(xv, 3), round(YV, 3), -0.1], diameter=6.0, height=4.1, operation="cut", targets=[half], name="Cover screw counterbore %d" % k)   # M3 pan head 5.6
            s("solid.cylinder", base=[round(xv, 3), round(YV, 3), round(zc - 1.0, 3)], diameter=INS_M3, height=7.5, operation="cut", targets=[ch], name="Cover insert %d" % k)
        print("front cover: M3 x %.0f from the underside (rail %.1f mm high at the screws, insert 6.5 deep)" % (zc - 4.0 + 5.0, zc))
    # centre seam screws (user: everything screwed into a threaded insert): lug with counterbored M3 hole on Body L, block
    # with a heat-set M3 (4.0 x 5.5) on Body R, screw M3 x 16 along +X from the left half's inside; pulls the seam tight,
    # glue optional. Behind the front rail, on the floor in front of the core, under the rear block's rear strip.
    yr0 = PF[0] - GAP                                    # back face of the front rail
    y_core = CORE_POS()[1]
    LUGS = [(yr0 - 1.0, yr0 + 12.0, FLOOR, FLOOR + 12.0),                     # (y0, y1, z0, z1)
            ((yr0 + 12.0 + y_core) / 2 - 6.0, (yr0 + 12.0 + y_core) / 2 + 6.0, FLOOR - 1.0, FLOOR + 11.0),
            (TOP_Y1 + 0.5, Y_BACK - BACKW + 1.0, ZTOP - 6.0 - 11.0, ZTOP - 5.0)]
    for k, (y0, y1, z0, z1) in enumerate(LUGS):
        yc, zc = (y0 + y1) / 2, (z0 + z1) / 2
        if k == 2:      # only 5.5 mm in front of the rear wall: screw axis against the wall, the counterbore runs into the wall
            yc = Y_BACK - BACKW - 0.05
        box("Seam lug L %d" % k, XS - 12.0, y0, z0, XS, y1, z1, operation="join", targets=["Body L"])
        box("Seam lug R %d" % k, XS, y0, z0, XS + 10.0, y1, z1, operation="join", targets=["Body R"])
        s("solid.cylinder", base=[round(XS - 12.1, 3), round(yc, 3), round(zc, 3)], axis=[1, 0, 0], diameter=3.4, height=12.2,
          operation="cut", targets=["Body L"], name="Seam lug hole %d" % k)
        s("solid.cylinder", base=[round(XS - 12.1, 3), round(yc, 3), round(zc, 3)], axis=[1, 0, 0], diameter=6.5, height=4.1,
          operation="cut", targets=["Body L"], name="Seam lug counterbore %d" % k)   # M3 x 16: tip 6.1 mm past the seam
        s("solid.cylinder", base=[round(XS, 3), round(yc, 3), round(zc, 3)], axis=[1, 0, 0], diameter=INS_M3, height=7.5,
          operation="cut", targets=["Body R"], name="Seam lug insert %d" % k)
    # (2026-12-24, printed standing on the rear wall) 45 deg wedges behind the two floor lugs instead of a flat 12 mm ceiling
    for k in (0, 1):
        y0, y1, z0, z1 = LUGS[k]
        for half, x0, dx in (("Body L", XS - 12.0, 12.0), ("Body R", XS, 10.0)):
            nm = "Seam lug wedge %d %s" % (k, half[-1])
            s("sketch.create", plane="YZ", offset=str(round(x0, 3)), name=nm + " profile")
            s("sketch.line", points=[[round(y1 - 0.5, 3), round(FLOOR - 0.5, 3)], [round(y1 - 0.5, 3), round(z1, 3)],
                                     [round(y1 + z1 - FLOOR, 3), round(FLOOR - 0.5, 3)]], closed=True)
            fin()
            s("solid.extrude", sketch=nm + " profile", distance=dx, operation="join", targets=[half], name=nm)
    # rear plate: M3 heat-set inserts (4.0 x 4.5) in the inside of the rear wall instead of screws through it
    for k, (x, z) in enumerate(RSCREWS):
        s("solid.cylinder", base=[round(x, 3), round(Y_BACK - BACKW, 3), round(z, 3)], axis=[0, 1, 0], diameter=INS_M3, height=4.5,
          operation="cut", targets=["Body L" if x < XS else "Body R"], name="Rear plate insert %d" % k)
    # printed rear plate (476 mm) and CV plate (376 mm) are longer than the bed: 2 halves each, joined by a half-lap (the
    # outer half of the right piece lies over the inner half of the left one: one straight hairline outside, both halves
    # held flush). No screw between the halves: each half is fixed on its own (rear plate: inserts in the rear wall; CV
    # plate: the M2 end tab + the 16 jack nuts on the one jack board that spans both halves). Aluminium later: 1 piece.
    def lap_split(body, xs, w, y0, y1, z0, z1):
        s("solid.split_body", body=body, plane={"origin": [round(xs + w, 3), 0, 0], "normal": [1, 0, 0]}, body_names=[body + " L"], name=body + " split")
        s("body.rename", bodies=[body], name=body + " R")           # the split names the left piece; the right keeps the name
        box(body + " lap cut", xs, y0, z0, xs + w, y1, z1, operation="cut", targets=[body + " L"])
        box(body + " lap", xs, y0, z0, xs + w, y1, z1, operation="join", targets=[body + " R"])
    # rear plate: between the IN2 and OUT1 DIN holes (6 mm apart): 3 mm lap, 1.5 mm left to each hole; outer half = Y_IN side
    RS_X = 241.4
    lap_split("Rear plate", RS_X, 3.0, Y_IN - 1.0, Y_IN, RPLATE[1], RPLATE[3])
    # CV plate: in the gap between jack groups 2 and 3 (~27 mm free), 6 mm lap; outer half = the top
    CS_X = (GPX[7] + GPX[8]) / 2 - 3.0
    lap_split("CV strip", CS_X, 6.0, TOP_Y0, TOP_Y1, ZTOP - 1.0, ZTOP)
    print("rear plate halves %.1f / %.1f mm, CV plate halves %.1f / %.1f mm" % (RS_X + 3.0 - RPLATE[0], RPLATE[2] - RS_X,
                                                                             CS_X + 6.0 - SX0, SX1 - CS_X))
    # (2026-12-24) every body half in 2 pieces along the line between the "tub" and the "back" (user: not across the middle
    # of the floor): the FRONT piece = floor (to Y 128) + rail + gutter + end walls up to Z 120, prints floor down; the REAR
    # piece = rear wall + floor strip + top slab with the CV opening, rear rim, ledge and hook + the end walls' rear strip and
    # top corner, prints standing on its rear wall (~60 mm). Seams: vertical in the end walls at Y 128 and across the floor
    # underside, horizontal at Z 120 under the top slab - all behind the cheeks or inside. One piece failed both ways
    # (floor down: the top slab on tall trees warped; rear wall down: the gutter on tall trees).
    # Joined per half by the cheek (screws in both pieces), 2 low floor lugs (M2 x 16 from the front into an M2x4x3.2
    # insert in the rear lug; under the core / CV board, which sit 5 mm above the floor) and 2 bowtie keys under the floor.
    YSPLIT, ZSPLIT = 128.0, 120.0
    for k, xl in enumerate((55.0, 180.0, 330.0, 430.0)):
        half = "Body L" if xl < XS else "Body R"
        zc = FLOOR + 2.0
        box("Split lug front %d" % k, xl - 5.0, YSPLIT - 12.0, FLOOR - 0.5, xl + 5.0, YSPLIT, FLOOR + 4.5, operation="join", targets=[half])
        box("Split lug rear %d" % k, xl - 5.0, YSPLIT, FLOOR - 0.5, xl + 5.0, YSPLIT + 10.0, FLOOR + 4.5, operation="join", targets=[half])
        nm = "Split lug wedge %d" % k    # 60 deg under the rear lug (the rear piece prints standing on its rear wall)
        s("sketch.create", plane="YZ", offset=str(round(xl - 5.0, 3)), name=nm + " profile")
        s("sketch.line", points=[[YSPLIT + 9.5, FLOOR - 0.5], [YSPLIT + 9.5, FLOOR + 4.5],
                                 [round(min(YSPLIT + 10.0 + 5.0 * 1.732, Y_BACK - BACKW + 0.5), 3), FLOOR - 0.5]], closed=True)
        fin()
        s("solid.extrude", sketch=nm + " profile", distance=10.0, operation="join", targets=[half], name=nm)
        s("solid.cylinder", base=[xl, YSPLIT - 12.1, zc], axis=[0, 1, 0], diameter=2.4, height=12.2, operation="cut", targets=[half],
          name="Split lug hole %d" % k)
        s("solid.cylinder", base=[xl, YSPLIT - 0.01, zc], axis=[0, 1, 0], diameter=INS_M2, height=5.5, operation="cut", targets=[half],
          name="Split lug insert %d" % k)
    for k, xk in enumerate((80.0, 170.0, 305.0, 410.0)):
        half = "Body L" if xk < XS else "Body R"
        for nm, c, op in (("Bowtie split %d pocket" % k, 0.0, "cut"), ("Bowtie split %d" % k, 0.15, "new")):
            s("sketch.create", plane="XY", offset="0", name=nm + " sketch")
            s("sketch.line", points=[[round(xk + v, 3), round(YSPLIT + u, 3)] for u, v in bowtie(c=c)], closed=True); fin()
            kw = dict(operation="cut", targets=[half]) if op == "cut" else dict(operation="new", body_name=nm)
            s("solid.extrude", sketch=nm + " sketch", distance=DEPTH if op == "cut" else KT, name=nm, **kw)
    for half in ("Body L", "Body R"):
        s("solid.split_body", body=half, plane={"origin": [0, 0, ZSPLIT], "normal": [0, 0, 1]}, body_names=[half + " low"],
          name=half + " top split")
        s("solid.split_body", body=half + " low", plane={"origin": [0, YSPLIT, 0], "normal": [0, 1, 0]}, body_names=[half + " front"],
          name=half + " front split")
        s("solid.combine", target=half, tools=[half + " low"], operation="join", name=half + " rear join")
    BODIES += ["Body L", "Body R", "Body L front", "Body R front"]
json.dump({"commands": steps}, open(os.path.join(OUT, "build.json"), "w"), indent=0)
json.dump(BODIES, open(os.path.join(OUT, "bodies.json"), "w"))
names = [x["params"].get("name") for x in steps]
cuts = [0, names.index("Switch plate"), names.index("Left PCB"), names.index("MX lower"), names.index("Tilt panel"), names.index("Tilt panel") + 1,
        names.index("Rear plate" if METAL else "Rear window"), len(steps)]
for i in range(7):
    json.dump({"commands": steps[cuts[i]:cuts[i + 1]]}, open(os.path.join(OUT, "stage%d.json" % (i + 1)), "w"))
print(len(BODIES), "bodies;", len(steps), "steps, stages", [cuts[i + 1] - cuts[i] for i in range(7)])
