# 3D-printed front panel (black, white inlaid legends) in 3 pieces for a Bambu P2S (256 x 256 bed).
# Writes SolidCraft command scripts; SolidCraft builds all geometry:
#   python3 gen_paneel3d.py && solidcraft-cli run paneel3d_build.json --save paneel3d.sc
#   solidcraft-cli run paneel3d_export.json --in paneel3d.sc
# Geometry = panel/build_panel.py (same cut-outs, same standoff positions), adapted for FDM.
#   PLA variant (2026-12-23): python3 gen_paneel3d.py pla -> paneel3d_pla_*.json, out_pla/: printed FACE UP, legends
#   raised 0.4 mm on the front (= the last 2 layers, white), completely flat back: no bosses (the separately printed
#   light-blocking plate behind the panel takes their place; a flat back is needed to print face up without support).
import json, math, os, sys
PLA = len(sys.argv) > 1 and sys.argv[1] in ("pla", "pla_inleg")
# (2026-12-30) ALU variant for a JLCCNC quote: ONE 1.5 mm aluminium sheet (fits the 1.85 panel slot of case v2), the same
# cut-outs at their nominal size (no FDM allowance), no bosses, no motif; the legends (same font/places as the printed PLA
# panel) as a separate body for the UV-print artwork. python3 gen_paneel3d.py alu -> paneel3d_alu_*.json, out_alu/
#   solidcraft-cli run paneel3d_alu_build.json --save paneel3d_alu.sc; join the letters (paneel3d_alu_merge.json, combine of
#   "Tekst_A (n)"); solidcraft-cli run paneel3d_alu_export.json --in paneel3d_alu.sc; preview: gen_alupaneel_voorbeeld.py
ALU = len(sys.argv) > 1 and sys.argv[1] == "alu"
# (2026-12-27) PLA with bosses: printed FACE DOWN (bosses up), legends INLAID 0.4 mm = the first 2 layers white, flush with the
# front; same font / sizes / logo place as the PLA variant; no sheen motif (that needs the face up)
INLEG = len(sys.argv) > 1 and sys.argv[1] == "pla_inleg"
# (2027-01-01) OLED test piece: 1.5 mm, one column (OLED window + 4 encoder holes + key row 1), same geometry as the alu
# panel, to check on the real stack whether the bottom pixel row stays visible at the case angle. python3 gen_paneel3d.py oledtest
OLEDTEST = len(sys.argv) > 1 and sys.argv[1] == "oledtest"
FACEUP = PLA and not INLEG
SUF = "_oledtest" if OLEDTEST else "_alu" if ALU else ("_pla_inleg" if INLEG else ("_pla" if PLA else ""))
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
INLAY = 0.6                      # (2026-12-30: PLA inlay 0.4 -> 0.6 = 6 layers of 0.1 with the 0.2 nozzle, Muted White over black) white legends: 0.6 mm (thinner white PETG shows the black through); 5 layers of 0.12 or 3 of 0.2
FONT = "DIN Alternate Bold"
TXT_SCALE, TXT_LS = 1.0, 0.12
if ALU:                     # (2026-12-30) silkscreen allows thin strokes: the calm, wide medium sans of the reference picture
    FONT, TXT_SCALE, TXT_LS = "Avenir Next Medium", 1.0, 0.32   # 0.32: JLC silkscreen >= 0.3 mm between letters (0.18 gave 0.20)
elif PLA:                   # 2026-12-23: DIN strokes are 0.39 mm at 2.6 mm (< 1 nozzle line): condensed bold, all text x1.15
    FONT, TXT_SCALE, TXT_LS = "Avenir Next Condensed Bold", 3.0 / 2.6, 0.10   # strokes 0.68 mm, PATTERN 16.6 mm wide
RAISE = 0.4                 # PLA variant: legends 0.4 mm proud of the front (2 layers of 0.2)
HOLE_FDM = 0.0 if ALU else 0.3   # round holes come out small on FDM (metal: nominal)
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
TX0, TX1, TY0, TY1 = OLED_C[0][0] - 46.0, OLED_C[0][0] + 46.0, 4.0, ROWS[0] + 18.0 / 2 + 1.0 + 4.0
PIECES = [("T", TX0, TX1)] if OLEDTEST else [("A", X0, X1)] if ALU else [("L", X0, SEAMS[0]), ("M", SEAMS[0], SEAMS[1]), ("R", SEAMS[1], X1)]
a1, a2 = SEAMS
OUTLINE = {"L": [(X0, Y0), (a1, Y0), (a1, Y1), (X0, Y1)],
           "M": [(a1, Y0), (a2, Y0), (a2, Y1), (a1, Y1)],
           "R": [(a2, Y0), (X1, Y0), (X1, Y1), (a2, Y1)], "A": [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], "T": [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]}
