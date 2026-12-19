# LED bending jig for APEM 3FTH9 + 2x3x4 mm LED (footprint SW_MEC_3FTH9_LED: LED K (-5.08,-1.27), A (+5.08,+1.27) KiCad,
# switch pins (+-5.08, +-3.81)). Writes a SolidCraft command script:
#   python3 gen_ledbuigmal.py && solidcraft-cli run ledbuigmal_build.json --save ledbuigmal.sc --out ledbuigmal.stl
# Pre-bend BEFORE the LED goes into the switch (as midiphy does, MatriX build guide step 2.9/2.10).
# 1 Basis: the LED dome down in a 2.3 x 3.3 x 5.0 pocket (4 mm body + 1 mm leg: the first bend 1 mm from the body),
#   2 grooves on top lead the legs flat outwards (leg at +y to +x, leg at -y to -x), push-out hole underneath.
# 2 Vormer: pressed on top; its grooves hold the legs, its x faces at +-4.8 bend the legs up at 5.08.
#   (Until 2026-12-19 part 1 was a holder for the switch upside down: wrong assumption that the legs are bent under it.)
# 3 Testplaat: the PCB hole pattern, seen from the top (raised + = anode = round pad 6).
import json, os
D = os.path.dirname(os.path.abspath(__file__))
c = []


def box(n, L, W, H, ctr, op="new", tgt=None, body=None):
    p = {"length": L, "width": W, "height": H, "center": list(ctr), "operation": op, "name": n}
    if tgt:
        p["targets"] = [tgt]
    if body:
        p["body_name"] = body
    c.append({"command": "solid.box", "params": p})


def cyl(n, d, h, base, op="cut", tgt=None, body=None):
    p = {"diameter": d, "height": h, "base": list(base), "operation": op, "name": n}
    if tgt:
        p["targets"] = [tgt]
    if body:
        p["body_name"] = body
    c.append({"command": "solid.cylinder", "params": p})


# 1 Basis at the origin: top at z 8
box("Basis", 22, 22, 8, (0, 0, 4), body="Basis")
box("Ledkuil", 2.3, 3.3, 5.01, (0, 0, 8 - 2.5 + 0.005), "cut", "Basis")
cyl("Uitdrukgat", 1.6, 3.2, (0, 0, -0.1), "cut", "Basis")
box("Basis_groef_plus", 10.0, 0.7, 0.8, (5.0, 1.27, 8.0), "cut", "Basis")     # leg at y +1.27 -> +x
box("Basis_groef_min", 10.0, 0.7, 0.8, (-5.0, -1.27, 8.0), "cut", "Basis")    # leg at y -1.27 -> -x
# 2 Vormer at x 30: block 9.6 x 5 x 4 (bottom z 0 goes on the switch), handle on top
X = 30.0
box("Vormer", 9.6, 5.0, 4.0, (X, 0, 2.0), body="Vormer")
cyl("Handvat", 4.5, 14, (X, 0, 4.0), "join", "Vormer")
box("Groef_plus", 5.0, 0.7, 1.0, (X + 2.3, 1.27, 0), "cut", "Vormer")     # leg at y +1.27 goes to +x
box("Groef_min", 5.0, 0.7, 1.0, (X - 2.3, -1.27, 0), "cut", "Vormer")     # leg at y -1.27 goes to -x
# 3 Testplaat at x 58 (top view: KiCad y flipped -> A (+5.08,-1.27), K (-5.08,+1.27))
P = 58.0
box("Testplaat", 26, 18, 2, (P, 0, 1), body="Testplaat")
for i, (x, y) in enumerate([(5.08, 3.81), (-5.08, 3.81), (5.08, -3.81), (-5.08, -3.81)]):
    cyl("Pingat_%d" % i, 1.4, 2.2, (P + x, y, -0.1), "cut", "Testplaat")
cyl("Ledgat_A", 1.2, 2.2, (P + 5.08, -1.27, -0.1), "cut", "Testplaat")
cyl("Ledgat_K", 1.2, 2.2, (P - 5.08, 1.27, -0.1), "cut", "Testplaat")
box("Plus_h", 2.6, 0.7, 0.6, (P + 9.5, -1.27, 2.3), "join", "Testplaat")
box("Plus_v", 0.7, 2.6, 0.6, (P + 9.5, -1.27, 2.3), "join", "Testplaat")
box("Min_h", 2.6, 0.7, 0.6, (P - 9.5, 1.27, 2.3), "join", "Testplaat")
json.dump({"commands": c}, open(os.path.join(D, "ledbuigmal_build.json"), "w"), indent=1)
print(len(c), "commands")
