# Core PCB: own layout of the MBHP_CORE_STM32F4 circuit (ucapps.de/mbhp/mbhp_core_stm32f4.pdf, T. Klose 2013-10-19).
# The STM32F407G-DISC1 plugs into two 2x25 female sockets; every connector keeps the original pin numbering, so the cables
# to the left/column PCBs (and any other MIDIbox module) fit unchanged. Pin sources: see ../README.md, section "Core PCB".
# Run with KiCad's Python (see ../route.sh).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import pcbnew
from boardlib import Board, OX, OY

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "core.kicad_pcb")
W, H = 140.0, 92.0
B = Board(W, H)
P = B.place

# ---------------------------------------------------------------------------------------------------------------------
# STM32F4DISCOVERY headers (ST UM1472 Rev 9, Table 7 / Figure 5). Index = pin number - 1; pin 2r+1 / 2r+2 = row r.
P1_PINS = ["GND", "GND", "VDD", "VDD", "GND", "NRST", "PC1", "PC0", "PC3", "PC2", "PA1", "PA0", "PA3", "PA2", "PA5", "PA4",
           "PA7", "PA6", "PC5", "PC4", "PB1", "PB0", "GND", "PB2", "PE7", "PE8", "PE9", "PE10", "PE11", "PE12", "PE13",
           "PE14", "PE15", "PB10", "PB11", "PB12", "PB13", "PB14", "PB15", "PD8", "PD9", "PD10", "PD11", "PD12", "PD13",
           "PD14", "PD15", "NC", "GND", "GND"]
P2_PINS = ["GND", "GND", "5V", "5V", "3V", "3V", "PH0", "PH1", "PC14", "PC15", "PE6", "PC13", "PE4", "PE5", "PE2", "PE3",
           "PE0", "PE1", "PB8", "PB9", "BOOT0", "VDD", "PB6", "PB7", "PB4", "PB5", "PD7", "PB3", "PD5", "PD6", "PD3", "PD4",
           "PD1", "PD2", "PC12", "PD0", "PC10", "PC11", "PA14", "PA15", "PA10", "PA13", "PA8", "PA9", "PC8", "PC9", "PC6",
           "PC7", "GND", "GND"]
# GPIOs the core uses (all others stay open, as on the original: on-board functions of the Discovery, see the schematic)
USED = {"PC1", "PC2", "PA1", "PA2", "PA3", "PA4", "PA5", "PA6", "PA7", "PC4", "PC5", "PB0", "PB1", "PB2", "PE7", "PE8", "PE9",
        "PE10", "PE11", "PE12", "PE13", "PE14", "PE15", "PB10", "PB11", "PB12", "PB13", "PB14", "PB15", "PD8", "PD9", "PD10",
        "PD11", "PC14", "PC15", "PE6", "PC13", "PE4", "PE5", "PE2", "PB8", "PB9", "PB6", "PB7", "PB4", "PB5", "PD7", "PB3",
        "PD6", "PD3", "PD1", "PD2", "PC12", "PD0", "PC11", "PA15", "PA8", "PA9", "PC8", "PC9", "PC6"}
POWER = {"GND": "GND", "VDD": "+3V3", "3V": "+3V3", "5V": "+5V"}

def disco_net(name):
    return POWER.get(name) or (name if name in USED else None)

# Discovery outline on this board: turned 90 deg clockwise (its micro-USB OTG edge to the left board edge, ST-LINK USB to
# the right). Discovery coordinates u (from its P1 edge, 0..66) / v (from its ST-LINK edge, 0..97) -> board x = DX + 97 - v,
# y = DY + u. Header rows: v = 33.82 + 2.54 r (2.22 mm above the OTG edge for r = 24); P1 u = 6.33 / 8.87, P2 u = 57.13 / 59.67.
DX, DY = 3.0, 13.0
def disco_xy(header, pin):
    r, c = divmod(pin - 1, 2)
    u = (6.33 if header == 1 else 57.13) + 2.54 * c
    v = 33.82 + 2.54 * r
    return DX + 97.0 - v, DY + u

