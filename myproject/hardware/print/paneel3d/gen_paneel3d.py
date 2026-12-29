# 3D-printed front panel (black, white inlaid legends) in 3 pieces for a Bambu P2S (256 x 256 bed).
# Writes SolidCraft command scripts; SolidCraft builds all geometry:
#   python3 gen_paneel3d.py && solidcraft-cli run paneel3d_build.json --save paneel3d.sc
#   solidcraft-cli run paneel3d_export.json --in paneel3d.sc
# Geometry = panel/build_panel.py (same cut-outs, same standoff positions), adapted for FDM.
#   PLA variant (2026-12-23): python3 gen_paneel3d.py pla -> paneel3d_pla_*.json, out_pla/: printed FACE UP, legends
#   raised 0.4 mm on the front (= the last 2 layers, white), completely flat back: no bosses (the separately printed
#   light-blocking plate behind the panel takes their place; a flat back is needed to print face up without support).
import json, os, sys
PLA = len(sys.argv) > 1 and sys.argv[1] in ("pla", "pla_inleg")
# (2026-12-27) PLA with bosses: printed FACE DOWN (bosses up), legends INLAID 0.4 mm = the first 2 layers white, flush with the
# front; same font / sizes / logo place as the PLA variant; no sheen motif (that needs the face up)
INLEG = len(sys.argv) > 1 and sys.argv[1] == "pla_inleg"
FACEUP = PLA and not INLEG
SUF = "_pla_inleg" if INLEG else ("_pla" if PLA else "")
D = os.path.dirname(os.path.abspath(__file__))
MM = 62 / 19.05
PW, PH, EXT = 1545 / MM, 470 / MM, 2.0
CORNER = 12 / MM
GL, OY_ = 360, 50
OXg = [GL + g * 91.0 * MM for g in range(4)]
CX = [(OXg[d] + 31 + k * 62) / MM for d in range(4) for k in range(4)]
ROWS = [(203 + 29) / MM, (281 + 29) / MM, (359 + 29) / MM]
ENC_Y = (160 + 17) / MM
LXc = [(22 + k * 62 + 29) / MM for k in range(5)]
SROW = [(174.5 + 29) / MM, (228.5 + 29) / MM, (282.5 + 29) / MM]
TR_Y = (359 + 29) / MM
DW = ((130 + 48) / MM, (28 + 48) / MM)
BEAT = ((266 + 9) / MM, (66 + 9) / MM)
OLED_C = [((OXg[d] + 124) / MM, OY_ / MM + 19.18 / 2) for d in range(4)]
SMALL = [["STEP", "TRACK", "PARAM.", "TRIGGER", "INSTR."], ["MUTE", "PHRASE", "BOOKM.", "SOLO", "METR."], ["LOOP", "REC.", "LIVE"]]
FNL = ["COPY", "PASTE", "CLEAR", "MOVE", "SCROLL", "FAST", "ALL", "SHIFT", "<", ">", "EXIT", "MENU", "EDIT", "PATTERN", "SONG", "UTILITY"]
BOARD_Y = OY_ / MM + 19.18 + 12.62 - 44.0
LEFT_X = LXc[0] - 13.0
COL_X = [OLED_C[d][0] - 45.3 for d in range(4)]
LEFT_KX = [13.0 + 19.05 * k for k in range(5)]
LEFT_HOLES = [(24.0, 3.5), (86.0, 3.5), ((LEFT_KX[0] + LEFT_KX[1]) / 2, 84.25), ((LEFT_KX[3] + LEFT_KX[4]) / 2, 84.25), (4.5, 101.5), (100.3 - 4.5, 101.5)]
COL_HOLES = [(3.5, 80.0), (90.6 - 3.5, 80.0), (3.5, 104.0), (90.6 - 3.5, 104.0)]
STACK = [(LEFT_X + x, BOARD_Y + y) for x, y in LEFT_HOLES] + [(COL_X[d] + x, BOARD_Y + y) for d in range(4) for x, y in COL_HOLES]
MARGIN = [(x, (BOARD_Y + 126.0 + PH) / 2) for x in (12.0, 100.0, 194.2, 285.2, 376.2, 462.0)] + [(PW - 3.8, 80.0), (PW - 3.8, 100.0)]

