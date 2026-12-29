# CV plate with labels, special version for the 3D-printed case: the two printed halves of kast_print.sc ("CV strip L/R")
# with white legends INLAID 0.4 mm in the top face (flush). The plate prints TOP DOWN (as before: the 4 M2 bosses on its
# underside point up, no supports), so the legends are the first 2 layers: white letters in black, read from the player's
# seat. One label behind every jack (CV n / GATE n, the jack order GP1 = CV1, GP2 = GATE1, ...).
#   python3 gen_solidcraft.py OUT print        (writes cvplaat_layout.json)
#   python3 gen_cvplaat_labels.py              -> cvplaat_labels_build.json / _export.json
#   solidcraft-cli run cvplaat_labels_build.json --in kast_print.sc --save cvplaat_labels.sc   (+ the merge json it prints)
#   (2026-12-28) python3 gen_cvplaat_labels.py v2  -> case v2: FLAT plate (no bosses, the jack board is screwed to the case),
#   printed TOP UP with the legends RAISED 0.4 mm = the last 2 layers white (as the labelled rear plate; nothing small has to
#   stick to the bed): cvplaat_labels_v2_*.json, out kast_print2/cvplaat_labels, run on kast_print2.sc
import json, os, sys
V2 = len(sys.argv) > 1 and sys.argv[1] == "v2"
SUF = "_v2" if V2 else ""
D = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(D, "cvplaat_layout_print2.json" if V2 else "cvplaat_layout.json")))
FONT, H, LS, INLAY = "Avenir Next Condensed Bold", 2.5, 0.10, 0.4      # as the labelled rear plate
YC = L["jack_y"] + 9.0             # label centre line behind the jacks (jack nut ~8 mm across -> ~3.8 mm gap)
ZT = L["ztop"]
SEAM = L["seam_x"]                 # left half ends at SEAM + 6 (lap), right half starts at SEAM
cmds = []
def c(cmd, **p): cmds.append({"command": cmd, "params": p})
for side, test in (("L", lambda x: x < SEAM), ("R", lambda x: x > SEAM + L["seam_w"])):
    sk = "CV tekst %s schets" % side
    c("sketch.create", plane="XY", offset=str(ZT), name=sk)     # XY: (u, v) = (x, y), read from the front (y up = to the rear)
    for k, x in enumerate(L["gp_x"]):
        if test(x):
            c("sketch.text", text=("CV %d" if k % 2 == 0 else "GATE %d") % (k // 2 + 1), at=[x, YC], align="center",
              vertical_align="middle", height=H, font=FONT, letter_spacing=LS)
    c("sketch.finish")
    if V2:   # raised on the top face, printed last
        c("solid.extrude", sketch=sk, distance=INLAY, direction="positive", operation="new", body_name="CV tekst " + side, name="CV tekst %s opdruk" % side)
    else:
        c("solid.extrude", sketch=sk, distance=INLAY, direction="negative", operation="cut", targets=["CV strip " + side], name="CV tekst %s uitsparing" % side)
        c("solid.extrude", sketch=sk, distance=INLAY, direction="negative", operation="new", body_name="CV tekst " + side, name="CV tekst %s inleg" % side)
    c("appearance.assign", bodies=["CV tekst " + side], color="#f4f4f4")
json.dump({"commands": cmds}, open(os.path.join(D, "cvplaat_labels%s_build.json" % SUF), "w"), indent=1)
OUT = os.path.join(D, "kast_print2" if V2 else "kast_print", "cvplaat_labels"); os.makedirs(OUT, exist_ok=True)
e = []
for side, nm in (("L", "links"), ("R", "rechts")):
    b = ["CV strip " + side, "CV tekst " + side]
    if not V2:   # v1: top down; v2: top up (as built)
        e.append({"command": "solid.move", "params": {"bodies": b, "origin": [0, 0, 0], "axis": [1, 0, 0], "angle": 180, "name": "Printstand " + side}})
    e.append({"command": "file.save_mesh", "params": {"path": os.path.join(OUT, "cvplaat_%s.3mf" % nm), "format": "3mf", "bodies": b, "quality": "fine"}})
    for part, body in (("plaat", b[0]), ("tekst", b[1])):
        e.append({"command": "file.save_mesh", "params": {"path": os.path.join(OUT, "cvplaat_%s_%s.stl" % (nm, part)), "format": "stl", "bodies": [body], "quality": "fine"}})
json.dump({"commands": e}, open(os.path.join(D, "cvplaat_labels%s_export.json" % SUF), "w"), indent=1)
print("labels L %d, R %d, centre line y %.2f (strip y %.2f-%.2f)" % (sum(x < SEAM for x in L["gp_x"]), sum(x > SEAM + 6 for x in L["gp_x"]), YC, L["strip"][1], L["strip"][3]))
