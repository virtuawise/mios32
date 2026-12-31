# Silkscreen colour sheet (A3 PDF) for a 2-colour silkscreen on black powder coat, for suppliers that want the colours on the
# technical drawing (PCBWay, 2026-12-30). Reads the silkscreen DXF (WHITE / YELLOW hatches, OUTLINE = contour + holes) and
# draws: 1) both colours as they will look, 2) WHITE separation, 3) YELLOW separation, each 1:2 with overall size and one
# reference dimension, plus a colour legend and notes.
# Usage: python3 gen_silkscreen_kleurblad.py in.dxf out.pdf "Title" "file names line"
import sys
import ezdxf
from ezdxf import path as P
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch, Rectangle, FancyBboxPatch

src, dst, title, files = sys.argv[1:5]
WHITE, YELLOW, COAT = "#FFFFFF", "#F2C200", "#232325"
PANT = {"WHITE": "PANTONE White (opaque white)", "YELLOW": "PANTONE 7408 U"}
if len(sys.argv) > 5 and sys.argv[5] == "jlc":         # JLCCNC: colours from their silkscreen chart, Dichromatic
    PANT = {"WHITE": "JLC Silkscreen White", "YELLOW": "JLC Silkscreen Yellow"}
msp = ezdxf.readfile(src).modelspace()
G = {"OUTLINE": [], "WHITE": [], "YELLOW": []}
circles = []
for e in msp:
    if e.dxf.layer == "OUTLINE" and e.dxftype() in ("LWPOLYLINE", "ARC", "CIRCLE"):
        G["OUTLINE"].append(P.make_path(e))
        if e.dxftype() == "CIRCLE":
            circles.append((e.dxf.center.x, e.dxf.center.y, e.dxf.radius))
    elif e.dxftype() == "HATCH" and e.dxf.layer in ("WHITE", "YELLOW"):
        G[e.dxf.layer].extend(P.from_hatch(e))


def mpath(paths, evenodd=False):
    # matplotlib fills non-zero: with evenodd=True every loop is turned by its nesting depth (outer CCW, hole CW, island CCW)
    # so the picture is filled exactly like the DXF hatch (odd parity) and the SVG (fill-rule evenodd).
    loops = []
    for p in paths:
        pts = [(v.x, v.y) for v in p.flattening(0.005)]
        if len(pts) >= 2:
            loops.append(pts)
    if evenodd:
        polys = [MPath(l + [l[0]]) for l in loops]
        out = []
        for i, l in enumerate(loops):
            depth = sum(1 for j, pj in enumerate(polys) if j != i and pj.contains_point(l[0]))
            a = sum(l[k][0] * l[k - 1][1] - l[k - 1][0] * l[k][1] for k in range(len(l)))   # >0 = CW here
            ccw = a < 0
            out.append(l if ccw == (depth % 2 == 0) else l[::-1])
        loops = out
    verts, codes = [], []
    for pts in loops:
        verts += pts + [pts[0]]
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 1) + [MPath.CLOSEPOLY]
    return MPath(verts, codes)


def _area(p):
    q = list(p.flattening(0.1)); return (max(v.x for v in q) - min(v.x for v in q)) * (max(v.y for v in q) - min(v.y for v in q))
G["OUTLINE"].sort(key=_area, reverse=True)          # [0] = outer contour
pts = [v for p in G["OUTLINE"] for v in p.flattening(0.05)]
x0, x1, y0, y1 = min(v.x for v in pts), max(v.x for v in pts), min(v.y for v in pts), max(v.y for v in pts)
W, H = x1 - x0, y1 - y0
S1, S2 = 0.5, 1 / 3                         # view 1 at 1:2, the two separations side by side at 1:3
MM = 1 / 25.4
fig = plt.figure(figsize=(420 * MM, 297 * MM))
fig.patches.append(Rectangle((10 / 420, 10 / 297), 400 / 420, 277 / 297, transform=fig.transFigure, fill=False, lw=1.0))
fig.text(15 / 420, 280 / 297, "%s - SILKSCREEN COLOURS (2 colours, front side)" % title, fontsize=13, weight="bold", va="top")
ref = min(circles, key=lambda c: c[0]) if circles else None
outer = G["OUTLINE"]
holes_and_contour = mpath(outer)
def view(xl, yt, s, lab, lays, coat):
    vh = H * s; yb = yt - 7 - vh
    ax = fig.add_axes([xl / 420, yb / 297, W * s / 420, vh / 297])
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.axis("off")
    if coat:
        ax.add_patch(FancyBboxPatch((x0, y0), W, H, boxstyle="round,pad=0,rounding_size=3.7", facecolor=COAT, edgecolor="none"))
    ax.add_patch(PathPatch(holes_and_contour, facecolor="none", edgecolor="#D00000" if not coat else "#9A9A9A", lw=0.3))
    for lay in lays:
        col = (WHITE if lay == "WHITE" else YELLOW) if coat else ("#000000" if lay == "WHITE" else "#C89B00")
        ax.add_patch(PathPatch(mpath(G[lay], evenodd=True), facecolor=col, edgecolor="none"))
    fig.text(xl / 420, (yt - 1) / 297, lab, fontsize=8.5, weight="bold", va="top")
    return ax, yb, vh
