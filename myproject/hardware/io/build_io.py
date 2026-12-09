# IO board (branch io-board): MIDI 4 IN / 4 OUT (port 4 on DIN-8 for a BLM), 4x IIC-MIDI OUT (PIC16F88, ucapps
# MBHP_IIC_MIDI "OUT only"), USB-C device, 4x USB-C host (Teensy 4.1 + TUSB2046B hub), full-size SD, 12 V input with
# reverse protection and 3 x 5 V buck (LEDs/OLEDs, logic, USB), footswitch, reset, SRIO extension (1x 74HC165 = DIN SR 16,
# 1x 74HC595 = DOUT SR 3, outputs spare). Plan: OPZET.md.
# Connector positions come from the case model (../case/rear_layout.json, written by gen_solidcraft.py), so board and
# rear wall always match. Board coordinates: x from the left end (case X - io_x0 = 10), y from the REAR edge (y = 0) to the front.
# Circuits: MIDI IN/OUT = ucapps mbhp_midi_io.pdf (6N138, 220/1k/4.7k, 1N4148; OUT open drain: 220 to +5V, 220 to TX),
# IIC MIDI = ucapps mbhp_iic_midi_out_only.pdf. Run with KiCad's Python (../route.sh io).
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import pcbnew
from boardlib import Board, OX, OY

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "io.kicad_pcb")
L = json.load(open(os.path.join(D, "..", "case", "rear_layout.json")))
W, H = round(L["io_x1"] - L["io_x0"], 3), L["io_depth"]
B = Board(W, H)
P = B.place
ITEM = {i["name"]: round(i["x"] - L["io_x0"], 3) for i in L["items"]}
EDGE = -0.5                                    # front face of every rear connector: 0.5 mm beyond the edge, on the plate

def mm(v): return pcbnew.FromMM(v)
def V(x, y): return pcbnew.VECTOR2I_MM(OX + x, OY + y)

# ---------------------------------------------------------------------------------------------------------------------
# DIN sockets (Same Sky SDS-50J 5-pin 180 deg / SDF-80J 8-pin), from the datasheets (top view, front face at -y):
# E (shield) row 2.5 mm behind the front face at x = +-2.5; mounting pegs 5.0 behind E at x = +-7.5;
# SDS-50J: 3/2/1 at y +10 (x -7.5/0/+7.5), 5/4 at +12.5 (x -5/+5).
# SDF-80J: 3/2/1 at +10 (x -5/0/+5), 7/5/4/6 at +12.5 (x -7.5/-2.5/+2.5/+7.5), 8 at +15 (x 0). Mounting pegs ø2.4.
DIN5 = {"1": (7.5, 10.0), "2": (0.0, 10.0), "3": (-7.5, 10.0), "4": (5.0, 12.5), "5": (-5.0, 12.5)}
DIN8 = {"1": (5.0, 10.0), "2": (0.0, 10.0), "3": (-5.0, 10.0), "4": (2.5, 12.5), "5": (-2.5, 12.5), "6": (7.5, 12.5),
        "7": (-7.5, 12.5), "8": (0.0, 15.0)}

def din(ref, x, eight, nets, value):
    """origin = middle of the E row; nets: pin -> net (E pins: key 'E')"""
    f = pcbnew.FOOTPRINT(B.b); f.SetReference(ref); f.SetValue(value)
    f.SetFPID(pcbnew.LIB_ID("seq4oled", "DIN-8_SameSky_SDF-80J" if eight else "DIN-5_SameSky_SDS-50J"))
    pins = DIN8 if eight else DIN5
    def pad(num, px, py, drill, size, npth=False):
        p = pcbnew.PAD(f)
        p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH if npth else pcbnew.PAD_ATTRIB_PTH)
        p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_CIRCLE)
        p.SetSize(pcbnew.VECTOR2I_MM(size, size)); p.SetDrillSize(pcbnew.VECTOR2I_MM(drill, drill))
        p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask() if npth else pcbnew.PAD.PTHMask())
        p.SetNumber(num); p.SetPosition(pcbnew.VECTOR2I_MM(px, py)); f.Add(p)
        return p
    for n, (px, py) in pins.items():
        pad(n, px, py, 1.4, 2.2)
    for px in (-2.5, 2.5):
        pad("E", px, 0.0, 1.4, 2.2)
    for px in (-7.5, 7.5):
        pad("", px, 5.0, 2.4, 2.4, npth=True)
    w2 = (20.7 if eight else 20.0) / 2; back = (18.75 if eight else 15.8) - 2.5
    for layer, m in ((pcbnew.F_CrtYd, 0.25), (pcbnew.F_Fab, 0.0), (pcbnew.F_SilkS, 0.12)):
        s = pcbnew.PCB_SHAPE(f); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetLayer(layer)
        s.SetStart(pcbnew.VECTOR2I_MM(-w2 - m, -2.5 - m)); s.SetEnd(pcbnew.VECTOR2I_MM(w2 + m, back + m))
        s.SetWidth(mm(0.05 if layer == pcbnew.F_CrtYd else 0.1)); f.Add(s)
    B.b.Add(f)
    f.SetPosition(V(x, EDGE + 2.5))
    for p in f.Pads():
        n = nets.get(p.GetNumber())
        if n:
            p.SetNet(B.net(n)); B.expect[(ref, p.GetNumber())] = n
    return f

R0603, C0603, C0805 = ("Resistor_SMD", "R_0603_1608Metric"), ("Capacitor_SMD", "C_0603_1608Metric"), ("Capacitor_SMD", "C_0805_2012Metric")
cnt = {}
def nref(p):
    cnt[p] = cnt.get(p, 0) + 1
    return "%s%d" % (p, cnt[p])
def R(x, y, a, b, val, rot=90):
    return P(*R0603, nref("R"), x, y, rot=rot, padnets={"1": a, "2": b}, value=val)