def socket(ref, header, pins):
    """2x25 female socket; its pads are renumbered to the Discovery pin they meet, nets from UM1472"""
    x1, y1 = disco_xy(header, 1)
    f = P("Connector_PinSocket_2.54mm", "PinSocket_2x25_P2.54mm_Vertical", ref, 0, 0, rot=-90,
          value="DISCOVERY_P%d" % header)
    # place pad 1 of the footprint on Discovery pin 1 (or 2) - whichever matches - then renumber every pad by position
    pos = {}
    for n in range(1, 51):
        x, y = disco_xy(header, n)
        pos[(round(x, 2), round(y, 2))] = n
    p1 = [p for p in f.Pads() if p.GetNumber() == "1"][0].GetPosition()
    for target in (1, 2):
        tx, ty = disco_xy(header, target)
        dx, dy = OX + tx - p1.x / 1e6, OY + ty - p1.y / 1e6
        f.SetPosition(pcbnew.VECTOR2I_MM(f.GetPosition().x / 1e6 + dx, f.GetPosition().y / 1e6 + dy))
        got = [(round(p.GetPosition().x / 1e6 - OX, 2), round(p.GetPosition().y / 1e6 - OY, 2)) for p in f.Pads()]
        if all(g in pos for g in got):
            break
        p1 = [p for p in f.Pads() if p.GetNumber() == "1"][0].GetPosition()
    else:
        raise SystemExit("socket %s does not fit the Discovery grid" % ref)
    for p in f.Pads():
        n = pos[(round(p.GetPosition().x / 1e6 - OX, 2), round(p.GetPosition().y / 1e6 - OY, 2))]
        p.SetNumber(str(n))
        net = disco_net(pins[n - 1])
        if net:
            p.SetNet(B.net(net)); B.expect[(ref, str(n))] = net
    return f

socket("SK1", 1, P1_PINS)
socket("SK2", 2, P2_PINS)

# ---------------------------------------------------------------------------------------------------------------------
# 2xN box headers. Pin 2r+1 = left column / 2r+2 = right column of row r in the schematic drawing (Vs/Vd = row 1),
# exactly as the left/column PCBs number them (README "Connections").
def header(ref, rows, cx, cy, pins, horizontal):
    """horizontal: rows run right -> left along x (top/bottom edge, pin 1 top right); else rows run down (pin 1 top left)"""
    name = "IDC-Header_2x%02d_P2.54mm_Vertical" % rows
    if horizontal:   # footprint pin1->pin2 is +x; rotated so pin1->pin2 = +y and pin1->pin3 = -x
        f = P("Connector_IDC", name, ref, 0, 0, rot=-90, padnets=pins, value=ref.replace("_", "/") if ref == "J8_9" else ref)
        x1, y1 = cx + 2.54 * (rows - 1) / 2, cy - 1.27
    else:
        f = P("Connector_IDC", name, ref, 0, 0, rot=0, padnets=pins, value=ref.replace("_", "/") if ref == "J8_9" else ref)
        x1, y1 = cx - 1.27, cy - 2.54 * (rows - 1) / 2
    p1 = [p for p in f.Pads() if p.GetNumber() == "1"][0].GetPosition()
    f.SetPosition(pcbnew.VECTOR2I_MM(f.GetPosition().x / 1e6 + OX + x1 - p1.x / 1e6, f.GetPosition().y / 1e6 + OY + y1 - p1.y / 1e6))
    pd = {p.GetNumber(): p.GetPosition() for p in f.Pads()}
    if horizontal:
        assert pd["2"].y - pd["1"].y == pcbnew.FromMM(2.54) and pd["1"].x - pd["3"].x == pcbnew.FromMM(2.54), ref
    else:
        assert pd["2"].x - pd["1"].x == pcbnew.FromMM(2.54) and pd["3"].y - pd["1"].y == pcbnew.FromMM(2.54), ref
    return f

