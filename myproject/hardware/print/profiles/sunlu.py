# Material profiles for SUNLU filament on the P2S (2026-12-30, user uses SUNLU PLA and PETG often).
# Bambu Studio ships SUNLU presets (filament/SUNLU/...) but NOT for the P2S (only X1/P1/A1). Same approach as Bambu's own
# pending PR #12663 ("add SUNLU ... profiles for the P2S"): the SUNLU material values (temperatures, flow, density, cooling,
# max volumetric speed, plate temperatures) from the X1C/P1P 0.4 preset are laid OVER the fully resolved Generic profile of
# the P2S, which keeps the P2S per-extruder-variant values. Machine-specific keys (start gcode, compatibility) stay P2S.
#   fil = sunlu("PETG", full("filament", "Generic PETG @BBL P2S", {...}, name))
#   kinds: "PLA+", "PLA+ 2.0", "PLA Matte", "PETG", "Silk PLA+", "Marble PLA", "Wood PLA"
# 0.2 nozzle: base "Generic PLA/PETG @BBL P2S 0.2 nozzle"; the material values come from the SUNLU 0.2 preset when there is one.
import glob, json, os
SYS = "/Applications/BambuStudio.app/Contents/Resources/profiles/BBL/filament"
_IDX = {}
for _f in glob.glob(os.path.join(SYS, "**", "*.json"), recursive=True):
    try:
        _IDX[json.load(open(_f))["name"]] = _f
    except Exception:
        pass
def _res(n):
    d = json.load(open(_IDX[n]))
    if d.get("inherits"):
        b = _res(d["inherits"]); b.update(d); d = b
    return d
# material keys only (no machine/gcode/compatibility keys)
KEYS = ["nozzle_temperature", "nozzle_temperature_initial_layer", "nozzle_temperature_range_low", "nozzle_temperature_range_high",
        "filament_flow_ratio", "filament_density", "filament_max_volumetric_speed", "filament_type", "filament_vendor",
        "fan_min_speed", "fan_max_speed", "fan_cooling_layer_time", "slow_down_layer_time", "slow_down_min_speed",
        "overhang_fan_speed", "overhang_fan_threshold", "close_fan_the_first_x_layers", "additional_cooling_fan_speed",
        "reduce_fan_stop_start_freq", "temperature_vitrification", "filament_shrink",
        "hot_plate_temp", "hot_plate_temp_initial_layer", "textured_plate_temp", "textured_plate_temp_initial_layer",
        "cool_plate_temp", "cool_plate_temp_initial_layer", "eng_plate_temp", "eng_plate_temp_initial_layer",
        "supertack_plate_temp", "supertack_plate_temp_initial_layer", "filament_retraction_length", "filament_z_hop"]
def sunlu(kind, base, nozzle="0.4"):
    src = "SUNLU %s @BBL X1C" % kind + ("" if nozzle == "0.4" else " %s nozzle" % nozzle)
    if src not in _IDX:
        src = "SUNLU %s @base" % kind
    s = _res(src); d = dict(base)
    for k in KEYS:
        if k not in s:
            continue
        v, b = s[k], d.get(k)
        if isinstance(v, list) and isinstance(b, list) and len(v) == 1 and len(b) > 1:
            v = v * len(b)
        if isinstance(v, list) and any(x == "nil" for x in v):     # "nil" = keep the printer value
            continue
        d[k] = v
    d["filament_vendor"] = ["SUNLU"]
    d["name"] = "SUNLU %s @Bambu Lab P2S %s nozzle" % (kind, nozzle)   # = the importable preset name (make_bambu_import.py)
    return d