# ---- print adaptations ----
T = 1.5                     # same as the 1.5 mm aluminium hood: keys, encoders and OLED stand exactly as in the metal case
BOSS_H = 5.0                # same gap as the 5 mm standoffs / PEM bushes (panel underside -> switch plate)
BOSS_D, PILOT_D = 4.3, 2.2  # fits the 4.6 mm holes of the light frame (print/front_frame_*); M2.5 taps its own thread
PILOT_DEPTH = BOSS_H + 0.4  # from the boss foot: 0.4 mm into the panel, 1.1 mm skin stays in front (0.7 behind the legends)
INLAY = 0.4 if INLEG else 0.6   # white legends (PLA inlay: 0.4 = 2 layers): 0.6 mm (thinner white PETG shows the black through); 5 layers of 0.12 or 3 of 0.2
FONT = "DIN Alternate Bold"
TXT_SCALE, TXT_LS = 1.0, 0.12
if PLA:                     # 2026-12-23: DIN strokes are 0.39 mm at 2.6 mm (< 1 nozzle line): condensed bold, all text x1.15
    FONT, TXT_SCALE, TXT_LS = "Avenir Next Condensed Bold", 3.0 / 2.6, 0.10   # strokes 0.68 mm, PATTERN 16.6 mm wide
RAISE = 0.4                 # PLA variant: legends 0.4 mm proud of the front (2 layers of 0.2)
HOLE_FDM = 0.3              # round holes come out small on FDM
X0, X1 = -EXT, PW + EXT
Y0, Y1 = -EXT, PH + EXT
# OLED window as on the metal panel: 80 x 24 on the Newhaven NHD-3.12-25664UCY2 (bezel opening 82 x 22), 1.5 mm below
# the active-area centre: 0.9 mm above the pixels (top edge as the first 80 x 21 design) and 3.9 mm below them. The pixels
# lie ~3.5 mm under the panel top; seen from the front the near (lower) window edge hides the bottom rows (visible from
# ~42 deg above the panel now, was ~75 deg with 80 x 21 and ~55 deg with 80 x 24 centred, 2026-12-19).
# (Tried 2026-12-19: the whole bezel, 88 x 28.6 - only 0.5 mm margin to the green PCB, rejected.)
OLED_W, OLED_H = 80.0, 24.0   # 2026-12-19: 80 x 21 -> 80 x 24
OLED_DY = 1.5                 # 2026-12-20: all the extra height below the pixels (was centred, 0.0)
SEAMS = [103.6, 285.2]      # between left block | OLED 1+2 | OLED 3+4 (no boss, cut-out or legend on the seam)
PIECES = [("L", X0, SEAMS[0]), ("M", SEAMS[0], SEAMS[1]), ("R", SEAMS[1], X1)]
a1, a2 = SEAMS
OUTLINE = {"L": [(X0, Y0), (a1, Y0), (a1, Y1), (X0, Y1)],
           "M": [(a1, Y0), (a2, Y0), (a2, Y1), (a1, Y1)],
           "R": [(a2, Y0), (X1, Y0), (X1, Y1), (a2, Y1)]}
def piece_of(x):
    return next(n for n, a, b in PIECES if a < x < b)
BOSSES = [p for p in STACK + MARGIN if all(abs(p[0] - s) > BOSS_D / 2 + 0.3 for s in SEAMS)]
DROPPED = [p for p in STACK + MARGIN if p not in BOSSES]

W = lambda x, y: [round(x, 4), round(-y, 4)]       # design (x right, y down) -> world/sketch XY (Y up)
cmds = []
def c(cmd, **p):
    cmds.append({"command": cmd, "params": p})

