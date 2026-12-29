# Bambu Studio project for the labelled CV plate (../../gen_cvplaat_labels.py): 2 plates (left / right half),
# printed TOP DOWN (bosses up), black PLA Matte, legends inlaid 0.4 mm = the FIRST 2 layers white + black (AMS: ~3 swaps
# per plate). P2S 0.4 nozzle, 0.20 mm layers, no supports
#   sh run_bambu.sh
import glob, json, os, struct, sys
NOZ = sys.argv[1] if len(sys.argv) > 1 else "0.4"       # "0.2": 0.2 nozzle, 0.10 mm layers (inlay 0.4 = 4 layers), sharper letters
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
PRINTER, PROC = {"0.4": ("Bambu Lab P2S 0.4 nozzle", "0.20mm Standard @BBL P2S"),
                  "0.2": ("Bambu Lab P2S 0.2 nozzle", "0.10mm Standard @BBL P2S 0.2 nozzle")}[NOZ]
SUF = "" if NOZ == "0.4" else "_02"
machine = resolve("machine", PRINTER); machine.pop("inherits", None)
process = full("process", PROC, {"wall_loops": "3", "top_shell_layers": "5", "bottom_shell_layers": "4",
    "ironing_type": "no ironing", "top_surface_pattern": "monotonicline", "detect_thin_wall": "1",
    "brim_type": "no_brim", "enable_support": "0", "curr_bed_type": "Textured PEI Plate",
    "compatible_printers": [PRINTER]}, "Octopus CV-plaat PLA (bovenkant onder) %s nozzle" % NOZ)
if NOZ == "0.2":   # letters = first 4 layers of 0.1; walls / shells doubled so the 2 mm plate stays as solid as with 0.4
    process.update({"initial_layer_print_height": "0.1", "wall_loops": "6", "top_shell_layers": "10", "bottom_shell_layers": "8"})
json.dump(machine, open(os.path.join(D, "printer%s.json" % SUF), "w"), indent=1)
json.dump(process, open(os.path.join(D, "proces%s.json" % SUF), "w"), indent=1)
for n, fil, col in (("zwart", "Bambu PLA Matte @BBL P2S" + ("" if NOZ == "0.4" else " 0.2 nozzle"), "#1B1B1D"), ("wit", "Generic PLA @BBL P2S" + ("" if NOZ == "0.4" else " 0.2 nozzle"), "#F2F2F2")):
    json.dump(full("filament", fil, {"filament_colour": [col], "compatible_printers": [PRINTER]}, "PLA %s (cv-plaat)" % n),
              open(os.path.join(D, "pla_%s%s.json" % (n, SUF)), "w"), indent=1)
def bbox(path):
    d = open(path, "rb").read(); n = struct.unpack("<I", d[80:84])[0]; mn, mx = [1e9] * 3, [-1e9] * 3
    for i in range(n):
        v = struct.unpack("<12f", d[84 + 50 * i:84 + 50 * i + 48])[3:]
        for j in range(9):
            mn[j % 3] = min(mn[j % 3], v[j]); mx[j % 3] = max(mx[j % 3], v[j])
    return mn, mx
plates = []
for nm in ("links", "rechts"):
    mn, mx = bbox(os.path.join(D, "cvplaat_%s_plaat.stl" % nm))     # both parts get the plate's offset: they stay aligned
    off = [round(128 - (mn[0] + mx[0]) / 2, 4), round(128 - (mn[1] + mx[1]) / 2, 4), round(-mn[2], 4)]
    objs = [{"path": os.path.join(D, "cvplaat_%s_%s.stl" % (nm, part)), "count": 1, "filaments": [fil], "assemble_index": [1],
             "object_name": "CV-plaat %s %s" % (nm, part), "pos_x": [off[0]], "pos_y": [off[1]], "pos_z": [off[2]]}
            for part, fil in (("plaat", 1), ("tekst", 2))]
    plates.append({"plate_name": "CV-plaat %s (bovenkant onder, tekst wit ingelegd)" % nm, "need_arrange": False, "objects": objs})
json.dump({"plates": plates}, open(os.path.join(D, "assemble%s.json" % SUF), "w"), indent=1)
print("ok")
