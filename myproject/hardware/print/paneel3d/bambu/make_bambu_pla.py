# Bambu Studio project for the PLA variant of the printed panel (gen_paneel3d.py pla -> ../out_pla): pieces printed FACE
# UP, black PLA, legends raised 0.4 mm = the last 2 layers in white (AMS: one swap per piece; without AMS Bambu Studio
# pauses for a manual filament change at 1.5 mm). Flat back, no bosses. P2S 0.4 nozzle, 0.20 mm layers.
# Same approach as make_bambu.py (fully resolved presets, assemble list, Bambu Studio CLI: run_bambu_pla.sh).
import glob, json, os, struct
D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(D, "..", "out_pla"))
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
    "wall_loops": "3",
    "top_shell_layers": "5", "bottom_shell_layers": "4",   # 1.5 mm panel = 7.5 layers: practically solid
    "ironing_type": "no ironing",             # PLA chosen for a matte front: ironing would polish it glossy
    "top_surface_pattern": "monotonicline",
    "detect_thin_wall": "1",                  # thin legend strokes (2.2-2.6 mm text) still get printed
    "brim_type": "no_brim",                   # pieces butt against each other: no brim to trim off the seam edges
    "enable_support": "0",
    "curr_bed_type": "Textured PEI Plate",    # back side on the bed: PLA sticks well, comes off when cool
    "compatible_printers": [PRINTER]}, "Octopus paneel PLA 0.4 nozzle (voorkant boven)")
json.dump(machine, open(os.path.join(D, "printer_pla.json"), "w"), indent=1)
json.dump(process, open(os.path.join(D, "proces_pla.json"), "w"), indent=1)
# panel: Polymaker Panchroma Galaxy (glitter PLA, no Bambu profile) on the Bambu PLA Galaxy preset, the same kind of
# filament; flow capped at 15 mm3/s (Bambu's own Galaxy allows 21) to be safe with a third-party glitter PLA
for n, fil, col, extra in (("zwart", "Bambu PLA Galaxy @BBL P2S", "#161616", {"filament_max_volumetric_speed": ["15"]}),
                           ("wit", FIL, "#F2F2F2", {})):
    f = full("filament", fil, dict({"filament_colour": [col], "compatible_printers": [PRINTER]}, **extra),
             "%s %s (paneel)" % ("Panchroma Galaxy" if n == "zwart" else "Generic PLA", n))
    json.dump(f, open(os.path.join(D, "pla_%s.json" % n), "w"), indent=1)
def bbox_centre(path):
    d = open(path, "rb").read(); n = struct.unpack("<I", d[80:84])[0]
    mn, mx = [1e9] * 3, [-1e9] * 3
    for i in range(n):
        v = struct.unpack("<12f", d[84 + 50 * i:84 + 50 * i + 48])[3:]
        for j in range(9):
            mn[j % 3] = min(mn[j % 3], v[j]); mx[j % 3] = max(mx[j % 3], v[j])
    return [round((a + b) / 2, 4) for a, b in zip(mn, mx)]
PLACE = (128.0, 10.0 + 148.41 / 2)          # front edge 10 mm from the plate front: prime tower area stays free
plates = []
for k in "LMR":
    pc = bbox_centre(os.path.join(OUT, "Paneel_%s.stl" % k))
    objs = [{"path": os.path.join(OUT, "%s_%s.stl" % (part, k)), "count": 1, "filaments": [fil], "assemble_index": [1],
             "object_name": "%s_%s" % (part, k), "pos_x": [round(PLACE[0] - pc[0], 4)], "pos_y": [round(PLACE[1] - pc[1], 4)],
             "pos_z": [0]} for part, fil in (("Paneel", 1), ("Tekst", 2))]
    plates.append({"plate_name": "Paneel %s (voorkant boven)" % k, "need_arrange": False, "objects": objs})
json.dump({"plates": plates}, open(os.path.join(D, "assemble_pla.json"), "w"), indent=1)
print("ok")