def piece_of(x):
    return next((n for n, a, b in PIECES if a < x < b), "T")   # oledtest: legends outside the piece are not used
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
if OLEDTEST:
    pass
elif ALU:
    c("solid.fillet", edges=[[X0, -Y0, T / 2], [X0, -Y1, T / 2], [X1, -Y0, T / 2], [X1, -Y1, T / 2]], radius=round(CORNER, 3), name="Hoeken")
else:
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
  targets=["Paneel_" + n for n, _, _ in PIECES], name="Uitsparingen_snijden")

# ---- bosses on the back + pilot holes ----
# (2026-12-30) none on any PLA variant (also not the inlay one): in case v2 the panel sits loose in the slot of the front
# cover lip and the rear lip, nothing is screwed to it - flat back
for n, a, b in ([] if (PLA or ALU or OLEDTEST) else PIECES):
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
LEG = {"L": [], "M": [], "R": [], "A": [], "T": []}          # (text, cx, cy_centre, h)
POLY = {"L": [], "M": [], "R": [], "A": [], "T": []}
for r, row in enumerate(SMALL):
    for k, lbl in enumerate(row):
        LEG["L"].append((lbl, LXc[k], SROW[r] + 8.3, 2.4))
# no DATA legend: the datawheel knob (30 mm, 35 mm skirt) covers it (2026-12-21)
LEG["L"].append(("BEAT", BEAT[0], BEAT[1] + 4.4, 2.2))
FY = ROWS[2] + CAP / 2 + CUT_M + 2.6
for i, x in enumerate(CX):
    LEG[piece_of(x)].append((FNL[i], x, FY, 2.8 if (ALU and FNL[i] in "<>") else 2.6))   # alu: < > 2.8 -> glyph >= 2.0 mm (JLC)
if PLA or ALU:   # 2026-12-23: in the synth stand the rail's 8 mm lip hides the bottom edge (logo was 5.8 mm up): top right,
          # right-aligned with the OLED 4 window, between the cap strip lip (top 4.8 mm) and the window (16.45 mm down)
    LOGO_W = 59.76 if ALU else 50.3                   # width in Avenir Next Medium (alu) / Condensed Bold (PLA), measured in the built model
    LEG["R"].append(("OCTOPUS SEQUENCER", OLED_C[3][0] + OLED_W / 2 - LOGO_W / 2, (2.8 + 14.45) / 2, 3.5))
else:
    LEG["R"].append(("OCTOPUS SEQUENCER", PW - 40.0, PH - 3.8, 3.5))
s = 2.6                                              # transport symbols (x1.45 of the FR4 panel)
def tri(x, y, sz, left=False):
    POLY["L"].append([(x + sz / 2, y - sz / 2), (x + sz / 2, y + sz / 2), (x - sz / 2, y)] if left else
                     [(x - sz / 2, y - sz / 2), (x - sz / 2, y + sz / 2), (x + sz / 2, y)])
TD = 1.6 if ALU else 1.3                             # alu: 0.6 mm between the two triangles (JLC >= 0.3)
tri(LXc[0] - TD, FY, s, True); tri(LXc[0] + TD, FY, s, True)
tri(LXc[1] - TD, FY, s); tri(LXc[1] + TD, FY, s)
POLY["L"].append([(LXc[2] - 1.2, FY - 1.2), (LXc[2] + 1.2, FY - 1.2), (LXc[2] + 1.2, FY + 1.2), (LXc[2] - 1.2, FY + 1.2)])
tri(LXc[3], FY, 2.9)
for dx in (-0.9, 0.9):
    POLY["L"].append([(LXc[4] + dx - 0.5, FY - 1.3), (LXc[4] + dx + 0.5, FY - 1.3), (LXc[4] + dx + 0.5, FY + 1.3), (LXc[4] + dx - 0.5, FY + 1.3)])
# (2026-12-30, user: studio-style look from a reference picture - thin amber lines, MODE / DATA headers, no "MIDIbox",
# no TRACK 1-4, no subtitle / connector text) ALU only: accent lines = a 2nd silkscreen colour (amber), body "Accent_A"
ACC_W = 0.4                                          # line width (silkscreen minimum ~0.2)
ACCENT = []                                          # closed polygons in design coordinates (x right, y down)
def hline(x0, x1, y, w=ACC_W):
    ACCENT.append([(x0, y - w / 2), (x1, y - w / 2), (x1, y + w / 2), (x0, y + w / 2)])
