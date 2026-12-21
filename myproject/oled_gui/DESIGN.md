# Design ideas for the 4 x OLED (256x64) front panel – MIDIbox SEQ V4+

The SEQ has far more information than two 2x40 character LCDs can show (16 tracks, per step note/velocity/length/probability/delay/roll/glide/accent, chord bus, arp, patterns, song, mixer, 4 groups).
With four graphic screens we can show it as pictures instead of text. Rules: everything as a block, every encoder gets its own parameter name + value, the SSD1322 supports 16 grey levels (use depth, not just on/off).

1. **Step view with several layers at once** (done): value box, length bar, velocity number, glide / roll / skip / probability symbols, mute hatching.
2. **Track overview** (done, Mute page): one tile per track with gate grid, length, play position, mute/solo.
3. **Harmony / chord bus** (todo): piano strip with the sounding notes, chord name, next chord countdown.
4. **Mixer** (done): one box per channel showing the selected mixer page (port, channel, program, volume, pan, ...), data wheel switches page.
5. **Song / pattern chain** and **dashboard** (done as dashboard for BPM/Pattern/Song/Save).
6. **Pop-over on encoder turn** (todo): value shown large above the column for ~1 s.
7. **Own layouts for every page** (in progress): see `UI_ANALYSIS.md`; the Event page is the first one with its own encoder mapping.

Decisions taken with the user: boxes in "Elektron style"; velocity as a number in a small box below the main box; the vertical bar / fill styles were rejected (fill is reserved for mute); the third small box content is still open; all UI text in English.

## UI rules for the boxed pages (Event, Timing, Mode, and every new page)
1. Header per screen: small title top-left with a dotted line.
2. Every box: label top-left in the normal 6x8 font (never the 4x5 small font).
3. Every value: **1x bold, upper case, written out in full, always at the same height** (`VALY`). No 2x values, no per-box size switching.
4. **No bars under values.** The only bar is the INIT hold progress.
5. On / active choice = filled box; last touched = double frame; not applicable = dimmed.
6. Lists (layers A-P, presets, timebase, direction) = chips in one box; one column per option = separate boxes.
7. A box never runs across a screen border; the first item starts at GP1 (own mapping when the original page leaves gaps). See `.claude/skills/oled-pages/SKILL.md`.

## How a page gets its layout
- Hand-made layout + own mapping: Event, Mode, Divider/Length/Direction (`seq_ui_timing.c`), Transpose.
- Column page (`og2_page_t`) filled by the page itself (`SEQ_UI_xxx_OledGet`): Groove, Trigger assign, Morph, Manual, FX menu.
- Column page from a table in `seq_oled.c` (GP column masks + label, value from the LCD): FX sub-pages; MIDI (sections).
- Column page filled in `seq_oled.c` from LCD columns + fixed labels: Track Instrument, Euclid, MIDI monitor, Disk, messages.
- Anything else (and dialogs): generic LCD converter `lcd_generic_fill()` – boxes per GP column, joined where a word crosses a column border; a title over several single-word columns becomes a ROW box (one text above each GP button, marked choice filled); a value that blinks on the LCD is the selection.
- Box types: VALUE, TOGGLE, CHOICE, ACTION, TEXT, GRAPH, METER, KEYS, ROW.

## Overlay: message popup + status tags (2026-12-19)
- `SEQ_UI_Msg` messages (e.g. "Live Recording on", "Loop Mode on", "Hold for 2 seconds") were only written to the old
  2x40 LCD buffer and were invisible on the OLEDs. `OG2_OverlayCell()` now draws them over every page for as long as the
  message lasts (~1 s): black box with a double frame, two bold upper-case lines, centred on the screen where the LCD
  showed it (SD card: screen 1, left-LCD messages: screen 2, right-LCD (`_R`) messages: screen 3).
- Status tags top right on screen 4 (end of the dotted header line), filled = on: **REC** (white, record enabled),
  **LIVE** (live forwarding), **LOOP** (loop mode). In the step view they cover the repeated layer name of step 16 (15).
- State comes from `SEQ_UI_MsgGet()` (seq_ui.c), `seq_record_state`, `seq_record_options.FWD_MIDI`, `seq_core_state.LOOP`;
  the overlay is part of the cell hash in `seq_oled.c`, so a popup appearing/disappearing redraws only the touched cells.

## Screen saver (2026-12-20)
- Same trigger as the original SEQ screen saver (Options page / `ScreenSaverDelay` in MBSEQ_GC.V4, minutes without
  touching a control; terminal `screen_saver` starts it at once). Any button or encoder ends it.
- The first button press / encoder move only ends the screen saver (its release and encoder moves within 300 ms are
  dropped, `APP_ScreenSaverWake()` in `app.c`).
- OLEDs: octopus tentacles (`seq_octo.c`) in a tattoo / lino print style, inverted for the OLED: bright outline, hatching
  along the arm, a row of suckers (ring + centre) on the inner side of the curl, curled tips. 7 arms come in from the top
  or bottom edge, sway slowly and the whole scene drifts 1 px / 2 s over the 4 screens (no burn-in), half grey levels.
  The drawing also runs on behind the bezels (47 px between two screens = 14.2 mm between the active areas, `GAP`),
  and all 16 cells of one pass use the same time, so an arm lines up when it crosses from one screen to the next.
  Top/bottom edges: the base starts fully behind the edge (radius + 4 px), and an arm that has left the screen over the
  top/bottom edge (or never got fully in within a third of its length) ends there - no loose tips poking back in.
  Integer maths and a sine table only (no FPU); ~0.5-0.75 ms per 64x64 cell on the core (estimate from the host timing).
- Key LEDs: tentacles with suckers (`suck_frame()` in `seq_rgbled.c`, approved 2026-12-21): two tentacles take turns
  reaching out (from the transport keys to the right, from the right edge to the left) and pulling back (~21 s). A wave
  runs base -> tip over the 3 rows; the body glows faintly and thins towards the tip; a row of gold suckers (~every 2
  keys, smaller towards the tip) sticks to the flesh and pulses one after another. Panel gold `C_AMBER` only, green
  ratio-locked so faint edges never glow red; 1/4 of RGBLED_BRIGHTNESS (`TENT_DIM`). Tried and rejected: Knight Rider
  amber scanner (does not fit the octopus), deep sea in blue/green (user prefers the warm colours), starry sky with
  shooting stars, loose drifting glowing patches.
