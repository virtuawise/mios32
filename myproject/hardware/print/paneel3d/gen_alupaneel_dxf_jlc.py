# Silkscreen DXF in JLC form (2026-12-30, JLC chat: Dichromatic = 2 colours from their chart; put the colour IN the silkscreen
# drawing; DXF must contain the part outer contour + holes): layer AMBER -> YELLOW (JLC Silkscreen Yellow), fills in the
# print colour, a colour legend with swatches below the part. WHITE is shown as a light grey fill so it stays visible on a
# white CAD background (the legend says it prints WHITE).
#   python3 gen_alupaneel_dxf_jlc.py in_gevuld.dxf out_jlc.dxf
import sys, ezdxf
from ezdxf import bbox
from ezdxf.enums import TextEntityAlignment
src, dst = sys.argv[1], sys.argv[2]
d = ezdxf.readfile(src); msp = d.modelspace()
if "YELLOW" not in d.layers:
    d.layers.add("YELLOW", color=2).rgb = (235, 181, 26)
d.layers.get("WHITE").rgb = (210, 210, 210)
for e in list(msp):
    if e.dxf.layer == "AMBER":
        e.dxf.layer = "YELLOW"
    if e.dxftype() == "HATCH":
        e.dxf.color = 256
if "AMBER" in d.layers:
    d.layers.remove("AMBER")
b = bbox.extents(e for e in msp if e.dxf.layer == "OUTLINE")
x0, y0 = b.extmin.x, b.extmin.y - 16
d.layers.add("LEGEND", color=7)
def swatch(x, y, rgb_layer):
    h = msp.add_hatch(dxfattribs={"layer": rgb_layer}); h.set_solid_fill(color=256)
    h.paths.add_polyline_path([(x, y), (x + 6, y), (x + 6, y + 4), (x, y + 4)], is_closed=True)
    msp.add_lwpolyline([(x, y), (x + 6, y), (x + 6, y + 4), (x, y + 4)], close=True, dxfattribs={"layer": "LEGEND"})
rows = [("WHITE", "Layer WHITE = JLC Silkscreen WHITE (all text)"),
        ("YELLOW", "Layer YELLOW = JLC Silkscreen YELLOW (lines, rings, dots, logo slashes)"),
        (None, "Layer OUTLINE = part contour and holes (reference, NOT printed). Base: powder coat BLACK matte. 1:1, mm.")]
for k, (lay, txt) in enumerate(rows):
    y = y0 - 7 * k
    if lay: swatch(x0, y - 2, lay)
    msp.add_text(txt, height=3.0, dxfattribs={"layer": "LEGEND"}).set_placement((x0 + (9 if lay else 0), y), align=TextEntityAlignment.MIDDLE_LEFT)
msp.add_text("SILKSCREEN 2 COLOURS (Dichromatic): WHITE + YELLOW", height=3.5, dxfattribs={"layer": "LEGEND"}).set_placement((x0, y0 + 6), align=TextEntityAlignment.MIDDLE_LEFT)
d.saveas(dst)
print("ok", dst)
