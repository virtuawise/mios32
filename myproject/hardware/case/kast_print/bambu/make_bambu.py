# Bambu Studio project for the 3D-printed hybrid case (gen_solidcraft.py print -> kast_print.sc -> kast_print_export.json):
# 5 plates, matte black PLA (Bambu PLA Matte), P2S 0.4 nozzle, 0.20 mm layers.
#   body halves: each in 2 pieces (2026-12-24; in one piece floor-down the rear block top warped on tall trees, rear wall
#                down the gutter needed tall trees): front piece floor down (76 mm), rear piece on its rear wall (105 mm);
#                supports from the plate only, 5 mm brim
#   bowtie keys: 8 (2 centre seam + 4 front/rear split + 2 spare)
#   cheeks:      outer face UP (its top layer carries the tentacle sheen motif, 0.2 mm = 1 layer), no supports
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
# (2026-12-24) body halves stand on the REAR WALL (first print on the floor warped: the rear block's top on tall trees curled
# and the trees broke off). Standing, the only overhang left is the bar over the CV opening (45 mm bridges between the
# ribs, 11-46 mm up): supports from the plate only, never inside the case; 5 mm brim against warping.
proc_body = full("process", PROC, dict(base, enable_support="1", support_type="tree(auto)", support_style="tree_slim",
                                       support_threshold_angle="30", support_on_build_plate_only="1",
                                       support_top_z_distance="0.2", support_object_xy_distance="0.6",
                                       brim_type="outer_only", brim_width="5", brim_object_gap="0.1"),
                 "Octopus kast romp (PLA mat, voor- en achterdelen)")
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
for tag, plates in (("romp", [("Romp links voor", [obj("romp_links_voor.stl", "Romp links voor")]),
                              ("Romp links achter", [obj("romp_links_achter.stl", "Romp links achter")]),
                              ("Romp rechts voor", [obj("romp_rechts_voor.stl", "Romp rechts voor")]),
                              ("Romp rechts achter", [obj("romp_rechts_achter.stl", "Romp rechts achter")])]),
                    ("rest", [("Wang links (buitenkant boven)", [obj("wang_links.stl", "Wang links")]),
                              ("Wang rechts (buitenkant boven)", [obj("wang_rechts.stl", "Wang rechts")]),
                              ("Vlinderzwaluwen 8x", [obj("vlinder.stl", "Vlinderzwaluw", 8)]),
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