def gpio10(vd, d):            # Vs, Vd, then D0..D7 = pins 3..10 (J10A/B, J5A/B use only the right column for signals)
    m = {"1": "GND", "2": vd}
    for i, n in enumerate(d):
        m[str(i + 3)] = n
    return m

def spi10(vd, si, so, sc, rc2, rc1):  # J8/9, J19, J16: 1/2 Vs, 3/4 Vd, 5 SI, 6 SO, 7/8 SC, 9 RC2, 10 RC1
    return {"1": "GND", "2": "GND", "3": vd, "4": vd, "5": si, "6": so, "7": sc, "8": sc, "9": rc2, "10": rc1}

def iic10(sc, sd):            # J4A/B: odd pins + 2/4 Vs, 6 SC, 8 SD, 10 Vd (+5V)
    return {"1": "GND", "2": "GND", "3": "GND", "4": "GND", "5": "GND", "6": sc, "7": "GND", "8": sd, "9": "GND", "10": "+5V"}

def ain10(a):                 # J5A/B: 1 Vs, 2 Vd 3.3V, odd pins Vs, 4/6/8/10 = A0..A3 (A4..A7)
    m = {"1": "GND", "2": "+3V3", "3": "GND", "5": "GND", "7": "GND", "9": "GND"}
    for i, n in enumerate(a):
        m[str(4 + 2 * i)] = n
    return m

TOP_Y, BOT_Y = 6.5, 85.5
CX = [19.0, 42.0, 65.0, 88.0]
header("J10A", 5, CX[0], TOP_Y, gpio10("+3V3", ["PE8", "PE9", "PE10", "PE11", "PE12", "PE13", "PE14", "PE15"]), True)
header("J16", 5, CX[1], TOP_Y, spi10("+3V3", "PA6", "PA7", "PA5", "PD11", "PB2"), True)
header("J5B", 5, CX[2], TOP_Y, ain10(["PC4", "PC5", "PB0", "PB1"]), True)
header("J5A", 5, CX[3], TOP_Y, ain10(["PC1", "PC2", "PA1", "PA4"]), True)
# J11E: 3 MI2, 4 MI1, 5 MI4, 6 MI3, 7 MO2, 8 MO1, 9 MO4, 10 MO3
header("J11E", 5, CX[0], BOT_Y, {"1": "GND", "2": "+5V", "3": "PD9", "4": "PA3", "5": "PD2", "6": "PB7", "7": "PD8",
                                 "8": "PA2", "9": "PC12", "10": "PC6"}, True)
header("J4B", 5, CX[1], BOT_Y, iic10("PB6", "PB9"), True)
header("J10B", 5, CX[2], BOT_Y, gpio10("+3V3", ["PC13", "PC14", "PC15", "PE2", "PE4", "PE5", "PE6", "PE7"]), True)
header("J4A", 5, CX[3], BOT_Y, iic10("PB10", "PB11"), True)

# right side: SPI to 5 V modules through IC1 (74HCT541), LCD/OLED ports
AX, BX = 106.27, 118.27        # column centres (pin 1 at x - 1.27)
header("J19", 5, AX, 15.08, spi10("+5V", "PB4", "J19_SO", "J19_SC", "J19_RC2", "J19_RC1"), False)
header("J8_9", 5, BX, 15.08, spi10("+5V", "PB14", "J89_SO", "J89_SC", "J89_RC2", "J89_RC1"), False)
# J15A/B (2x8, standard LCD order): 1 Vs, 2 Vd (VLCD), 3 V0, 4 RS, 5 RW, 6 E, 7-14 D0-D7, 15 B+ (+5V), 16 B- (backlight)
def j15(e):
    m = {"1": "GND", "2": "VLCD", "3": "V0", "4": "PA8", "5": "PC11", "6": e, "15": "+5V", "16": "BL_K"}
    for i in range(8):
        m[str(7 + i)] = "PD7" if i == 7 else "LCD_D%d" % i
    return m
