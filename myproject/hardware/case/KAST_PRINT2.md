# Geprinte kast v2 (variant "print2", 2026-12-27)

Model: `kast_print2.sc`, gegenereerd met `python3 gen_solidcraft.py OUTDIR print2` (bouwscript `kast_print2_build.json`,
export `kast_print2_export.json` -> `kast_print2/`, Bambu: `kast_print2/bambu/run_bambu.sh`). v1 (`print`) blijft ongewijzigd.

## Waarom v2 (wat de gebouwde v1 liet zien)
- Het bovendeel (paneel, lichtplaat, schakelplaat, printen) zakte achter door over de lengte: de haaksleuf onder het achterblok
  had alleen in de laatste ~1 mm een bodem, dus de schakelplaathaak en de tong van de lichtplaat droegen niets; alleen het
  geprinte paneel lag met 1,8 mm op de richel.
- De balk voor de CV-opening was 8 x 6 mm en de haaksleuf sneed er ook nog in; de romphelftnaad liep er dwars doorheen.

## Wat er anders is
| | v1 | v2 |
|---|---|---|
| Steunrand onder de haaksleuf | geen (alleen ~1 mm) | over de hele breedte, 3 mm dik, vanaf 0,75 mm achter de printen |
| Achterkant bovendeel | haak / tong in een haaksleuf zonder bodem | **plat op plat**: geen haaksleuf; vlakke steunrand evenwijdig aan het paneel, 0,15 onder de schakelplaat (links) en 0,15 onder de vlakke achterstrook van de lichtplaat (OLED-zone, x >= 105,15); opstap van de lichtplaat 0,15 onder de richel |
| Sleuf voor de paneelrand (lip achter en voorkap) | 1,7 mm | 1,85 mm (getest: 1,8 krap maar strak, 1,9 past; ertussen) |
| Vlak deel achter het paneel | 50 mm | 56 mm (kast 6 mm dieper) |
| Balk voor de CV-opening | 8 x 6 mm | latei 14 x ~12 mm (de steunrand is zijn onderkant) |
| CV-ribben | 4 mm hoog | 6 mm hoog |
| Naad bij de CV-balk | niets | sleuf dicht over +-16 mm, naadlip in de latei: M3 x 16 langs X, kop in een kamer in de linkerhelft (van onder, inbussleutel met bolkop), M3x6x5-insert in de rechterhelft |

Zelfde als v1: voorkant, goot en voorkappen, achterplaat, CV-plaat (maten en nokjes), paneel, lichtplaat v3 (met de
tonguitsparing op de naad, past in v1 en v2). De wangen zijn 6 mm dieper (nieuw printen).

## Controles
- Elektronica: romp raakt alleen de schakelplaat op zijn steunvlak (0,3 mm3, als v1); achterplaat: zelfde modelvereenvoudiging als v1
  (footswitch-blok door het gat).
- Lichtplaat v3 in v2: niets raakt; romp 0,09, paneel 0,1, busjes 0,2 mm. Onder de tong en onder de schakelplaathaak nu 100 %
  kastmateriaal (v1: 6 %).
- Jackboard: schuift er nog in als je het 13 mm laat zakken (onder de latei door), daarna recht omhoog: vrij.
- Printen staand zonder support: romp L 9 u 56 / 488 g, romp R 10 u 04 / 475 g; wangen 2 u 51 / 112 g.
- Doorsnedes: `kast_v2_doorsnede.png` (overzicht), `kast_v2_detail.png` (tong op de steunrand).
- Testvak (22 min, 11 g, staand): `kast_print2/kast_v2_testvak.stl`, `kast_print2/bambu/kast_v2_testvak.3mf`: stuk achterrand
  met richel, haaksleuf + steunrand, latei en een CV-rib (x 264,7-289,7, past bij het lichtplaat-testvak).

