# Light frame v3 (black, between the switch plate and the front panel), built in SolidCraft (was make_front_frame.py with
# manifold3d). Same frame as v1 (4.9 mm, low 2 mm grid in the MX row slots, 4.6 mm standoff holes, 3 pieces). In the OLED
# zone (no switch plate there) v3 (2026-12-27) is built around the REAL Newhaven modules (v2 used a too small 88 x 27.8
# board and its strip ran over the OLED PCB, the M2.5 heads and the header):
#   OLED PCB 89.2 x 44 on 4.5 mm spacers = case z 4.5-6.1 (frame z -0.5..1.1), bezel 89 x 29.6 up to case z 8.5 (frame 3.5),
#   M2.5 x 12 DIN 912 heads d4.5 on the PCB up to case z 8.6 (frame 3.6), 1x20 header 2.5 mm below the PCB top edge,
#   MEASURED on the built SEQ: OLED glass top +2.6 above the switch plate (calculated 3.5) -> sheet underside at +2.7,
#   PCB gaps 1.8 mm (pitch 91), encoders (12 x 12 x 4.5) below the OLEDs, panel back at case z 10.0.
# - rear STRIP behind the OLED PCBs (to 0.5 mm before them) with the step + 1.5 mm TONGUE into the case's empty hook slot (v2)
# - SHEET 2.2 mm over the whole OLED zone on the glass/bezel (frame z 2.7-4.9): it lies ON the bezels like the former loose
#   OLED support frames (print/oled_steun, now obsolete), windows 80.6 x 24.6 (panel window + 0.3), pockets over the 8 heads
#   (d6, 0.3 above them, 1.0 left), an open slot over each header
# - encoder BAND below the OLED PCBs: full 4.9 mm (0.5 above the encoder bodies), d8 holes for the bushings
# - WEBS 1.0 mm in the 1.8 mm gaps between the OLED PCBs (0.4 each side), strip -> band, under the sheet
# - right web as v2; splits moved 0.65 to the right of the OLED gaps so every web stays whole in one piece
# Panel coordinates as panel/build_panel.py: mm, origin top left of the front panel, y DOWN, frame z 0 = switch plate top.
#   python3 gen_lichtplaat.py -> lichtplaat_build.json (print part, panel side down) + lichtplaat_kast.json (in the case)
import json, math, os

D = os.path.dirname(os.path.abspath(__file__))
H, LOW_H = 4.9, 2.0
M_FRONT, MX_CELL, SO_HOLE, MEC_HOLE = 0.5, 15.6 + 2 * 1.0, 4.6, 13.5
SPLIT, SPLIT_GAP = (194.85, 376.85), 0.2     # v3: OLED gap (194.2 / 376.2) + 0.65: the web there stays in the left piece
EXT, MM = 2.0, 62 / 19.05
PW, PH = 1545 / MM, 470 / MM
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
XN, YS, XS, YN = 103.0, 54.0, 110.0, ENC_Y + 6.8          # switch plate notch
X0, X1, Y0, Y1 = 0.5, PW - 0.5, -EXT + 2.0, PH + EXT - 2.0

