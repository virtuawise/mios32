# Tentacle sheen motif over the whole PLA panel (2026-12-23), in the tattoo / lino style of the user's octopus drawing and
# the OLED screen saver (seq_octo.c): outline, a row of sucker rings on the inner side of the curl, hatching on the outer
# side, curled tips. Drawn on a 0.1 mm raster over the panel, traced into closed contours (octo_motief.trace) that
# gen_paneel3d.py cuts 0.3 mm into the top face; printed face up, the recess's top layer runs its lines at 90 deg to the
# surrounding top surface, so the tentacles show as a sheen "shadow" in the black.
#   python3 tentakels_motief.py [out.json] [preview.svg]
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import octo_motief as om

RES = 0.1                       # mm per raster px
X0, Y0, X1, Y1 = -2.0, -2.0, 476.71, 146.41     # panel outline (design mm, y down), as gen_paneel3d.py
LINE = 0.9                      # ink stroke width (mm): >= 2 lines of 0.42, survives as a sheen band
# tentacles (design mm, y down; heading deg, -90 = up): base outside/at the panel edge, then optionally a bend of
# `bend` deg spread over `lb` mm starting at `sb` mm along the arm, then a curl of `turns` over the last `lc` mm.
# The visible panel is mostly: the ~13.8 mm strips between the column groups (x 194.2 / 285.2 / 376.2), the band above
# the OLED windows (y 4.8 .. 14.4, below the cap strip lip) and the left block around the datawheel; the arms run there.
def T(x, y, h0, L, w0, sb=0, lb=1, bend=0, lc=30, turns=1.2, curl=1, amp=9, lam=50):
    return dict(x=x, y=y, h0=h0, L=L, w0=w0, sb=sb, lb=lb, bend=bend, lc=lc, turns=turns, curl=curl, amp=amp, lam=lam)
TENT = [
    T(194.2, 150, -90, 198, 10.5, sb=136, lb=13, bend=+90, lc=30, turns=1.25, curl=+1),   # up between groups 1|2, over OLED 2
    T(285.2, 150, -90, 192, 10.5, sb=136, lb=13, bend=-90, lc=30, turns=1.25, curl=-1),   # up between groups 2|3, over OLED 2
    T(376.2, 150, -90, 192, 10.5, sb=136, lb=13, bend=-90, lc=30, turns=1.25, curl=-1),   # up between groups 3|4, over OLED 3
    T(-6, 52, -4, 122, 11.0, lc=46, turns=1.35, curl=-1, amp=9, lam=80),                  # in from the left under the datawheel
    T(104.5, 150, -92, 66, 7.0, lc=26, turns=1.2, curl=-1, amp=6),                          # short, between left block and group 1
]

def smoothstep(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

def spine(d, ds=0.25):
    n = int(d["L"] / ds); pts, hs = [], []
    x, y, L = d["x"], d["y"], d["L"]
    for i in range(n):
        sd = i * ds
        h = math.radians(d["h0"] + d["amp"] * math.sin(2 * math.pi * sd / d["lam"]) * (1 - smoothstep((sd - d["sb"]) / 10) if d["bend"] else 1)
                         + d["bend"] * smoothstep((sd - d["sb"]) / d["lb"]))
        c = max(0.0, (sd - (L - d["lc"])) / d["lc"])          # curl: heading speeds up -> spiral
        h += d["curl"] * d["turns"] * 2 * math.pi * c ** 3
        pts.append((x, y)); hs.append(h)
        x += math.cos(h) * ds; y += math.sin(h) * ds
    return np.array(pts), np.array(hs)

def fill_poly(m, poly, val=True):
    """Even-odd scanline fill of a polygon (mm coords) into the raster."""
    P = (np.asarray(poly) - [X0, Y0]) / RES
    x0e, y0e = P[:, 0], P[:, 1]; x1e, y1e = np.roll(x0e, -1), np.roll(y0e, -1)
    ymin, ymax = max(0, int(np.floor(P[:, 1].min()))), min(m.shape[0] - 1, int(np.ceil(P[:, 1].max())))
    for r in range(ymin, ymax + 1):
        yc = r + 0.5
        cr = ((y0e <= yc) & (y1e > yc)) | ((y1e <= yc) & (y0e > yc))
        if not cr.any(): continue
        xs = np.sort(x0e[cr] + (yc - y0e[cr]) * (x1e[cr] - x0e[cr]) / (y1e[cr] - y0e[cr]))
        for a, b in zip(xs[0::2], xs[1::2]):
            a, b = max(0, int(np.ceil(a - 0.5))), min(m.shape[1], int(np.floor(b - 0.5)) + 1)
            if b > a: m[r, a:b] = val

def disc(m, cx, cy, r, val=True):
    a = np.linspace(0, 2 * math.pi, max(12, int(r * 12)), endpoint=False)
    fill_poly(m, np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1), val)

