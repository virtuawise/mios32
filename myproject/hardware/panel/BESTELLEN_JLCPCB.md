# Frontpaneel bestellen bij JLCPCB (2026-12-27)

Upload: `octopus_frontpaneel_jlcpcb.zip` (gerbers + boorbestand van `front.kicad_pcb`, gemaakt met `build_panel.py`,
gecontroleerd met `verify_panel.py`: OK, DRC 0 fouten). Opnieuw maken: KiCad-Python `build_panel.py`, daarna
`kicad-cli pcb export gerbers` / `export drill` (zie de commando's in de commit) en zippen.

| Optie | Kies |
|---|---|
| Base material | FR-4 |
| Layers | 2 |
| Dimensions | 478,7 x 148,4 mm (komt uit de gerbers) |
| PCB Thickness | **1,6 mm** (past in de sleuven van 1,85 mm van kast v2) |
| PCB Color | **Black** (als **Matte Black** te kiezen is: die) |
| Silkscreen | **White** |
| Surface Finish | HASL lead free (er zit geen koper op het paneel, dus maakt niet uit) |
| Remove Order Number | **Specify a location / Remove** (anders drukt JLC een nummer op de voorkant) |
| Overig | standaard laten |

Wat erop staat: alle toets-, encoder-, OLED- (80 x 24) en LED-uitsparingen zoals het geprinte paneel; witte opdruk in
Avenir Next Condensed op dezelfde plekken en maten als het geprinte PLA-paneel (labels kleine toetsen, functierij,
BEAT, transportsymbolen, logo OCTOPUS SEQUENCER rechtsboven); geen SELECT MODE; geen koper; geen afstandsbusjes meer
(de stapelschroeven gaan in de lichtplaat, het paneel zit onder de lippen van de kast).
De render (`render_front.png`) is groen: dat is alleen de standaardkleur van de KiCad-render, de echte kleur kies je bij JLC.

# CV-plaat bestellen bij JLCPCB (kast v2, 2026-12-28)

Upload: `octopus_cvplaat_jlcpcb.zip` (van `cvplate.kicad_pcb`, gemaakt met `build_cvplate.py` uit het kastmodel; DRC 0 fouten).
Eén stuk, 376,1 x 35,0 mm: 16 jackgaten Ø6,2, 16 LED-gaten Ø3,1, 8 sleufjes 4,6 x 4,2 voor de uni/bi-schakelaars,
witte labels CV 1 / GATE 1 ... achter elke jack. Geen nokjes, geen schroeven: de jackmoertjes klemmen hem op het jackboard
(dat met 5 x M3 x 8 van onder aan de kast zit).

| Optie | Kies |
|---|---|
| Base material / Layers | FR-4, 2 |
| PCB Thickness | **2,0 mm** (gelijk met de bovenkant van de kast: de sponning is 2,0 diep; 1,6 kan ook, ligt dan 0,4 lager) |
| PCB Color / Silkscreen | **Black** (Matte Black als dat kan) / **White** |
| Remove Order Number | ja |
