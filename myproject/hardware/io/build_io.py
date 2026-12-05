# IO board (branch io-board): MIDI 4 IN / 4 OUT (port 4 on DIN-8 for a BLM), 4x IIC-MIDI OUT (PIC16F88, ucapps
# MBHP_IIC_MIDI "OUT only"), USB-C, full-size SD, 5 V input with reverse protection and distribution, footswitch, reset,
# status LEDs, SRIO extension (1x 74HC165 = DIN SR 16, 1x 74HC595 = DOUT SR 3). Plan: OPZET.md.
# Connector positions come from the case model (../case/rear_layout.json, written by gen_solidcraft.py), so board and
# rear wall always match. Board coordinates: x from the left end (case X - 20), y from the REAR edge (y = 0) to the front.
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
# switch (panel rocker, wired), footswitch, reset, LEDs.
xu = ITEM["USB"]
# USB-C GCT USB4085-GF-A (all THT, USB 2.0): mouth 2.5 mm beyond the edge = flush with the outside of the 2 mm rear plate.
# CC1/CC2 5.1k to GND = device (needed for C-to-C cables). A6/B6 D+, A7/B7 D-, VBUS A4/A9/B4/B9, GND A1/A12/B1/B12.
usbc = P("Connector_USB", "USB_C_Receptacle_GCT_USB4085", "J1", xu + 2.975, 6.1, rot=180, value="USB-C",
  padnets={"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "A4": "USB_VBUS", "A9": "USB_VBUS", "B4": "USB_VBUS",
           "B9": "USB_VBUS", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DM", "B7": "USB_DM", "A5": "USB_CC1", "B5": "USB_CC2",
           "SH": "USB_SH"})
for pad in usbc.Pads():                         # 0.85 mm pitch, 0.7 mm pads: 0.15 mm gap by design (JLCPCB min 0.1 mm)
    if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and pad.GetNumber() != "SH": pad.SetLocalClearance(pcbnew.FromMM(0.12))
R(xu - 2.0, 11.5, "USB_CC1", "GND", "5.1k")
R(xu + 2.0, 11.5, "USB_CC2", "GND", "5.1k")
# shell not hard on GND (no ground loop via the computer into the CV outputs): 1M || 4.7nF to GND
C(xu + 7.0, 9.0, "USB_SH", "GND", "4.7nF", rot=90)
R(xu + 7.0, 13.0, "USB_SH", "GND", "1M", rot=90)
xs = ITEM["SD"]
# full-size SD, Hirose DM1AA-SF-PEJ(72) push-push: card mouth flush with the outside of the rear plate (2.5 mm beyond
# the edge). SPI: 1 CS (DAT3), 2 DI (CMD), 3/6 VSS, 4 VDD, 5 CLK, 7 DO (DAT0); 8/9 (DAT1/2) and CP/SW/WP unused.
P("Connector_Card", "SD_Hirose_DM1AA_SF_PEJ82", "J2", xs, 12.75, rot=180, value="SD DM1AA",
  padnets={"1": "SD_CS", "2": "SD_DI", "3": "GND", "4": "+3V3", "5": "SD_CLK_R", "6": "GND", "7": "SD_DO", "SH": "GND"})
# 33R in the clock where the ~25 cm ribbon from the core arrives: damps ringing on the card's CLK input (10.5 MHz)
R(377.5, 32.5, "SD_CLK", "SD_CLK_R", "33")
C(xs - 5.0, 32.5, "+3V3", "GND", "100nF")
C(xs - 1.0, 32.5, "+3V3", "GND", "10uF", big=True)
xd = ITEM["DC 5V"]
# DC jack = Same Sky PJ-005A, panel mount (5/16"-32 thread, nut on the outside of the rear plate), wired - not on this
# board. Wiring: jack centre pin (1, +5 V) -> rocker switch -> J4.1; jack sleeve (2, GND) -> J4.2; pin 3 (switch) open.
# The jack body hangs behind the plate above this board (centre 6.5 mm above it), nothing tall underneath.
# power path: J4 (switched DC +) -> P-MOSFET reverse protection (drain in, source out, gate to GND) -> +5V
P("Connector_JST", "JST_VH_B2P-VH_1x02_P3.96mm_Vertical", "J4", ITEM["Power"] - 1.98, 25.0, value="DC IN (SW)",
  padnets={"1": "VSW", "2": "GND"})
