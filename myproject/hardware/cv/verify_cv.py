# Reads cv.kicad_pcb back: every pad against expected_nets.json, plus circuit checks against the datasheets
# (TLV5630 SLAS269F pin table, OPA4171 quad pinout, Murata NMA SIP pinout, LM4040 SOT-23, 74HC595) and the
# firmware (aout.c AOUT_IF_TLV5630 on J19 RC1, CV_GATE_SR: gate 1 = D7 = QH).
import json, os, sys, pcbnew
D = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.LoadBoard(os.path.join(D, "cv.kicad_pcb"))
exp = json.load(open(os.path.join(D, "expected_nets.json")))
got = {"%s.%s" % (f.GetReference(), p.GetNumber()): p.GetNetname() for f in b.GetFootprints() for p in f.Pads() if p.GetNumber()}
val = {f.GetReference(): f.GetValue() for f in b.GetFootprints()}
err = 0
def fail(*a):
    global err
    print(*a); err += 1
for k, v in exp.items():
    if got.get(k) != v: fail("MISMATCH", k, v, got.get(k))
def two(r): return {got.get(r + ".1"), got.get(r + ".2")}
def part_between(prefix, a, b_, value):
    return [r for r in val if r.startswith(prefix) and not r.startswith("RV") and two(r) == {a, b_} and val[r].split()[0] == value]

# TLV5630 (DW): 1 DGND 2 DIN 3 SCLK 4 FS 5 PRE 6-9 OUTE-H 10 AGND 11 AVDD 12-15 OUTA-D 16 REF 17 MODE 18 LDAC 19 DOUT 20 DVDD
dac = {"1": "GND", "2": "DAC_DIN", "3": "DAC_SCLK", "4": "DAC_FS", "5": "+5V", "10": "GND", "11": "+5VA", "16": "VREF",
       "17": "+5V", "18": "GND", "20": "+5V"}
for i, L in enumerate("EFGH"): dac[str(6 + i)] = "DAC_" + L
for i, L in enumerate("ABCD"): dac[str(12 + i)] = "DAC_" + L
for pin, n in dac.items():
    if got.get("U1." + pin) != n: fail("TLV5630 pin", pin, got.get("U1." + pin), "!=", n)
if not part_between("C", "VREF", "GND", "4.7uF") or not part_between("C", "VREF", "GND", "100pF"): fail("REF decoupling")
# core J19: 6 SO -> DIN, 7/8 SC -> SCLK, 10 RC1 -> FS (AOUT_SPI 2, AOUT_SPI_RC_PIN 0); 1/2 GND
for pin, n in {"1": "GND", "2": "GND", "6": "DAC_DIN", "7": "DAC_SCLK", "8": "DAC_SCLK", "10": "DAC_FS"}.items():
    if got.get("J1." + pin) != n: fail("J19 pin", pin)
for pin in ("3", "4"):
    if got.get("J1." + pin): fail("J19 +5V of the core must stay open")
# op-amps OPA4171 (SOIC-14): channel k: +in = DAC k, out -1k- CVk, CVk -15k- G, trimmer 2k G -> INV, INV -15k- GND,
# INV -30k- BIPk (to the uni/bipolar switch: GND or VREF10),
# INV -390k- W, W = wiper of the 100k between VREF and VNEG, 100 pF out -> INV
OPA = {"A": ("1", "2", "3"), "B": ("7", "6", "5"), "C": ("8", "9", "10"), "D": ("14", "13", "12")}
for u, chans in (("U2", (1, 2, 3, 4)), ("U3", (5, 6, 7, 8))):
    if got[u + ".4"] != "+12V" or got[u + ".11"] != "-12V": fail(u, "supply")
    for r in val:                               # gain-setting resistors must be the 0.1 % thin-film parts
        if r.startswith("R") and not r.startswith("RV") and val[r].split()[0] in ("15k", "30k") and (two(r) & {"CV%d_INV" % k for k in range(1, 9)} or "_G" in "".join(two(r))) and "0.1%" not in val[r]: fail(r, "not 0.1 %")
    for amp, k in zip("ABCD", chans):
        o, m, p = (got["%s.%s" % (u, x)] for x in OPA[amp])
        if p != "DAC_" + "ABCDEFGH"[k - 1]: fail("CV%d +in" % k, p)
        if not part_between("R", o, "CV%d" % k, "1k"): fail("CV%d 1k out" % k)
        if not part_between("R", "CV%d" % k, "CV%d_G" % k, "15k"): fail("CV%d Rf" % k)
        if not part_between("R", m, "GND", "15k"): fail("CV%d Rg" % k)
        if not part_between("R", m, "CV%d_BIP" % k, "30k"): fail("CV%d Rb (bipolar)" % k)
        if not part_between("R", m, "CV%d_W" % k, "390k"): fail("CV%d Ro" % k)
        if not part_between("C", o, m, "100pF"): fail("CV%d Cc" % k)
        rg, ro = "RV%d" % (2 * k), "RV%d" % (2 * k - 1)
        if (got[rg + ".1"], got[rg + ".2"], got[rg + ".3"]) != ("CV%d_G" % k, m, m) or not val[rg].startswith("2k"): fail("CV%d gain trimmer" % k)
        if (got[ro + ".1"], got[ro + ".2"], got[ro + ".3"]) != ("VREF", "CV%d_W" % k, "VNEG") or not val[ro].startswith("100k"): fail("CV%d offset trimmer" % k)
