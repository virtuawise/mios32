# Rear plate (MIDI / IO) with labels: the two printed halves of kast_print.sc ("Rear plate L/R") plus raised legends
# 0.4 mm on the OUTSIDE face (= the last 2 layers, white, like the PLA front panel: print/paneel3d). Printed outside UP.
# The legends sit in one row above the connectors, inside the rear window (they stay clear of the rear wall's lip).
#   python3 gen_solidcraft.py OUT print        (writes achterplaat_layout.json)
#   python3 gen_achterplaat_labels.py          -> achterplaat_labels_build.json / _export.json
#   solidcraft-cli run achterplaat_labels_build.json --in kast_print.sc --save achterplaat_labels.sc
#   solidcraft-cli run achterplaat_labels_export.json --in achterplaat_labels.sc
import json, os
D = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(D, "achterplaat_layout.json")))
FONT, H, LS, RAISE = "Avenir Next Condensed Bold", 2.5, 0.10, 0.4      # same font / letter spacing as the panel
ZC = L["rwin"][3] - 3.0            # label centre line: letters 2.5 high -> 1.5 mm to the window top and to the DIN holes
# no POWER label: the rocker's snap-in bezel covers the plate around its hole (and it carries I / O itself)
LABEL = {"Power": None, "DC 12V": "12V DC", "USB": "USB PC", "SD": "SD CARD",
         "IIC1": "IIC OUT 1", "IIC2": "IIC OUT 2", "IIC3": "IIC OUT 3", "IIC4": "IIC OUT 4",
         "IN1": "MIDI IN 1", "OUT1": "MIDI OUT 1", "IN2": "MIDI IN 2", "OUT2": "MIDI OUT 2",
         "IN3": "MIDI IN 3", "OUT3": "MIDI OUT 3", "IN4 PWR": "IN 4 / BLM", "OUT4 BLM": "OUT 4 / BLM",
         "Reset": "RESET", "Footswitch": "FOOTSWITCH",
         "USBH1": "USB 1", "USBH2": "USB 2", "USBH3": "USB 3", "USBH4": "USB 4"}
SEAM = L["seam_x"]                 # the left half ends at SEAM + 3 (lap), the right half starts at SEAM
cmds = []
NLET = {"L": 76, "R": 59}                # bodies the text extrude makes per half (one per letter piece)
def c(cmd, **p): cmds.append({"command": cmd, "params": p})
for side, test in (("L", lambda x: x < SEAM), ("R", lambda x: x > SEAM + L["seam_w"])):
    sk = "Achterplaat tekst %s schets" % side
    # XZ plane: sketch (u, v) = world (x, -z), normal +Y (out of the back). Seen from behind the text would be turned
    # 180 deg, so every text gets angle 180.
    c("sketch.create", plane="XZ", offset="0", name=sk)
    for it in L["items"]:
        if test(it["x"]) and LABEL[it["name"]]:
            c("sketch.text", text=LABEL[it["name"]], at=[it["x"], -ZC], align="center", vertical_align="middle",
              angle=180, height=H, font=FONT, letter_spacing=LS)
    c("sketch.finish")
    c("solid.extrude", sketch=sk, distance=RAISE, start_offset=L["y_in"], direction="positive", operation="new",
      body_name="Achterplaat tekst " + side, name="Achterplaat tekst " + side)
    # (2026-12-29) the extrude makes one body per letter: join them into "Achterplaat tekst L/R" so the export takes them all
    # (letter bodies counted from a run: L 76, R 59; a wrong count fails the run on an unknown body name)
    c("solid.combine", target="Achterplaat tekst " + side, tools=["Achterplaat tekst %s (%d)" % (side, k) for k in range(2, NLET[side] + 1)],
      operation="join", touching="one_body", name="Achterplaat tekst %s samen" % side)
    c("appearance.assign", bodies=["Achterplaat tekst " + side], color="#f4f4f4")
# (2026-12-27) the tentacle of the rear wall continues over the plate in the window (achter_motief.py "plate_loops", case X, Z):
# recessed 0.2 mm = exactly the top layer (plate printed outside up, top 2.0): a sheen line as on the front panel; clear of the
# holes and the label row
_am = os.path.join(D, "achter_motief.json")
if os.path.exists(_am) and json.load(open(_am)).get("plate_loops"):
    c("sketch.create", plane="XZ", offset="0", name="Achterplaat motief schets")
    for lp in json.load(open(_am))["plate_loops"]:
        c("sketch.line", points=[[round(x, 3), round(-z, 3)] for x, z in lp], closed=True)
    c("sketch.finish")
    c("solid.extrude", sketch="Achterplaat motief schets", distance=1.2, start_offset=round(L["y_in"] - 0.2, 3), operation="cut",
      targets=["Rear plate L", "Rear plate R"], name="Achterplaat motief 0.2")
json.dump({"commands": cmds}, open(os.path.join(D, "achterplaat_labels_build.json"), "w"), indent=1)
# export: outside face up (+Y -> +Z: 90 deg about X), one 3MF per half (plate + legends) and the separate STLs
OUT = os.path.join(D, "kast_print", "achterplaat_labels"); os.makedirs(OUT, exist_ok=True)
e = []
for side, nm in (("L", "links"), ("R", "rechts")):
    b = ["Rear plate " + side, "Achterplaat tekst " + side]
    e.append({"command": "solid.move", "params": {"bodies": b, "origin": [0, 0, 0], "axis": [1, 0, 0], "angle": 90, "name": "Printstand " + side}})
    e.append({"command": "file.save_mesh", "params": {"path": os.path.join(OUT, "achterplaat_%s.3mf" % nm), "format": "3mf", "bodies": b, "quality": "fine"}})
    for part, body in (("plaat", b[0]), ("tekst", b[1])):
        e.append({"command": "file.save_mesh", "params": {"path": os.path.join(OUT, "achterplaat_%s_%s.stl" % (nm, part)), "format": "stl", "bodies": [body], "quality": "fine"}})
json.dump({"commands": e}, open(os.path.join(D, "achterplaat_labels_export.json"), "w"), indent=1)
print("labels L %d, R %d; centre line z %.1f (window %.1f-%.1f)" % (
    sum(it["x"] < SEAM for it in L["items"]), sum(it["x"] > SEAM + 3 for it in L["items"]), ZC, L["rwin"][1], L["rwin"][3]))
