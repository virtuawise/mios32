# IO-board + CV-board + jackprint – buiten Digi-Key

| Aantal | Onderdeel | Waar | Waarvoor |
|---|---|---|---|
| 20 | QingPu **WQP-518MA zwart, hex-moer** (Thonkiconn, vierkante bevestigingsplaat) | Thonk (thonk.co.uk) of Banzai Music (DE) | jackprint J1–J16 (+4 reserve) |
| 10 | **tweekleurige LED 3 mm rood/groen, 2 pootjes, diffuus** (bi-polar, het Eurorack-type) | Thonk (samen met de jacks) of Tayda | jackprint D1–D8, CV-indicatie (+2) |
| 16 + 4 | LED-afstandshouder 3 mm, ~7 mm hoog (kop net in het gat van de strook) – **CONTROLEREN** met de 518MA-hoogte | Thonk / Tayda / Bivar | alle 16 jack-LED's |
| ~2 m | flatkabel 10-aderig, 1,27 mm | Digi-Key / TME | 6 SRIO/SPI/MIDI-kabels |
| ~0,5 m | flatkabel 40-aderig, 1,27 mm | Digi-Key / TME | CV-board → jackprint |
| 1 | aan/uit-wipschakelaar (KCD1-klasse, 13 × 19,2 mm uitsparing) | – | achterwand |
| 20 + 20 | **M2,5 × 12 cilinderkop (DIN 912) + moeren M2,5 (DIN 934)** – NOG NIET BESTELD | TME / Amazon / bouwmarkt-assortiment | 4 OLED-modules op de column-PCB (4 per display) |
| – | M3 afstandsbussen: 5 mm (vloer → CV-board), lange palen (CV-board/vloer → IO-board op 44 mm), 5× binnen-binnen ~10–10,5 mm (jackprint → strook, **CONTROLEREN** met de 518MA) + 5 zwarte verzonken M3 | – | montage |

| 1 | **Teensy 4.1** (zonder Ethernet-chip is genoeg; geen pinnen nodig, die zitten in de Digi-Key-lijst) | PJRC, Kiwi Electronics (NL), Antratek (NL) | USB-host voor de 4 USB-C-hostpoorten |
| 1 | **12 V-adapter ≥ 5 A (60 W)**, plug 5,5 × 2,1 mm plus in het midden, bv. **Mean Well GST60A12-P1J** (+ C14-netsnoer) | Digi-Key (zoek op GST60A12-P1J) / Reichelt / Conrad | de hele SEQ (de 3 bucks op het IO-board maken er 5 V van) |

Al besteld/in huis: PJ-005A DC-jack (5 A, ook goed voor 12 V), K150-programmer. De **Mean Well GST40A05 (5 V)** uit
digikey_bulk_core.txt is voor de nieuwe 12 V-ingang **niet meer geschikt** (de bucks starten pas boven ~9 V): hou hem voor
op de werkbank (bv. de core los testen).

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
