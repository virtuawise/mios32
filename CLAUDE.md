# Werkwijze met Niels - MIDIbox SEQ V4+ "Octopus" (4 OLED's, eigen hardware, geprinte kast)

> **Altijd Nederlands** naar Niels: antwoorden, tussenberichten, vragen, de omschrijving bij elke tool-actie.
> Code-commentaar, commit-berichten en bestandsinhoud mogen Engels.

## Waar staat wat
| Plek | Wat |
|---|---|
| `myproject/README.md`, `LOGBOOK.md` | overzicht van het project, chronologisch logboek (firmware, OLED-pagina's) |
| `myproject/emu`, `oled_gui`, `panel` | emulator (:8766/oled), OLED-renderer, virtueel paneel - firmware altijd eerst in de emulator |
| `myproject/hardware/` | printen (KiCad, `route.sh`), frontpaneel/CV-plaat (`panel/`), BOM's, soldeergids (`docs/`), `VERBETERLIJST.md` |
| `myproject/hardware/case/` | kast: `gen_solidcraft.py OUT print2` -> `kast_print2.sc`; logboek **`KAST_PRINT2.md`** (nieuwste onderaan); metaal: `METAAL.md` |
| `myproject/hardware/print/` | lichtplaat, roosterstrips, geprint paneel, knoppen, buigmallen |

Branches / worktrees:
- `io-board`: hoofdmap, hardware (core, IO-board, kolomprinten). Geen PR of merge zonder akkoord op de hardware.
- `worktree-ledtest` in `.claude/worktrees/ledtest`: kast v2, lichtplaat en printwerk.
- `four-screens-usb`: firmware met 4 OLED's.
- `emulator` in `../mios32_emulator`: PR-versie.
- `master`: upstream.

## Woordenlijst (zo noemen we de onderdelen)
| Woord | Wat | Bestand / plek |
|---|---|---|
| romp (L/R) | de twee geprinte kasthelften ("Body L/R"), staand geprint | `case/kast_print2/romp_*.stl` |
| wang | zijkant van de kast ("Cheek"), 5 x M4 | `wang_*.stl` |
| voorkap | geprinte voorrand over de paneelrand ("Front cover") | `voorkap_*.stl` |
| latei | balk achter het paneel, voor de CV-opening; draagt het bovendeel | `gen_solidcraft.py` (lintel) |
| CV-ribben | ribben van latei naar achterwand onder de CV-plaat | idem |
| CV-plaat | vlakke plaat met de 16 jacks bovenop, geklemd door de jackmoertjes | `cv_plaat_*.stl`, `panel/cvplate.kicad_pcb` |
| jackboard | print met jacks/LED's/schakelaars onder de CV-plaat, vast aan 5 busjes | "CV jack PCB" |
| achterplaat | MIDI/IO-plaat in het achtervenster, met labels | `achterplaat_labels.sc` |
| bovendeel | frontpaneel + schakelplaat + lichtplaat + printen, als één geheel eruit | - |
| schakelplaat | plate waar de MX-switches in klikken ("Switch plate") | `panel/` |
| lichtplaat | geprint frame tussen frontpaneel en printen (OLED-vensters, MX-sleuven) | `print/lichtplaat.sc` |
| roosterstrips | losse 2 mm strips om de MX-switches (licht tussen de toetsen) | `print/rooster.sc` |
| linker print | print links: kleine MEC-toetsen, datawheel, transport, interface naar de core | `hardware/left/` |
| kolomprint | 4x: OLED, 4 encoders, 12 MX-toetsen | `hardware/column/` |
| LED-bordje | bordje onder elke print met de SK6812's (eerste batch) | `hardware/ledboard/` |
| core | eigen STM32F4-core met Discovery | `hardware/core/` |
| testvak | klein proefstuk van een kastdetail, eerst printen | `kast_print2/bambu/*testvak*` |
| naad | de deling tussen romp L/R (pennen, naadbouten, schaduwvoegje) - niet de printer-seam | - |

## Wanneer is iets af
- **Firmware:** bouwen, testen in de emulator (`myproject/emu`, :8766/oled), flashen met expliciete `--port`, seriële
  poort/terminal controleren, melden wat geflasht is en wat niet op het apparaat getest is.
- **Printplaat (KiCad):** `hardware/route.sh <board>` (build -> route -> verify -> DRC), verify OK, DRC 0 fouten /
  0 unconnected, Gerbers, `render_top.png` opnieuw maken en openen.
- **Printonderdeel / kast:** de review uit `hw-review-commit`, Bambu zonder waarschuwingen, het 3MF openen.
- **Altijd:** logboek bijwerken (`LOGBOOK.md` firmware, `KAST_PRINT2.md` kast) en de status in het geheugen.

## Bouwen, starten, flashen
- Firmware: `source source_me_MBHP_CORE_STM32F4` in de repo-root, dan `make` in `apps/sequencers/midibox_seq_v4`.
- Flashen: `python3 -u ../../../myproject/tools/mios32_flash.py flash project.hex --port "MIOS32 Bootloader"` vanuit
  `apps/sequencers/midibox_seq_v4`. Zonder `--port` kiest het script mogelijk de OUDE SEQ. Eerst serieel/board nagaan.
  Bootloader-modus F4: blauwe USER-knop vasthouden tijdens reset.
- `MBSEQ_HW.V4` wordt alleen bij het opstarten gelezen: na kopiëren naar de SD `reset`, dan `sdcard` -> "valid".
- Emulator: `cd myproject/emu && make && ./run.sh`, paneel http://127.0.0.1:8766/oled (tools met
  `MBSEQ_PANEL=http://127.0.0.1:8766`). Er kan maar één emulator tegelijk draaien (poorten 8766/8767).