## Schaduwvoegje op de naad (2026-12-27)
Beide romphelften en beide voorkap-helften hebben op de naad aan elke zichtbare buitenkant een schuine kant van 0,8 mm x 45 graden
(rimlip boven en voorvlak, rimhelling, bovenkant achter de CV-plaat, schuine achterkant, achterwand boven en onder het venster;
voorkap: voorvlak, bovenkant, lipeinde). Samen een V van 0,8 mm waarin een klein hoogteverschil of haarkiertje wegvalt.
Geen fuzzy skin (keuze gebruiker; zou ook de passingen ruw maken). Nagemeten: 0,4 mm naast de naad ligt het oppervlak 0,4 lager.

## Inktvismotief op de achterkant (2026-12-27)
`achter_motief.py` -> `achter_motief.json` (`loops` = romp, `plate_loops` = achterplaat) / `.svg` / `.png` (van achteren gezien).
De gravure-illustratie die de gebruiker koos (`achter_ref.bmp`, screenshot van een stock-illustratie met tentakels), overgetrokken
over de hele achterkant: volle breedte (473 mm), bovenkant uitgelijnd (alle punten en krullen zichtbaar, de onderste helft van
het plaatje valt weg), van achteren gezien niet gespiegeld, alle arceerlijnen behouden (vanaf ~0,47 mm; alleen losse spikkels < 0,3 mm2 weg). Testjes: `kast_print2/test_motief/` (achterwand boven = krul + zuignappen, onder = arcering + zuignappen, staand; achterplaat zonder labels).
- Romp: 0,6 mm diep in de buitenkant van de achterwand, 3 mm van venster, randen en schuine kant, vrij van de inserts van de
  achterplaat; na het schaduwvoegje gesneden. Staand geprint: reliëf in de wand.
- Achterplaat (gelabelde versie, `gen_achterplaat_labels.py`): wat in het venster valt 0,2 mm diep = de bovenste laag (glans
  zoals het paneel), 1,2 mm vrij van elk connectorgat en vrij van de labelrij.
Romp 10 u 33 / 10 u 16, achterplaat 42 / 39 min, geen support. (Stock-illustratie: voor eigen gebruik; bij verkoop licentie nakijken.)

## Getest (2026-12-27, testvak v2)
Haaksleuf 1,9 mm: goed (tong lichtplaat), en het geprinte paneel en de alu (1,6) passen er mooi in -> paneelsleuf (lip achter en voorkap) ook 1,9 mm.

## Strakker (2026-12-27, na de testset)
- Haaksleuf volgt nu het profiel van de lichtplaat (schuine tong + klem) op 0,15 mm: de tong zit boven en onder ingeklemd, geen lege ruimte meer
  achterin de sleuf. Lichtplaat ongewijzigd. Gemeten: lichtplaat - romp overal 0,149 mm.
- Paneelsleuf 1,85 mm (lip 0,25 boven een paneel van 1,6).

## Plat op plat (2026-12-27, definitief)
De tong-in-sleuf is vervangen: het paneel onder de lip (sleuf 1,85) houdt het bovendeel achter omlaag, dus een tong was dubbel
werk (en gaf overhang, slierten, stroef inschuiven). Nu rust de achterkant plat op een vlakke steunrand over de hele breedte:
schakelplaat links 0,15 erboven, lichtplaat (v4, vlakke achterstrook + opstap onder de richel) 0,15 erboven; achter de steunrand
loopt de kast dicht door in de latei. Gemeten: lichtplaat - romp 0,09 (hoek opstap/richel) tot 0,15; jackboard schuift er nog in
(13 mm zakken). Doorsnede: `kast_v2_detail.png`. Testset `kast_print2/test_samen/kast_v2_testset.3mf` (52 min) +
lichtplaat-testvak (23 min).
- Getest (2026-12-27): testset plat op plat (achterstuk + voorstuk + voorkap + lichtplaat-testvak v4) past goed. Klaar om te printen.

