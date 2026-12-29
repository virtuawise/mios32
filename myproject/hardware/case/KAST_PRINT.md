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
| Romp links / rechts (bodem, voorrail met goot, achterblok met achterrand, achterwand, eindwand, bodemnokken, naadlippen) | **staand op de eindwand** (240 mm hoog), geen support, brim 5 mm | 8 u 23 / 8 u 16 | 383 / 372 g |
| Voorkap links / rechts (voorkant + bovenkant + lip, 239 mm) | voorkant onder (textuur) | 1 u elk | 44 g elk |
| Wang links / rechts (15 mm, glad, 4 mm boven het paneel) | buitenkant boven | 2 u 34 elk | 100 g elk |
| Vlinderzwaluw 30 x 16 x 3 (2 + 2 reserve) | plat | 8 min | 5 g |
| Inserttest (eerst!) | plat | 21 min | 11 g |
| Achterplaat links / rechts (241,9 / 234,5 x 48 x 2) | buitenkant onder (textuur) | 37 / 36 min | 26 / 25 g |
| CV-plaat links / rechts (2x 191,1 x 35, nokjes 4 mm) | bovenkant onder (textuur), nokjes omhoog | 27 min elk | 16 g elk |
| OLED-steunraampje 4x (89 x 29,6 x 1,4, venster 80,6 x 24,6; `print/oled_steun.sc`) | plat | 9 min samen | 5 g |

## Bevestiging: alles schroeft in een draadinsert (heat-set messing), niets aan de zichtbare buitenkant
| Wat | Schroef | Waarin | Aantal |
|---|---|---|---|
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
  (M2: - 0,2): getest 2026-12-23, steeds het grootste gat van de test paste het best. Nodig: M3×6×5 17x, M3×4×5 16x, M4×8×6 10x (precies de hele set; M4×6×6 als reserve), M2×4×3,2 4x.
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
- **Romp staand geprint (2026-12-24, idee van Niels):** de doorsnede van de romp is over de hele breedte gelijk, dus elke helft
  print in een stuk staand op de eindwand (240 mm hoog): bodem, rail, goot, achterwand, bovenblad en achterrand staan verticaal,
  geen overhang, geen support. Alleen de CV-ribben zijn bruggen van 35 mm. De bodembussen hebben een steuntje van 60 graden en de
  naadlippen een wig van 45 graden aan de onderkant (in de printstand). De eerdere splitsing in voor- en achterdeel is vervallen. Door de wig van elke linker naadlip loopt een gat van 7 mm op de schroefas: daardoor gaat de M3 x 16 (inbus) met de sleutel van binnenuit de linkerhelft naar de verzinking.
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
- **Dubbelcheck passingen (2026-12-24):** eindwanden nu 0,2 mm van de binnenkant van de voorkap (was 0), CV-sponning 0,2 mm
  ruimer dan de plaat rondom (was 0), 0,1 mm op de stapvlakken van de overlapnaden van CV-plaat en achterplaat (was 0).
  Gemeten spelingen: paneel-voorkap 0,1 (0,2 bij 1,5 mm paneel), paneel-wang 0,3, switchplaat-gootwand 0,3, voorkap-romp 0,17.
- **Speling voorkap:** de voorrail en de bodem liggen 0,2 mm terug van de binnenkant van de voorkap (voorkant en schuine onderkant), zodat de geprinte kap niet klemt. De gootbodem (waar het paneel op staat) is niet verschoven.
- **Openen:** kast op zijn kop, 8 schroeven van de voorkap los, voorkap eraf, bovendeel naar voren uit de achterrand/haak
  trekken en optillen; lintkabels blijven vast. Romp en wangen blijven dicht.
- **Achterplaat met labels (2026-12-25):** `gen_achterplaat_labels.py` -> `achterplaat_labels.sc`, printbestanden en Bambu-project in
  `kast_print/achterplaat_labels/` (`run_bambu.sh`). Zelfde twee helften, nu **buitenkant boven** geprint met witte letters
  0,4 mm hoog (de laatste 2 lagen, 1 kleurwissel op 2,2 mm), Avenir Next Condensed Bold 2,5 mm. Een rij boven de
  connectoren, binnen het venster in de achterwand (1,6 mm tot de vensterrand en tot elk gat): MIDI IN/OUT 1-3,
  IN 4 / BLM, OUT 4 / BLM, IIC OUT 1-4, 12V DC, USB PC, SD CARD, RESET, FOOTSWITCH, USB 1-4 (host). Geen POWER-label: de rand van de
  wipschakelaar dekt de plaat rond het gat af. Posities uit `achterplaat_layout.json` (geschreven door `gen_solidcraft.py print`).
