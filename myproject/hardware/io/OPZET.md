# Opzet IO-board, CV-board en CV-jackprint (branch io-board)

Status: **opzet** – nog geen schema of layout. Plaatsing en maten volgen uit het kastmodel
(`case/gen_solidcraft.py`, stage 7; `case/seq_wedge.sc`). Alles met **CONTROLEREN** wordt nagekeken
voordat er een layout komt.

## Overzicht

| Print | Plek in de kast | Maat (mm) | Functie |
|---|---|---|---|
| **IO-board** | horizontaal op 44 mm boven de bodem, tegen de achterwand, boven de core | 462,7 × 62 | MIDI 4 IN + 4 OUT (poort 4 = BLM), 4× IIC-MIDI OUT, USB-C (computer), 4× USB-C host (Teensy 4.1 + hub), SD, 12 V-voeding met 3× 5 V, footswitch, reset |
| **CV-board** | plat op de bodem links van de core (vooraanzicht), 5 mm afstandhouders | 107 × 60 | 8-kanaals DAC, opamps 0–10 V / ±5 V, ±12 V, +10 V-ref, 8 gates |
| **CV-jackprint** | onder de CV-strook bovenop, 10,5 mm onder het paneel | 427 × 24 | 16× WQP-518MA zwart (CV1, Gate1, CV2 … recht achter GP1–16), 16 LED's, 8 uni/bi-schuifjes |

Achterwand (van achteren gezien, links → rechts); de rij ligt zo dat de vaste IO-paal (op het CV-board) tussen reset en
footswitch valt:
`Aan/uit · DC 12V · USB · SD │ IIC1–4 │ IN1 OUT1 IN2 OUT2 IN3 OUT3 IN4/PWR OUT4/BLM │ Reset · Footswitch │ USB HOST 1–4`
(geen LEDs meer op de achterwand; de 74HC595 blijft in de keten, zijn 8 uitgangen liggen vrij op J18).

## Kabels naar de core (bestaande connectoren, pinnen uit `core/build_core.py`)

| Van | Naar | Kabel | Signalen |
|---|---|---|---|
| IO J11E | core **J11E** | flat 2×5 | 1 GND, 2 +5V, 3 PD9 = IN2, 4 PA3 = IN1, 5 PD2 = IN4, 6 PB7 = IN3, 7 PD8 = OUT2, 8 PA2 = OUT1, 9 PC12 = OUT4, 10 PC6 = OUT3 |
| IO J4A | core **J4A** | flat 2×5 | 6 SC (PB10), 8 SD (PB11), 10 +5V, rest GND – pull-ups 2k2 zitten al op de core |
| IO J16 | core **J16** | flat 2×5 | 1/2 GND, 3/4 +3V3, 5 PA6 ← SD DO, 6 PA7 → DI, 7/8 PA5 CLK, 10 PB2 CS |
| IO SRIO in | **column 4 J2** (SRIO_DN) | flat 2×5 | verlengt de schuifregisterketen |
| IO SRIO out | CV-board SRIO in | flat 2×5 | idem (gates) |
| IO J5 | core **J2** | 2 draden | +5V logica / GND (pin 1 vierkant = +5V) |
| IO J6 | left-PCB **J7** (KK396) | 2 draden ≥ 20 AWG | +5V_P voor LEDs + OLED's (tot ~4 A) |
| IO J7 | CV-board J3 | 2 draden | +5V_CV: logica-5 V na een π-filter (ferriet FB4 + 47 µF + 100 nF) voor de DAC en de ±12 V-omzetter |
| IO J19 | Teensy 4.1 USB-hostpinnen | 5-polig kabeltje | 5V (niet aangesloten), D−, D+, GND, GND |
| IO USB | Discovery **CN5** (micro-USB OTG) | korte kabel met micro-B-stekker | VBUS, D+, D−, GND |
| IO RESET | Discovery **NRST** | 1 draad | core heeft NRST op geen enkele connector: draad aan SK1 pin 6 (onderkant core) – **CONTROLEREN** |
| CV-board J19 | core **J19** | flat 2×5 | AOUT-SPI: 3/4 +5V, 5 SI PB4, 6 SO, 7/8 SC, 9 RC2, 10 RC1 |
| CV-board J4 | CV-jackprint J17 | flat 2×20 | 8 CV + 8 gates + 8 uni/bi-lijnen + +10 V + +5 V + 12 GND |

