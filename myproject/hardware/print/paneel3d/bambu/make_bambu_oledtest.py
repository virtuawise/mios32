# Bambu Studio project for the OLED window test piece (../gen_paneel3d.py oledtest -> ../out_oledtest/oled_testpaneel.stl):
# one plate, PolyTerra PLA Charcoal Black, P2S 0.4 nozzle, 0.16 mm layers, flat (back on the bed), no supports.
#   sh run_bambu_oledtest.sh -> oled_testpaneel.3mf
import glob, json, os
import sys as _s; _s.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../profiles")); from polyterra import polyterra
D = os.path.dirname(os.path.abspath(__file__))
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
PRINTER, PROC, FIL = "Bambu Lab P2S 0.4 nozzle", "0.16mm Standard @BBL P2S", "Generic PLA @BBL P2S"
machine = resolve("machine", PRINTER); machine.pop("inherits", None)
proc = full("process", PROC, {"wall_loops": "3", "enable_support": "0", "seam_position": "back", "brim_type": "no_brim",
                              "curr_bed_type": "High Temp Plate", "compatible_printers": [PRINTER]}, "Octopus OLED testpaneel PLA")
fil = polyterra(full("filament", FIL, {"filament_colour": ["#1B1B1D"], "compatible_printers": [PRINTER]}, "PolyTerra PLA Charcoal Black"))
json.dump(machine, open(os.path.join(D, "printer_oledtest.json"), "w"), indent=1)
json.dump(proc, open(os.path.join(D, "proces_oledtest.json"), "w"), indent=1)
json.dump(fil, open(os.path.join(D, "pla_zwart_oledtest.json"), "w"), indent=1)
stl = os.path.abspath(os.path.join(D, "..", "out_oledtest", "oled_testpaneel.stl"))
json.dump({"plates": [{"plate_name": "OLED-testpaneel", "need_arrange": True, "objects": [
    {"path": stl, "count": 1, "filaments": [1], "object_name": "OLED testpaneel kolom 1"}]}]},
    open(os.path.join(D, "assemble_oledtest.json"), "w"), indent=1)
