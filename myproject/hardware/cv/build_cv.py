# CV board (branch io-board): 8x CV (TLV5630 = MBHP_AOUT_NG, AOUT_IF_TLV5630 on core J19) + 8 gates (74HC595 = DOUT SR 4,
# chained after the IO board's 74HC595 via IO J12). Lies flat on the floor left of the core, 5 mm standoffs; three of
# its holes carry the IO board's posts (../case/rear_layout.json io_holes inside the CV area). Plan: ../io/OPZET.md.
# Board coordinates: x from the left end (case X - 10), y from the REAR edge (y = 0, case Y 159.259) to the front.
#
# Per CV channel (non-inverting amp, OPA4171 on +-12 V from a Murata NMA0512SC):
#   DAC out -> +in;  -in -15k- GND;  -in -30k- BIPk (uni/bipolar slide switch on the jack board: GND or +10 V);  out -1k- jack node (short-circuit proof), feedback from the jack node:
#   jack -15k- gain trimmer 2k (rheostat) - -in;  100 pF out -> -in (stable into cable capacitance);
#   offset: 100k trimmer between VREF (DAC REF, +2.048 V) and VNEG (LM4040 -2.5 V), wiper -390k- -in.
#   15k || 30k = 10.0k to a low-impedance node in both switch positions, so the gain is the same:
#   gain = 1 + Rf/10.0k + Rf/Ro = 2.54..2.74 (target 2.604: 65536 = 128 semitones = 10.667 V at 1 V/oct, DAC FS 4.096 V)
#   offset = -Vwiper * Rf/Ro = +100..-85 mV (DAC zero-scale error up to +-30 mV x 2.6). Fine tuning: SEQ CV calibration.
#   bipolar: BIPk = +10 V (LM4040 10 V + OPA171 buffer) shifts by -10 V * Rf/30k = -5.21 V: -5.21 .. +5.45 V
#   (unipolar 0 .. 10.67 V). The CV LED (bicolour, jack board) loads the jack node by < 1.3 mA, inside the loop.
# Run with KiCad's Python (../route.sh cv).
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import pcbnew
from boardlib import Board, OX, OY

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "cv.kicad_pcb")
CVL = json.load(open(os.path.join(D, "..", "case", "cv_layout.json")))
RL = json.load(open(os.path.join(D, "..", "case", "rear_layout.json")))
X0, X1, Y0, Y1 = CVL["cv_board"]
W, H = round(X1 - X0, 3), round(Y1 - Y0, 3)
B = Board(W, H)
P = B.place

def mm(v): return pcbnew.FromMM(v)
def V(x, y): return pcbnew.VECTOR2I_MM(OX + x, OY + y)

def PC(lib, name, ref, cx, cy, rot=0.0, **kw):
    """place a footprint with the centre of its courtyard at (cx, cy)"""
    f = P(lib, name, ref, cx, cy, rot=rot, **kw)
    bb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    c = bb.Centre()
    f.Move(pcbnew.VECTOR2I(V(cx, cy).x - c.x, V(cx, cy).y - c.y))
    return f

R0805 = ("Resistor_SMD", "R_0805_2012Metric")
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
# DAC: TLV5630IDW (SOIC-20W), rotated 180 deg: OUTA-D (12-15) face U2 on the left, the digital pins (1-5) face J1.
# 1 DGND, 2 DIN, 3 SCLK, 4 FS, 5 PRE (low = preset, tied high), 6-9 OUTE-H, 10 AGND, 11 AVDD, 12-15 OUTA-D, 16 REF,
# 17 MODE (high = uC mode: FS frames each 16-bit word, as aout.c drives it), 18 LDAC (low = outputs follow), 19 DOUT, 20 DVDD
DX, DY = 51.0, 24.0
P("Package_SO", "SOIC-20W_7.5x12.8mm_P1.27mm", "U1", DX, DY, rot=180, value="TLV5630IDW",
  padnets={"1": "GND", "2": "DAC_DIN", "3": "DAC_SCLK", "4": "DAC_FS", "5": "+5V", "6": "DAC_E", "7": "DAC_F", "8": "DAC_G",
           "9": "DAC_H", "10": "GND", "11": "+5VA", "12": "DAC_A", "13": "DAC_B", "14": "DAC_C", "15": "DAC_D", "16": "VREF",
           "17": "+5V", "18": "GND", "20": "+5V"})