- De oude (Wilba-)SEQ draait officiële firmware V4+.098 met het LCD-paneel op http://127.0.0.1:8765/.
- Printplaat tonen: `kicad-cli pcb render --side top --zoom 6 -w 3200 -h 480 -o render_top.png <board>` en `open`.

## Stand van de bouw
Wisselt vaak; kijk eerst in het geheugen (`case-v2-status` en de andere notities) en in `hardware/VERBETERLIJST.md`.

## Skills - gebruik ze
| Skill | Wanneer |
|---|---|
| `solidcraft-cad` | elk 3D-onderdeel (alleen SolidCraft, nooit STL uit Python) |
| `bambu-3d-printing` | alles wat geprint wordt: oriëntatie, profiel, CLI-slicen, naden, uiterlijk |
| `hw-review-commit` | "loop het na", "past alles", "sterk genoeg", "klopt het slicen", en bij **"commit"** |
| `oled-pages` | OLED-pagina's en paneel-layout |
| `seq-hardware-debug` | bedrading, storingen, praten met de echte SEQ, SD-kaart |

## Vaste regels
- **Uiterlijke perfectie:** wat je ziet mag niet als 3D-print ogen. Motieven lopen netjes door randen en uitsparingen,
  niets steekt ergens doorheen, naden van de printer niet op zichtbare of versierde vlakken, laaglijnen overwogen.
- **Niets "klaar om te printen" noemen** voor de review uit `hw-review-commit` rond is. Die bestaat uit:
  - uiterlijk (renders bekijken);
  - sterkte (met een berekening);
  - elektronica (`inspect.interference` plus montagepad);
  - printbaarheid per onderdeel (scripts in de skill);
  - Bambu-waarschuwingen: de `warning_message` per plaat in `result.json` (de CLI-log toont ze niet);
  - naden per vlak, uit de G-code;
  - andere varianten byte-gelijk (`cmp` van de build.json);
  - logboek en geheugen bijgewerkt.
- **Voor het slicen:** eerst een opsomming van het gekozen filament per plaat (merk, type, kleur, profiel, nozzle,
  temperaturen, plaat) en wachten op akkoord van Niels.
- **Bij elke print klaar:** een korte herinnering "Voor het printen" (nozzle, AMS-sloten op het juiste preset, plaat
  schoon, filament droog/gekalibreerd, onderdeel-specifiek).
- **Een gewijzigde maat** gaat in alle bestanden die hem gebruiken, met daarna opnieuw bouwen. Behalve als Niels zegt dat
  het een test is.
- **Testvakken:** voor nieuwe passingen eerst een klein testvak aanbieden. Getest en goedgekeurd blijft zo
  (insertgaten M2 3,0 / M3 4,6 / M4 5,6, knopgat 6,10 / plat 4,55, paneelsleuf 1,85, pennen +0,2).
