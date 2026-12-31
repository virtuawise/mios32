# Bambu Studio project for the labelled rear plate (../../gen_achterplaat_labels.py): 2 plates (left / right half),
# printed OUTSIDE UP, black PLA Matte (as the case), legends raised 0.4 mm = the last 2 layers in white (AMS: one swap
# per plate; without AMS Bambu Studio pauses for a manual change at 2.0 mm). P2S 0.4 nozzle, 0.20 mm layers, no supports
# (the right half's 3 x 1 mm lap lip hangs over 3 mm only).   sh run_bambu.sh
import glob, json, os, struct
import sys as _s; _s.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../print/profiles")); from polyterra import polyterra, panchroma_matte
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
PRINTER, PROC = "Bambu Lab P2S 0.4 nozzle", "0.20mm Standard @BBL P2S"
machine = resolve("machine", PRINTER); machine.pop("inherits", None)
process = full("process", PROC, {"wall_loops": "3", "top_shell_layers": "5", "bottom_shell_layers": "4",
    "ironing_type": "no ironing", "top_surface_pattern": "monotonicline", "detect_thin_wall": "1",
    "brim_type": "no_brim", "enable_support": "0", "curr_bed_type": "High Temp Plate",
    "compatible_printers": [PRINTER]}, "Octopus achterplaat PLA (buitenkant boven)")
json.dump(machine, open(os.path.join(D, "printer.json"), "w"), indent=1)
json.dump(process, open(os.path.join(D, "proces.json"), "w"), indent=1)
for n, fil, col in (("zwart", "Generic PLA @BBL P2S", "#1B1B1D"), ("wit", "Generic PLA @BBL P2S", "#E9E6DF")):
    # (2026-12-30) white legends = Polymaker Panchroma PLA Matte Muted White (user)
    json.dump((polyterra if n == "zwart" else panchroma_matte)(full("filament", fil, {"filament_colour": [col], "compatible_printers": [PRINTER]}, ("PolyTerra PLA Charcoal Black (achterplaat)" if n == "zwart" else "PLA %s (achterplaat)" % n))),
              open(os.path.join(D, "pla_%s.json" % n), "w"), indent=1)
def bbox(path):
    d = open(path, "rb").read(); n = struct.unpack("<I", d[80:84])[0]; mn, mx = [1e9] * 3, [-1e9] * 3
    for i in range(n):
        v = struct.unpack("<12f", d[84 + 50 * i:84 + 50 * i + 48])[3:]
        for j in range(9):
            mn[j % 3] = min(mn[j % 3], v[j]); mx[j % 3] = max(mx[j % 3], v[j])
    return mn, mx
plates = []
for nm in ("links", "rechts"):
    mn, mx = bbox(os.path.join(D, "achterplaat_%s_plaat.stl" % nm))     # both parts get the plate's offset: they stay aligned
    off = [round(128 - (mn[0] + mx[0]) / 2, 4), round(128 - (mn[1] + mx[1]) / 2, 4), round(-mn[2], 4)]
    objs = [{"path": os.path.join(D, "achterplaat_%s_%s.stl" % (nm, part)), "count": 1, "filaments": [fil], "assemble_index": [1],
             "object_name": "Achterplaat %s %s" % (nm, part), "pos_x": [off[0]], "pos_y": [off[1]], "pos_z": [off[2]]}
            for part, fil in (("plaat", 1), ("tekst", 2))]
    plates.append({"plate_name": "Achterplaat %s (buitenkant boven, tekst wit)" % nm, "need_arrange": False, "objects": objs})
json.dump({"plates": plates}, open(os.path.join(D, "assemble.json"), "w"), indent=1)
print("ok")