def vline(x, y0, y1, w=ACC_W):
    ACCENT.append([(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y1), (x - w / 2, y1)])
if ALU:
    # line under every OLED window (2.5 mm below it)
    for d in range(4):
        cx, cy = OLED_C[d][0], OLED_C[d][1] + OLED_DY
        fx0, fx1, fy0, fy1 = cx - OLED_W / 2 - 2.5, cx + OLED_W / 2 + 2.5, cy - OLED_H / 2 - 2.5, cy + OLED_H / 2 + 2.5
        # (2026-12-30, user: "het gestippelde lijntje" of the reference) a dotted frame 3 mm around the window
        DOT, PITCH, M = 0.4, 1.2, 3.0
        dx0, dx1, dy0, dy1 = cx - OLED_W / 2 - M, cx + OLED_W / 2 + M, cy - OLED_H / 2 - M, cy + OLED_H / 2 + M
        nx, ny = int(round((dx1 - dx0) / PITCH)), int(round((dy1 - dy0) / PITCH))
        # (2026-12-30, user) solid line on top, dots on the sides and the bottom
        pts = [(dx0 + (dx1 - dx0) * i / nx, dy1) for i in range(nx + 1)] + \
              [(dx, dy0 + (dy1 - dy0) * j / ny) for j in range(1, ny) for dx in (dx0, dx1)]
        hline(dx0 - DOT / 2, dx1 + DOT / 2, dy0)
        for px_, py_ in pts:
            ACCENT.append([(px_ - DOT / 2, py_ - DOT / 2), (px_ + DOT / 2, py_ - DOT / 2), (px_ + DOT / 2, py_ + DOT / 2), (px_ - DOT / 2, py_ + DOT / 2)])
    # line under every function-label group and under the transport symbols
    UL_Y = FY + 3.4
    for d in range(4):
        hline(CX[4 * d] - CAP / 2, CX[4 * d + 3] + CAP / 2, UL_Y)
    hline(LXc[0] - CAP / 2, LXc[4] + CAP / 2, UL_Y)
    # DATA under the datawheel knob (30 mm + 35 mm skirt), MODE with lines above the small keys
    # (2026-12-30) amber ring printed on the panel around the datawheel, just outside the knob skirt (35 mm), DATA below it
    RING_R, RING_W, RING_N = 19.5, 0.6, 180
    for k in range(RING_N):
        a0, a1 = 2 * math.pi * k / RING_N, 2 * math.pi * (k + 1.02) / RING_N
        ro, ri = RING_R + RING_W / 2, RING_R - RING_W / 2
        ACCENT.append([(DW[0] + ro * math.cos(a0), DW[1] + ro * math.sin(a0)), (DW[0] + ro * math.cos(a1), DW[1] + ro * math.sin(a1)),
                       (DW[0] + ri * math.cos(a1), DW[1] + ri * math.sin(a1)), (DW[0] + ri * math.cos(a0), DW[1] + ri * math.sin(a0))])
    LEG["L"].append(("DATA", DW[0], DW[1] + RING_R + 3.2, 2.4))
    MODE_Y = SROW[0] - 11.2 / 2 - 4.6
    LEG["L"].append(("MODE", (LXc[0] + LXc[4]) / 2, MODE_Y, 2.4))
    MODE_HALF = 6.5
    hline(LXc[0] - 5.6, (LXc[0] + LXc[4]) / 2 - MODE_HALF, MODE_Y)      # text is centred on MODE_Y
    hline((LXc[0] + LXc[4]) / 2 + MODE_HALF, LXc[4] + 5.6, MODE_Y)
    # logo: //// before OCTOPUS SEQUENCER (top right), header line from behind the datawheel to the slashes
    LOGO_X0 = OLED_C[3][0] + OLED_W / 2 - LOGO_W
    LOGO_YC = 8.63                                   # measured centre of the logo letters
    for k in range(4):
        x = LOGO_X0 - 11.0 + k * 2.3
        ACCENT.append([(x, LOGO_YC + 2.0), (x + 0.8, LOGO_YC + 2.0), (x + 2.0, LOGO_YC - 2.0), (x + 1.2, LOGO_YC - 2.0)])
    # (2026-12-30, user) no long header line along the top
    # (2026-12-30, user) an amber dot in both O's of OCTOPUS, like a sucker (O centres measured in the built model:
    # x 406.13 / 417.18, y 8.62; O 3.7 x 3.7, counter ~2.6)
    for ox in (LOGO_X0 + 1.93, LOGO_X0 + 13.40):          # (letter spacing 0.32)
        ACCENT.append([(ox + 0.55 * math.cos(2 * math.pi * k / 32), 8.62 + 0.55 * math.sin(2 * math.pi * k / 32)) for k in range(32)])