header("J15B", 8, AX, 64.89, j15("PC9"), False)
header("J15A", 8, BX, 64.89, j15("PC8"), False)

# ---------------------------------------------------------------------------------------------------------------------
# IC1 74HCT541 (TI SCLS305 / NXP): 1 /OE1, 2-9 A0-A7, 10 GND, 11-18 Y7-Y0, 19 /OE2, 20 VCC
P("Package_DIP", "DIP-20_W7.62mm_Socket", "IC1", 126.5, 9.0, value="74HCT541",
  padnets={"1": "GND", "19": "GND", "10": "GND", "20": "+5V",
           "2": "PB8", "18": "J19_RC2",      # A0 -> Y0
           "3": "PA15", "17": "J19_RC1",     # A1 -> Y1
           "4": "PB3", "16": "J19_SC",       # A2 -> Y2
           "5": "PB5", "15": "J19_SO",       # A3 -> Y3
           "6": "PD10", "14": "J89_RC2",     # A4 -> Y4
           "7": "PB12", "13": "J89_RC1",     # A5 -> Y5
           "8": "PB13", "12": "J89_SC",      # A6 -> Y6
           "9": "PB15", "11": "J89_SO"})     # A7 -> Y7
P("Capacitor_THT", "C_Disc_D3.0mm_W1.6mm_P2.50mm", "C15", 129.06, 35.5, value="100n", padnets={"1": "+5V", "2": "GND"})
# IC2 74HC595 (TI SCLS041): 15 QA, 1-7 QB-QH, 8 GND, 9 QH', 10 /SRCLR, 11 SRCLK, 12 RCLK, 13 /OE, 14 SER, 16 VCC
q = {"15": "LCD_D0", "1": "LCD_D1", "2": "LCD_D2", "3": "LCD_D3", "4": "LCD_D4", "5": "LCD_D5", "6": "LCD_D6", "7": "PD7"}
q.update({"8": "GND", "10": "VLCD", "11": "PD6", "12": "PD3", "13": "PC11", "14": "PA8", "16": "VLCD"})
P("Package_DIP", "DIP-16_W7.62mm_Socket", "IC2", 126.5, 40.0, value="74HC595", padnets=q)
P("Capacitor_THT", "C_Disc_D3.0mm_W1.6mm_P2.50mm", "C14", 129.06, 61.0, value="100n", padnets={"1": "VLCD", "2": "GND"})
# R33 4x1k, pin 1 common: pull-ups (to VLCD) on RW, E2, E1, RS
P("Resistor_THT", "R_Array_SIP5", "R33", 125.5, 66.0, value="4x1k",
  padnets={"1": "VLCD", "2": "PC11", "3": "PC9", "4": "PC8", "5": "PA8"})
# J15_S: 1 = 5V, 2 = VLCD (supply of IC2, LCD Vd, contrast), 3 = 3.3V. Jumper 1-2 for 5 V LCDs, 2-3 for 3.3 V (OLEDs!)
P("Connector_PinHeader_2.54mm", "PinHeader_1x03_P2.54mm_Vertical", "J15_S", 103.0, 86.0, rot=90, value="LCD 5V|3V3",
  padnets={"1": "+5V", "2": "VLCD", "3": "+3V3"})

# contrast P2: VLCD - GND, wiper V0. Backlight: P1 (+5V - GND) wiper -> R13 1k -> T1 BC337 base; collector = B- with R12 10k to +5V
P("Potentiometer_THT", "Potentiometer_Piher_PT-6-H_Horizontal", "P2", 103.3, 30.0, value="10k CONTRAST",
  padnets={"1": "VLCD", "2": "V0", "3": "GND"})