c("parameters.add", name="T", expression="%g mm" % T)
# ---- 3 plates ----
for n, a, b in PIECES:
    c("sketch.create", plane="XY", name="Omtrek_" + n)
    c("sketch.line", points=[W(*q) for q in OUTLINE[n]], closed=True)
    c("sketch.finish")
    c("solid.extrude", sketch="Omtrek_" + n, distance="T", operation="new", body_name="Paneel_" + n, name="Plaat_" + n)
c("solid.fillet", edges=[[X0, -Y0, T / 2], [X0, -Y1, T / 2]], radius=round(CORNER, 3), name="Hoeken_L")
c("solid.fillet", edges=[[X1, -Y0, T / 2], [X1, -Y1, T / 2]], radius=round(CORNER, 3), name="Hoeken_R")

# ---- cut-outs (through) ----
CUTS = []                                            # (cx, cy, w, h) for the clearance check
def rr(cx, cy, w, h, r):
    CUTS.append((cx, cy, w, h))
    c("sketch.rectangle.rounded", p0=W(cx - w / 2, cy + h / 2), p1=W(cx + w / 2, cy - h / 2), radius=r)
def circ(cx, cy, d):
    CUTS.append((cx, cy, d, d))
    c("sketch.circle.center", center=W(cx, cy), radius=round(d / 2, 4))
CAP, CUT_M = 18.0, 1.0
def row_cut(xs, y):
    x0, x1 = min(xs) - CAP / 2 - CUT_M, max(xs) + CAP / 2 + CUT_M
    rr((x0 + x1) / 2, y, x1 - x0, CAP + 2 * CUT_M, 1.0)
c("sketch.create", plane="XY", name="Uitsparingen")
for d in range(4):
    for y in ROWS:
        row_cut(CX[4 * d:4 * d + 4], y)
    rr(OLED_C[d][0], OLED_C[d][1] + OLED_DY, OLED_W, OLED_H, 1.0)
row_cut(LXc, TR_Y)
for r, row in enumerate(SMALL):
    for k in range(len(row)):
        rr(LXc[k], SROW[r], 11.0 + 0.2, 11.0 + 0.2, 0.5)
for x in CX:
    circ(x, ENC_Y, 7.5 + HOLE_FDM)
circ(DW[0], DW[1], 7.5 + HOLE_FDM)
circ(BEAT[0], BEAT[1], 3.2 + 0.2)
c("sketch.finish")
c("solid.extrude", sketch="Uitsparingen", through_all=True, direction="symmetric", operation="cut",
  targets=["Paneel_L", "Paneel_M", "Paneel_R"], name="Uitsparingen_snijden")

# ---- bosses on the back + pilot holes ----
for n, a, b in ([] if FACEUP else PIECES):
    pts = [p for p in BOSSES if piece_of(p[0]) == n]
    c("sketch.create", plane="XY", name="Busjes_" + n)
    for x, y in pts:
        c("sketch.circle.center", center=W(x, y), radius=BOSS_D / 2)
    c("sketch.finish")
    c("solid.extrude", sketch="Busjes_" + n, distance=BOSS_H, direction="negative", operation="join",
      targets=["Paneel_" + n], name="Busjes_" + n + "_op")
    c("sketch.create", plane="XY", offset=-BOSS_H, name="Gaten_" + n)
    for x, y in pts:
        c("sketch.circle.center", center=W(x, y), radius=PILOT_D / 2)
    c("sketch.finish")
    c("solid.extrude", sketch="Gaten_" + n, distance=PILOT_DEPTH, direction="positive", operation="cut",
      targets=["Paneel_" + n], name="Gaten_" + n + "_boren")

