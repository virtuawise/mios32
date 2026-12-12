# Black spacer frame per column PCB (replaces the 4 loose 3.5 mm stack tubes of a column): fills the 3.5 mm gap
# between the key PCB top and the switch plate along the edges, so the key LEDs can no longer leak sideways out of
# the sandwich towards the OLEDs (the plate stops 3.1 mm above the top key row).
#
# Coordinates are column.kicad_pcb coordinates (mm, y down), z = 0 on the PCB top, height 3.5 (= plate 5.0 - 1.5).
# Clearances, taken from column.kicad_pcb and panel/plate.kicad_pcb:
#   - plate edge towards the OLEDs at y 158.02, top MX row housing (14 mm) starts at 161.07, encoder bodies end at 157.08
#   - MX housings: x 116.72 + 19.05 k +- 7.05, y 168.12 / 192.09 / 216.06 +- 7.05
#   - 100 nF 0603 CL caps: x 126.25 + 19.05 k (+- 0.78), y 173.2 / 197.17 / 221.12 (+- 1.53); right column CL x 182.62-184.18
#   - stack holes H5-H8 at (103.5 | 187.1, 180 | 204), PCB outline 99.95-190.65 x 99.95-226.05, column pitch 91.0
# Print in black PETG (or PLA), 100 % infill or >= 4 walls so it is light-tight; flat side on the bed, no supports.
# Needs: pip install manifold3d numpy.  Writes print/stack_frame_column.stl (1x) and stack_frame_column_4x.stl.
import os, struct
import numpy as np
from manifold3d import Manifold

H = 3.5
HOLE = 3.2                                    # prints ~3.0: M2.5 + room for 0.3-0.5 % PETG shrink over 83.6 mm
X0, X1 = 100.0, 190.8                         # 0.2 mm gap to the next column's frame (pitch 91.0)
Y0, Y1 = 158.1, 226.0                         # top: just inside the plate edge (158.02); bottom: PCB edge
BARS = [                                      # (x0, y0, x1, y1)
    (X0, Y0, X1, 160.7),                      # top strip under the plate edge (housing at 161.07)
    (X0, 223.5, X1, Y1),                      # bottom strip (housing ends 223.11, CL9-12 end 222.65)
    (X0, Y0, 107.0, Y1),                      # left strip with H5/H7 (housing starts 109.67)
    (184.5, Y0, X1, Y1),                      # right strip with H6/H8 (CL4/8/12 end 184.18)
    (X0, 178.0, X1, 182.0),                   # bar between row 1 and 2, through H5/H6 (housings 175.17 / 185.04)
    (X0, 202.0, X1, 206.0),                   # bar between row 2 and 3, through H7/H8 (199.14 / 209.01)
    (X0, 176.5, 108.5, 183.5), (X0, 200.5, 108.5, 207.5),          # bosses around the holes
    (181.6, 176.5, X1, 183.5), (181.6, 200.5, X1, 207.5),
]
HOLES = [(103.5, 180.0), (103.5, 204.0), (187.1, 180.0), (187.1, 204.0)]


def frame():
    m = None
    for x0, y0, x1, y1 in BARS:
        b = Manifold.cube([x1 - x0, y1 - y0, H]).translate([x0, y0, 0])
        m = b if m is None else m + b
    for x, y in HOLES:
        m = m - Manifold.cylinder(H + 2, HOLE / 2, HOLE / 2, 64).translate([x, y, -1])
    # y down (KiCad) -> y up for the STL, origin at the frame corner
    return m.translate([-X0, -Y1, 0]).scale([1, -1, 1])


def write_stl(m, path, name):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]; t = np.asarray(mesh.tri_verts)
    with open(path, "wb") as f:
        f.write(name.encode().ljust(80, b" ")); f.write(struct.pack("<I", len(t)))
        for a, b, c in t:
            p, q, r = v[a], v[b], v[c]
            n = np.cross(q - p, r - p); n = n / (np.linalg.norm(n) or 1)
            f.write(struct.pack("<12fH", *n, *p, *q, *r, 0))
    print(path, len(t), "triangles, volume %.1f cm3" % (m.volume() / 1000))


D = os.path.dirname(os.path.abspath(__file__))
one = frame()
write_stl(one, os.path.join(D, "stack_frame_column.stl"), "stack frame column 3.5 mm M2.5")
W, L = X1 - X0, Y1 - Y0
four = None
for k in range(4):                            # 2 x 2 on the bed, 5 mm apart (about 186 x 141 mm)
    f = one.translate([(k % 2) * (W + 5), (k // 2) * (L + 5), 0])
    four = f if four is None else four + f
write_stl(four, os.path.join(D, "stack_frame_column_4x.stl"), "stack frame column 4x 3.5 mm M2.5")