P("Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm", "Q1", xd + 1.0, 25.5, rot=0, value="AO4407A",
  padnets={"1": "+5V_P", "2": "+5V_P", "3": "+5V_P", "4": "Q1_G", "5": "VSW", "6": "VSW", "7": "VSW", "8": "VSW"})
# +5V_P = power bus (2 mm tracks: LEDs/OLEDs ~3-4 A to the left PCB); the logic +5V of this board hangs on it by a ferrite
P("Inductor_SMD", "L_0805_2012Metric", "FB1", xd - 9.0, 36.0, rot=90, value="600R@100MHz 2A", padnets={"1": "+5V_P", "2": "+5V"})
C(xd - 12.5, 36.0, "+5V", "GND", "10uF", big=True)
R(xd - 3.8, 30.5, "Q1_G", "GND", "10k")
P("Diode_SMD", "D_SMB", "D5", xd - 3.0, 37.0, rot=0, value="SMBJ5.0A", padnets={"1": "+5V_P", "2": "GND"})
P("Capacitor_SMD", "CP_Elec_8x10.5", "C99", xd - 12.0, 26.0, rot=0, value="470uF 10V", padnets={"1": "+5V_P", "2": "GND"})
# outputs (wires): core J2, left PCB J7 (KK396, LEDs + OLEDs), CV board
P("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", "J5", 389.5, 46.0, rot=90, value="CORE J2",
  padnets={"1": "+5V_P", "2": "GND"})
P("Connector_JST", "JST_VH_B2P-VH_1x02_P3.96mm_Vertical", "J6", 398.0, 46.0, value="LEFT J7 5V",
  padnets={"1": "+5V_P", "2": "GND"})
P("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", "J7", 407.5, 46.0, rot=90, value="CV 5V",
  padnets={"1": "+5V_P", "2": "GND"})
P("Connector_PinHeader_2.54mm", "PinHeader_1x05_P2.54mm_Vertical", "J8", xu - 5.08, 18.3, rot=90, value="USB > DISCOVERY CN5",
  padnets={"1": "USB_VBUS", "2": "USB_DM", "3": "USB_DP", "4": "GND", "5": "GND"})

xf = ITEM["Footswitch"]
P("Connector_Audio", "Jack_6.35mm_Neutrik_NMJ6HCD2_Horizontal", "J9", xf - 8.115, EDGE - 2.0 + 19.7, rot=90, value="FOOTSWITCH",
  padnets={"T": "FSW", "S": "GND"})
xr = ITEM["Reset"]
P("Button_Switch_THT", "SW_Tactile_SPST_Angled_PTS645Vx31-2LFS", "SW1", xr - 2.25, EDGE + 3.15, value="RESET",
  padnets={"1": "NRST", "2": "GND"})
P("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", "J10", xr - 1.27, 12.5, rot=90, value="NRST > SK1.6",
  padnets={"1": "NRST", "2": "GND"})
# LEDs: Kingbright L-1553 5x5 mm square, flat top, lying with the leads bent 90 deg (pads = 5 mm round LED, Z 3 mm);
# the front sits flush with the outside of the rear plate (2.5 mm beyond the edge). Anode = pad 2. 330R: ~9 mA.
FLUSH_FACE = EDGE - 2.0
LEDS = [("LED MIDI out", "LED_MO"), ("LED MIDI in", "LED_MI"), ("LED Beat", "LED_BT"), ("LED Power", "+5V")]
LED_PN = {"LED MIDI out": "L-1553YDT", "LED MIDI in": "L-1553IDT", "LED Beat": "L-1553EDT", "LED Power": "L-1553GDT"}
for i, (nm, drv) in enumerate(LEDS):
    x = ITEM[nm]
    P("LED_THT", "LED_D5.0mm_Horizontal_O1.27mm_Z3.0mm", "LED%d" % (i + 1), x + 1.27, FLUSH_FACE + 9.87, rot=180,
      value=LED_PN[nm], padnets={"1": "GND", "2": "LED%d_A" % (i + 1)})
    R(x, 13.5, drv, "LED%d_A" % (i + 1), "330")

