# One big engraved tentacle over the length of the PLA panel (2026-12-23, after the user's screenshot of the engraved
# tentacles, "1 tentakel met die zuignappen over de lengte van het board"): thick outline, long engraving lines that
# follow the arm, a row of oval suckers with an inner ring along the inner side (smaller towards the tip), a curled tip.
# Drawn on the 0.1 mm raster of tentakels_motief.py, traced into contours -> octo_motief.json for gen_paneel3d.py (sheen
# recess of 1 printed layer). All strokes >= 0.9 mm (thinner lines do not show as a sheen difference).
#   python3 tentakel_gravure.py [out.json] [preview title]
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import octo_motief as om
import tentakels_motief as tm

LINE = 0.9                      # stroke width (mm)
OUTLINE = 1.6                   # outline stroke (mm): the engraving's heavy contour
HATCH_PITCH = 2.0               # engraving line pitch (mm): line 0.9 + gap 1.1
# the arm, tip part: along the OLED row, tip curls left of the datawheel (approved by the user as it is). It was laid out
# with its base off the right edge (ARM); everything left of X_CUT is kept exactly, the base part is replaced by BASE.
ARM = tm.T(492, 28, 180, 528, 42.0, lc=112, turns=1.3, curl=-1, amp=3, lam=240)
W_TIP = 5.0
X_CUT = 95.0                    # keep the arm left of here (the curl by the datawheel); the S starts at OLED 1
# base part (2026-12-23, "mooi gekruld weglopen door de mx knoppen rechtsonder, steeds groter" + "meer die S beweging"):
# from the cut point the arm first bends down (TURN1), then swings back the other way (to TURN2) and leaves the board at
# the bottom right: an S, with the bend radius growing (R0 + GROW * s) and the arm widening towards the base
R0, GROW, RAMP = 95.0, 0.5, 25.0   # start radius (mm), radius growth per mm, curvature fade (mm)
TURN1, TURN2 = 45.0, 0.0       # heading (deg, 0 = to the right, + = down) at the end of the 1st / 2nd bend
W_BASE = 60.0                   # width where it leaves the board

def arm():
    """Spine points, headings, widths from base to tip."""
    p, h = tm.spine(ARM)
    t = np.linspace(0, 1, len(p))
    w = W_TIP + (ARM["w0"] - W_TIP) * (1 - t) ** 0.65
    i = int(np.nonzero(p[:, 0] < X_CUT)[0][0])
    p, h, w = p[i:], h[i:], w[i:]
    # base part, built backwards from the cut point (heading reversed: towards the base), turning down = clockwise
    q, hb, wb = [p[0].copy()], [h[0] + math.pi], [w[0]]
    ds, sd = 0.25, 0.0
    h0 = hb[0]; phase, kk = 1, 0.0                   # phase 1: bend down, 2: swing back, 3: straight out
    while sd < 700:
        r = R0 + GROW * sd
        rel = math.degrees(hb[-1] - h0)
        if phase == 1 and rel >= TURN1: phase = 2
        if phase == 2 and rel <= TURN2: phase = 3
        target = {1: 1.0 / r, 2: -1.0 / r, 3: 0.0}[phase]
        kk += (target - kk) * min(1.0, ds / RAMP * 3)  # curvature eases to the target (no kinks between the bends)
        k = kk * tm.smoothstep(sd / RAMP)
        hn = hb[-1] + k * ds; sd += ds
        q.append(q[-1] + ds * np.array([math.cos(hn), math.sin(hn)])); hb.append(hn)
        wb.append(min(W_BASE, w[0] + (W_BASE - w[0]) * sd / 220.0))
        if q[-1][0] > tm.X1 + W_BASE / 2 or q[-1][1] > tm.Y1 + W_BASE / 2: break
    q, hb, wb = np.array(q[::-1][:-1]), np.array(hb[::-1][:-1]) - math.pi, np.array(wb[::-1][:-1])
    return np.concatenate([q, p]), np.concatenate([hb, h]), np.concatenate([wb, w])

def ellipse(c, u, a, b, n=40):
    """Polygon of an ellipse at c with half axes a (along unit vector u) and b (across)."""
    v = np.array([-u[1], u[0]]); t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return c + np.outer(a * np.cos(t), u) + np.outer(b * np.sin(t), v)

def strip(p, nrm, off_a, off_b):
    """Polygon between two offset curves (per-point offsets along the normal)."""
    return np.concatenate([p + nrm * off_a[:, None], (p + nrm * off_b[:, None])[::-1]])

