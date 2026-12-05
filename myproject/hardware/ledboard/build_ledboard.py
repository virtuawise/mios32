# LED boards for the FIRST batch of column / left PCBs (their SK6812MINI-E footprints were on F.Cu: lens pointing down).
# A thin board screwed flat against the BOTTOM of the key PCB (gap 0-0.5 mm), sharing the M1.6 stack screws. Its LEDs are
# reverse-mounted on its own bottom side, lens up; the light goes up through its own cut-out and the (empty) cut-out of the
# key PCB into the switch. Clearance holes for everything that sticks out of the key PCB (MX pins + solder, post, pegs).
# Top layer = VLED plane (touches the key PCB's solder mask, nothing else), bottom layer = GND plane + data chain, all parts on
# the bottom. Run:  <KiCad python> build_ledboard.py  -> ledcol.kicad_pcb, ledleft.kicad_pcb
import os, sys, json, pcbnew
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, ".."))
from boardlib import Board, OX, OY

TW = 0.3                                     # data track width

def mx_clearance(B, ref, cx, cy):
    """NPTH holes under one MX switch (centre cx, cy in board coords): pin 1 (+2.54,-5.08), pin 2 (-3.81,-2.54) merged with the
    left peg (-5.08,0) into one slot, post (0,0), right peg (+5.08,0). Pins: 2.2 mm pad + solder -> 3.4 mm hole."""
    f = pcbnew.FOOTPRINT(B.b); f.SetReference(ref); f.SetValue("MX clearance"); f.Reference().SetVisible(False)
    f.Value().SetVisible(False); B.b.Add(f); f.SetPosition(pcbnew.VECTOR2I_MM(OX + cx, OY + cy))
    def hole(x, y, dx, dy=None, rot=0.0):
        p = pcbnew.PAD(f); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
        p.SetShape(pcbnew.PAD_SHAPE_OVAL if dy else pcbnew.PAD_SHAPE_CIRCLE)
        p.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG if dy else pcbnew.PAD_DRILL_SHAPE_CIRCLE)
        sz = pcbnew.VECTOR2I_MM(dx, dy or dx); p.SetSize(sz); p.SetDrillSize(sz)
        p.SetLayerSet(p.UnplatedHoleMask()); p.SetPosition(pcbnew.VECTOR2I_MM(OX + cx + x, OY + cy + y))
        p.SetOrientationDegrees(rot); f.Add(p)
    import math
    hole(2.54, -5.08, 3.4)
    hole(0, 0, 4.6)
    hole(5.08, 0, 2.4)
    ax, ay, bx, by = -5.08, 0.0, -3.81, -2.54                     # slot peg -> pin 2
    L = math.hypot(bx - ax, by - ay)
    hole((ax + bx) / 2, (ay + by) / 2, L + 3.4, 3.4, rot=-math.degrees(math.atan2(by - ay, bx - ax)))

def track(B, pts, net, layer=pcbnew.B_Cu, w=TW):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(B.b); t.SetStart(pcbnew.VECTOR2I_MM(OX + x1, OY + y1)); t.SetEnd(pcbnew.VECTOR2I_MM(OX + x2, OY + y2))
        t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(B.net(net)); B.b.Add(t)

def via(B, x, y, net, from_=None):
    v = pcbnew.PCB_VIA(B.b); v.SetPosition(pcbnew.VECTOR2I_MM(OX + x, OY + y)); v.SetWidth(pcbnew.FromMM(0.7))
    v.SetDrill(pcbnew.FromMM(0.35)); v.SetNet(B.net(net)); B.b.Add(v)
    if from_:
        track(B, [from_, (x, y)], net, w=0.5)

def padpos(f, num):
    for p in f.Pads():
        if p.GetNumber() == num:
            q = p.GetPosition(); return (pcbnew.ToMM(q.x) - OX, pcbnew.ToMM(q.y) - OY)

def led(B, ref, x, y, din, dout):
    """SK6812MINI-E on the bottom (1 VDD, 2 DOUT, 3 GND, 4 DIN). Turned so DOUT is on the right, DIN on the left."""
    pn = {"1": "VLED", "2": dout, "3": "GND", "4": din}
    f = B.place("seq4oled", "LED_SK6812MINI-E_ReverseMount_Cut3.5x3.1", ref, x, y, back=True, padnets=pn, value="SK6812MINI-E")
    if padpos(f, "2")[0] < x:
        f.SetOrientationDegrees(180); f.SetPosition(pcbnew.VECTOR2I_MM(OX + x, OY + y))
    B.keepout(x, y, 2.05, 1.85)
    p1 = padpos(f, "1")
    via(B, p1[0], p1[1] + (1.3 if p1[1] > y else -1.3), "VLED", from_=p1)          # VDD -> VLED plane on top
    return f

