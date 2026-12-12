# Black spacer frames (replace the loose 3.5 mm stack tubes): fill the 3.5 mm gap between the key PCB top and the switch
# plate along the edges, so the key LEDs can no longer leak sideways out of the sandwich towards the OLEDs (the plate
# stops 3.1 mm above the top key row of the columns).
#
# Coordinates are the board's own kicad_pcb coordinates (mm, y down), z = 0 on the PCB top, height 3.5 (= plate 5.0 - 1.5).
# All bars were checked against the F courtyards and the B-side THT pin tails of the boards (tmp check script):
# no overlap except the pockets listed (low SMD parts, the frame bridges over them; printed PCB side up, so the
# pockets are open at the top while printing - no supports).
#
# COLUMN (column.kicad_pcb):
#   - plate edge towards the OLEDs at y 158.02, top MX row housing (14 mm) starts at 161.07, encoder bodies end at 157.08
#   - MX housings: x 116.72 + 19.05 k +- 7.05, y 168.12 / 192.09 / 216.06 +- 7.05; CL caps right column x 182.62-184.18
#   - stack holes H5-H8 at (103.5 | 187.1, 180 | 204), PCB outline 99.95-190.65 x 99.95-226.05, column pitch 91.0
# LEFT (left.kicad_pcb): the plate covers the whole board; its right edge faces the open pocket next to column 1.
#   - J3 / J1 (core cables, B side) pin tails at x 104.15-108.39, y 105.4-124.9 / 137.0-148.9 -> left strip only to 103.7
#   - J2 / J4 pin tails up to x 196.39 -> right strip from 196.8; CL5 (0603, x 197.95-199.5, y 219.6-222.65) -> pocket
#   - 3FTH9 rows end y 181.29 / start 187.19 (bar through H3/H4), row 3 ends 197.88 and MX row starts 209.01 (bar through
#     H5/H6); U1-U5 start y 107.25 (top strip with H1/H2), MX housings x 105.95-196.25, bottom CL1-5 end y 222.65
# Print in black PETG, layer 0.25 (first layer 0.25 too: exactly 3.5 mm), 4 walls + 100 % infill so it is light-tight.
# Needs: pip install manifold3d numpy.
# Writes print/stack_frame_column.stl, stack_frame_column_4x.stl, stack_frame_left.stl and stack_frames_all5.stl
# (4 columns + left on one 256 x 256 bed, e.g. Bambu P2S).
import os, struct
import numpy as np
from manifold3d import Manifold

H = 3.5
HOLE = 3.2                                    # prints ~3.0: M2.5 + room for 0.3-0.5 % PETG shrink over 83.6 mm
CL_FITTED = False                             # the CL 100 nF caps of the key PCBs are not fitted in the LED-board
                                              # build (each LED board has its own): solid walls, no pockets.
                                              # True = 1.3 mm bridges over the CL caps.

COLUMN = dict(
    X0=100.0, X1=190.8, Y0=157.6, Y1=226.0,  # 0.2 mm gap to the next column's frame (pitch 91.0)
    BARS=[                                    # (x0, y0, x1, y1)
        (100.0, 158.65, 190.8, 160.7),        # top strip, plate edge at 158.02, MX housing 161.07 ...
    ] + [(xa, 157.6, xb, 158.65) for xa, xb in  # ... widened to 0.5 mm from the encoder bodies (157.08), with notches
         ((100.0, 114.3), (119.1, 133.35), (138.15, 152.4), (157.2, 171.45), (176.25, 190.8))] + [
        # ^ notches 0.8 mm around the encoder MP lug pads (x 115.12-118.33 + 19.05 k, y to 157.82)
        (100.0, 223.5, 190.8, 226.0),         # bottom strip (housing ends 223.11, CL9-12 end 222.65)
        (100.0, 157.6, 107.0, 226.0),         # left strip with H5/H7 (housing starts 109.67)
        (184.5, 157.6, 190.8, 226.0),         # right strip with H6/H8 (CL4/8/12 end 184.18)
        (100.0, 178.0, 190.8, 182.0),         # bar between row 1 and 2, through H5/H6 (housings 175.17 / 185.04)
        (100.0, 202.0, 190.8, 206.0),         # bar between row 2 and 3, through H7/H8 (199.14 / 209.01)
        (100.0, 176.5, 108.5, 183.5), (100.0, 200.5, 108.5, 207.5),          # bosses around the holes
        (181.6, 176.5, 190.8, 183.5), (181.6, 200.5, 190.8, 207.5),
    ] + [(126.245 + 19.05 * k - 1.5, 158.4, 126.245 + 19.05 * k + 1.5, 226.0) for k in range(3)],
    # ^ walls between the MX columns (housings 123.77 | 128.72): every key in its own cell
    HOLES=[(103.5, 180.0), (103.5, 204.0), (187.1, 180.0), (187.1, 204.0)],
    POCKETS=[(126.25 + 19.05 * k - 1.0, y - 1.75, 126.25 + 19.05 * k + 1.0, y + 1.75, 1.3)
             for k in range(3) for y in (173.2, 197.17, 221.12)],   # CL1-3/5-7/9-11 0603 under the walls
)

