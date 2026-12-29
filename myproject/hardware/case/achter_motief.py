# Tentacle motif for the OUTSIDE of the rear wall of printed case v2 (2026-12-27, user: "zo een inktvis patroon aan de
# achterkant"): the same engraved arms as on the front panel and the cheeks (print/paneel3d/tentakel_gravure.py: outline,
# engraving lines, oval suckers, curled tip), in the band above the connector window (rear wall z 72.6 .. 127.2, the full
# width between the cheeks), clear of the rear plate's heat-set inserts. gen_solidcraft.py (print2) cuts the contours 0.6 mm
# into the rear wall's outer face; the body halves print standing, so the face is a vertical wall and the motif shows as relief.
#   python3 achter_motief.py [out.json]   -> achter_motief.json (loops in case X, Z) + achter_motief.svg (preview, seen from behind)
import json, os, sys
import numpy as np
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__))
P3 = os.path.join(HERE, "..", "print", "paneel3d")
sys.path.insert(0, P3)
import octo_motief as om
import tentakels_motief as tm
import tentakel_gravure as tg

L = json.load(open(os.path.join(HERE, "achterplaat_layout_print2.json")))
X_L, X_R = -0.3, 479.014                                 # rear wall between the cheeks (W + GAP)
Z_WIN_TOP, Z_CHAMF = L["rwin"][3], 130.204               # window top, start of the rear chamfer (ZTOP - RB)
import ast
_src = open(os.path.join(HERE, "gen_achterplaat_labels.py")).read()
LABELS = ast.literal_eval(_src[_src.index("LABEL = ") + 8:_src.index("}", _src.index("LABEL = ")) + 1])   # rear plate legends
MARGIN = 3.0                                             # top: the picture's top row sits this far under the chamfer
BLEED = 1.5                                              # (2026-12-29, user: "je kapt hem gewoon af") the picture runs past every
                                                         # edge and cut-out instead of stopping 3 mm before it: sides under the cheek,
                                                         # top into the chamfer, bottom edge, the window and the connector holes
ZC = 131.0                                               # canvas: u = X, v = ZC - Z (down)
cv = lambda x, z: (x, ZC - z)
KEEP = [(x, z, 4.5) for x, z in L["screws"] if z > Z_WIN_TOP]     # rear plate inserts in the band (the wall is 6, insert 4.5)
# arms (canvas: x, v; heading deg, 0 = +X, -90 = up)
# (2026-12-27, user: "gewoon dezelfde print als het paneel") ONE big engraved tentacle like the panel's (tentakel_gravure.py:
# heavy outline, long engraving lines, sucker row, curled tip), laid along the band: wide base leaving at the low-X end
# (seen from behind: right), a gentle S, the curled tip at the high-X end (seen from behind: left, as on the panel)
# S like the panel's arm: the wide base leaves at the bottom right (seen from behind = low X, just above the window), the arm
# rises in an S (two opposite bends) to the top and runs to the far end, where the tip curls down
ARMS = [dict(x=-4.0, y=136.0, h0=-45.0, L=560.0, w0=32.0, bends=[(20.0, 50.0, -20.0), (80.0, 90.0, +65.0)], lc=86.0, turns=1.3, curl=+1, amp=2.0, lam=300.0)]   # from the bottom right (seen from behind) up through the window, over the top, curl at the far end

def spine_s(d, ds=0.25):
    """Spine with several bends (start s, length, deg) and a curled tip (tentakels_motief.spine has one bend)."""
    import math
    n = int(d["L"] / ds); pts, hs = [], []
    x, y, L = d["x"], d["y"], d["L"]
    for i in range(n):
        sd = i * ds
        h = d["h0"] + d["amp"] * math.sin(2 * math.pi * sd / d["lam"])
        for s0, ln, b in d["bends"]: h += b * tm.smoothstep((sd - s0) / ln)
        h = math.radians(h)
        c = max(0.0, (sd - (L - d["lc"])) / d["lc"])
        h += d["curl"] * d["turns"] * 2 * math.pi * c ** 3
        pts.append((x, y)); hs.append(h)
        x += math.cos(h) * ds; y += math.sin(h) * ds
    return np.array(pts), np.array(hs)