C(41.5, 15.0, "+5VA", "GND", "10uF", rot=0, big=True)
C(41.5, 17.5, "+5VA", "GND", "100nF", rot=0)
C(41.5, 24.6, "VREF", "GND", "100pF", rot=0)              # datasheet fig. 13: 1-10 uF || 100 pF on REF (internal ref)
C(41.5, 27.0, "VREF", "GND", "4.7uF", rot=0, big=True)
C(41.5, 30.5, "+5V", "GND", "100nF", rot=0)               # DVDD
C(60.5, 31.5, "+5V", "GND", "100nF", rot=0)               # DVDD / PRE / MODE side
P("Inductor_SMD", "L_0805_2012Metric", "FB3", 41.5, 11.5, rot=0, value="600R@100MHz", padnets={"1": "+5V", "2": "+5VA"})

# ---------------------------------------------------------------------------------------------------------------------
# op-amps: U2 = CV1-4 (DAC A-D), U3 = CV5-8 (DAC E-H). OPA4171AID (SOIC-14, rail-to-rail out, 36 V):
# A: 1 out 2 -in 3 +in | B: 5 +in 6 -in 7 out | C: 8 out 9 -in 10 +in | D: 12 +in 13 -in 14 out | 4 V+ 11 V-
OPA = {"A": ("1", "2", "3"), "B": ("7", "6", "5"), "C": ("8", "9", "10"), "D": ("14", "13", "12")}
OY_ = 24.0
TRIM_Y, TRIM_X0, TRIM_DX = 39.5, 6.0, 12.0
for u, ox, chans in (("U2", 22.0, (1, 2, 3, 4)), ("U3", 80.0, (5, 6, 7, 8))):
    pn = {"4": "+12V", "11": "-12V"}
    for amp, k in zip("ABCD", chans):
        o, m, p = OPA[amp]
        pn.update({o: "CV%d_OUT" % k, m: "CV%d_INV" % k, p: "DAC_%s" % "ABCDEFGH"[k - 1]})
    P("Package_SO", "SOIC-14_3.9x8.7mm_P1.27mm", u, ox, OY_, value="OPA4171AID", padnets=pn)
    C(ox - 5.6, OY_, "+12V", "GND", "100nF", rot=0)
    C(ox + 5.6, OY_, "-12V", "GND", "100nF", rot=0)
    # channel blocks: A top-left, B bottom-left, C bottom-right, D top-right; nearest the chip first
    for amp, k in zip("ABCD", chans):
        side = -1 if amp in "AB" else 1
        y = OY_ - 4.5 if amp in "AD" else OY_ + 4.5
        parts = [("CV%d_OUT" % k, "CV%d_INV" % k, "100pF", "C"), ("CV%d_INV" % k, "GND", "15k 0.1% 25ppm", "R"),
                 ("CV%d_W" % k, "CV%d_INV" % k, "390k", "R"), ("CV%d_OUT" % k, "CV%d" % k, "1k", "R"),
                 ("CV%d" % k, "CV%d_G" % k, "15k 0.1% 25ppm", "R"),
                 ("CV%d_INV" % k, "CV%d_BIP" % k, "30k 0.1% 25ppm", "R")]   # gain-setting parts: thin film (drift < 1 cent / 10 K)
        for i, (a, b, val, kind) in enumerate(parts):
            (C if kind == "C" else R)(ox + side * (6.5 + 2.0 * i), y, a, b, val)
    # trimmers (Bourns 3224W-1, 11 turns, adjust from the top): offset (100k, 1 = VREF, 3 = VNEG, 2 = wiper) and
    # gain (2k rheostat: 1 = from the 15k, 2 + 3 = -in)
    for k in chans:
        tx = TRIM_X0 + TRIM_DX * (k - 1)
        P("Potentiometer_SMD", "Potentiometer_Bourns_3224W_Vertical", "RV%d" % (2 * k - 1), tx, TRIM_Y, value="100k OFS%d" % k,
          padnets={"1": "VREF", "2": "CV%d_W" % k, "3": "VNEG"})
        P("Potentiometer_SMD", "Potentiometer_Bourns_3224W_Vertical", "RV%d" % (2 * k), tx + 6.0, TRIM_Y, value="2k GAIN%d" % k,
          padnets={"1": "CV%d_G" % k, "2": "CV%d_INV" % k, "3": "CV%d_INV" % k})