# ---------------------------------------------------------------------------------------------------------------------
# SRIO extension after column 4 (J2 SRIO_DN, 1/2 GND, 3/4 +5V, 5 SI, 6 SO, 7/8 SC, 9 RC2, 10 RC1):
# U9 74HC165 = DIN SR 16 (D0 footswitch, D1-D7 spare on J13), U10 74HC595 = DOUT SR 3 (QA MIDI out, QB MIDI in, QC beat)
# J12 = SRIO out to the CV board (its 74HC595 for the gates = DOUT SR 4; SI back from there is pulled up here).
SX0 = ITEM["Footswitch"] - 27.6                 # SRIO block left of the footswitch jack
srio = lambda si, so: {"1": "GND", "2": "GND", "3": "+5V", "4": "+5V", "5": si, "6": so, "7": "SC", "8": "SC", "9": "RC2", "10": "RC1"}
def idc_h(ref, x, pins, value):
    """horizontal (right-angle) box header, the plug goes in from the FRONT edge; pin 1 at (x, y_pins)"""
    return P("Connector_IDC", "IDC-Header_2x05_P2.54mm_Horizontal", ref, x, H - 13.32, rot=-90, padnets=pins, value=value)
pn165 = {"1": "RC2", "2": "SC", "8": "GND", "9": "SI", "10": "SI_EXT", "15": "GND", "16": "+5V",
         "11": "FSW", "12": "EXT1", "13": "EXT2", "14": "EXT3", "3": "EXT4", "4": "EXT5", "5": "EXT6", "6": "EXT7"}
P("Package_SO", "SOIC-16_3.9x9.9mm_P1.27mm", "U9", SX0 - 8.5, 20.5, rot=90, value="74HC165", padnets=pn165)
C(SX0 - 1.5, 20.5, "+5V", "GND", "100nF")
pn595 = {"15": "LED_MO", "1": "LED_MI", "2": "LED_BT", "8": "GND", "9": "SO_EXT", "10": "+5V", "11": "SC", "12": "RC1",
         "13": "GND", "14": "SO", "16": "+5V"}
P("Package_SO", "SOIC-16_3.9x9.9mm_P1.27mm", "U10", SX0 - 8.5, 30.0, rot=90, value="74HC595", padnets=pn595)
C(SX0 - 8.5, 35.5, "+5V", "GND", "100nF", rot=0)
for i, n in enumerate(["FSW", "EXT1", "EXT2", "EXT3", "EXT4", "EXT5", "EXT6", "EXT7", "SI_EXT"]):
    R(SX0 + 0.5 + 2.9 * i, 30.0, "+5V", n, "10k")
P("Connector_PinHeader_2.54mm", "PinHeader_1x08_P2.54mm_Vertical", "J13", SX0 + 31.0, 30.0, rot=90, value="DIN EXT1-7 + GND",
  padnets={"1": "EXT1", "2": "EXT2", "3": "EXT3", "4": "EXT4", "5": "EXT5", "6": "EXT6", "7": "EXT7", "8": "GND"})
idc_h("J11", 432.0, srio("SI", "SO"), "SRIO IN < COL4 J2")
idc_h("J12", SX0 - 1.2, srio("SI_EXT", "SO_EXT"), "SRIO OUT > CV")

# core cables (right-angle box headers, ribbon from the front edge down to the core)
idc_h("J14", 175.0, {"1": "GND", "3": "MI2", "4": "MI1", "5": "MI4", "6": "MI3", "7": "MO2", "8": "MO1", "9": "MO4", "10": "MO3"},
      "MIDI > CORE J11E")                       # J11E pin 2 (+5V of the core) left open: this board has its own +5V
