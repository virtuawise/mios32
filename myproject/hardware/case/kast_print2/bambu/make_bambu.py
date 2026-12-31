# Bambu Studio project for case v2 (gen_solidcraft.py print2 -> kast_print2.sc -> kast_print2_export.json):
# 5 plates, matte black PLA (Bambu PLA Matte), P2S 0.4 nozzle, 0.20 mm layers.
#   body halves: one piece each, standing on the end wall (240 mm high, 2026-12-24), no supports, 5 mm brim
#   bowtie keys: 4 (2 + 2 spare)
#   cheeks:      outer face UP (its top layer carries the tentacle sheen motif, 0.2 mm = 1 layer), no supports
# Fully resolved presets (the CLI does not follow "inherits"), same approach as print/paneel3d/bambu/make_bambu_pla.py.
import glob, json, os
import sys as _s; _s.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../print/profiles")); from polyterra import polyterra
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
base = {"wall_loops": "4", "top_shell_layers": "5", "bottom_shell_layers": "4",
        "sparse_infill_density": "15%", "sparse_infill_pattern": "gyroid",
        "ironing_type": "no ironing",                      # matte look: no ironing (it polishes the top glossy)
        "top_surface_pattern": "monotonicline",            # even lines: the cheeks' sheen motif depends on them
        "seam_position": "back",
        "brim_type": "no_brim", "curr_bed_type": "High Temp Plate", "compatible_printers": [PRINTER]}
# (2026-12-24) each body half in one piece, STANDING ON ITS END (end wall on the plate, 240 mm high): all long walls are
# vertical. No supports (with them, Bambu grows tall trees beside the part into the CV opening for the 35 mm rib bridges,
# which a P2S prints fine); 5 mm brim.
# (2026-12-29, user: it must not look 3D printed) the long visible faces are vertical walls: 0.16 layers, slow outer wall
# (60 mm/s, 2000 mm/s2) and inner-outer-inner walls for even, fine layer lines (~16.5 h per half instead of ~10.5)
proc_body = full("process", PROC, dict(base, enable_support="0", thick_bridges="1",
                                       brim_type="outer_only", brim_width="5", brim_object_gap="0.1",
                                       layer_height="0.16", outer_wall_speed=["60", "60", "60"],
                                       outer_wall_acceleration=["2000", "2000", "2000"], wall_sequence="inner-outer-inner wall",
                                       # (2026-12-30) left half printed: fine strings across the CV openings between the ribs
                                       # (travel over the open bays). Travel along the walls instead of across the gaps.
                                       reduce_crossing_wall="1"),
                 "Octopus kast v2 romp (PLA mat, staand op de eindwand)")
# (2026-12-30, user: the front cover strip showed lines printed flat) front covers STANDING like the body halves (seam end with
# its 0.8 chamfers up, cheek end on the bed, front face to the bed front): all visible faces are vertical walls with the same
# fine layer lines in the same direction as the body. Same process as the body (same look), wider brim for the slender
# 240 mm strip (profile ~39 x 16 mm).
proc_voorkap = dict(proc_body, brim_width="8", name="Octopus kast v2 voorkap (PLA mat, staand)")
proc_rest = full("process", PROC, dict(base, enable_support="0"), "Octopus kast v2 rest (PLA mat)")
fil = polyterra(full("filament", FIL, {"filament_colour": ["#1B1B1D"], "compatible_printers": [PRINTER]}, "PolyTerra PLA Charcoal Black (kast)"))
json.dump(machine, open(os.path.join(D, "printer.json"), "w"), indent=1)
json.dump(proc_body, open(os.path.join(D, "proces_romp.json"), "w"), indent=1)
json.dump(proc_rest, open(os.path.join(D, "proces_rest.json"), "w"), indent=1)
json.dump(proc_voorkap, open(os.path.join(D, "proces_voorkap.json"), "w"), indent=1)
json.dump(fil, open(os.path.join(D, "pla_mat_zwart.json"), "w"), indent=1)
# (2026-12-30) NOT a lower nozzle temperature for the right half: matte PLA changes sheen with temperature and the left half
# was printed at 220 C - both halves must look the same. Against the strings only reduce_crossing_wall (above).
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
for tag, plates in (("romp", [("Romp links (staand, eindwand op het bed)", [obj("romp_links.stl", "Romp links")]),
                              ("Romp rechts (staand, eindwand op het bed)", [obj("romp_rechts.stl", "Romp rechts")])]),
                    ("rest", [("Wang links (buitenkant boven)", [obj("wang_links.stl", "Wang links")]),
                              ("Wang rechts (buitenkant boven)", [obj("wang_rechts.stl", "Wang rechts")]),
                              ("Vlinderzwaluwen 4x", [obj("vlinder.stl", "Vlinderzwaluw", 4)]),
                              ("Inserttest (eerst printen)", [obj("../kast_print/insert_test.stl", "Inserttest M2 M3 M4")]),
                              ("Achterplaat links (buitenkant onder)", [obj("achterplaat_links.stl", "Achterplaat links")]),
                              ("Achterplaat rechts (buitenkant onder)", [obj("achterplaat_rechts.stl", "Achterplaat rechts")]),
                              ("CV-plaat links (bovenkant onder)", [obj("cv_plaat_links.stl", "CV-plaat links")]),
                              ("CV-plaat rechts (bovenkant onder)", [obj("cv_plaat_rechts.stl", "CV-plaat rechts")])]),
                    ("voorkap", [("Voorkap links (staand, naadkant boven)", [obj("voorkap_links.stl", "Voorkap links")]),
                                 ("Voorkap rechts (staand, naadkant boven)", [obj("voorkap_rechts.stl", "Voorkap rechts")])])):
    json.dump({"plates": [{"plate_name": n, "need_arrange": o[0]["count"] > 1, "objects": o} for n, o in plates]},
              open(os.path.join(D, "assemble_%s.json" % tag), "w"), indent=1)
print("ok")
