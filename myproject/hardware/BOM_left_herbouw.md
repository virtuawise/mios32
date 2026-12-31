# Left PCB opnieuw bouwen - bestellijst RS (2026-12-29)

Zonder MX-switches (SW1-SW5) en zonder encoder (EN1): die gaan over van het oude bord.
Niet plaatsen: SK6812MINI-E D1-D5 en CL1-CL5 (zitten op het LED-bordje).
Aantallen uit `left/left.kicad_pcb` (eerste batch). Volgorde = soldeervolgorde (`docs/soldeer_guide.html`).
RS-nummers gevonden via zoekmachine (de RS-site zelf blokkeert automatische opvraging): **voorraad en verpakking bij het bestellen
nakijken op nl.rs-online.com**. "?" = geen kleine verpakking gevonden, zoek in RS op de omschrijving.

## SMD
| Nodig | Onderdeel | Refs | Fabrikant-nr. | RS | Opmerking |
|---|---|---|---|---|---|
| 25 | 10 kΩ 1 % 0603 | R1-R24, R39 | Panasonic ERJ-3EKF1002V | 105-1156 | kijk naar strip/zakje i.p.v. rol |
| 14 | 680 Ω 1 % 0603 | R25-R38 | Yageo RC0603FR-07680RL | **199-5618** (strip van 100) | |
| (0-5) | 1 kΩ 1 % 0603 (optie: amber/rood dimmen) | i.p.v. 680 Ω | Yageo RC0603FR-071KL | ? | zelfde serie als 680 Ω |
| 1 | 33 Ω 1 % 0603 | R40 | Yageo RC0603FR-0733RL | ? | |
| 7 | 100 nF 50 V X7R 0603 | C1-C7 | Yageo CC0603KRX7R9BB104 | 669-8767 (rol 4000, ~£24) | of een zakje 100 nF 0603 X7R |
| 2 | 1 µF 16 V X5R 0603 | C8, C9 | Yageo CC0603KRX5R7BB105 / AVX 0603YD105KAT2A | **200-6543** (strip 100) / **135-8333** (zakje 100) | |
| 1 | 10 µF 25 V X5R 0805 | C10 | (Murata GRM21BR61E106KA73L: niet meer bij RS) | ? | elke 10 µF ≥ 16 V X5R/X7R 0805 |
| 1 | Elco 220 µF 10 V SMD 6,3 × 7,7 (onderkant) | C11 | Panasonic EEE-FK1A221XP | 166-8104 (rol 900) | of een andere 220 µF ≥ 10 V, 6,3 mm Ø, ≤ 7,7 hoog |
| 3 | 74HC165 SOIC-16 | U1-U3 | onsemi MC74HC165ADG | **806-1432** | Nexperia 170-7987 alleen per rol |
| 2 | 74HC595 SOIC-16 | U4, U5 | TI SN74HC595DR | **527-520** (zakje 25) | |
| 1 | 74AHCT1G125 SOT-23-5 | U6 | TI SN74AHCT1G125DBVR | **796-8180** (zakje 25) | |
| 1 | MCP100T-300 SOT-23 | U7 | Microchip MCP100T-300I/TT | **738-6382** (zakje 10) | was soms niet op voorraad |
| 1 | AP2112K-3.3 SOT-23-5 | U8 | Diodes AP2112K-3.3TRG1 | **828-3509** (zakje 50) | |

## Kleine toetsen
| Nodig | Onderdeel | Refs | RS / leverancier |
|---|---|---|---|
| 13 | APEM/MEC Multimec 3FTH9 (zonder LED) | S1-S13 | RS **893-6976** (zakje 5) of 893-6985 (buis 50) - bestel wat je mist + 2 |
| 13 | Kapje 1T16 mat wit | S1-S13 | hergebruiken; anders RS **495-2501** (zakje 10) |
| 8 (+2) | LED 2×3×4 mm warm wit 3000 K, helder | S1-S8 | **niet bij RS**: OptoSupply OSM5DK7BA1B (TME, RCL.lt) |
| 4 (+2) | LED 2×3×4 mm amber 590 nm, helder | S9 Solo, S10 Metr., S11 Loop, S13 Live | **niet bij RS**: OptoSupply OSY5PA7BA1B (oranjer: OSO5PA7BA1B 605 nm) |
| 1 (+2) | LED 2×3×4 mm rood 625 nm, helder | S12 Rec. | **niet bij RS**: OptoSupply OSR5PA7BA1B |

LED's eerst in de switch, dan solderen (achteraf gaat niet meer). Lange poot (anode) in het ronde gat, korte in het vierkante.
Met 680 Ω op 5 V: warm wit ~2,8 mA, amber/rood ~4,3 mA en per mA veel feller. Eerst één van elk proberen onder het kapje;
te fel -> 1 kΩ voor die toetsen.

## Connectoren / THT (nieuw, of van het oude bord halen)
| Nodig | Onderdeel | Refs | RS |
|---|---|---|---|
| 4 | IDC 2×5 met kraag, Würth 61201021621 (onderkant) | J1, J2, J4, J5 | **771-8354** (zakje 5) |
| 1 | IDC 2×8 met kraag, Würth 61201621621 (onderkant) | J3 | **771-8357** (zakje 5) |
| 1 | Pinheader 1×3 2,54 mm (onderkant) | J6 LED_OUT | of afbreken van een strip |
| 1 | Header 2-pin 3,96 mm Molex KK 396 09-65-2028 (onderkant) | J7 | **670-5237** |
| 1 | LED 3 mm rood (beat) | D6 | hergebruiken |
| ~15 mm | Draadje 30 AWG (R40 → J6 pin 2, bovenkant) | – | – |