# ---- the new OLED strip (case model, local panel coordinates: case y = PH + EXT - panel y) ----
HCASE = PH + 2 * EXT                                        # 148.41
def py(local_y): return PH + EXT - local_y                  # case local y -> panel y
OLED_Y0, OLED_Y1 = BOARD_Y, BOARD_Y + 44.0                 # real OLED PCB (panel y 3.16-47.16), x OLED_C +- 44.6
BEZ_Y0, BEZ_Y1 = OLED_Y1 - 6.6 - 29.6, OLED_Y1 - 6.6       # bezel 89 x 29.6
# MEASURED (Niels 2026-12-28, from the top of the column PCB): switch plate top 5.5, OLED PCB top 6.0, glass top 8.0
# -> from the switch plate top (= frame z 0): OLED PCB top +0.5, glass +2.5 (the column PCB is 5.5 below, not 5.0)
# (2026-12-28, test with the frame on the OLED next to the plain frame on the switch plate: the OLED part sat 1 mm LOWER)
# -> relative to the switch plate top the OLED PCB top is -0.5 and the glass +1.5 (the 5.5 was not to the plate's top)
# (2026-12-28, test: the OLED part still sat ~0.5 HIGH; rounded to 0.4 = 2 layers of 0.2, a bit high is safer than too short
# bosses that pull the frame down) -> OLED PCB top -0.1, glass +1.9; the sheet keeps its 0.4 over the glass (sheet 2.6 thick)
COLUMN_PCB_TOP = -6.5
OLED_TOP_PLATE = 1.9
OLED_PCB_TOP = -0.1                                         # frame z (tested 2026-12-28: 1 mm lower than the first measurement)
SHEET_Z0 = OLED_TOP_PLATE + 0.4                             # sheet underside 0.4 above the glass (frame z 1.9): sheet 3.0 thick;
                                                            # it never rests on the glass, so only the bosses set the height (no bending)
HEADS = [(OLED_C[d][0] + dx, OLED_Y0 + dy) for d in range(4) for dx in (-41.6, 41.6) for dy in (3.0, 41.0)]
HEAD_POCKET = (6.0, 3.9)                                    # d6 (head 4.5), up to frame z 3.9 (head top 3.6)
HDR_Y = OLED_Y0 + 2.5                                       # 1x20 header row, pins OLED_C -24.13 .. +24.13
GAPS = [(OLED_C[d][0] + OLED_C[d + 1][0]) / 2 for d in range(3)]   # 194.2 / 285.2 / 376.2
BAND_Y0 = OLED_Y1 + 0.45                                    # encoder band starts 0.45 below the OLED PCB
ENC_HOLE = 8.0                                              # EC11E bushing d7
WIN_GLASS = (86.0, 30.0, 1.0)                               # smoked acrylic OLED window (oled_raampje): 86 x 30 x 1.0, corners r 1,
                                                            # glued under the panel with a 3 mm rim around the 80 x 24 window
WIN_P = (86.3, 30.3, 1.0)                                   # its opening in the light frame (0.15 around, straight through: glued to the panel)
STRIP_Y1 = OLED_Y0 - 0.5    # rear strip: 0.5 mm before the OLED PCBs (v2 ran 6.5 mm over them)
STEP_Y0 = py(147.9)         # low step (frame z 0-1.0 = case z 5-6.0) up to here: under the rear ledge (z 7+) and the rear block
TONGUE_Y0 = py(152.0)       # tongue end in the hook slot (slot to 152.4)
STEP_H = 1.0
TONGUE = (-1.5, 0.0)        # frame z = case z 3.5-5.0, the switch plate level; slot 3.2-5.3
STRIP_X0 = XN + 0.3         # 0.3 mm from the left block's switch plate edge (it fills the slot left of X 103)
WEB_X0 = 467.5              # right web (panel x = case x - 2): right of OLED 4 (case 467.7) and column PCB 4 (case 469.0)

steps = []
def s(cmd, **p): steps.append({"command": cmd, "params": p})
def box(name, x0, y0, x1, y1, z0, z1, **kw):
    # panel y DOWN -> SolidCraft Y = -panel y
    s("solid.box", corner=[round(x0, 3), round(-y1, 3), round(z0, 3)], length=round(x1 - x0, 3), width=round(y1 - y0, 3),
      height=round(z1 - z0, 3), name=name, **kw)
def cyl(name, x, y, d, **kw):
    s("solid.cylinder", base=[round(x, 3), round(-y, 3), -1.0], diameter=d, height=H + 2.0, name=name, **kw)

