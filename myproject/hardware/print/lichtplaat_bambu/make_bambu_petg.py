# Bambu Studio project for light frame v2 in black PETG (Bambu PETG HF), P2S 0.4 nozzle, 0.20 mm layers.
# 3 plates (links / midden / rechts), panel side down, no supports, Textured PEI plate (PETG releases by itself there;
# on the smooth PEI plate use glue stick as release agent). Same STLs as lichtplaat_v2.3mf (PLA).
#   python3 make_bambu_petg.py && sh run_bambu_petg.sh
import glob, json, os
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.abspath(os.path.join(D, ".."))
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
PRINTER, PROC, FIL = "Bambu Lab P2S 0.4 nozzle", "0.20mm Standard @BBL P2S", "Bambu PETG HF @BBL P2S 0.4 nozzle"
machine = resolve("machine", PRINTER); machine.pop("inherits", None)
proc = full("process", PROC, {"wall_loops": "3", "top_shell_layers": "4", "bottom_shell_layers": "3",
                              "sparse_infill_density": "20%", "sparse_infill_pattern": "gyroid",
                              "enable_support": "0", "seam_position": "back", "brim_type": "no_brim",
                              "curr_bed_type": "Textured PEI Plate", "compatible_printers": [PRINTER]},
            "Octopus lichtplaat PETG")
fil = full("filament", FIL, {"filament_colour": ["#1B1B1D"], "compatible_printers": [PRINTER]}, "Bambu PETG HF zwart (lichtplaat)")
json.dump(machine, open(os.path.join(D, "printer.json"), "w"), indent=1)
json.dump(proc, open(os.path.join(D, "proces_petg.json"), "w"), indent=1)
json.dump(fil, open(os.path.join(D, "petg_zwart.json"), "w"), indent=1)
a = json.load(open(os.path.join(D, "assemble.json")))       # positions of the PLA project
json.dump(a, open(os.path.join(D, "assemble_petg.json"), "w"), indent=1)
print("ok")