## CV-plaat zoals een Eurorack-paneel (2026-12-28)
Het **jackboard zit vast aan de kast**: onder de CV-ribben (en 2 korte extra ribben links/rechts) 5 busjes Ø8 tot de bovenkant
van het jackboard, met een M3x6x5-insert; M3 x 8 van onder door de 5 bestaande M3-gaten van het jackboard. De **CV-plaat is vlak**
(geen nokjes, geen gaten in de sponningbodem) en wordt alleen door de 16 jackmoertjes op de jacks geklemd: wisselbaar
(geprint, printplaat of alu). Geprinte versie: 2 helften met een **stompe naad** (0,1 speling, geen halfhoutse las: die zou
liggend geprint 6 mm in de lucht hangen), **bovenkant boven met verhoogde witte labels** (`gen_cvplaat_labels.py v2` ->
`kast_print2/cvplaat_labels/cvplaat_labels_v2.3mf`, 2 x 29 min, 1 kleurwissel, geen support). Printplaat-versie: `panel/cvplate.kicad_pcb`,
`panel/octopus_cvplaat_jlcpcb.zip` (1 stuk, bestel 2,0 mm). Gecontroleerd: jackboard ligt tegen de busjes, jacks >= 1,9 mm van de
kast, jackboard schuift er nog in (13 mm zakken, dan omhoog). Extra inserts: 5 x M3x6x5.

## CV-ribben lopen door tot de achterwand (2026-12-28)
De sponning van de CV-plaat (2 mm, met het voegje van 0,2) is ongewijzigd. De 7 CV-ribben en de 2 eindribben onder de
jackboard-busjes zijn nu over de volle hoogte (6 mm) doorgetrokken van de latei tot in de achterwand, met aan beide kanten een
schoor van 45 graden (voor in de achterkant van de latei, achter in de achterwand): geen los hoekje meer onder de rib, en de
latei, ribben en achterwand vormen één geheel. Doorsnede: `kast_v2_rib_doorsnede.png` (door de rib op x 287,2).
Gecontroleerd: elektronica raakt alleen de schakelplaat op zijn steunvlak (0,32 / 0,29 mm3, als eerder); jacks >= 1,94 mm van de
kast; jackboard schuift er nog in (13 mm zakken, dan omhoog: 0 mm3 overlap). Staand geprint zonder support: romp L 10 u 22,
romp R 10 u 07; testvak 22 min, testset 53 min, alles op 1 bed 1 u 14.

## Lichtplaat: opstap terug (2026-12-28)
De opstap van de lichtplaat onder de richel was per ongeluk weggehaald (de gebruiker bedoelde alleen het schuine randje van de
raamopening, dat in de lucht printte). Terug in de geteste vorm (testset plat op plat: "past goed"): volle hoogte tot 0,74 mm
achter de paneelrand, dan 45 graden langs de onderkant van het achterblok tot 0,8 mm dik. De raamopening blijft recht door.
Gemeten: lichtplaat - romp 0,089 mm, niets raakt; OLED-controle vrij. Bambu zonder support: lichtplaat 1 u 56 / 1 u 40 / 57 min,
testvak 22 min.
- (2026-12-28, getest) Het OLED-deel zat nog ~0,5 mm te hoog: 0,4 lager gezet (2 lagen van 0,2; iets te hoog is veiliger dan te
  korte busjes die de plaat krom trekken). OLED-printplaat nu op lichtplaat-z -0,1, glas +1,9; busjes 0,4 korter, de bovenplaat
  blijft 0,4 boven het glas (2,6 dik). Kast en OLED-controle vrij.

## Naad: boutzitting en centreerpennen (2026-12-28, na het monteren)
- **Kop ging door het gat:** de helften printen staand, dus de zitting van elke naadbout (X = naad - 8) was het plafond van het
  toegangsgat: een overbrugd ringetje van 1,5 mm dat doorzakte. Nu: toegangsgat 7,6 mm (past een M3-ring DIN 125, Ø 7) en de
  zitting geprint met 2 opofferbruggetjes van 0,4 mm (eerst een sleufje 3,4 dwars over het gat, dan een vierkantje 3,4, dan het
  ronde gat 3,4): elke laag brugt op stevige lijnen. Gebruik een ring onder de kop. Geldt voor de 3 naadlippen en de latei.
- **Centreerpennen:** 6 pennen op het naadvlak van de linkerhelft (bovenkant in de print), gaten in de rechterhelft: voorblok Ø4,
  bodem 2x Ø3,5, achterwand onder/boven Ø3, naast de lateibout Ø3,5; 4 mm lang met 0,5 afschuining, gaten +0,2 en 4,6 diep
  (staand geprinte gaten vallen ~0,1 kleiner uit: strak). Wand rond de gaten >= 1,05 mm. De helften vallen op hun plek vóór het aandraaien.
