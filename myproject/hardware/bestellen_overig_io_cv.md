# IO-board + CV-board + jackprint – buiten Digi-Key

| Aantal | Onderdeel | Waar | Waarvoor |
|---|---|---|---|
| 20 | QingPu **WQP-518MA zwart, hex-moer** (Thonkiconn, vierkante bevestigingsplaat) | Thonk (thonk.co.uk) of Banzai Music (DE) | jackprint J1–J16 (+4 reserve) |
| 10 | **tweekleurige LED 3 mm rood/groen, 2 pootjes, diffuus** (bi-polar, het Eurorack-type) | Thonk (samen met de jacks) of Tayda | jackprint D1–D8, CV-indicatie (+2) |
| 16 + 4 | LED-afstandshouder 3 mm, ~7 mm hoog (kop net in het gat van de strook) – **CONTROLEREN** met de 518MA-hoogte | Thonk / Tayda / Bivar | alle 16 jack-LED's |
| 1 + 1 | Kingbright **L-1553YDT** (geel, 5×5 mm) | TME of Farnell (Digi-Key heeft alleen de rode WP1553) | LED MIDI out |
| 1 + 1 | Kingbright **L-1553IDT** (rood) | TME / Farnell | LED MIDI in |
| 1 + 1 | Kingbright **L-1553EDT** (oranje) – leverbaarheid **CONTROLEREN** | TME / Farnell | LED Beat |
| 1 + 1 | Kingbright **L-1553GDT** (groen) | TME / Farnell | LED Power |
| ~2 m | flatkabel 10-aderig, 1,27 mm | Digi-Key / TME | 6 SRIO/SPI/MIDI-kabels |
| ~0,5 m | flatkabel 40-aderig, 1,27 mm | Digi-Key / TME | CV-board → jackprint |
| 1 | aan/uit-wipschakelaar (KCD1-klasse, 13 × 19,2 mm uitsparing) | – | achterwand |
| 20 + 20 | **M2,5 × 12 cilinderkop (DIN 912) + moeren M2,5 (DIN 934)** – NOG NIET BESTELD | TME / Amazon / bouwmarkt-assortiment | 4 OLED-modules op de column-PCB (4 per display) |
| – | M3 afstandsbussen: 5 mm (vloer → CV-board), lange palen (CV-board/vloer → IO-board op 44 mm), 5× binnen-binnen ~10–10,5 mm (jackprint → strook, **CONTROLEREN** met de 518MA) + 5 zwarte verzonken M3 | – | montage |

Al besteld/in huis: PJ-005A DC-jack, Mean Well-adapter (digikey_bulk_core.txt), K150-programmer.

Printen (JLCPCB): io.kicad_pcb (452,7 × 52 mm), cv.kicad_pcb (107 × 60 mm), cvjack.kicad_pcb (426,8 × 24 mm) – Gerbers nog maken.
Panelen: achterplaat en CV-strook (zwart FR4) – nog maken.
