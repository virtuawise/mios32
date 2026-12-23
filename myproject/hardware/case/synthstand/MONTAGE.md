# Synth-stand 45° – printen en monteren

Generator: `gen_synthstand_45.py` → `synthstand_45_build.json` → SolidCraft `synthstand_45.sc`.
Bambu-project: `bambu/synthstand_voor_pla.3mf` (P2S, 0,4 mm nozzle, PLA, 0,20 mm lagen, 3 wanden, 15 % gyroid, brim 5 mm, geen support).

## Platen

| Plaat | Onderdeel | Ligging | Tijd | PLA |
|---|---|---|---|---|
| 1 | Test: wanghoek + railstuk | plat / rechtop | 40 min | 15 g |
| 2, 3 | Wang links, rechts | plat op de buitenkant | 2 u 57 elk | 86 g elk |
| 4, 5 | Rail links, rechts | rechtop, schuin op het bed | 2 u 44 elk | 87 g elk |
| 6, 7 | Achterstuk IO links, rechts | vloer op het bed, schuin | 3 u 55 elk | 130 g elk |
| 8, 9 | CV-balk links, rechts | ondersteboven (bovenplaat op het bed), schuin | 1 u 28 elk | 51 g elk |
| 10 | Kaplijst links + rechts (samen) | bovenkant op het bed, pootjes omhoog, schuin naast elkaar | 30 min | 19 g |

De lange delen (~250 mm) liggen schuin, zodat de brim niet over de bedrand valt.

## Schroeven

| Waar | Aantal | Schroef |
|---|---|---|
| Wang → rail (verzonken, buitenkant wang) | 2 | M3 × 25 cilinderkop |
| Railmidden (van voren, verzonken) | 1 | M3 × 25 |
| Wang → achterstuk, rib + hoekblok (verzonken) | 4 | M3 × 20 |
| Achterstukmidden (van voren op de rib) | 1 | M3 × 20 |
| Wang → CV-balk (verzonken) | 2 | M3 × 20 |
| CV-balkmidden (van achteren) | 1 | M3 × 20 |
| IO-print op de palen | 9 | M3 × 6 |
| CV-print op de palen | 4 | M3 × 6 |
| Jackprint aan de CV-balk (5 afstandsbussen M3 10,5 mm, zoals in de kast) | 5 | M3 × 6 |

Alle voorgaten zijn 2,5 mm: een M3 tapt zich zelf in PLA.

## Volgorde

1. **De middens eerst, op tafel:** railhelften in elkaar schuiven + M3 × 25 van voren; achterstukhelften + M3 × 20 op de rib
   (later zit de rail ervoor en kun je er niet meer bij); CV-balkhelften + M3 × 20 van achteren.
2. IO-print en CV-print op het achterstuk schroeven (CV-print eerst, die ligt eronder). Flatkabel CV-print → jackprint
   alvast aansluiten.
3. Linkerwang plat neerleggen, rail en achterstuk van boven in de groeven schuiven, rechterwang erop. Rechtop zetten,
   de 6 wangschroeven (rail + rib + hoekblok) erin.
4. Paneel van boven door de sleuven omlaag schuiven tot het op de rail staat.
4a. Kaplijsthelften van boven over de bovenrand van het paneel laten zakken (lip voor, pootje achter de switchplaat),
   elk van zijn wang tot het midden. Geen schroeven: de helling houdt ze op de rand. De lip drukt de 3 paneelstukken
   bij de OLED-rij plat tegen de switchplaat.
5. Jackprint met de 5 afstandsbussen onder de CV-balk, jacks met hun moeren vast. Balk van boven in de wanggroeven laten
   zakken (hij rust op de bodem van de groef), 2 wangschroeven erin.

Paneel eruit: eerst de kaplijst eraf tillen, dan het paneel ongeveer 1 cm omhoog langs de sleuf (over de lip), dan naar
voren. De CV-balk hoeft er niet af.

## Gecontroleerd (2026-12-22)

- Botsingen (SolidCraft, per paar): wangen ↔ rail, achterstuk, CV-balk, paneel, PCB's; CV-balk ↔ paneel, PCB's, IO-print,
  achterstuk, jackprint; achterstuk ↔ IO-print; ook met paneel + PCB's 8 mm omhoog geschoven: alles leeg.
- Jackprint: gaten uit `case/cv_layout.json` (dezelfde bron als `cvjack/build_cvjack.py`), plaat 2,0 mm zoals de FR4-strook,
  SMD's en J17 onderop (balk open aan de onderkant).
- IO-print: palen en uitsparingen uit `case/rear_layout.json` (dezelfde bron als `io/build_io.py`); wand-binnenkant op
  printrand + 0,5 mm, wand 2 mm in de connectorstrook (zoals de kastplaat): USB-C gelijk, DIN volledig, wipschakelaar klikt.
- Geprinte gaten +0,2 tot +0,4 mm ruimer dan de FR4-/aluminiummaten.

- Kaplijst (2026-12-23): profiel lip 3 mm voor (4,8 mm over de paneelrand), bovenplaat 3 mm, pootje 3 mm achter de
  switchplaat (2,9 mm diep, 2,5 mm boven de PCB-bovenrand), speling 0,2 mm rondom. Botsingen leeg met paneel, PCB's,
  wangen, rail en CV-balk, ook 10 mm opgetild (bij het plaatsen); test gecontroleerd met een opzettelijke overlap.
- Railip 8 mm bedekte het logo onderaan het geprinte paneel: logo in de PLA-versie naar rechtsboven (boven OLED 4).

## Nog te controleren bij het passen

- Zwaluwstaartspeling (0,15 mm per kant) en paneelsleuf: eerst plaat 1 printen.
- Onderdelen op de achterkant van de PCB's vlak onder de bovenrand zitten niet in het model: kijk of de voorrib van de
  CV-balk vrij blijft.
- Hoogte van de jacks (afstandsbus 10,5 mm stond in het kastontwerp nog als VERIFY; tot ~13 mm past in de balk).
- Antislipvoetjes onder de wangen helpen tegen schuiven op een gladde tafel.
- Kaplijst: of het pootje achter de switchplaat vrij blijft van OLED-headers / onderdelen bovenaan de PCB's (die zitten
  niet in het model). Zo niet: pootje inkorten met een mes, de lip voor doet het meeste werk.