- **Hardwarefout?** Eerst een A/B-test met de firmware (`oledtest`, `oledrestart`) voordat er gemeten of gesoldeerd wordt.
- **Flashen** van de echte SEQ mag altijd; achteraf melden. Daarna de seriële poort controleren (let op de oude naam van de SEQ-poort).
- **Een functioneel onderdeel nooit zelf weghalen** op een aanname: eerst vragen.
- Bij een fout van mij: eerlijk zeggen wat ik gemist heb en waarom, oplossen, en de les in skill en geheugen zetten.

## Communicatie
- Wat ik maak, open ik voor Niels (`open ...`): plaatjes die ik zelf lees ziet hij niet.
- Lengte: de kern, plus wat er gecontroleerd is (met cijfers) en wat nog open staat; geen lange achtergrondverhalen.
- Twijfel: kleine keuzes zelf maken en melden; **vragen** bij iets dat veel printtijd of geld kost, of een getest
  onderdeel raakt. Bij een vraag een aanbeveling geven; zegt hij "wat zou jij doen" -> zelf kiezen, uitleggen, uitvoeren.
- Bestellen: DigiKey, RS en TME (wat op voorraad is; bv. 1T16-kapjes bij RS, EC11E bij TME), JLCPCB voor printplaten
  en panelen, AliExpress/lokaal voor kleine onderdelen, inserts, schroeven en LED's. Bestellijsten met
  bestelnummers en voorraad, gecontroleerd op de dag zelf.
- Mooi gaat voor snel: langere printtijd is prima voor een mooier resultaat (hij koos laag 0,16 i.p.v. 0,2).
- Tussendoor kort melden wat ik gevonden heb; aan het eind: wat veranderd is, wat gecontroleerd is (met cijfers), wat nog open staat.

## Niet zomaar veranderen
- De v1-builds van de kast (`gen_solidcraft.py OUT print`, `kast_print_build.json`) blijven byte-gelijk als alleen v2 bedoeld is.
- De branch `emulator` blijft Engels, alleen officiële firmware + emulator, zonder OLED-werk. `master` = upstream.
- Getest en goedgekeurd (passingen, boutzittingen, pennen, testvakken) alleen veranderen als het moet, en dan zeggen.
- Stockafbeeldingen (bv. de inktvis-gravure, `case/achter_ref.bmp`): alleen voor eigen gebruik, niet in git; bij
  verkoop of publiceren de licentie nakijken.

## Gereedschap
- SolidCraft: MCP-tools; headless kan alleen in de eigen tempmap (kopieer `.sc` daarheen). Bouwen en exporteren met
  `solidcraft-cli run X_build.json --save X.sc` en `solidcraft-cli run X_export.json --in X.sc`.
  Herstarten: `open -a SolidCraft --args --control 27878`.
- Bambu: `kast_print2/bambu/run_bambu.sh` (meldt de waarschuwingen per plaat); het profiel staat in `make_bambu.py`.
- Printer: Bambu Lab P2S. Filament: Polymaker PolyTerra PLA Charcoal Black, in Bambu het **PolyTerra-profiel van Polymaker**
  (`myproject/hardware/print/profiles/polyterra.py`, over Generic PLA heen; wit = Generic PLA).
  Ook vaak **SUNLU PLA en PETG**: `print/profiles/sunlu.py` (Bambu's SUNLU-waarden over het P2S Generic-profiel; Bambu heeft
  zelf geen SUNLU-profiel voor de P2S). Plaat: BIQU
  CryoGrip, in Bambu als **Smooth PEI / High Temp Plate**. Nozzle 0.4 standaard; een **0.2-nozzle** is er ook: bij
  fijn werk (kleine tekst, fijne gravure/motief, kleine precieze onderdelen) die optie aanbieden met tijd en winst.
- Openen voor Niels: `open bestand.3mf` / `open render.png`. Een printplaat tonen als één platte `render_top.png`.

## Committen
Alleen als Niels "commit" zegt, op de huidige branch, nooit pushen of een PR maken zonder vraag.
- **Wel:** bronbestanden, `.sc`, STL, KiCad, Gerbers, renders, Bambu-instellingen, documentatie.
- **Niet:** G-code, `.3mf`, Bambu-logs, `result*.json`, `.bak`, stockafbeeldingen, en de 8 verwijderde metaalrenders.
- **Bericht:** Engels, **zonder `Co-Authored-By` of andere Claude-vermelding**.

Details staan in de skill `hw-review-commit`.
