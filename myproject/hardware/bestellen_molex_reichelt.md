# Bestellijst Molex KK 254 + headers - Reichelt (gecontroleerd 2026-12-31)

Vervangt de Dupont-headers/-kabels (krimpen lukte niet). Eén systeem: KK 254 (2,54 mm), huisje 2695-serie, contact 4809.
Alle printgaten zijn 1,0 mm: KK-pinnen (0,64 vierkant) passen. Een KK-huisje past ook op gewone 2,54-pinnen (Discovery, Teensy).

| Reichelt | Molex | Wat | Waarvoor | Aantal | Prijs |
|---|---|---|---|---|---|
| 185665 | 22-05-7038 | header KK 3-polig HAAKS, friction lock | kolom J5 (4), LED-bordje kolom J2+J3 (8), LED-bordje links J1/J2 (2) | 20 | 0,25 |
| 237628 | 22-23-2031 | header KK 3-polig RECHT, friction lock | LED-bordje kolom J1 (4): haaks past daar niet | 6 | 0,27 |
| 237627 | 22-23-2021 | header KK 2-polig recht, friction lock | IO J5 (core 5 V), IO J7 + CV J3 (CV 5 V), IO J10 (reset) | 10 | 0,23 |
| 237630 | 22-23-2051 | header KK 5-polig recht, friction lock | IO J8 (USB naar Discovery), IO J19 (USB host Teensy) | 5 | 0,22 |
| 261014 | 22-01-3037 | huisje 3-polig | LED-kabels | 40 | 0,18 |
| 261034 | 22-01-3027 | huisje 2-polig - **pas leverbaar 18-01-2027** | 5 V-kabels, reset | 15 | 0,11 |
| 261035 | 22-01-3057 | huisje 5-polig | USB-kabels | 8 | 0,25 |
| 185677 | 08-50-0032 | krimpcontact KK 2,54, vertind, 22-30 AWG | alle huisjes (NIET de 3,96 mm-contacten) | 250 | 0,04 |
| 404316 | - | ECON SL40G1: gewone stiftlijst 1x40 recht | algemeen | 5 | 0,76 |
| 19507 | - | SL 1X40W 2,54: gewone stiftlijst 1x40 haaks | algemeen | 3 | 0,31 |

Totaal KK + headers ca. EUR 35 + verzending. Niet bij Reichelt op voorraad: busstrip 1x20 (BL 1X20G 2,54, pas 02-03-2027).
Blijft zoals het is: de IDC-flatkabels (2x5, 2x20), de JST VH-voeding (IO J4/J6), J13/J18 (uitbreiding, ongebruikt), J17 (BLM-jumpers).

## Kwaliteits-"Dupont" met vergrendeling: Molex SL (2,54 mm, past op gewone vierkante pinnen)
AL IN HUIS (RS): 679-4751 = contact 16-02-0103 (verguld, 22-24 AWG) en 678-3152 = huisje 50-57-9403 (3-polig). Dus van
hieronder alleen bestellen wat ontbreekt (2/4/5-polige huisjes, headers met klik); contact 186238 (16-02-0102) is de vertinde variant.
Huisje 50-57-940x heeft een echte klik (positive latch) op de SL-header 70553 (haaks, met kraag); op een gewone stiftlijst
past het ook, maar dan zonder klik. Contact 16-02-0102 is voor draad 22-24 AWG (dunner: 16-02-0097, niet bij Reichelt).

| Reichelt | Molex | Wat | Aantal | Prijs |
|---|---|---|---|---|
| 185728 | 50-57-9402 | SL-huisje 2-polig met klik | 10 | 0,38 |
| 293340 | 50-57-9403 | SL-huisje 3-polig met klik | 10 | 0,36 |
| 185729 | 50-57-9404 | SL-huisje 4-polig met klik | 10 | 0,28 |
| 445553 | 50-57-9405 | SL-huisje 5-polig met klik | 10 | 0,45 |
| 445563 | 70553-0002 | SL-header 3-polig haaks, met kraag + klik | 5 | 1,37 |
| 445564 | 70553-0004 | SL-header 5-polig haaks, met kraag + klik | 5 | 1,83 |
| 186238 | 16-02-0102 | SL-krimpcontact 22-24 AWG | 100 | 0,31 |

Ca. EUR 52. SL-header 2- en 4-polig (70553-0001 / -0003) heeft Reichelt niet: bij RS/Distrelec, of een gewone stiftlijst.

## Haaks: richting van de opening (gecontroleerd 2026-12-31 in de KiCad-bestanden, eerste batch)
Aanname: haakse header + huisje ~19 mm vanaf de pinrij, plus ~5 mm voor de draadbocht (24 mm vrij nodig).
- Kolomprint J5: opening naar de OLED-rij (J7) - 24+ mm vrij. Andere kant: encoderpinnen op 6 mm.
- LED-bordje kolom J2: opening naar het midden van het bordje - 24+ mm vrij (naar de rand botst hij met J1 van de buurkolom).
- LED-bordje kolom J3: opening van J1 af (naar het midden) - 24+ mm vrij.
- LED-bordje kolom J1: HAAKS PAST NIET (naar de rand C13 op 3,3 mm, naar binnen J3 op 16,9 mm) -> rechte KK-header.
- LED-bordje links J1/J2: opening naar boven (van de LED's af), steekt ~17 mm over de rand van het bordje uit over de linker
  print; daar alleen soldeerpunten (S9/S10) en schroef H4, die blijven onder de 2,1 mm waarop het huisje zweeft.
  Andere kant: D4/D5 op 14 mm.