W_TIP = 5.0
# (2026-12-27, user's picture "gewoon dit maar dan over de hele panel": an engraved stock illustration of tentacles,
# achter_ref.bmp = the screenshot) traced over the whole rear face: full width, top aligned (all tips and curls visible),
# NOT mirrored when seen from behind (X runs to the left there), all hatching lines kept (>= ~0.47 mm)
IMAGE = os.path.join(HERE, "achter_ref.bmp")
IMG_TOP = None                                           # set in image_ink: Z of the picture's top row

def image_ink(H, W):
    g = om.load_bmp(IMAGE)
    g[:15, 880:] = 255; g[463:, :] = 255                 # screenshot leftovers: icons top right, arrow below
    g = ndimage.zoom(g, 2, order=3)                      # smooth upscale before thresholding (thin engraving lines)
    m = g < 140
    # (2026-12-27, user wants the hatching and suckers to show) no opening any more: the engraving lines are ~0.47-0.9 mm;
    # only loose specks under ~0.3 mm2 go (in the tracer: area filter)
    rows, cols = m.shape
    sc = (X_R - X_L + 2 * BLEED) / cols                  # mm per (upscaled) px: picture over the full width + bleed
    ztop = Z_CHAMF - MARGIN
    # canvas pixel centres -> picture pixels (seen from behind the picture's left is at high X)
    u = tm.X0 + (np.arange(W) + 0.5) * tm.RES
    v = tm.Y0 + (np.arange(H) + 0.5) * tm.RES
    X, V = np.meshgrid(u, v)
    Z = ZC - V
    c = ((X_R + BLEED) - X) / sc
    r = (ztop - Z) / sc
    ok = (c >= 0) & (c < cols) & (r >= 0) & (r < rows)
    ink = np.zeros((H, W), bool)
    ink[ok] = m[r[ok].astype(int), c[ok].astype(int)]
    print("picture %d x %d px (x2), %.3f mm/px, %.0f x %.0f mm, top at z %.1f (shown down to z %.1f)" % (cols, rows, sc, cols * sc, rows * sc, ztop, MARGIN))
    return ink

def generate():
    tm.X0, tm.Y0, tm.X1, tm.Y1 = -10.0, -2.0, 490.0, 136.0
    H, W = int(round((tm.Y1 - tm.Y0) / tm.RES)), int(round((tm.X1 - tm.X0) / tm.RES))
    ink = np.zeros((H, W), bool)
    if IMAGE:
        ink = image_ink(H, W)
    else:
        for a in ARMS:
            p, h = spine_s(a)
            t = np.linspace(0, 1, len(p))
            w = W_TIP + (a["w0"] - W_TIP) * (1 - t) ** 0.65
            tg.draw(ink, p, h, w, a["curl"])
    win = L["rwin"]
    # wall: everything (the cut only removes material where the wall is: past the sides it hits the cheek gap, above the
    # chamfer start it runs out on the chamfer, in the window there is nothing). No keep-out round the rear plate inserts any
    # more: the insert hole is 4.5 deep in the 6 mm wall, so 0.9 mm stays under a 0.6 groove.
    wall = np.zeros_like(ink)                            # (kept 2 mm off the canvas border so every loop closes)
    tm.fill_poly(wall, [cv(X_L - BLEED - 1.0, Z_CHAMF + 2.0), cv(X_R + BLEED + 1.0, Z_CHAMF + 2.0), cv(X_R + BLEED + 1.0, -3.0), cv(X_L - BLEED - 1.0, -3.0)])
    tm.fill_poly(wall, [cv(win[0] + 1.0, win[3] - 1.0), cv(win[2] - 1.0, win[3] - 1.0), cv(win[2] - 1.0, win[1] + 1.0), cv(win[0] + 1.0, win[1] + 1.0)], False)   # open window: nothing to cut (loops stop 1 mm inside the opening, unseen)
    # (2026-12-29, user: "het midi io panel zelf hoeft geen print") the rear plate stays plain: no plate_loops
    plate = np.zeros_like(ink)
    out = {}
    for key, m in (("loops", ink & wall), ("plate_loops", ink & plate)):
        loops = []
        for lp in om.trace(m):
            a = om.dp(om.smooth(lp), 0.7)
            if len(a) < 4 or abs(om.area(a)) * tm.RES * tm.RES < 0.3: continue
            loops.append([[round(tm.X0 + float(u) * tm.RES, 3), round(ZC - (tm.Y0 + float(v) * tm.RES), 3)] for u, v in a])   # (X, Z)
        out[key] = loops
    return out

