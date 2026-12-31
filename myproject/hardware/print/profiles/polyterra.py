# Material profile for Polymaker PolyTerra PLA (the black filament of the whole project, 2026-12-30 user: use from now on).
# polyterra_pla_p2s_0.4.json = Polymaker's own Bambu preset (bundle polymakerPresetBundle-71, "PolyTerra PLA @Bambu Lab P2S
# 0.4 nozzle"). It is not complete on its own, so it is laid OVER a fully resolved Generic PLA profile:
#   fil = polyterra(full("filament", "Generic PLA @BBL P2S", {...}, name))
# Single values are repeated to the length of the base list (the P2S base has one entry per extruder variant).
# Also used for the 0.2 nozzle (base "Generic PLA @BBL P2S 0.2 nozzle"): Polymaker has no 0.2 preset; the material values
# (temperature, flow, density, cooling) are the same.
# Same nozzle temperature for every part of a project (bambu-3d-printing skill): this file is the one source.
import json, os
_H = os.path.dirname(os.path.abspath(__file__))
_P = json.load(open(os.path.join(_H, "polyterra_pla_p2s_0.4.json")))
# (2026-12-30) Polymaker Panchroma PLA Matte (Muted White: the panel legends) - same values as PolyTerra, own preset/id
_PM = json.load(open(os.path.join(_H, "panchroma_matte_pla_p2s_0.4.json")))
_SKIP = {"name", "inherits", "from", "version", "compatible_printers", "compatible_printers_condition", "compatible_prints",
         "compatible_prints_condition", "default_filament_colour", "filament_notes", "filament_cost", "filament_settings_id"}
def _nozzle(base):
    cp = base.get("compatible_printers") or [""]
    return "0.2" if "0.2 nozzle" in cp[0] or "0.2 nozzle" in base.get("name", "") else "0.4"
# (2026-12-30) preset NAMES = Polymaker's own ("PolyTerra PLA @Bambu Lab P2S 0.4 nozzle") so the Bambu Studio app finds the
# preset when the project is opened (an unknown name falls back to "Bambu PLA Basic"); 0.2 nozzle: same pattern, the user
# imports bambu_import/*_0.2_nozzle.json (make_bambu_import.py)
def polyterra(base, _src=None, _kind="PolyTerra PLA"):
    d = dict(base)
    for k, v in (_src or _P).items():
        if k in _SKIP:
            continue
        b = d.get(k)
        if isinstance(v, list) and isinstance(b, list) and len(v) == 1 and len(b) > 1:
            v = v * len(b)
        d[k] = v
    d["filament_vendor"] = ["Polymaker"]
    d["name"] = "%s @Bambu Lab P2S %s nozzle" % (_kind, _nozzle(base))
    return d

def panchroma_matte(base):
    return polyterra(base, _PM, "Panchroma PLA Matte")
