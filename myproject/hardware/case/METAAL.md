# Metalen kast (variant van het kastmodel)

Model: `seq_metal.sc`, gegenereerd met `python3 gen_solidcraft.py OUTDIR metal` (het houten model en alle
layout-bestanden van de boards blijven ongewijzigd). Renders: `render_metal_*.png`, animatie: `montage_metaal.mp4`.

## Onderdelen
- **Kap** – één gezette plaat aluminium 5754, 1,5 mm: voorrand → frontpaneel (22°) → CV-vlak (jacks, LED's,
  schuifjes) → achterwand (connectors). Zijlippen onder het paneel + lipjes aan voorrand en achterwand.
- **Bak** – één gezette plaat aluminium 5754, 2 mm: bodem + beide zijkanten (bovenrand gelijk met de kap) +
  randje achter van 8 mm (steun achterwand en aanslag bij het schuiven; uitsparing boven de core).
- **Switchplate** – los, aluminium 1,5 mm, **niet coaten** (MX-klikmaat), 2 mm smaller per kant dan het paneel.
  Stapelgaten in de plate direct op 2,7 mm laseren (doorvoer M2,5; bij M2-busjes 2,4 mm).
  De bestaande FR4-plate (switches al gesoldeerd) kan ook: links en rechts 2 mm afvijlen (zijlippen van de kap),
  en alleen bij M2,5 de stapel- en randgaten opboren van 2,2 naar 2,7 mm.
- 4 rubberen voetjes (geschroefd).

## Afwerking
- Kap en bak: poedercoat zwart (RAL 9005 mat). Volgorde bij de dienst: snijden → inpersen → zetten → coaten.
- Opdruk (frontpaneel, CV-vlak, achterwand): **UV-print** op de gecoate kap.
- Gaten +0,2–0,3 mm voor de lak; connectorgaten in de achterwand nog eens 0,5 mm ruimer rondom.
- Contactvlakjes voor massa afplakken; één massapunt: M4-draadeind in de bodem onder de DC-jack.

## Inpersen (door de dienst, vóór het coaten)
| Waar | Wat |
|---|---|
| Frontpaneel | 30 blinde busjes M2,5 × 5 (22 stapelpunten + 8 randen) |
| CV-vlak | afstandsbussen voor de jackprint |
| Zijlippen/lipjes kap | 10 inpersmoeren M3 |
| Bodem | afstandsbussen core (4), CV-board (1), IO-posten (9); 4 moeren voetjes; M4-draadeind massa |

## Bevestiging
- Key-PCB's + switchplate → frontpaneel, schroef van onderen in de blinde busjes:
  - waar een LED-bordje onder zit (4 per column + 2 op de linker PCB = 18×): M2,5 × 12 door LED-bordje, PCB, buisje 3,5 mm en plate;
  - de 4 overige punten op de linker PCB: M2,5 × 10;
  - de 8 randpunten (alleen plate): M2,5 × 5.
  Lengtes nog controleren tegen de draaddiepte van de busjes (schroef mag niet op de dichte bodem lopen).
- Stapelgaten opboren van 2,2 naar 2,7 mm: column H5–H8, linker PCB H1–H6, LED-bordjes column H1–H4 en links H1–H2
  (nergens koper of pads binnen 3,6 mm). Niet de OLED-gaten H1–H4 van de column (die zijn al 2,7).
- Kap → bak: 5 per kant, zwarte bolkop M3 × 5 (ISO 7380) + ring, door sleufgaten 3,4 × 5 in de zijkanten.
  Speling lipjes ↔ zijkant 0,75 mm per kant (zettolerantie + lak).
- IO-posten: M3-zeskantbussen op de bodembussen tot 44 mm; 3 gaan door de gaten van het CV-board.

## Ventilatie
Alleen in de achterwand, bij de warme plekken: 5 sleufjes 3 × 12 mm onder + 5 boven achter U11/U12 (rechts) en
achter U13 / de ±12 V-converter (links).

## Montage
1. Bak: voetjes, core, CV-board, IO-posten, IO-board, kabels binnen de bak.
2. Kap ondersteboven: plate + key-PCB's (30 schroefjes), jackprint, DC-jack + schakelaar.
3. Kap rechtop achter de bak, 5 kabels kap ↔ bak insteken (lintkabels ~35–40 cm), dichtklappen.
4. Kap ~3 mm achter zijn plek laten zakken, naar voren schuiven tot het randje, 10 zijschroeven, footswitch-moer.

Openmaken: omgekeerd. Gecontroleerd in het model: geen botsingen in eindpositie en tijdens laten zakken/schuiven.

## Leveranciers (offerte vragen, inpersen expliciet navragen)
Sterk Staaltje (particulier, inpersmoeren + poedercoat), MetalXpress (online prijs), Dumaco, Snelcoating;
buitenland: JLCCNC (sheet metal).