- Naadtest (44 min, staand, geen support): `kast_print2/test_naad/naadtest_kast_v2.3mf` (voorblok + bodem met naadbout, pen Ø4 en Ø3,5).
- Romp L 10 u 25, romp R 10 u 13, geen support. Elektronica-controle ongewijzigd (0,32 / 0,29 mm3).
- Getest (2026-12-28, naadtest): centreerpennen passen perfect (speling +0,2 blijft zo).
- Boutzitting met M3-ring (DIN 125): goed. Bij het lostrekken van de helften kan een pen afbreken (laaglijnen dwars op de pen);
  gebruiker houdt de pennen zo: helften recht uit elkaar trekken.
- (2026-12-28) Lichtplaat stijver: 2 doorlopende ribben onder de bovenplaat over de hele breedte, boven en onder de OLED-bezels
  (0,4 van de bezel, tot 1,0 boven het OLED-printje): elk venster een stijve ring, geen 'scharnier' meer tussen OLED 2 en 3.
  Kast en OLED-controle vrij; geen support (1 u 57 / 1 u 41 / 58 min, testvak 22 min).
- (2026-12-28, foto IMG_8130) Slierten in de MX-sleuven van de lichtplaat: het lage rooster (2 mm) onderin de sleuven werd
  als laatste in de lucht geprint (paneelkant onder). Rooster weg, sleuven recht door. Overhang middenstuk 2483 -> 134 mm2
  (alleen nog het vlakje bovenop de opstap, zoals getest).
- (2026-12-28) Het MX-rooster (licht tussen de toetsen) komt terug als 13 losse strips (`print/gen_rooster.py` -> `print/rooster.sc`,
  `print/rooster/rooster_NN.stl`, Bambu `print/lichtplaat_bambu/rooster_strips.3mf`, 23 min, plat, geen overhang): zelfde rooster
  als v1 (cel 17,6 per switch, 2 mm hoog, ingedrukt kapje blijft ~1 mm erboven), omtrek = sleuf - 0,2. Op de schakelplaat om de
  switches leggen, lichtplaat erover. Gecontroleerd: 0,2 mm van de lichtplaat, vrij van alle schroefgaten.
- (2026-12-28, foto IMG_8131) De margeschroefgaten op x 194,2 / 376,2 (voorrand) lagen precies op de deelnaden van de lichtplaat
  (half gat in elk stuk). De naad knikt nu vooraan (y > 124) 1,55 mm naar rechts: het gat zit heel in het linkerstuk. Alle 46
  schroefgaten nagemeten: overal volledig omringd. Let op: de switches zijn transparant (geen dichte behuizing) -> roosterstrips gebruiken.

## Motief loopt overal door (2026-12-29)
De gebruiker: "je kapt hem gewoon af" - het motief stopte 3 mm voor elke rand, 3 mm rond het venster en met een rond hapje
(Ø 9) om elke insert van de achterplaat. Nu (`achter_motief.py`, `BLEED = 1,5`): de illustratie is 1,5 mm per kant breder
dan de kast en loopt door onder de wang, de schuine kant in, tot de onderrand en het venster in (de bovenkant van de
illustratie blijft 3 mm onder de schuine kant, zodat alle punten en krullen zichtbaar blijven). Geen hapjes meer om de inserts:
het insertgat is 4,5 diep in de wand van 6, dus onder een groef van 0,6 blijft 0,9 mm over.
- **De achterplaat (MIDI/IO) krijgt geen motief meer** (gebruiker: "het midi io panel zelf hoeft geen print"): alleen de
  witte labels. `gen_achterplaat_labels.py`: de tekst-extrude maakt nu één lichaam per letter -> samengevoegd (anders
  exporteerde alleen de eerste letter).
