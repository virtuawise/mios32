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
# USB-C device: D+/D- on both rows, VBUS/GND, CC1/CC2 with 5.1k to GND; J8 = cable to the Discovery CN5 (micro-USB)
usb = {"J1.A6": "USB_DP", "J1.B6": "USB_DP", "J1.A7": "USB_DM", "J1.B7": "USB_DM", "J1.A4": "USB_VBUS", "J1.B9": "USB_VBUS",
       "J1.A1": "GND", "J1.B12": "GND", "J8.1": "USB_VBUS", "J8.2": "USB_DM", "J8.3": "USB_DP", "J8.4": "GND"}
for k, v in usb.items():
    if got.get(k) != v: fail("USB", k, got.get(k))
if got.get("J1.SH") != "USB_SH" or not res_between("USB_SH", "GND", "1M"): fail("USB shield RC")
if not res_between("SD_CLK", "SD_CLK_R", "33"): fail("SD CLK 33R")
for cc in ("J1.A5", "J1.B5"):
    if not res_between("GND", got.get(cc), "5.1k"): fail("USB CC", cc)
j16 = {"J16.5": "SD_DO", "J16.6": "SD_DI", "J16.7": "SD_CLK", "J16.8": "SD_CLK", "J16.10": "SD_CS", "J16.3": "+3V3", "J16.1": "GND"}
for k, v in {**sd, **j16}.items():
    if got.get(k) != v: fail("SD", k, got.get(k))
# SRIO (same pinout as core J8/J9): J11 in from column 4 J2, J12 out to the CV board
for jj, si, so in (("J11", "SI", "SO"), ("J12", "SI_EXT", "SO_EXT")):
    for pin, n in {"1": "GND", "3": "+5V", "5": si, "6": so, "7": "SC", "9": "RC2", "10": "RC1"}.items():
        if got.get(jj + "." + pin) != n: fail("SRIO", jj, pin)
if got["U9.9"] != "SI" or got["U9.10"] != "SI_EXT" or got["U9.1"] != "RC2" or got["U9.2"] != "SC" or got["U9.11"] != "FSW": fail("74HC165")
if got["U10.14"] != "SO" or got["U10.9"] != "SO_EXT" or got["U10.12"] != "RC1" or got["U10.11"] != "SC" or got["U10.13"] != "GND" or got["U10.10"] != "+5V": fail("74HC595")
# power: DC + -> switch -> P-FET drain, source = +5V, gate to GND; TVS cathode on +5V
if got.get("J4.1") != "VSW" or got.get("J4.2") != "GND" or {got["Q1.%d" % i] for i in (5, 6, 7, 8)} != {"VSW"} or {got["Q1.%d" % i] for i in (1, 2, 3)} != {"+5V_P"}:
    fail("power path")
if got["D5.1"] != "+5V_P" or got["D5.2"] != "GND": fail("TVS")
print("checked", len(exp), "pads ->", "OK" if err == 0 else "%d ERRORS" % err)
sys.exit(1 if err else 0)