box("Frame", X0, Y0, X1, Y1, 0.0, H, operation="new", body_name="Lichtplaat")
box("Notch 1", XN, Y0 - 1, X1 + 1, YS, -1.0, H + 1, operation="cut", targets=["Lichtplaat"])
box("Notch 2", XS, Y0 - 1, X1 + 1, YN, -1.0, H + 1, operation="cut", targets=["Lichtplaat"])
k = 0
for xs, y in [(CX[4 * d:4 * d + 4], yy) for d in range(4) for yy in ROWS] + [(LXc, TR_Y)]:
    x0, x1 = min(xs) - CAP / 2 - CUT_M - M_FRONT, max(xs) + CAP / 2 + CUT_M + M_FRONT
    # (2026-12-28, photo IMG_8130: the low 2 mm grid in the MX row slots printed in the air - the frame prints panel side down,
    # so the grid (frame z 0-2) came last over the open slot: loops of string) the slot now goes STRAIGHT THROUGH, no grid
    # (the switches sit in the switch plate and have opaque housings: the grid had no function left)
    box("MX slot %d" % k, x0, y - CAP / 2 - CUT_M - M_FRONT, x1, y + CAP / 2 + CUT_M + M_FRONT, -1.0, H + 1, operation="cut", targets=["Lichtplaat"])
    for j, x in enumerate(xs):
        box("MX cell %d %d" % (k, j), x - MX_CELL / 2, y - MX_CELL / 2, x + MX_CELL / 2, y + MX_CELL / 2, -1.0, H + 1, operation="cut", targets=["Lichtplaat"])
    k += 1
for r, n in enumerate(SMALL_N):
    for c in range(n):
        box("MEC %d %d" % (r, c), LXc[c] - MEC_HOLE / 2, SROW[r] - MEC_HOLE / 2, LXc[c] + MEC_HOLE / 2, SROW[r] + MEC_HOLE / 2, -1.0, H + 1,
            operation="cut", targets=["Lichtplaat"])
box("Datawheel", DW[0] - 6.5 - M_FRONT, DW[1] - 7.0 - M_FRONT, DW[0] + 6.5 + M_FRONT, DW[1] + 7.0 + M_FRONT, -1.0, H + 1, operation="cut", targets=["Lichtplaat"])
cyl("Beat LED", BEAT[0], BEAT[1], 3.6 + 2 * M_FRONT, operation="cut", targets=["Lichtplaat"])
# (2026-12-27) panel printed FACE UP with a flat back (raised legends; the white first-layer inlay would not stick on the
# Textured PEI): no panel bosses through the frame any more - the stack screws go INTO the light frame: blind pilot 2.2 mm
# (M2.5 taps itself in PLA) from the underside to 0.5 under the top. 22 stack points: M2.5 x 12 from the PCB back (stack 8.2 +
# 3.8 in the frame); 8 margin points: M2.5 x 5 from under the switch plate (1.5 + 3.5)
PILOT_STACK = 2.2
for j, (x, y) in enumerate(STACK + MARGIN):
    s("solid.cylinder", base=[round(x, 3), round(-y, 3), -1.0], diameter=PILOT_STACK, height=round(H - 0.5 + 1.0, 3),
      operation="cut", targets=["Lichtplaat"], name="Stack pilot %d" % j)
# the OLED strip + step + tongue, and the right web
box("OLED strip", XN - 1.0, Y0, X1, STRIP_Y1, 0.0, H, operation="join", targets=["Lichtplaat"])          # grows out of the left block
TX1 = X1 - 0.5               # v3: tongue / step / wedge stop 0.5 before the right end (they touched the end wall in the slot)
# v3: sheet on the bezels, encoder band, webs in the OLED PCB gaps
box("OLED sheet", XN - 1.0, STRIP_Y1 - 0.01, X1, BAND_Y0 + 0.01, SHEET_Z0, H, operation="join", targets=["Lichtplaat"])
box("Encoder band", XN - 1.0, BAND_Y0, X1, YN + 0.01, 0.0, H, operation="join", targets=["Lichtplaat"])
for j, xc in enumerate(GAPS):
    box("OLED web %d" % j, xc - 0.5, STRIP_Y1 - 0.01, xc + 0.5, BAND_Y0 + 0.01, 0.0, SHEET_Z0 + 0.01, operation="join", targets=["Lichtplaat"])
