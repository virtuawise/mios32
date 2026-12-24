# Geprinte hybride kast (variant "print", 45°)

Model: `kast_print.sc`, gegenereerd met `python3 gen_solidcraft.py OUTDIR print` (bouwscript `kast_print_build.json`).
Printbestanden: `kast_print/`, Bambu-projecten: `kast_print/bambu/` (`run_bambu.sh`). Renders:
`render_kast_print_iso.png`, `render_kast_print_onder.png`.

Zelfde opbouw als de houten kast (wangen, voorrail, achterblok met achterplaat in een venster, CV-strook bovenop), maar:
- **45°** in plaats van 22° (de manier van werken van de gebruiker, zoals de synthstand);
- **ruimer voor kabels**: 40 mm vrij onder de voorrand van de key-PCB's (was 27), vlak achter het paneel 50 mm (was 40):
  26,8 mm vrij tussen de connectoren onder de key-PCB's en de core (bij de eerste 45°-poging 7,6);
- kast **509,7 x 171,4 mm, voor 24,5 mm, achter 138,9 mm** hoog.
De houten en metalen variant en `rear_layout.json` / `cv_layout.json` blijven ongewijzigd (de print-variant schrijft ze niet).

## Onderdelen (mat zwart PLA, Bambu PLA Matte, 0,20 mm)
| Onderdeel | Ligging | Tijd | PLA |
|---|---|---|---|
| Romp voor links / rechts (de "bak": bodem tot y 128, voorrail met goot, eindwanden tot z 120, naadlippen) | bodem op het bed, 120 mm hoog, support alleen in de deuvelgaten (3,8 mm), brim 5 mm | 4 u 27 / 4 u 28 | 198 / 198 g |
| Romp achter links / rechts (de "achterkant": achterwand + bodemstrook, bovenblad met CV-opening, achterrand, steunrand, haaksleuf, hoek van de eindwand) | **achterwand op het bed**, 62 mm hoog, support alleen onder de brug boven de CV-opening (max. 46 mm), brim 5 mm | 4 u 17 / 4 u 30 | 179 / 174 g |
| Voorkap links / rechts (voorkant + bovenkant + lip, 239 mm) | voorkant onder (textuur) | 1 u elk | 44 g elk |
| Wang links / rechts (15 mm, glad, 4 mm boven het paneel) | buitenkant boven | 2 u 34 elk | 100 g elk |
| Vlinderzwaluw 30 x 16 x 3 (2 middennaad + 4 voor/achter + 2 reserve) | plat | 8 min | 5 g |
| Inserttest (eerst!) | plat | 21 min | 11 g |
| Achterplaat links / rechts (241,9 / 234,5 x 48 x 2) | buitenkant onder (textuur) | 37 / 36 min | 26 / 25 g |
| CV-plaat links / rechts (2x 191,1 x 35, nokjes 4 mm) | bovenkant onder (textuur), nokjes omhoog | 27 min elk | 16 g elk |
| OLED-steunraampje 4x (89 x 29,6 x 1,4, venster 80,6 x 24,6; `print/oled_steun.sc`) | plat | 9 min samen | 5 g |

