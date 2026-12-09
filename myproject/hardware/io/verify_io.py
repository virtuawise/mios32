# Reads io.kicad_pcb back: every pad against expected_nets.json, plus circuit checks against the ucapps schematics
# (mbhp_midi_io.pdf, mbhp_iic_midi_out_only.pdf) and the core connector pinouts (core/build_core.py, README).
import json, os, sys, pcbnew
D = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.LoadBoard(os.path.join(D, "io.kicad_pcb"))
exp = json.load(open(os.path.join(D, "expected_nets.json")))
got = {"%s.%s" % (f.GetReference(), p.GetNumber()): p.GetNetname() for f in b.GetFootprints() for p in f.Pads() if p.GetNumber()}
val = {f.GetReference(): f.GetValue() for f in b.GetFootprints()}
err = 0
def fail(*a):
    global err
    print(*a); err += 1
for k, v in exp.items():
    if got.get(k) != v: fail("MISMATCH", k, v, got.get(k))
def pads_on(net): return {k for k, v in got.items() if v == net}
def two(r): return {got.get(r + ".1"), got.get(r + ".2")}
def res_between(a, b, value):
    return [r for r in val if r.startswith("R") and two(r) == {a, b} and val[r] == value]
# core J11E (ucapps J11E / MBHP_MIDI_IO J1): 3 MI2, 4 MI1, 5 MI4, 6 MI3, 7 MO2, 8 MO1, 9 MO4, 10 MO3
for pin, n in {3: "MI2", 4: "MI1", 5: "MI4", 6: "MI3", 7: "MO2", 8: "MO1", 9: "MO4", 10: "MO3", 1: "GND"}.items():
    if got.get("J14.%d" % pin) != n: fail("J11E pin", pin, got.get("J14.%d" % pin))
if got.get("J14.2"): fail("J11E pin 2 (+5V of the core) must stay open")
for k in (1, 2, 3, 4):
    xi, xo = "X%d" % (2 * k - 1), "X%d" % (2 * k)
    u = "U%d" % k
    # MIDI IN: DIN4 -220- opto2 (anode), DIN5 = opto3, 1N4148 cathode on opto2 / anode on opto3, 6 = MIk + 1k to +5V,
    # 7 - 4.7k - GND, 8 +5V, 5 GND
    if not res_between(got[xi + ".4"], got[u + ".2"], "220"): fail("IN%d 220" % k)
    if got[xi + ".5"] != got[u + ".3"]: fail("IN%d DIN5-opto3" % k)
    d = [r for r in val if r.startswith("D") and got.get(r + ".1") == got[u + ".2"] and got.get(r + ".2") == got[u + ".3"]]
    if not d: fail("IN%d 1N4148" % k)
    if got[u + ".6"] != "MI%d" % k or not res_between("+5V", "MI%d" % k, "1k"): fail("IN%d output/pull-up" % k)
    if not res_between(got[u + ".7"], "GND", "4.7k") or got[u + ".8"] != "+5V" or got[u + ".5"] != "GND": fail("IN%d opto supply" % k)
    if got.get(xi + ".2") or got.get(xi + ".E"): fail("IN%d: DIN pin 2 / shield must not be grounded at a MIDI IN" % k)
    # MIDI OUT: DIN4 -220- +5V, DIN5 -220- MOk, DIN2 + shell GND
    if not res_between(got[xo + ".4"], "+5V", "220") or not res_between(got[xo + ".5"], "MO%d" % k, "220"): fail("OUT%d" % k)
    if got[xo + ".2"] != "GND": fail("OUT%d pin 2" % k)
# IIC MIDI (PIC16F88): 5 VSS, 14 VDD, 7 SDA, 10 SCL, 8 RX -> +5V, 11 TX -220- DIN5, DIN4 -220- +5V, 15/16 crystal
for pin, n in {6: "IIC_SC", 8: "IIC_SD", 1: "GND"}.items():
    if got.get("J15.%d" % pin) != n: fail("J4A pin", pin)
if got.get("J15.10"): fail("J4A pin 10 must stay open")
for j in range(4):
    u, x = "U%d" % (5 + j), "X%d" % (9 + j)
    for pin, n in {"5": "GND", "14": "+5V", "7": "IIC_SD", "10": "IIC_SC", "8": "+5V"}.items():
        if got[u + "." + pin] != n: fail("PIC", j, pin)
    if not res_between(got[u + ".11"], got[x + ".5"], "220") or not res_between(got[x + ".4"], "+5V", "220") or got[x + ".2"] != "GND":
        fail("IIC OUT", j)
    y = "Y%d" % (j + 1)
    if two(y) != {got[u + ".15"], got[u + ".16"]}: fail("crystal", j)
    for pin in ("12", "13"):
        if not res_between("+5V", got[u + "." + pin], "10k"): fail("ID pull-up", j, pin)
