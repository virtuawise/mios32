# Tentacle sheen motif for the outer face of the printed hybrid case's cheeks (2026-12-23): the same engraved arm as on
# the front panel (print/paneel3d/tentakel_gravure.py: outline, engraving lines, oval suckers), rising from the bottom at
# the rear, bending forward under the top edge along the 22 deg slope and curling up at the front. Recessed 0.2 mm into
# the outer face = exactly 1 printed layer (cheek printed outer face up, top 15.0, mid-layer samples 14.7 / 14.9), so its
# top lines cross the face's lines at 90 deg. Both cheeks use the same (Y, Z) contours: mirror images, curl at the front.
# Also written as an SVG (wang_motief.svg, 1:1 mm) for laser engraving a wooden cheek later.
#   python3 wang_motief.py [out.json]
import json, math, os, sys
import numpy as np
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__))
P3 = os.path.join(HERE, "..", "print", "paneel3d")
sys.path.insert(0, P3)
import octo_motief as om
import tentakels_motief as tm
import tentakel_gravure as tg

# cheek profile (Y, Z) of the wood/print case (gen_solidcraft.py prof, ROUND 3 at the top corners)
PROF = [(-14.85, 0.0), (-14.85, 33.31), (-11.57, 36.59), (132.77, 94.91), (171.26, 94.91), (179.26, 86.91), (179.26, 0.0)]
ZTOP = 97.0
def cv(y, z): return (y, ZTOP - z)                       # canvas: u = Y (to the rear), v = down
MARGIN = 4.0                                             # keep the motif this far inside the outline (edge rounding 3 mm)
# the arm: from below the bottom edge at the rear, up, bend forward to the slope direction, curl at the front
ARM = tm.T(152.0, ZTOP + 3.0, -90.0, 236.0, 22.0, sb=60.0, lb=28.0, bend=-114.0, lc=62.0, turns=1.35, curl=-1, amp=5.0, lam=110.0)
W_TIP = 4.0

def generate():
    tm.X0, tm.Y0, tm.X1, tm.Y1 = -16.0, -1.0, 181.0, ZTOP + 1.0
    H, W = int(round((tm.Y1 - tm.Y0) / tm.RES)), int(round((tm.X1 - tm.X0) / tm.RES))
    ink = np.zeros((H, W), bool)
    p, h = tm.spine(ARM)
    t = np.linspace(0, 1, len(p))
    w = W_TIP + (ARM["w0"] - W_TIP) * (1 - t) ** 0.65
    tg.draw(ink, p, h, w, ARM["curl"])
    face = np.zeros_like(ink); tm.fill_poly(face, [cv(y, z) for y, z in PROF])
    face = ndimage.binary_erosion(face, iterations=int(MARGIN / tm.RES))
    ink &= face
    loops = []
    for lp in om.trace(ink):
        a = om.dp(om.smooth(lp), 0.7)
        if len(a) < 4 or abs(om.area(a)) * tm.RES * tm.RES < 0.5: continue
        loops.append([[round(tm.X0 + float(u) * tm.RES, 3), round(ZTOP - (tm.Y0 + float(v) * tm.RES), 3)] for u, v in a])   # (Y, Z)
    return loops

def svg(loops, fn):
    y0, z1 = -16.0, ZTOP
    d = " ".join("M" + " L".join("%.2f,%.2f" % (y - y0, z1 - z) for y, z in l) + " Z" for l in loops)
    o = '%.2f,%.2f' % (PROF[0][0] - y0, z1 - PROF[0][1])
    outline = "M" + " L".join("%.2f,%.2f" % (y - y0, z1 - z) for y, z in PROF) + " Z"
    open(fn, "w").write('<svg xmlns="http://www.w3.org/2000/svg" width="197mm" height="98mm" viewBox="0 0 197 98">'
                        '<path d="%s" fill="none" stroke="#999" stroke-width="0.2"/>'
                        '<path d="%s" fill="#000" fill-rule="evenodd"/></svg>' % (outline, d))

if __name__ == "__main__":
    loops = generate()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "wang_motief.json")
    json.dump({"loops": loops}, open(out, "w"))
    svg(loops, out.replace(".json", ".svg"))
    print("loops", len(loops), "points", sum(len(l) for l in loops))
