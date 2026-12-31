# Silkscreen DXF (WHITE/YELLOW solid hatches + OUTLINE contour, from gen_alupaneel_dxf_jlc.py) -> SVG for PCBWay
# (PCBWay accepts only AI/SVG for silkscreen). 1:1 in mm, Y flipped to SVG down. Layers as <g id>:
#   outline (thin black stroke, NOT printed: part contour + holes for placement), white, yellow (filled, even-odd).
# Usage: python3 gen_silkscreen_svg.py in.dxf out.svg
import sys
import ezdxf
from ezdxf import path as P

src, dst = sys.argv[1], sys.argv[2]
msp = ezdxf.readfile(src).modelspace()
COL = {"WHITE": "#FFFFFF", "YELLOW": "#F2C200"}


def d_of(paths):
    out = []
    for p in paths:
        pts = list(p.flattening(0.005))
        if len(pts) < 2:
            continue
        out.append("M" + " L".join("%.4f,%.4f" % (v.x, -v.y) for v in pts) + " Z")
    return " ".join(out)


groups = {"OUTLINE": [], "WHITE": [], "YELLOW": []}
for e in msp:
    lay = e.dxf.layer
    if lay == "OUTLINE" and e.dxftype() in ("LWPOLYLINE", "ARC", "CIRCLE"):
        groups["OUTLINE"].append(P.make_path(e))
    elif e.dxftype() == "HATCH" and lay in COL:
        groups[lay].extend(P.from_hatch(e))

allpts = [v for p in groups["OUTLINE"] for v in p.flattening(0.05)]
x0, x1 = min(v.x for v in allpts), max(v.x for v in allpts)
y0, y1 = min(-v.y for v in allpts), max(-v.y for v in allpts)
m = 2.0
vb = (x0 - m, y0 - m, x1 - x0 + 2 * m, y1 - y0 + 2 * m)
s = ['<?xml version="1.0" encoding="UTF-8"?>',
     '<svg xmlns="http://www.w3.org/2000/svg" width="%.3fmm" height="%.3fmm" viewBox="%.3f %.3f %.3f %.3f">' % (vb[2], vb[3], *vb),
     '<g id="outline_not_printed" fill="none" stroke="#FF0000" stroke-width="0.1">']
s += ['<path d="%s"/>' % d_of([p]) for p in groups["OUTLINE"]]
s.append('</g>')
for lay in ("WHITE", "YELLOW"):
    s.append('<g id="silkscreen_%s" fill="%s" fill-rule="evenodd" stroke="none"><path d="%s"/></g>'
             % (lay.lower(), COL[lay], d_of(groups[lay])))
s.append('</svg>')
open(dst, "w").write("\n".join(s))
print(dst, {k: len(v) for k, v in groups.items()}, "size %.1f x %.1f mm" % (x1 - x0, y1 - y0))