# SD on J16 (core: 5 SI = PA6 <- DO, 6 SO = PA7 -> DI, 7/8 SC = PA5, 10 RC1 = PB2 = CS, 3/4 +3V3); full-size SD SPI pins
# (SD spec: 1 DAT3/CS, 2 CMD/DI, 3 VSS1, 4 VDD, 5 CLK, 6 VSS2, 7 DAT0/DO)
sd = {"J2.1": "SD_CS", "J2.2": "SD_DI", "J2.3": "GND", "J2.4": "+3V3", "J2.5": "SD_CLK_R", "J2.6": "GND", "J2.7": "SD_DO"}
# USB-C device (to the computer) behind an ADuM4160 isolator (1 VBUS1, 2/8 GND1, 3 VDD1, 4 PDEN, 5 SPU, 6 UD-, 7 UD+,
# 9/15 GND2, 10 DD+, 11 DD-, 12 PIN, 13 SPD, 14 VDD2, 16 VBUS2): computer side on GND_ISO only, 24R in every D line,
# CC1/CC2 5.1k to GND_ISO, J8 = cable to the Discovery CN5 (pin 1 VBUS open: MIOS32 does not sense VBUS)
usb = {"J1.A6": "UISO_DP", "J1.B6": "UISO_DP", "J1.A7": "UISO_DM", "J1.B7": "UISO_DM", "J1.A4": "VBUS_ISO", "J1.B9": "VBUS_ISO",
       "J1.A1": "GND_ISO", "J1.B12": "GND_ISO", "J1.SH": "USB_SH_ISO", "J8.2": "USB_DM", "J8.3": "USB_DP", "J8.4": "GND",
       "U16.1": "VBUS_ISO", "U16.2": "GND_ISO", "U16.8": "GND_ISO", "U16.3": "VDD1_ISO", "U16.4": "VDD1_ISO", "U16.5": "VDD1_ISO",
       "U16.6": "UISO_DM_R", "U16.7": "UISO_DP_R", "U16.9": "GND", "U16.15": "GND", "U16.10": "USB_DP_R", "U16.11": "USB_DM_R",
       "U16.12": "VDD2_ISO", "U16.13": "VDD2_ISO", "U16.14": "VDD2_ISO", "U16.16": "+5V"}
for k, v in usb.items():
    if got.get(k) != v: fail("USB", k, got.get(k))
if got.get("J8.1"): fail("J8 pin 1 (VBUS) must stay open")
for a_, b_ in (("UISO_DP", "UISO_DP_R"), ("UISO_DM", "UISO_DM_R"), ("USB_DP_R", "USB_DP"), ("USB_DM_R", "USB_DM")):
    if not res_between(a_, b_, "24"): fail("USB 24R", a_)
iso_nets = {"GND_ISO", "VBUS_ISO", "VDD1_ISO", "UISO_DP", "UISO_DM", "UISO_DP_R", "UISO_DM_R", "USB_CC1", "USB_CC2", "USB_SH_ISO"}
for k, v in got.items():                        # isolation: no part may join a computer-side net to a SEQ-side net
    r_ = k.split(".")[0]
    if r_ == "U16": continue
    nets_ = {got.get("%s.%s" % (r_, n_)) for n_ in ("1", "2", "3", "4", "5", "6", "7", "8", "A1", "A4", "SH")} - {None, ""}
    if nets_ & iso_nets and nets_ - iso_nets: fail("isolation broken by", r_, nets_)
if not res_between("USB_SH_ISO", "GND_ISO", "1M") or not res_between("USB_SH", "GND", "1M"): fail("USB shield RC")
if not res_between("SD_CLK", "SD_CLK_R", "33"): fail("SD CLK 33R")
for cc in ("J1.A5", "J1.B5"):
    if not res_between("GND_ISO", got.get(cc), "5.1k"): fail("USB CC", cc)
j16 = {"J16.5": "SD_DO", "J16.6": "SD_DI", "J16.7": "SD_CLK", "J16.8": "SD_CLK", "J16.10": "SD_CS", "J16.3": "+3V3", "J16.1": "GND"}
for k, v in {**sd, **j16}.items():
    if got.get(k) != v: fail("SD", k, got.get(k))
# SRIO (same pinout as core J8/J9): J11 in from column 4 J2, J12 out to the CV board
for jj, si, so in (("J11", "SI", "SO"), ("J12", "SI_EXT", "SO_EXT")):
    for pin, n in {"1": "GND", "3": "+5V", "5": si, "6": so, "7": "SC", "9": "RC2", "10": "RC1"}.items():
        if got.get(jj + "." + pin) != n: fail("SRIO", jj, pin)
