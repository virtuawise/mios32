# (2026-12-30) Aluminium CV plate and MIDI/IO rear plate for the JLCCNC batch with the alu front panel, same style:
# one sheet each (the printed halves joined), 2.0 mm (= the printed plates: heights and fits stay), white legends in
# Avenir Next Medium, amber accents. Runs on kast_print2.sc. NOTE (2026-12-30): the joined halves keep their seam faces
# (and a 0.2 / 0.1 mm gap): the clean plates "CV alu (2)" / "Achter alu (2)" in alu_platen.sc were made by hand (MCP):
# full box - (box - halves) without the seam slivers, plus the uni/bipolar icons above the 8 switches
# (kast_print2/alu_platen/cv_iconen.json, merged into "CV alu tekst").
#   python3 gen_alu_platen.py -> alu_platen_build.json / _export.json
#   solidcraft-cli run alu_platen_build.json --in kast_print2.sc --save alu_platen.sc ; join the letter bodies (printed
#   merge json) ; solidcraft-cli run alu_platen_export.json --in alu_platen.sc
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
D = os.path.dirname(os.path.abspath(__file__))
CV = json.load(open(os.path.join(D, "cvplaat_layout_print2.json")))
RP = json.load(open(os.path.join(D, "achterplaat_layout_print2.json")))
src = open(os.path.join(D, "gen_achterplaat_labels.py")).read()
LABEL = eval(src[src.index("LABEL = {") + 8:src.index("}", src.index("LABEL = {")) + 1])
FONT, H, LS, RAISE, ACC_W = "Avenir Next Medium", 2.4, 0.18, 0.4, 0.4
cmds = []
def c(cmd, **p): cmds.append({"command": cmd, "params": p})
# ---- one sheet each ----
c("solid.combine", target="CV strip L", tools=["CV strip R"], operation="join", touching="one_body", name="CV alu een plaat")
c("body.rename", bodies=["CV strip L"], name="CV alu")
c("solid.combine", target="Rear plate L", tools=["Rear plate R"], operation="join", touching="one_body", name="Achter alu een plaat")
c("body.rename", bodies=["Rear plate L"], name="Achter alu")
# ---- CV plate: CV n / GATE n behind every jack (read from the player's seat), amber line per column between jacks and labels
ZT, YC, JY = CV["ztop"], CV["jack_y"] + 9.0, CV["jack_y"]
c("sketch.create", plane="XY", offset=str(ZT), name="CV alu tekst schets")
for k, x in enumerate(CV["gp_x"]):
    c("sketch.text", text=("CV %d" if k % 2 == 0 else "GATE %d") % (k // 2 + 1), at=[x, YC], align="center",
      vertical_align="middle", height=H, font=FONT, letter_spacing=LS)
c("sketch.finish")
c("solid.extrude", sketch="CV alu tekst schets", distance=RAISE, direction="positive", operation="new", body_name="CV alu tekst", name="CV alu tekst")
c("sketch.create", plane="XY", offset=str(ZT), name="CV alu accent schets")
for d in range(4):
    x0, x1, y = CV["gp_x"][4 * d] - 6.0, CV["gp_x"][4 * d + 3] + 6.0, JY + 5.8
    c("sketch.line", points=[[x0, y - ACC_W / 2], [x1, y - ACC_W / 2], [x1, y + ACC_W / 2], [x0, y + ACC_W / 2]], closed=True)
c("sketch.finish")
c("solid.extrude", sketch="CV alu accent schets", distance=RAISE, direction="positive", operation="new", body_name="CV alu accent", name="CV alu accent")
# ---- rear plate: the same legends as the printed one (gen_achterplaat_labels.py LABEL), one row above the connectors
ZC = RP["rwin"][3] - 3.0
c("sketch.create", plane="XZ", offset="0", name="Achter alu tekst schets")      # (u, v) = (x, -z), seen from behind: angle 180
for it in RP["items"]:
    if LABEL.get(it["name"]):
        c("sketch.text", text=LABEL[it["name"]], at=[it["x"], -ZC], align="center", vertical_align="middle", angle=180,
          height=H, font=FONT, letter_spacing=LS)
c("sketch.finish")
c("solid.extrude", sketch="Achter alu tekst schets", distance=RAISE, start_offset=RP["y_in"], direction="positive", operation="new",
  body_name="Achter alu tekst", name="Achter alu tekst")
for b, col in (("CV alu", "#1f2022"), ("Achter alu", "#1f2022"), ("CV alu tekst", "#ecebe6"), ("Achter alu tekst", "#ecebe6"), ("CV alu accent", "#e8a33a")):
    c("appearance.assign", bodies=[b], color=col)
json.dump({"commands": cmds}, open(os.path.join(D, "alu_platen_build.json"), "w"), indent=1)
OUT = os.path.join(D, "kast_print2", "alu_platen"); os.makedirs(OUT, exist_ok=True)
e = []
for b, fn in (("CV alu", "cvplaat_alu_2mm"), ("Achter alu", "achterplaat_alu_2mm")):
    e.append({"command": "file.export_step", "params": {"path": os.path.join(OUT, fn + ".step"), "bodies": [b]}})
    e.append({"command": "file.save_mesh", "params": {"path": os.path.join(OUT, fn + ".stl"), "format": "stl", "bodies": [b], "quality": "fine"}})
for b, fn in (("CV alu tekst", "cvplaat_alu_tekst"), ("CV alu accent", "cvplaat_alu_accent"), ("Achter alu tekst", "achterplaat_alu_tekst")):
    e.append({"command": "file.save_mesh", "params": {"path": os.path.join(OUT, fn + ".stl"), "format": "stl", "bodies": [b], "quality": "fine"}})
json.dump({"commands": e}, open(os.path.join(D, "alu_platen_export.json"), "w"), indent=1)
print("CV labels", len(CV["gp_x"]), "rear labels", sum(1 for it in RP["items"] if LABEL.get(it["name"])))
