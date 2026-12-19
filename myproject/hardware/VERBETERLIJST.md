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
