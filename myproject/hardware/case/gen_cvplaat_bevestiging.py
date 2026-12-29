# Drawing: how the printed CV plate is fixed (section through one boss + top view). Numbers from gen_solidcraft.py.
import json
L = json.load(open("/Users/nielsvanvught/dev/mios32/.claude/worktrees/ledtest/myproject/hardware/case/cvplaat_layout.json"))
S = 22.0                                   # px per mm in the section
o = []
def a(s): o.append(s)
W, H = 1500, 1100
a('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Helvetica, Arial" font-size="17">' % (W, H))
a('<rect width="100%" height="100%" fill="#fff"/>')
a('<text x="30" y="42" font-size="28" font-weight="bold">CV-plaat (geprint): zo zit hij vast</text>')
a('<text x="30" y="70" fill="#555">Doorsnede door één nokje (4 stuks: 2 aan elk uiteinde). Maten in mm, schaal ca. 22:1.</text>')
# section coordinates: u (mm, horizontal, 0 = boss axis), z (mm, 0 = top of the case = top of the CV plate)
OX, OY = 640, 200
X = lambda u: OX + u * S
Y = lambda z: OY - z * S
def rect(u0, z0, u1, z1, fill, stroke="#000", sw=1.5, extra=""):
    a('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="%s" %s/>' % (X(u0), Y(z1), (u1 - u0) * S, (z1 - z0) * S, fill, stroke, sw, extra))
def label(x, y, t, anchor="start", col="#000", size=17, bold=False):
    a('<text x="%.1f" y="%.1f" text-anchor="%s" fill="%s" font-size="%d"%s>%s</text>' % (x, y, anchor, col, size, ' font-weight="bold"' if bold else '', t))
def arrow(x1, y1, x2, y2, col="#000"):
    a('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.5" marker-end="url(#ah)"/>' % (x1, y1, x2, y2, col))
a('<defs><marker id="ah" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="#000"/></marker>'
  '<pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#d9d9d9"/><line x1="0" y1="0" x2="0" y2="8" stroke="#9a9a9a" stroke-width="2"/></pattern></defs>')
U0, U1 = -14.0, 14.0
# case: rear block (top part of the case), rebate 2 deep, floor 4 thick (z -2 .. -6), hole d6.2 around the boss
rect(U0, -6.0, -3.1, -2.0, "url(#hatch)"); rect(3.1, -6.0, U1, -2.0, "url(#hatch)")
rect(U0, -2.0, U0 + 1.2, 0.0, "url(#hatch)")                 # rebate wall left (just to show the rim)
label(X(U0) - 10, Y(-4.0) + 6, "kast (achterblok)", "end", "#444")
label(X(U0) - 10, Y(-4.0) + 26, "bodem van de sponning 4 mm", "end", "#777", 15)
# CV plate 2 mm in the rebate (0.2 clearance at the wall)
rect(U0 + 1.4, -2.0, U1, 0.0, "#3a3d42")
label(X(U1) + 12, Y(-1.0) + 6, "CV-plaat 2 mm", "start", "#000", 17, True); label(X(U1) + 12, Y(-1.0) + 26, "ligt in de sponning,", "start", "#555", 15); label(X(U1) + 12, Y(-1.0) + 44, "gelijk met de bovenkant", "start", "#555", 15)
# labels inlay hint
rect(5.5, -0.4, 9.5, 0.0, "#f2f2f2", "#999", 1)
label(X(7.5), Y(0.0) - 10, "CV 1 (wit ingelegd)", "middle", "#666", 14)
# boss d5.6 from z -2 to -5.7, insert hole d3.0
rect(-2.8, -5.7, 2.8, -2.0, "#3a3d42")
rect(-1.6, -5.7, 1.6, -1.7, "#c9a227", "#7a5d00", 1.2)          # brass insert M2x4x3.2 (pressed flush with the boss end)
for zz in [-5.4 + 0.45 * k for k in range(9)]:
    a('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#7a5d00" stroke-width="1"/>' % (X(-1.6), Y(zz), X(1.6), Y(zz + 0.2)))
