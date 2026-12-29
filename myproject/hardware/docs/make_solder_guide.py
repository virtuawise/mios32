# Builds docs/soldeer_guide.html: a step-by-step soldering guide (small -> large parts) for the left PCB and the
# column PCB, with the exact position of every part read from the KiCad boards. Run: python3 make_solder_guide.py
import json, math, os, re

HW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "soldeer_guide.html")


def rot(px, py, a):
    """KiCad: positive angle = counter-clockwise on screen (y down)."""
    r = math.radians(a)
    return px * math.cos(r) + py * math.sin(r), -px * math.sin(r) + py * math.cos(r)


def parse_board(path):
    t = open(path).read()
    idx = [m.start() for m in re.finditer(r'\n\t\(footprint "', t)] + [len(t)]
    parts = {}
    for a, b in zip(idx, idx[1:]):
        blk = t[a:b]
        end = blk.find("\n\t)")
        blk = blk[:end] if end > 0 else blk
        fp = re.search(r'\(footprint "([^"]*)"', blk).group(1)
        layer = re.search(r'\(layer "([^"]+)"\)', blk).group(1)
        at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', blk)
        fx, fy, fa = float(at.group(1)) - 100, float(at.group(2)) - 100, float(at.group(3) or 0)
        ref = re.search(r'\(property "Reference" "([^"]*)"', blk).group(1)
        val = re.search(r'\(property "Value" "([^"]*)"', blk).group(1)
        pads = []
        for m in re.finditer(r'\(pad "(\w*)" (\w+) (\w+)\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\(size ([-\d.]+) ([-\d.]+)\)', blk):
            num, kind, shape = m.group(1), m.group(2), m.group(3)
            dx, dy = rot(float(m.group(4)), float(m.group(5)), fa)
            pads.append({"n": num, "k": kind, "s": shape, "x": round(fx + dx, 3), "y": round(fy + dy, 3),
                         "w": float(m.group(7)), "h": float(m.group(8)), "a": float(m.group(6) or 0)})
        # courtyard -> body outline
        xs, ys = [], []
        for m in re.finditer(r'\(fp_(?:line|rect|circle|arc|poly)(.*?)\(layer "[FB]\.CrtYd"\)', blk, re.S):
            for x, y in re.findall(r'\((?:start|end|mid|center|xy) ([-\d.]+) ([-\d.]+)\)', m.group(1)):
                dx, dy = rot(float(x), float(y), fa); xs.append(fx + dx); ys.append(fy + dy)
        if not xs:
            for p in pads:
                xs += [p["x"] - p["w"] / 2, p["x"] + p["w"] / 2]; ys += [p["y"] - p["h"] / 2, p["y"] + p["h"] / 2]
        parts[ref] = {"ref": ref, "val": val, "fp": fp, "side": "onder" if layer == "B.Cu" else "boven",
                      "x": round(fx, 2), "y": round(fy, 2), "rot": fa, "pads": pads,
                      "box": [round(min(xs), 2), round(min(ys), 2), round(max(xs), 2), round(max(ys), 2)] if xs else None}
    return parts


def nat(r):
    m = re.match(r"([A-Z]+)(\d+)", r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)


def refs(parts, val=None, fp=None, pref=None):
    out = [r for r, p in parts.items() if (val is None or p["val"] == val) and (fp is None or p["fp"].startswith(fp))
           and (pref is None or re.match(pref + r"\d", r))]
    return sorted(out, key=nat)


SK_WARN = ("NIET SOLDEREN op dit bord (eerste batch). De pads zitten op de bovenkant: een SK6812MINI-E zou hier met de "
           "lens naar beneden komen. De LED's komen op het aparte LED-bordje (tabblad 'LED-bordje') dat onder dit PCB "
           "wordt geschroefd en door deze gaten omhoog schijnt. Laat de pads leeg en vink deze stap gewoon af.")


USB5V = ("Zonder labvoeding: (1) eerst met de multimeter op Ω meten tussen 5 V en GND – mag niet ~0 Ω zijn (dan eerst de "
         "kortsluiting zoeken). (2) 5 V uit een USB-lader of de USB-poort van je computer (oude USB-kabel doorknippen: rood = +5 V, "
         "zwart = GND, of een USB-breakoutje). (3) De multimeter op het 200 mA-bereik (stekker in de mA-bus!) IN SERIE in de "
         "+5 V-draad: zo zie je de stroom, en de zekering in de meter plus de beveiliging van de USB-poort beschermen het bord. "
         "Loopt de stroom boven ~50 mA of wordt iets warm: meteen loskoppelen.")