- **CV-plaat met labels (2026-12-25, speciale printversie):** `gen_cvplaat_labels.py` -> `cvplaat_labels.sc`, printbestanden en
  Bambu-project in `kast_print/cvplaat_labels/` (`run_bambu.sh`). Achter elke jack een wit label (CV 1, GATE 1, ... CV 8, GATE 8),
  Avenir Next Condensed Bold 2,5 mm, 9 mm achter het jackhart (4,6 mm vrij van het gat). **Ingelegd** (0,4 mm diep, gelijk met
  het oppervlak) in plaats van opgezet, omdat de plaat met de bovenkant onder print (de M2-nokjes zitten aan de onderkant): de
  letters zijn de eerste 2 lagen (laag 1 begint wit, 3 wissels per plaat), geen support. 35 min per helft.
  Ook voor de 0,2-nozzle: `sh run_bambu.sh 0.2` -> `cvplaat_labels_02.3mf` (lagen 0,10, letters = 4 lagen, 5 wissels, wanden/lagen
  verdubbeld zodat de plaat even massief blijft; 2 u 45 per helft, 16,4 g zwart + 1,7 g wit).
- **Lichtplaat v3 (2026-12-27):** `print/gen_lichtplaat.py` -> `print/lichtplaat.sc`, `print/lichtplaat_[1-3]_*.stl`, Bambu
  `print/lichtplaat_bambu/lichtplaat_v3.3mf` (`run_bambu.sh`; 1 u 56 / 1 u 38 / 56 min, 71 / 55 / 32 g, geen support).
  v2 klopte niet: zijn OLED-strook liep over de echte OLED-printplaat (89,2 x 44, niet 88 x 27,8 zoals in het kastmodel), de
  M2,5-koppen en de header, en zijn ribben (2,2) pasten niet in de spleten van 1,8 mm. v3 rond de echte modules: achterstrook
  tot 0,5 mm voor de OLED-print + tong in de haaksleuf (tong 0,5 korter: raakte de eindwand), **bovenplaat op het glas** (gemeten: glas +2,6 boven de schakelplaat -> onderkant bovenplaat +2,7, 2,2 mm dik)
  (vervangt de losse OLED-steunraampjes, die niet meer gebruiken) met vensters 80,6 x 24,6, uitsparingen Ø6 boven de 8 koppen
  en een open sleuf boven elke header, **encoderband 4,9 mm** onder de OLED's (gaten Ø8), ribben van 1,0 mm in de OLED-spleten.
  Naden 0,65 mm rechts van de spleten (194,85 / 376,85) zodat elke rib heel blijft; zwaluwstaarten in de encoderband.
  Gecontroleerd: koppen 0,3, OLED-print 0,4, encoders 0,5, header 1,0 (pinnen 1,5 mm aangenomen, sleuf is open), kast 0,16,
  paneel 0,1, busjes 0,2. Doorsnede: `print/lichtplaat_v3_doorsnede.png`.
  Testvak (1 OLED, 25 min, 14 g): `print/lichtplaat_testvak.stl`, `print/lichtplaat_bambu/lichtplaat_testvak.3mf`.
  Tong (3 mm vrij, bovenop in de printstand) printte als slierten (testvak 2026-12-27): nu een **afbreekbaar steunwandje** (Tongsteun, 1,2 mm, vanaf het bed tot 0,3 mm onder de tong, in dezelfde STL) i.p.v. slicer-support (die vulde ook het lage rooster over de hele plaat). Na het printen eraf breken.
  **Klem onder de richel:** de opstap van de achterstrook gaat tot 0,1 mm onder de richel van het achterblok (case z 6,9, langs de schuine onderkant op 0,2): de richel (z 7-10) zit tussen paneel (erop) en lichtplaat (eronder). Onder de tong/haaksleuf zit geen bodem (zie VERBETERLIJST). Doorsnede uit het model: `print/lichtplaat_v3_achterkant.png`.
- **Lichtplaat achterkant zelfdragend (2026-12-27):** de vlakke tong printte als slierten en het steunwandje liet restjes achter; de
  klem op 0,1 mm maakte het inschuiven stroef. Nu één profiel: vlakke onderkant (case z 3,5) tot een punt van 0,6 mm, klem 0,3 mm
  onder de richel, daarna één vlak van 45 graden (0,35 onder de schuine onderkant van het achterblok) naar de punt: print zonder
  support, en de schuine punt leidt de tong de sleuf in. Kast v2: sleufspeling 0,2.