def tentacle(ink, body, d):
    p, h = spine(d); w0, curl = d["w0"], d["curl"]
    t = np.linspace(0, 1, len(p))
    w = 1.8 + (w0 - 1.8) * (1 - t) ** 0.7                  # width: base -> 1.8 mm tip
    nrm = np.stack([-np.sin(h), np.cos(h)], 1)              # left normal (y down)
    left, right = p + nrm * (w / 2)[:, None], p - nrm * (w / 2)[:, None]
    outline = np.concatenate([left, right[::-1]])
    # occlusion: this arm lies on top of the earlier ones
    sil = np.zeros_like(ink); fill_poly(sil, outline)
    ink &= ~sil; body |= sil
    inner = np.zeros_like(ink)
    wi = np.maximum(w - 2 * LINE, 0)
    fill_poly(inner, np.concatenate([p + nrm * (wi / 2)[:, None], (p - nrm * (wi / 2)[:, None])[::-1]]))
    ink |= sil & ~inner                                     # outline band
    side = curl                                             # suckers on the inner side of the curl, hatching outside
    s_acc, k = 0.0, 0
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    while True:
        wk = 1.8 + (w0 - 1.8) * (1 - s_acc / seg[-1]) ** 0.7
        sp = max(2.2, 0.55 * wk)                            # sucker pitch follows the width
        s_acc += sp
        if s_acc >= seg[-1] - 3: break
        i = int(np.searchsorted(seg, s_acc)); wi_ = w[i]
        if wi_ < 3.2: continue
        r = 0.2 * wi_                                       # sucker ring (outer radius), in the inner half
        c = p[i] + nrm[i] * side * (wi_ / 2 - LINE - r - 0.4)
        if r >= 1.3:
            ring = np.zeros_like(ink); disc(ring, *c, r); disc(ring, *c, r - LINE, False); ink |= ring
        else:
            disc(ink, *c, max(r, 0.6))
        if k % 1 == 0 and wi_ > 5:                          # hatch stroke on the outer side
            a = p[i] - nrm[i] * side * (wi_ / 2 - LINE)
            b = p[i] - nrm[i] * side * (wi_ / 2 - LINE - 0.28 * wi_)
            tg = np.array([math.cos(h[i]), math.sin(h[i])]) * (LINE / 2)
            fill_poly(ink, [a - tg, b - tg, b + tg, a + tg])
        k += 1

def generate(keepout=()):
    H, W = int(round((Y1 - Y0) / RES)), int(round((X1 - X0) / RES))
    ink = np.zeros((H, W), bool); body = np.zeros((H, W), bool)
    for d in TENT:
        tentacle(ink, body, d)
    for kx0, ky0, kx1, ky1 in keepout:                       # no recess under the raised legends
        ink[max(0, int((ky0 - Y0) / RES)):max(0, int((ky1 - Y0) / RES)), max(0, int((kx0 - X0) / RES)):max(0, int((kx1 - X0) / RES))] = False
    loops = []
    for lp in om.trace(ink):
        a = om.dp(om.smooth(lp), 0.7)
        if len(a) < 4 or abs(om.area(a)) * RES * RES < 0.5: continue
        loops.append([[round(X0 + float(u) * RES, 3), round(Y0 + float(v) * RES, 3)] for u, v in a])
    return loops

if __name__ == "__main__":
    import octo_voorbeeld as ov
    loops = generate(ov.keepout())
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "tentakels_motief.json")
    json.dump({"loops": loops}, open(out, "w"))
    print("loops", len(loops), "points", sum(len(l) for l in loops))
    if len(sys.argv) > 2:
        ov.panel_svg(loops, "Tentakels over het hele paneel (glans-motief, 0,3 mm verdiept)", sys.argv[2])