SMALLKEY_LED = ("Dit zijn gewone 3FTH9's zonder LED (679-3730-5-ND): de gekleurde 3FTH965/940/980 zijn niet leverbaar. "
                "Druk VOOR het solderen een rechthoekige 2×3×4 mm LED van onder in de switch: lange poot (anode) in het RONDE "
                "gat (pad 6), korte poot (kathode) in het VIERKANTE gat (pad 5, rood op de kaart). Controleer dat de toets nog "
                "klikt en dat de LED-pootjes door de twee LED-gaten van het PCB komen. Switch-pinnen + LED-pootjes samen solderen.")


def left_steps(P):
    return [
        {"t": "Weerstand 10 kΩ", "pkg": "0603", "refs": refs(P, "10k"), "note": "Geen polariteit. Pull-ups van de toetsen/encoders."},
        {"t": "Weerstand 680 Ω", "pkg": "0603", "refs": refs(P, "680"), "note": "Alle 14: R25–R37 = voorschakelweerstanden van de LED's in de 13 kleine toetsen (S1–S13), R38 = beat-LED. Geen polariteit. Niet verwisselen met 10 kΩ (opdruk 681 vs 103). Tip: lijken geel/rood later veel feller dan wit, dan kun je hun weerstand nog door 1 kΩ vervangen."},
        {"t": "Weerstand 33 Ω", "pkg": "0603", "refs": refs(P, "33"), "note": "Geen polariteit. Serieweerstand in de LED-datalijn (opdruk 330 of 33R0)."},
        {"t": "Condensator 100 nF", "pkg": "0603", "refs": [r for r in refs(P, "100nF") if not r.startswith("CL")], "note": "Geen polariteit. Ontkoppeling bij elk IC: zit naast de VCC-pin. (CL1–CL5 bij de LED-plekken: overslaan, zie de LED-stap.)"},
        {"t": "Condensator 1 µF", "pkg": "0603", "refs": refs(P, "1uF"), "note": "Geen polariteit. In- en uitgang van de 3,3 V-regelaar U8. Ongemerkt: houd ze apart van de 100 nF!"},
        {"t": "Condensator 10 µF", "pkg": "0805", "refs": refs(P, "10uF"), "note": "Geen polariteit."},
        {"t": "Reset-supervisor MCP100T-300", "pkg": "SOT-23 (3 pootjes)", "refs": refs(P, "MCP100T-300"), "note": "Past maar op één manier (2 pootjes aan de ene kant, 1 aan de andere)."},
        {"t": "3,3 V-regelaar AP2112K-3.3", "pkg": "SOT-23-5", "refs": refs(P, "AP2112K-3.3"), "note": "Let op: zelfde behuizing als U6 – niet verwisselen. Opdruk op het IC controleren. 3 pootjes aan de ene kant, 2 aan de andere."},
        {"t": "Buffer 74AHCT1G125", "pkg": "SOT-23-5", "refs": refs(P, "74AHCT1G125"), "note": "Niveau-omzetter 3,3 → 5 V voor de LED-data. Zelfde behuizing als U8 – niet verwisselen."},
        {"t": "Schuifregister 74HC165", "pkg": "SOIC-16", "refs": refs(P, "74HC165"), "note": "Pin 1 = stip/inkeping op het IC → rode pad op de kaart. Eerst één hoekpin vastzetten, uitlijnen, dan de rest. Daarna met loep op bruggen controleren."},
        {"t": "Schuifregister 74HC595", "pkg": "SOIC-16", "refs": refs(P, "74HC595"), "note": "Pin 1 = stip/inkeping → rode pad. Niet verwisselen met de 165 (opdruk lezen!)."},
        {"test": True, "t": "TEST 1 – voeding", "note": "MEETPUNTEN (op de kaart): + op J1 pin 4 (+5 V), – op J1 pin 2 (GND). J1 is nog niet gesoldeerd: steek een los pinnetje (afgeknipt van een header) of de meetpen in het gat. " + USB5V + " Verwacht: een paar mA. Meet daarna met spanning erop: C9 pad 1 (geel, +3,3 V) t.o.v. C9 pad 2 → 3,2–3,4 V. Extra Ω-check van de LED-voeding: J7 pin 1 ↔ pin 2 niet ~0 Ω.", "probe": [["J1", "4", "+5V", "v5"], ["J1", "2", "GND", "gnd"], ["C9", "1", "3,3V", "v3"], ["C9", "2", "GND", "gnd"], ["J7", "1", "VLED", "v5"], ["J7", "2", "GND", "gnd"]]},
        {"t": "RGB-LED SK6812MINI-E – OVERSLAAN", "pkg": "leeg laten", "refs": refs(P, "SK6812MINI-E") + refs(P, pref="CL"), "warn": SK_WARN, "note": "Ook de 100 nF CL1–CL5 naast deze plekken overslaan: het LED-bordje heeft zijn eigen condensator bij elke LED."},
        {"t": "Elco 220 µF 10 V", "pkg": "SMD 6,3 × 7,7", "refs": refs(P, "220uF 10V"), "note": "ONDERKANT. Polariteit! Zwarte streep op de elco = min, moet aan de min-kant van de print-opdruk. Rode pad = pad 1 (+)."},
        {"t": "Pinheader 1×3 LED_OUT", "pkg": "2,54 mm", "refs": refs(P, "LED_OUT"), "note": "ONDERKANT: header aan de onderkant insteken, solderen aan de bovenkant. Hier komt de kabel naar J1 (IN) van het LED-bordje van dit PCB."},
        {"t": "Draadbrug LED-data: R40 → J6 pin 2", "pkg": "dun draadje", "show": ["R40", "J6"], "warn": "Nodig voor het LED-bordje (eerste batch). Zonder deze brug komt de LED-data niet op J6.", "note": "Op de BOVENKANT, kort draadje (geïsoleerd, bv. wire-wrap 30 AWG, ~15 mm): van het uiteinde van R40 aan de kant van de bovenrand van het PCB (dat is LED_IN, het spoor naar beneden loopt daar vandaan; het andere uiteinde = uitgang van U6) naar het soldeerpunt van de MIDDELSTE pin van J6. Plat langs het PCB leggen, de plate zit er 3,5 mm boven. Daarna meten: R40 (die kant) ↔ J6 pin 2 = 0 Ω, en R40 andere kant ↔ J6 pin 2 = 33 Ω."},
        {"t": "IDC-connector 2×5", "pkg": "2,54 mm, met kraag", "refs": refs(P, fp="IDC-Header_2x05"), "note": "ONDERKANT: insteken van onder, solderen aan de bovenkant. Uitsparing (notch) in de kraag volgens de opdruk op de onderkant. Eerst één pin, recht zetten, dan de rest. J1 = core J8/J9, J2 = naar column 1, J4 = OLED-bus uit, J5 = core J4B."},
        {"t": "IDC-connector 2×8", "pkg": "2,54 mm, met kraag", "refs": refs(P, fp="IDC-Header_2x08"), "note": "ONDERKANT, zelfde als hierboven. J3 = core J15A (OLED's)."},
        {"t": "Voedingsconnector 2-pin, 3,96 mm (Molex KK 396)", "pkg": "3,96 mm", "refs": refs(P, "5V_LED_IN"), "note": "Op het PCB komt de MANNELIJKE header met 2 pennen: WM18823-ND (Molex 09-65-2028). De vrouwelijke behuizing (WM2100-ND) + crimpcontacten (WM2300-ND) gaan aan de voedingskabel. Een gewone 2,54 mm-pinheader past NIET (steek 3,96 mm). ONDERKANT: van onder insteken, bovenop solderen; het vergrendelnokje naar de kant waar de stekker vandaan komt. Alternatief: de voedingsdraden (min. 22 AWG) direct in de gaten solderen, met trekontlasting. Pin 1 (rode pad) = +5 V, pin 2 = GND – controleer dit voordat je de voeding aansluit."},
        {"t": "Beat-LED 3 mm rood", "pkg": "THT", "refs": refs(P, "3mm red"), "note": "Polariteit: korte poot (platte kant van de LED) = kathode = de vierkante pad (rood op de kaart, pad 1 = K). Lange poot in de ronde pad. Als LAATSTE solderen, zonder afstandhouder: het kraagje onderaan de LED (≈3,8-4 mm) past niet door het 3,6 mm gat van de schakelplaat - vijl/schuur het rond tot ≈3 mm. Schakelplaat + frontpaneel erop, LED van voren door de plaat in de gaatjes, omhoog duwen tot de bol in het 3,2 mm gat van het frontpaneel zit (gelijk met of net onder het oppervlak), één poot solderen, controleren, dan de tweede."},
        {"t": "Encoder EC11E (datawheel)", "pkg": "THT", "refs": refs(P, "EC11E"), "note": "Past maar op één manier (3 pinnen A-C-B aan de ene kant, 2 drukknop-pinnen aan de andere). Ook de 2 bevestigingslippen solderen. Recht en plat op het PCB."},
        {"t": "Kleine toets MEC 3FTH9 + LED 2×3×4 mm", "pkg": "THT", "refs": refs(P, fp="SW_MEC_3FTH9"), "warn": "De LED moet IN de switch vóór je de switch soldeert: achteraf krijg je hem er niet meer in (dan desolderen).", "note": SMALLKEY_LED + " LED eerst voorbuigen in print/ledbuigmal. Kleuren: S1–S8 warm wit (Step, Track, Param, Trigger, Instr., Mute, Phrase, Bookm.), S9 Solo / S10 Metr. / S11 Loop / S13 Live geel, S12 Rec. rood. Plat op het PCB drukken, eerst 1 pin, controleren, dan de rest. Tip: eerst één witte en één gele/rode toets solderen en de helderheid in het donker vergelijken. Kapjes: mat wit 1T16 op alle 13 (NIET 1TS16)."},
        {"t": "MX-switches (transport)", "pkg": "MX, 5-pin", "refs": refs(P, fp="SW_Cherry_MX"), "note": "ALS LAATSTE en via de plate: eerst alle 5 switches van boven in de switch plate klikken, dan plate + switches op het PCB zetten (spacer-buisjes 3,5 mm bij de stack-gaten), pinnen door de gaten, dan pas solderen. SW1 Rew, SW2 Fwd, SW3 Stop, SW4 Play, SW5 Pause."},
    ]


