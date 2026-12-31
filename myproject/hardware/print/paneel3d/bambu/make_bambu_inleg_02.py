# (2026-12-30) Test piece for the INLAID legends with the 0.2 nozzle (user: all three temporary plates - panel, CV plate,
# MIDI/IO rear plate - the same way: face down, white legends inlaid flush, maybe 0.2 nozzle for sharper small text).
# ../out_pla_inleg/proef_paneel.stl + proef_tekst.stl (gen_paneel3d.py pla_inleg), face down on the BIQU CryoGrip
# (Smooth PEI / High Temp Plate). P2S 0.2 nozzle, 0.10 mm layers: the 0.4 mm inlay = 4 white layers.
# Black: Polymaker PolyTerra PLA Charcoal Black; white: Polymaker Panchroma PLA Matte Muted White (both Polymaker presets,
# print/profiles/polyterra.py), both 220 C.   sh run_bambu_inleg_02.sh
import glob, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, "..", "..", "profiles")); from polyterra import polyterra, panchroma_matte
OUT = os.path.abspath(os.path.join(D, "..", "out_pla_inleg"))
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
PRINTER, PROC, FIL = "Bambu Lab P2S 0.2 nozzle", "0.10mm Standard @BBL P2S 0.2 nozzle", "Generic PLA @BBL P2S 0.2 nozzle"
machine = resolve("machine", PRINTER); machine.pop("inherits", None)
COMMON = {"wall_loops": "3", "ironing_type": "no ironing", "top_surface_pattern": "monotonicline",
          "bottom_surface_pattern": "monotonicline", "detect_thin_wall": "1", "brim_type": "no_brim", "enable_support": "0",
          "seam_position": "back", "curr_bed_type": "High Temp Plate", "compatible_printers": [PRINTER],
          # flush black -> white generously (no grey first letters), white -> black little (black covers): mm3
          "flush_volumes_matrix": ["0", "700", "150", "0"], "flush_multiplier": "1"}
# A: face down, legends inlaid in the first 6 layers: first layer slow and a bit wide (lesson 2026-12-27), little
#    elephant-foot compensation (0.15 default would eat the thin letter strokes), outer wall first (crisp letter edges)
process = full("process", PROC, dict(COMMON, top_shell_layers="6", bottom_shell_layers="6",
    initial_layer_speed=["20", "20", "20"], initial_layer_infill_speed=["20", "20", "20"], initial_layer_line_width="0.25",
    elefant_foot_compensation="0.05", wall_sequence="outer wall/inner wall"),
    "Octopus platen 0.2 nozzle A (voorkant onder, letters ingelegd)")
# B: face UP, legends raised 0.4 on top (user 2026-12-30: also a test with the print on top, best quality): 0.08 mm layers
#    (5 white layers, finer letter flanks), slow top surface and outer walls for an even matte top
process_b = full("process", "0.08mm High Quality @BBL P2S 0.2 nozzle", dict(COMMON, top_shell_layers="8", bottom_shell_layers="5",
    top_surface_speed=["40", "40", "40"], outer_wall_speed=["40", "40", "40"], wall_sequence="outer wall/inner wall"),
    "Octopus platen 0.2 nozzle B (voorkant boven, letters verhoogd)")
json.dump(process_b, open(os.path.join(D, "proces_boven_02.json"), "w"), indent=1)
json.dump(machine, open(os.path.join(D, "printer_inleg_02.json"), "w"), indent=1)
json.dump(process, open(os.path.join(D, "proces_inleg_02.json"), "w"), indent=1)
for n, fn, col, name in (("zwart", polyterra, "#1B1B1D", "PolyTerra PLA Charcoal Black (platen, 0.2)"),
                         ("wit", panchroma_matte, "#E9E6DF", "Panchroma PLA Matte Muted White (letters, 0.2)")):
    f = fn(full("filament", FIL, {"filament_colour": [col], "compatible_printers": [PRINTER]}, name))   # name = Polymaker preset name
    json.dump(f, open(os.path.join(D, "inleg_02_%s.json" % n), "w"), indent=1)
OUTB = os.path.abspath(os.path.join(D, "..", "out_pla"))
for tag, out, title, py in (("inleg_02", OUT, "Proef A 0.2 nozzle (voorkant onder, letters ingelegd)", 48.0),        # STL y 55..105
                            ("boven_02", OUTB, "Proef B 0.2 nozzle (voorkant boven, letters verhoogd)", 208.0)):   # STL y -105..-55
    objs = [{"path": os.path.join(out, f), "count": 1, "filaments": [k], "assemble_index": [1], "object_name": nm,
             "pos_x": [93.0], "pos_y": [py], "pos_z": [0]} for f, k, nm in (("proef_paneel.stl", 1, "Proef plaat"), ("proef_tekst.stl", 2, "Proef letters"))]
    json.dump({"plates": [{"plate_name": title, "need_arrange": False, "objects": objs}]}, open(os.path.join(D, "assemble_%s.json" % tag), "w"), indent=1)
print("ok")