- Herbouwd: `kast_print2.sc` (alleen de motieflijnen anders, de rest van het bouwscript identiek; v1-bouwscript byte-gelijk),
  STL's in `kast_print2/`, `kast_print2/bambu/kast_romp.3mf` (L 10 u 26 / 489 g, R 10 u 12 / 476 g) en `kast_rest.3mf`;
  `achterplaat_labels.sc` + `kast_print/achterplaat_labels/achterplaat_labels.3mf` (39 / 41 min).
- (2026-12-29) **Bobbeltjes op de schuine achterkant weg:** de 9 CV-ribben (7 + 2 eindribben) staken 0,5 mm in de achterwand
  (overlap); bovenaan, waar de schuine kant de wand tot 0 dun maakt, kwam dat stukje er aan de buitenkant door (rechthoekje
  5 x 0,5 mm per rib). De ribben eindigen nu precies op de binnenkant van de achterwand; de schoor onderaan houdt ze vast
  (nog steeds één lichaam per helft). Elektronica-controle opnieuw: alleen de schakelplaat op zijn steunvlak (0,32 / 0,29 mm3,
  als voorheen), verder niets. Romp L 10 u 26 / 489 g, R 10 u 12 / 476 g.
- (2026-12-29) **Bambu: "floating regions" in romp links** (ook in de versie van 28-12): de 5 jackboard-busjes (Ø8) staken
  1,5 mm buiten hun rib (5 mm) uit; staand geprint (X omhoog) begon dat stukje in de lucht. Nu: elk busje een druppelpunt van
  45 graden naar de bedkant van zijn helft (links naar -X, rechts naar +X) en de rib daar over de volle lengte (latei ->
  achterwand) zo breed als busje + punt (eerste laag = brug, zoals de ribben). Laag-voor-laag-controle van de STL's
  (`/tmp/floatchk`, raster 0,4 mm): romp L en R 0 zwevende eilanden, wangen/voorkappen/platen/vlinder ook 0. Elektronica-
  controle: alleen de schakelplaat op zijn steunvlak (0,32 / 0,29 mm3). Jacks >= 1,8 mm van de bredere ribben; het jackboard
  schuift er nog in (13 mm lager: jacks tot z 123,2, busjes vanaf 125,7). Romp L 10 u 26 / 490 g, R 10 u 13 / 478 g.
- (2026-12-29) **Bambu: "floating cantilever"** (na de vorige fix; de CLI-log toont Bambu's waarschuwingen niet, ze staan in
  `result.json` -> `warning_message`; `run_bambu.sh` schrijft nu `result_romp.json` / `result_rest.json` en meldt ze per plaat).
  Gevonden door de romp in stukken te snijden en elk stuk te slicen: (1) de druppelpunt van de busjes begon als een vinnetje
  onder de rib, en buiten het CV-venster hing de verbrede rib 2 mm onder de dichte bovenkant; nu: busje = omhulling van de cirkel
  en een punt 9,8 mm naar de bedkant, verbrede rib tot die punt, en busje + verbrede rib krijgen een onderkant van 45 graden die
  bij ZTOP - 6 begint (volle draagvlak op het jackboard vanaf 3,3 mm voor het midden: insertwand >= 1,0). (2) Het kamertje van de
  lateibout brak 0,1 mm door de achterkant van de latei, zodat zijn plafond (boutzitting) aan één kant hing. Eerst met een
  los wandje van 1 mm gerepareerd; op vraag van de gebruiker ("waarom niet gewoon massief") nu netjes: lateibout, kamertje en
  de pen ernaast 1 mm naar voren, het kamertje (7,3 breed) blijft binnen de latei (1,25 mm wand achter, ~4 voor); van buiten is
  de latei dicht, alleen onderaan de sleuf voor de inbussleutel. Resultaat: alle 12 platen zonder
  waarschuwing, laagcontrole 0 zwevende eilanden, elektronica-controle ongewijzigd (alleen de schakelplaat op zijn steunvlak).
  Romp L 10 u 28 / 491 g, R 10 u 14 / 480 g.