## IO-board

### Voeding (één 12 V-adapter voor alles)
- **12 V-adapter, ≥ 5 A (60 W)**, plug 5,5 × 2,1 mm, plus in het midden. DC-paneeljack PJ-005A (5 A) in de achterplaat →
  **aan/uit-wipschakelaar** → JST-VH J4 op de print, alles bedraad.
- Ompoolbeveiliging: P-MOSFET AO4407A (−30 V, ~12 mΩ), gate via 10k naar GND, zener BZT52C15 gate-source
  (Vgs ≤ 15 V). TVS **SMBJ18A** + 100 µF/25 V op de 12 V-bus (VIN).
- Drie buck-converters **AP64501SP-13** (Diodes, 5 A, 570 kHz, SO-8EP; datasheet DS41980 fig. 1/tabel 1):
  - **U11 → +5V_P**: LEDs + OLED's (left J7 via J6) en de BLM (polyfuse 0,75 A);
  - **U12 → +5V**: logica – core J2 (J5), CV-board (J7), dit board, hub, Teensy;
  - **U13 → +5V_USB**: de 4 USB-hostpoorten (elk begrensd op ~1 A).
  Elk: 3,3 µH Bourns SRP7028A-3R3M (Isat 12 A), 2× 10 µF/25 V in, 3× 22 µF/10 V uit, R1 118k / R2 22,1k → **5,07 V**,
  EN-deler 100k/15k → start pas boven **~9 V** (een 5 V-adapter per ongeluk doet niets), BST 100 nF, COMP 15,8k + 2,7 nF,
  soft-start 10 nF. De thermische pad heeft 4 via's: solderen met hete lucht of van onderen door de via's.
  De eerste 10 µF zit direct naast VIN (pin 2): korte stroomlus, minder uitstraling.
- Ruis: 570 kHz met ±6 % frequentiespreiding, ~10 mV rimpel op de 5 V. Het CV-board krijgt de 5 V via een π-filter
  (~50 dB minder op 570 kHz; geen serieweerstand, de NMA0512 wil ≥ 4,5 V). De LED-stroom (tot ~3 A, PWM) loopt terug
  via J6: die 2 draden ≥ 20 AWG, getwist en kort houden, anders loopt een deel via de lintkabels en de core terug.
- Stroombudget op 5 V: LEDs ~2,5–3,5 A (helderheid begrensd), OLED's 0,7 A, logica ~0,5 A + Teensy 0,1 A, BLM 0,75 A,
  USB 4 × 1 A → ~5,5 A op 12 V maximaal ~3,5 A (bij 85–90 % rendement).

### MIDI (poort 1–4 via UART, J11E)
Schakeling 1-op-1 volgens ucapps **MBHP_MIDI_IO** (`mbhp_midi_io.pdf`), dat direct op J11E hoort:
- IN: **6N138** (DIP-8) met 220 Ω + 1N4148 aan de DIN-kant en 1k pull-up op pin 6, gevoed uit de +5 V van J11E.
  (6N137 kan ook, maar dan 10k pull-up, geen weerstand pin 7 → GND en 100 nF tussen pin 5 en 8.)
- OUT: de STM32-uitgangen staan in **open-drain**; daarom **220 Ω naar +5 V** (DIN pin 4) en **220 Ω naar TX**
  (DIN pin 5) – bevestigd door TK op het forum (geen 47 Ω, pull-up naar 5 V en niet 3,3 V).
- Optioneel: activiteits-LEDs met 74HC00 zoals op MBHP_MIDI_IO – niet nodig, wij gebruiken de SEQ-LED-functies.
- IN1–IN3, OUT1–OUT3: **Same Sky SDS-50J** (Digi-Key CP-2350-ND, Active, ~$1,83, ruim op voorraad), DIN-5 haaks.
  Precieze maten en footprint uit het SDS-J-datasheet halen – **CONTROLEREN** (model nu 20,5 × 20 × 19,5).
- **IN4/PWR en OUT4/BLM: DIN-8**, midiphy gebruikt **Same Sky SDF-80J** voor beide. Volgens ucapps
  (`blm_connector_mbseq.pdf`) gaan MIDI in, MIDI out en +5 V/GND over één kabel; een gewone 5-polige MIDI-stekker past
  in de DIN-8 en gebruikt dan pin 2/4/5 zoals normaal. Welke extra pinnen (6–8) bij midiphy 5 V en GND dragen staat in
  geen enkel openbaar document – **OPEN**: navragen bij midiphy / forum, of doormeten aan een MatriX-kabel. Tot die tijd
  de print zo tekenen dat de 5 V per pin met een jumper of 0 Ω te kiezen is.
  In de SEQ: MENU → MIDI → Misc → BLM op poort 4.