# (2026-12-28, user: the narrow bridge between the windows of OLED 2 and 3 feels like a hinge) two continuous RIBS along X under
# the sheet, where the OLED PCB has no bezel: below the bezels (to the encoder band, which it widens by ~7 mm) and above them
# (to the rear strip; the header slot is cut through afterwards). Down to 1.0 above the OLED PCB (room for the glass flex / small
# parts on the PCB edge), 0.4 from the bezel: the frame becomes a stiff ring around every window. Printed panel side down:
# plain vertical walls, no overhang.
RIB_Z0 = OLED_PCB_TOP + 1.0
box("OLED rib low", XN - 1.0, BEZ_Y1 + 0.4, X1, BAND_Y0 + 0.01, RIB_Z0, SHEET_Z0 + 0.01, operation="join", targets=["Lichtplaat"])
box("OLED rib high", XN - 1.0, STRIP_Y1 - 0.01, X1, BEZ_Y0 - 0.4, RIB_Z0, SHEET_Z0 + 0.01, operation="join", targets=["Lichtplaat"])
for d in range(4):
    box("OLED window %d" % d, OLED_C[d][0] - 40.3, OLED_C[d][1] + 1.5 - 12.3, OLED_C[d][0] + 40.3, OLED_C[d][1] + 1.5 + 12.3, -1.0, H + 1,
        operation="cut", targets=["Lichtplaat"])
    box("Header slot %d" % d, OLED_C[d][0] - 25.5, HDR_Y - 1.7, OLED_C[d][0] + 25.5, HDR_Y + 1.7, -1.0, H + 1, operation="cut", targets=["Lichtplaat"])
    # (2026-12-28) pocket for a clear / smoked resin window (JLC3DP) over each OLED, in the sheet's top (panel side): the 82 x 26
    # x 1.0 window lies flush with the frame top, the panel's 80 x 24 window edge (1 mm all round) clamps it
    box("Window pocket %d" % d, OLED_C[d][0] - WIN_P[0] / 2, OLED_C[d][1] + 1.5 - WIN_P[1] / 2, OLED_C[d][0] + WIN_P[0] / 2,
        OLED_C[d][1] + 1.5 + WIN_P[1] / 2, -1.0, H + 1, operation="cut", targets=["Lichtplaat"])   # (2026-12-28) straight THROUGH: the
    # 1 mm pocket left a 2.85 mm ledge that printed in the air (strings); the window is glued to the panel and needs no ledge
# (2026-12-27, user: the OLEDs only hung on their 4 screws, nothing held them at the top) the 4 OLED screws per module now go
# INTO the light frame: the DIN 912 + nut are replaced by an M2.5 screw from the back of the column PCB (column PCB 1.6 + 4.5
# printed spacer + OLED PCB 1.6 = 7.7) into a BOSS that comes down from the sheet onto the OLED PCB (where the head was). 16
# fixed points at the top; the frame itself sits in the case (rear strip, tongue, v2 shelf). Pilot 2.2 (M2.5 taps itself in
# PLA), blind 0.3 under the frame top. Screw: M2.5 x 12 + 2 washers 0.5 (tip at frame z 4.4) or M2.5 x 10 (tip at 3.4).
# OLED_PCB_TOP: defined at the top (next to OLED_TOP_PLATE)
                                                            # and the screws pulled the frame down around them)
BOSS_D, PILOT_D = 5.0, 2.2
for j, (x, y) in enumerate(HEADS):
    s("solid.cylinder", base=[round(x, 3), round(-y, 3), OLED_PCB_TOP + 0.05], diameter=BOSS_D, height=round(SHEET_Z0 - OLED_PCB_TOP - 0.05 + 0.01, 3),
      operation="join", targets=["Lichtplaat"], name="OLED boss %d" % j)
    s("solid.cylinder", base=[round(x, 3), round(-y, 3), OLED_PCB_TOP - 0.5], diameter=PILOT_D, height=round(H - 0.3 - OLED_PCB_TOP + 0.5, 3),
      operation="cut", targets=["Lichtplaat"], name="OLED screw pilot %d" % j)
for k, x in enumerate(CX):
    cyl("Encoder hole %d" % k, x, ENC_Y, ENC_HOLE, operation="cut", targets=["Lichtplaat"])
