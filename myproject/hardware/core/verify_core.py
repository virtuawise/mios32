# Reads core.kicad_pcb back and checks it, independent of build_core.py's tables where possible:
#  1. every pad against expected_nets.json (what build_core.py meant to place)
#  2. connector pins -> GPIO names as LABELLED in the ucapps schematic (mbhp_core_stm32f4.pdf), resolved to a Discovery
#     socket pad through the pin positions of ST UM1472 Figure 5 (not through build_core's tables)
#  3. the 74HCT541 buffer paths and the LCD port by the IC datasheet pin functions
import json, os, sys, pcbnew
D = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.LoadBoard(os.path.join(D, "core.kicad_pcb"))
exp = json.load(open(os.path.join(D, "expected_nets.json")))
got = {"%s.%s" % (f.GetReference(), p.GetNumber()): p.GetNetname() for f in b.GetFootprints() for p in f.Pads() if p.GetNumber()}
err = 0
def fail(*a):
    global err
    print(*a); err += 1
for k, v in exp.items():
    if got.get(k) != v:
        fail("MISMATCH", k, "expected", v, "got", got.get(k))

# --- 2. Discovery: UM1472 Table 7, written out per header row (odd pin, even pin) ---
P1 = "GND GND|VDD VDD|GND NRST|PC1 PC0|PC3 PC2|PA1 PA0|PA3 PA2|PA5 PA4|PA7 PA6|PC5 PC4|PB1 PB0|GND PB2|PE7 PE8|PE9 PE10|" \
     "PE11 PE12|PE13 PE14|PE15 PB10|PB11 PB12|PB13 PB14|PB15 PD8|PD9 PD10|PD11 PD12|PD13 PD14|PD15 NC|GND GND"
P2 = "GND GND|5V 5V|3V 3V|PH0 PH1|PC14 PC15|PE6 PC13|PE4 PE5|PE2 PE3|PE0 PE1|PB8 PB9|BOOT0 VDD|PB6 PB7|PB4 PB5|PD7 PB3|" \
     "PD5 PD6|PD3 PD4|PD1 PD2|PC12 PD0|PC10 PC11|PA14 PA15|PA10 PA13|PA8 PA9|PC8 PC9|PC6 PC7|GND GND"
pin_of = {}
for ref, tab in (("SK1", P1), ("SK2", P2)):
    for r, row in enumerate(tab.split("|")):
        for c, name in enumerate(row.split()):
            pin_of.setdefault(name, []).append("%s.%d" % (ref, 2 * r + c + 1))
# mechanical check: the socket pads must sit on the Discovery grid (UM1472 Fig. 5: rows 53.34 mm apart, 2.54 pitch)
for ref in ("SK1", "SK2"):
    f = b.FindFootprintByReference(ref)
    pd = {p.GetNumber(): p.GetPosition() for p in f.Pads()}
    if abs((pd["2"].y - pd["1"].y) / 1e6 - 2.54) > 0.01 or abs((pd["1"].x - pd["3"].x) / 1e6 - 2.54) > 0.01:
        fail("SOCKET GRID", ref)
s1, s2 = b.FindFootprintByReference("SK1"), b.FindFootprintByReference("SK2")
p1_1 = [p for p in s1.Pads() if p.GetNumber() == "1"][0].GetPosition()
p2_2 = [p for p in s2.Pads() if p.GetNumber() == "2"][0].GetPosition()
if abs((p2_2.y - p1_1.y) / 1e6 - 53.34) > 0.01 or p2_2.x != p1_1.x:
    fail("P1-P2 spacing", (p2_2.y - p1_1.y) / 1e6)

def gpio(name):
    nets = {got[k] for k in pin_of[name]}
    assert len(nets) == 1, name
    return nets.pop()

# connector labels from the ucapps schematic drawing (pin = 2*row-1 left, 2*row right, row 1 = Vs/Vd)
labels = {
    "J10A": {3: "PE8", 4: "PE9", 5: "PE10", 6: "PE11", 7: "PE12", 8: "PE13", 9: "PE14", 10: "PE15"},
    "J10B": {3: "PC13", 4: "PC14", 5: "PC15", 6: "PE2", 7: "PE4", 8: "PE5", 9: "PE6", 10: "PE7"},
    "J11E": {3: "PD9", 4: "PA3", 5: "PD2", 6: "PB7", 7: "PD8", 8: "PA2", 9: "PC12", 10: "PC6"},
    "J4A": {6: "PB10", 8: "PB11"}, "J4B": {6: "PB6", 8: "PB9"},
    "J5A": {4: "PC1", 6: "PC2", 8: "PA1", 10: "PA4"}, "J5B": {4: "PC4", 6: "PC5", 8: "PB0", 10: "PB1"},
    "J16": {5: "PA6", 6: "PA7", 7: "PA5", 8: "PA5", 9: "PD11", 10: "PB2"},
    "J19": {5: "PB4"}, "J8_9": {5: "PB14"},
    "J15A": {4: "PA8", 5: "PC11", 6: "PC8", 14: "PD7"}, "J15B": {4: "PA8", 5: "PC11", 6: "PC9", 14: "PD7"},
    "J17": {2: "PA9"}, "SD1": {1: "PB2", 2: "PA7", 5: "PA5", 7: "PA6"},
}
for ref, m in labels.items():
    for pin, g in m.items():
        if got.get("%s.%d" % (ref, pin)) != gpio(g):
            fail("LABEL", ref, pin, "should be", g, "net", gpio(g), "got", got.get("%s.%d" % (ref, pin)))