P("Potentiometer_THT", "Potentiometer_Piher_PT-6-H_Horizontal", "P1", 115.3, 30.0, value="10k LUMINANCE",
  padnets={"1": "+5V", "2": "BL_W", "3": "GND"})
P("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", "R13", 102.0, 40.5, value="1k",
  padnets={"1": "BL_W", "2": "BL_B"})
P("Package_TO_SOT_THT", "TO-92_Inline", "T1", 113.0, 41.5, value="BC337", padnets={"1": "BL_K", "2": "BL_B", "3": "GND"})
P("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", "R12", 102.0, 45.5, value="10k",
  padnets={"1": "+5V", "2": "BL_K"})

# CAN (MBNet, TTL): J18 1 Vs, 2 CAN; R11 1k to +5V; RX = PD0 on the bus, TX = PD1 pulls it low through D1 (cathode at PD1)
P("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", "J18", 113.0, 86.0, rot=90, value="CAN",
  padnets={"1": "GND", "2": "CANBUS"})
P("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", "R11", 127.0, 70.5, rot=-90, value="1k",
  padnets={"1": "+5V", "2": "CANBUS"})
P("Diode_THT", "D_DO-35_SOD27_P7.62mm_Horizontal", "D1", 131.5, 70.5, rot=-90, value="1N4148",
  padnets={"1": "PD1", "2": "CANBUS"})
# 5 V: J2 in/out (1 Vd, 2 Vs). J17: jumper = Discovery powered from its micro-USB (VBUS_IN = 5V domain, VBUS_OUT = PA9)
P("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", "J2", 120.0, 86.0, rot=90, value="5V GND",
  padnets={"1": "+5V", "2": "GND"})
P("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", "J17", 127.0, 86.0, rot=90, value="USB PWR",
  padnets={"1": "+5V", "2": "PA9"})
# CAN node pin PD0 (CAN1_RX) is on the bus net: tie it with a short track by giving the socket pad the bus net
for p in B.b.FindFootprintByReference("SK2").Pads():
    if p.GetNumber() == str(P2_PINS.index("PD0") + 1):
        p.SetNet(B.net("CANBUS")); B.expect[("SK2", p.GetNumber())] = "CANBUS"

# IIC pull-ups 2.2k to +5V (under the Discovery's lower edge, flat resistors only)
RY = 77.0
P("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", "R7a", 79.0, RY, value="2.2k", padnets={"1": "+5V", "2": "PB10"})
P("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", "R8a", 89.0, RY, value="2.2k", padnets={"1": "PB11", "2": "+5V"})
P("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", "R7b", 33.0, RY, value="2.2k", padnets={"1": "+5V", "2": "PB6"})
P("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", "R8b", 43.0, RY, value="2.2k", padnets={"1": "PB9", "2": "+5V"})

# SD card socket on the J16 port (SPI0, CS = RC1 = PB2: include/mios32/mios32_sdcard.h). TE 2041021, card slot to the
# left board edge under the Discovery. SD pins (SPI mode): 1 CS, 2 DI, 3 VSS, 4 VDD, 5 CLK, 6 VSS, 7 DO, 8/9 NC
P("Connector_Card", "SD_TE_2041021", "SD1", 13.9, 46.0, rot=-90, value="SD TE 2041021-4",
  padnets={"1": "PB2", "2": "PA7", "3": "GND", "4": "+3V3", "5": "PA5", "6": "GND", "7": "PA6", "SH": "GND"})
P("Capacitor_THT", "C_Disc_D3.0mm_W1.6mm_P2.50mm", "C16", 30.0, 33.0, rot=-90, value="100n", padnets={"1": "+3V3", "2": "GND"})

for i, (x, y) in enumerate([(3.5, 3.5), (W - 3.5, 3.5), (3.5, H - 3.5), (W - 3.5, H - 3.5)]):
    P("MountingHole", "MountingHole_3.2mm_M3", "H%d" % (i + 1), x, y, value="M3")

