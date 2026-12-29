# measuring drawing: everything from the top of the switch plate (= 0), side section through one column
S = 30.0; W, H = 1600, 1180
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Helvetica" font-size="17"><rect width="100%%" height="100%%" fill="#fff"/>' % (W, H)]
o.append('<defs><marker id="a" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="#c62828"/></marker>'
         '<marker id="b" markerWidth="10" markerHeight="8" refX="1" refY="4" orient="auto"><path d="M10,0 L0,4 L10,8 z" fill="#c62828"/></marker></defs>')
o.append('<text x="30" y="44" font-size="28" font-weight="bold">Nameten: alles vanaf de BOVENKANT VAN DE SCHAKELPLAAT (= 0)</text>')
o.append('<text x="30" y="72" fill="#555">Zijaanzicht door één kolom (achterkant links, encoders rechts). Hoogtes 2,5x overdreven. Paneel eraf. Boven 0 = plus, onder 0 = min.</text>')
X = lambda y: 90 + (y + 4) * 15.5
Z0 = 430
Z = lambda z: Z0 - z * 38.0
def r(y0, y1, z0, z1, f, st="#000", dash=""):
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="1.2" %s/>' % (X(y0), Z(z1), X(y1) - X(y0), Z(z0) - Z(z1), f, st, dash))
def t(x, y, s, col="#000", size=16, anchor="start", bold=False):
    o.append('<text x="%.1f" y="%.1f" fill="%s" font-size="%d" text-anchor="%s"%s>%s</text>' % (x, y, col, size, anchor, ' font-weight="bold"' if bold else '', s))
OY0, OY1 = 3.16, 47.16; BZ0, BZ1 = 10.96, 40.56; ENC = 54.38; YN = 61.18
# column PCB, switch plate, OLED, encoder, standoff to the panel, panel (dashed, removed)
r(-3, 88, -6.6, -5.0, "#2e7d32"); t(X(70), Z(-5.9) + 6, "kolomprint", "#fff")
r(YN, 88, -1.5, 0.0, "#777"); t(X(66), Z(-0.75) + 6, "schakelplaat", "#fff")
r(OY0, OY1, -1.2, 0.4, "#1b5e20"); t(X(20), Z(-0.4) + 6, "OLED-printplaat", "#fff", 15)
r(BZ0, BZ1, 0.4, 2.8, "#90a4ae"); t(X(22), Z(1.6) + 6, "bezel + glas", "#000", 15)
for yh in (OY0 + 3.0, OY0 + 41.0): r(yh - 2.25, yh + 2.25, 0.4, 2.9, "#bdbdbd")
r(OY0 + 1.2, OY0 + 3.8, 0.4, 1.9, "#ffb300"); r(BZ1 + 1.0, BZ1 + 2.0, 0.4, 1.0, "#6d4c41")
r(ENC - 6, ENC + 6, -5.0, -0.5, "#795548"); r(ENC - 3.5, ENC + 3.5, -0.5, 6.4, "#a1887f"); t(X(ENC - 5), Z(-3.0), "encoder", "#fff", 15)
for yy in (OY0 - 2.6, OY0 + 5.6):    # spacers under the OLED corners (drawn at the heads)
    pass