LEFT = dict(
    X0=100.0, X1=200.3, Y0=100.2, Y1=226.0,  # 0.4 mm gap to the column 1 frame
    BARS=[
        (109.3, 100.2, 200.3, 106.8),         # top strip with H1/H2 (U1-U5 start 107.25)
        (100.0, 100.2, 109.3, 104.5),         # ... lower over the J3 pin tails (pads from 105.37: 0.87 mm)
        (100.0, 100.2, 103.3, 226.0),         # left strip (J3/J1 pin tail pads from x 104.15: 0.85 mm)
        (197.2, 100.2, 200.3, 226.0),         # right strip (J2/J4 pin tail pads to 196.39: 0.81 mm; MX housing 196.25)
        (100.0, 223.5, 200.3, 226.0),         # bottom strip
        (100.0, 181.5, 200.3, 186.9),         # bar between 3FTH9 row 2 and 3, through H3/H4
        (100.0, 198.3, 200.3, 208.6),         # bar between 3FTH9 row 3 and the MX row, through H5/H6 (MX housings from 209.01)
        (158.0, 186.9, 200.3, 198.3),         # filled block right of the 3 keys of 3FTH9 row 3 (S13 courtyard ends x 157.44)
        (100.0, 149.7, 200.3, 153.5),         # stiffening bar above 3FTH9 row 1 (courtyards from 154.01; J1/J4/J5 pin tail pads end 148.85: 0.85 mm)
    ] + [(122.525 + 19.05 * k - 1.5, 204.7, 122.525 + 19.05 * k + 1.5, 223.5) for k in range(4)],
    # ^ walls between the 5 MX keys only (housings 120.05 | 125.0): every RGB key its own cell. The MEC 3FTH9 keys
    #   have their LED inside the switch and no RGB LED below them, so no walls there.
    HOLES=[(124.0, 103.5), (186.0, 103.5), (122.53, 184.25), (179.68, 184.25), (104.5, 201.5), (195.8, 201.5)],
    POCKETS=[(197.75, 219.4, 199.7, 222.85, 1.3)]    # CL5 0603 (0.9 mm high) -> bridge, 1.3 mm free
    + [(122.53 + 19.05 * k - 1.0, 219.37, 122.53 + 19.05 * k + 1.0, 222.87, 1.3) for k in range(4)],   # CL1-4
)


def frame(b):
    m = None
    for x0, y0, x1, y1 in b["BARS"]:
        c = Manifold.cube([x1 - x0, y1 - y0, H]).translate([x0, y0, 0])
        m = c if m is None else m + c
    for x, y in b["HOLES"]:
        m = m - Manifold.cylinder(H + 2, HOLE / 2, HOLE / 2, 64).translate([x, y, -1])
    for x0, y0, x1, y1, h in (b["POCKETS"] if CL_FITTED else []):
        m = m - Manifold.cube([x1 - x0, y1 - y0, h + 1]).translate([x0, y0, -1])
    # y down (KiCad) -> y up, origin at the frame corner; flip upside down for printing (PCB side up, pockets open)
    m = m.translate([-b["X0"], -b["Y1"], 0]).scale([1, -1, 1])
    return m.mirror([0, 0, 1]).translate([0, 0, H]).mirror([1, 0, 0]).translate([b["X1"] - b["X0"], 0, 0])


def write_stl(m, path, name):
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
col, left = frame(COLUMN), frame(LEFT)
write_stl(col, os.path.join(D, "stack_frame_column.stl"), "stack frame column 3.5 mm M2.5")
write_stl(left, os.path.join(D, "stack_frame_left.stl"), "stack frame left 3.5 mm M2.5")
CW, CL = COLUMN["X1"] - COLUMN["X0"], COLUMN["Y1"] - COLUMN["Y0"]
four = None
for k in range(4):                            # 2 x 2, 5 mm apart (about 187 x 141 mm)
    f = col.translate([(k % 2) * (CW + 5), (k // 2) * (CL + 5), 0])
    four = f if four is None else four + f
write_stl(four, os.path.join(D, "stack_frame_column_4x.stl"), "stack frame column 4x 3.5 mm M2.5")
# left frame turned 90 degrees under the 2 x 2 block: about 187 x 246 mm in total
lr = left.rotate([0, 0, 90])
bb = lr.bounding_box()
lr = lr.translate([-bb[0], -bb[1] + 2 * (CL + 5), 0])
write_stl(four + lr, os.path.join(D, "stack_frames_all5.stl"), "stack frames 4 columns + left 3.5 mm M2.5")
