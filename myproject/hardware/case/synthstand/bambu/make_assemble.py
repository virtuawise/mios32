# Bambu project for the synth stand, front part first (plate 1 = small fit-test pieces, then the cheeks and the rails),
# P2S with the 0.4 mm nozzle, 0.20 mm layers, black PLA. Fully resolved system presets (the CLI does not follow
# "inherits"), same approach as print/knoppen/bambu/make_bambu.py; run_bambu.sh slices with Bambu Studio's CLI.
# Cheeks lie flat on their outer face, rails stand upright as modelled: no supports.
import glob, json, os
import sys as _s; _s.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../print/profiles")); from polyterra import polyterra
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, "..", "print")
SYS = "/Applications/BambuStudio.app/Contents/Resources/profiles/BBL"
INDEX = {}
for kind in ("machine", "process", "filament"):
    for f in glob.glob(os.path.join(SYS, kind, "*.json")):
        try:
            INDEX[(kind, json.load(open(f))["name"])] = f
        except Exception:
            pass
def resolve(kind, name):
    d = json.load(open(INDEX[(kind, name)]))
    if d.get("inherits"):
        base = resolve(kind, d["inherits"]); base.update(d); d = base
    return d
def full(kind, name, overrides, new_name):
    d = resolve(kind, name); d.update(overrides); d.pop("inherits", None)
    d["name"] = new_name; d["from"] = "User"; d["is_custom_defined"] = "0"
    return d
PRINTER, PROC, FIL = "Bambu Lab P2S 0.4 nozzle", "0.20mm Standard @BBL P2S", "Generic PLA @BBL P2S"
machine = resolve("machine", PRINTER); machine.pop("inherits", None)
process = full("process", PROC, {
    "wall_loops": "3", "top_shell_layers": "5", "bottom_shell_layers": "4",
    "sparse_infill_density": "15%", "sparse_infill_pattern": "gyroid",
    "enable_support": "0",
    "brim_type": "outer_only", "brim_width": "5",       # long rails / large flat cheeks: keep the corners down
    "curr_bed_type": "High Temp Plate",
    "compatible_printers": [PRINTER]}, "Octopus standaard PLA 0.4 nozzle")
fil = polyterra(full("filament", FIL, {"filament_colour": ["#161616"], "compatible_printers": [PRINTER]}, "PolyTerra PLA Charcoal Black (standaard, 0.4)"))
json.dump(machine, open(os.path.join(D, "printer.json"), "w"), indent=1)
json.dump(process, open(os.path.join(D, "proces.json"), "w"), indent=1)
json.dump(fil, open(os.path.join(D, "filament_zwart.json"), "w"), indent=1)
def obj(f, name): return {"path": os.path.abspath(os.path.join(P, f)), "count": 1, "filaments": [1], "object_name": name}
# long parts (rails, rear pieces, CV beam: ~250 mm) are exported at 45 deg so they + their 5 mm brim stay clear of the
# bed edge; one long part per plate
plates = [("Test pasvorm (wanghoek + railstuk)", [obj("test_wang_hoek.stl", "Test wanghoek"), obj("test_rail_eind.stl", "Test railstuk")]),
          ("Wang links", [obj("wang_links_plat.stl", "Wang links")]),
          ("Wang rechts", [obj("wang_rechts_plat.stl", "Wang rechts")]),
          ("Rail links", [obj("rail_links_45.stl", "Rail links")]),
          ("Rail rechts", [obj("rail_rechts_45.stl", "Rail rechts")]),
          ("Achterstuk IO links (later)", [obj("achter_links_45.stl", "Achter links")]),
          ("Achterstuk IO rechts (later)", [obj("achter_rechts_45.stl", "Achter rechts")]),
          ("CV-balk links (later)", [obj("cv_balk_links_45.stl", "CV-balk links")]),
          ("CV-balk rechts (later)", [obj("cv_balk_rechts_45.stl", "CV-balk rechts")]),
          # cap strip over the panel's top edge (2026-12-23): both halves side by side in ONE STL (Bambu centres every
          # object, two objects would land on top of each other), top plate on the bed, legs up
          ("Kaplijst links + rechts", [obj("kaplijst_beide_45.stl", "Kaplijst (beide helften)")])]
PRE = ("_45.stl",)                       # pre-placed diagonally in the bed centre by SolidCraft: do not re-arrange
json.dump({"plates": [{"plate_name": n, "need_arrange": not o[0]["path"].endswith(PRE), "objects": o} for n, o in plates]},
          open(os.path.join(D, "assemble.json"), "w"), indent=1)
print("ok")
