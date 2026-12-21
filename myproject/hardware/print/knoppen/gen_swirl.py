"""Writes SolidCraft batch steps for a small tentacle swirl on top of the encoder knob (top face z = H = 17, knob centre
(0, 0), flat top ~ r 4.05: top 10.5 mm with a 1.2 mm round). The arm comes in over the rounded rim and curls ~1.25 turns
to the centre, tapering; recessed 0.4 mm, with a few raised suckers where it is wide enough for the 0.2 mm nozzle.
Replaces the sucker ring ("Napje", 2026-12-21). Usage: python3 gen_swirl.py out.json  (also writes /tmp/swirl_prev.svg)"""
import json, math, sys

R_IN, R0, R1 = 5.4, 3.45, 0.55  # path radius: over the rim -> start of the curl -> tip at the centre
PHI0 = math.radians(200)
TURNS = 1.3
W0, W1 = 1.55, 0.42            # arm width base -> tip (0.42 = 2 lines of the 0.2 nozzle)
FLAT_R = 3.9                   # suckers only on the flat top
DEPTH = 0.4
N = 200

def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)

def centre(t):
    if t < 0.12:
        r = R_IN + (R0 - R_IN) * smooth(t / 0.12)
    else:
        r = R0 + (R1 - R0) * ((t - 0.12) / 0.88) ** 0.85
    a = PHI0 - t * TURNS * 2 * math.pi        # clockwise inwards
    return (r * math.cos(a), r * math.sin(a))

def width(t):
    w = W0 + (W1 - W0) * t ** 0.9
    if t > 0.93:
        w *= max(0.6, 1 - (t - 0.93) / 0.07 * 0.4)
    return w

def normal(t):
    e = 1e-4
    a, b = centre(max(0, t - e)), centre(min(1, t + e))
    dx, dy = b[0] - a[0], b[1] - a[1]
    l = math.hypot(dx, dy)
    return (-dy / l, dx / l)

ts = [i / N for i in range(N + 1)]
outer, inner = [], []
for t in ts:
    c, n, w = centre(t), normal(t), width(t)
    outer.append((c[0] + n[0] * w / 2, c[1] + n[1] * w / 2))
    inner.append((c[0] - n[0] * w / 2, c[1] - n[1] * w / 2))
poly = outer + inner[::-1]

# suckers: raised discs inside the band, only where the band is wide and on the flat top
suckers = []
t, s_since, prev = 0.0, 1e9, centre(0)
while t < 0.6:
    t += 1e-4
    p = centre(t)
    s_since += math.hypot(p[0] - prev[0], p[1] - prev[1]); prev = p
    ds = 0.5 * width(t)
    if ds >= 0.6 and s_since >= ds * 1.5 + 0.35 and math.hypot(*p) + ds / 2 < FLAT_R:
        suckers.append((p, ds)); s_since = 0.0

gap = 1e9
for i in range(N + 1):
    for j in range(N + 1):
        a, b = ts[i], ts[j]
        if b - a < 0.35: continue
        ca, cb = centre(a), centre(b)
        gap = min(gap, math.hypot(ca[0] - cb[0], ca[1] - cb[1]) - (width(a) + width(b)) / 2)
print("smallest gap between windings %.2f mm, %d suckers %s" % (gap, len(suckers), [round(d, 2) for _, d in suckers]))
assert gap >= 0.45, "windings too close for the 0.2 nozzle"

tp = 0.3
c, n, w = centre(tp), normal(tp), width(tp)
pick = None
for f in (0.4, -0.4, 0.3, -0.3):
    q = (c[0] + n[0] * w * f, c[1] + n[1] * w * f)
    if all(math.hypot(q[0] - p[0], q[1] - p[1]) > ds / 2 + 0.05 for p, ds in suckers):
        pick = q; break
assert pick, "no pick point"

P = lambda q: [round(q[0], 4), round(q[1], 4)]
cmds = [{"command": "timeline.delete", "params": {"features": ["Napje_gaatje", "Napje", "Napje_schets"]}},
        {"command": "sketch.create", "params": {"plane": "XY", "offset": "H", "name": "Swirl_schets"}},
        {"command": "sketch.line", "params": {"points": [P(q) for q in poly], "closed": True}}]
for (p, ds) in suckers:
    cmds.append({"command": "sketch.circle.center", "params": {"center": P(p), "diameter": round(ds, 3)}})
cmds += [{"command": "sketch.finish", "params": {}},
         {"command": "solid.extrude", "params": {"sketch": "Swirl_schets", "profiles": [{"point": P(pick)}], "distance": DEPTH,
                                                 "direction": "negative", "operation": "cut", "targets": ["Knop"], "name": "Swirl"}},
         {"command": "measure", "params": {}}]

area = 0.0
for i in range(len(poly)):
    x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
    area += x1 * y2 - x2 * y1
area = abs(area) / 2 - sum(math.pi * (d / 2) ** 2 for _, d in suckers)
print("band area on the plane %.1f mm2 -> cut volume <= %.1f mm3 (less where the band runs over the rounded rim)" % (area, area * DEPTH))
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6.5 -6.5 13 13" width="520" height="520"><rect x="-6.5" y="-6.5" width="13" height="13" fill="#eee"/>',
       '<circle r="5.25" fill="#888"/><circle r="4.05" fill="#bbb"/>',
       '<polygon fill="#345" points="%s"/>' % " ".join("%f,%f" % (q[0], -q[1]) for q in poly)]
for (p, d) in suckers:
    svg.append('<circle cx="%f" cy="%f" r="%f" fill="#bbb"/>' % (p[0], -p[1], d / 2))
svg.append('<circle cx="%f" cy="%f" r="0.1" fill="red"/></svg>' % (pick[0], -pick[1]))
open("/tmp/swirl_prev.svg", "w").write("".join(svg))
json.dump({"commands": cmds}, open(sys.argv[1], "w"))
