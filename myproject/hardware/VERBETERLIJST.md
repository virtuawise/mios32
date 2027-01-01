# Verbeterlijst voor een eventuele volgende MIDIbox

Punten die in deze bouw (4-OLED SEQ V4+) opvielen en bij een volgende revisie anders moeten.

## Column PCB / frontpaneel

### Encoders te dicht op de GP-toetsen (2026-12-17)
- Nu: encoder-as op `Y_ENC` 51.22 mm, GP-rij op `Y_GP` 68.12 mm (`column/build_column.py`) = **16.9 mm hart op hart**,
  recht boven elkaar. De andere toetsrijen staan 24 mm uit elkaar.
- Een DSA-cap is aan de voet ~18 mm, dus de cap-rand zit maar ~7.9 mm van de encoder-as. Knop (op het frontpaneel,
  11.6 mm boven het PCB) en cap-voet zitten op dezelfde hoogte.
- Vrije ruimte knop-cap: knop 10.4 mm (virtueel paneel) ~2.7 mm, 12 mm ~1.9 mm, 14 mm ~0.9 mm, 15 mm ~0.4 mm.
  Bij het draaien zitten de vingers vlak boven de GP-toets.
- **Volgende keer:** encoders 3-5 mm hoger (hart op hart >= 20 mm, liefst ~22 mm), zodat er met een 12-15 mm knop
  minstens 3-4 mm vrij is. Daarvoor moet de OLED/encoder-zone opnieuw ingedeeld worden (OLED zit er direct boven),
  of de column-PCB wordt iets hoger.
- Voor deze bouw: smalle (<= 12 mm), hoge knoppen (13-15 mm hoog, as steekt 12.9 mm boven het paneel), geen knoppen
  van 15 mm of breder.

### Overal bij kunnen als de OLED (en de toetsen) gesoldeerd zijn (2026-12-17)
- Nu: na het solderen van de OLED en de toetsen is de voorkant niet meer bereikbaar. De LED-data-fix op het Left PCB
  (eerste batch) kon daarom niet via R40 / D1-D5 aan de voorkant, maar alleen via de LED_IN-via op de achterkant.
  Meten op de voorkant (datasignaal, 5 V) gaat ook niet meer.
- **Volgende keer:**
  - Alle meetpunten en mogelijke reparatiepunten op de **achterkant**, als duidelijke testpads met opdruk:
    LED_IN / LED-data per board, 5 V (VLED), 3.3 V, GND, OLED-voeding, SRIO-signalen (SC, RC, SI/SO).
  - Jumpers en kiesweerstanden (zoals R14/R15 op de OLED, R40) bereikbaar na montage, of vervangen door een
    soldeerjumper op de achterkant.
  - Geen onderdelen die je later nog nodig kunt hebben onder de OLED of onder de toetsen.
  - Bij het ontwerp een bouwvolgorde-check: "wat kan ik nog bereiken na stap X" (OLED, toetsen, LED-board, plaat).

### Connectoren die vast blijven zitten (2026-12-24)
- Nu: kale pinheaders (2,54 mm) op alle modules. Dupont-stekkers zitten te los, Molex-behuizingen op kale pinnen ook (de
  vergrendeling mist). Losse kabels gaven al storingen (LED-ketting board 2-4 deed het pas weer na wiebelen aan J1/J2).
- **Volgende keer:**
  - 2-rijig (core J8/J9 2x5, J15 2x8, module-kabels): **shrouded box headers** (met codering, liefst met
    vergrendelhendels) + IDC-flatcable. Zelfde 2,54 mm-gaten, dus ook nu nog uit te wisselen.
  - 1-rijig (LED-kabels 3-polig, voeding): **Molex KK 254** printheaders met frictieslot (bv. 22-27-2031 voor 3 pins) +
    KK-behuizing (22-01-3037) met krimpcontacten (08-50-0114). Zelfde 2,54 mm-raster, past in de huidige gaten.
  - In KiCad de footprints van deze connectoren gebruiken (met de codering en de ruimte voor de vergrendeling).

## Geprinte kast (gevonden 2026-12-27)
- **Haaksleuf achter heeft geen bodem:** de sleuf onder het achterblok (switchplaat-haak en de tong van lichtplaat v3) heeft
  alleen in de laatste ~1 mm materiaal eronder (de schuine onderkant van het achterblok); verder hangt alles vrij. De haak/tong
  houdt het bovendeel daardoor wel omlaag, maar draagt niets. Bij een nieuwe romp: een doorlopende steunrand onder de sleuf
  (2-3 mm breed, tot 0,2 mm onder de tong), dan rust de achterkant van het bovendeel over de hele breedte op de kast.
- **Achterrand paneel ligt maar ~2 mm op de richel** (achterblok, lokaal y 146,4-148,4) met 0,2 mm speling onder de lip: een
  bredere richel (4-5 mm) en de sleuf precies op paneeldikte (of een vilt-/schuimstrookje) maakt het vaster en rammelvrij.
- (2026-12-31) Kolomprint J5/J6 en LED-bordjes J1-J3 (3-polig, nu 2,54-headers + Dupont, onwerkbaar bij het monteren): volgende batch JST XH 2,5 (B3B-XH-A) footprint met polarisatie in de zeefdruk; bestaande gaten 1,0 passen XH al.
- (2027-01-01) Linker print: `left_ledbord/` (+ `fab/left_ledbord.zip`) is ALLEEN voor deze bouw (eerste batch + J6.2 = LED_IN naar
  het LED-bordje). Volgende versie verder met de gewone `left/`: SK6812's op de print zelf, aan de achterkant (reverse mount).