## Bevestiging: alles schroeft in een draadinsert (heat-set messing), niets aan de zichtbare buitenkant
| Wat | Schroef | Waarin | Aantal |
|---|---|---|---|
| Voor- en achterdeel aan elkaar (naad: eindwand verticaal op y 128 + horizontaal op z 120 onder het bovenblad, bodem op y 128) | de **wang** (2 van de 5 M4-schroeven in het achterdeel, 3 in het voordeel) + M2 x 16 van voren door de lage voorste naadlip | M2×4×3,2-insert (gat Ø3,0 x 5,5) in de achterste naadlip (lippen 5 mm hoog: ze zitten onder de core en het CV-board) + 2 vlinderzwaluwen onder de bodem | 2 per helft (x 55 / 180 en 330 / 430) |
| Romphelften aan elkaar (naad X 239,4) | M3 x 16 bolkop of inbus van binnen, vanaf de linkerhelft (verzinking Ø6,5 x 4) | M3×6×5-insert (gat Ø4,6 x 7,5) in de rechterhelft (lip achter de voorrail, op de bodem voor de core, onder het achterblok) + 2 vlinderzwaluwen in de bodem voor de uitlijning; lijm optioneel | 3 |
| Wangen aan de romp | M4 x 10 bolkop van binnen door de eindwand (3 mm) | M4×8×6-insert (gat Ø5,6 x 8,5) in de wang (hout: M4-houtinsert) | 5 per wang |
| Core (Discovery) | M3 x 8 door de print | M3×6×5-insert (gat Ø4,6 x 6,5) in een bodemnok van 5 mm (de nok is de afstandsbus) | 4 |
| CV-board | M3 x 8 (en de IO-posten die erop staan) | M3×6×5-insert in een bodemnok van 5 mm | 4 |
| IO-board | M3 bus F-F 35 mm op een bodemnok van 3 mm (3 posten staan op het CV-board) | M3×6×5-insert in de nok | 6 + 3 |
| Bovendeel (paneel + lichtframe + switchplaat + key-PCB's) | **ligt in een goot**: achter onder de achterrand (lip 6 mm over de paneelrand, steunrand eronder: sleuf 1,7 mm) + haak van de switchplaat; voor op de gootbodem + steunrand 6 mm onder de switchplaat; de **voorkap** (lip 8 mm over het paneel) houdt hem vast | voorkap: M3 x 16 bolkop van onder (verzinking Ø6,0 x 4), verticaal door bodem + voorrail in een M3×6×5-insert (gat Ø4,6) in de kap | 8 (4 per helft, 2 vlak naast de middennaad) |
| Achterplaat (MIDI/IO) | M3 van binnen | M3×4×5-insert (gat Ø4,6 x 4,5) in de binnenkant van de achterwand | 13 (rechts geen middenschroef: rand 6 mm) |
| CV-plaat | M2 x 5 + **M3-ring** (Ø7, overspant het gat Ø6,2) van onder (bereikbaar met het bovendeel eruit) | M2×4×3,2-insert (gat Ø3,0 x 4,6) in 2 nokjes per eind van de plaat (door gaten in de sponningbodem); aluminium later: M2-inpersbout + moer + M3-ring | 4 |
| Jackprint | geen schroeven: hangt aan de 16 jackmoertjes (zoals een Eurorack-module) | - | - |

- **Inserts:** de set van de gebruiker (Bolatus 360, draad x lengte x buitendiameter). Gat = buitendiameter - 0,4 mm
  (M2: - 0,2): getest 2026-12-23, steeds het grootste gat van de test paste het best. Nodig: M3×6×5 17x, M3×4×5 16x, M4×8×6 10x (precies de hele set; M4×6×6 als reserve), M2×4×3,2 8x (4 CV-plaat + 4 voor/achter-naad).
  **Eerst de inserttest printen** (`kast_print/insert_test.stl`, plaat 4 van `kast_rest.3mf`, 21 min): per maat drie
  gaten, links → rechts klein → groot (schuine hoek = links): M2 2,6/2,8/3,0, M3 4,2/4,4/4,6, M4 5,2/5,4/5,6. Uitkomst:
  M2 3,0, M3 4,6, M4 5,6 (in `INS_M2/INS_M3/INS_M4`, `gen_solidcraft.py`).
- **Geprinte achterplaat en CV-plaat in 2 delen** (langer dan het bed; aluminium later in 1 stuk): de helften overlappen
  met een halfhoutse las (de rechterhelft ligt met de buitenste helft van de dikte over de linker): buiten 1 rechte
  haarlijn, beide helften vlak. Geen schroef tussen de helften: elke helft zit zelf vast (achterplaat: eigen schroeven in de
  achterwand-inserts, dichtstbij op 47 mm van de naad; CV-plaat: M2 aan het eind + de 16 jackmoertjes op de ene jackprint
  die onder beide helften doorloopt). Achterplaat: naad X 241,4-244,4 tussen IN2 en OUT1 (las 3 mm, 1,5 mm tot de
  DIN-gaten); CV-plaat: naad midden tussen jackgroep 2 en 3 (las 6 mm).
- **Paneel boven de OLED's:** lichtframe en switchplaat zijn over de hele OLED-zone weggesneden (x 103 tot de rand,
  boven de eerste toetsrij), dus het paneel lag daar op niets (OLED-glas 1,5 mm eronder). Per OLED een steunraampje van
  1,4 mm op de bezel (z 8,5 -> 9,9): het paneel rust rondom elk venster; inkepinkje = bovenkant (brede rand 3,2 mm).