# (2026-12-27, "plat op plat") no tongue any more. The rear strip's underside (frame z 0 = case 5.0) is FLAT and rests on the
# case v2's flat shelf (0.15); behind the panel edge a short STEP runs under the case's rear ledge (0.15 under it, case z 6.85)
# and follows the rear block's 45 deg underside (0.2) down to 0.8 mm: it holds the ledge between panel and frame. Printed
# panel side down the step's faces look down only 0.8 mm flat + 45 deg: no supports, no strings.
ZST = 1.85                                                  # step top (frame z) = case 6.85, 0.15 under the ledge (7.0)
blk = lambda uu: round(149.0 - (uu + PH + EXT), 3)          # frame z 0.2 under the block's 45 deg underside (case z = 154.2 - y)
u_st = round(149.0 - PH - EXT - ZST, 3)                     # where the step top meets the 45 deg line
u_end = round(149.0 - PH - EXT - 0.8, 3)                    # step end, 0.8 thick
# (2026-12-28, user: the 45 deg face does not print cleanly) STRAIGHT steps instead of the 45 deg face: a 2-step stair that stays
# under the rear block's 45 deg underside (0.2): full height to u_st, 0.8 high to u_end; printed panel side down only short flat
# overhangs (0.7 / 1.0 mm), no slanted face
rear_stair = [[0.0, 0.0], [0.0, ZST], [u_st, ZST], [u_st, 0.8], [u_end, 0.8], [u_end, 0.0]]
# (2026-12-28, user: "only the slanted corner of the WINDOW had to go, not the mounting system") back to the TESTED v4 step
# (testset "past goed"): full height to u_st, then 45 deg along the rear block's underside down to 0.8 at u_end
rear = [[0.0, 0.0], [0.0, ZST], [u_st, ZST], [u_end, 0.8], [u_end, 0.0]]
# (2026-12-28) the step was removed by mistake (the user only meant the window's 45 deg ledge, see "Window pocket"): the
# straight 2-step stair is BACK, it is how the frame is held in the case (under the rear ledge)
STRIP_X0 = 103.3
s("sketch.create", plane="YZ", offset=str(STRIP_X0), name="Rear step profile")
s("sketch.line", points=rear, closed=True)
s("sketch.finish")
s("solid.extrude", sketch="Rear step profile", distance=round(TX1 - STRIP_X0, 3), operation="join", targets=["Lichtplaat"], name="Rear step (flat bottom)")
box("Right web", WEB_X0, Y0, X1, YN + 1.0, 0.0, H, operation="join", targets=["Lichtplaat"])
# split into 3 pieces at the same places as v1
s("solid.split_body", body="Lichtplaat", plane={"origin": [SPLIT[0], 0, 0], "normal": [1, 0, 0]}, body_names=["Lichtplaat links"], name="Split 1")
s("solid.split_body", body="Lichtplaat", plane={"origin": [SPLIT[1], 0, 0], "normal": [1, 0, 0]}, body_names=["Lichtplaat midden"], name="Split 2")
s("body.rename", bodies=["Lichtplaat"], name="Lichtplaat rechts")
for nm, x in (("Lichtplaat links", SPLIT[0]), ("Lichtplaat midden", SPLIT[1])):   # 0.2 mm gap at each split
    s("solid.box", corner=[round(x - SPLIT_GAP / 2, 3), -200.0, -3.0], length=SPLIT_GAP / 2, width=260.0, height=10.0, operation="cut",
      targets=[nm], name=nm + " gap")
s("solid.box", corner=[round(SPLIT[0], 3), -200.0, -3.0], length=SPLIT_GAP / 2, width=260.0, height=10.0, operation="cut",
  targets=["Lichtplaat midden"], name="Midden gap links")
s("solid.box", corner=[round(SPLIT[1], 3), -200.0, -3.0], length=SPLIT_GAP / 2, width=260.0, height=10.0, operation="cut",
  targets=["Lichtplaat rechts"], name="Rechts gap links")