r(80, 84.2, 0.0, 5.0, "#cfd8dc"); t(X(84.6), Z(3.0), "busje plaat→paneel", "#555", 14)
r(-3, 88, 5.0, 6.6, "none", "#999", 'stroke-dasharray="8 5"'); t(X(-2.5), Z(6.6) - 8, "frontpaneel (eraf bij het meten)", "#999", 15)
# zero line
o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c62828" stroke-width="2.5" stroke-dasharray="14 6"/>' % (X(-4), Z(0), X(90), Z(0)))
t(X(88), Z(0) - 10, "0 = bovenkant schakelplaat", "#c62828", 17, "end", True)
def dim(y, ztop, n, txt, side=1, ztxt=None):
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c62828" stroke-width="2" marker-end="url(#a)" marker-start="url(#b)"/>' % (X(y), Z(0), X(y), Z(ztop)))
    zt = (ztop / 2) if ztxt is None else ztxt
    o.append('<circle cx="%.1f" cy="%.1f" r="14" fill="#c62828"/>' % (X(y) + 22 * side, Z(zt)))
    t(X(y) + 22 * side, Z(zt) + 6, str(n), "#fff", 17, "middle", True)
dim(82.1, 5.0, 1, "")
dim(27.0, 2.8, 2, "")
dim(9.7, 0.4, 3, "", 1, 1.2)
dim(OY0 + 41.0, 2.9, 4, "", 1, 3.6)
dim(OY0 + 2.5, 1.9, 5, "", -1, 2.6)
dim(ENC + 4.6, -0.5, 6, "", 1, -1.6)
dim(BZ1 + 1.5, 1.0, 7, "", -1, 3.4)
o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#1565c0" stroke-width="2" marker-end="url(#a)" marker-start="url(#b)"/>' % (X(75), Z(-5.0), X(75), Z(0)))
o.append('<circle cx="%.1f" cy="%.1f" r="14" fill="#1565c0"/>' % (X(75) + 22, Z(-2.5))); t(X(75) + 22, Z(-2.5) + 6, "8", "#fff", 17, "middle", True)
# table
TY = 760
t(30, TY, "Wat meten (getal = hoe hoog boven de schakelplaat; min = eronder)", "#000", 21, "start", True)
rows = [("1", "Onderkant frontpaneel = lengte busje plaat → paneel", "+5,0"),
        ("2", "Bovenkant OLED (bezel / glas)", "+2,8"),
        ("3", "Bovenkant OLED-printplaat, naast de bezel", "+0,4"),
        ("4", "Bovenkant schroefkoppen op de OLED", "+2,9"),
        ("5", "Hoogste headerpin / soldeerpunt op de OLED", "+1,9"),
        ("6", "Bovenkant encoderblokje (min: onder de schakelplaat)", "−0,5"),
        ("7", "Hoogste ander onderdeeltje op de OLED-print buiten de bezel", "?"),
        ("8", "Controle: schakelplaat boven de kolomprint (blauw)", "5,0")]
t(80, TY + 36, "nr", "#555", 15, "start", True); t(130, TY + 36, "wat", "#555", 15, "start", True); t(900, TY + 36, "verwacht", "#555", 15, "start", True); t(1010, TY + 36, "jouw maat", "#555", 15, "start", True)
for i, (n, w, v) in enumerate(rows):
    y = TY + 66 + i * 34
    o.append('<circle cx="92" cy="%d" r="13" fill="%s"/>' % (y - 6, "#1565c0" if n == "8" else "#c62828")); t(92, y, n, "#fff", 15, "middle", True)
    t(130, y, w); t(900, y, v); o.append('<line x1="1010" y1="%d" x2="1180" y2="%d" stroke="#999"/>' % (y + 4, y + 4))
# method inset
IX, IY = 1250, 800
t(IX, IY - 40, "Zo meet je het", "#000", 19, "start", True)
o.append('<rect x="%d" y="%d" width="300" height="12" fill="#b0bec5" stroke="#000"/>' % (IX, IY))
t(IX + 150, IY - 8, "stalen liniaal plat op het onderdeel", "#333", 13, "middle")
o.append('<rect x="%d" y="%d" width="90" height="50" fill="#90a4ae" stroke="#000"/>' % (IX + 10, IY + 12)); t(IX + 55, IY + 44, "onderdeel", "#000", 13, "middle")
o.append('<rect x="%d" y="%d" width="300" height="16" fill="#777" stroke="#000"/>' % (IX, IY + 120)); t(IX + 150, IY + 154, "schakelplaat", "#000", 13, "middle")
o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#c62828" stroke-width="3"/>' % (IX + 240, IY + 12, IX + 240, IY + 120))
t(IX + 250, IY + 70, "diepte-pen", "#c62828", 13)
t(IX + 250, IY + 88, "schuifmaat", "#c62828", 13)
t(IX, IY + 190, "Liniaal recht houden. Meet bij 2 OLED's", "#333", 14)
t(IX, IY + 210, "(bv. de eerste en de laatste).", "#333", 14)
o.append('</svg>')
open("/Users/nielsvanvught/dev/mios32/.claude/worktrees/ledtest/myproject/hardware/print/lichtplaat_nameten.svg", "w").write("\n".join(o))