# ---------------------------------------------------------------------------------------------------------------------
# silkscreen: Discovery outline with orientation, connector functions, title
def silk_rect(x0, y0, x1, y1, w=0.15):
    for a, b2 in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        s = pcbnew.PCB_SHAPE(B.b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.F_SilkS); s.SetWidth(pcbnew.FromMM(w))
        s.SetStart(pcbnew.VECTOR2I_MM(OX + a[0], OY + a[1])); s.SetEnd(pcbnew.VECTOR2I_MM(OX + b2[0], OY + b2[1])); B.b.Add(s)

def text(t, x, y, size=1.0, rot=0):
    s = pcbnew.PCB_TEXT(B.b); s.SetText(t); s.SetLayer(pcbnew.F_SilkS)
    s.SetPosition(pcbnew.VECTOR2I_MM(OX + x, OY + y)); s.SetTextSize(pcbnew.VECTOR2I_MM(size, size))
    s.SetTextThickness(pcbnew.FromMM(size * 0.15)); s.SetTextAngleDegrees(rot); B.b.Add(s)

# Discovery outline; the left edge is broken around the SD socket (its shield pads sit there)
def silk_line(a, b2, w=0.15):
    s = pcbnew.PCB_SHAPE(B.b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.F_SilkS); s.SetWidth(pcbnew.FromMM(w))
    s.SetStart(pcbnew.VECTOR2I_MM(OX + a[0], OY + a[1])); s.SetEnd(pcbnew.VECTOR2I_MM(OX + b2[0], OY + b2[1])); B.b.Add(s)
X1, Y1 = DX + 97.0, DY + 66.0
for a, b2 in (((DX, DY), (X1, DY)), ((X1, DY), (X1, Y1)), ((X1, Y1), (DX, Y1)), ((DX, Y1), (DX, 62.5)), ((DX, 29.5), (DX, DY))):
    silk_line(a, b2)
text("STM32F4DISCOVERY", 50.0, 27.0, 1.5)
text("<- USB OTG (MIDI)", 16.0, 64.5, 1.0)
text("ST-LINK USB ->", 88.0, 46.0, 1.0)
text("SD", 6.0, 30.0, 1.2)
text("MBHP_CORE_STM32F4 compatible", 50.0, 54.0, 1.2)
text("circuit (C) T. Klose / midibox.org", 50.0, 56.5, 0.9)
for ref, (x, y) in {"CON": (110.6, 32.5), "LUM": (122.0, 32.5)}.items():
    text(ref, x, y, 0.9, rot=90)
text("5V   3V3", 105.5, 89.5, 0.8)
text("Vs CAN", 114.3, 89.5, 0.8)
text("5V GND", 121.3, 89.5, 0.8)
text("USB PWR", 128.3, 89.5, 0.8)

# reference texts clear of the IC/socket silkscreen: capacitors to the right, IIC resistors inside their body outline
def ref_at(ref, dx, dy, size=None):
    f = B.b.FindFootprintByReference(ref); t = f.Reference()
    t.SetPosition(pcbnew.VECTOR2I(f.GetPosition().x + pcbnew.FromMM(dx), f.GetPosition().y + pcbnew.FromMM(dy)))
    t.SetTextAngleDegrees(0)
    if size: t.SetTextSize(pcbnew.VECTOR2I_MM(size, size)); t.SetTextThickness(pcbnew.FromMM(size * 0.15))
for ref in ("C14", "C15"):
    ref_at(ref, 5.6, 0)
for ref in ("R7a", "R8a", "R7b", "R8b"):
    ref_at(ref, 3.81, 0, 0.8)
# small THT GND pads that the plane can only reach from one side: solid connection instead of a thermal relief
for ref in ("T1", "C14", "C15", "C16"):
    for p in B.b.FindFootprintByReference(ref).Pads():
        if p.GetNetname() == "GND":
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

B.gnd_fanout()
B.save(OUT)