# M3 washer (d7, 0.5 thick) against the underside of the case, M2 x 5 screw
rect(-3.5, -6.5, 3.5, -6.0, "#bfc5cc", "#555")
rect(-1.0, -6.5, 1.0, -1.5, "#8d949c", "#444", 1.2)           # shank M2 x 5
rect(-1.9, -8.1, 1.9, -6.5, "#8d949c", "#444", 1.2)           # head (cylinder M2: d3.8 x 1.6)
# callouts
arrow(X(-9.5), Y(-9.6), X(-1.2), Y(-3.8)); label(X(-9.5) - 4, Y(-9.6) + 22, "nokje Ø5,6 (zit aan de CV-plaat vast)", "end")
arrow(X(-4.6), Y(-11.2), X(-3.0), Y(-4.5)); label(X(-4.6) - 4, Y(-11.2) + 22, "gat in de kast Ø6,2 (0,3 mm speling)", "end")
arrow(X(9.0), Y(-9.8), X(1.4), Y(-3.4)); label(X(9.0) + 4, Y(-9.8) + 22, "M2-insert (M2×4×3,2) in het nokje")
arrow(X(9.0), Y(-11.6), X(3.0), Y(-6.3)); label(X(9.0) + 4, Y(-11.6) + 22, "M3-ring Ø7 (groter dan het gat Ø6,2)")
arrow(X(9.0), Y(-13.4), X(1.9), Y(-7.6)); label(X(9.0) + 4, Y(-13.4) + 22, "M2 × 5 schroef, van ONDEREN erin draaien")
# 0.3 gap note
a('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c00" stroke-width="1.2" stroke-dasharray="4 3"/>' % (X(-6), Y(-6.0), X(-3.6), Y(-6.0)))
label(X(-6.2), Y(-6.0) + 22, "nokje stopt 0,3 mm boven de onderkant,", "end", "#c00", 14); label(X(-6.2), Y(-6.0) + 40, "zodat de ring tegen de kast trekt", "end", "#c00", 14)
# pull arrow
a('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#1a7f37" stroke-width="4" marker-end="url(#ah)"/>' % (X(11.5), Y(1.8), X(11.5), Y(-0.2)))
label(X(11.5) + 10, Y(1.4), "schroef aandraaien = plaat wordt in de sponning getrokken", "start", "#1a7f37", 16, True)
label(X(0), Y(-15.6), "↑ schroevendraaier van onderen (vanuit de kast, met het bovendeel eruit)", "middle", "#000", 16, True)

# ---- top view ----
TY = 640
label(30, TY - 20, "Bovenaanzicht CV-plaat (2 helften) — waar de 4 nokjes zitten", "start", "#000", 22, True)
sx0, sy0, sx1, sy1 = L["strip"]; seam = L["seam_x"]
k = (W - 140) / (sx1 - sx0)
TX = lambda x: 70 + (x - sx0) * k
TYy = lambda y: TY + 40 + (sy1 - y) * k            # rear edge at the top
a('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#3a3d42" stroke="#000"/>' % (TX(sx0), TYy(sy1), (sx1 - sx0) * k, (sy1 - sy0) * k))
a('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#fff" stroke-width="2" stroke-dasharray="6 4"/>' % (TX(seam + 3), TYy(sy1), TX(seam + 3), TYy(sy0)))
label(TX(seam + 3), TYy(sy0) + 22, "naad (overlap 6 mm, geen schroef)", "middle", "#555", 14)
for i, x in enumerate(L["gp_x"]):
    a('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#111" stroke="#aaa"/>' % (TX(x), TYy(L["jack_y"]), 3.1 * k))
    a('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#111" stroke="#777"/>' % (TX(x), TYy(L["led_y"]), 1.55 * k))
    a('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#eee" font-size="11">%s</text>' % (TX(x), TYy(L["jack_y"] + 9.0) + 4, ("CV %d" if i % 2 == 0 else "GATE %d") % (i // 2 + 1)))
for x in L["switch_x"]:
    a('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#111" stroke="#777"/>' % (TX(x - 2.3), TYy(L["led_y"] + 2.1), 4.6 * k, 4.2 * k))
for x, y in L["screws"]:
    a('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#ff9f1a" stroke-width="3" stroke-dasharray="3 2"/>' % (TX(x), TYy(y), 2.8 * k))
label(TX(sx0), TYy(sy0) + 22, "← 2 nokjes", "start", "#ff9f1a", 15, True)
label(TX(sx1), TYy(sy1) - 8, "2 nokjes →", "end", "#ff9f1a", 15, True)
label(TX(sx0), TYy(sy1) - 8, "achterkant (kant van de achterwand)", "start", "#777", 14)
label(TX(sx1), TYy(sy0) + 22, "voorkant (kant van het paneel)", "end", "#777", 14)

# ---- steps ----
SY = 890
label(30, SY, "Volgorde", "start", "#000", 22, True)
steps = ["1. Inserts M2×4×3,2 in de 4 nokjes drukken (gelijk met het eind van het nokje).",
         "2. Bovendeel (paneel + key-printen) uit de kast halen: dan kom je onder het achterblok.",
         "3. Beide CV-helften in de sponning leggen; de nokjes vallen in de gaten Ø6,2 (eerst de linker, dan de rechter met de overlap erover).",
         "4. Van onderen per nokje: M3-ring + M2×5 erin draaien tot de plaat strak in de sponning ligt (niet te hard: plastic).",
         "5. Pas daarna het jackboard: van voren onder het achterblok schuiven, recht omhoog, jackmoertjes erop — die klemmen het midden (de naad)."]
for i, t in enumerate(steps):
    label(30, SY + 32 + i * 28, t, "start", "#000", 17)
a('</svg>')
open("/Users/nielsvanvught/dev/mios32/.claude/worktrees/ledtest/myproject/hardware/case/cvplaat_bevestiging.svg", "w").write("\n".join(o))
print("ok")
