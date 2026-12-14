# Metalen kast (variant van het kastmodel)

Model: `seq_metal.sc`, gegenereerd met `python3 gen_solidcraft.py OUTDIR metal` (het houten model en alle
layout-bestanden van de boards blijven ongewijzigd). Renders: `render_metal_*.png`, animatie: `montage_metaal.mp4`.

## Onderdelen
- **Kap** – één gezette plaat aluminium 5754, 1,5 mm: voorrand → frontpaneel (22°) → CV-vlak (jacks, LED's,
  schuifjes) → achterwand (connectors). Zijlippen onder het paneel + lipjes aan voorrand en achterwand.
- **Bak** – één gezette plaat aluminium 5754, 2 mm: bodem + beide zijkanten (bovenrand gelijk met de kap) +
  randje achter van 8 mm (steun achterwand en aanslag bij het schuiven; uitsparing boven de core).
- **Switchplate** – los, aluminium 1,5 mm, **niet coaten** (MX-klikmaat), 2 mm smaller per kant dan het paneel.
- 4 rubberen voetjes (geschroefd).

## Afwerking
- Kap en bak: poedercoat zwart (RAL 9005 mat). Volgorde bij de dienst: snijden → inpersen → zetten → coaten.
- Opdruk (frontpaneel, CV-vlak, achterwand): **UV-print** op de gecoate kap.
- Gaten +0,2–0,3 mm voor de lak; connectorgaten in de achterwand nog eens 0,5 mm ruimer rondom.
- Contactvlakjes voor massa afplakken; één massapunt: M4-draadeind in de bodem onder de DC-jack.

## Inpersen (door de dienst, vóór het coaten)
| Waar | Wat |
|---|---|
| Frontpaneel | 30 blinde busjes M2,5 × 5, bv. PEM BSO-M2.5-5 (Ø4,2, gesloten kop, draad ≥ 4 mm diep) (22 stapelpunten + 8 randen) |
| CV-vlak | afstandsbussen voor de jackprint |
| Zijlippen/lipjes kap | 10 inpersmoeren M3 |
| Bodem | afstandsbussen core (4), CV-board (1), IO-posten (9); 4 moeren voetjes; M4-draadeind massa |

## Bevestiging
- Key-PCB's + switchplate → frontpaneel: M2,5 × 12 door LED-board (of ring 1,6), key-PCB, stackframe 3,5 mm en plate (22×;
  8,2 mm onder de kop, 3,8 mm in het busje: draaddiepte busje ≥ 4 mm), M2,5 × 5 in de randen (8×).
  Tussen plate en frontpaneel ligt het zwarte lichtframe (4,9 mm, `print/front_frame_*`), gaten 4,6 mm om de busjes.
  Stapelgaten 2,7 mm in key-PCB's, LED-boards en plate (ontwerp sinds 12-12-2026; eerste batch met de hand opgeboord), geen koper binnen 2,5 mm.
- Kap → bak: 5 per kant, zwarte bolkop M3 × 6 (ISO 7380-1) + ring DIN 125-A, door sleufgaten 3,4 × 5 in de zijkanten
  (ring 0,5 + bak 2,0 + speling 0,75 = 3,25 mm, 2,75 mm draad in de inpersmoer, ~1 mm steekt binnen uit; × 5 is niet leverbaar).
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