def column_steps(P):
    return [
        {"t": "Weerstand 10 kΩ", "pkg": "0603", "refs": refs(P, "10k"), "note": "Geen polariteit. Pull-ups van toetsen en encoders."},
        {"t": "Condensator 100 nF", "pkg": "0603", "refs": [r for r in refs(P, "100nF") if not r.startswith("CL")], "note": "Geen polariteit. C1–C3 bij de IC's. (CL1–CL12 bij de LED-plekken: overslaan, zie de LED-stap.)"},
        {"t": "Condensator 10 µF", "pkg": "0805", "refs": refs(P, "10uF"), "note": "Geen polariteit. Ongemerkt: houd ze apart van de 22 µF."},
        {"t": "Condensator 22 µF", "pkg": "0805", "refs": refs(P, "22uF"), "note": "Geen polariteit. Buffer voor de OLED-voeding."},
        {"t": "Schuifregister 74HC165", "pkg": "SOIC-16", "refs": refs(P, "74HC165"), "note": "Pin 1 = stip/inkeping → rode pad. Deze zitten later ONDER het OLED-display: nu goed controleren op bruggen, later kom je er niet meer bij."},
        {"t": "Soldeerjumper CS (één per bord!)", "pkg": "soldeerbrug", "refs": refs(P, pref="JP"), "note": "Maak precies ÉÉN brug met een klodder tin, afhankelijk van de plek van het bord: column 1 → JP1 (CS0), column 2 → JP2 (CS1), column 3 → JP3 (CS2), column 4 → JP4 (CS3). Schrijf het nummer met stift op het bord. Vink hier alleen de jumper aan die je gemaakt hebt."},
        {"test": True, "t": "TEST 1 – voeding", "note": "MEETPUNTEN (op de kaart): + op J1 pin 4 (+5 V), – op J1 pin 2 (GND); J1 is nog niet gesoldeerd: los pinnetje of meetpen in het gat. " + USB5V + " Verwacht: onder 1 mA (zonder OLED). Daarna met 5 V erop controleren of de spanning bij de IC's aankomt: rood op de + en zwart op de – van C1, C2 en C3 (de 100 nF naast elk IC; zelfde als U1–U3 pin 16 t.o.v. pin 8) → overal ≈ 5 V, en de IC's blijven koud.", "probe": [["J1", "4", "+5V", "v5"], ["J1", "2", "GND", "gnd"], ["C1", "1", "C1 (rood +)", "v5", 1], ["C1", "2", "", "gnd", 1], ["C2", "1", "C2 (rood +)", "v5", 1], ["C2", "2", "", "gnd", 1], ["C3", "1", "C3 (rood +)", "v5", 1], ["C3", "2", "", "gnd", 1]]},
        {"t": "RGB-LED SK6812MINI-E – OVERSLAAN", "pkg": "leeg laten", "refs": refs(P, "SK6812MINI-E") + refs(P, pref="CL"), "warn": SK_WARN, "note": "Ook de 100 nF CL1–CL12 naast deze plekken overslaan: het LED-bordje heeft zijn eigen condensator bij elke LED. De OLED-voeding heeft C6 (22 µF) al."},
        {"t": "Pinheader 1×3 LED_IN / LED_OUT", "pkg": "2,54 mm", "refs": refs(P, fp="PinHeader_1x03"), "note": "ONDERKANT: insteken van onder, solderen aan de bovenkant. J5 is nodig: daar komt de 5 V voor de OLED via de kabel van J3 van het LED-bordje. J6 wordt niet meer gebruikt (mag je overslaan, solderen kan geen kwaad)."},
        {"t": "IDC-connector 2×5", "pkg": "2,54 mm, met kraag", "refs": refs(P, fp="IDC-Header_2x05"), "note": "ONDERKANT. Notch volgens de opdruk. J1 SRIO_UP (naar links), J2 SRIO_DN (naar rechts), J3 OLED-bus in, J4 OLED-bus uit."},
        {"t": "Encoder EC11E", "pkg": "THT", "refs": refs(P, "EC11E"), "note": "Recht en plat; ook de bevestigingslippen solderen."},
        {"t": "OLED Newhaven NHD-3.12-25664UCY2", "pkg": "1×20 header", "refs": refs(P, pref="J7") or ["J7"], "note": "VOORAF op het display: de 0 Ω van R14 naar R15 verplaatsen (jumper-optie #1, README 'Power'). Display met de 4 M2.5×12-schroeven (H1–H4) op 4,5 mm afstandhouders vastzetten, dan pas de 20 pinnen solderen. De module is 6 mm dik inclusief de omgevouwen ribbon (~2 mm onder de module-print): met 4,5 mm blijft de ribbon ~0,75 mm boven de 74HC165's en komt het glas op 8,5 mm (1,5 mm onder het frontpaneel). Voor de zekerheid Kapton op de IC's. Het display bedekt de IC's – die moeten dus al getest zijn."},
        {"t": "MX-switches (GP / select / functie)", "pkg": "MX, 5-pin", "refs": refs(P, fp="SW_Cherry_MX"), "note": "ALS LAATSTE en via de plate: eerst alle 12 switches in de switch plate klikken, plate + switches op het PCB (spacer-buisjes 3,5 mm), dan solderen. SW1–SW4 GP, SW5–SW8 select, SW9–SW12 functie."},
    ]