# ---------------------------------------------------------------------------------------------------------------------
# +-12 V: Murata NMA0512SC (SIP, 1 +Vin, 2 -Vin, 4 -Vout, 5 0V, 6 +Vout; +-42 mA, unregulated, ~100 kHz).
# Per rail: 10 uF -> ferrite (MHz spikes) -> 10R + 22 uF 1206 (RC ~1-2.5 kHz with the DC-bias loss: the 100 kHz ripple
# drops 30-40 dB). Load ~8 mA (+) / 6 mA (-): 0.06-0.08 V across the 10R; the NMA gives ~+-13 V at this light load.
# The isolated output common is tied to GND here (one ground; the jacks' sleeves are GND).
PC("Converter_DCDC", "Converter_DCDC_Murata_NMAxxxxSC_THT", "U5", 22.0, 6.0, rot=90, value="NMA0512SC",
   padnets={"1": "+5V", "2": "GND", "4": "-12V_R", "5": "GND", "6": "+12V_R"})
C(10.0, 12.5, "+5V", "GND", "10uF", rot=0, big=True)
C(35.0, 12.5, "+12V_R", "GND", "10uF", rot=0, big=True)
C(30.0, 12.5, "-12V_R", "GND", "10uF", rot=0, big=True)
P("Inductor_SMD", "L_0805_2012Metric", "FB1", 36.0, 3.5, rot=0, value="600R@100MHz", padnets={"1": "+12V_R", "2": "+12V_F"})
P("Inductor_SMD", "L_0805_2012Metric", "FB2", 36.0, 7.5, rot=0, value="600R@100MHz", padnets={"1": "-12V_R", "2": "-12V_F"})
P(*R0805, nref("R"), 40.0, 3.5, rot=0, padnets={"1": "+12V_F", "2": "+12V"}, value="10")
P(*R0805, nref("R"), 40.0, 7.5, rot=0, padnets={"1": "-12V_F", "2": "-12V"}, value="10")
P("Capacitor_SMD", "C_1206_3216Metric", "C97", 44.5, 3.5, rot=0, value="22uF 25V X5R", padnets={"1": "+12V", "2": "GND"})
P("Capacitor_SMD", "C_1206_3216Metric", "C98", 44.5, 7.5, rot=0, value="22uF 25V X5R", padnets={"1": "-12V", "2": "GND"})
# VNEG = -2.5 V: LM4040D25 (SOT-23: 1 cathode, 2 anode, 3 die - tied to the anode) from -12 V through 4.7k (~2 mA,
# the 8 offset trimmers draw 0.36 mA)
P("Package_TO_SOT_SMD", "SOT-23", "U6", 53.0, 5.0, value="LM4040D25", padnets={"1": "GND", "2": "VNEG", "3": "VNEG"})
R(57.0, 5.0, "-12V", "VNEG", "4.7k")
C(53.0, 9.0, "VNEG", "GND", "1uF", rot=0)

# +10 V for the bipolar switches: LM4040 10.0 V (SOT-23: 1 cathode, 2 anode, 3 die -> anode) from +12 V through 2.2k
# (1.3 mA), RC 1k + 10 uF (16 Hz) against reference noise, OPA171 buffer (SOT-23-5: 1 out, 2 V-, 3 +in, 4 -in, 5 V+):
# the load (0..8 x 0.36 mA, depends on the switches) does not move the reference. No capacitor on the output (stability).
P("Package_TO_SOT_SMD", "SOT-23-5", "U8", 99.0, 4.5, value="OPA171AIDBVR",
  padnets={"1": "VREF10", "2": "-12V", "3": "VR10_F", "4": "VREF10", "5": "+12V"})
