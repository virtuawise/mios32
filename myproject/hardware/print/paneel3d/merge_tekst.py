# Joins the loose letter bodies of each piece into one body Tekst_L / Tekst_M / Tekst_R (SolidCraft combine).
#   solidcraft-cli inspect paneel3d.sc --json-out m.json --quiet && python3 merge_tekst.py m.json
#   solidcraft-cli run paneel3d_merge.json --in paneel3d.sc --save paneel3d.sc
import json, os, sys
bs = json.load(open(sys.argv[1]))["bodies"]
cmds = []
for n in "LMR":
    tools = [b["name"] for b in bs if b["name"].startswith("Tekst_%s (" % n)]
    cmds.append({"command": "solid.combine", "params": {"target": "Tekst_" + n, "tools": tools, "operation": "join",
                                                        "touching": "one_body", "name": "Tekst_%s_samen" % n}})
json.dump({"commands": cmds}, open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "paneel3d_merge.json"), "w"), indent=1)
print([(c["params"]["target"], len(c["params"]["tools"])) for c in cmds])