LEDB_MOUNT = ("Pas NA het solderen van de MX-switches op het hoofd-PCB. LED-bordje met de onderdelen naar BENEDEN plat tegen de "
              "onderkant van het hoofd-PCB: de pinnen van de switches vallen in de gaten. De M2.5×10-stackschroeven (gaten 2,7 mm), "
              "(van onder: LED-bordje → PCB → busje 3,5 mm → plate → standoff in het frontpaneel). ")

def ledboard_steps(P, n, ncap, extra_headers, mount_extra):
    return [
        {"t": "Condensator 100 nF", "pkg": "0603", "refs": refs(P, "100nF"), "note": "ONDERKANT (alle onderdelen van het LED-bordje zitten op de onderkant – de bovenkant blijft vlak). Geen polariteit. Eén onder elke LED."},
        {"t": "Condensator 10 µF", "pkg": "0805", "refs": refs(P, "10uF"), "note": "ONDERKANT. Geen polariteit. Buffer bij de ingang."},
        {"t": "RGB-LED SK6812MINI-E (Adafruit 4960)", "pkg": "reverse mount", "refs": refs(P, "SK6812MINI-E"),
         "warn": "Hier WEL goed: op de ONDERKANT, het lijfje steekt door het gat, de lens wijst naar de BOVENKANT (de kale kant). Eerst één LED proef-passen. Pin 1 (VDD) = rode pad op de kaart; vergelijk de markering op de LED met de datasheet voor je soldeert – een omgekeerde LED gaat stuk.",
         "note": "Lage temperatuur (~300 °C), kort solderen. Eerst één pootje vastzetten, kijken of het lijfje recht in het gat zit, dan de andere drie."},
        {"test": True, "t": "TEST – voeding", "note": "MEETPUNTEN (op de kaart): + op J1 pin 1 (VLED), – op J1 pin 3 (GND); header nog niet gesoldeerd: pinnetje of meetpen in het gat. " + USB5V + " Verwacht: ~1 mA per LED in rust (dus ~5 resp. ~12 mA). De LED's blijven uit zolang er geen data komt – dat is normaal.", "probe": [["J1", "1", "VLED", "v5"], ["J1", "3", "GND", "gnd"]]},
        {"t": "Draadjes direct in J1/J2/J3", "pkg": "geen header", "refs": refs(P, fp="PinHeader_1x03"), "note": "Geen headers: er is onder de bordjes te weinig ruimte voor stekkers (Discovery/core). Soepel draad, bv. 26 AWG siliconen, 3 kleuren: pin 1 = 5 V (rood), pin 2 = data (geel/wit), pin 3 = GND (zwart). Draad van de ONDERKANT in het gat steken (gestript eind net niet door de bovenkant) en aan de ONDERKANT solderen. De bovenkant moet vlak blijven: die ligt plat tegen het hoofd-PCB – steekt er toch een draadeind of tinbolletje uit, plat afknippen/wegzuigen. Lengte: tot het volgende bordje + ~3 cm, en een beetje twisten. Trekontlasting: een druppel lijm of een tie-wrap. " + extra_headers},
        {"test": True, "t": "Monteren + kabels", "note": LEDB_MOUNT + mount_extra},
    ]