C(94.5, 3.0, "+12V", "GND", "100nF", rot=0)
C(102.8, 7.6, "-12V", "GND", "100nF", rot=0)
P("Package_TO_SOT_SMD", "SOT-23", "U7", 95.0, 9.5, value="LM4040C10", padnets={"1": "VR10_RAW", "2": "GND", "3": "GND"})
R(91.5, 9.5, "+12V", "VR10_RAW", "2.2k")
C(95.0, 13.0, "VR10_RAW", "GND", "1uF", rot=0)
R(99.0, 9.5, "VR10_RAW", "VR10_F", "1k")
C(99.0, 13.0, "VR10_F", "GND", "10uF", rot=0, big=True)

# 5 V in from the IO board (IO J7 "CV 5V": 1 +5V, 2 GND)
PC("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", "J3", 72.0, 5.0, rot=90, value="5V < IO J7",
   padnets={"1": "+5V", "2": "GND"})
P("Capacitor_SMD", "C_1206_3216Metric", "C99", 64.0, 5.0, rot=0, value="47uF 10V", padnets={"1": "+5V", "2": "GND"})

# ---------------------------------------------------------------------------------------------------------------------
# gates: 74HC595 (SOIC-16) = DOUT SR 4 (CV_GATE_SR1 4: gate 1 = D7 = QH ... gate 8 = D0 = QA), 1k series per output
# + 1 nF to GND behind it (before the ribbon): edges ~1 us instead of ~15 ns, so less crosstalk onto the CV wires
# 15 QA, 1-7 QB-QH, 8 GND, 9 QH' (end of chain), 10 /SRCLR, 11 SRCLK, 12 RCLK, 13 /OE, 14 SER, 16 VCC
QPIN = {1: "7", 2: "6", 3: "5", 4: "4", 5: "3", 6: "2", 7: "1", 8: "15"}
pn = {"8": "GND", "10": "+5V", "11": "SR_CLK", "12": "SR_RCLK", "13": "GND", "14": "SR_SER", "16": "+5V"}
for g, pin in QPIN.items():
    pn[pin] = "GATE%d_Q" % g
P("Package_SO", "SOIC-16_3.9x9.9mm_P1.27mm", "U4", 58.0, 45.9, rot=90, value="74HC595", padnets=pn)
C(51.8, 45.5, "+5V", "GND", "100nF")
for g in range(1, 9):
    R(65.0 + 2.0 * (g - 1), 43.7, "GATE%d_Q" % g, "GATE%d" % g, "1k")
    C(65.0 + 2.0 * (g - 1), 46.9, "GATE%d" % g, "GND", "1nF")

# ---------------------------------------------------------------------------------------------------------------------
# ribbon headers along the front edge (in front of the IO board)
def idc(ref, n, cx, pins, value):
    return PC("Connector_IDC", "IDC-Header_2x%02d_P2.54mm_Vertical" % n, ref, cx, H - 5.0, rot=90, padnets=pins, value=value)
# J4 -> jack board (2x20, same pinout there): every CV between two GND wires, the 8 gates, GND, the 8 switch lines
# BIP1-8, GND, +10 V, GND, +5 V (gate LED drivers), GND, +5 V, GND
j4 = {}
for k in range(1, 9):
    j4[str(2 * k - 1)] = "CV%d" % k; j4[str(2 * k)] = "GND"
    j4[str(16 + k)] = "GATE%d" % k
    j4[str(25 + k)] = "CV%d_BIP" % k
