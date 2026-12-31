# Writes importable Bambu Studio user presets (File > Import > Import Configs...) for the SUNLU materials on the P2S:
# each preset INHERITS the P2S Generic system preset and only stores the SUNLU material values (same as sunlu.py).
#   python3 make_bambu_import.py   -> bambu_import/*.json
# PolyTerra: import Polymaker's own bundle (~/dev/polymakerPresetBundle-71/PolyTerra-PLA.bbsflmt) directly.
import json, os
from sunlu import sunlu, _res, _IDX
from polyterra import polyterra, panchroma_matte
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bambu_import"); os.makedirs(D, exist_ok=True)
SKIP = {"name", "inherits", "from", "setting_id", "filament_settings_id", "instantiation", "compatible_printers", "description"}
for kind, mat in (("PLA+", "PLA"), ("PLA+ 2.0", "PLA"), ("PLA Matte", "PLA"), ("PETG", "PETG")):
    for noz in ("0.4", "0.2"):
        base_name = "Generic %s @BBL P2S" % mat + ("" if noz == "0.4" else " 0.2 nozzle")
        base = _res(base_name); full = sunlu(kind, base, noz)
        name = "SUNLU %s @Bambu Lab P2S %s nozzle" % (kind, noz)
        d = {"name": name, "inherits": base_name, "from": "User", "filament_settings_id": [name], "version": "2.0.0.0",
             "compatible_printers": ["Bambu Lab P2S %s nozzle" % noz]}
        d.update({k: v for k, v in full.items() if k not in SKIP and base.get(k) != v})
        src = "SUNLU %s @base" % kind
        if src in _IDX and _res(src).get("filament_id"):
            d["filament_id"] = _res(src)["filament_id"]
        fn = name.replace(" @", "_").replace(" ", "_").replace("+", "plus") + ".json"
        json.dump(d, open(os.path.join(D, fn), "w"), indent=4); print(fn, len(d) - 6, "waarden")

# Polymaker PolyTerra / Panchroma Matte, 0.4 AND 0.2 nozzle, same names as polyterra.py. (2026-12-30: Polymaker's own P2S
# presets from the .bbsflmt bundle did not import for the P2S, and a first version of these files with Polymaker's
# filament_id / start gcode did not import either -> same form as the SUNLU files that do: inherit the P2S Generic PLA,
# only material values, no filament_id, no gcode)
PSKIP = SKIP | {"filament_id", "filament_start_gcode", "filament_end_gcode", "filament_vendor", "idle_temperature",
                "pre_start_fan_time", "enable_pressure_advance", "pressure_advance", "volumetric_speed_coefficients",
                "filament_adhesiveness_category", "impact_strength_z"}
for fn_mat in (polyterra, panchroma_matte):
    for noz in ("0.4", "0.2"):
        base_name = "Generic PLA @BBL P2S" + ("" if noz == "0.4" else " 0.2 nozzle")
        base = _res(base_name); base["compatible_printers"] = ["Bambu Lab P2S %s nozzle" % noz]
        full = fn_mat(base); name = full["name"]
        d = {"name": name, "inherits": base_name, "from": "User", "filament_settings_id": [name], "version": "2.0.0.0",
             "compatible_printers": ["Bambu Lab P2S %s nozzle" % noz], "filament_vendor": ["Polymaker"]}
        d.update({k: v for k, v in full.items() if k not in PSKIP and base.get(k) != v})
        fn = name.replace(" @", "_").replace(" ", "_") + ".json"
        json.dump(d, open(os.path.join(D, fn), "w"), indent=4); print(fn, len(d) - 7, "waarden")