- (2026-12-29) **Naden (seams) weg van het motief:** `seam_position back` = achter op het BED; staand geprint was dat de
  buitenkant van de achterwand: ~3000 van de 4170 naden op het motief (`aligned`/`nearest`: nog ~650, de groeven trekken
  naden aan). Nu staan de helften een kwartslag gedraaid op het bed (`kast_print2_export.json`: eerst 90 graden om X, dan
  staand), de onderkant van de bodem wijst naar achter op het bed: de naden liggen op de onderkant van de bodem en op twee
  scherpe hoeken (onderste achterrand, buitenhoek van de bovenrand van het connectorvenster); op het motiefvlak zelf ~24.
  Gecontroleerd door de G-code te ontleden (lusbegin per buitenwand -> modelcoördinaten). Bambu: alle platen OK.
- (2026-12-29) **Romp-profiel voor het uiterlijk** (gebruiker: "zoveel mogelijk moet je niet kunnen zien dat het 3d printed is",
  koos 0,16): laag 0,16, buitenwand 60 mm/s met acceleratie 2000, wandvolgorde binnen-buiten-binnen (`make_bambu.py`).
  Romp L 16 u 44 / 500 g, R 16 u 18 / 487 g; Bambu: alle platen OK. Naden: L 1636 onderrand, 1427 binnenhoek vensterrand,
  1307 binnenkant, 595 in de motiefgroeven; R idem met 146 in de groeven. De opofferbruggetjes (0,4 = 2,5 lagen) werken nog.
- (2026-12-29) **Materiaal en plaat:** de gebruiker print met Polymaker PolyTerra PLA Charcoal Black als **Generic PLA** op een
  BIQU CryoGrip-plaat als **Smooth PEI / High Temp Plate**. Omgezet in `kast_print2/bambu`, `kast_print2/cvplaat_labels`,
  `kast_print/achterplaat_labels` en `print/lichtplaat_bambu` (v3, rooster, testvak); alles opnieuw gesliced, geen
  waarschuwingen. Generic PLA = max. 12 mm3/s: romp L 18 u 25 / 456 g, R 17 u 56 / 444 g.

## 2026-12-30 - romp links geprint; tegen draadjes in de CV-opening
- Romp links goed geprint. Alleen fijne draadjes (stringing) langs de zijwand van de CV-opening tussen de ribben: de nozzle
  rijdt bij elke laag over de open vakken. Valt onder de CV-plaat, met föhn/hand weg te halen.
- Romp-profiel: `reduce_crossing_wall = 1` (om de wanden heen rijden i.p.v. over de vakken). Romp R 18 h 20 (was 17 h 56),
  444 g, Bambu: alle 12 platen zonder waarschuwing; naden romp R per vlak gelijk aan de vorige slice (achterwand 146).
- Nozzle bewust NIET lager (eerst 210 °C geprobeerd, teruggedraaid): matte PLA verandert van glans met de temperatuur en links
  is op 220 °C geprint; beide helften moeten er hetzelfde uitzien.
- Romp rechts wordt geprint (nog met Generic PLA, 220 °C, `reduce_crossing_wall`).
- Vanaf nu het PolyTerra-profiel van Polymaker (`print/profiles/polyterra.py` + `polyterra_pla_p2s_0.4.json`) voor al het zwarte
  PLA: kast, CV-plaat- en achterplaatlabels (zwart; wit blijft Generic), lichtplaat, synthstand, knoppen (0.2). 220 °C (gelijk),
  flow 1,02 i.p.v. 0,98, dichtheid 1,37. Opnieuw gesliced: alle 12 kastplaten en de 2 CV-labelplaten zonder waarschuwing, overal
  220 °C; romp R 17 h 16 / 511 g (gewicht nu met de echte dichtheid), naden romp R per vlak ongewijzigd (achterwand 146).
- Voorkap (lat voor de frontplaat) gaf lijnen plat geprint -> nu STAAND, net als de romp (`kast_print2_export.json`: om Y
  -90/+90 graden, naadkant met de 0,8 mm afschuiningen boven, wangkant op het bed, voorvlak naar de voorkant van het bed).
  Eigen project `bambu/kast_voorkap.3mf` met het romp-profiel (0,16, buitenwand 60 mm/s, inner-outer-inner,
  reduce_crossing_wall) en 8 mm brim. PolyTerra (220 °C). 2 h 57 / 55 g per helft, Bambu zonder waarschuwing, 0 zwevend,
  0 overhang > 3 mm; naden: ~1496 per helft in de goot-hoek (paneelranden) en ~11 tegen de rail, 0 op voorvlak/schuine kant/lip.
