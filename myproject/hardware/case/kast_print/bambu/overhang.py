# Overhang check of an STL in a given print orientation: rotation about X by ANG degrees, then lists the downward faces
# (normal more than 45 deg below horizontal) that are not on the bed, grouped in a coarse grid (original model coords).
import numpy as np, sys, struct, math
f, ang = sys.argv[1], float(sys.argv[2])
d = open(f, "rb").read()
n = struct.unpack("<I", d[80:84])[0]
a = np.frombuffer(d[84:84 + n * 50], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("x", "<u2")]))
v = a["v"].astype(float)
c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
w = v @ R.T
nrm = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]); area = np.linalg.norm(nrm, axis=1) / 2
nz = nrm[:, 2] / np.maximum(np.linalg.norm(nrm, axis=1), 1e-12)
zmin = w[:, :, 2].min()
cz = w[:, :, 2].mean(axis=1)
bad = (nz < -math.cos(math.radians(45)) - 1e-3) & (cz > zmin + 0.3)
print("hoogte %.1f mm, voetafdruk x %.1f..%.1f y %.1f..%.1f" % (w[:, :, 2].max() - zmin, w[:, :, 0].min(), w[:, :, 0].max(), w[:, :, 1].min(), w[:, :, 1].max()))
print("overhang-oppervlak totaal %.0f mm2" % area[bad].sum())
cen = v[bad].mean(axis=1)
grp = {}
for p, ar, z in zip(cen, area[bad], cz[bad] - zmin):
    k = (int(p[0] // 40) * 40, int(p[1] // 10) * 10, int(p[2] // 10) * 10)
    g = grp.setdefault(k, [0, 0]); g[0] += ar; g[1] = max(g[1], z)
for k, (ar, z) in sorted(grp.items(), key=lambda t: -t[1][0])[:25]:
    if ar > 20: print("  model x %4d y %4d z %4d: %6.0f mm2 (printhoogte tot %.0f)" % (k[0], k[1], k[2], ar, z))