def ledleft_steps(P):
    return ledboard_steps(P, 5, 5, "J1 = IN (kabel van J6 van het left-PCB, na de draadbrug R40 → J6), J2 = OUT (kabel naar J1 van het LED-bordje van column 1). Kabels 1-op-1: pin 1 = 5 V, 2 = data, 3 = GND.",
                          "Dit bordje hangt maar aan 2 schroeven (bovenrand): zet de onderrand vast met een strookje dubbelzijdige tape (dun, bv. 3M 467) tegen het PCB.")

def ledcol_steps(P):
    return ledboard_steps(P, 12, 12, "J1 = IN (van het vorige LED-bordje), J2 = OUT (naar het volgende; bij column 4 leeg), J3 = naar J5 van het column-PCB erboven (5 V voor de OLED). Kabels 1-op-1: pin 1 = 5 V, 2 = data, 3 = GND.",
                          "4 schroeven (de stack-gaten bij y 80 en 104).")

def core_steps(P):
    return [
        {"t": "Weerstand 2,2 kΩ (axiaal)", "pkg": "1/4 W, steek 7,62 mm", "refs": refs(P, "2.2k"), "note": "Geen polariteit. Plat op het bord, pootjes aan de onderkant afknippen. IIC-pull-ups naar 5 V; R7b is ook de pull-up van de LED-datalijn (PB6 op J4B) – die is nodig."},
        {"t": "LCD-onderdelen – OVERSLAAN", "pkg": "leeg laten", "refs": ["R12", "R13", "T1", "P1", "P2"], "note": "Alleen voor een karakter-LCD (helderheid/contrast). De SEQ gebruikt OLED's: leeg laten en afvinken."},
        {"t": "CAN / MBNet – OVERSLAAN", "pkg": "leeg laten", "refs": ["R11", "D1", "J18"], "note": "MBNet koppelt meerdere cores (bv. MIDIbox SID). Niet nodig voor de SEQ: leeg laten."},
        {"t": "SD-kaarthouder SD1 – OVERSLAAN", "pkg": "leeg laten", "refs": ["SD1"], "note": "De TE 2041021-4 is niet meer leverbaar. De microSD komt op een Adafruit 4682-bordje aan J16 (laatste stap)."},
        {"t": "Keramische condensator 100 nF", "pkg": "schijf, steek 2,5 mm", "refs": refs(P, "100n"), "note": "Geen polariteit. C14 = IC2 (VLCD), C15 = IC1 (+5 V), C16 = +3,3 V."},
        {"t": "Weerstandsarray 4×1 kΩ", "pkg": "SIP-5", "refs": ["R33"], "note": "WEL polariteit: de stip/streep op de array (gemeenschappelijke pin) moet op pin 1 = het vierkante pad (rood op de kaart). Pull-ups van de OLED-bus (RS/RW/E1/E2)."},
        {"t": "IC-voetje DIP-20 / DIP-16", "pkg": "DIP", "refs": ["IC1", "IC2"], "note": "Alleen de voetjes, de IC's nog NIET erin. De inkeping van het voetje naar de inkeping op de opdruk (pin 1 = rode pad). Eerst twee hoekpinnen solderen, plat drukken, dan de rest."},
        {"t": "Pinheaders J2 / J17 / J15_S", "pkg": "2,54 mm", "refs": ["J2", "J17", "J15_S"], "note": "J2 = 5 V-ingang (pin 1 = vierkant = +5 V, pin 2 = GND; NIET tegen ompolen beveiligd). J17 solderen maar OPEN laten (geen jumper): de Discovery krijgt zijn 5 V van J2. J15_S: 3-pins, de jumper komt later op 3V3."},
        {"t": "IDC-connector 2×5", "pkg": "2,54 mm, met kraag", "refs": refs(P, fp="IDC-Header_2x05"), "note": "Box headers: de uitsparing (notch) volgens de opdruk. J8/9 + J19 = SRIO (panel), J4A/J4B = IIC (J4B: LED-data), J16 = SD, J5A/J5B/J10A/J10B = I/O, J11E = MIDI. Eerst één pin, recht zetten, dan de rest."},
        {"t": "IDC-connector 2×8", "pkg": "2,54 mm, met kraag", "refs": ["J15A"], "note": "OLED-bus (J15). Notch volgens de opdruk."},
        {"t": "Tweede 2×8 J15B – OVERSLAAN", "pkg": "leeg laten", "refs": ["J15B"], "note": "Parallel aan J15A (voor een tweede LCD). Niet nodig: leeg laten."},
        {"t": "Pinsockets 2×25 voor de Discovery", "pkg": "2,54 mm", "refs": ["SK1", "SK2"], "note": "Tip: steek beide sockets EERST op de pinnen van de Discovery, zet het geheel op het PCB en soldeer zo – dan staan ze exact op de goede afstand en recht. Daarna de Discovery er weer af halen voor de test."},
        {"test": True, "t": "TEST 1 – voeding (zonder IC's en Discovery)", "note": "MEETPUNTEN (op de kaart): + op J2 pin 1 (+5 V), – op J2 pin 2 (GND). Eerst Ω-meting: mag niet ~0 Ω zijn. Dan 5 V erop (labvoeding met stroombegrenzing ~100 mA, of " + "de USB-methode van de andere borden). Verwacht: ~0 mA. Meet met rood op + en zwart op – van C15 (= IC1-voetje pin 20 t.o.v. pin 10) → ≈ 5 V. Krijg je −5 V: meetsnoeren omgedraaid.", "probe": [["J2", "1", "+5V", "v5"], ["J2", "2", "GND", "gnd"], ["C15", "1", "C15 (rood +)", "v5", 1], ["C15", "2", "", "gnd", 1]]},
        {"test": True, "t": "IC's, jumper en Discovery plaatsen", "show": ["IC1", "IC2", "J15_S", "SK1", "SK2"], "note": "Spanning ERAF. IC1 = 74HCT541 (HCT! een gewone HC werkt niet met de 3,3 V-signalen), IC2 = 74HC595; inkeping naar de inkeping van het voetje, pootjes eerst iets naar binnen buigen op tafel. Jumper J15_S op pin 2–3 (3V3, voor de OLED's). Discovery erop volgens de opdruk: micro-USB (OTG, MIDI) naar de linkerrand, ST-LINK-USB naar rechts. Controleer dat er geen pin naast een socket zit."},
        {"test": True, "t": "TEST 2 – met Discovery", "note": "5 V op J2 (NIET tegelijk de ST-LINK-USB insteken zolang J2 voeding heeft). De Discovery-LED's gaan aan. Verwacht: ~100–150 mA. Meet: C16 rood op + / zwart op – → 3,0–3,3 V (van de Discovery), J16 pin 3 t.o.v. pin 1 → zelfde, C14 → 3,3 V (VLCD via J15_S), C15 → 5 V. Niets mag warm worden.", "probe": [["C16", "1", "C16 (3,3V)", "v3", 1], ["C16", "2", "", "gnd", 1], ["C14", "1", "C14 (3,3V)", "v3", 1], ["C14", "2", "", "gnd", 1], ["J16", "3", "J16 3V3", "v3"], ["J16", "1", "", "gnd"]]},
        {"test": True, "t": "microSD (Adafruit 4682) aan J16", "show": ["J16"], "note": "Kabel van J16 naar het microSD-bordje (IDC-stekker 2×5 op J16, losse draadjes aan het bordje): pin 1/2 = GND, pin 3/4 = 3V (3V3), pin 5 = DO (PA6, MISO), pin 6 = DI (PA7, MOSI), pin 7 = CLK (PA5), pin 10 = CS (PB2). Pin 8 en 9 niet aansluiten. Kort houden (< 15 cm)."},
    ]