if got["U9.9"] != "SI" or got["U9.10"] != "SI_EXT" or got["U9.1"] != "RC2" or got["U9.2"] != "SC" or got["U9.11"] != "FSW": fail("74HC165")
if [got["U10.%d" % p_] for p_ in (15, 1, 2, 3, 4, 5, 6, 7)] != ["DOUT_EXT%d" % i for i in range(8)]: fail("74HC595 outputs")
if got["U10.14"] != "SO" or got["U10.9"] != "SO_EXT" or got["U10.12"] != "RC1" or got["U10.11"] != "SC" or got["U10.13"] != "GND" or got["U10.10"] != "+5V": fail("74HC595")
# power: DC 12 V -> switch -> P-FET drain, source = VIN, gate 10k to GND + 15 V zener; TVS SMBJ18A cathode on VIN
if got.get("J4.1") != "VSW" or got.get("J4.2") != "GND" or {got["Q1.%d" % i] for i in (5, 6, 7, 8)} != {"VSW"} or {got["Q1.%d" % i] for i in (1, 2, 3)} != {"VIN"}:
    fail("power path")
if got["D5.1"] != "VIN" or got["D5.2"] != "GND" or val["D5"] != "SMBJ18A": fail("TVS")
if got["D6.1"] != "VIN" or got["D6.2"] != "Q1_G" or not res_between("Q1_G", "GND", "10k"): fail("FET gate")
# 3 x AP64501 (DS41980: 1 BST, 2 VIN, 3 EN, 4 SS, 5 FB, 6 COMP, 7 GND, 8 SW, 9 EP = GND), Vout = 0.8 (1 + R1/R2)
def caps(a, b, value): return [r for r in val if r.startswith("C") and two(r) == {a, b} and val[r] == value]
for i, out in ((1, "+5V_P"), (2, "+5V"), (3, "+5V_USB")):
    u, n = "U%d" % (10 + i), lambda s_: "BK%d_%s" % (i, s_)
    for pin, net in {"1": n("BST"), "2": "VIN", "3": n("EN"), "4": n("SS"), "5": n("FB"), "6": n("COMP"), "7": "GND", "8": n("SW"), "9": "GND"}.items():
        if got.get(u + "." + pin) != net: fail("buck", i, pin, got.get(u + "." + pin))
    if two("L%d" % i) != {n("SW"), out}: fail("buck", i, "inductor")
    r1, r2 = res_between(out, n("FB"), "118k"), res_between(n("FB"), "GND", "22.1k")
    if not (r1 and r2): fail("buck", i, "feedback")
    if not (res_between("VIN", n("EN"), "100k") and res_between(n("EN"), "GND", "15k")): fail("buck", i, "EN/UVLO")
    if not (caps(n("BST"), n("SW"), "100nF") and caps(n("SS"), "GND", "10nF") and caps(n("C5"), "GND", "2.7nF") and res_between(n("COMP"), n("C5"), "15.8k")): fail("buck", i, "BST/SS/COMP")
    if len(caps(out, "GND", "22uF 10V")) != 3: fail("buck", i, "output caps")
if len(caps("VIN", "GND", "10uF 25V")) != 6: fail("input caps")
print("Vout = %.3f V" % (0.8 * (1 + 118 / 22.1)), "UVLO ~ %.2f V" % (1.18 * (1 + 100 / 15)))
if two("FB4") != {"+5V", "+5V_CV"} or not caps("+5V_CV", "GND", "47uF 10V"): fail("CV supply pi filter")
for j, net in (("J6", "+5V_P"), ("J5", "+5V"), ("J7", "+5V_CV")):
    if got.get(j + ".1") != net or got.get(j + ".2") != "GND": fail("supply out", j)
