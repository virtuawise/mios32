"""Writes SolidCraft batch steps for an octopus tentacle on top of the datawheel knob (top face z = HW = 14, knob centre
(40, 0)). The tentacle enters over the rim and curls ~1.15 turns around the finger dimple at C = (6, 0) (knob coords):
recessed 0.5 mm, with raised sucker rings (hole in the middle) getting smaller towards the tip."""
import json, math, sys

KX = 40.0                     # knob centre in world x
DW = 35.0                     # datawheel diameter: 28 -> 35 mm (2026-12-21); the drawing below was tuned at 28 and scales with it
S = DW / 28.0
C = (4.2 * S, 0.0)            # dimple centre (knob coords)
R_IN, R0, R1 = 14.5 * S, 9.7 * S, 5.1 * S  # path radius: entering over the rim -> big arc along the rim -> wrap round the dimple
PHI0 = math.radians(65)
TURNS = 1.45
W0, W1 = 5.0 * S, 1.4 * S     # tentacle width base -> tip
FLAT_R = DW / 2 - 1.4         # suckers only on the flat top (top chamfer 1 mm)
DIMPLE_R, DIMPLE_DZ = 6.0 * S, 4.8 * S   # finger dimple: sphere radius and centre height above the top face
DIMPLE = False                # no finger dimple (2026-12-21): the encoder is too stiff to turn with a fingertip; the
                              # tentacle tip still curls round C
N = 240
T_SLIDE = (0.5, 0.78)         # the turning centre slides from the knob centre to the dimple in this part of the path
T_SHRINK = 0.55               # radius stays ~R0 (along the rim) until here, then winds in round the dimple

def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)

def centre(t):
    o = smooth((t - T_SLIDE[0]) / (T_SLIDE[1] - T_SLIDE[0]))
    ox, oy = C[0] * o, C[1] * o
    if t < 0.08:
        r = R_IN + (R0 - R_IN) * smooth(t / 0.08)
    elif t < T_SHRINK:
        r = R0
    else:
        r = R0 + (R1 - R0) * smooth((t - T_SHRINK) / (1 - T_SHRINK))
    a = PHI0 + t * TURNS * 2 * math.pi
    return (ox + r * math.cos(a), oy + r * math.sin(a))

def width(t):
    w = W0 + (W1 - W0) * t ** 0.8
    if t > 0.9:                                   # rounded-ish tip
        w *= max(0.35, 1 - (t - 0.9) / 0.1 * 0.65)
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

# suckers along the centre line, by arc length
suckers = []
t, last = 0.0, None
dt = 1e-4
s_since = 1e9
prev = centre(0)
while t < 0.9:
    t += dt
    p = centre(t)
    s_since += math.hypot(p[0] - prev[0], p[1] - prev[1])
    prev = p
    ds = 0.60 * width(t)
    if s_since >= ds * 1.3 + 0.35 and math.hypot(*p) + ds / 2 < FLAT_R:
        suckers.append((p, ds))
        s_since = 0.0

# checks
def dist_c(p): return math.hypot(p[0] - C[0], p[1] - C[1])
min_inner = min(dist_c(q) for q in poly)
gap = 1e9
for i in range(N + 1):
    for j in range(N + 1):
        a, b = ts[i], ts[j]
        if b - a < 0.3: continue
        ca, cb = centre(a), centre(b)
        g = math.hypot(ca[0] - cb[0], ca[1] - cb[1]) - (width(a) + width(b)) / 2
        gap = min(gap, g)
print("smallest gap between neighbouring windings %.2f mm" % gap)
for (p, ds) in suckers:
    assert math.hypot(*p) + ds / 2 < FLAT_R
# pick point for the band region: offset from the centre line, at a t where it is on the flat top and between suckers
tp = 0.3
c, n, w = centre(tp), normal(tp), width(tp)
pick = (c[0] + n[0] * w * 0.42, c[1] + n[1] * w * 0.42)
for (p, ds) in suckers:
    assert math.hypot(pick[0] - p[0], pick[1] - p[1]) > ds / 2 + 0.1, "pick point inside a sucker"

