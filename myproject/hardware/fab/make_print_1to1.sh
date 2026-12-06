#!/bin/sh
# 1:1 paper check of a board, tiled on A4 landscape:  ./make_print_1to1.sh <name> <path/to/board.kicad_pcb>
#   -> fab/print_1to1/<name>_A4.pdf (Edge.Cuts + F.Fab with pad outlines + courtyards, black and white, a 50 mm scale bar top left).
# Print at 100 % ("actual size", no fit-to-page), check the scale bar with a ruler, tape the sheets together on the
# overlap (10 mm, the cut lines are repeated) and put the real parts on the footprints.
set -eu
N=$1; PCB="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
cd "$(dirname "$0")"
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
T=$(mktemp -d)
"$PY" - "$PCB" "$T/b.kicad_pcb" "$N" <<'PYEOF' 2>&1 | grep -v "wxApp\|stdpbase\|assert\|memory leak\|Debug:" || true
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); e = b.GetBoardEdgesBoundingBox()
x0, y0 = e.GetLeft(), e.GetTop() - pcbnew.FromMM(8)
def seg(xa, ya, xb, yb):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.F_Fab); s.SetWidth(pcbnew.FromMM(0.2))
    s.SetStart(pcbnew.VECTOR2I(xa, ya)); s.SetEnd(pcbnew.VECTOR2I(xb, yb)); b.Add(s)
L = pcbnew.FromMM(50); seg(x0, y0, x0 + L, y0)
for k in range(6): seg(x0 + k * L // 5, y0 - pcbnew.FromMM(1.5), x0 + k * L // 5, y0 + pcbnew.FromMM(1.5))
t = pcbnew.PCB_TEXT(b); t.SetText("%s  1:1  scale bar = 50 mm" % sys.argv[3]); t.SetLayer(pcbnew.F_Fab)
t.SetPosition(pcbnew.VECTOR2I(x0 + L + pcbnew.FromMM(4), y0)); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
t.SetTextSize(pcbnew.VECTOR2I_MM(2.5, 2.5)); t.SetTextThickness(pcbnew.FromMM(0.3)); b.Add(t)
b.Save(sys.argv[2])
sys.path.insert(0, "..")
from boardlib import set_paper
set_paper(sys.argv[2], "A0")
print("bbox_mm %.3f %.3f %.3f %.3f" % (e.GetLeft() / 1e6, (e.GetTop() - pcbnew.FromMM(12)) / 1e6, e.GetRight() / 1e6, e.GetBottom() / 1e6))
PYEOF
"$PY" -c "
import pcbnew,sys;b=pcbnew.LoadBoard('$T/b.kicad_pcb');e=b.GetBoardEdgesBoundingBox()
print(e.GetLeft()/1e6, (e.GetTop()/1e6)-12, e.GetRight()/1e6, e.GetBottom()/1e6)" 2>/dev/null | tail -1 > "$T/bbox"
kicad-cli pcb export pdf --mode-single --layers Edge.Cuts,F.Fab,F.Courtyard --black-and-white --drill-shape-opt 2 \
  --sp -o "$T/full.pdf" "$T/b.kicad_pcb" > /dev/null
mkdir -p print_1to1
/tmp/pdfenv/bin/python -I - "$T/full.pdf" "$T/bbox" "print_1to1/${N}_A4.pdf" <<'PYEOF'
import sys, copy, pypdf
src = pypdf.PdfReader(sys.argv[1]).pages[0]
x0, y0, x1, y1 = [float(v) for v in open(sys.argv[2]).read().split()]
x0 -= 5; y0 -= 5; x1 += 5; y1 += 5
pt = 72 / 25.4; PH = float(src.mediabox.height)
TW, TH, OV = 277.0, 190.0, 10.0                       # A4 landscape minus 10 mm margins, 10 mm overlap
w = pypdf.PdfWriter()
cols = max(1, -(-(x1 - x0 - OV) // (TW - OV))); rows = max(1, -(-(y1 - y0 - OV) // (TH - OV)))
for r in range(int(rows)):
    for c in range(int(cols)):
        tx, ty = x0 + c * (TW - OV), y0 + r * (TH - OV)
        p = w.add_page(copy.copy(src))
        llx, urx = (tx - 10) * pt, (tx + TW + 10) * pt                     # page = tile + 10 mm white margin
        ury, lly = PH - (ty - 10) * pt, PH - (ty + TH + 10) * pt
        for box in (p.mediabox, p.cropbox):
            box.lower_left = (llx, lly); box.upper_right = (urx, ury)
w.write(sys.argv[3]); print("%s: %d x %d A4 pages" % (sys.argv[3], cols, rows))
PYEOF
rm -rf "$T"
