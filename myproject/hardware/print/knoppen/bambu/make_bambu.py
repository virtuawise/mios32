# Bambu Studio project for the knobs (../knoppen.sc): 16 + 2 spare encoder knobs and 1 datawheel on one plate, black PLA
# (default) or PETG (python3 make_bambu.py petg),
# P2S with the 0.2 mm stainless nozzle. Same approach as ../../paneel3d/bambu/make_bambu.py: fully resolved presets (the
# CLI does not follow "inherits") and an assemble list; Bambu Studio's own CLI builds and slices the 3MF (run_bambu.sh).
# Print upright as modelled (bore opening on the bed): no supports, grooves and bore vertical, finger dimple on top.
import glob, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../profiles")); from polyterra import polyterra
D = os.path.dirname(os.path.abspath(__file__))
KN = os.path.abspath(os.path.join(D, ".."))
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
        base = resolve(kind, d["inherits"])
        base.update(d)
        d = base
    return d

def full(kind, name, overrides, new_name):
    d = resolve(kind, name)
    d.update(overrides)
    d.pop("inherits", None)
    d["name"] = new_name
    d["from"] = "User"
    d["is_custom_defined"] = "0"
    return d

PRINTER = "Bambu Lab P2S 0.2 nozzle"
PROC = "0.10mm Standard @BBL P2S 0.2 nozzle"   # 0.10 mm layers: smooth taper, dimple and sucker rings
MAT = sys.argv[1] if len(sys.argv) > 1 else "pla"
FIL = {"pla": "Generic PLA @BBL P2S 0.2 nozzle", "petg": "Generic PETG @BBL P2S 0.2 nozzle"}[MAT]
N_KNOB = 18                                    # 16 encoders + 2 spare

machine = resolve("machine", PRINTER)
machine.pop("inherits", None)
process = full("process", PROC, {
    "wall_loops": "4",                         # ~0.9 mm wall: the grooves (0.45 deep) stay in solid wall
    "top_shell_layers": "8",
    "bottom_shell_layers": "6",
    "sparse_infill_density": "25%",
    "sparse_infill_pattern": "gyroid",
    "seam_position": "nearest",                # seam into the concave grooves, not on the outside (user, 2026-12-21):
                                               # nearest put 93 % of the knob layers in a groove, aligned only 81 %
    "seam_slope_type": "external",             # the rest: scarf seam on the outer wall (no blob, start/end overlap on a slope)
    "override_filament_scarf_seam_setting": "1",
    "elefant_foot_compensation": "0.1",        # keeps the bore entrance (on the bed) from closing in
    "enable_support": "0",
    "brim_type": "outer_only",                 # 12 mm x 17 mm tall knobs: a small brim so the nozzle cannot knock them over
    "brim_width": "2",
    "brim_object_gap": "0.1",
    "ironing_type": "no ironing",              # the datawheel top has the tentacle relief
    "curr_bed_type": "High Temp Plate",        # = smooth PEI (PLA: clean plate, no glue; PETG: thin layer of glue stick)
    "compatible_printers": [PRINTER]}, "Octopus knoppen %s 0.2 nozzle" % MAT.upper())
json.dump(machine, open(os.path.join(D, "printer.json"), "w"), indent=1)
json.dump(process, open(os.path.join(D, "proces.json"), "w"), indent=1)
fil = full("filament", FIL, {"filament_colour": ["#161616"], "compatible_printers": [PRINTER]},
           "Generic %s zwart (knoppen, 0.2)" % MAT.upper())
if MAT == "pla":                                    # (2026-12-30) black PLA = PolyTerra Charcoal Black
    fil = polyterra(fil)                            # name = "PolyTerra PLA @Bambu Lab P2S 0.2 nozzle"
json.dump(fil, open(os.path.join(D, "filament_zwart.json"), "w"), indent=1)

knob = os.path.join(KN, "encoder_knop.stl")
test = [{"path": knob, "count": 2, "filaments": [1], "object_name": "Testknop"}]   # plate 1: fit test on the shaft first
objs = [{"path": knob, "count": N_KNOB, "filaments": [1], "object_name": "Encoderknop"},
        {"path": os.path.join(KN, "datawheel_knop.stl"), "count": 1, "filaments": [1], "object_name": "Datawheel"}]
json.dump({"plates": [{"plate_name": "Test pasvorm (2 knoppen)", "need_arrange": True, "objects": test},
                      {"plate_name": "Knoppen (18 + datawheel)", "need_arrange": True, "objects": objs}]},
          open(os.path.join(D, "assemble.json"), "w"), indent=1)
print("ok", len(machine), len(process))