- Voorkap-naad: geprinte paspen zoals op de romp-naad (4,0 mm, afschuining 0,5, op voorkap L; gat 4,2 x 4,6 diep in R), in de
  dikke kern van het profiel (Y -13, Z 22,5): de helften vallen op elkaar vóór het aandraaien (schroefgaten 3,4 gaven tot
  ~0,4 mm speling). Schaduwvoeg 0,8 blijft (loopt door in die van de al geprinte romp). v1 byte-gelijk; v2-build alleen de 3
  nieuwe stappen; interferentie voorkap L/R tegen alles: 0; 0 zwevend / 0 overhang; Bambu OK, 2 h 59 / 55 g per helft, 220 °C.
- Tekening inserts romp: `inserts_kast_v2.png` (`gen_inserts_tekening.py`): 36x M3 (23x M3x6x5, 13x M3x4x5 achterplaat), met type per insert.
- Alu frontpaneel voor een JLCCNC-offerte: `print/paneel3d/gen_paneel3d.py alu` -> `out_alu/alupaneel_1.5mm.step` (één plaat
  476,7 x 148,4 x 1,5, AL5052, zelfde uitsparingen op nominale maat, geen busjes) + `alupaneel_opdruk.step` (letters, voor
  UV-print/gravure) + `alupaneel_voorbeeld.png`. Kopie in ~/Downloads/alupaneel_jlccnc.
- Alu frontpaneel definitief (2026-12-30): studio-look naar een voorbeeld van Niels: Avenir Next Medium wit; amber (2e
  zeefdrukkleur): ring om het datawheel, per scherm doorgetrokken lijn boven + stippels opzij/onder, lijnen onder de
  functielabels en naast MODE, logo "//// OCTOPUS SEQUENCER" met zuignap-stippen in de O's. Zwart mat poedercoat RAL 9005.
  Bestanden: tekening + snijcontour-DXF + STEP + zeefdruk wit/amber (PDF+DXF) in out_alu/ en ~/Downloads/alupaneel_jlccnc;
  mockup met echte OLED-beelden: gen_alupaneel_mockup.py.
- Alu CV-plaat (376 x 35 x 2) en MIDI/IO-achterplaat (473 x 48 x 2) voor dezelfde JLC-batch: één plaat elk (helften
  samengevoegd, naadspleet dicht), 2,0 mm = de geprinte platen; wit Avenir Next Medium (CV n / GATE n, IO-labels zoals de
  geprinte achterplaat), amber lijn per kolom op de CV-plaat, boven elke uni/bipolair-schakelaar een golf-icoontje (links
  bipolair = sinus rond de middenlijn = knop links ±5 V, rechts unipolair = golf op de onderlijn = 0-10 V).
  `gen_alu_platen.py`, `alu_platen.sc`, kast_print2/alu_platen/.
- Achterplaat alu herzien (2026-12-30, Niels: rommelig): per groep met amber titellijnen (PC, IIC OUT, MIDI, MIDI 4 · BLM,
  USB HOST), korte label per connector (IN n / OUT n, 1-4, USB, SD, 12V DC, RESET, FOOTSWITCH), amber streepjes tussen de
  MIDI-poorten. CV-plaat: amber ring (r 4,9) om elke jack. Tekeningen + gevulde 2-kleuren-DXF's van alle drie de panelen in
  ~/Downloads/alupaneel_jlccnc/1_frontpaneel, 2_cvplaat, 3_achterplaat_midi (bron: kast_print2/alu_platen, print/paneel3d/out_alu).
- CV-plaat alu: jackgaten 6,2 -> 6,4 en LED-gaten 3,1 -> 3,4 (met poedercoat ~6,25 / ~3,25); tekening + DXF opnieuw.
- JLC (chat + hulppagina 2.2): Dichromatic = 2 kleuren uit hun kaart -> WIT + JLC Silkscreen YELLOW; DXF per paneel met lagen
  WHITE / YELLOW / OUTLINE + kleurlegenda (*_silkscreen_wit_geel.dxf). Getoetst aan 2.2: letterafstand >= 0,3 (letterspatiering
  0,18 -> 0,32 mm: nu min. 0,34 / 0,36 / 0,46), tekst >= 2,0 (< > 2,8 -> 2,06), lijnen 0,4, solid fill, >= 1 mm van de rand,
  dubbele transportpijlen 0,6 mm uit elkaar. Tekeningnotities naar JLC-kleurnamen.