# +10 V reference: LM4040 10 V (1 cathode, 2/3 anode) from +12 V via 2.2k, RC 1k + 10 uF, OPA171 follower
if (got["U7.1"], got["U7.2"], got["U7.3"]) != ("VR10_RAW", "GND", "GND") or not val["U7"].startswith("LM4040") or "10" not in val["U7"]: fail("LM4040 10 V")
if not part_between("R", "+12V", "VR10_RAW", "2.2k") or not part_between("R", "VR10_RAW", "VR10_F", "1k") or not part_between("C", "VR10_F", "GND", "10uF"): fail("10 V feed / filter")
if (got["U8.1"], got["U8.2"], got["U8.3"], got["U8.4"], got["U8.5"]) != ("VREF10", "-12V", "VR10_F", "VREF10", "+12V"): fail("OPA171 follower")
# NMA0512SC SIP: 1 +Vin 2 -Vin 4 -Vout 5 0V 6 +Vout
if (got["U5.1"], got["U5.2"], got["U5.4"], got["U5.5"], got["U5.6"]) != ("+5V", "GND", "-12V_R", "GND", "+12V_R"): fail("NMA pinout")
# supply filter per rail: ferrite, then 10R, then 22 uF
for n in ("+12V", "-12V"):
    if not part_between("R", n + "_F", n, "10") or not part_between("C", n, "GND", "22uF") or not part_between("FB", n + "_R", n + "_F", "600R@100MHz"): fail(n, "filter")
# LM4040 SOT-23: 1 cathode (GND), 2 anode (-2.5 V), 3 die -> anode; 4.7k from -12 V
if (got["U6.1"], got["U6.2"], got["U6.3"]) != ("GND", "VNEG", "VNEG") or not part_between("R", "-12V", "VNEG", "4.7k"): fail("LM4040")
# 74HC595 = DOUT SR 4 (after the IO board's 595 on IO J12: 6 SO_EXT, 7/8 SC, 10 RC1)
s595 = {"8": "GND", "10": "+5V", "11": "SR_CLK", "12": "SR_RCLK", "13": "GND", "14": "SR_SER", "16": "+5V"}
for g, pin in {1: "7", 2: "6", 3: "5", 4: "4", 5: "3", 6: "2", 7: "1", 8: "15"}.items():
    s595[pin] = "GATE%d_Q" % g
    if not part_between("R", "GATE%d_Q" % g, "GATE%d" % g, "1k"): fail("gate", g, "1k")
    if not part_between("C", "GATE%d" % g, "GND", "1nF"): fail("gate", g, "1nF edge filter")
for pin, n in s595.items():
    if got.get("U4." + pin) != n: fail("74HC595 pin", pin, got.get("U4." + pin))
for pin, n in {"1": "GND", "2": "GND", "6": "SR_SER", "7": "SR_CLK", "8": "SR_CLK", "10": "SR_RCLK"}.items():
    if got.get("J2." + pin) != n: fail("SRIO pin", pin)
# jack ribbon 2x20: CVk on 2k-1 with GND on 2k, gates 17-24, GND 25, BIP1-8 26-33, then GND/+10V/GND/+5V/GND/+5V/GND
# (same table in ../cvjack/verify_cvjack.py)
for k in range(1, 9):
    if got["J4.%d" % (2 * k - 1)] != "CV%d" % k or got["J4.%d" % (2 * k)] != "GND": fail("J4 CV", k)
    if got["J4.%d" % (16 + k)] != "GATE%d" % k: fail("J4 gate", k)
    if got["J4.%d" % (25 + k)] != "CV%d_BIP" % k: fail("J4 BIP", k)
for pin, n in {25: "GND", 34: "GND", 35: "VREF10", 36: "GND", 37: "+5V", 38: "GND", 39: "+5V", 40: "GND"}.items():
    if got["J4.%d" % pin] != n: fail("J4 pin", pin)
if got["J3.1"] != "+5V" or got["J3.2"] != "GND": fail("J3 power")
print("checked", len(exp), "pads ->", "OK" if err == 0 else "%d ERRORS" % err)
sys.exit(1 if err else 0)
