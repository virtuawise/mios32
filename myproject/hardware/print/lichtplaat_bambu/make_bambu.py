# Bambu Studio project for light frame v3 (../gen_lichtplaat.py -> ../lichtplaat_[123]_*.stl, panel side down):
# 3 plates, black PLA Matte (as the case), P2S 0.4 nozzle, 0.20 mm layers, no slicer supports: the tongue (3 mm free) stands on
# a modelled break-away wall (Tongsteun, in the same STL), the low MX grid bridges 21 mm as in v1/v2.   sh run_bambu.sh -> lichtplaat_v3.3mf
import glob, json, os, struct
import sys as _s; _s.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../profiles")); from polyterra import polyterra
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
PRINTER, PROC, FIL = "Bambu Lab P2S 0.4 nozzle", "0.20mm Standard @BBL P2S", "Generic PLA @BBL P2S"
machine = resolve("machine", PRINTER); machine.pop("inherits", None)
proc = full("process", PROC, {"wall_loops": "4", "top_shell_layers": "5", "bottom_shell_layers": "4",
                              "sparse_infill_density": "15%", "sparse_infill_pattern": "gyroid", "detect_thin_wall": "1",
                              "enable_support": "0",   # the tongue gets its own break-away wall (gen_lichtplaat.py: Tongsteun);
                              # Bambu's auto support also filled the low MX grid all over the plate
                              "seam_position": "back", "brim_type": "no_brim",
                              "curr_bed_type": "High Temp Plate", "compatible_printers": [PRINTER]}, "Octopus lichtplaat v3 PLA")
fil = polyterra(full("filament", FIL, {"filament_colour": ["#1B1B1D"], "compatible_printers": [PRINTER]}, "PolyTerra PLA Charcoal Black (lichtplaat)"))
json.dump(machine, open(os.path.join(D, "printer.json"), "w"), indent=1)
json.dump(proc, open(os.path.join(D, "proces_v3.json"), "w"), indent=1)
json.dump(fil, open(os.path.join(D, "pla_mat_zwart.json"), "w"), indent=1)
def bbox(path):
    d = open(path, "rb").read(); n = struct.unpack("<I", d[80:84])[0]; mn, mx = [1e9] * 3, [-1e9] * 3
    for i in range(n):
        v = struct.unpack("<12f", d[84 + 50 * i:84 + 50 * i + 48])[3:]
        for j in range(9):
            mn[j % 3] = min(mn[j % 3], v[j]); mx[j % 3] = max(mx[j % 3], v[j])
    return mn, mx
plates = []
for f, nm in (("lichtplaat_1_links.stl", "Lichtplaat links"), ("lichtplaat_2_midden.stl", "Lichtplaat midden"), ("lichtplaat_3_rechts.stl", "Lichtplaat rechts")):
    mn, mx = bbox(os.path.join(P, f))
    plates.append({"plate_name": nm + " v3 (paneelkant onder)", "need_arrange": False, "objects": [{
        "path": os.path.join(P, f), "count": 1, "filaments": [1], "object_name": nm,
        "pos_x": [round(128 - (mn[0] + mx[0]) / 2, 3)], "pos_y": [round(128 - (mn[1] + mx[1]) / 2, 3)], "pos_z": [round(-mn[2], 3)]}]})
json.dump({"plates": plates}, open(os.path.join(D, "assemble_v3.json"), "w"), indent=1)
print("ok")
