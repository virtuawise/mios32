# 45 degree panel stand v3, synth style: two side cheeks (wedges) instead of loose feet / a gutter. Each cheek has a slot
# on its inner face that takes the side edge of switch plate + front panel (open at the top: slide the panel in from
# above, it rests on the slot bottom). Nothing touches the back of the PCBs. A 50 mm foot flange inwards keeps each cheek
# standing on its own. Same angle and height as gen_standaard_45.py (the 45 degrees are good).
#   python3 gen_zijwang_45.py  ->  prints the numbers; the SolidCraft steps are built from them (zijwang_45.sc)
# Slope coords: u along the slope (u = 0 at the PCB bottom edge, PCB top u = 126, up = +), v across (v = 0 LED-board
# back, front = -): key PCB ..-3.2, stack frame ..-6.7, switch plate ..-8.2, light frame ..-13.2, front panel ..-14.7.
# Panel (panel/build_panel.py): bottom edge u = -17.25, top edge u = 126 + 3.16 + 2.0 = 131.2; side edges 4.7 mm (left)
# and 9.7 mm (right) outside the PCBs. Local y: cheek outer face y = 0, inner face y = T, panel edge at y = T - SLOT_IN.
import math
s = math.sqrt(0.5)
def P(u, v):
    return (-s * (u + v), 30 + s * (u - v))
def inter(p1, d1, p2, d2):                      # intersection of two lines (point, direction)
    det = d1[0] * (-d2[1]) - d1[1] * (-d2[0])
    t = ((p2[0] - p1[0]) * (-d2[1]) - (p2[1] - p1[1]) * (-d2[0])) / det
    return (p1[0] + t * d1[0], p1[1] + t * d1[1])
T, SLOT_IN, SLOT_CLR = 10.0, 3.0, 0.3           # cheek thickness, panel edge inside the cheek face, clearance past it
U0, U_TOP = -17.25, 131.2
V_FRONT, V_PLATE, GAP = -14.7, -6.7, 0.3
V_CHEEK_F, U_CHEEK_T, V_CHEEK_B = V_FRONT - 5.0, U_TOP + 4.0, 8.0
X_BACK = -140.0
# outer wedge: front edge parallel to the panel 5 mm in front of it, top square to the slope, back edge down to X_BACK
A = P(V_CHEEK_F - 30 / s, V_CHEEK_F)              # front edge meets the table (z = 0)
B = P(U_CHEEK_T, V_CHEEK_F)
C = P(U_CHEEK_T, V_CHEEK_B)
Dp = (X_BACK, 0.0)
outer = [A, B, C, Dp]
# window: each edge moved inwards (front 26 so the slot stays in solid material, top 12, back 14, bottom 18)
def norm_in(p, q, dist):                        # outer polygon is clockwise in (x, z)? use the centroid side
    cx = sum(x for x, z in outer) / 4; cz = sum(z for x, z in outer) / 4
    dx, dz = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dz); nx, nz = -dz / L, dx / L
    if (cx - p[0]) * nx + (cz - p[1]) * nz < 0: nx, nz = -nx, -nz
    return (p[0] + nx * dist, p[1] + nz * dist), (dx, dz)
offs = [26.0, 12.0, 14.0, 18.0]
lines = [norm_in(outer[i], outer[(i + 1) % 4], offs[i]) for i in range(4)]
window = [inter(*lines[i - 1], *lines[i]) for i in range(4)]
slot = [P(U0, V_FRONT - GAP), P(U_CHEEK_T + 5, V_FRONT - GAP), P(U_CHEEK_T + 5, V_PLATE + GAP), P(U0, V_PLATE + GAP)]
def area(p):
    return 0.5 * abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))))
for n, p in (("outer", outer), ("window", window), ("slot", slot)):
    print(n, [(round(x, 3), round(z, 3)) for x, z in p], "area %.1f" % area(p))
print("panel bottom front corner", [round(c, 2) for c in P(U0, V_FRONT)], "top front", [round(c, 2) for c in P(U_TOP, V_FRONT)])