# Digi-Key order numbers per step (from ../BOM_full.csv; a manufacturer number works in the Digi-Key search and in
# the bulk-add box). Matched on the start of the step title; first match wins.
DK = [
    ("Weerstand 10 k", ["ERJ-3EKF1002V"]), ("Weerstand 680", ["RC0603FR-07680RL"]), ("Weerstand 33", ["ERJ-3EKF33R0V"]),
    ("Condensator 100 nF", ["CC0603KRX7R9BB104"]), ("Condensator 1 µF", ["CC0603KRX5R7BB105"]),
    ("Condensator 10 µF", ["GRM21BR61E106KA73L"]), ("Condensator 22 µF", ["CL21A226MPQNNNE"]),
    ("Elco 220", ["EEE-FK1A221XP"]), ("Reset-supervisor", ["MCP100T-300I/TT"]), ("3,3 V-regelaar", ["AP2112K-3.3TRG1"]),
    ("Buffer 74AHCT1G125", ["SN74AHCT1G125DBVR"]), ("Schuifregister 74HC165", ["74HC165D,653"]),
    ("Schuifregister 74HC595", ["SN74HC595DR"]), ("RGB-LED SK6812MINI-E (", ["1528-4960-ND"]),
    ("Pinheader 1×3", ["61300311121"]), ("Pinheaders 1×3", ["61300311121"]),
    ("IDC-connector 2×5", ["61201021621", "kabelkant: 61201023021", "flatcable: 19-3365/10100-DS-ND"]),
    ("IDC-connector 2×8", ["61201621621", "kabelkant: 61201623021", "flatcable: 19-3365/16100-DS-ND"]),
    ("Voedingsconnector", ["header op PCB: WM18823-ND", "kabelkant stekker: WM2100-ND", "contacten: WM2300-ND"]),
    ("Encoder EC11E", ["EC11E15244G1 (bij Digi-Key vaak niet op voorraad, TME heeft hem)"]),
    ("Kleine toets MEC 3FTH9", ["679-3730-5-ND", "kapje 1T16 mat wit (13×, DigiKey pas vanaf 04-2027, RS 495-2501): 679-2121-ND", "LED 2×3×4 mm (nog niet gekozen): zie BOM"]),
    ("OLED Newhaven", ["NHD-3.12-25664UCY2-ND", "header: 61302011121"]),
    ("Weerstand 2,2", ["CFR-25JB-52-2K2"]), ("Keramische condensator 100", ["K104K15X7RF5TL2"]),
    ("Weerstandsarray", ["4605X-101-102LF"]), ("IC-voetje", ["DIP-20: 1-2199298-6", "DIP-16: 1-2199298-4", "IC1: CD74HCT541E", "IC2: SN74HC595N"]),
    ("Pinheaders J2", ["61300211121", "3-pins J15_S: 61300311121", "jumper: 60900213421"]),
    ("Pinsockets 2×25", ["S7128-ND", "Discovery: 497-16287-ND"]),
    ("MX-switches", ["1528-4954-ND", "caps: 1528-5008-ND"]),
]

