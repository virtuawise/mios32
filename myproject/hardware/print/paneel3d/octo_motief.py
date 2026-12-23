# Octopus motif for the PLA panel: the user's reference drawing (tattoo style, octo_ref.bmp) traced into closed contours
# that gen_paneel3d.py cuts 0.3 mm into the top face. Printed face up, the recess's top layer runs its lines at 90 deg to
# the surrounding top surface, so the octopus shows as a sheen "shadow" in the black (no colour, ~no extra time).
#   python3 octo_motief.py <preset> [out.json] [preview title]      (presets: PRESETS below)
# gen_paneel3d.py pla reads octo_motief.json.
# cx, cy = centre in panel design coords (mm, x right, y down), height = drawing height on the panel.
# Writes {"loops": [[[x, y], ...], ...]} in design mm (outer contours and holes; SolidCraft's profile finder pairs them).
import json, math, struct, sys
import numpy as np
from scipy import ndimage

def load_bmp(path):
    b = open(path, "rb").read()
    off, w, h, bpp = struct.unpack("<I", b[10:14])[0], *struct.unpack("<ii", b[18:26]), struct.unpack("<H", b[28:30])[0]
    row = (w * bpp // 8 + 3) & ~3
    a = np.frombuffer(b[off:off + row * abs(h)], np.uint8).reshape(abs(h), row)[:, :w * bpp // 8]
    a = a.reshape(abs(h), w, bpp // 8)[:, :, :3].astype(float).mean(axis=2)
    return a[::-1] if h > 0 else a                       # BMP rows are bottom-up

def masks(gray, thr=95, grain=True, min_px=40):
    ink = gray < thr                                     # linework (octo_ref: black on paper ~150-200 -> 95)
    if grain:
        ink = ndimage.binary_opening(ink, iterations=1)  # paper grain specks out (not for clean engravings: kills 1 px lines)
    lab, n = ndimage.label(ink)
    sizes = ndimage.sum(ink, lab, range(1, n + 1))
    ink = np.isin(lab, 1 + np.nonzero(sizes >= min_px)[0])   # drop loose dots
    sil = ndimage.binary_fill_holes(ndimage.binary_closing(ink, iterations=3))
    return ink, sil

def trace(m):
    """Closed boundary loops of a bool mask (pixel corners), foreground on the left (y down: clockwise on screen).
    At a corner where 2 pixels touch only diagonally there are 2 outgoing edges: always take the sharpest turn the same
    way, so every loop closes on itself (no chords)."""
    p = np.pad(m, 1)
    out = {}
    ys, xs = np.nonzero(p[1:-1, 1:-1])
    for y, x in zip(ys + 1, xs + 1):
        if not p[y - 1, x]: out.setdefault((x + 1, y), []).append((x, y))
        if not p[y + 1, x]: out.setdefault((x, y + 1), []).append((x + 1, y + 1))
        if not p[y, x - 1]: out.setdefault((x, y), []).append((x, y + 1))
        if not p[y, x + 1]: out.setdefault((x + 1, y + 1), []).append((x + 1, y))
    used = set(); loops = []
    for s0 in list(out):
        for e0 in out[s0]:
            if (s0, e0) in used: continue
            loop, a, b = [], s0, e0
            while (a, b) not in used:
                used.add((a, b)); loop.append(a)
                cand = [c for c in out.get(b, []) if (b, c) not in used]
                if not cand: break
                if len(cand) > 1:                    # saddle: turn right (cross product sign) consistently
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    cand.sort(key=lambda c: -(dx * (c[1] - b[1]) - dy * (c[0] - b[0])))
                a, b = b, cand[0]
            if len(loop) >= 8: loops.append([(x - 1, y - 1) for x, y in loop])
    return loops

def smooth(loop, k=2):
    a = np.array(loop, float)
    for _ in range(k):                                   # neighbour average: stair steps -> smooth curves
        a = (np.roll(a, 1, 0) + 2 * a + np.roll(a, -1, 0)) / 4
    return a

def dp(a, eps):
    def rec(i, j):
        if j <= i + 1: return [i]
        p, q = a[i], a[j]; d = q - p; L = math.hypot(*d) or 1e-9
        e = a[i + 1:j] - p; dist = np.abs(d[0] * e[:, 1] - d[1] * e[:, 0]) / L
        k = int(np.argmax(dist))
        return rec(i, i + 1 + k) + rec(i + 1 + k, j) if dist[k] > eps else [i]
    n = len(a); idx = rec(0, n // 2) + rec(n // 2, n - 1) + [n - 1]
    return a[sorted(set(idx))]

def area(a):
    return 0.5 * float(np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1]))

def motif(bmp, mode, cx, cy, height, rot, keepout=(), min_feat=0.8, thr=95, grain=True, min_px=40, mirror=False, zoom=1):
    gray = load_bmp(bmp)
    if mirror: gray = gray[:, ::-1]
    if zoom > 1:                                         # small source images: smooth upscale before thresholding
        gray = ndimage.zoom(gray, zoom, order=3); min_px *= zoom * zoom
    ink, sil = masks(gray, thr, grain, min_px)
    ys, xs = np.nonzero(sil)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    sc = height / (y1 - y0)                              # mm per px
    m = (ink if mode == "lines" else sil).copy()
    # strokes thinner than min_feat mm vanish in print: open with a disc of that diameter
    r = max(1, int(round(min_feat / sc / 2)))
    if mode == "lines" and r > 1:
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        m = ndimage.binary_opening(m, structure=(xx * xx + yy * yy) <= r * r)
    pcx, pcy = (x0 + x1) / 2, (y0 + y1) / 2
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    def to_mm(a):
        dx, dy = (a[:, 0] - pcx) * sc, (a[:, 1] - pcy) * sc
        return np.stack([cx + dx * ca - dy * sa, cy + dx * sa + dy * ca], 1)
    # keep-out rectangles (design mm) -> clear those pixels
    if keepout:
        H, W = m.shape
        gy, gx = np.mgrid[0:H, 0:W]
        P = to_mm(np.stack([gx.ravel() + 0.5, gy.ravel() + 0.5], 1)).reshape(H, W, 2)
        for kx0, ky0, kx1, ky1 in keepout:
            m &= ~((P[..., 0] > kx0) & (P[..., 0] < kx1) & (P[..., 1] > ky0) & (P[..., 1] < ky1))
    out = []
    for lp in trace(m):
        a = dp(smooth(lp), 0.6)
        if len(a) < 4 or abs(area(a)) * sc * sc < 0.6: continue
        out.append([[round(float(x), 3), round(float(y), 3)] for x, y in to_mm(a)])
    return out, sc

# named panel motifs: bitmap, mode, centre x/y (design mm), drawing height (mm), rotation, tracer options
PRESETS = {
    # tattoo octopus (pinimg c22d7095...), 47 cm lying, head left by the datawheel (option D, 2026-12-23)
    "octopus_tattoo": ("octo_ref.bmp", "lines", 240, 60, 470, -90, dict()),
    # engraved tentacles (pinimg f6611671..., stock "engraving technique"), 47 cm, hanging down from the top
    # (option H, 2026-12-23): clean white background -> threshold 140, no grain filter, 3x smooth upscale (306 x 612 px)
    "tentakels_gravure": ("octo_ref2.bmp", "lines", 240, 108, 470, 90, dict(thr=140, grain=False, min_px=6, zoom=3)),
}

if __name__ == "__main__":
    # python3 octo_motief.py <preset> [out.json] [preview title]  -> loops in design mm (+ preview SVG next to the json)
    # keep-outs (raised legends + 1 mm) come from the panel preview helper, which reads gen_paneel3d.py
    import os
    import octo_voorbeeld as ov
    bmp, mode, cx, cy, h, rot, kw = PRESETS[sys.argv[1]]
    outp = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ov.HERE, "octo_motief.json")
    loops, sc = motif(os.path.join(ov.HERE, bmp), mode, cx, cy, h, rot, ov.keepout(), **kw)
    json.dump({"preset": sys.argv[1], "loops": loops}, open(outp, "w"))
    print(sys.argv[1], "loops", len(loops), "points", sum(len(l) for l in loops), "mm/px %.3f" % sc)
    if len(sys.argv) > 3:
        ov.panel_svg(loops, sys.argv[3], outp.replace(".json", ".svg"))