# ---- PLA variant: octopus sheen motif = blow-up of a drawing the user chose (octo_motief.py <preset> -> octo_motief.json,
# 2026-12-23: now preset tentakels_gravure; octopus_tattoo was the first; generated thin tentacles (tentakels_motief.py)
# were rejected as far too thin) ----
# Bambu slices with 0.2 mm layers at mid-layer heights 0.1, 0.3 .. 1.5: the 1.5 mm panel top lands in the 1.6 layer.
# The recess floor must lie between 1.3 and 1.5 so its top layer is the 1.4 layer, exactly 1 layer below the panel top:
# then its lines run at 90 deg to the surrounding top surface (sheen "shadow", no colour). 0.1 in the model = 0.2 printed.
# (0.3 was tried first: floor 1.2 -> 2 layers below -> same direction, no effect; checked in the G-code 2026-12-23.)
MOTIF_DEPTH = 0.1
MOT_F = os.path.join(D, "octo_motief.json")
if FACEUP and not os.path.exists(MOT_F):
    print("no octo_motief.json yet: panel without motif (make it with octo_motief.py <preset>)")
if FACEUP and os.path.exists(MOT_F):
    MOT = json.load(open(MOT_F))["loops"]
    c("sketch.create", plane="XY", offset="T", name="Octopus_schets")
    for lp in MOT:
        c("sketch.line", points=[W(x, y) for x, y in lp], closed=True)
    c("sketch.finish")
    c("solid.extrude", sketch="Octopus_schets", distance=MOTIF_DEPTH, direction="negative", operation="cut",
      targets=["Paneel_L", "Paneel_M", "Paneel_R"], name="Octopus_glans")

# ---- legends: white inlay bodies, flush with the front ----
LEG = {"L": [], "M": [], "R": []}                   # (text, cx, cy_centre, h)
POLY = {"L": [], "M": [], "R": []}
for r, row in enumerate(SMALL):
    for k, lbl in enumerate(row):
        LEG["L"].append((lbl, LXc[k], SROW[r] + 8.3, 2.4))
# no DATA legend: the datawheel knob (30 mm, 35 mm skirt) covers it (2026-12-21)
LEG["L"].append(("BEAT", BEAT[0], BEAT[1] + 4.4, 2.2))
FY = ROWS[2] + CAP / 2 + CUT_M + 2.6
for i, x in enumerate(CX):
    LEG[piece_of(x)].append((FNL[i], x, FY, 2.6))
if PLA:   # 2026-12-23: in the synth stand the rail's 8 mm lip hides the bottom edge (logo was 5.8 mm up): top right,
          # right-aligned with the OLED 4 window, between the cap strip lip (top 4.8 mm) and the window (16.45 mm down)
    LOGO_W = 50.3                                    # width at 4.0 mm in Avenir Next Condensed Bold, measured in the exported STL
    LEG["R"].append(("OCTOPUS SEQUENCER", OLED_C[3][0] + OLED_W / 2 - LOGO_W / 2, (2.8 + 14.45) / 2, 3.5))
else:
    LEG["R"].append(("OCTOPUS SEQUENCER", PW - 40.0, PH - 3.8, 3.5))
s = 2.6                                              # transport symbols (x1.45 of the FR4 panel)
def tri(x, y, sz, left=False):
    POLY["L"].append([(x + sz / 2, y - sz / 2), (x + sz / 2, y + sz / 2), (x - sz / 2, y)] if left else
                     [(x - sz / 2, y - sz / 2), (x - sz / 2, y + sz / 2), (x + sz / 2, y)])
tri(LXc[0] - 1.3, FY, s, True); tri(LXc[0] + 1.3, FY, s, True)
tri(LXc[1] - 1.3, FY, s); tri(LXc[1] + 1.3, FY, s)
POLY["L"].append([(LXc[2] - 1.2, FY - 1.2), (LXc[2] + 1.2, FY - 1.2), (LXc[2] + 1.2, FY + 1.2), (LXc[2] - 1.2, FY + 1.2)])
tri(LXc[3], FY, 2.9)
for dx in (-0.9, 0.9):
    POLY["L"].append([(LXc[4] + dx - 0.5, FY - 1.3), (LXc[4] + dx + 0.5, FY - 1.3), (LXc[4] + dx + 0.5, FY + 1.3), (LXc[4] + dx - 0.5, FY + 1.3)])