def C(x, y, a, b, val, rot=90, big=False):
    return P(*(C0805 if big else C0603), nref("C"), x, y, rot=rot, padnets={"1": a, "2": b}, value=val)

# ---------------------------------------------------------------------------------------------------------------------
# MIDI IN 1-4 (6N138: 2 anode, 3 cathode, 5 GND, 6 out, 7 base, 8 VCC) and OUT 1-4. Core J11E: MI1..MI4 / MO1..MO4.
PORT_X = {}
for k in (1, 2, 3, 4):
    eight = k == 4
    xi, xo = ITEM["IN4 PWR" if eight else "IN%d" % k], ITEM["OUT4 BLM" if eight else "OUT%d" % k]
    PORT_X[k] = (xi, xo)
    nin = {"4": "MIN%d_4" % k, "5": "MIN%d_5" % k}
    nout = {"2": "GND", "E": "GND", "4": "MOUT%d_4" % k, "5": "MOUT%d_5" % k}
    if eight:                                   # extra pins of both DIN-8 go to the BLM configuration header
        for pn in ("1", "3", "6", "7", "8"):
            nin[pn] = "BLMI_%s" % pn; nout[pn] = "BLMO_%s" % pn
    din("X%d" % (2 * k - 1), xi, eight, nin, "MIDI IN%d%s" % (k, "/PWR" if eight else ""))
    din("X%d" % (2 * k), xo, eight, nout, "MIDI OUT%d%s" % (k, "/BLM" if eight else ""))
    u = "U%d" % k
    f = P("Package_DIP", "DIP-8_W7.62mm_Socket", u, xi - 3.81, 21.0, value="6N138",
          padnets={"2": "MIN%d_LA" % k, "3": "MIN%d_5" % k, "5": "GND", "6": "MI%d" % k, "7": "MIN%d_B" % k, "8": "+5V"})
    R(xi - 8.0, 22.5, "MIN%d_4" % k, "MIN%d_LA" % k, "220")
    P("Diode_SMD", "D_SOD-123", nref("D"), xi - 8.0, 27.5, rot=90, padnets={"1": "MIN%d_LA" % k, "2": "MIN%d_5" % k},
      value="1N4148W")                          # 1 = cathode at the LED anode (reverse protection across the LED)
    R(xi + 8.0, 22.5, "+5V", "MI%d" % k, "1k")
    R(xi + 8.0, 26.5, "MIN%d_B" % k, "GND", "4.7k")
    C(xi + 8.0, 30.5, "+5V", "GND", "100nF")
    R(xo - 2.0, 21.0, "+5V", "MOUT%d_4" % k, "220")
    R(xo + 2.0, 21.0, "MO%d" % k, "MOUT%d_5" % k, "220")

# ---------------------------------------------------------------------------------------------------------------------
# IIC MIDI OUT 1-4: PIC16F88 (DIP-18): 5 VSS, 14 VDD, 7 SDA (RB1), 10 SCL (RB4), 8 RX (RB2) -> +5V, 11 TX (RB5),
# 12 RB6 = ID0, 13 RB7 = ID1 (10k pull-up, jumper to GND), 15/16 = 20 MHz crystal with 2x 15 pF. Slave j answers on ID j.
for j in range(4):
    x = ITEM["IIC%d" % (j + 1)]
    din("X%d" % (9 + j), x, False, {"2": "GND", "E": "GND", "4": "IOUT%d_4" % j, "5": "IOUT%d_5" % j}, "IIC MIDI OUT%d" % (j + 1))
    # PIC upright (pins along y) right behind its DIN; crystal + 15 pF to the right, decoupling + ID to the left
    P("Package_DIP", "DIP-18_W7.62mm_Socket", "U%d" % (5 + j), x - 4.5, 19.5, value="PIC16F88",
      padnets={"5": "GND", "14": "+5V", "7": "IIC_SD", "10": "IIC_SC", "8": "+5V", "11": "IIC%d_TX" % j,
               "12": "IIC%d_ID0" % j, "13": "IIC%d_ID1" % j, "15": "IIC%d_OSC2" % j, "16": "IIC%d_OSC1" % j})
    P("Crystal", "Crystal_HC49-4H_Vertical", "Y%d" % (j + 1), x + 8.6, 24.0, rot=-90, value="20MHz",
      padnets={"1": "IIC%d_OSC1" % j, "2": "IIC%d_OSC2" % j})
    C(x + 8.6, 34.4, "IIC%d_OSC1" % j, "GND", "15pF", rot=0)      # under the crystal
    C(x + 8.6, 37.2, "IIC%d_OSC2" % j, "GND", "15pF", rot=0)
    C(x - 8.4, 22.5, "+5V", "GND", "100nF")                        # column left of the PIC, >= 1 mm apart
    C(x - 8.4, 27.0, "+5V", "GND", "10uF", big=True)
    R(x - 8.5, 18.6, "+5V", "IOUT%d_4" % j, "220", rot=0)
    R(x + 8.5, 18.6, "IIC%d_TX" % j, "IOUT%d_5" % j, "220", rot=0)
    for b in (0, 1):                            # ID jumpers: closed = 0. IIC MIDI j: ID0 = bit 0, ID1 = bit 1 of j
        R(x - 8.4, 31.5 + 4.0 * b, "+5V", "IIC%d_ID%d" % (j, b), "10k")
        P("Jumper", "SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", "JP%d" % (2 * j + b + 1), x - 8.4, 40.0 + 4.4 * b, rot=90,
          padnets={"1": "IIC%d_ID%d" % (j, b), "2": "GND"}, value="ID%d=%d" % (b, (j >> b) & 1))