- **OLED's bovenin vast (2026-12-27):** de 4 OLED-schroeven per module gaan nu in de lichtplaat: DIN912 + moer vervangen door een
  M2,5 van achteren (kolomprint 1,6 + busje 4,5 + OLED-print 1,6 = 7,7) in een busje Ø5 dat vanaf de bovenplaat op de OLED-print
  drukt (0,05 mm erboven), voorgat 2,2 (M2,5 tapt zich in PLA), blind tot 0,3 onder de bovenkant. Schroef M2,5 x 12 + 2 ringen
  0,5 (punt op 4,4 van 4,9) of M2,5 x 10 (2,3 mm in het busje). 16 vaste punten; de lichtplaat zit zelf in de kast.
- **Lichtplaat v4, plat op plat (2026-12-27):** geen tong meer: vlakke achterstrook (onderkant = case z 5,0) + korte opstap 0,15 onder de
  richel die de schuine onderkant van het achterblok volgt (0,2). Rust in kast v2 plat op de steunrand; in kast v1 hangt hij zoals
  voorheen (het paneel onder de lip houdt hem omlaag). Print zonder support; 1 u 57 / 1 u 42 / 58 min.
- **Lichtplaat: gemeten hoogtes (2026-12-28):** vanaf de kolomprint: schakelplaat 5,5 (niet 5,0), OLED-print 6,0, glas 8,0 ->
  boven de schakelplaat OLED-print +0,5 (was berekend +1,1) en glas +2,5. De OLED-busjes waren daardoor 0,6 te kort: de schroeven
  trokken de lichtplaat krom rond de busjes en de encoderband stond scheef. Nu: busjes tot 0,05 boven de OLED-print, bovenplaat
  0,1 boven het glas (+2,6). Gecontroleerd: OLED-print 0,05, glas 0,1, encoders 1,0, kast ongewijzigd (0,09).
- **Resin OLED-raampjes (2026-12-28):** `print/oled_raampje.{stl,step,sc}` (SolidCraft), 86 x 30 x 1,0 mm (rookgrijs acryl, onder het paneel gelijmd, 3 mm rand), hoeken r 1, 4 stuks (+1 reserve),
  bijv. bij JLC3DP in transparante resin met de nabewerking voor transparantie (polijsten / blanke lak). De lichtplaat heeft per OLED
  een verdieping 86,3 x 30,3 x 1,0 aan de paneelkant: het raampje ligt gelijk met de bovenkant, het paneel (venster 80 x 24) klemt
  het 1 mm rondom. Onder het raampje 1,3 mm bovenplaat + 0,1 lucht tot het OLED-glas. Randje 0,85 vrij, print zonder support.
- **Lichtplaat: OLED-deel 1 mm te laag (2026-12-28, test):** naast de gewone lichtplaat op de schakelplaat lag het OLED-testvak 1 mm
  lager en trok krom. Ten opzichte van de bovenkant van de schakelplaat zit de OLED-print op -0,5 en het glas op +1,5 (niet +0,5 /
  +2,5). Busjes 1 mm langer (tot 0,05 boven de OLED-print), bovenplaat 0,4 boven het glas (rust er nooit op: alleen de busjes bepalen
  de hoogte, geen kromtrekken), bovenplaat nu 3,0 dik. Schroeven M2,5 x 10 zonder ringen (2,4 mm draad in het busje).
- **Opstap recht (2026-12-28):** de schuine kant (45 graden) onder de richel printte niet strak: nu twee rechte treden (vol hoog tot 0,7 mm achter de paneelrand, dan 0,8 mm hoog tot 1,8 mm), blijft 0,2 onder de schuine onderkant van het achterblok. Kast-speling ongewijzigd (0,09 op de hoek).
- **Lichtplaat zonder opstap en met rechte raamopeningen (2026-12-28):** de verdieping voor het raampje liet een randje van 2,85 mm
  in de lucht printen en de opstap gaf ook slierten: nu is de raamopening recht door (86,3 x 30,3; het raampje zit aan het paneel
  gelijmd) en is de opstap weg (de achterstrook eindigt recht op de paneelrand en rust plat op de steunrand; het paneel onder de lip
  houdt hem omlaag). Het OLED-deel heeft nu geen enkele overhang meer (testvak: 0 mm2). Kast v2: 0,15 overal.