### IIC-MIDI OUT 1–4 (J4A)
- 4× MBHP_IIC_MIDI, out-only-variant (`mbhp_iic_midi_out_only.pdf`): per poort een **PIC16F88** met de ucapps-firmware
  (`mbhp_iic_midi_v1_0c.zip`, niet MIOS), kristal, 220 Ω × 2, DIN-5. Het adres is per PIC vast bedraad op de print.
- De PIC's komen leeg: je moet ze zelf flashen met een PIC-programmer (PICkit of MBHP_BURNER). Leverbaarheid
  PIC16F88-I/P (DIP-18, in voetje) – **CONTROLEREN** bij het bestellen.
- Advies: eerst poort 1–4 bouwen en de IIC-plekken op de print voorzien; de PIC's later bestukken.

### USB-host (4× USB-C, voor class-compliant MIDI: masterkeyboards, synths, controllers)
- **Teensy 4.1** als USB-host (bibliotheek USBHost_t36: hub + meerdere MIDI-apparaten), praat met de core als
  **IIC-MIDI-slave op adres 0x18/0x1A/0x1C/0x1E** (= IIC-MIDI-poort 5–8; poort 1–4 zijn de PIC's op 0x10–0x16) via
  BSS138-niveauomzetters naar de 5 V-IIC-bus. In de SEQ verschijnen ze als 4 extra MIDI-poorten (IN en OUT).
- De Teensy ligt laag: gesoldeerd op pinheaders met 2,5 mm plastic (of een laag voetje), anders raakt hij de connectoren
  onder de column-prints. Alleen VIN (+5V), GND, 3.3V, pin 18 (SDA) en 19 (SCL) zijn verbonden – pinout **CONTROLEREN**
  met de PJRC-kaart. **VIN-VUSB-pad op de Teensy doorsnijden** (anders voeden de SEQ en de computer elkaar bij het flashen).
- Hub **TI TUSB2046B** (LQFP-32, full speed 12 Mbit/s, ruim genoeg voor MIDI), zelfgevoed, per-poort-overstroom,
  6 MHz-kristal ECS-60-20-4VX (Digi-Key XC1571-ND; 27 pF, Rd 1,5k), 27 Ω in elke D+/D−, 15k pull-downs per poort, 1,5k pull-up op de upstream-D+, 3,3 V
  uit een AP2112K. Upstream via J19 en een kort kabeltje naar de 5 hostpinnen van de Teensy.
- Per poort: USB-C GCT USB4085 (zelfde als de computerpoort), **Rp 56k** naar 5 V op CC1/CC2 (Type-C "default power"),
  VBUS pas aan als een apparaat is ingestoken (74LVC1G08: een CC laag → TPS2552 aan; "cold socket", zo voedt de SEQ nooit
  een computer of een andere voeding), **TPS2552** stroombegrenzer 24,9k = ~1,0 A met FAULT naar de hub, USBLC6-2SC6
  ESD, 47 µF op VBUS. Firmware (Teensy + SEQ-poorten) volgt in de emulator.

### USB (computer)
- **Galvanisch gescheiden** met een **ADuM4160** (full speed 12 Mbit/s = wat de STM32 gebruikt, 5 kV): de massa van de
  computer (GND_ISO, alleen rond J1, geen GND-vlak eronder) raakt de SEQ-massa nergens → geen bromlus via de computer naar
  de CV-uitgangen. Computerkant gevoed uit de VBUS van de computer, SEQ-kant uit +5V; PDEN/SPU aan VDD1, SPD/PIN aan VDD2,
  24 Ω in elke D-lijn aan beide kanten, CC1/CC2 5,1k en de mantel (1M ∥ 4,7 nF) naar GND_ISO. VBUS gaat niet naar de
  Discovery (MIOS32 gebruikt geen VBUS-detectie): J8 pin 1 blijft open.
- USB-C (GCT USB4085-GF-A, Digi-Key 2073-USB4085-GF-ACT-ND, volledig doorsteek) op de print, alleen data (USB 2.0).
  De mond steekt 2,5 mm over de printrand en zit gelijk met de buitenkant van de achterplaat. De computer voedt de SEQ
  niet en de SEQ voedt de computer niet.

### DC-ingang
- Same Sky **PJ-005A** (al besteld, 5 A / 24 V), paneelmontage: schroefdraad 5/16"-32, gat **8,2 mm** in de achterplaat, moer en
  ring aan de buitenkant. Bedraad, niet op de print: middenpen (1, +12 V) → aan/uit-schakelaar → **J4.1**, huls (2, GND)
  → **J4.2**; pin 3 (schakelcontact) blijft los. J4 = JST-VH, 2 draden ≥ 20 AWG (5 A).

### SD
- Volledige SD-kaart, push-push: Hirose DM1AA-SF-PEJ(72) (Digi-Key H125734-ND, SMD), gelijk met de buitenkant van de
  achterplaat; SPI op de kaartpinnen 1 CS, 2 DI, 4 VDD, 5 CLK, 7 DO, 3/6 GND. 3,3 V uit J16, 100 nF + 10 µF. 33 Ω in CLK waar de lintkabel aankomt (dempt rinkelen;
  MIOS32 klokt de kaart op de F4 met 10,5 MHz).
  Vervangt de Adafruit 4682 (die kan als noodoplossing blijven).

### Footswitch, reset (eigen schuifregisters, keten na column 4)
- 1× **74HC165** = DIN SR 16: footswitch-jack 6,3 mm (tip naar GND schakelt, pull-up 10k) + 7 vrije ingangen
  (bv. later een Gate-/clock-in). `BUTTON_FOOTSWITCH 16 0` in `MBSEQ_HW.V4`.
  Let op: sommige sustainpedalen zijn "normaal gesloten" – firmware kijkt alleen naar indrukken/loslaten.
- 1× **74HC595** = DOUT SR 3, blijft in de keten (dan blijven de gates DOUT SR 4); de 8 uitgangen liggen vrij op J18
  (de LEDs op de achterwand zijn vervallen voor de USB-hostpoorten).
- Footswitch-jack: de chromen ring steekt door de achterplaat, gelijk met de buitenkant.
- Reset: haakse tactschakelaar, verzonken (met een pen indrukken), naar NRST.
- SRIO-uitgang (2×5) door naar het CV-board.

## CV-board (cv/build_cv.py, ../route.sh cv) – layout klaar, 368 pads OK, DRC schoon
- 107 × 60 mm op de bodem links van de core; 3 van de 4 M3-gaten dragen de IO-board-palen.
- DAC **TLV5630IDW** op core J19 (6 SO → DIN, 7/8 SC → SCLK, 10 RC1 → FS; MODE hoog = µC-modus, LDAC laag, PRE hoog),
  interne referentie 2,048 V → 0–4,095 V. REF ontkoppeld met 4,7 µF ∥ 100 pF (datasheet fig. 13).
- 2× **OPA4171AID** (SOIC-14, rail-to-rail out) op ±12 V uit **NMA0512SC**; per rail 10 µF → ferriet (MHz-pieken) →
  10 Ω + 22 µF 1206 X5R (CL31A226KAHNNNE) (dempt de ~100 kHz-rimpel 30–40 dB; kost 0,06–0,08 V, de NMA geeft ~±13 V bij deze last).
- Per kanaal: niet-inverterend, Rg 15k ∥ Rb 30k (= 10,0k; Rb naar de uni/bi-lijn, die altijd laagohmig op GND of +10 V
  staat, dus de gain is in beide standen gelijk), Rf 15k, Ro 390k (Rf, Rg, Rb 0,1 % 25 ppm dunne film; Ro gewoon 1 %, bepaalt maar 4 % van de gain, < 1 cent drift per 10 °C), Rf in serie met de **gain-trimmer 2k** (3224W, 11 slagen), 1k uitgang binnen de
  terugkoppeling (kortsluitvast, geen meetfout door de belasting), 100 pF compensatie;
  **offset-trimmer 100k** tussen VREF (+2,048 V) en LM4040 (−2,5 V), loper via 390k naar −in.
  Gain 2,54–2,74 (doel 2,604 = 10,667 V bij volle schaal, 1 V/oct), offset +100…−85 mV (DAC-nulfout ±30 mV × 2,6).
- **Uni/bipolair per kanaal** (schuifje op de jackprint): GND → 0 … +10,67 V; +10 V → −5,21 … +5,45 V
  (verschuiving −10 V × Rf/30k). +10 V: LM4040 10 V uit +12 V via 2,2k, RC 1k + 10 µF, OPA171-buffer (last 0–2,9 mA
  afhankelijk van de schuifjes verschuift de referentie niet). Bipolair: 0 V ligt bij noot 64 → transponeren/stemmen;
  `CV_DISPLAY_BIPOLAR` in de opties toont de kalibratiepunten als −5…+5 V. Kalibreren in de stand waarin je het kanaal gebruikt.
- Afregelen: SEQ CV-pagina → kalibratie 1 V → offset-trimmer, 8 V → gain-trimmer, herhalen; daarna eventueel per
  octaaf fijn met de software-punten (12 per kanaal, MBSEQ_GC.V4). Trimmers zijn bereikbaar voordat het IO-board erop zit.
- Gates: 74HC595 = DOUT SR 4 (`CV_GATE_SR1 4`, gate 1 = QH … gate 8 = QA), 1k serie + 1 nF naar GND
  vóór de flatkabel (flank ~1 µs i.p.v. ~15 ns → minder overspraak op de CV-aders), 0/5 V.
- Kabels: J1 ← core J19, J2 ← IO J12 (SRIO), J3 ← IO J7 (5 V), J4 → jackprint (2×20: CV k op pin 2k−1 met GND
  ernaast, gates 17–24, GND 25, uni/bi-lijnen 26–33, dan GND, +10 V, GND, +5 V, GND, +5 V, GND).

## CV-jackprint (cvjack/build_cvjack.py, ../route.sh cvjack) – layout klaar, 304 pads OK, DRC schoon
- 16× **QingPu WQP-518MA zwart (hex)** (PJ398SM-footprint), 90° gedraaid; bus precies op elke GP-kolom
  (controle in verify_cvjack.py). Volgorde CV1, Gate1, CV2 … Gate8.
- **Strook + jackprint = één module, los van het kastmateriaal:** 5 M3-afstandsbussen (binnendraad, lengte = hoogte
  jack print→paneel, ~10–10,5 mm – **CONTROLEREN** met de 518MA) van de print naar de strook: links van jack 1, in de
  3 gaten tussen de jackgroepen en rechts van jack 16; zwarte verzonken M3 van boven door de strook. De jackmoertjes
  klemmen de strook ook.
- Alleen de uiteinden van de strook (lip 7,5 / 8 mm over de kast, 2 mm sponning) zitten aan de kast: 2× M2 verzonken per
  kant, midden in de lip (houtschroef / moer of tapgat in metaal / inzetmoer in 3D-print). Opening in de kast
  X GP1−15,5 … GP16+15 mm (net vrij van de buitenste afstandsbussen).
- Voorste rij (spelerkant, 12 mm vóór de jacks), alles door de strook:
  - per CV een **tweekleurige 3 mm LED rood/groen, 2 pootjes** (groen = positief, rood = negatief; vóór het solderen
    met een 3 V-knoopcel kijken welk pootje groen geeft → pad 1), via 4,7k aan de jack (≤ 1,3 mA, binnen de lus van het CV-board);
  - per gate een **gele 3 mm LED**: 74HC14 (Schmitt, de gateflank is ~1 µs) → pulsverlenger (diode + 220 Ω ontlaadt
    100 nF, 470k laadt op → ≥ ~35 ms zichtbaar, ook bij een trigger van 1 ms) → 74HC14 → 1k → LED;
  - tussen CV- en gate-LED het **uni/bi-schuifje Same Sky SLW-111629-7A-D** (knop 12,5 mm boven de print = gelijk met
    de bovenkant van de strook, sleuf 4,6 × 4,2 mm, beide polen parallel): **knop links = ±5 V, rechts = 0–10 V**.
  - LED's op een afstandshouder van ~7 mm zodat de kop net in het gat van 3,1 mm valt – **CONTROLEREN** met de 518MA-hoogte.
- Alle SMD aan de onderkant (3× 74HC14 in de groepsgaten, pulsverlengers, weerstanden); boven alleen jacks, LED's, schuifjes.
- 426,8 × 24 mm; loopt links door onder de kastbovenkant voor de 2×20-header (onderkant, naar CV-board J4).
- Kast: vlakke bovenkant achter het paneel 40 mm (was 30) voor de diepere strook.
- Strook: zwart FR4 376,1 × 25 × 2,0 mm (`panel/build_rear_strip.py` → `panel/strip.kicad_pcb`, `fab/strip.zip`),
  verzonken M3/M2,5. `panel/verify_rear_strip.py` legt elke jack, LED, schuifje en afstandsbus van de jackprint over de strook.
- Gate-ingangen van de 74HC14 via 10k: een CV of ±12 V in een gate-jack gesteken beschadigt niets.

## Achterplaat (`panel/rear.kicad_pcb`, `fab/rear.zip`)
- Zwart FR4 465,4 × 48 × 2,0 mm, aan de binnenkant van de achterwand, rand van 10 mm rond het venster in het hout
  (venster = connectorrij + 5 mm aan de uiteinden, Z 41,6–69,6: ruimte voor de DIN-stekkerhulzen); 14 M3-gaten in de rand,
  van binnen vastgeschroefd (bolkop; houtschroef/inzetmoer/moer, los van het kastmateriaal). Witte opdruk boven elk gat.
- `verify_rear_strip.py`: elk onderdeel van het IO-board aan de achterrand valt in een gat van de plaat.

## Hardwareconfiguratie (`make_hwcfg.py` → `MBSEQ_HW.V4`)
- `BUTTON_FOOTSWITCH 16 0`, `LED_MIDI_IN_COMBINED 3 x`, `LED_MIDI_OUT_COMBINED 3 x`, `CV_GATE_SR1 4`.
- AOUT-type in het CV-menu (opgeslagen in `MBSEQ_GC.V4`).
- Eerst in de emulator nalopen (geen flash zonder overleg).

## Volgorde
1. Open punten hierboven nalopen (CONTROLEREN), onderdelen kiezen met Digi-Key-nummers.
2. `io/build_io.py` (zelfde aanpak als de core: KiCad-script, autorouter, DRC, nettencontrole, Gerbers).
3. CV-board en jackprint.
4. Echte printen in het kastmodel, doorsnedes, 1:1-print van de achterwand.
5. Stappen in de soldeergids.

## Stand layout IO-board (build_io.py, ../route.sh io)
- Print 462,7 × 62 mm (vanaf kast-X 10), 2 lagen, connectorposities uit `case/rear_layout.json` (zelfde bron als het kastmodel).
- Achterrand: alle connectoren steken 0,5 mm over de rand tot tegen de achterplaat. DIN-5/DIN-8 als eigen footprints
  uit het Same Sky-datasheet (SDS-50J / SDF-80J). Daarachter per poort de onderdelen; vooraan liggende 2×5-headers
  (kabel naar de core loopt over de voorrand omlaag) en de voedingsaansluitingen.
- Voeding: 12 V-paneeljack → wipschakelaar → J4 → AO4407A → **VIN** (2 mm sporen) → 3× AP64501 (zie Voeding): U11/U12
  rechts vooraan, U13 links bij de USB-poorten. Voorrand: alle 2×5-headers liggen tussen de achterconnectoren van de
  column-prints (de stekkers steken ~9 mm voor de rand uit).
- J11E-pin 2 en J4A-pin 10 (+5 V van de core) zijn bewust niet aangesloten: dit board heeft zijn eigen +5 V.
- IIC-MIDI: PIC's rechtop achter hun DIN, adres via twee soldeerjumpers per PIC (dicht = 0): IIC1 beide dicht, IIC2 ID0
  open, IIC3 ID1 open, IIC4 beide open. Bevestigd in de firmware (iic.asm: RB6 hoog = +0x02, RB7 hoog = +0x04, basis
  0x10) en MIOS32 (adres 0x10 + 2 x poort): IIC1..4 = 0x10/0x12/0x14/0x16. MCLR en LVP staan uit in de config,
  dus pin 4 (RA5) en pin 9 (RB3) mogen open blijven.
- BLM: de vrije pinnen (1, 3, 6, 7, 8) van beide DIN-8's, +5V_BLM, GND en de IN4-opto-ingang komen op J17 (2×8) – met
  draadbruggen instellen zodra de midiphy-pinout bekend is.
- Reset: J10 → draadje naar NRST (SK1 pin 6 aan de onderkant van de core). USB: J8 → kort kabeltje met micro-B-stekker.
- Footswitch: tip op DIN SR 16 D0 (U9 pin 11), 7 reserve-ingangen op J13; 595 QA–QH vrij op J18.
