# 45 degree panel stand, version WITH the front panel mounted (light frame + front panel stick out 17.25 mm past the
# PCB edge). Writes a SolidCraft command script; SolidCraft builds the part:
#   python3 gen_standaard_45.py && solidcraft-cli run standaard_45_build.json --save paneel_standaard_45.sc --out paneel_standaard_45.stl
# Stack (v = mm in front of the LED-board back): LED board 0..-1.6, key PCB ..-3.2, stack frame ..-6.7, switch plate ..-8.2,
# light frame / 5 mm bosses ..-13.2, front panel ..-14.7. Along the slope (u) the boards end at u = 0, plate + panel at
# u = -17.25 (panel y 146.41 vs board edge y 129.16, panel/build_panel.py).
import json, math, os
D = os.path.dirname(os.path.abspath(__file__))
s = math.sqrt(0.5)
def P(u, v):                                   # slope coords -> world (x, z); the panel back plane runs through (0, 30)
    return (-s * (u + v), 30 + s * (u - v))
U0 = -17.25                                    # panel/plate edge: rests on the ledge
V_FRONT, GAP, LIP_T, LIP_H, LEDGE_T = -14.7, 0.5, 3.0, 3.0, 5.0
VL = V_FRONT - GAP                             # back face of the lip
uv = [(U0 - LEDGE_T, VL - LIP_T), (U0 + LIP_H, VL - LIP_T), (U0 + LIP_H, VL), (U0, VL), (U0, 0),
      (18, 0), (18, 3), (52, 3), (52, 0), (66, 0), (66, 3), (75, 3), (75, 9)]   # pads on the LED board as before
pts = [P(u, v) for u, v in uv]
XF, VT = 30.0, 5.0                             # foot plate front x, thickness
pts += [(pts[-1][0], 0.0), (XF, 0.0), (XF, VT)]
area = 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))))
BREED, VB, X0 = 12.0, 80.0, -110.0
foot = (XF - X0) * VB * VT - 4 * (1 - math.pi / 4) * 8 ** 2 * VT
overlap = (XF - pts[12][0]) * VT * BREED        # profile part inside the foot plate (z 0..5)
print("profile area %.1f mm2, expected volume %.1f mm3" % (area, area * BREED + foot - overlap))
print("lowest front point A = (%.2f, %.2f), lip top front (%.2f, %.2f)" % (pts[0] + P(U0 + LIP_H, VL - LIP_T)))
cmds = [
    {"command": "parameters.add", "params": {"name": "breed", "expression": "%g mm" % BREED}},
    {"command": "parameters.add", "params": {"name": "voet_b", "expression": "%g mm" % VB}},
    {"command": "parameters.add", "params": {"name": "voet_t", "expression": "%g mm" % VT}},
    {"command": "sketch.create", "params": {"plane": "XZ", "name": "Profiel"}},
    {"command": "sketch.line", "params": {"points": [[round(x, 4), round(-z, 4)] for x, z in pts], "closed": True}},
    {"command": "sketch.finish", "params": {}},
    {"command": "solid.extrude", "params": {"sketch": "Profiel", "distance": "breed", "operation": "new",
                                            "body_name": "Standaard", "name": "Standaard"}},
    {"command": "solid.box", "params": {"length": XF - X0, "width": "voet_b", "height": "voet_t",
                                        "corner": [X0, "breed/2 - voet_b/2", 0], "operation": "join",
                                        "targets": ["Standaard"], "name": "Voet"}},
    {"command": "solid.fillet", "params": {"edges": [[X0, BREED / 2 - VB / 2, VT / 2], [X0, BREED / 2 + VB / 2, VT / 2],
                                                     [XF, BREED / 2 - VB / 2, VT / 2], [XF, BREED / 2 + VB / 2, VT / 2]],
                                           "radius": 8, "name": "Voethoeken"}},
]
json.dump({"commands": cmds}, open(os.path.join(D, "standaard_45_build.json"), "w"), indent=1)
json.dump({"uv": uv, "U0": U0, "VL": VL}, open(os.path.join(D, "standaard_45_profiel.json"), "w"))