def cap(B, ref, x, y, value="100nF", size="0603", rot=0):
    f = B.place("Capacitor_SMD", "C_%s_%sMetric" % (size, "1608" if size == "0603" else "2012"), ref, x, y, rot=rot, back=True,
                padnets={"1": "VLED", "2": "GND"}, value=value)
    f.Reference().SetLayer(pcbnew.B_Fab)                 # boardlib sets F/B Fab before the flip: put it back on B.Fab
    p1 = padpos(f, "1")
    vx, vy = (p1[0] - 1.2, p1[1]) if rot == 0 else (p1[0], p1[1] + (1.2 if p1[1] > y else -1.2))
    via(B, vx, vy, "VLED", from_=p1)
    return f

def header(B, ref, x, y, vertical, nets, value):
    """1x3 header, pins 2.54 mm apart going +y (vertical) or +x; placed on the bottom, pins cut flush on the top side"""
    f = B.place("Connector_PinHeader_2.54mm", "PinHeader_1x03_P2.54mm_Vertical", ref, x, y, back=True, padnets=nets, value=value)
    for r in (0, 90, 180, 270):
        f.SetOrientationDegrees(r); f.SetPosition(pcbnew.VECTOR2I_MM(OX + x, OY + y))
        (x1, y1), (x3, y3) = padpos(f, "1"), padpos(f, "3")
        if (vertical and abs(x3 - x1) < 0.01 and y3 > y1) or (not vertical and abs(y3 - y1) < 0.01 and x3 > x1):
            return f
    raise SystemExit("header orientation")

def planes(B):
    for layer, net in ((pcbnew.F_Cu, "VLED"), (pcbnew.B_Cu, "GND")):
        z = pcbnew.ZONE(B.b); z.SetLayer(layer); z.SetNet(B.net(net))
        ol = z.Outline(); ol.NewOutline()
        for x, y in ((0.3, 0.3), (B.W - 0.3, 0.3), (B.W - 0.3, B.H - 0.3), (0.3, B.H - 0.3)):
            ol.Append(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))
        z.SetLocalClearance(pcbnew.FromMM(0.3)); z.SetMinThickness(pcbnew.FromMM(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL); z.SetThermalReliefGap(pcbnew.FromMM(0.3))
        z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.5)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        B.b.Add(z)
    pcbnew.ZONE_FILLER(B.b).Fill(B.b.Zones())

def text(B, s, x, y, size=1.0):
    t = pcbnew.PCB_TEXT(B.b); t.SetText(s); t.SetPosition(pcbnew.VECTOR2I_MM(OX + x, OY + y)); t.SetLayer(pcbnew.B_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I_MM(size, size)); t.SetTextThickness(pcbnew.FromMM(0.15)); t.SetMirrored(True); B.b.Add(t)

def save(B, name):
    path = os.path.join(D, name + ".kicad_pcb")
    B.save(path)
    os.replace(os.path.join(D, "expected_nets.json"), os.path.join(D, name + "_expected_nets.json"))

# ======================= column: 12 LEDs, rows GP / SEL / FN, chain row by row left -> right (as the column PCB) ==========
def column():
    X0, Y0 = 0.0, 59.5                                    # LED board = column PCB from y 59.5 to the bottom edge (126)
    KX = [45.3 - 28.575, 45.3 - 9.525, 45.3 + 9.525, 45.3 + 28.575]
    ROWS = [68.12, 92.09, 116.04]
    B = Board(90.6, 126.0 - Y0)
    c = lambda x, y: (x - X0, y - Y0)
    k = 0
    pads = []
    for ry in ROWS:
        row = []
        for cx in KX:
            k += 1
            mx_clearance(B, "K%d" % k, *c(cx, ry))
            din = "LED_IN" if k == 1 else "LED_D%d" % (k - 1)
            dout = "LED_OUT" if k == 12 else "LED_D%d" % k
            f = led(B, "D%d" % k, *c(cx, ry + 5.08), din, dout)
            cap(B, "C%d" % k, *c(cx, ry + 5.08 + 3.3))
            row.append((padpos(f, "4"), padpos(f, "2")))
        pads.append(row)
    for i, (x, y) in enumerate(((3.5, 80.0), (90.6 - 3.5, 80.0), (3.5, 104.0), (90.6 - 3.5, 104.0))):
        B.stack_hole("H%d" % (i + 1), *c(x, y))
    # headers (same pinout as the column PCB's J5/J6: 1 VLED, 2 data, 3 GND), pins along y
    hx_in, hx_main, hx_out, hy = 7.5, (KX[0] + KX[1]) / 2, 90.6 - 7.5, 63.0
    header(B, "J1", *c(hx_in, hy), True, {"1": "VLED", "2": "LED_IN", "3": "GND"}, "LED_IN")
    header(B, "J2", *c(hx_out, hy), True, {"1": "VLED", "2": "LED_OUT", "3": "GND"}, "LED_OUT")
    header(B, "J3", *c(hx_main, hy), True, {"1": "VLED", "3": "GND"}, "TO_MAIN_J5")
    cap(B, "C13", *c(3.2, 70.0), value="10uF", size="0805", rot=90)
    # data: J1.2 -> D1.DIN
    din1 = pads[0][0][0]
    track(B, [c(hx_in, hy + 2.54), c(5.3, hy + 2.54), (c(5.3, 0)[0], din1[1]), din1], "LED_IN")
    # along each row: DOUT (right) -> next DIN (left), jog in the middle
    for r, row in enumerate(pads):
        for i in range(3):
            a, b = row[i][1], row[i + 1][0]
            mx = (a[0] + b[0]) / 2
            track(B, [a, (mx, a[1]), (mx, b[1]), b], "LED_D%d" % (r * 4 + i + 1))
    # row end -> next row start: right to x 80.5, down 6 mm, left to x 8.5, down, right into DIN
    for r in range(2):
        a, b = pads[r][3][1], pads[r + 1][0][0]
        ych = a[1] + 5.5
        xr, xl = c(80.5, 0)[0], c(8.5, 0)[0]
        track(B, [a, (xr, a[1]), (xr, ych), (xl, ych), (xl, b[1]), b], "LED_D%d" % (r * 4 + 4))
    # D12.DOUT -> J2.2
    a = pads[2][3][1]; xo = c(81.3, 0)[0]
    yt = c(0, hy + 2.54)[1]                       # the climb runs on the top layer, else it closes loops in the GND plane
    track(B, [a, (xo, a[1])], "LED_OUT"); via(B, xo, a[1], "LED_OUT")
    track(B, [(xo, a[1]), (xo, yt)], "LED_OUT", layer=pcbnew.F_Cu); via(B, xo, yt, "LED_OUT")
    track(B, [(xo, yt), c(hx_out, hy + 2.54)], "LED_OUT")
    z = pcbnew.ZONE(B.b); z.SetIsRuleArea(True); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(False)
    z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetLayer(pcbnew.F_Cu)
    ol = z.Outline(); ol.NewOutline()                    # no VLED sliver between the climb and J2 pins 2/3
    for x, y in ((xo, yt), (hx_out, yt), (hx_out, yt + 2.54), (xo, yt + 2.54)):
        ol.Append(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))
    B.b.Add(z)
    text(B, "SEQ LED board - column  (bottom = LED side)", *c(45.3, 80.2))
    text(B, "J1 IN <- previous LED board   J3 -> column PCB J5   J2 OUT -> next", *c(45.3, 104.2), 0.9)
    planes(B)
    save(B, "ledcol")