W = lambda q: [round(q[0] + KX, 4), round(q[1], 4)]
cmds = []
cmds.append({"command": "timeline.delete", "params": {"features": ["Vingerkuil", "Zuignap_gaatjes", "Zuignap_gaatjes_schets", "Tentakel", "Tentakel_schets"]}})
cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": "HW", "name": "Tentakel_schets"}})
cmds.append({"command": "sketch.line", "params": {"points": [W(q) for q in poly], "closed": True}})
for (p, ds) in suckers:
    cmds.append({"command": "sketch.circle.center", "params": {"center": W(p), "diameter": round(ds, 3)}})
cmds.append({"command": "sketch.finish", "params": {}})
cmds.append({"command": "solid.extrude", "params": {"sketch": "Tentakel_schets", "profiles": [{"point": W(pick)}],
             "distance": 0.5, "direction": "negative", "operation": "cut", "targets": ["Datawheel"], "name": "Tentakel"}})
holes = [(p, ds * 0.45) for (p, ds) in suckers if ds >= 1.8]
cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": "HW", "name": "Zuignap_gaatjes_schets"}})
for (p, d) in holes:
    cmds.append({"command": "sketch.circle.center", "params": {"center": W(p), "diameter": round(d, 3)}})
cmds.append({"command": "sketch.finish", "params": {}})
cmds.append({"command": "solid.extrude", "params": {"sketch": "Zuignap_gaatjes_schets", "distance": 0.5,
             "direction": "negative", "operation": "cut", "targets": ["Datawheel"], "name": "Zuignap_gaatjes"}})
if DIMPLE:
    cmds.append({"command": "solid.sphere", "params": {"radius": round(DIMPLE_R, 3), "center": [KX + C[0], C[1], "HW + %.3f mm" % DIMPLE_DZ],
                 "operation": "cut", "targets": ["Datawheel"], "name": "Vingerkuil"}})
cmds.append({"command": "measure", "params": {}})

# expected volume change (shoelace area of the band minus sucker discs) * 0.5, minus holes, dimple change
area = 0.0
for i in range(len(poly)):
    x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
    area += x1 * y2 - x2 * y1
area = abs(area) / 2
disc = sum(math.pi * (ds / 2) ** 2 for (_, ds) in suckers)
hole = sum(math.pi * (d / 2) ** 2 for (_, d) in holes)
print("band area %.1f mm2 (incl. part outside the rim), %d suckers (%d with hole), sizes %.2f..%.2f mm" %
      (area, len(suckers), len(holes), max(s[1] for s in suckers), min(s[1] for s in suckers)))
print("closest band edge to dimple centre %.2f mm (dimple radius %.2f)" % (min_inner, math.sqrt(DIMPLE_R**2 - DIMPLE_DZ**2)))
print("cut volume upper bound %.1f mm3 (band - discs + holes) * 0.5" % ((area - disc + hole) * 0.5))
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 -20 40 40" width="640" height="640"><rect x="-20" y="-20" width="40" height="40" fill="#eee"/>',
       '<circle cx="0" cy="0" r="%f" fill="#888"/><circle cx="0" cy="0" r="%f" fill="#bbb"/>' % (DW / 2, DW / 2 - 1),
       '<circle cx="%f" cy="%f" r="%f" fill="#666"/>' % (C[0], -C[1], math.sqrt(DIMPLE_R**2 - DIMPLE_DZ**2)),
       '<polygon fill="#456" fill-opacity="0.85" points="%s"/>' % " ".join("%f,%f" % (q[0], -q[1]) for q in poly)]
for (pp, ds) in suckers:
    svg.append('<circle cx="%f" cy="%f" r="%f" fill="#dda"/>' % (pp[0], -pp[1], ds / 2))
for (pp, d) in holes:
    svg.append('<circle cx="%f" cy="%f" r="%f" fill="#456"/>' % (pp[0], -pp[1], d / 2))
svg.append('<circle cx="%f" cy="%f" r="0.3" fill="red"/></svg>' % (pick[0], -pick[1]))
open('/tmp/dw_prev.svg', 'w').write("".join(svg))
json.dump({"commands": cmds}, open(sys.argv[1], "w"))