supply = {"J10A": "+3V3", "J10B": "+3V3", "J5A": "+3V3", "J5B": "+3V3", "J16": "+3V3", "J11E": "+5V", "J4A": "+5V",
          "J4B": "+5V", "J19": "+5V", "J8_9": "+5V"}
for ref, v in supply.items():
    vd = "10" if ref.startswith("J4") else ("3" if ref in ("J16", "J19", "J8_9") else "2")
    if got.get("%s.1" % ref) != "GND" or got.get("%s.%s" % (ref, vd)) != v:
        fail("SUPPLY", ref)
for name, net in (("5V", "+5V"), ("3V", "+3V3"), ("VDD", "+3V3"), ("GND", "GND")):
    for k in pin_of[name]:
        if got[k] != net: fail("DISCO POWER", k, got[k])
for k in pin_of["NRST"] + pin_of["BOOT0"] + pin_of["PA0"] + pin_of["NC"]:
    if got[k]: fail("must stay open", k, got[k])
if gpio("PD0") != got["J18.2"] or got["D1.2"] != got["J18.2"] or got["D1.1"] != gpio("PD1"):
    fail("CAN: PD0 on the bus, D1 anode bus / cathode PD1")

# --- 3. IC1 74HCT541: Y(n) on pin 18-n follows A(n) on pin 2+n; /OE 1,19 low ---
a2y = {2 + n: 18 - n for n in range(8)}
paths = {("J8_9", 6): "PB15", ("J8_9", 7): "PB13", ("J8_9", 8): "PB13", ("J8_9", 10): "PB12", ("J8_9", 9): "PD10",
         ("J19", 6): "PB5", ("J19", 7): "PB3", ("J19", 8): "PB3", ("J19", 10): "PA15", ("J19", 9): "PB8"}
for (ref, pin), g in paths.items():
    a = [ap for ap in a2y if got["IC1.%d" % ap] == gpio(g)]
    if len(a) != 1 or got["IC1.%d" % a2y[a[0]]] != got["%s.%d" % (ref, pin)]:
        fail("BUFFER", ref, pin, g)
for k, v in {"IC1.1": "GND", "IC1.19": "GND", "IC1.10": "GND", "IC1.20": "+5V"}.items():
    if got[k] != v: fail("IC1", k)
# IC2 74HC595 -> J15 D0..D7 (QA = pin 15, QB..QH = 1..7), clocks from the MIOS32 J15 defines (mios32_board.c)
qpins = [15, 1, 2, 3, 4, 5, 6, 7]
for i, qp in enumerate(qpins):
    for j in ("J15A", "J15B"):
        if got["IC2.%d" % qp] != got["%s.%d" % (j, 7 + i)]: fail("LCD D%d" % i, j)
for k, g in {"IC2.11": "PD6", "IC2.12": "PD3", "IC2.14": "PA8", "IC2.13": "PC11"}.items():
    if got[k] != gpio(g): fail("IC2", k, g)
for k in ("IC2.16", "IC2.10", "J15A.2", "J15B.2", "R33.1", "P2.1", "J15_S.2", "C14.1"):
    if got[k] != "VLCD": fail("VLCD", k)
if got["J15_S.1"] != "+5V" or got["J15_S.3"] != "+3V3": fail("J15_S")
if {got["R33.%d" % i] for i in range(2, 6)} != {gpio("PC11"), gpio("PC9"), gpio("PC8"), gpio("PA8")}: fail("R33 pull-ups")
# backlight: B+ = +5V, B- = T1 collector (BC337: 1 C, 2 B, 3 E), base via R13 from P1 wiper
if not (got["J15A.15"] == "+5V" and got["J15A.16"] == got["T1.1"] == got["R12.2"] and got["T1.3"] == "GND"
        and got["T1.2"] in (got["R13.1"], got["R13.2"]) and got["P1.2"] in (got["R13.1"], got["R13.2"]) and got["P2.2"] == got["J15A.3"]):
    fail("BACKLIGHT/CONTRAST")
# IIC pull-ups 2.2k to +5V on PB10/PB11/PB6/PB9
for r, g in (("R7a", "PB10"), ("R8a", "PB11"), ("R7b", "PB6"), ("R8b", "PB9")):
    if {got[r + ".1"], got[r + ".2"]} != {"+5V", gpio(g)}: fail("IIC", r)
# SD: 3/6 VSS, 4 VDD 3.3V
if not (got["SD1.3"] == got["SD1.6"] == "GND" and got["SD1.4"] == "+3V3"): fail("SD power")
print("checked", len(exp), "pads, labels", sum(len(m) for m in labels.values()), "buffer paths", len(paths), "->",
      "OK" if err == 0 else "%d ERRORS" % err)
sys.exit(1 if err else 0)
