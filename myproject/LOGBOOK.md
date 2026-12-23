# Logbook (branch `four-screens-usb`)

Goal: SEQ V4+ with 4 x SSD1322 (256x64) instead of two 2x40 LCDs; develop and test in software first.

- Fork created (virtuawise/mios32), branch `four-screens-usb`; toolchain installed without sudo; unchanged SEQ V4 builds.
- Drawing layer `oled_gui` (host-testable) and virtual panel page `/oled`.
- Firmware streams the OLED content to the panel over USB-MIDI (SysEx `09 05`, later `09 06`, now `09 07`: per 64x64 cell, 4-bit, run-length encoded).
- `tools/mios32_flash.py`: flashing from Python (bootloader window is ~2 s, so the first block is resent until acknowledged).
- Views: step view with pitch/length/velocity/probability/delay, glide as a symbol, parameter-layer views (length, probability, delay, roll, ...), track overview (Mute page), mixer, dashboard (BPM/Pattern/Song/Save).
- Step cell redesigned as a "box" (Elektron style): big value, length bar, three small boxes below (velocity number / glide / roll-skip-probability); mute = dimming + hatching + M badge.
- Text pages (Mode, Direction, Divider, ...) show the LCD text enlarged; the Event page has merged boxes.
- **Event page (menu -> Event) has its own layout and its own encoder/button/LED mapping** (`seq_ui_trkevnt.c`: `Encoder_HandlerMap`, table `evt_map`), with an INIT hold progress bar.
- Event page drum variant (layers A/B, drum, note, velocity N/A); BEAT LED and menu-button LED on the panel.
- **Timing page**: the Divider, Length and Direction pages share one layout and mapping (`seq_ui_timing.c`): LENGTH, LOOP, length PRESETS | TIMEBASE presets, DIVIDER (raw, button = triplet), SYNC BAR, MANUAL | DIRECTION, FORWARD, JUMP BACK | REPLAY, REPEAT, SKIP, INTERVAL. Datawheel and Up/Down change the last touched column.
- Labels and headers in the normal 6x8 font; the panel page draws the OLEDs 4x oversampled (pixelated downscaling dropped pixel rows).
- **Mode page**: MODE as 4 chips (turn/press = choose), BUS, NOTE first/last, HOLD, SORT, RESTART, STEP TRG, FORCE TO SCALE, SUSTAIN, info box with a short explanation of the last touched item (`seq_ui_trkmode.c`).
- Divider, Length and Direction each have their own page again (one shared Timing screen for three menu buttons was confusing); columns follow the GP layout of the original pages (GP1 = track, GP9-16 = presets/timebase, GP2-8 = directions).
- GP LEDs on menu pages only light the menu button of the page; boxed pages follow fixed UI rules (`oled_gui/DESIGN.md`).
- **All menu pages in boxes**: generic column page (`og2_page_t`, `OG2_RenderPageCell`: value, toggle, choice, action, text, graph, meter, keyboard). Transpose (own mapping: octave, semitone, keyboard, scale steps), Groove (with delay curve), Trigger assign, Morph (meter), Manual, FX menu: fill functions in the page sources. FX sub-pages (Echo, Humanize, Robotize, Limit, LFO, Duplicate, Loop, Scale) from a table in `seq_oled.c` (GP columns + label, value read from the LCD). MIDI page: sections left, settings right (selection from the page's own LED pattern). Pages without a description (SysEx, Options, ...) use the LCD box view in the same style.
- SysEx, Mixer, Mute (level meters, MUTE boxes, layer view while MUTE is held), Pattern (per group: category + pattern, pending switch) and Song (LCD columns + mode, position, playing patterns) as column pages; per-cell change detection for column pages.
- **Every page in the box style**: Menu, Utility, Save, BPM, Options, Info, Disk, Track Instrument, Euclid, MIDI monitor, Live Play (message) got their own description; all other pages and dialogs go through a generic LCD converter (columns joined only where a word crosses a border, a row of GP buttons under one title becomes a ROW box, blinking value = selection, stable copy of LCD row 2). Old views (tiles, dashboard, plain text) removed (RAM). Walk-through script over all 42 pages of the Page Menu.
- Virtual panel in midiphy style: 16 track buttons (selection views as on midiphy), push encoders, Copy/Paste/Clear/Move/Scroll/Undo/Live/Record/Phrase/Loop/Bookmark/Trg Sel/Ins Sel/Follow via new remote keyboard notes; track button LEDs via SysEx 09 0A. SD card config files backed up.
- Next (small points): Transpose, Generate, FX, Live/Manual, Global pages (see `oled_gui/UI_ANALYSIS.md`); real SSD1322 driver hookup.

## 2026-11-23 – hardware and firmware for the real panel
- Column PCB routed (GND planes both layers, stitching, no ground loops), left PCB built + routed (interface to the core,
  small keys, transport, datawheel), both verified pad by pad against the datasheets (`hardware/route.sh <board>`).
- Newhaven datasheet: use jumper option #1 (boost converter from 5 V on pin 3) – 3.3 V only for the logic.
- Firmware: `seq_oled_hw.c` (4 x SSD1322 on J15, host-tested with an emulator), `seq_rgbled.c` (SK6812 chain), new hwcfg
  keywords, `hardware/MBSEQ_HW.V4` for the new panel. Off by default – the current Wilba unit is unchanged (flashed, checked).

## 2026-12-21 – knobs v3: 30 mm datawheel with a flared skirt, ring top back on the encoder knobs
- Datawheel 35 -> 30 mm body (14 mm high, 44 grooves above the skirt) with a flared skirt at the bottom: 1 mm straight lip
  of 35 mm, flaring in to the body over 3 mm (`DWs`, `HS` in knoppen.sc), 0.4 mm chamfer on the bed edge; tentacle redrawn
  for 30 mm (gen_tentakel.py DW = 30). Footprint stays 35 mm, so case/panels only changed comments.
- Encoder knobs: tentacle swirl replaced by the old sucker ring again (0.5 mm groove r 2.2-3.2 + 2 mm centre dimple).
- Bore 6.10 / flat 4.55 confirmed on the real EC11 shafts: goes on just tight enough - keep it.
- Lower datawheel rejected: the knob already covers the whole 12.9 mm shaft (2.1 mm above the bore); lower needs a
  shortened shaft, which the user does not want.

## 2026-12-21 – GP encoder push, step numbers, length display
- **GP encoder push** (Edit page, step view): a short click (released within 400 ms without turning) sets the step back to the
  default of the selected layer (`SEQ_PAR_InitValueGet`: note C-3, velocity 100, length 75 %, ...); the gate is kept. Push +
  turn = coarse steps: notes one octave, length 10 % of the shown value, other layers 10. Other pages: push = FAST as before.
- Step boxes show the real step number of the step view (17-32 etc.).
- Length shown as the real gate (value+1 of 96 ticks), rounded: 73/74/75 % instead of 73 -> 75 (OLED boxes and LCD text).
- `tools/oled_walk.py`: `d:BUTTON` / `u:BUTTON` hold and release a button (e.g. push + turn).