idc_h("J15", 240.0, {"1": "GND", "2": "GND", "3": "GND", "4": "GND", "5": "GND", "6": "IIC_SC", "7": "GND", "8": "IIC_SD", "9": "GND"},
      "IIC > CORE J4A")                         # pin 10 (+5V of the core) open, pull-ups 2.2k are on the core
idc_h("J16", 380.0, {"1": "GND", "2": "GND", "3": "+3V3", "4": "+3V3", "5": "SD_DO", "6": "SD_DI", "7": "SD_CLK", "8": "SD_CLK", "10": "SD_CS"},
      "SD > CORE J16")
# BLM configuration (2x8): both DIN-8 extra pins, +5V via polyfuse, GND, and the IN4 opto input - wire with jumpers once
# the midiphy pinout is known (OPZET.md)
blm = {"1": "BLMO_1", "2": "BLMI_1", "3": "BLMO_3", "4": "BLMI_3", "5": "BLMO_6", "6": "BLMI_6", "7": "BLMO_7", "8": "BLMI_7",
       "9": "BLMO_8", "10": "BLMI_8", "11": "+5V_BLM", "12": "+5V_BLM", "13": "GND", "14": "GND", "15": "MIN4_4", "16": "MIN4_5"}
P("Connector_PinHeader_2.54mm", "PinHeader_2x08_P2.54mm_Vertical", "J17", (PORT_X[4][0] + PORT_X[4][1]) / 2 - 8.89, 42.0, rot=90,
  value="BLM CONFIG", padnets=blm)
P("Fuse", "Fuse_1812_4532Metric", "F1", 390.5, 39.0, value="0.75A PTC", padnets={"1": "+5V_P", "2": "+5V_BLM"})

for i, (hx, hy) in enumerate(L["io_holes"]):
    P("MountingHole", "MountingHole_3.2mm_M3", "H%d" % (i + 1), hx, hy, value="M3")
    B.keepout(hx, hy, 3.5, 3.5, nofill=True, round_=True)

# ---------------------------------------------------------------------------------------------------------------------
def text(t, x, y, size=1.0, rot=0):
    s = pcbnew.PCB_TEXT(B.b); s.SetText(t); s.SetLayer(pcbnew.F_SilkS)
    s.SetPosition(V(x, y)); s.SetTextSize(pcbnew.VECTOR2I_MM(size, size))
    s.SetTextThickness(mm(size * 0.15)); s.SetTextAngleDegrees(rot); B.b.Add(s)
text("SEQ4 IO BOARD - ucapps MBHP_MIDI_IO / MBHP_IIC_MIDI", 305.0, H - 2.0, 1.0)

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
for name, w, cl in (("POWER", 2.0, 0.3), ("BLM", 0.6, 0.2)):
    nc = pcbnew.NETCLASS(name); nc.SetTrackWidth(mm(w)); nc.SetClearance(mm(cl)); nc.SetViaDiameter(mm(1.0 if w > 1 else 0.8))
    nc.SetViaDrill(mm(0.5 if w > 1 else 0.4)); ns.SetNetclass(name, nc)
for pat, name in (("VIN", "POWER"), ("VSW", "POWER"), ("+5V_P", "POWER"), ("+5V_BLM", "BLM")):
    ns.SetNetclassPatternAssignment(pat, name)
ns.RecomputeEffectiveNetclasses()
B.gnd_fanout()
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
                                  cls("Power", 0.5, 0.25, 0.8, 0.4), cls("PowerBus", 2.0, 0.3, 1.0, 0.5),
                                  cls("BLM", 0.6, 0.25, 0.8, 0.4)]
pro["net_settings"]["netclass_patterns"] = [{"netclass": c, "pattern": p} for p, c in
    (("GND", "GND"), ("+5V", "Power"), ("+3V3", "Power"), ("VIN", "PowerBus"), ("VSW", "PowerBus"), ("+5V_P", "PowerBus"),
     ("+5V_BLM", "BLM"))]
pro["meta"]["filename"] = "io.kicad_pro"
json.dump(pro, open(os.path.join(D, "io.kicad_pro"), "w"), indent=2)