# ---------------------------------------------------------------------------------------------------------------------
# Rear: USB-C (data only, to the Discovery OTG micro-USB with a short cable), SD on the J16 port, DC jack, power
# switch (panel rocker, wired), footswitch, reset, 4 USB-C host ports (TUSB2046B hub behind a Teensy 4.1 USB host).
SOT5, SOT6, SOT3 = ("Package_TO_SOT_SMD", "SOT-23-5"), ("Package_TO_SOT_SMD", "SOT-23-6"), ("Package_TO_SOT_SMD", "SOT-23")
C1206 = ("Capacitor_SMD", "C_1206_3216Metric")
def C12(x, y, a, b, val, rot=90):
    return P(*C1206, nref("C"), x, y, rot=rot, padnets={"1": a, "2": b}, value=val)
def usbc(ref, x, nets, value, sh="USB_SH", gnd="GND"):
    """GCT USB4085-GF-A (all THT, USB 2.0): mouth 2.5 mm beyond the edge = flush with the outside of the 2 mm rear plate.
    A6/B6 D+, A7/B7 D-, VBUS A4/A9/B4/B9, GND A1/A12/B1/B12, A5/B5 CC1/CC2"""
    vb, dp, dm, cc1, cc2 = nets
    f = P("Connector_USB", "USB_C_Receptacle_GCT_USB4085", ref, x + 2.975, 6.1, rot=180, value=value,
          padnets={"A1": gnd, "A12": gnd, "B1": gnd, "B12": gnd, "A4": vb, "A9": vb, "B4": vb, "B9": vb,
                   "A6": dp, "B6": dp, "A7": dm, "B7": dm, "A5": cc1, "B5": cc2, "SH": sh})
    for pad in f.Pads():                        # 0.85 mm pitch, 0.7 mm pads: 0.15 mm gap by design (JLCPCB min 0.1 mm)
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and pad.GetNumber() != "SH": pad.SetLocalClearance(pcbnew.FromMM(0.12))
    return f
def hrow(lib, name, ref, x1, y, nets, value):
    """1xN header/socket whose pin 1 sits at (x1, y) and pins run towards +x"""
    f = P(lib, name, ref, x1, y, rot=90, padnets=nets, value=value)
    pd = {p.GetNumber(): p.GetPosition() for p in f.Pads()}
    if pd["2"].x < pd["1"].x:
        f.SetOrientationDegrees(-90); f.SetPosition(V(x1, y))
    return f
xu = ITEM["USB"]
# USB-C device port (to the computer), GALVANICALLY ISOLATED: ADuM4160 (full speed, 5 kV; ADI datasheet: pins 1-8 side 1 =
# computer, 9-16 side 2 = SEQ; PDEN + SPU to VDD1, SPD + PIN to VDD2 = full speed, pull-up at power-up; 24R 1 % in every
# D+/D- on both sides; side 1 runs from the computer's VBUS (internal 3.3 V regulator, VDD1 = bypass only), side 2 from +5V).
# The computer's ground (GND_ISO) never touches the SEQ ground: no hum loop via the computer into the CV outputs.
# MIOS32 does not use VBUS sensing (usb_core.c: VBUS_SENSING_ENABLED not defined), so J8 pin 1 (VBUS) stays open.
# CC1/CC2 5.1k to GND_ISO = device (needed for C-to-C cables). Shell: 1M || 4.7nF to GND_ISO.
usbc("J1", xu, ("VBUS_ISO", "UISO_DP", "UISO_DM", "USB_CC1", "USB_CC2"), "USB-C (ISOLATED)", sh="USB_SH_ISO", gnd="GND_ISO")
uiso = P("Package_SO", "SOIC-16W_7.5x10.3mm_P1.27mm", "U16", xu, 19.0, rot=90, value="ADuM4160BRWZ",
         padnets={"1": "VBUS_ISO", "2": "GND_ISO", "3": "VDD1_ISO", "4": "VDD1_ISO", "5": "VDD1_ISO", "6": "UISO_DM_R", "7": "UISO_DP_R",
                  "8": "GND_ISO", "9": "GND", "10": "USB_DP_R", "11": "USB_DM_R", "12": "VDD2_ISO", "13": "VDD2_ISO", "14": "VDD2_ISO",
                  "15": "GND", "16": "+5V"})
_pd = {p.GetNumber(): p.GetPosition() for p in uiso.Pads()}
if _pd["1"].y > _pd["16"].y:                    # side 1 (pins 1-8) must face the connector (rear edge)
    uiso.SetOrientationDegrees(-90); uiso.SetPosition(V(xu, 19.0))
