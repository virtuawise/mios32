# Render-only scene: the printed panel + datawheel knob (~midiphy DK30-105: 30 mm, D-shaft) + 16 gold encoder knobs
# (Keycapsss 12.5 x 15). SolidCraft builds it on top of paneel3d.sc:
#   python3 gen_render_knoppen.py && solidcraft-cli run render_knoppen.json --in paneel3d.sc --save render_knoppen.sc
import json, os
D = os.path.dirname(os.path.abspath(__file__))
MM = 62 / 19.05
GL = 360
OXg = [GL + g * 91.0 * MM for g in range(4)]
CX = [(OXg[d] + 31 + k * 62) / MM for d in range(4) for k in range(4)]
ENC_Y = (160 + 17) / MM
DW = ((130 + 48) / MM, (28 + 48) / MM)
T, LIFT = 1.5, 1.0                         # panel top, knob skirt 1 mm above the panel
cmds = [{"command": "solid.cylinder", "params": {"diameter": 30, "height": 14, "base": [round(DW[0], 3), round(-DW[1], 3), T + LIFT],
                                                 "operation": "new", "body_name": "Datawheel", "name": "Datawheel"}},
        {"command": "solid.fillet", "params": {"edges": [[round(DW[0] + 15, 3), round(-DW[1], 3), T + LIFT + 14]], "radius": 1.5,
                                               "name": "Datawheel_rand"}},
        {"command": "solid.cylinder", "params": {"diameter": 8, "height": 3, "base": [round(DW[0] + 9, 3), round(-DW[1], 3), T + LIFT + 12.8],
                                                 "operation": "cut", "targets": ["Datawheel"], "name": "Vingerkuiltje"}}]
for i, x in enumerate(CX):
    cmds.append({"command": "solid.cylinder", "params": {"diameter": 12.5, "height": 15, "base": [round(x, 3), round(-ENC_Y, 3), T + LIFT],
                                                         "operation": "new", "body_name": "Knop_%d" % (i + 1), "name": "Knop_%d" % (i + 1)}})
cmds.append({"command": "appearance.assign", "params": {"bodies": ["Datawheel"], "color": "#2b2b2d"}})
cmds.append({"command": "appearance.assign", "params": {"bodies": ["Knop_%d" % (i + 1) for i in range(16)], "color": "#c8a04a",
                                                        "pbr": {"metallic": 1, "roughness": 0.35, "dielectric_ior": 1.5}}})
json.dump({"commands": cmds}, open(os.path.join(D, "render_knoppen.json"), "w"), indent=1)
print("datawheel at", [round(v, 2) for v in DW], "edge to DATA label top:", round((DW[1] + 17.0 - 1.5) - DW[1] - 15, 2), "mm")
