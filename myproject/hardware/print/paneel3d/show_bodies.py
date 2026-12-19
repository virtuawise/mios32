# Prints name, volume, shells and bbox of every body in a solidcraft-cli inspect JSON.
import json, sys
m = json.load(open(sys.argv[1]))
for b in m["bodies"]:
    print(b["name"], round(b["volume_mm3"], 1), b["kernel"]["shells"],
          [round(v, 1) for v in b["bbox"]["min"]], [round(v, 1) for v in b["bbox"]["max"]])
print(m["body_count"], round(m["total"]["volume_mm3"], 1))
