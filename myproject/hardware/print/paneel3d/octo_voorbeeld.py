# Preview of a sheen motif on the PLA panel (SVG): panel, cut-outs, caps/knobs that cover it, legends, hidden bands.
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
G = os.path.join(HERE, "gen_paneel3d.py")
src = open(G).read().replace("json.dump(", "_nodump(")
ns = {"__file__": G, "_nodump": lambda *a, **k: None}
_argv = sys.argv; sys.argv = ["gen", "pla"]
exec(compile(src, G, "exec"), ns)
sys.argv = _argv
import octo_motief as om
BMP = os.path.join(HERE, "octo_ref.bmp")
S = 3.4
X0, X1, Y0, Y1 = ns["X0"], ns["X1"], ns["Y0"], ns["Y1"]
TS = ns["TXT_SCALE"]
def keepout():
    k = []
    for n in "LMR":
        for txt, x, y, h in ns["LEG"][n]:
            hh = h * TS; w = len(txt) * hh * 0.62 if txt != "OCTOPUS SEQUENCER" else 50.3
            k.append((x - w / 2 - 1.0, y - hh / 2 - 1.0, x + w / 2 + 1.0, y + hh / 2 + 1.0))
    FY = ns["FY"]; LX = ns["LXc"]
    k.append((LX[0] - 5, FY - 3, LX[4] + 5, FY + 3))     # transport symbols
    return k
def panel_svg(loops, title, fn):
    W, H = (X1 - X0) * S + 40, (Y1 - Y0) * S + 90
    tx = lambda x: 20 + (x - X0) * S; ty = lambda y: 60 + (y - Y0) * S
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Helvetica">' % (W, H),
         '<rect width="100%" height="100%" fill="#e9ecef"/>',
         '<text x="20" y="34" font-size="22" font-weight="bold">%s</text>' % title,
         '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="#161616"/>' % (tx(X0), ty(Y0), (X1 - X0) * S, (Y1 - Y0) * S, ns["CORNER"] * S)]
    d = " ".join("M" + " L".join("%.1f,%.1f" % (tx(x), ty(y)) for x, y in l) + " Z" for l in loops)
    o.append('<clipPath id="pc"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f"/></clipPath>' % (tx(X0), ty(Y0), (X1 - X0) * S, (Y1 - Y0) * S, ns["CORNER"] * S))
    o.append('<path d="%s" fill="#5a5a66" fill-rule="evenodd" clip-path="url(#pc)"/>' % d)          # sheen (exaggerated)
    for cx, cy, w, h in ns["CUTS"]:
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="#e9ecef"/>' % (tx(cx - w / 2), ty(cy - h / 2), w * S, h * S))
    # caps / knobs that cover the panel (keys 18 mm in the row cut-outs, encoder knobs 17 mm, datawheel skirt 35 mm)
    for d_ in range(4):
        for y in ns["ROWS"]:
            for x in ns["CX"][4 * d_:4 * d_ + 4]:
                o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="#2b2b2b" stroke="#444"/>' % (tx(x - 9), ty(y - 9), 18 * S, 18 * S))
    for x in ns["LXc"]:
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="#2b2b2b" stroke="#444"/>' % (tx(x - 9), ty(ns["TR_Y"] - 9), 18 * S, 18 * S))
    for x in ns["CX"]:
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#2b2b2b" stroke="#555"/>' % (tx(x), ty(ns["ENC_Y"]), 8.5 * S))
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#2b2b2b" stroke="#555"/>' % (tx(ns["DW"][0]), ty(ns["DW"][1]), 17.5 * S))
    for n in "LMR":
        for txt, x, y, h in ns["LEG"][n]:
            o.append('<text x="%.1f" y="%.1f" fill="#f2f2f2" font-size="%.1f" text-anchor="middle" font-family="Avenir Next Condensed" font-weight="bold">%s</text>' % (tx(x), ty(y + h * TS / 2), h * TS * S * 1.35, txt.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")))
    # hidden bands: cap strip lip (top 4.8), rail lip (bottom 8), cheek slots (3 mm each side)
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#000" opacity="0.55"/>' % (tx(X0), ty(Y0), (X1 - X0) * S, 4.8 * S))
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#000" opacity="0.55"/>' % (tx(X0), ty(Y1 - 8), (X1 - X0) * S, 8 * S))
    for xa in (X0, X1 - 3):
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#000" opacity="0.55"/>' % (tx(xa), ty(Y0), 3 * S, (Y1 - Y0) * S))
    o.append("</svg>")
    open(fn, "w").write("\n".join(o))
if __name__ == "__main__":
  opts = [("A", "lines", 382, 72, 140, 0, "A: groot (14 cm), lijnwerk, rechterhelft achter OLED 3+4"),
          ("B", "lines", 250, 72, 230, -90, "B: liggend (23 cm), lijnwerk, midden over OLED 2+3"),
          ("C", "silhouette", 19, 28, 44, 0, "C: klein silhouet linksboven naast het datawheel")]
  for tag, mode, cx, cy, h, rot, title in opts:
      loops, sc = om.motif(BMP, mode, cx, cy, h, rot, keepout())
      panel_svg(loops, title, "/tmp/octo_ref/prev_%s.svg" % tag)
      print(tag, len(loops), "loops, %.3f mm/px" % sc)