def draw(ink, p, h, w, side):
    w0 = float(w.max())
    nrm = np.stack([-np.sin(h), np.cos(h)], 1)
    tg = np.stack([np.cos(h), np.sin(h)], 1)
    # side: suckers on the inner side of the curl (+nrm * side)
    sil = np.zeros_like(ink); tm.fill_poly(sil, strip(p, nrm, w / 2, -w / 2))
    inner = np.zeros_like(ink); tm.fill_poly(inner, strip(p, nrm, w / 2 - OUTLINE, -(w / 2 - OUTLINE)))
    ink |= sil & ~inner                                   # heavy outline
    # sucker band: the outer ~38 % of the width on the sucker side; engraving lines on the rest
    band = 0.38 * w
    # engraving lines: offsets from the hatch-side edge towards the sucker band, each line starting / ending at its own
    # place (as hand engraving), denser and longer towards the shaded hatch-side edge
    rng = np.random.default_rng(7)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    k = 0
    while True:
        f0 = OUTLINE + 0.9 + k * HATCH_PITCH                 # distance from the hatch-side edge (mm) at the base
        if f0 > 0.95 * (w0 - 0.38 * w0): break
        frac = f0 / w0                               # same fraction of the width all along -> lines follow the taper
        off_c = -side * (w / 2 - frac * w)                # centre of the line
        ok = (frac * w > OUTLINE + 0.6) & (frac * w < w - band - 0.8) & (w > 9)
        s0 = rng.uniform(0, 0.12) * seg[-1]; s1 = seg[-1] * (0.92 - rng.uniform(0, 0.2))
        sel = ok & (seg >= s0) & (seg <= s1)
        idx = np.nonzero(sel)[0]
        if len(idx) > 20:
            for run in np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1):
                if len(run) < 20: continue
                tm.fill_poly(ink, strip(p[run], nrm[run], off_c[run] - LINE / 2, off_c[run] + LINE / 2))
        k += 1
    # suckers: oval ring (clears what is under it) + inner ring, along the sucker side, pitch follows the width
    s = 6.0
    while s < seg[-1] - 4:
        i = int(np.searchsorted(seg, s)); wi = w[i]
        a, b = 0.17 * wi, 0.13 * wi                       # half axes along / across the arm
        if b < 1.2: break
        c = p[i] + nrm[i] * side * (wi / 2 - OUTLINE - b - 0.5)
        outer = np.zeros_like(ink); tm.fill_poly(outer, ellipse(c, tg[i], a, b))
        ink &= ~outer                                     # sucker sits on top of the engraving lines
        hole = np.zeros_like(ink); tm.fill_poly(hole, ellipse(c, tg[i], a - LINE, b - LINE))
        ink |= outer & ~hole                              # rim
        if b > 3.0:                                       # inner ring (the cup) on the bigger suckers
            r2 = np.zeros_like(ink); tm.fill_poly(r2, ellipse(c, tg[i], 0.5 * a, 0.45 * b))
            h2 = np.zeros_like(ink); tm.fill_poly(h2, ellipse(c, tg[i], 0.5 * a - LINE, 0.45 * b - LINE))
            ink |= r2 & ~h2
        s += 2 * a + max(1.2, 0.06 * wi)                  # next sucker: just clear of this one
    return ink

def generate(keepout=()):
    H, W = int(round((tm.Y1 - tm.Y0) / tm.RES)), int(round((tm.X1 - tm.X0) / tm.RES))
    ink = np.zeros((H, W), bool)
    p, h, w = arm()
    draw(ink, p, h, w, ARM["curl"])
    for kx0, ky0, kx1, ky1 in keepout:                    # no recess under the raised legends
        ink[max(0, int((ky0 - tm.Y0) / tm.RES)):max(0, int((ky1 - tm.Y0) / tm.RES)),
            max(0, int((kx0 - tm.X0) / tm.RES)):max(0, int((kx1 - tm.X0) / tm.RES))] = False
    loops = []
    for lp in om.trace(ink):
        a = om.dp(om.smooth(lp), 0.7)
        if len(a) < 4 or abs(om.area(a)) * tm.RES * tm.RES < 0.5: continue
        loops.append([[round(tm.X0 + float(u) * tm.RES, 3), round(tm.Y0 + float(v) * tm.RES, 3)] for u, v in a])
    return loops

if __name__ == "__main__":
    import octo_voorbeeld as ov
    loops = generate(ov.keepout())
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "octo_motief.json")
    json.dump({"preset": "tentakel_gravure", "loops": loops}, open(out, "w"))
    print("loops", len(loops), "points", sum(len(l) for l in loops))
    if len(sys.argv) > 2:
        ov.panel_svg(loops, sys.argv[2], out.replace(".json", ".svg"))
