# Drawing of the screws that hold the printed case v2 together (no electronics screws) -> kast_schroeven_v2.png.
# Positions from kast_print2_build.json; silhouettes from the body halves in MODEL orientation (same STLs as
# gen_inserts_tekening.py: solidcraft-cli file.save_mesh Body L/R -> /tmp/p2/_tek_body_L/R.stl).
import struct, json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection


def load(f):
    d = open(f, "rb").read(); n = struct.unpack("<I", d[80:84])[0]
    return np.frombuffer(d[84:84 + 50 * n], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))['v'].reshape(-1, 3, 3).astype(float)


L = load("/tmp/p2/_tek_body_L.stl"); R = load("/tmp/p2/_tek_body_R.stl")
B = json.load(open("kast_print2_build.json"))["commands"]
XS = 239.357
G = {"wang": [], "voorkap": [], "naad": [], "achter": []}
for c in B:
    p = c["params"]; nm = p.get("name") or ""
    if c["command"] != "solid.cylinder" or p.get("operation") != "cut":
        continue
    b = [float(v) for v in p["base"]]
    if nm.startswith("End wall left screw"): G["wang"].append(b)
    elif nm.startswith("Cover screw bore"): G["voorkap"].append(b)
    elif nm.startswith(("Seam lug insert", "Seam lintel insert")): G["naad"].append(b)
    elif nm.startswith("Rear plate insert"): G["achter"].append(b)
COL = {"wang": "#2ca02c", "voorkap": "#ff7f0e", "naad": "#d62728", "achter": "#17becf"}
SCR = {"wang": "M4 x 10", "voorkap": "M3 x 18", "naad": "M3 x 16 + ring", "achter": "M3 x 6"}
LET = {"wang": "W", "voorkap": "V", "naad": "N", "achter": "A"}


def sil(ax, T, i, j):
    P = T[:, :, [i, j]]
    a = np.abs((P[:, 1, 0] - P[:, 0, 0]) * (P[:, 2, 1] - P[:, 0, 1]) - (P[:, 1, 1] - P[:, 0, 1]) * (P[:, 2, 0] - P[:, 0, 0])) > 1e-3
    ax.add_collection(PolyCollection(P[a], facecolor="#555", edgecolor="none", alpha=0.10))


def dot(ax, x, y, k, n, lab=True, dx=5.5, dy=0.0):
    ax.add_patch(plt.Circle((x, y), 4.5, color=COL[k], zorder=5))
    ax.text(x, y, "%s%d" % (LET[k], n), color="white", ha="center", va="center", fontsize=7, weight="bold", zorder=6)
    if lab:
        ax.text(x + dx, y + dy, SCR[k], fontsize=9, weight="bold", color=COL[k], va="center", zorder=7,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))


def frame(ax, title):
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(title, fontsize=13)