# ======================= left: 5 LEDs on the transport row ================================================================
def left():
    X0, Y0 = 1.0, 98.5                                    # 98.3 mm wide (< 100 mm), from below the small keys to the bottom edge
    KX = [13.0 + 19.05 * k for k in range(5)]
    YT = 116.04
    B = Board(98.3, 126.0 - Y0)
    c = lambda x, y: (x - X0, y - Y0)
    pads = []
    for k, cx in enumerate(KX):
        mx_clearance(B, "K%d" % (k + 1), *c(cx, YT))
        din = "LED_IN" if k == 0 else "LED_D%d" % k
        dout = "LED_OUT" if k == 4 else "LED_D%d" % (k + 1)
        f = led(B, "D%d" % (k + 1), *c(cx, YT + 5.08), din, dout)
        cap(B, "C%d" % (k + 1), *c(cx, YT + 5.08 + 3.3))
        pads.append((padpos(f, "4"), padpos(f, "2")))
    for i, (x, y) in enumerate(((4.5, 101.5), (100.3 - 4.5, 101.5))):
        B.stack_hole("H%d" % (i + 1), *c(x, y))
    hy = 105.0
    header(B, "J1", *c(60.0, hy), False, {"1": "VLED", "2": "LED_IN", "3": "GND"}, "LED_IN")
    header(B, "J2", *c(80.0, hy), False, {"1": "VLED", "2": "LED_OUT", "3": "GND"}, "LED_OUT")
    cap(B, "C6", *c(70.5, hy), value="10uF", size="0805")
    j1_2 = c(60.0 + 2.54, hy) if True else None
    f1 = [f for f in B.b.GetFootprints() if f.GetReference() == "J1"][0]
    f2 = [f for f in B.b.GetFootprints() if f.GetReference() == "J2"][0]
    p_in, p_out = padpos(f1, "2"), padpos(f2, "2")
    ych = c(0, 107.3)[1]
    din1 = pads[0][0]
    track(B, [p_in, (p_in[0], ych), (c(5.0, 0)[0], ych), (c(5.0, 0)[0], din1[1]), din1], "LED_IN")
    for i in range(4):
        a, b = pads[i][1], pads[i + 1][0]
        mx = (a[0] + b[0]) / 2
        track(B, [a, (mx, a[1]), (mx, b[1]), b], "LED_D%d" % (i + 1))
    a = pads[4][1]; xr = c(96.5, 0)[0]
    track(B, [a, (xr, a[1]), (xr, ych), (p_out[0], ych), p_out], "LED_OUT")
    text(B, "SEQ LED board - left (bottom = LED side)   J1 IN <- left PCB J6 (+wire)   J2 OUT -> column 1", *c(50.0, 100.6), 0.8)
    planes(B)
    save(B, "ledleft")

column()
left()