if ALU:                                              # one sheet: all legends on it
    for k in "LMR":
        LEG["A"] += LEG[k]; POLY["A"] += POLY[k]
for n, a, b in ([] if OLEDTEST else PIECES):
    c("sketch.create", plane="XY", offset="T", name="Tekst_" + n + "_schets")
    for txt, x, y, h in LEG[n]:
        c("sketch.text", text=txt, at=W(x, y + h * TXT_SCALE / 2), align="center", height=round(h * TXT_SCALE, 3), font=FONT, letter_spacing=TXT_LS)
    for pts in POLY[n]:
        c("sketch.line", points=[W(*p) for p in pts], closed=True)
    c("sketch.finish")
    if FACEUP or ALU:                                # raised on the front: printed last, one colour change (alu: artwork only)
        c("solid.extrude", sketch="Tekst_" + n + "_schets", distance=RAISE, direction="positive", operation="new",
          body_name="Tekst_" + n, name="Tekst_" + n + "_opdruk")
        continue
    c("solid.extrude", sketch="Tekst_" + n + "_schets", distance=INLAY, direction="negative", operation="cut",
      targets=["Paneel_" + n], name="Tekst_" + n + "_uitsparing")
    c("solid.extrude", sketch="Tekst_" + n + "_schets", distance=INLAY, direction="negative", operation="new",
      body_name="Tekst_" + n, name="Tekst_" + n + "_inleg")
if ALU and ACCENT:
    c("sketch.create", plane="XY", offset="T", name="Accent_A_schets")
    for pts in ACCENT:
        c("sketch.line", points=[W(*q) for q in pts], closed=True)
    c("sketch.finish")
    c("solid.extrude", sketch="Accent_A_schets", distance=RAISE, direction="positive", operation="new", body_name="Accent_A", name="Accent_A_opdruk")
    c("appearance.assign", bodies=["Accent_A"], color="#e8a33a")
for n, _, _ in PIECES:
    c("appearance.assign", bodies=["Paneel_" + n], color="#1a1a1a")
    if not OLEDTEST:
        c("appearance.assign", bodies=["Tekst_" + n], color="#f4f4f4")
json.dump({"commands": cmds}, open(os.path.join(D, "paneel3d%s_build.json" % SUF), "w"), indent=1)

# ---- export: turn face down (front on the bed, bosses up), one 3MF per piece (2 parts: panel + legends) ----
OUT = os.path.join(D, "out" + SUF)
os.makedirs(OUT, exist_ok=True)
e = []
allb = [p + n for n, _, _ in PIECES for p in ("Paneel_", "Tekst_")]
if not FACEUP and not ALU and not OLEDTEST: e.append({"command": "solid.move", "params": {"bodies": allb, "origin": [0, 0, 0], "axis": [1, 0, 0], "angle": "180 deg",
                                              "translate": [0, 0, T], "name": "Printstand"}})
if OLEDTEST:
    e.append({"command": "file.save_mesh", "params": {"path": os.path.join(OUT, "oled_testpaneel.stl"), "format": "stl", "bodies": ["Paneel_T"], "quality": "fine"}})
if ALU:                                              # JLCCNC: STEP of the sheet; legends separately (STEP + STL) for the print artwork
    e.append({"command": "file.export_step", "params": {"path": os.path.join(OUT, "alupaneel_1.5mm.step"), "bodies": ["Paneel_A"]}})
    e.append({"command": "file.export_step", "params": {"path": os.path.join(OUT, "alupaneel_opdruk.step"), "bodies": ["Tekst_A"]}})
    e.append({"command": "file.save_mesh", "params": {"path": os.path.join(OUT, "alupaneel.stl"), "format": "stl", "bodies": ["Paneel_A"], "quality": "fine"}})
    e.append({"command": "file.save_mesh", "params": {"path": os.path.join(OUT, "alupaneel_opdruk.stl"), "format": "stl", "bodies": ["Tekst_A"], "quality": "fine"}})
    e.append({"command": "file.save_mesh", "params": {"path": os.path.join(OUT, "alupaneel_accent.stl"), "format": "stl", "bodies": ["Accent_A"], "quality": "fine"}})
for n, a, b in ([] if (ALU or OLEDTEST) else PIECES):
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