j4.update({"25": "GND", "34": "GND", "35": "VREF10", "36": "GND", "37": "+5V", "38": "GND", "39": "+5V", "40": "GND"})
idc("J4", 20, 31.0, j4, "CV/GATE > JACKS")
# J2 <- IO J12 (SRIO out: 1/2 GND, 3/4 +5V, 5 SI, 6 SO, 7/8 SC, 9 RC2, 10 RC1); +5V comes from J3, SI not used here
idc("J2", 5, 72.5, {"1": "GND", "2": "GND", "6": "SR_SER", "7": "SR_CLK", "8": "SR_CLK", "10": "SR_RCLK"}, "SRIO < IO J12")
# J1 <- core J19 (AOUT SPI, 5 V through the core's 74HCT541: 6 SO, 7/8 SC, 10 RC1); core +5V (3/4) left open
idc("J1", 5, 95.0, {"1": "GND", "2": "GND", "6": "DAC_DIN", "7": "DAC_SCLK", "8": "DAC_SCLK", "10": "DAC_FS"}, "AOUT < CORE J19")

# ---------------------------------------------------------------------------------------------------------------------
# mounting: the IO posts that stand on this board + one more corner (M3, floor standoffs 5 mm under every hole)
holes = [(round(RL["io_x0"] + hx - X0, 3), round(Y1 - (RL["io_rear_y"] - hy), 3)) for hx, hy in RL["io_holes"]]
holes = [(x, y) for x, y in holes if 0 < x < W and 0 < y < H] + [(4.0, 4.0)]
for i, (hx, hy) in enumerate(holes):
    P("MountingHole", "MountingHole_3.2mm_M3", "H%d" % (i + 1), hx, hy, value="M3")
    B.keepout(hx, hy, 3.5, 3.5, nofill=True, round_=True)
print("holes", holes)

def text(t, x, y, size=1.0, rot=0):
    s = pcbnew.PCB_TEXT(B.b); s.SetText(t); s.SetLayer(pcbnew.F_SilkS)
    s.SetPosition(V(x, y)); s.SetTextSize(pcbnew.VECTOR2I_MM(size, size))
    s.SetTextThickness(mm(size * 0.15)); s.SetTextAngleDegrees(rot); B.b.Add(s)
for k in range(1, 9):
    tx = TRIM_X0 + TRIM_DX * (k - 1)
    text("O%d" % k, tx, TRIM_Y - 3.6, 0.9); text("G%d" % k, tx + 6.0, TRIM_Y - 3.6, 0.9)
text("SEQ4 CV BOARD - 8x CV (TLV5630) + 8 GATES", 70.0, 15.5, 1.0)

for f_ in B.b.GetFootprints():
    if f_.GetReference().startswith("RV"):        # the O1/G1 ... labels above the trimmers replace their references
        f_.Reference().SetLayer(pcbnew.F_Fab)
    if f_.GetReference().startswith("U"):
        for p in f_.Pads():
            if p.GetNetname() == "GND" and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
ds = B.b.GetDesignSettings()
ds.m_TrackMinWidth = mm(0.127)
B.gnd_fanout()
B.save(OUT)

pro = json.load(open(os.path.join(D, "..", "core", "core.kicad_pro")))
cls = lambda n, w, cl, vd, vdr: {"clearance": cl, "name": n, "pcb_color": "rgba(0, 0, 0, 0.000)", "priority": -1,
                                 "schematic_color": "rgba(0, 0, 0, 0.000)", "track_width": w, "tuning_profile": "",
                                 "via_diameter": vd, "via_drill": vdr}
pro["net_settings"]["classes"] = [cls("Default", 0.25, 0.2, 0.6, 0.3), cls("GND", 0.5, 0.2, 0.8, 0.4),
                                  cls("Power", 0.5, 0.25, 0.8, 0.4)]
pro["net_settings"]["netclass_patterns"] = [{"netclass": c, "pattern": p} for p, c in
    (("GND", "GND"), ("+5V", "Power"), ("+5VA", "Power"), ("+12V", "Power"), ("-12V", "Power"), ("+12V_R", "Power"),
     ("-12V_R", "Power"), ("+12V_F", "Power"), ("-12V_F", "Power"))]
pro["meta"]["filename"] = "cv.kicad_pro"
json.dump(pro, open(os.path.join(D, "cv.kicad_pro"), "w"), indent=2)
