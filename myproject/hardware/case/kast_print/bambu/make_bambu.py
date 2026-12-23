# Bambu Studio project for the 3D-printed hybrid case (gen_solidcraft.py print -> kast_print.sc -> kast_print_export.json):
# 5 plates, matte black PLA (Bambu PLA Matte), P2S 0.4 nozzle, 0.20 mm layers.
#   body halves: floor on the bed, tree supports inside (the rear block's top bridges over the CV opening; support only
#                where needed, on the inside: no marks on visible faces)
#   cheeks:      outer face UP (its top layer carries the tentacle sheen motif, 0.2 mm = 1 layer), no supports
#   bowtie keys: 4 (2 + 2 spare), flat
# Fully resolved presets (the CLI does not follow "inherits"), same approach as print/paneel3d/bambu/make_bambu_pla.py.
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
PRINTER, PROC, FIL = "Bambu Lab P2S 0.4 nozzle", "0.20mm Standard @BBL P2S", "Bambu PLA Matte @BBL P2S"
machine = resolve("machine", PRINTER); machine.pop("inherits", None)
base = {"wall_loops": "3", "top_shell_layers": "5", "bottom_shell_layers": "4",
        "sparse_infill_density": "15%", "sparse_infill_pattern": "gyroid",
        "ironing_type": "no ironing",                      # matte look: no ironing (it polishes the top glossy)
        "top_surface_pattern": "monotonicline",            # even lines: the cheeks' sheen motif depends on them
        "seam_position": "back",
        "brim_type": "no_brim", "curr_bed_type": "Textured PEI Plate", "compatible_printers": [PRINTER]}
proc_body = full("process", PROC, dict(base, enable_support="1", support_type="tree(auto)", support_style="tree_slim",
                                       support_threshold_angle="35", support_on_build_plate_only="0",
                                       support_top_z_distance="0.2", support_object_xy_distance="0.6"),
                 "Octopus kast romp (PLA mat, tree support)")
proc_rest = full("process", PROC, dict(base, enable_support="0"), "Octopus kast wangen (PLA mat)")
fil = full("filament", FIL, {"filament_colour": ["#1B1B1D"], "compatible_printers": [PRINTER]}, "Bambu PLA Matte zwart (kast)")
json.dump(machine, open(os.path.join(D, "printer.json"), "w"), indent=1)
json.dump(proc_body, open(os.path.join(D, "proces_romp.json"), "w"), indent=1)
json.dump(proc_rest, open(os.path.join(D, "proces_rest.json"), "w"), indent=1)
json.dump(fil, open(os.path.join(D, "pla_mat_zwart.json"), "w"), indent=1)
import struct
def bbox(path):
    d = open(path, "rb").read(); n = struct.unpack("<I", d[80:84])[0]; mn, mx = [1e9] * 3, [-1e9] * 3
    for i in range(n):
        v = struct.unpack("<12f", d[84 + 50 * i:84 + 50 * i + 48])[3:]
        for j in range(9):
            mn[j % 3] = min(mn[j % 3], v[j]); mx[j % 3] = max(mx[j % 3], v[j])
    return mn, mx
def obj(f, name, n=1):
    o = {"path": os.path.join(P, f), "count": n, "filaments": [1], "object_name": name}
    if n == 1:                                       # big parts: centred on the bed by hand (auto-arrange refuses 240 x 194)
        mn, mx = bbox(o["path"])                     # Bambu places a part at its mesh coordinates + pos
        o.update(pos_x=[round(128 - (mn[0] + mx[0]) / 2, 3)], pos_y=[round(128 - (mn[1] + mx[1]) / 2, 3)], pos_z=[round(-mn[2], 3)])
    return o
for tag, plates in (("romp", [("Romp links", [obj("romp_links.stl", "Romp links")]), ("Romp rechts", [obj("romp_rechts.stl", "Romp rechts")])]),
                    ("rest", [("Wang links (buitenkant boven)", [obj("wang_links.stl", "Wang links")]),
                              ("Wang rechts (buitenkant boven)", [obj("wang_rechts.stl", "Wang rechts")]),
                              ("Vlinderzwaluwen 4x", [obj("vlinder.stl", "Vlinderzwaluw", 4)]),
                              ("Inserttest (eerst printen)", [obj("insert_test.stl", "Inserttest M2 M3 M4")]),
                              ("Achterplaat links (buitenkant onder)", [obj("achterplaat_links.stl", "Achterplaat links")]),
                              ("Achterplaat rechts (buitenkant onder)", [obj("achterplaat_rechts.stl", "Achterplaat rechts")]),
                              ("CV-plaat links (bovenkant onder)", [obj("cv_plaat_links.stl", "CV-plaat links")]),
                              ("CV-plaat rechts (bovenkant onder)", [obj("cv_plaat_rechts.stl", "CV-plaat rechts")]),
                              ("OLED-steunraampjes 4x (onder het paneel, op de OLED-bezel)", [obj("../../print/oled_steun.stl", "OLED-steunraampje", 4)]),
                              ("Voorkap links (voorkant onder)", [obj("voorkap_links.stl", "Voorkap links")]),
                              ("Voorkap rechts (voorkant onder)", [obj("voorkap_rechts.stl", "Voorkap rechts")])])):
    json.dump({"plates": [{"plate_name": n, "need_arrange": o[0]["count"] > 1, "objects": o} for n, o in plates]},
              open(os.path.join(D, "assemble_%s.json" % tag), "w"), indent=1)
print("ok")