## 2026-12-30 - Alu-panelen ook bij PCBWay (2-kleuren zeefdruk)
- PCBWay wil de opdruk als AI/SVG: `print/paneel3d/gen_silkscreen_svg.py` maakt van de silkscreen-DXF een SVG (1:1 mm, lagen
  `silkscreen_white`, `silkscreen_yellow` met fill-rule evenodd, `outline_not_printed` in rood).
- PCBWay ondersteunt 2 kleuren als het op de tekening staat: `gen_silkscreen_kleurblad.py` maakt per paneel een A3-kleurblad
  (afgewerkt 1:2, wit- en geelscheiding 1:3, legenda White / PANTONE 7408 U, maten + referentiegat); samengevoegd met de
  onderdeeltekening tot `*_tekening_met_kleuren.pdf` (2 pagina's).
- Controle: de Q in "SEQUENCER" leek dicht in een matplotlib-render (non-zero fill), maar DXF (odd parity) en SVG (evenodd) zijn
  goed; het kleurblad draait nu elke lus naar zijn nestdiepte.
- OLED-raampje verzonken: tekening tolerantie +-0,1 (was +-0,05), traphoek scherp; JLCCNC vroeg EUR 322 voor 8, offerte elders.
- Tekeningen pagina 1 leveranciersneutraal: notitie 5 zonder "JLC", nu WHITE = PANTONE White / YELLOW = PANTONE 7408 U, verwijst
  naar blad 2 (kleurblad) en de SVG. Front + achterplaat: notitie in SolidCraft aangepast en opnieuw geexporteerd; CV-plaat:
  tekening opnieuw gemaakt vanuit `cv_set.step` (1:1,5, 376,15 x 35,0, zelfde notities). Gecontroleerd: 0x "JLC" in alle tekeningen.
- PCBWay kan geen 2 kleuren silkscreen -> terug naar JLCCNC: notitie 5 weer "DICHROMATIC, JLC Silkscreen WHITE / YELLOW" + .dxf,
  nu met verwijzing naar blad 2; kleurblad met `jlc` (legenda JLC Silkscreen White / Yellow). SVG's in de uploadmap verplaatst
  naar `_pcbway_svg/`.
- (2026-12-31) `inserts_kast_v2.png` nu met de schroef per groep: core/CV-print/jackboard M3 x 8, achterplaat M3 x 6, naad M3 x 16 + ring, IO-bussen M3 35 mm M-F (3x 31,4 op de CV-print, geen standaardmaat), wangen M4 x 10 van binnenuit, voorkap M3 x 16 van onder.
- (2026-12-31) Tekening kastschroeven: `kast_schroeven_v2.png` (`gen_schroeven_tekening.py`), 35 stuks: wangen 10x M4 x 10, voorkap 8x M3 x 18 (16 kan), naad 4x M3 x 16 + ring, achterplaat 13x M3 x 6.
- (2027-01-01) JLC heeft het alu-frontpaneel goedgekeurd met Silkscreen Dichromatic (wit + geel). Tegelijk besteld: tijdelijke linker print `left_ledbord` (io-board).
- (2027-01-01) OLED-testpaneel (`print/paneel3d/gen_paneel3d.py oledtest` -> `out_oledtest/oled_testpaneel.stl`, Bambu `bambu/oled_testpaneel.3mf`): 92 x 81 x 1,5, kolom 1 (venster 80 x 24, OLED_DY 1,5, 4 encodergaten, toetsrij 1), zelfde maten als het alu-paneel; PolyTerra zwart, 0,16, 14 min 47 s, 8,0 g, geen waarschuwingen. Doel: testen of de onderste pixelrij zichtbaar blijft onder de kasthoek.
