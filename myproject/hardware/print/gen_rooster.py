# (2026-12-28) MX light grid strips: the low 2 mm grid that used to sit in the MX row slots of the light frame, now as LOOSE
# strips (one per key row, 13: 4 groups x 3 rows + the transport row). The light frame prints panel side down, so a grid inside
# it came last and printed in the air (strings, photo IMG_8130); a strip prints FLAT on the bed: no overhang at all.
# Same grid as v1 (make_front_frame.py): one cell per switch = housing above the plate 15.6 + 1.0 slack (17.6), 2.0 high (a
# pressed cap stays ~3 mm above the plate: ~1 mm left), rim + bars close everything at plate level that is not under a cap.
# Outline = the frame's row slot - 0.2 all round. Mounting: lay the strips on the switch plate around the switches, then the
# light frame over them (a drop of glue optional).
#   python3 gen_rooster.py -> rooster_build.json + rooster_export.json (+ lichtplaat_bambu/assemble_rooster.json)
#   solidcraft-cli run rooster_build.json --save rooster.sc && solidcraft-cli run rooster_export.json --in rooster.sc
import json, os
D = os.path.dirname(os.path.abspath(__file__))
MM = 62 / 19.05                                   # same panel geometry as gen_lichtplaat.py
OXg = [360 + g * 91.0 * MM for g in range(4)]
CX = [(OXg[d] + 31 + k * 62) / MM for d in range(4) for k in range(4)]
ROWS = [(203 + 29) / MM, (281 + 29) / MM, (359 + 29) / MM]
LXc = [(22 + k * 62 + 29) / MM for k in range(5)]
TR_Y = (359 + 29) / MM
ENC_Y = (160 + 17) / MM
YN = ENC_Y + 6.8                                  # the frame's encoder band ends here (+0.01) and runs 0.4 into row 1's slot
CAP, CUT_M, M_FRONT = 18.0, 1.0, 0.5              # the frame's MX slot = cap 18 + 2 x (1.0 + 0.5)
MX_CELL, LOW_H, FIT = 15.6 + 2 * 1.0, 2.0, 0.2
rows = [(CX[4 * d:4 * d + 4], y, "groep %d rij %d" % (d + 1, r + 1)) for d in range(4) for r, y in enumerate(ROWS)] + [(LXc, TR_Y, "transport")]
steps, exp, objs = [], [], []
def s(cmd, **p): steps.append({"command": cmd, "params": p})
def box(name, x0, y0, x1, y1, z0, z1, **kw):     # panel y DOWN -> SolidCraft Y = -panel y
    s("solid.box", corner=[round(x0, 3), round(-y1, 3), round(z0, 3)], length=round(x1 - x0, 3), width=round(y1 - y0, 3),
      height=round(z1 - z0, 3), name=name, **kw)
OUT = os.path.join(D, "rooster"); os.makedirs(OUT, exist_ok=True)
hw = CAP / 2 + CUT_M + M_FRONT - FIT
for k, (xs, y, nm) in enumerate(rows):
    body = "Rooster %d" % (k + 1)
    y0 = max(y - hw, YN + 0.01 + FIT) if xs is not LXc else y - hw   # row 1: stay 0.2 clear of the encoder band
    box(body + " strip", min(xs) - hw, y0, max(xs) + hw, y + hw, 0.0, LOW_H, operation="new", body_name=body)
    for j, x in enumerate(xs):
        box("%s cel %d" % (body, j + 1), x - MX_CELL / 2, y - MX_CELL / 2, x + MX_CELL / 2, y + MX_CELL / 2, -1.0, LOW_H + 1.0,
            operation="cut", targets=[body])
    path = os.path.join(OUT, "rooster_%02d.stl" % (k + 1))
    exp.append({"command": "file.save_mesh", "params": {"path": path, "format": "stl", "bodies": [body], "quality": "fine"}})
    objs.append({"path": path, "count": 1, "filaments": [1], "object_name": "Rooster %d (%s)" % (k + 1, nm)})
s("appearance.assign", bodies=["Rooster %d" % (k + 1) for k in range(len(rows))], color="#1d1f22")
json.dump({"commands": steps}, open(os.path.join(D, "rooster_build.json"), "w"), indent=0)
json.dump({"commands": exp}, open(os.path.join(D, "rooster_export.json"), "w"), indent=0)
json.dump({"plates": [{"plate_name": "MX-roosterstrips (13, plat)", "need_arrange": True, "objects": objs}]},
          open(os.path.join(D, "lichtplaat_bambu", "assemble_rooster.json"), "w"), indent=1)
print("%d strips, %.2f wide; 4 keys %.2f long, 5 keys %.2f long; rim %.2f, bars %.2f" % (
    len(rows), 2 * hw, 3 * 19.05 + 2 * hw, 4 * 19.05 + 2 * hw, hw - MX_CELL / 2, 19.05 - MX_CELL))