- **Eindwanden dicht tot de achterwand en het achterblok** (2026-12-23): geen open verticale gleuf achter in de hoek en geen horizontale spleet (1,6 mm) tussen eindwand en achterblok meer (overblijfsels van de hout/metaalversie); alleen de haaksleuf van de switchplaat blijft open. Geen draaglatten (cleats) meer langs de schuine kant: de eindwanden (3 mm) volgen de onderkant van de switchplaat en dragen hem zelf. De achterplaat stopt rechts 0,3 mm voor de eindwand (rand rechts 6 mm i.p.v. 8,5).
- **Controle schroeven (2026-12-23):** verzinking voorkapschroeven Ø6,0 en 0,6 mm naar achteren (de voorwand was 0,05 mm) en het boorgat loopt nu helemaal door het schuine railvlak (stopte te vroeg: 1,3 mm plastic boven de schroef);
  bovenste naadlip: schroefas tegen de achterwand (verzinking brak 0,5 mm uit, insertwand was 0,45 mm); naadschroeven: verzinking
  4 mm en insertgat 7,5 mm (de M3 x 16 liep 0,6 mm vast); CV-plaat: nokjes 0,3 mm korter dan de wand + M3-ring, anders klemt de
  schroef de plaat nergens tegen.
- **Romp in 4 delen (2026-12-24, idee van Niels):** in een stuk lukt geen printrichting (bodem onder: bovenblad op hoge bomen,
  kromgetrokken; achterwand onder: de goot op hoge bomen). Elke helft is gesplitst langs de lijn tussen "bak" en "achterkant":
  verticaal in de eindwand en over de bodem op y 128, horizontaal op z 120 onder het bovenblad. De naad zit achter de wangen en
  onder/in de kast; buiten en bovenop geen naad. Voordeel plat op de bodem (rail onder de goot massief, geen overhang), achterdeel
  staand op de achterwand. Bodembussen hebben een steuntje van 60 graden, de 2 achterste wangschroeven staan op y 137 (in het
  achterdeel). Gemeten in de G-code: support max. 3,8 mm (voor) en 46 mm (achter, brug CV-opening), was 149 mm.
- **Printrichting romp (2026-12-24):** de eerste print (bodem op het bed, tree-support binnenin) mislukte: het achterblok lag
  als plaat van 6 mm op 130 mm hoogte op hoge supportbomen; het supportvlak krulde bij het losse naadeinde op, de bomen braken af
  en de rest werd slierten. Nu staat de romp op zijn achterwand: bodem, achterblok en ribben staan rechtop. Een schuine steun
  (45 graden) achter de voorrail en achter de 2 naadlippen op de bodem vervangt de platte plafonds; overhang 8300 -> 2000 mm2.
- **Dwarsribben onder de CV-plaat (2026-12-23):** 7 ribben (5 x 4 mm, op de hoogte van de sponningbodem) over de CV-opening, in de
  vrije stroken tussen de jackgroepen (x 150,7 / 196,2 / 242,3 / 287,2 / 332,7 / 378,2 / 423,7; >= 1,5 mm van jacks, LED's en
  schakelaars). Ze verbinden de smalle balk voor de opening (draagt de steunrand en achterrand van het paneel en eindigde los bij
  de middennaad, rechts 228 mm vrij) om de 40-50 mm met de achterwand, en dragen de CV-plaat, ook onder de overlap.
- **Volgorde CV-module (met de ribben):** bovendeel eruit. (1) Beide CV-helften in de sponning leggen en de 4 x M2 x 5 + M3-ring
  van onder vastdraaien, zolang het jackboard er nog niet in zit: de linker schroeven zitten boven het board. (2) Jackboard
  van voren onder het achterblok schuiven, met de jacktoppen onder de ribben door (ruimte 6,5 mm tussen board en ribben), dan recht
  omhoog: jacks, LED's en schakelaars komen tussen de ribben door in de gaten van de plaat. (3) Jackmoeren erop. Uit elkaar: omgekeerd.
- **Speling bovendeel (2026-12-23):** zijkant 0,3 mm per kant (was 0,5; samen 0,6), voor 0,3 (gootwand) en achter 0,25 (was 0,5;
  samen 0,55), op en neer 0,2 onder de lippen bij een paneel van 1,5 mm (print of alu). Letters (0,4 hoog) liggen 13 mm van de
  onderrand en 8,5 mm van de bovenrand: vrij van de lippen (8 en 6 mm). Achterplaat stopt aan beide kanten 0,3 mm voor de eindwand.
- **Speling voorkap:** de voorrail en de bodem liggen 0,2 mm terug van de binnenkant van de voorkap (voorkant en schuine onderkant), zodat de geprinte kap niet klemt. De gootbodem (waar het paneel op staat) is niet verschoven.
- **Openen:** kast op zijn kop, 8 schroeven van de voorkap los, voorkap eraf, bovendeel naar voren uit de achterrand/haak
  trekken en optillen; lintkabels blijven vast. Romp en wangen blijven dicht.
