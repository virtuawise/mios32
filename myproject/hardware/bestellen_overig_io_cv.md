# IO-board + CV-board + jackprint – buiten Digi-Key

| Aantal | Onderdeel | Waar | Waarvoor |
|---|---|---|---|
| 20 | QingPu **WQP-518MA zwart, hex-moer** (Thonkiconn, vierkante bevestigingsplaat) | Thonk (thonk.co.uk) of Banzai Music (DE) | jackprint J1–J16 (+4 reserve) |
| 10 | **tweekleurige LED 3 mm rood/groen, 2 pootjes, diffuus** (bi-polar, het Eurorack-type) | Thonk (samen met de jacks) of Tayda | jackprint D1–D8, CV-indicatie (+2) |
| 16 + 4 | LED-afstandshouder 3 mm, ~7 mm hoog (kop net in het gat van de strook) – **CONTROLEREN** met de 518MA-hoogte | Thonk / Tayda / Bivar | alle 16 jack-LED's |
| ~2 m | flatkabel 10-aderig, 1,27 mm | Digi-Key / TME | 6 SRIO/SPI/MIDI-kabels |
| ~0,5 m | flatkabel 40-aderig, 1,27 mm | Digi-Key / TME | CV-board → jackprint |
| 1 | aan/uit-wipschakelaar (KCD1-klasse, 13 × 19,2 mm uitsparing) | – | achterwand |

## Schroeven en moeren (RVS A2 of staal zwart verzinkt; cilinderkop = inbus DIN 912 / ISO 4762)
**Nu – testopbouw zonder front (moertje bovenop de plate i.p.v. busje in het front):**
| Aantal | Wat | Waarvoor |
|---|---|---|
| 50 | **M2,5 × 12 cilinderkop inbus** DIN 912 / ISO 4762 (kop Ø 4,5 × 2,5, inbus 2 mm) | 22 stackpunten (LED-board/ring + PCB + buisje 3,5 + plate = 8,2 mm + moer 2,0) + 16 OLED (module 1,6 + afstandhouder 4,5 + PCB 1,6 + moer 2,0) + reserve |
| 50 | **zeskantmoer M2,5** DIN 934 / ISO 4032 (SW 5, 2 mm hoog) | idem; past op de plate overal (≥ 4,9 mm tot een uitsparing, paren 7,4 mm uit elkaar) |
| – | (print) 25 buisjes 3,5 mm `print/stack_tubes_25x_3.5mm_M2.5.stl` + 4 ringen 1,6 mm (`spacers_25x_3.5mm.stl`) + 16 OLED-afstandhouders 4,5 mm | PETG |

**Later – metalen kast (`case/METAAL.md`, busjes en moeren perst de leverancier in):**
| Aantal | Wat | Waarvoor |
|---|---|---|
| 25 | **M2,5 × 10 cilinderkop inbus** DIN 912 / ISO 4762 | 22 stackpunten → blind busje M2,5 × 5 in het front (moertjes eraf) |
| 10 | **M2,5 × 5 cilinderkop inbus** DIN 912 / ISO 4762 | 8 randgaten plate → busje |
| 12 + 12 | **M3 × 6 bolkop inbus zwart** ISO 7380-1 (inbus 2 mm) + **sluitring M3** DIN 125-A / ISO 7089 (Ø 7 × 0,5) | kap → bak, 5 per kant (+2) |
| 25 | **M3 × 6 cilinderkop inbus** DIN 912 / ISO 4762 (inbus 2,5 mm) | core (4), CV-board (1), IO-board op de palen (9), jackprint op het CV-vlak (5), + reserve |
| 9 + 1 | **M3-zeskantafstandsbus binnen/buitendraad** (SW 5,5, messing vernikkeld; geen DIN-norm), lengte zo dat het IO-board op 44 mm komt (bodembus + bus) – **maat volgt** uit de bodembussen van de leverancier | IO-posten |
| 4 | schroef passend bij de voetjes (meestal M3 × 8 DIN 912 / ISO 4762 of M4 × 10) | rubberen voetjes |
| 1 + 2 | **zeskantmoer M4** DIN 934 / ISO 4032 + 2 **tandringen M4** DIN 6798-A + **ringkabelschoen M4** (DIN 46234) | massapunt (M4-draadeind in de bodem) |

| 1 | **Teensy 4.1** (zonder Ethernet-chip is genoeg; geen pinnen nodig, die zitten in de Digi-Key-lijst) | PJRC, Kiwi Electronics (NL), Antratek (NL) | USB-host voor de 4 USB-C-hostpoorten |
| 1 | **12 V-adapter ≥ 5 A (60 W)**, plug 5,5 × 2,1 mm plus in het midden, bv. **Mean Well GST60A12-P1J** (+ C14-netsnoer) | Digi-Key (zoek op GST60A12-P1J) / Reichelt / Conrad | de hele SEQ (de 3 bucks op het IO-board maken er 5 V van) |

Al besteld/in huis: PJ-005A DC-jack (5 A, ook goed voor 12 V), K150-programmer. De **Mean Well GST40A05 (5 V)** uit
digikey_bulk_core.txt is voor de nieuwe 12 V-ingang **niet meer geschikt** (de bucks starten pas boven ~9 V): hou hem voor
op de werkbank (bv. de core los testen).

Alleen voor de FR4-achterplaat/-strook (vervallen met de metalen kap, alleen als pasmodel):

| Aantal | Wat | Waar | Waarvoor |
|---|---|---|---|
| 14 + 2 | M3 × 8 bolkop/cilinderkop + passende bevestiging in de achterwand (houtschroef M3-vervanger, inzetmoer of moer – hangt van het kastmateriaal af) | – | achterplaat van binnen tegen de wand |
| 5 + 1 | M3 × 6 **verzonken, zwart** (DIN 7991) | – | CV-strook → afstandsbussen jackprint |
| 4 + 2 | M2 **verzonken, zwart** (DIN 7991) + bevestiging in de kast | – | eindlippen CV-strook |

## Printen bij JLCPCB (Gerbers in `fab/`)
| Zip | Board | Maat | Opties |
|---|---|---|---|
| `io.zip` | IO-board | 452,7 × 52 mm | 2 lagen, 1,6 mm, HASL lood-vrij, groen of zwart |
| `cv.zip` | CV-board | 107 × 60 mm | 2 lagen, 1,6 mm |
| `cvjack.zip` | jackprint | 426,8 × 24 mm | 2 lagen, 1,6 mm |
| `rear.zip` | achterplaat | 465,4 × 48 mm | **2,0 mm**, zwarte soldeermasker, witte opdruk, geen koper nodig |
| `strip.zip` | CV-strook | 376,1 × 25 mm | **2,0 mm**, zwart / wit; **verzonken gaten** (optie "countersunk holes", 90°): de 5 gaten van 3,2 mm (kop Ø 6,0) en de 4 van 2,4 mm (M2, kop Ø 3,8) |

Vóór het bestellen: `fab/print_1to1/*_A4.pdf` op 100 % printen (schaalbalk = 50 mm nameten), aan elkaar plakken en de
echte onderdelen erop leggen (DIN-bussen, USB-C, SD, voetschakelaar-jack, resetknop, box headers, jacks, schuifjes, LED's).