# (2026-12-25, idea Niels) dovetail "puzzle" joints over the full thickness at both splits: the pieces lock in the plane.
# Per split: one in the OLED strip, two in the solid band between the key groups (clear of the standoff holes at y 83.2
# and 107.2). Tab on the left piece, pocket (+0.15 mm) in the right piece.
def dovetail(xs, y, grow):
    a, b, L = 2.0 + grow, 3.5 + grow, 4.5 + grow
    return [[round(xs - 0.6, 3), round(-(y - a), 3)], [round(xs + L, 3), round(-(y - b), 3)], [round(xs + L, 3), round(-(y + b), 3)],
            [round(xs - 0.6, 3), round(-(y + a), 3)]]
for i, (xs, left, right) in enumerate(((SPLIT[0], "Lichtplaat links", "Lichtplaat midden"), (SPLIT[1], "Lichtplaat midden", "Lichtplaat rechts"))):
    for j, y in enumerate((ENC_Y, 70.5, 95.5)):        # v3: the first one in the encoder band (v2: in the strip)
        for tag, grow, op, tgt in (("pocket", 0.15, "cut", right), ("tab", 0.0, "join", left)):
            nm = "Dovetail %d %d %s" % (i, j, tag)
            s("sketch.create", plane="XY", offset="0", name=nm + " sketch")
            s("sketch.line", points=dovetail(xs, y, grow), closed=True)
            s("sketch.finish")
            s("solid.extrude", sketch=nm + " sketch", distance=H, operation=op, targets=[tgt], name=nm)
# (2026-12-28, photo IMG_8131) the margin screw holes of the switch plate at x 194.2 / 376.2 (front edge) sat ON the splits
# (194.85 / 376.85, pilot d2.2): half a hole in each piece. Near the front edge the split now JOGS to the right of the pilot:
# the part of the right piece over x SPLIT .. SPLIT + 1.55, y 124 .. front moves to the left piece (0.2 gap kept on the jog),
# and the pilot is cut again, whole, in the left piece.
JOG_Y0, JOG_W = 124.0, 1.55
for i, (xs, left, right) in enumerate(((SPLIT[0], "Lichtplaat links", "Lichtplaat midden"), (SPLIT[1], "Lichtplaat midden", "Lichtplaat rechts"))):
    nm = "Split jog %d" % i
    box(nm, xs, JOG_Y0, xs + JOG_W, Y1 + 1.0, -1.0, H + 1.0, operation="new", body_name=nm)
    s("solid.combine", target=nm, tools=[right], operation="intersect", keep_tools=True, name=nm + " piece")
    box(nm + " cut", xs - 0.1, JOG_Y0 - SPLIT_GAP, xs + JOG_W + SPLIT_GAP, Y1 + 1.0, -1.0, H + 1.0, operation="cut", targets=[right])
    box(nm + " bridge", xs - SPLIT_GAP, JOG_Y0, xs + 0.2, Y1, 0.0, H, operation="join", targets=[left])
    s("solid.combine", target=left, tools=[nm], operation="union", name=nm + " join")
    mx, my = [(x, y) for x, y in MARGIN if abs(x - xs) < 1.0][0]
    s("solid.cylinder", base=[round(mx, 3), round(-my, 3), -1.0], diameter=PILOT_STACK, height=round(H - 0.5 + 1.0, 3),
      operation="cut", targets=[left], name=nm + " pilot")
s("appearance.assign", bodies=["Lichtplaat links", "Lichtplaat midden", "Lichtplaat rechts"], color="#1d1f22")
build = list(steps)
json.dump({"commands": build}, open(os.path.join(D, "lichtplaat_build.json"), "w"), indent=0)

# ---- the same in the case model: panel (x, y) -> case local (x, PH + EXT - y), frame z -> case z 5 + z; then T ----
LIFT = 23.22010301254749
case = []
for st in steps:
    if st["command"] in ("appearance.assign",):
        continue
    st = json.loads(json.dumps(st))
    p = st["params"]
    if "name" in p and st["command"] != "body.rename": p["name"] = "LP " + p["name"]
    if "sketch" in p: p["sketch"] = "LP " + p["sketch"]
    case.append(st)