xl = 25
ax, yb, vh = view(xl, 262, S1, "1) FINISHED LOOK: white + yellow on black powder coat (1:2)", ("WHITE", "YELLOW"), True)
fig.text((xl + W * S1 / 2) / 420, (yb - 2) / 297, "%.1f (outer contour)" % W, fontsize=7, ha="center", va="top")
fig.text((xl + W * S1 + 2) / 420, (yb + vh / 2) / 297, "%.1f" % H, fontsize=7, va="center", rotation=90)
if ref:
    ax.plot([ref[0]], [ref[1]], "+", color="#00A0FF", ms=9, mew=0.9)
    fig.text((xl + W * S1 + 8) / 420, (yb + vh) / 297,
             "Reference (+): centre of hole\nX %.2f / Y %.2f from the\nlower-left corner of the\nouter contour" % (ref[0] - x0, ref[1] - y0),
             fontsize=7, va="top", color="#0070C0")
yt2 = yb - 12
view(xl, yt2, S2, "2) COLOUR 1 - WHITE = %s (1:3)" % PANT["WHITE"], ("WHITE",), False)
view(xl + W * S2 + 15, yt2, S2, "3) COLOUR 2 - YELLOW = %s (1:3)" % PANT["YELLOW"], ("YELLOW",), False)
fig.text(15 / 420, 62 / 297, "\n".join([
    "NOTES (silkscreen; this sheet replaces the silkscreen note on the part drawing)",
    ("1. DICHROMATIC (2-colour) silkscreen on the FRONT face" if PANT["WHITE"].startswith("JLC") else "1. Two-colour silkscreen on the FRONT face")+", on top of the black matte powder coat. Back face: no print.",
    "2. Colour 1 WHITE = %s: everything in view 2 (text, symbols, logo letters; shown black on white)." % PANT["WHITE"],
    "3. Colour 2 YELLOW = %s: everything in view 3 (lines, frames, rings, logo marks)." % PANT["YELLOW"],
    "4. Artwork 1:1 in mm, same origin as the cut contour. Files: %s" % files,
    "   SVG/DXF layers: silkscreen_white / WHITE, silkscreen_yellow / YELLOW; outline (red/OUTLINE) = contour + holes for placement only, NOT printed.",
    "5. Solid fill only. Min. line 0.2 mm, min. text height 2.0 mm. Print must not run into the holes. Register colours to the holes +-0.2 mm.",
    "6. Front face cosmetic: no scratches, even coating and print. Please send a photo before shipping if possible."]),
    fontsize=8, va="top", family="DejaVu Sans")
lx = 300
for j, lay in enumerate(("WHITE", "YELLOW")):
    yy = 270 - j * 9
    fig.patches.append(Rectangle((lx / 420, (yy - 5) / 297), 12 / 420, 6 / 297, transform=fig.transFigure,
                                 facecolor=WHITE if lay == "WHITE" else YELLOW, edgecolor="#000000", lw=0.6))
    fig.text((lx + 15) / 420, (yy - 2) / 297, "%s = %s" % (lay, PANT[lay]), fontsize=8.5, va="center")
fig.text(395 / 420, 14 / 297, "Scales 1:2 and 1:3 (A3)  |  dimensions in mm", fontsize=7, ha="right")
fig.savefig(dst)
print(dst, "W %.1f H %.1f" % (W, H), {k: len(v) for k, v in G.items()}, "ref", ref)
