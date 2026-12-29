# top view of the rear corner where the left block meets the OLED zone (panel coords, mm; rear at the TOP of the drawing)
S = 38.0; X0, X1, Y0, Y1 = 92.0, 116.0, -4.5, 8.5
W, H = (X1 - X0) * S + 360, (Y1 - Y0) * S + 220 + 470
X = lambda x: 40 + (x - X0) * S
Y = lambda y: 90 + (y - Y0) * S
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Helvetica" font-size="15"><rect width="100%%" height="100%%" fill="#fff"/>' % (W, H)]
def r(x0, y0, x1, y1, fill, stroke="#000", op=1.0, dash=""):
    x0, x1 = max(x0, X0), min(x1, X1); y0, y1 = max(y0, Y0), min(y1, Y1)
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="%.2f" stroke="%s" stroke-width="1.5" %s/>' % (X(x0), Y(y0), X(x1) - X(x0), Y(y1) - Y(y0), fill, op, stroke, dash))
def t(x, y, s, col="#000", size=15, anchor="start", bold=False):
    o.append('<text x="%.1f" y="%.1f" fill="%s" font-size="%d" text-anchor="%s"%s>%s</text>' % (x, y, col, size, anchor, ' font-weight="bold"' if bold else '', s))
o.append('<text x="30" y="36" font-size="24" font-weight="bold">Achterkant, overgang linkerdeel / OLED-deel (bovenaanzicht)</text>')
o.append('<text x="30" y="62" fill="#555">Achterkant van de kast boven. Maten in mm (paneelcoördinaten). Schaal ca. 38:1.</text>')
# case shelves (seen through everything): low left, high right; front edge of the shelves at panel y 2.51
r(X0, Y0, 103.15, 2.51, "#9e9e9e", "#555", 0.35, 'stroke-dasharray="6 4"')
r(103.15, Y0, X1, 2.51, "#616161", "#333", 0.35, 'stroke-dasharray="6 4"')
# switch plate (left of the notch at x 103), rear edge at y -2
r(X0, -2.0, 103.0, Y1, "#1565c0", "#0d47a1", 0.55)
# light frame: left part (on the plate) rear edge y 0, OLED strip from x 102, step from x 103.3 to y -1.79
r(X0, 0.0, 103.0, Y1, "#e65100", "#bf360c", 0.55)
r(102.0, 0.0, X1, 2.66, "#e65100", "#bf360c", 0.85)
r(103.3, -1.79, X1, 0.0, "#ff9800", "#e65100", 0.95)
# OLED 1 PCB (left edge 104.1, top edge y 3.16)
r(104.1, 3.16, X1, Y1, "#2e7d32", "#1b5e20", 0.6)
# markers
for x, lbl, col in ((103.0, "103,0 einde schakelplaat", "#0d47a1"), (103.15, "103,15 begin hoge steunrand", "#333"), (103.3, "103,3 begin opstap", "#e65100")):
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.2" stroke-dasharray="3 3"/>' % (X(x), Y(Y0) - 6, X(x), Y(Y1) + 6, col))
t(X(103.0) - 6, Y(Y0) - 14, "103,0", "#0d47a1", 13, "end"); t(X(103.15), Y(Y0) - 32, "103,15", "#333", 13, "middle"); t(X(103.3) + 6, Y(Y0) - 14, "103,3", "#e65100", 13)
# labels inside
t(X(94), Y(-3.4), "lage steunrand (kast) – onder de schakelplaat", "#333", 14)
t(X(105), Y(-3.4), "hoge steunrand (kast) – onder de lichtplaat", "#fff", 14)
t(X(94), Y(-1.0), "schakelplaat (2 mm achter de paneelrand)", "#fff", 15, bold=True)
t(X(94), Y(1.6), "lichtplaat linkerdeel (op de schakelplaat)", "#fff", 14)
t(X(105), Y(-0.75), "opstap lichtplaat – het hoekje (1,8 mm)", "#000", 15, bold=True)
t(X(105), Y(1.6), "achterstrook lichtplaat (2,7 mm)", "#fff", 14)
t(X(105), Y(6.0), "OLED 1 (printplaat)", "#fff", 15)
t(X(94), Y(6.0), "lichtplaat op de schakelplaat (linker print daaronder)", "#fff", 14)
# axis notes
o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="2"/>' % (X(X0), Y(0), X(X1), Y(0)))
t(X(X1) + 8, Y(0) + 5, "paneelrand (y 0)", "#000", 13)
t(X(X1) + 8, Y(-2.0) + 5, "schakelplaat tot y -2", "#0d47a1", 13)
t(X(X1) + 8, Y(-1.79) + 22, "opstap tot y -1,8", "#e65100", 13)
t(X(X1) + 8, Y(2.51) + 5, "voorrand steunranden (y 2,5)", "#333", 13)
t(X(X1) + 8, Y(3.16) + 22, "OLED-print begint (y 3,2)", "#1b5e20", 13)
# ---- two side sections (y across, z up), left: through the left block, right: through the OLED zone ----
SZ = 30.0
def side(ox, oy, title, left):
    XX = lambda y: ox + (y + 4.5) * SZ          # y -4.5 .. 6 (rear left)
    ZZ = lambda z: oy - z * SZ
    def rr(y0, y1, z0, z1, fill, stroke="#000"):
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="1.2"/>' % (XX(y0), ZZ(z1), XX(y1) - XX(y0), ZZ(z0) - ZZ(z1), fill, stroke))
    o.append('<text x="%.1f" y="%.1f" font-size="17" font-weight="bold">%s</text>' % (ox, oy - 7.0 * SZ, title))
    rr(-2.0, 6.0, 5.0, 6.6, "#555")                                 # panel
    rr(-4.5, -0.2, 2.0, 5.0, "#9e9e9e")                             # case ledge (richel) under the panel edge
    if left:
        rr(-4.5, 2.5, -3.6, -1.65, "#bdbdbd")                       # low shelf
        rr(-2.0, 6.0, -1.5, 0.0, "#1565c0")                         # switch plate
        rr(0.0, 6.0, 0.0, 4.9, "#e65100")                           # light frame on the plate
        o.append('<text x="%.1f" y="%.1f" font-size="13" fill="#0d47a1">schakelplaat rust op de lage steunrand (0,15)</text>' % (XX(-4.4), ZZ(-4.4)))
    else:
        rr(-4.5, 2.5, -2.1, -0.15, "#757575")                       # high shelf
        rr(0.0, 2.66, 0.0, 4.9, "#e65100"); rr(2.66, 6.0, 1.9, 4.9, "#e65100")   # strip + sheet
        rr(-0.74, 0.0, 0.0, 1.85, "#ff9800"); rr(-1.79, -0.74, 0.0, 0.8, "#ff9800")   # step (2 treads)
        rr(3.2, 6.0, -2.1, -0.5, "#2e7d32")                         # OLED PCB
        o.append('<text x="%.1f" y="%.1f" font-size="13" fill="#e65100">lichtplaat (strook + opstap) rust op de hoge steunrand (0,15)</text>' % (XX(-4.4), ZZ(-3.0)))
    o.append('<text x="%.1f" y="%.1f" font-size="12" fill="#555">paneel</text>' % (XX(3.0), ZZ(6.0) + 4))
    o.append('<text x="%.1f" y="%.1f" font-size="12" fill="#333">richel</text>' % (XX(-4.3), ZZ(3.5)))
side(40, H - 200, "Zijaanzicht linkerdeel (x &lt; 103)", True)
side(40 + 16 * SZ + 60, H - 200, "Zijaanzicht OLED-deel (x &gt; 103)", False)
t(30, H - 40, "Tussen schakelplaat, hoge steunrand en opstap zit steeds 0,15 mm: ze passen naast elkaar zonder te raken.", "#000", 16, bold=True)
t(30, H - 16, "De opstap rust op de hoge steunrand en schuift onder de richel (0,15); de schakelplaat rust links op de lage steunrand (0,15).", "#555", 14)
o.append('</svg>')
open("/Users/nielsvanvught/dev/mios32/.claude/worktrees/ledtest/myproject/hardware/case/kast_v2_overgang_bovenaanzicht.svg", "w").write("\n".join(o))
print(W, H)