# panel-Y (SolidCraft Y = -panel y) -> local y = PH + EXT + Y ; z -> 5 + z : a move by (0, PH+EXT, 5) then rotate 45 about X, then +LIFT
for nm in ("Lichtplaat links", "Lichtplaat midden", "Lichtplaat rechts"):
    case.append({"command": "solid.move", "params": {"bodies": [nm], "translate": [EXT, round(PH + EXT, 4), 5.0], "name": "LP place " + nm}})   # frame x = case x - 2
    case.append({"command": "solid.move", "params": {"bodies": [nm], "origin": [0, 0, 0], "axis": [1, 0, 0], "angle": "45 deg", "name": "LP tilt " + nm}})
    case.append({"command": "solid.move", "params": {"bodies": [nm], "translate": [0, 0, round(LIFT, 4)], "name": "LP lift " + nm}})
json.dump({"commands": case}, open("/tmp/kast3d/lichtplaat_kast.json", "w"), indent=0)
# ---- check model (frame coordinates): the real OLED modules, M2.5 heads, header pins (assumed 1.5 above the PCB), encoders ----
chk = []
def cb(name, x0, y0, x1, y1, z0, z1, first, body):
    chk.append({"command": "solid.box", "params": {"corner": [round(x0, 3), round(-y1, 3), round(z0, 3)], "length": round(x1 - x0, 3),
                "width": round(y1 - y0, 3), "height": round(z1 - z0, 3), "name": name, **({"operation": "new", "body_name": body} if first else {"operation": "join", "targets": [body]})}})
for d in range(4):
    xc = OLED_C[d][0]
    cb("chk pcb %d" % d, xc - 44.6, OLED_Y0, xc + 44.6, OLED_Y1, OLED_PCB_TOP - 1.6, OLED_PCB_TOP, d == 0, "CHK OLED PCB")
    cb("chk bezel %d" % d, xc - 44.5, BEZ_Y0, xc + 44.5, BEZ_Y1, OLED_PCB_TOP, OLED_TOP_PLATE, d == 0, "CHK bezel")   # measured
    cb("chk header %d" % d, xc - 24.4, HDR_Y - 1.27, xc + 24.4, HDR_Y + 1.27, OLED_PCB_TOP, OLED_PCB_TOP + 1.5, d == 0, "CHK header")
for j, (x, y) in enumerate(HEADS):   # (v3 bosses: the M2.5 shank, d2.5, from the OLED PCB top up to its tip at frame z 4.4)
    chk.append({"command": "solid.cylinder", "params": {"base": [round(x, 3), round(-y, 3), OLED_PCB_TOP], "diameter": 2.5, "height": 3.4, "name": "chk head %d" % j,
                **({"operation": "new", "body_name": "CHK heads"} if j == 0 else {"operation": "join", "targets": ["CHK heads"]})}})
for k, x in enumerate(CX):
    cb("chk enc %d" % k, x - 6.0, ENC_Y - 6.0, x + 6.0, ENC_Y + 6.0, COLUMN_PCB_TOP, COLUMN_PCB_TOP + 4.5, k == 0, "CHK encoders")
    chk.append({"command": "solid.cylinder", "params": {"base": [round(x, 3), round(-ENC_Y, 3), COLUMN_PCB_TOP + 4.5], "diameter": 7.0, "height": 7.0, "name": "chk bush %d" % k,
                **({"operation": "new", "body_name": "CHK bushings"} if k == 0 else {"operation": "join", "targets": ["CHK bushings"]})}})
json.dump({"commands": chk}, open(os.path.join(D, "lichtplaat_check.json"), "w"), indent=0)
print("lichtplaat v4 (plat op plat + opstap): %d steps; strip panel y %.2f..%.2f (step to %.2f), sheet to %.2f, band %.2f..%.2f" % (
    len(steps), Y0, STRIP_Y1, -u_end, BAND_Y0, BAND_Y0, YN))