fig = plt.figure(figsize=(22, 17.5))
# A: top view (front at the bottom): front cover screws (from below) and the seam screws
ax = fig.add_axes([0.03, 0.55, 0.94, 0.40])
for T in (L, R): sil(ax, T, 0, 1)
ax.axvline(XS, color="k", lw=0.8, ls="--"); ax.text(XS, -26, "naad", ha="center", fontsize=11)
ax.text(110, -26, "ROMP LINKS", ha="center", fontsize=14, weight="bold"); ax.text(360, -26, "ROMP RECHTS", ha="center", fontsize=14, weight="bold")
ax.text(5, 163, "achterkant", fontsize=10); ax.text(-20, -8, "voorkant", fontsize=10, rotation=90, va="center")
for n, (x, y, z) in enumerate(G["voorkap"], 1): dot(ax, x, y, "voorkap", n, lab=(n == 1))
for n, (x, y, z) in enumerate(G["naad"], 1): dot(ax, x - 8, y, "naad", n, lab=False)
ax.text(XS - 16, 60, "N1-N4: van LINKS naar\nrechts, langs X\n(zie aanzicht D)", fontsize=9, color=COL["naad"], ha="right", va="center", weight="bold")
for x in (-6, 482): ax.text(x, 70, "W1-W5\n(aanzicht B)", fontsize=9, color=COL["wang"], ha="center", weight="bold")
ax.set_xlim(-25, 505); ax.set_ylim(-32, 170)
frame(ax, "A) Bovenaanzicht: voorkap V1-V8 (allemaal M3 x 18, schroef van ONDER door de vloer, verzonken) en naad N1-N4")
# B: left end wall, seen from outside the left (cheek off); the right one is the mirror image
ax = fig.add_axes([0.03, 0.06, 0.27, 0.40])
sil(ax, L, 1, 2)
for n, (x, y, z) in enumerate(G["wang"], 1): dot(ax, y, z, "wang", n)
ax.text(0, -12, "voor", fontsize=10); ax.text(140, -12, "achter", fontsize=10)
ax.set_xlim(-25, 175); ax.set_ylim(-18, 150)
frame(ax, "B) Eindwand LINKS (wang eraf, van links)\nrechts gespiegeld: samen 10x")
# C: rear wall seen from inside: rear plate screws
ax = fig.add_axes([0.33, 0.06, 0.43, 0.40])
for T in (L, R): sil(ax, T, 0, 2)
for n, (x, y, z) in enumerate(G["achter"], 1): dot(ax, x, z, "achter", n, lab=(n in (1, 2, 13)))
ax.axvline(XS, color="k", lw=0.8, ls="--")
ax.set_xlim(-10, 490); ax.set_ylim(-5, 150)
frame(ax, "C) Achterwand van BINNEN: achterplaat A1-A13 (allemaal M3 x 6)")
# D: seam face of Body R seen from the left
ax = fig.add_axes([0.79, 0.06, 0.19, 0.40])
sel = R[(np.abs(R[:, :, 0] - XS) < 0.3).all(1)]
ax.add_collection(PolyCollection(sel[:, :, [1, 2]], facecolor="#555", edgecolor="none", alpha=0.25))
for n, (x, y, z) in enumerate(G["naad"], 1): dot(ax, y, z, "naad", n, lab=False)
ax.text(0, -12, "voor", fontsize=10); ax.text(130, -12, "achter", fontsize=10)
ax.set_xlim(-15, 170); ax.set_ylim(-18, 150)
frame(ax, "D) Naadvlak (van links)")
rows = [("W", "Wangen (2 x 5)", 10, "M4 x 10 bolkop inbus", "van BINNEN door de eindwand (3,0) in de M4x8x6-insert van de wang"),
        ("V", "Voorkap (2 x 4)", 8, "M3 x 18 bolkop inbus (M3 x 16 kan)", "van ONDER door de vloer in de M3x6x5-insert van de voorkap; kop verzonken (6,0 x 4)"),
        ("N", "Naad romp L-R", 4, "M3 x 16 inbus + ring DIN 125", "van LINKS in de M3x6x5-insert van romp R; kogelkop-inbus via het gat in de wig (getest)"),
        ("A", "Achterplaat", 13, "M3 x 6 bolkop inbus", "van BINNEN door de plaat (2,0) in de M3x4x5-insert van de achterwand")]
y = 0.505
fig.text(0.03, y, "%-3s %-18s %-6s %-42s %s" % ("", "Waar", "Aantal", "Schroef", "Hoe"), fontsize=11, weight="bold", family="monospace")
for i, (l, w, n, s, h) in enumerate(rows):
    fig.text(0.03, y - 0.016 * (i + 1), "%-3s %-18s %-6d %-42s %s" % (l, w, n, s, h), fontsize=11, family="monospace",
             color=COL[["wang", "voorkap", "naad", "achter"][i]])
fig.text(0.03, 0.015, "Alleen de schroeven van de kast zelf (35 stuks). Elektronica (core, CV-print, IO-bussen, jackboard) staat op inserts_kast_v2.png. "
         "Volgorde: naad -> voorkap -> wangen; achterplaat los.", fontsize=11)
fig.savefig("kast_schroeven_v2.png", dpi=110)
print({k: len(v) for k, v in G.items()})