# computer side (between J1 and U16): two rows of 0603
for i, (a, b_, v, cap) in enumerate([("USB_CC1", "GND_ISO", "5.1k", False), ("USB_CC2", "GND_ISO", "5.1k", False),
                                     ("UISO_DP", "UISO_DP_R", "24", False), ("UISO_DM", "UISO_DM_R", "24", False),
                                     ("VBUS_ISO", "GND_ISO", "100nF", True), ("VBUS_ISO", "GND_ISO", "1uF", True),
                                     ("VDD1_ISO", "GND_ISO", "100nF", True), ("VDD1_ISO", "GND_ISO", "1uF", True),
                                     ("USB_SH_ISO", "GND_ISO", "4.7nF", True), ("USB_SH_ISO", "GND_ISO", "1M", False)]):
    (C if cap else R)(xu - 6.2 + 3.1 * (i % 5), 8.9 + 2.6 * (i // 5), a, b_, v, rot=0)
# SEQ side (south of U16)
for i, (a, b_, v, cap) in enumerate([("USB_DP_R", "USB_DP", "24", False), ("USB_DM_R", "USB_DM", "24", False),
                                     ("+5V", "GND", "100nF", True), ("VDD2_ISO", "GND", "100nF", True), ("VDD2_ISO", "GND", "1uF", True)]):
    (C if cap else R)(xu - 6.2 + 3.1 * i, 26.3, a, b_, v, rot=0)
# the computer side gets its own plane: GND_ISO zone on both layers (priority over the GND planes added by route_board.py,
# 0.3 mm to the SEQ GND - hum isolation, not a safety barrier; the barrier runs under U16 between pins 1-8 and 9-16)
for _layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    _z = pcbnew.ZONE(B.b); _z.SetLayer(_layer); _z.SetNet(B.net("GND_ISO")); _z.SetAssignedPriority(1)
    _z.SetLocalClearance(mm(0.3)); _z.SetMinThickness(mm(0.25)); _z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    _z.SetThermalReliefGap(mm(0.3)); _z.SetThermalReliefSpokeWidth(mm(0.4)); _z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    _ol = _z.Outline(); _ol.NewOutline()
    for _x, _y in ((xu - 8.0, 0.3), (xu + 8.0, 0.3), (xu + 8.0, 18.4), (xu - 8.0, 18.4)):
        _ol.Append(mm(OX + _x), mm(OY + _y))
    B.b.Add(_z)
# host-port shells (USB_SH): 1M || 4.7nF to GND, at the left end
C(4.5, 41.6, "USB_SH", "GND", "4.7nF", rot=0)
R(4.5, 44.2, "USB_SH", "GND", "1M", rot=0)
xs = ITEM["SD"]
# full-size SD, Hirose DM1AA-SF-PEJ(72) push-push: card mouth flush with the outside of the rear plate (2.5 mm beyond
# the edge). SPI: 1 CS (DAT3), 2 DI (CMD), 3/6 VSS, 4 VDD, 5 CLK, 7 DO (DAT0); 8/9 (DAT1/2) and CP/SW/WP unused.
P("Connector_Card", "SD_Hirose_DM1AA_SF_PEJ82", "J2", xs, 12.75, rot=180, value="SD DM1AA",
  padnets={"1": "SD_CS", "2": "SD_DI", "3": "GND", "4": "+3V3", "5": "SD_CLK_R", "6": "GND", "7": "SD_DO", "SH": "GND"})
# 33R in the clock where the ~25 cm ribbon from the core arrives: damps ringing on the card's CLK input (10.5 MHz)
R(xs + 3.67, 32.5, "SD_CLK", "SD_CLK_R", "33")
C(xs - 5.0, 32.5, "+3V3", "GND", "100nF")
C(xs - 1.0, 32.5, "+3V3", "GND", "10uF", big=True)

# ---------------------------------------------------------------------------------------------------------------------
# Power: ONE 12 V adapter (>= 5 A, 60 W) on the DC jack = Same Sky PJ-005A, panel mount, wired: jack centre pin (1, +12 V)
# -> rocker switch -> J4.1; sleeve (2, GND) -> J4.2. J4 -> P-MOSFET reverse protection (drain in, source out, gate to GND
# via 10k, 15 V zener gate-source) -> VIN (12 V bus) -> 3 x AP64501 5 A buck (Diodes DS41980 fig. 1 / table 1, 570 kHz):
#   U11 +5V_P   LEDs + OLED boosts (left PCB J7) and the BLM (polyfuse)
#   U12 +5V     logic: core J2, CV board (its +-12 V converter), this board, hub, Teensy
#   U13 +5V_USB the 4 USB host ports (4 x 1 A current limit)
# Each: EN divider 100k/15k (UVLO ~9 V: a 5 V adapter plugged in by mistake does not start them), R1 118k / R2 22.1k
# (5.07 V), L 3.3 uH Bourns SRP7028A-3R3M (Isat 12 A), 2 x 10 uF in, 3 x 22 uF out, BST 100 nF, COMP 15.8k + 2.7 nF, SS 10 nF.
xd = ITEM["DC 12V"]
P("Connector_JST", "JST_VH_B2P-VH_1x02_P3.96mm_Vertical", "J4", ITEM["Power"] - 1.98, 25.0, value="DC 12V IN (SW)",
  padnets={"1": "VSW", "2": "GND"})
P("Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm", "Q1", xd + 1.0, 25.5, rot=0, value="AO4407A",
  padnets={"1": "VIN", "2": "VIN", "3": "VIN", "4": "Q1_G", "5": "VSW", "6": "VSW", "7": "VSW", "8": "VSW"})
R(xd - 3.8, 30.5, "Q1_G", "GND", "10k")
P("Diode_SMD", "D_SOD-123", "D6", xd + 5.5, 30.5, rot=0, value="BZT52C15", padnets={"1": "VIN", "2": "Q1_G"})   # Vgs <= 15 V
P("Diode_SMD", "D_SMB", "D5", xd - 3.0, 37.0, rot=0, value="SMBJ18A", padnets={"1": "VIN", "2": "GND"})
P("Capacitor_SMD", "CP_Elec_8x10.5", "C99", 442.0, 37.0, rot=0, value="100uF 25V", padnets={"1": "VIN", "2": "GND"})
def ep_vias(x, y):
    """4 GND vias in the exposed pad (heat to the bottom plane; solder the pad from the back through them)"""
    for dx in (-0.6, 0.6):
        for dy in (-0.9, 0.9):
            v = pcbnew.PCB_VIA(B.b); v.SetPosition(V(x + dx, y + dy)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3))
            v.SetNet(B.net("GND")); v.SetLocked(True); B.b.Add(v)
def buck(i, x, y, out):
    n = lambda s: "BK%d_%s" % (i, s)
    P("Package_SO", "Diodes_SO-8EP", "U%d" % (10 + i), x, y, rot=0, value="AP64501SP-13",
      padnets={"1": n("BST"), "2": "VIN", "3": n("EN"), "4": n("SS"), "5": n("FB"), "6": n("COMP"), "7": "GND", "8": n("SW"), "9": "GND"})
    ep_vias(x, y)
    C12(x - 4.85, y - 1.0, "VIN", "GND", "10uF 25V")       # right next to pin 2 (VIN): short hot loop VIN-C-GND
    C12(x - 7.25, y - 1.0, "VIN", "GND", "10uF 25V")
    C(x, y - 4.0, n("BST"), n("SW"), "100nF", rot=0)
    P("Inductor_SMD", "L_Bourns_SRP7028A_7.3x6.6mm", "L%d" % i, x + 8.9, y, rot=0, value="SRP7028A-3R3M", padnets={"1": n("SW"), "2": out})
    for k in range(3):
        C12(x + 14.6 + 2.4 * k, y, out, "GND", "22uF 10V")
    for k, (a, b_, v, cap) in enumerate([("VIN", n("EN"), "100k", False), (n("EN"), "GND", "15k", False), (n("SS"), "GND", "10nF", True),
                                         (n("COMP"), n("C5"), "15.8k", False), (n("C5"), "GND", "2.7nF", True),
                                         (n("FB"), "GND", "22.1k", False), (out, n("FB"), "118k", False)]):
        (C if cap else R)(x - 7.4 + 1.8 * k, y + 4.4, a, b_, v)
buck(1, 393.0, 39.5, "+5V_P")
buck(2, 393.0, 51.5, "+5V")
# outputs (wires): left PCB J7 (KK396: LEDs + OLEDs), core J2, CV board, BLM via polyfuse
P("Connector_JST", "JST_VH_B2P-VH_1x02_P3.96mm_Vertical", "J6", 417.0, 41.0, value="LEFT J7 5V",
  padnets={"1": "+5V_P", "2": "GND"})
P("Fuse", "Fuse_1812_4532Metric", "F1", 418.5, 51.0, value="0.75A PTC", padnets={"1": "+5V_P", "2": "+5V_BLM"})
P("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", "J5", 425.0, 50.0, rot=90, value="CORE J2",
  padnets={"1": "+5V", "2": "GND"})
P("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", "J7", 425.0, 55.0, rot=90, value="CV 5V",
  padnets={"1": "+5V_CV", "2": "GND"})
# pi filter for the CV board (DAC AVDD + NMA0512 input, ~0.1 A): buck output caps -> ferrite -> 47 uF + 100 nF. At 570 kHz
# the ferrite (several ohm) against 47 uF (mOhm) takes the switching ripple down ~50 dB; no series resistor (the NMA needs
# >= 4.5 V), the lossy ferrite damps the LC peak.
P("Inductor_SMD", "L_0805_2012Metric", "FB4", 431.5, 50.5, rot=90, value="600R@100MHz 2A", padnets={"1": "+5V", "2": "+5V_CV"})
C12(431.5, 55.0, "+5V_CV", "GND", "47uF 10V")
C(433.8, 55.0, "+5V_CV", "GND", "100nF")
hrow("Connector_PinHeader_2.54mm", "PinHeader_1x05_P2.54mm_Vertical", "J8", xu - 4.5, 30.5,
     {"2": "USB_DM", "3": "USB_DP", "4": "GND", "5": "GND"}, "USB > DISCOVERY CN5")   # pin 1 (VBUS) open: no VBUS sensing

xf = ITEM["Footswitch"]
P("Connector_Audio", "Jack_6.35mm_Neutrik_NMJ6HCD2_Horizontal", "J9", xf - 8.115, EDGE - 2.0 + 19.7, rot=90, value="FOOTSWITCH",
  padnets={"T": "FSW", "S": "GND"})
xr = ITEM["Reset"]
P("Button_Switch_THT", "SW_Tactile_SPST_Angled_PTS645Vx31-2LFS", "SW1", xr - 2.25, EDGE + 3.15, value="RESET",
  padnets={"1": "NRST", "2": "GND"})
P("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", "J10", xr - 1.27, 12.5, rot=90, value="NRST > SK1.6",
  padnets={"1": "NRST", "2": "GND"})

# ---------------------------------------------------------------------------------------------------------------------
# USB host: 4 USB-C sources (Type-C "default USB power": Rp 56k to 5 V on CC1/CC2, VBUS only switched on once a device's
# Rd pulls one CC low = cold socket: 74LVC1G08 AND of CC1/CC2 -> TPS2552 EN (active low), 24.9k ILIM = ~1.0 A, FAULT ->
# hub OVRCUR), USBLC6-2SC6 ESD, 47 uF on VBUS. Hub TI TUSB2046B (SLLS413L fig. 10/11: self-powered, per-port overcurrent,
# 6 MHz crystal 27 pF + Rd 1.5k, 27R in every D+/D-, 15k pull-downs downstream, 1.5k pull-up on the upstream D+),
# 3.3 V from an AP2112K. Upstream = Teensy 4.1 USB host pins (5-pin header, short cable to J19).
buck(3, 37.5, 51.5, "+5V_USB")
for k in range(1, 5):
    x = ITEM["USBH%d" % k]
    usbc("J2%d" % k, x, ("VBH%d" % k, "UH%d_DP" % k, "UH%d_DM" % k, "UH%d_CC1" % k, "UH%d_CC2" % k), "USB-C HOST %d" % k)
    P(*SOT6, "U2%d" % k, x, 14.0, rot=0, value="TPS2552DBVR",
      padnets={"1": "+5V_USB", "2": "GND", "3": "UH%d_EN" % k, "4": "UH%d_OC" % k, "5": "UH%d_ILIM" % k, "6": "VBH%d" % k})
    R(x - 3.6, 14.0, "UH%d_ILIM" % k, "GND", "24.9k")
    C(x + 3.6, 14.0, "+5V_USB", "GND", "100nF")
    C12(x, 18.3, "VBH%d" % k, "GND", "47uF 10V", rot=0)
    P(*SOT5, "U3%d" % k, x - 4.6, 18.6, rot=90, value="74LVC1G08",
      padnets={"1": "UH%d_CC1" % k, "2": "UH%d_CC2" % k, "3": "GND", "4": "UH%d_EN" % k, "5": "+5V_USB"})
    R(x + 4.4, 17.8, "+5V_USB", "UH%d_CC1" % k, "56k")
    R(x + 4.4, 20.8, "+5V_USB", "UH%d_CC2" % k, "56k")
    P(*SOT6, "U4%d" % k, x, 22.5, rot=0, value="USBLC6-2SC6",
      padnets={"1": "UH%d_DP" % k, "6": "UH%d_DP" % k, "3": "UH%d_DM" % k, "4": "UH%d_DM" % k, "2": "GND", "5": "VBH%d" % k})
    R(x - 4.6, 22.8, "3V3_HUB", "UH%d_OC" % k, "10k")
# hub (rot 180: downstream pins 9-24 face the ports)
hub = {"1": "HUB_DP0", "2": "HUB_DM0", "3": "3V3_HUB", "4": "HUB_RST", "6": "GND", "7": "GND", "8": "GND", "25": "3V3_HUB",
       "26": "3V3_HUB", "27": "GND", "28": "GND", "29": "HUB_X2", "30": "HUB_X1", "31": "GND"}
for k, (dm, dp, oc) in enumerate(((11, 12, 10), (15, 16, 14), (19, 20, 18), (23, 24, 22)), 1):
    hub.update({str(dm): "HUB_DM%d" % k, str(dp): "HUB_DP%d" % k, str(oc): "UH%d_OC" % k})
P("Package_QFP", "LQFP-32_7x7mm_P0.8mm", "U14", 16.0, 34.0, rot=180, value="TUSB2046BVFR", padnets=hub)
P(*SOT5, "U15", 4.5, 31.0, rot=90, value="AP2112K-3.3", padnets={"1": "+5V", "2": "GND", "3": "+5V", "5": "3V3_HUB"})
C(4.5, 35.8, "+5V", "GND", "1uF", rot=0)
C(4.5, 38.6, "3V3_HUB", "GND", "10uF", rot=0, big=True)
C(8.6, 29.5, "3V3_HUB", "GND", "100nF")
C(23.4, 37.3, "3V3_HUB", "GND", "100nF")
R(23.4, 29.5, "3V3_HUB", "HUB_RST", "10k")
C(25.4, 29.5, "HUB_RST", "GND", "100nF")
P("Crystal", "Crystal_HC49-4H_Vertical", "Y5", 21.6, 42.3, rot=0, value="6MHz", padnets={"1": "HUB_X1", "2": "HUB_XR"})
R(35.0, 42.3, "HUB_X2", "HUB_XR", "1.5k")
C(19.5, 48.6, "HUB_X1", "GND", "27pF")
C(25.5, 48.6, "HUB_XR", "GND", "27pF")
grid = []
for k in range(1, 5):
    grid += [("HUB_DP%d" % k, "UH%d_DP" % k, "27"), ("HUB_DM%d" % k, "UH%d_DM" % k, "27"),
             ("UH%d_DP" % k, "GND", "15k"), ("UH%d_DM" % k, "GND", "15k")]
grid += [("HUB_DP0", "TH_DP", "27"), ("HUB_DM0", "TH_DM", "27"), ("3V3_HUB", "TH_DP", "1.5k")]
for i, (a, b_, v) in enumerate(grid):
    R(28.0 + 2.5 * (i % 11), 28.0 + 3.4 * (i // 11), a, b_, v)
# Teensy 4.1 (soldered on 2.5 mm headers or a low-profile socket: its top stays under the column PCBs' back connectors),
# USB end to the left. Outer rows (PJRC card, top view, USB up): left GND 0..12 3.3V 24..32, right VIN GND 3.3V 23..13 GND
# 41..33 - VERIFY with the card before soldering. Only VIN (+5V; cut the VIN-VUSB pad on the Teensy), GND, 3.3V
# (pull-ups) and Wire 18 SDA / 19 SCL (IIC slave on the core's IIC-MIDI bus, BSS138 level shifters to the 5 V bus) are used.
TX0 = 112.0
ROW_B = ["VIN", "GND", "3.3V", "23", "22", "21", "20", "19", "18", "17", "16", "15", "14", "13", "GND", "41", "40", "39", "38", "37", "36", "35", "34", "33"]
ROW_A = ["GND", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "3.3V", "24", "25", "26", "27", "28", "29", "30", "31", "32"]
TNET = {"VIN": "+5V", "GND": "GND", "3.3V": "3V3_T", "18": "T_SDA", "19": "T_SCL"}
for ref, rows, y in (("J30", ROW_B, 42.38), ("J31", ROW_A, 57.62)):
    hrow("Connector_PinSocket_2.54mm", "PinSocket_1x24_P2.54mm_Vertical", ref, TX0, y,
         {str(i + 1): TNET[nm] for i, nm in enumerate(rows) if nm in TNET}, "TEENSY 4.1 " + ("VIN..33" if ref == "J30" else "GND..32"))
for q, (lo, hi), x in (("Q2", ("T_SDA", "IIC_SD"), 130.0), ("Q3", ("T_SCL", "IIC_SC"), 134.5)):
    P(*SOT3, q, x, 47.5, rot=0, value="BSS138", padnets={"1": "3V3_T", "2": lo, "3": hi})
    R(x, 51.0, "3V3_T", lo, "10k", rot=0)
P("Connector_PinHeader_2.54mm", "PinHeader_1x05_P2.54mm_Vertical", "J19", 174.0, 44.0, value="USB HOST < TEENSY",
  padnets={"2": "TH_DM", "3": "TH_DP", "4": "GND", "5": "GND"})   # Teensy host pins 5V, D-, D+, GND, GND (5V not used)

# ---------------------------------------------------------------------------------------------------------------------
# SRIO extension after column 4 (J2 SRIO_DN, 1/2 GND, 3/4 +5V, 5 SI, 6 SO, 7/8 SC, 9 RC2, 10 RC1):
# U9 74HC165 = DIN SR 16 (D0 footswitch, D1-D7 spare on J13), U10 74HC595 = DOUT SR 3 (all 8 outputs spare on J18)
# J12 = SRIO out to the CV board (its 74HC595 for the gates = DOUT SR 4; SI back from there is pulled up here).
srio = lambda si, so: {"1": "GND", "2": "GND", "3": "+5V", "4": "+5V", "5": si, "6": so, "7": "SC", "8": "SC", "9": "RC2", "10": "RC1"}
def idc_h(ref, x, pins, value):
    """horizontal (right-angle) box header, the plug goes in from the FRONT edge; pin 1 at (x, y_pins)"""
    return P("Connector_IDC", "IDC-Header_2x05_P2.54mm_Horizontal", ref, x, H - 13.32, rot=-90, padnets=pins, value=value)
pn165 = {"1": "RC2", "2": "SC", "8": "GND", "9": "SI", "10": "SI_EXT", "15": "GND", "16": "+5V",
         "11": "FSW", "12": "EXT1", "13": "EXT2", "14": "EXT3", "3": "EXT4", "4": "EXT5", "5": "EXT6", "6": "EXT7"}
P("Package_SO", "SOIC-16_3.9x9.9mm_P1.27mm", "U9", 95.0, 21.0, rot=90, value="74HC165", padnets=pn165)
C(101.5, 21.0, "+5V", "GND", "100nF")
pn595 = {"15": "DOUT_EXT0", "1": "DOUT_EXT1", "2": "DOUT_EXT2", "3": "DOUT_EXT3", "4": "DOUT_EXT4", "5": "DOUT_EXT5",
         "6": "DOUT_EXT6", "7": "DOUT_EXT7", "8": "GND", "9": "SO_EXT", "10": "+5V", "11": "SC", "12": "RC1", "13": "GND", "14": "SO", "16": "+5V"}
P("Package_SO", "SOIC-16_3.9x9.9mm_P1.27mm", "U10", 95.0, 30.5, rot=90, value="74HC595", padnets=pn595)
C(101.5, 30.5, "+5V", "GND", "100nF")
for i, n in enumerate(["FSW", "EXT1", "EXT2", "EXT3", "EXT4", "EXT5", "EXT6", "EXT7", "SI_EXT"]):
    R(85.5, 17.5 + 2.0 * i, "+5V", n, "10k", rot=0)
hrow("Connector_PinHeader_2.54mm", "PinHeader_1x08_P2.54mm_Vertical", "J13", 85.0, 37.5,
     {"1": "EXT1", "2": "EXT2", "3": "EXT3", "4": "EXT4", "5": "EXT5", "6": "EXT6", "7": "EXT7", "8": "GND"}, "DIN EXT1-7 + GND")
hrow("Connector_PinHeader_2.54mm", "PinHeader_1x09_P2.54mm_Vertical", "J18", 85.0, 41.3,
     dict({str(i + 1): "DOUT_EXT%d" % i for i in range(8)}, **{"9": "GND"}), "DOUT EXT QA-QH + GND")
idc_h("J12", 75.5, srio("SI_EXT", "SO_EXT"), "SRIO OUT > CV")
idc_h("J11", 307.0, srio("SI", "SO"), "SRIO IN < COL4 J2")

# core cables (right-angle box headers, ribbon from the front edge down to the core); all front headers sit in the gaps
# between the column PCBs' back connectors (their plugs reach ~9 mm in front of the board edge)
idc_h("J14", 216.0, {"1": "GND", "3": "MI2", "4": "MI1", "5": "MI4", "6": "MI3", "7": "MO2", "8": "MO1", "9": "MO4", "10": "MO3"},
      "MIDI > CORE J11E")                       # J11E pin 2 (+5V of the core) left open: this board has its own +5V
idc_h("J15", 238.0, {"1": "GND", "2": "GND", "3": "GND", "4": "GND", "5": "GND", "6": "IIC_SC", "7": "GND", "8": "IIC_SD", "9": "GND"},
      "IIC > CORE J4A")                         # pin 10 (+5V of the core) open, pull-ups 2.2k are on the core
idc_h("J16", 330.0, {"1": "GND", "2": "GND", "3": "+3V3", "4": "+3V3", "5": "SD_DO", "6": "SD_DI", "7": "SD_CLK", "8": "SD_CLK", "10": "SD_CS"},
      "SD > CORE J16")
# BLM configuration (2x8): both DIN-8 extra pins, +5V via polyfuse, GND, and the IN4 opto input - wire with jumpers once
# the midiphy pinout is known (OPZET.md)
blm = {"1": "BLMO_1", "2": "BLMI_1", "3": "BLMO_3", "4": "BLMI_3", "5": "BLMO_6", "6": "BLMI_6", "7": "BLMO_7", "8": "BLMI_7",
       "9": "BLMO_8", "10": "BLMI_8", "11": "+5V_BLM", "12": "+5V_BLM", "13": "GND", "14": "GND", "15": "MIN4_4", "16": "MIN4_5"}
P("Connector_PinHeader_2.54mm", "PinHeader_2x08_P2.54mm_Vertical", "J17", 112.0, 36.0, rot=90, value="BLM CONFIG", padnets=blm)
for i, (hx, hy) in enumerate(L["io_holes"]):
    P("MountingHole", "MountingHole_3.2mm_M3", "H%d" % (i + 1), hx, hy, value="M3")
    B.keepout(hx, hy, 3.5, 3.5, nofill=True, round_=True)

# ---------------------------------------------------------------------------------------------------------------------
def text(t, x, y, size=1.0, rot=0):
    s = pcbnew.PCB_TEXT(B.b); s.SetText(t); s.SetLayer(pcbnew.F_SilkS)
    s.SetPosition(V(x, y)); s.SetTextSize(pcbnew.VECTOR2I_MM(size, size))
    s.SetTextThickness(mm(size * 0.15)); s.SetTextAngleDegrees(rot); B.b.Add(s)
text("SEQ4 IO BOARD - 12V IN, USB HOST", 267.5, H - 3.0, 1.0)

# THT GND pins of the DIP sockets: solid to the plane (thermal spokes get starved between the dense tracks)
for f_ in B.b.GetFootprints():
    if f_.GetReference().startswith("U"):
        for p in f_.Pads():
            if p.GetNetname() == "GND" and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
# net classes (exported to Freerouting with the DSN): power bus 2 mm, BLM supply 0.6 mm, signals 0.25 mm
ds = B.b.GetDesignSettings(); ns = ds.m_NetSettings
ds.m_TrackMinWidth = mm(0.127)
ns.GetDefaultNetclass().SetTrackWidth(mm(0.25))
for name, w, cl in (("POWER", 1.2, 0.2), ("POWER1", 1.0, 0.2), ("BLM", 0.6, 0.2)):
    nc = pcbnew.NETCLASS(name); nc.SetTrackWidth(mm(w)); nc.SetClearance(mm(cl)); nc.SetViaDiameter(mm(1.0 if w > 1 else 0.8))
    nc.SetViaDrill(mm(0.5 if w > 1 else 0.4)); ns.SetNetclass(name, nc)
POWERNETS = ["VIN", "VSW", "+5V_P"]
for pat, name in [(n, "POWER") for n in POWERNETS] + [(n, "POWER1") for n in ("+5V_USB", "BK1_SW", "BK2_SW", "BK3_SW")] + [("+5V_BLM", "BLM")] + [("VBH%d" % k, "BLM") for k in range(1, 5)]:
    ns.SetNetclassPatternAssignment(pat, name)
ns.RecomputeEffectiveNetclasses()
# GND spine through the USB-host block (bottom layer, laid before routing): the dense port/hub wiring would otherwise fence
# that part of both planes off from the rest of the GND (seen in the first routing run)
def gnd_track(layer, pts, w=0.8):
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(B.b); t.SetStart(V(xa, ya)); t.SetEnd(V(xb, yb)); t.SetWidth(mm(w)); t.SetLayer(layer)
        t.SetNet(B.net("GND")); t.SetLocked(True); B.b.Add(t)
gnd_track(pcbnew.B_Cu, [(24.0, 24.6), (24.0, 52.0), (8.0, 58.0)])
gnd_track(pcbnew.B_Cu, [(24.0, 40.6), (31.0, 40.6), (58.0, 40.6)])
B.gnd_fanout()
B.gnd_fanout("GND_ISO")                         # computer side: every SMD GND_ISO pad gets a via to the GND_ISO zones
for p_ in B.b.FindFootprintByReference("J1").Pads():
    if p_.GetNetname() == "GND_ISO": p_.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
# connector keep-outs (SD card area) and the rear edge: drop GND fan-out vias/tracks that ended up there (those GND
# pads reach the plane through the pour / routed tracks instead)
kz = [z for f in B.b.GetFootprints() for z in f.Zones()]
edge_y = B.b.GetBoardEdgesBoundingBox().GetTop()
for t in list(B.b.GetTracks()):
    if not (t.IsLocked() and t.GetNetname() == "GND"): continue
    pts = (t.GetStart(), t.GetEnd())
    if any(z.Outline().Contains(p) for z in kz for p in pts) or min(p.y for p in pts) - edge_y < mm(1.0):
        B.b.Remove(t)
B.save(OUT)

# KiCad 10 keeps net classes in the project file: write io.kicad_pro (the DSN export for Freerouting reads it)
pro = json.load(open(os.path.join(D, "..", "core", "core.kicad_pro")))
cls = lambda n, w, cl, vd, vdr: {"clearance": cl, "name": n, "pcb_color": "rgba(0, 0, 0, 0.000)", "priority": -1,
                                 "schematic_color": "rgba(0, 0, 0, 0.000)", "track_width": w, "tuning_profile": "",
                                 "via_diameter": vd, "via_drill": vdr}
pro["net_settings"]["classes"] = [cls("Default", 0.25, 0.2, 0.6, 0.3), cls("GND", 0.5, 0.2, 0.8, 0.4),
                                  cls("Power", 0.5, 0.2, 0.8, 0.4), cls("PowerBus", 1.2, 0.2, 1.0, 0.5), cls("PowerBus1", 1.0, 0.2, 1.0, 0.5),
                                  cls("BLM", 0.6, 0.25, 0.8, 0.4)]
pro["net_settings"]["netclass_patterns"] = [{"netclass": c, "pattern": p} for p, c in
    (("GND", "GND"), ("+5V", "Power"), ("+3V3", "Power"), ("VIN", "PowerBus"), ("VSW", "PowerBus"), ("+5V_P", "PowerBus"),
     ("+5V_BLM", "BLM"))] + [{"netclass": "PowerBus1", "pattern": n} for n in ("+5V_USB", "BK1_SW", "BK2_SW", "BK3_SW")] + \
    [{"netclass": "BLM", "pattern": "VBH%d" % k} for k in range(1, 5)]
pro["meta"]["filename"] = "io.kicad_pro"
json.dump(pro, open(os.path.join(D, "io.kicad_pro"), "w"), indent=2)
