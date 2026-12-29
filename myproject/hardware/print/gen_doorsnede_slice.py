# cross-section at world x = X0 of the exported STLs -> SVG (segments), shown in world (y, z) with the panel tilted as built
import numpy as np, struct, json, sys, os
D = os.path.dirname(os.path.abspath(__file__)); X0 = float(sys.argv[1]); OUT = sys.argv[2]
names = json.load(open(D + "/names.json"))
col = {"Body R": "#2b2b2e", "Front panel": "#e0a83c", "Switch plate": "#3f7fbf", "Lichtplaat midden": "#e65100",
       "Column PCB 3": "#2e8b57", "CV strip R": "#555", "Rear plate R": "#555"}
segs = {}
for i, nm in enumerate(names):
    d = open("%s/%d.stl" % (D, i), "rb").read(); n = struct.unpack("<I", d[80:84])[0]
    a = np.frombuffer(d[84:84 + n * 50], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("x", "<u2")]))["v"].astype(float)
    s = a[:, :, 0] - X0; out = []
    for tri, sd in zip(a, s):
        pts = []
        for k in range(3):
            p, q = tri[k], tri[(k + 1) % 3]; sp, sq = sd[k], sd[(k + 1) % 3]
            if (sp < 0) != (sq < 0):
                t = sp / (sp - sq); pts.append(p + t * (q - p))
        if len(pts) == 2:
            c = s_ = 0.7071067811865476; L = 23.22010301254749
            loc = [((p_[1] * c + (p_[2] - L) * s_), (-p_[1] * s_ + (p_[2] - L) * c)) for p_ in pts]   # untilt: panel-local (y, z)
            out.append((loc[0][0], loc[0][1], loc[1][0], loc[1][1]))
    segs[nm] = out
# view window (world y, z) around the rear of the panel
allp = [(y, z) for v in segs["Lichtplaat midden"] for y, z in ((v[0], v[1]), (v[2], v[3]))]
Y0, Y1, Z0, Z1 = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
S = 1400 / (Y1 - Y0); W, H = 1400, int((Z1 - Z0) * S) + 80
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Helvetica" font-size="18"><rect width="100%%" height="100%%" fill="#fff"/>' % (W, H)]
for nm, ss in segs.items():
    for y0, z0, y1, z1 in ss:
        if min(y0, y1) > Y1 or max(y0, y1) < Y0 or min(z0, z1) > Z1 or max(z0, z1) < Z0: continue
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="3"/>' % ((y0 - Y0) * S, (Z1 - z0) * S, (y1 - Y0) * S, (Z1 - z1) * S, col.get(nm, "#000")))
lx = 20
for nm, lbl in (("Front panel", "frontpaneel"), ("Lichtplaat midden", "lichtplaat v3"), ("Body R", "kast (romp)"), ("Switch plate", "schakelplaat"), ("Column PCB 3", "kolomprint")):
    o.append('<rect x="%d" y="%d" width="22" height="14" fill="%s"/><text x="%d" y="%d">%s</text>' % (lx, H - 34, col[nm], lx + 28, H - 21, lbl)); lx += 200
for t, y, z in json.loads(sys.argv[7]):
    o.append('<text x="%.1f" y="%.1f" font-size="17" fill="#000">%s</text>' % ((y - Y0) * S, (Z1 - z) * S, t))
o.append('</svg>'); open(OUT, "w").write("\n".join(o))
print("segments", {k: len(v) for k, v in segs.items()})