def dk_links(title):
    from urllib.parse import quote
    for pre, pns in DK:
        if title.startswith(pre):
            out = []
            for s in pns:
                label, _, pn = s.rpartition(": ")
                pn = pn.split(" (")[0]
                url = None if pn == "zie BOM" else "https://www.digikey.nl/nl/products/result?keywords=" + quote(pn)
                out.append([s, url])
            return out
    return None


boards = []
FIRST_BATCH = "c021f9b7"     # the PCBs that were delivered (LEDs on F.Cu); the build scripts now put them on the bottom
def first_batch(path):
    import subprocess, tempfile
    src = subprocess.run(["git", "show", FIRST_BATCH + ":myproject/hardware/" + path], capture_output=True, text=True,
                         cwd=HW, check=True).stdout
    f = tempfile.NamedTemporaryFile("w", suffix=".kicad_pcb", delete=False); f.write(src); f.close()
    return f.name

for key, name, path, size, stepsf, mult in [
        ("left", "Left PCB", "left/left.kicad_pcb", (100.3, 126.0), left_steps, 1),
        ("ledleft", "LED-bordje left", "ledboard/ledleft.kicad_pcb", (98.3, 27.5), ledleft_steps, 1),
        ("column", "Column PCB", "column/column.kicad_pcb", (90.6, 126.0), column_steps, 4),
        ("ledcol", "LED-bordje column", "ledboard/ledcol.kicad_pcb", (90.6, 66.5), ledcol_steps, 4),
        ("core", "Core", "core/core.kicad_pcb", (140.0, 92.0), core_steps, 1)]:
    P = parse_board(first_batch(path) if key in ("left", "column") else os.path.join(HW, path))
    st = stepsf(P)
    POL = ("SOT-23", "SOIC", "reverse mount", "SMD 6,3", "3,96", "2,54", "THT", "SIP", "DIP")
    for s in st:
        if not s.get("test") and dk_links(s["t"]): s["dk"] = dk_links(s["t"])
        s["pol"] = any(k in s.get("pkg", "") for k in POL) and not s["t"].startswith("Encoder")
        if s["t"].startswith("Kleine"): s["pol"], s["pin1"] = True, "5"     # red = LED kathode (square pad 5), not switch pad 1
        for r in s.get("refs", []):
            assert r in P, (key, r)
    used = {r for s in st for r in s.get("refs", [])}
    missing = [r for r, p in P.items() if r not in used and p["fp"] and not p["fp"].startswith("MountingHole")]
    assert not missing, (key, missing)
    boards.append({"key": key, "name": name, "w": size[0], "h": size[1], "mult": mult, "steps": st,
                   "parts": {r: P[r] for r in P}})
    print(key, len(st), "steps,", len(used), "parts")

html = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "soldeer_guide.template.html")).read()
open(OUT, "w").write(html.replace("/*DATA*/null", json.dumps(boards, separators=(",", ":"))))
print("->", OUT)
