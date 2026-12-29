# section drawings of light frame v3 at the OLEDs (frame coords: y panel-down, z up; case z = frame z + 5)
S = 9.0; W, H = 1500, 1120
BOARD_Y = 50 / (62 / 19.05) + 19.18 + 12.62 - 44.0
OY0, OY1 = BOARD_Y, BOARD_Y + 44.0; BZ0, BZ1 = OY1 - 36.2, OY1 - 6.6
WIN = (24.95 + 1.5 - 12.3, 24.95 + 1.5 + 12.3); HDR = OY0 + 2.5
STRIP1, BAND0, YN = OY0 - 0.5, OY1 + 0.45, 177 / (62 / 19.05) + 6.8
ENC = 177 / (62 / 19.05)
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Helvetica" font-size="15"><rect width="100%%" height="100%%" fill="#fff"/>' % (W, H)]
def view(oy, title, cut_head):
    X = lambda y: 110 + (y + 7) * S * 1.9
    Z = lambda z: oy - z * S * 3.2
    def r(y0, y1, z0, z1, f, st="#000", op=1):
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="1" opacity="%s"/>' % (X(y0), Z(z1), X(y1) - X(y0), Z(z0) - Z(z1), f, st, op))
    o.append('<text x="30" y="%d" font-size="20" font-weight="bold">%s</text>' % (oy - 235, title))
    # panel, switch plate (none here), column PCB
    r(-2, 24.95 + 1.5 - 12, 5.0, 6.6, "#555"); r(24.95 + 1.5 + 12, 70, 5.0, 6.6, "#555"); o.append('<text x="%.0f" y="%.0f" fill="#fff">front paneel</text>' % (X(52), Z(5.5)))
    r(-2, 70, -6.6, -5.0, "#2e7d32"); o.append('<text x="%.0f" y="%.0f" fill="#fff">kolomprint</text>' % (X(52), Z(-6.2)))
    r(OY0, OY1, -0.5, 1.1, "#1b5e20"); o.append('<text x="%.0f" y="%.0f" fill="#fff" font-size="13">OLED-printplaat</text>' % (X(16), Z(0.1)))
    r(BZ0, BZ1, 1.1, 3.5, "#90a4ae"); o.append('<text x="%.0f" y="%.0f" font-size="13">bezel + glas</text>' % (X(22), Z(2.0)))
    r(ENC - 6, ENC + 6, -5.0, -0.5, "#795548"); r(ENC - 3.5, ENC + 3.5, -0.5, 6.6, "#a1887f")
    o.append('<text x="%.0f" y="%.0f" font-size="13">encoder</text>' % (X(ENC - 4), Z(-3.2)))
    if cut_head:
        for yh in (OY0 + 3.0, OY0 + 41.0): r(yh - 2.25, yh + 2.25, 1.1, 3.6, "#9e9e9e")
        o.append('<text x="%.0f" y="%.0f" font-size="13">M2,5-kop</text>' % (X(OY0 + 0.5), Z(-1.6)))
    else:
        r(HDR - 1.27, HDR + 1.27, 1.1, 2.6, "#ffb300"); o.append('<text x="%.0f" y="%.0f" font-size="13">header</text>' % (X(HDR - 2), Z(-1.6)))
    LP = "#e65100"
    # strip + step + tongue
    r(0, STRIP1, 0, 4.9, LP); r(-1.5, 0, 0, 1.0, LP); r(-5.6, STRIP1, -1.5, 0, LP)
    # sheet with window / header slot / pockets
    segs = [(STRIP1, BAND0)]
    def cut(a, b):
        nonlocal segs
        out = []
        for s0, s1 in segs:
            if b <= s0 or a >= s1: out.append((s0, s1)); continue
            if a > s0: out.append((s0, a))
            if b < s1: out.append((b, s1))
        segs = out
    cut(*WIN)
    if not cut_head: cut(HDR - 1.7, HDR + 1.7)
    for s0, s1 in segs: r(s0, s1, 3.5, 4.9, LP)
    if cut_head:
        for yh in (OY0 + 3.0, OY0 + 41.0): r(yh - 3.0, yh + 3.0, 3.5, 3.9, "#fff", "#fff")
    r(BAND0, YN, 0, 4.9, LP); r(ENC - 4, ENC + 4, 0, 4.9, "#fff", "#fff")
    r(YN, 70, -1.5, 0, "#666")     # switch plate from YN
    o.append('<text x="%.0f" y="%.0f" font-size="13">schakelplaat</text>' % (X(YN + 0.5), Z(-1.0) + 4))
    o.append('<text x="%.0f" y="%.0f" font-size="13" fill="#444">achterstrook + tong in de kastsleuf</text>' % (X(-7), Z(-1.5) + 18))
    o.append('<text x="%.0f" y="%.0f" font-size="13" fill="#444">bovenplaat 1,4 mm ligt op de bezel</text>' % (X(14), Z(6.6) - 8))
    o.append('<text x="%.0f" y="%.0f" font-size="13" fill="#444">encoderband 4,9 mm</text>' % (X(BAND0), Z(-1.5) + 18))
view(370, "Doorsnede door het midden van een OLED (venster + headersleuf)", False)
view(890, "Doorsnede door de schroefkoppen (uitsparingen Ø6, 0,3 mm boven de kop)", True)
o.append('<text x="30" y="%d" fill="#666">Hoogte 3,2x overdreven t.o.v. de lengte. Maten uit gen_lichtplaat.py; kolomprint z = -5 .. -6,6 (lichtplaat-z 0 = bovenkant schakelplaat).</text>' % (H - 20))
o.append('</svg>')
open("/Users/nielsvanvught/dev/mios32/.claude/worktrees/ledtest/myproject/hardware/print/lichtplaat_v3_doorsnede.svg", "w").write("\n".join(o))
