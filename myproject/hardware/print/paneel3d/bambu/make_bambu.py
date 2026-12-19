# Bambu Studio project for the 3 printed panel pieces: one plate per piece, panel black (filament 1), legends white
# (filament 2), PETG HF, P2S 0.4 nozzle. Writes fully resolved presets (the CLI does not follow "inherits") and an
# assemble list; Bambu Studio's own CLI then builds and slices the 3MF (see run_bambu.sh).
import glob, json, os
D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(D, "..", "out"))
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

import sys
NOZZLE = sys.argv[1] if len(sys.argv) > 1 else "0.4"
# 0.4: 0.20 mm layers (legends = 3 layers); 0.2: 0.12 mm layers, first layer 0.12 too (legends = exactly 5 layers)
SET = {"0.4": ("Bambu Lab P2S 0.4 nozzle", "0.20mm Standard @BBL P2S", "Generic PETG @BBL P2S", "0.2"),
       "0.2": ("Bambu Lab P2S 0.2 nozzle", "0.12mm Balanced Quality @BBL P2S 0.2 nozzle", "Generic PETG @BBL P2S 0.2 nozzle", "0.12")}
PRINTER, PROC, FIL, FIRST = SET[NOZZLE]
machine = resolve("machine", PRINTER)
machine.pop("inherits", None)
process = full("process", PROC, {
    "wall_loops": "3",                       # 4.3 mm bosses fully solid
    "elefant_foot_compensation": "0",        # the legends lie in the first layers: no shrinking of thin strokes
    "detect_thin_wall": "1",
    "initial_layer_print_height": FIRST,
    "initial_layer_speed": ["30", "30", "30"],
    "initial_layer_infill_speed": ["40", "40", "40"],
    "sparse_infill_density": "15%",
    "enable_support": "0",
    "curr_bed_type": "High Temp Plate",      # = Smooth PEI plate (PETG: thin layer of glue stick as release agent)
    "compatible_printers": [PRINTER]}, "Octopus paneel PETG %s nozzle" % NOZZLE)
if NOZZLE == "0.4":
    process["initial_layer_line_width"] = "0.42"   # sharper legends than the default 0.5
json.dump(machine, open(os.path.join(D, "printer.json"), "w"), indent=1)
json.dump(process, open(os.path.join(D, "proces.json"), "w"), indent=1)
for n, col in {"zwart": "#161616", "wit": "#F2F2F2"}.items():
    f = full("filament", FIL, {"filament_colour": [col], "compatible_printers": [PRINTER]},
             "Generic PETG %s (paneel, %s)" % (n, NOZZLE))
    json.dump(f, open(os.path.join(D, "petg_%s.json" % n), "w"), indent=1)

import struct
def bbox_centre(path):                       # Bambu centres each loaded mesh on its bbox; pos_* puts that centre back
    d = open(path, "rb").read(); n = struct.unpack("<I", d[80:84])[0]
    mn, mx = [1e9] * 3, [-1e9] * 3
    for i in range(n):
        v = struct.unpack("<12f", d[84 + 50 * i:84 + 50 * i + 48])[3:]
        for j in range(9):
            mn[j % 3] = min(mn[j % 3], v[j]); mx[j % 3] = max(mx[j % 3], v[j])
    return [round((a + b) / 2, 4) for a, b in zip(mn, mx)]

# assemble_index >= 1 merges the parts into one object (0 = no merge). Placed by hand, not arranged: panel centred in x,
# front edge 10 mm from the plate front, so the prime tower (default x 165-200, y 214-249) stays free.
PLACE = (128.0, 10.0 + 148.41 / 2)
# Bambu places a part at its mesh coordinates + pos (and adds the plate's own offset itself), so both parts of a piece get
# the same pos: the panel's bbox centre lands on PLACE and the legends stay exactly in their pockets.
plates = []
for k in "LMR":
    objs = []
    pc = bbox_centre(os.path.join(OUT, "Paneel_%s.stl" % k))
    for part, fil in (("Paneel", 1), ("Tekst", 2)):
        p = os.path.join(OUT, "%s_%s.stl" % (part, k))
        objs.append({"path": p, "count": 1, "filaments": [fil], "assemble_index": [1], "object_name": "%s_%s" % (part, k),
                     "pos_x": [round(PLACE[0] - pc[0], 4)], "pos_y": [round(PLACE[1] - pc[1], 4)], "pos_z": [0]})
    plates.append({"plate_name": "Paneel %s" % k, "need_arrange": False, "objects": objs})
json.dump({"plates": plates}, open(os.path.join(D, "assemble.json"), "w"), indent=1)
print("ok", len(machine), len(process))