if two("F1") != {"+5V_P", "+5V_BLM"}: fail("BLM fuse")
# USB host ports: USB-C source, Rp 56k to 5 V on both CC, AND(CC1, CC2) -> TPS2552 /EN (DBV: 1 IN, 2 GND, 3 /EN, 4 /FAULT,
# 5 ILIM, 6 OUT), ILIM 24.9k (~1 A), FAULT -> hub OVRCUR; USBLC6-2SC6 (1/6 I/O1, 3/4 I/O2, 2 GND, 5 VBUS)
HUBP = {1: (11, 12, 10), 2: (15, 16, 14), 3: (19, 20, 18), 4: (23, 24, 22)}
for k in range(1, 5):
    j, sw, gate, esd = "J2%d" % k, "U2%d" % k, "U3%d" % k, "U4%d" % k
    vb, dp, dm, c1, c2, en, oc = ("VBH%d" % k, "UH%d_DP" % k, "UH%d_DM" % k, "UH%d_CC1" % k, "UH%d_CC2" % k, "UH%d_EN" % k, "UH%d_OC" % k)
    for pin, net in {"A4": vb, "B9": vb, "A6": dp, "B6": dp, "A7": dm, "B7": dm, "A5": c1, "B5": c2, "A1": "GND", "B12": "GND"}.items():
        if got.get(j + "." + pin) != net: fail("host port", k, pin)
    if not (res_between("+5V_USB", c1, "56k") and res_between("+5V_USB", c2, "56k")): fail("host port", k, "Rp")
    if [got.get("%s.%d" % (gate, p_)) for p_ in (1, 2, 3, 4, 5)] != [c1, c2, "GND", en, "+5V_USB"]: fail("host port", k, "AND")
    if [got.get("%s.%d" % (sw, p_)) for p_ in (1, 2, 3, 4, 5, 6)] != ["+5V_USB", "GND", en, oc, "UH%d_ILIM" % k, vb] or val[sw] != "TPS2552DBVR":
        fail("host port", k, "switch")
    if not res_between("UH%d_ILIM" % k, "GND", "24.9k"): fail("host port", k, "ILIM")
    if [got.get("%s.%d" % (esd, p_)) for p_ in (1, 2, 3, 4, 5, 6)] != [dp, "GND", dm, dm, vb, dp]: fail("host port", k, "ESD")
    dmn, dpn, ocn = HUBP[k]
    if got.get("U14.%d" % dpn) != "HUB_DP%d" % k or got.get("U14.%d" % dmn) != "HUB_DM%d" % k or got.get("U14.%d" % ocn) != oc: fail("hub port", k)
    if not (res_between("HUB_DP%d" % k, dp, "27") and res_between("HUB_DM%d" % k, dm, "27") and res_between(dp, "GND", "15k") and res_between(dm, "GND", "15k")):
        fail("hub port", k, "27R / 15k")
    if not res_between("3V3_HUB", oc, "10k"): fail("hub port", k, "OVRCUR pull-up")
# TUSB2046B straps (SLLS413L): VCC 3/25, GND 7/28, BUSPWR 8 low (self-powered), EXTMEM 26 high (no EEPROM),
# GANGED 6 low (per port), TSTMODE 31 + TSTPLL 27 low (6 MHz crystal on 29/30), RESET 4 RC
for pin, net in {"3": "3V3_HUB", "25": "3V3_HUB", "7": "GND", "28": "GND", "8": "GND", "26": "3V3_HUB", "6": "GND", "31": "GND", "27": "GND",
                 "1": "HUB_DP0", "2": "HUB_DM0", "4": "HUB_RST", "30": "HUB_X1", "29": "HUB_X2"}.items():
    if got.get("U14." + pin) != net: fail("hub pin", pin, got.get("U14." + pin))
if two("Y5") != {"HUB_X1", "HUB_XR"} or not res_between("HUB_X2", "HUB_XR", "1.5k"): fail("hub crystal")
if not (res_between("HUB_DP0", "TH_DP", "27") and res_between("HUB_DM0", "TH_DM", "27") and res_between("3V3_HUB", "TH_DP", "1.5k")): fail("hub upstream")
if [got.get("J19.%d" % p_) for p_ in (2, 3, 4, 5)] != ["TH_DM", "TH_DP", "GND", "GND"] or got.get("J19.1"): fail("Teensy host header")
if [got.get("U15.%d" % p_) for p_ in (1, 2, 3, 5)] != ["+5V", "GND", "+5V", "3V3_HUB"]: fail("hub LDO")
# Teensy 4.1 rows: J30 = VIN GND 3.3V 23 22 21 20 19 18 ..., J31 = GND 0 1 ... 12 3.3V 24 ...; pins must run +x from pin 1
for j, want in (("J30", {1: "+5V", 2: "GND", 3: "3V3_T", 8: "T_SCL", 9: "T_SDA", 15: "GND"}), ("J31", {1: "GND", 15: "3V3_T"})):
    f = b.FindFootprintByReference(j)
    xs_ = {p_.GetNumber(): p_.GetPosition().x for p_ in f.Pads()}
    if not all(xs_[str(i + 1)] < xs_[str(i + 2)] for i in range(23)): fail("Teensy row order", j)
    for pin, net in want.items():
        if got.get("%s.%d" % (j, pin)) != net: fail("Teensy", j, pin, got.get("%s.%d" % (j, pin)))
    if len([1 for k_ in got if k_.startswith(j + ".") and got[k_]]) != len(want): fail("Teensy", j, "extra connections")
for q, lo, hi in (("Q2", "T_SDA", "IIC_SD"), ("Q3", "T_SCL", "IIC_SC")):   # BSS138: 1 G, 2 S, 3 D
    if [got.get(q + ".%d" % p_) for p_ in (1, 2, 3)] != ["3V3_T", lo, hi] or not res_between("3V3_T", lo, "10k"): fail("level shifter", q)
print("checked", len(exp), "pads ->", "OK" if err == 0 else "%d ERRORS" % err)
sys.exit(1 if err else 0)