def svg(out, fn):
    # seen from behind: X runs to the left -> mirror; z up
    z0, z1 = -2.0, 140.0; W_ = X_R - X_L + 4
    P_ = lambda pts: "M" + " L".join("%.2f,%.2f" % (X_R + 2 - x, z1 - z) for x, z in pts) + " Z"
    win = L["rwin"]
    rect = lambda x0, z0_, x1, z1_: [(x0, z0_), (x1, z0_), (x1, z1_), (x0, z1_)]
    holes = []
    for it in L["items"]:
        h_ = it["hole"]
        if "d" in h_:
            import math as _m
            holes.append([(it["x"] + h_["d"] / 2 * _m.cos(t), it["z"] + h_["d"] / 2 * _m.sin(t)) for t in [k * _m.pi / 12 for k in range(24)]])
        else: holes.append(rect(it["x"] - h_["w"] / 2, it["z"] - h_["h"] / 2, it["x"] + h_["w"] / 2, it["z"] + h_["h"] / 2))
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.0fmm" height="%.0fmm" viewBox="0 0 %.1f %.1f"><rect width="100%%" height="100%%" fill="#1d1d20"/>' % (W_, z1 - z0, W_, z1 - z0),
         '<path d="%s" fill="#2a2a2e" stroke="#555" stroke-width="0.3"/>' % P_(rect(X_L, 0, X_R, Z_CHAMF)),
         '<path d="%s" fill="#232326" stroke="#888" stroke-width="0.4"/>' % P_(rect(*win)),
         '<path d="%s" fill="#000"/>' % " ".join(P_(h) for h in holes),
         '<line x1="%.1f" y1="0" x2="%.1f" y2="%.1f" stroke="#666" stroke-width="0.3" stroke-dasharray="2 2"/>' % (X_R + 2 - 239.357, X_R + 2 - 239.357, z1),
         '<path d="%s" fill="#0c0c0e" fill-rule="evenodd"/>' % " ".join(P_(l) for l in out["loops"]),
         '<path d="%s" fill="#5a5a62" fill-rule="evenodd"/>' % " ".join(P_(l) for l in out["plate_loops"]),
         ''.join('<text x="%.2f" y="%.2f" font-size="2.5" fill="#f4f4f4" text-anchor="middle" dominant-baseline="central" font-family="Avenir Next Condensed" font-weight="bold">%s</text>' % (X_R + 2 - it["x"], z1 - (win[3] - 3.0), LABELS[it["name"]]) for it in L["items"] if LABELS.get(it["name"])),
         '<text x="4" y="%.1f" font-size="4" fill="#aaa" font-family="Helvetica">romp: donker (0,6 mm)   achterplaat in het venster: grijs (0,2 mm glans)</text>' % (z1 - 1), '</svg>']
    open(fn, "w").write("".join(o))

if __name__ == "__main__":
    res = generate()
    fn = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "achter_motief.json")
    json.dump(res, open(fn, "w"))
    svg(res, fn.replace(".json", ".svg"))
    print("wall loops", len(res["loops"]), "plate loops", len(res["plate_loops"]))