for n, a, b in PIECES:
    c("sketch.create", plane="XY", offset="T", name="Tekst_" + n + "_schets")
    for txt, x, y, h in LEG[n]:
        c("sketch.text", text=txt, at=W(x, y + h * TXT_SCALE / 2), align="center", height=round(h * TXT_SCALE, 3), font=FONT, letter_spacing=TXT_LS)
    for pts in POLY[n]:
        c("sketch.line", points=[W(*p) for p in pts], closed=True)
    c("sketch.finish")
    if FACEUP:                                       # raised on the front: printed last, one colour change
        c("solid.extrude", sketch="Tekst_" + n + "_schets", distance=RAISE, direction="positive", operation="new",
          body_name="Tekst_" + n, name="Tekst_" + n + "_opdruk")
        continue
    c("solid.extrude", sketch="Tekst_" + n + "_schets", distance=INLAY, direction="negative", operation="cut",
      targets=["Paneel_" + n], name="Tekst_" + n + "_uitsparing")
    c("solid.extrude", sketch="Tekst_" + n + "_schets", distance=INLAY, direction="negative", operation="new",
      body_name="Tekst_" + n, name="Tekst_" + n + "_inleg")
for n, _, _ in PIECES:
    c("appearance.assign", bodies=["Paneel_" + n], color="#1a1a1a")
    c("appearance.assign", bodies=["Tekst_" + n], color="#f4f4f4")
json.dump({"commands": cmds}, open(os.path.join(D, "paneel3d%s_build.json" % SUF), "w"), indent=1)

# ---- export: turn face down (front on the bed, bosses up), one 3MF per piece (2 parts: panel + legends) ----
OUT = os.path.join(D, "out" + SUF)
os.makedirs(OUT, exist_ok=True)
e = []
allb = [p + n for n, _, _ in PIECES for p in ("Paneel_", "Tekst_")]
if not FACEUP: e.append({"command": "solid.move", "params": {"bodies": allb, "origin": [0, 0, 0], "axis": [1, 0, 0], "angle": "180 deg",
                                              "translate": [0, 0, T], "name": "Printstand"}})
for n, a, b in PIECES:
    e.append({"command": "file.save_mesh", "params": {"path": os.path.join(OUT, "paneel3d_%s.3mf" % n), "format": "3mf",
                                                      "bodies": ["Paneel_" + n, "Tekst_" + n], "quality": "fine"}})
    for p in ("Paneel_", "Tekst_"):
        e.append({"command": "file.save_mesh", "params": {"path": os.path.join(OUT, "%s%s.stl" % (p, n)), "format": "stl",
                                                          "bodies": [p + n], "quality": "fine"}})
json.dump({"commands": e}, open(os.path.join(D, "paneel3d%s_export.json" % SUF), "w"), indent=1)

# ---- report + clearance checks ----
def gap(p, r):
    x, y = p; cx, cy, w, h = r
    dx = max(abs(x - cx) - w / 2, 0); dy = max(abs(y - cy) - h / 2, 0)
    return (dx * dx + dy * dy) ** 0.5 - BOSS_D / 2
print("panel %.1f x %.1f, pieces:" % (X1 - X0, Y1 - Y0), [(n, round(b - a, 1)) for n, a, b in PIECES])
print("bosses %d, dropped on a seam: %s" % (len(BOSSES), [(round(x, 1), round(y, 1)) for x, y in DROPPED]))
print("smallest boss -> cut-out gap %.2f mm" % min(gap(p, r) for p in BOSSES for r in CUTS))
print("seam material: ", [(s, round(min(min(abs(cx - w / 2 - s), abs(cx + w / 2 - s)) for cx, cy, w, h in CUTS), 2)) for s in SEAMS])
print("OLED window %.1f x %.1f, y %.2f .. %.2f, enc hole top %.2f" % (
    OLED_W, OLED_H, OLED_C[0][1] + OLED_DY - OLED_H / 2, OLED_C[0][1] + OLED_DY + OLED_H / 2, ENC_Y - (7.5 + HOLE_FDM) / 2))
print("commands: build %d, export %d" % (len(cmds), len(e)))
