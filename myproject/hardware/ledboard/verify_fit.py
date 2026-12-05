# Checks the LED boards against the FIRST-batch key PCBs (git versions with the LEDs on F.Cu): every LED centred under a
# key-PCB LED cut-out, every through-hole pin / peg / post of the key PCB inside a clearance hole of the LED board (pad radius
# + 0.3 mm for the solder fillet), stack holes concentric, LED pinout per datasheet REV02 and the chain unbroken.
import sys, json, pcbnew, subprocess, os
D = os.path.dirname(os.path.abspath(__file__))
def mm(v): return pcbnew.ToMM(v)
err = 0
for led, main, X0, Y0, n in (("ledcol", "column/column.kicad_pcb", 0.0, 59.5, 12), ("ledleft", "left/left.kicad_pcb", 1.0, 98.5, 5)):
    src = subprocess.run(["git", "show", "c021f9b7:myproject/hardware/" + main], capture_output=True, text=True, cwd=D).stdout
    tmp = "/tmp/_first_%s.kicad_pcb" % led; open(tmp, "w").write(src)
    m = pcbnew.LoadBoard(tmp); l = pcbnew.LoadBoard(os.path.join(D, led + ".kicad_pcb"))
    W = mm(l.GetBoardEdgesBoundingBox().GetWidth()); H = mm(l.GetBoardEdgesBoundingBox().GetHeight())
    tol = lambda x, y: (x - 100 - X0, y - 100 - Y0)
    holes = [(mm(p.GetPosition().x) - 100, mm(p.GetPosition().y) - 100, p) for f in l.GetFootprints() for p in f.Pads()
             if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH]
    checked = 0
    for f in m.GetFootprints():
        ref = f.GetReference()
        for p in f.Pads():
            x, y = tol(mm(p.GetPosition().x), mm(p.GetPosition().y))
            if not (-1 < x < W + 1 and -1 < y < H + 1):
                continue
            if ref.startswith("D"):
                q = [g for g in l.GetFootprints() if g.GetReference() == ref][0]
                qx, qy = mm(q.GetPosition().x) - 100, mm(q.GetPosition().y) - 100
                mx, my = tol(mm(f.GetPosition().x), mm(f.GetPosition().y))
                if abs(qx - mx) > 0.01 or abs(qy - my) > 0.01:
                    print(led, "LED OFF-CENTRE", ref, (mx, my), (qx, qy)); err += 1
                continue
            if p.GetAttribute() not in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                continue
            checked += 1
            r = max(mm(p.GetSize().x), mm(p.GetSize().y)) / 2 + (0.3 if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else 0.1)
            if ref.startswith("H"):
                r = mm(p.GetDrillSize().x) / 2 - 0.05       # stack hole: must be concentric, same size
            ok = False
            for hx, hy, h in holes:
                if h.GetParentFootprint().GetReference().startswith("H") != ref.startswith("H"):
                    continue
                # point-in-hole test on a ring of radius r around the pin
                import math
                if all(h.HitTest(pcbnew.VECTOR2I_MM(100 + x + r * math.cos(a / 8 * math.pi), 100 + y + r * math.sin(a / 8 * math.pi)))
                       for a in range(16)):
                    ok = True; break
            if not ok:
                print(led, "NO CLEARANCE for", ref, p.GetNumber(), "at", round(x, 2), round(y, 2), "r", round(r, 2)); err += 1
    got = {"%s.%s" % (f.GetReference(), p.GetNumber()): p.GetNetname() for f in l.GetFootprints() for p in f.Pads()}
    cur = "LED_IN"
    for i in range(1, n + 1):
        if got["D%d.1" % i] != "VLED" or got["D%d.3" % i] != "GND" or got["D%d.4" % i] != cur: print(led, "LED", i, "wrong"); err += 1
        cur = got["D%d.2" % i]
    if cur != "LED_OUT": err += 1; print(led, "chain end", cur)
    for j, dn in (("J1", "LED_IN"), ("J2", "LED_OUT")):
        if (got[j + ".1"], got[j + ".2"], got[j + ".3"]) != ("VLED", dn, "GND"): print(led, j, "pinout"); err += 1
    sides = {f.GetReference(): f.GetLayerName() for f in l.GetFootprints() if f.GetReference()[0] in "DCJ"}
    if any(s != "B.Cu" for s in sides.values()): print(led, "part not on bottom", sides); err += 1
    print(led, "key-PCB holes/pins checked", checked, "LEDs", n)
print("OK" if not err else "%d ERRORS" % err)
