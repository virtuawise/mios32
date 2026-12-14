# Black light frame between the switch plate and the front panel (the 5 mm gap of the pressed-in M2.5 x 5 blind
# standoffs, metal case). Without it the light of the key LEDs spreads sideways through that gap and comes out of every
# cut-out of the front panel (OLED windows, small keys, the other key rows).
#
# Geometry = case/gen_solidcraft.py (METAL) / panel/build_panel.py, panel mm, origin top left of the front panel, y down.
#   - full 5 mm (plate top -> front panel underside) everywhere on the plate, except under the front panel cut-outs
#     (+ 0.5 mm all round) and the plate cut-outs that are bigger (datawheel 13 x 14);
#   - inside each MX row slot a LOW grid (LOW_H) with one cell per switch: housing above the plate 15.6 mm + 1.0 mm slack.
#     A pressed cap stays ~3 mm above the plate (measured), so LOW_H = 2.0 leaves ~1 mm.
#   - MEC 3FTH9 small keys: 13.5 x 13.5 open (the 1T cap's skirt is wider than the 11 x 11 front cut-out); beat LED open;
#   - holes 4.6 mm at every standoff (OD 4.2: the standoff closes the hole, the bars between the rows stay tight).
# Outline: metal plate (2 mm narrower each side than the panel) inset 0.5 mm at the sides and 2 mm front/rear (bend radii
# of the hood), plate notch for the OLEDs/encoders kept exactly.
# Three pieces for a 256 mm bed (Bambu P2S), split in the gaps between the column groups (x 194.2 and 376.2).
# Print as exported: plate side on the bed (the low grid starts on the bed - no overhangs, no supports).
# Needs: pip install manifold3d numpy.
import os, struct
import numpy as np
from manifold3d import Manifold

H, LOW_H = 4.9, 2.0                              # 4.9 in the 5.0 gap: the standoffs carry the panel, <= 0.1 mm left
M_FRONT = 0.5                                     # frame edge back from the front panel cut-outs
MX_CELL = 15.6 + 2 * 1.0                          # MX housing above the plate + 1 mm slack
SO_HOLE = 4.6
MEC_HOLE = 13.5                                   # 1T cap: 10.6 top, skirt at the bottom up to ~12.7 (datasheet min. spacing 12.7 x 12.3)
SPLIT = (194.2, 376.2); SPLIT_GAP = 0.2

# ---- panel geometry (copied from case/gen_solidcraft.py) ----
EXT = 2.0
MM = 62 / 19.05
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
XN, YS, XS, YN = 103.0, 54.0, 110.0, ENC_Y + 6.8  # plate notch

# outline: metal plate x 0 .. PW (panel -EXT .. PW+EXT, 2 mm narrower each side), y -EXT .. PH+EXT
X0, X1, Y0, Y1 = 0.0 + 0.5, PW - 0.5, -EXT + 2.0, PH + EXT - 2.0


def box(x0, y0, x1, y1, z0=-1.0, z1=H + 1.0):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def rect_c(cx, cy, w, h, **kw):
    return box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, **kw)


body = box(X0, Y0, X1, Y1, 0, H) - box(XN, Y0 - 1, X1 + 1, YS) - box(XS, Y0 - 1, X1 + 1, YN)
# MX row slots: open above LOW_H, the low grid keeps one cell per switch
slots = [(CX[4 * d:4 * d + 4], y) for d in range(4) for y in ROWS] + [(LXc, TR_Y)]
for xs, y in slots:
    x0, x1 = min(xs) - CAP / 2 - CUT_M - M_FRONT, max(xs) + CAP / 2 + CUT_M + M_FRONT
    body -= box(x0, y - CAP / 2 - CUT_M - M_FRONT, x1, y + CAP / 2 + CUT_M + M_FRONT, LOW_H, H + 1)
    for x in xs:
        body -= rect_c(x, y, MX_CELL, MX_CELL)
for r, n in enumerate(SMALL_N):                    # MEC 3FTH9: front 11 x 11
    for c in range(n):
        body -= rect_c(LXc[c], SROW[r], MEC_HOLE, MEC_HOLE)
body -= rect_c(DW[0], DW[1], 13.0 + 2 * M_FRONT, 14.0 + 2 * M_FRONT)   # datawheel: plate cut-out 13 x 14 (front 7.5)
body -= Manifold.cylinder(H + 2, 3.6 / 2 + M_FRONT, 3.6 / 2 + M_FRONT, 48).translate([BEAT[0], BEAT[1], -1])
for x, y in STACK + MARGIN:
    body -= Manifold.cylinder(H + 2, SO_HOLE / 2, SO_HOLE / 2, 64).translate([x, y, -1])

pieces = []
edges = [X0 - 1] + list(SPLIT) + [X1 + 1]
for k in range(3):
    a = edges[k] + (SPLIT_GAP / 2 if k else 0); b = edges[k + 1] - (SPLIT_GAP / 2 if k < 2 else 0)
    pieces.append(body ^ box(a, Y0 - 1, b, Y1 + 1))


def write_stl(m, path, name):
    m = m.scale([1, -1, 1])                       # panel y down -> y up (seen from the front panel side)
    bb = m.bounding_box(); m = m.translate([-bb[0], -bb[1], 0])
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]; t = np.asarray(mesh.tri_verts)
    with open(path, "wb") as f:
        f.write(name.encode().ljust(80, b" ")); f.write(struct.pack("<I", len(t)))
        for a, b, c in t:
            p, q, r = v[a], v[b], v[c]
            n = np.cross(q - p, r - p); n = n / (np.linalg.norm(n) or 1)
            f.write(struct.pack("<12fH", *n, *p, *q, *r, 0))
    bb = m.bounding_box()
    print(os.path.basename(path), len(t), "triangles, %.1f cm3, %.1f x %.1f x %.1f mm"
          % (m.volume() / 1000, bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2]))


D = os.path.dirname(os.path.abspath(__file__))
for k, (p, nm) in enumerate(zip(pieces, ("left", "mid", "right"))):
    write_stl(p, os.path.join(D, "front_frame_%d_%s.stl" % (k + 1, nm)), "front frame %s 5 mm" % nm)
