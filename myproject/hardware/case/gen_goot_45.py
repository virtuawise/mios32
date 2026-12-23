# 45 degree panel stand v2: a continuous gutter along the whole bottom edge (2 pieces for the 256 mm bed) instead of two
# loose feet with pads on the LED board. Nothing touches the back of the PCBs: the gutter only holds the 17.25 mm strip
# of switch plate + front panel that sticks out below the PCB edge (front lip on the panel, back wall on the plate).
# Same angle and height as gen_standaard_45.py (the 45 degrees are good). Writes a SolidCraft command script:
#   python3 gen_goot_45.py  ->  goot_45_build.json (run it in SolidCraft, save goot_45.sc, export goot_45.stl)
# Slope coords: u along the slope (u = 0 at the PCB bottom edge, up = +), v across (v = 0 LED-board back, front = -):
# LED board 0..-1.6, key PCB ..-3.2, stack frame ..-6.7, switch plate ..-8.2, light frame ..-13.2, front panel ..-14.7.
import json, math, os
D = os.path.dirname(os.path.abspath(__file__))
s = math.sqrt(0.5)
def P(u, v):                                   # slope coords -> world (x, z), +x = front, as gen_standaard_45.py
    return (-s * (u + v), 30 + s * (u - v))
U0 = -17.25                                    # bottom edge of plate + panel: rests on the gutter floor
GAP = 0.5
VL = -14.7 - GAP                               # back face of the front lip
VB = -6.7 + GAP                                # front face of the back wall (plate back = -6.7)
UW = -1.5                                      # top of the back wall: 1.5 mm below the PCB / stack-frame edge
LIP_T, LIP_H, FLOOR_T, WALL_T = 3.0, 3.0, 5.0, 4.0
PANEL_W = 474.7137 + 2 * 2.0                   # panel/build_panel.py: PW + 2 * EXT
L = PANEL_W / 2                                # 2 pieces, each fits the 256 mm bed
X_BACK, FOOT_W, FOOT_T, FOOT_R = -110.0, 20.0, 5.0, 8.0
uv = [(U0 - FLOOR_T, VL - LIP_T), (U0 + LIP_H, VL - LIP_T), (U0 + LIP_H, VL), (U0, VL), (U0, VB), (UW, VB),
      (UW, VB + WALL_T)]
pts = [P(u, v) for u, v in uv]
xf, xb = pts[0][0], pts[-1][0]
pts = [(xf, 0.0)] + pts + [(xb, 0.0)]
area = 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))))
foot_len = xb - X_BACK
foot = foot_len * FOOT_W * FOOT_T                # before the corner fillets
vol = area * L + 2 * foot
print("profile points:", [(round(x, 2), round(z, 2)) for x, z in pts])
print("profile area %.1f mm2, piece length %.2f mm, expected volume %.0f mm3" % (area, L, vol))
print("bbox x %.2f..%.2f, z 0..%.2f" % (X_BACK, xf, max(z for x, z in pts)))
FY = [30.0, L - 30.0]                          # foot centres along the piece
cmds = [
    {"command": "parameters.add", "params": {"name": "lengte", "expression": "%.4f mm" % L}},
    {"command": "sketch.create", "params": {"plane": "XZ", "name": "Goot_profiel"}},
    {"command": "sketch.line", "params": {"points": [[round(x, 4), round(-z, 4)] for x, z in pts], "closed": True}},
    {"command": "sketch.finish", "params": {}},
    {"command": "solid.extrude", "params": {"sketch": "Goot_profiel", "distance": "lengte", "operation": "new",
                                            "body_name": "Goot", "name": "Goot"}},
]
for i, fy in enumerate(FY):
    cmds.append({"command": "solid.box", "params": {"length": foot_len + 5, "width": FOOT_W, "height": FOOT_T,
                 "corner": [X_BACK, fy - FOOT_W / 2, 0], "operation": "join", "targets": ["Goot"], "name": "Voet%d" % (i + 1)}})
json.dump({"commands": cmds, "expect_volume": vol, "pts": pts, "FY": FY, "X_BACK": X_BACK, "xb": xb, "L": L},
          open(os.path.join(D, "goot_45_build.json"), "w"), indent=1)
