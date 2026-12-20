// $Id$
/*
 * SK6812 key LEDs (see seq_rgbled.h). The SEQ logic keeps switching its LEDs as usual: in MBSEQ_HW.V4 the LEDs of the big
 * keys are assigned to DOUT shift registers that do not exist physically (above the 2 real DOUT registers of the left PCB).
 * This module reads those virtual DOUT bits back and shows them on the RGB chain in the panel palette.
 *
 * Chain order (hardware/README.md): left PCB D1..D5 = Rew, Fwd, Stop, Play, Pause; then column 1..4, each 12 LEDs:
 * GP 1-4, select 1-4, function key 1-4 of that column.
 * Palette (front panel rules): amber #FFB547 = active/selection, warm white #FFF0DA = current track / play position /
 * menu key, sage green #9FD89A = play. These are the colours as SEEN; the LED drive values are calibrated by eye
 * through the smoked keycaps with 'ledtest' (amber = 0xFF6000 at brightness 16). Own extension (branch four-screens-usb).
 */
#include <mios32.h>
#include <ws2812.h>
#include "seq_rgbled.h"
#include "seq_hwcfg.h"
#include "seq_led.h"
#include "seq_lcd_logo.h"

extern void SEQ_UI_SelLedsGet(u16 *green, u16 *red);

#define RGB_NUM_LEDS  (5 + 4*12)
#define RGB_PERIOD_MS 20

static u8 enabled = 0;
static u8 bright = 64;
static u32 ctr = 0;
static s16 test_bright = -1;   // >= 0: terminal 'ledtest' active, the handler leaves the LEDs alone

typedef struct { u8 r, g, b; } rgb_t;
static const rgb_t C_OFF = {0x00, 0x00, 0x00};
static const rgb_t C_AMBER = {0xff, 0x60, 0x00};   // LED drive value: looks like panel amber #FFB547 through the smoke caps (ledtest, 2026-12-12)
static const rgb_t C_WHITE = {0xff, 0xf0, 0xda};
static const rgb_t C_GREEN = {0x00, 0xff, 0x40};   // LED drive value for sage green: 0x9fd89a looked white through the smoke caps; 0x00a020 raw was right (ledset, 2026-12-19)

static void set(int led, rgb_t c)
{
  WS2812_LED_SetRGB(led, 0, ((u16)c.r * bright) >> 8);
  WS2812_LED_SetRGB(led, 1, ((u16)c.g * bright) >> 8);
  WS2812_LED_SetRGB(led, 2, ((u16)c.b * bright) >> 8);
}

// state of a LED that the SEQ drives on a (virtual) DOUT pin; "0 0" in the hwcfg gives 0xfff8 = not assigned
static u8 pin_on(u16 pin)
{
  return (pin < 8*MIOS32_SRIO_NUM_SR) ? (MIOS32_DOUT_PinGet(pin) ? 1 : 0) : 0;
}

s32 SEQ_RGBLED_Init(u8 brightness)
{
  bright = brightness ? brightness : 1;
  if( WS2812_Init(0) < 0 )
    return -1;
  enabled = 1;
  return 0;
}

// terminal hardware test: all LEDs of the chain in one colour (0xRRGGBB) at an absolute brightness (0..255, not
// scaled by RGBLED_BRIGHTNESS); rgb = SEQ_RGBLED_TEST_PATTERN gives red, green, blue, white repeating along the chain
// (checks the colour order). brightness < 0 ends the test and the SEQ drives the LEDs again.
// The ws2812 DMA runs circular, so the buffer is sent continuously without the handler.
s32 SEQ_RGBLED_Test(s16 brightness, u32 rgb)
{
  if( !enabled && SEQ_RGBLED_Init(bright) < 0 )
    return -1;
  test_bright = brightness;
  if( brightness < 0 )
    return 0;
  static const u32 pattern[4] = { 0xff0000, 0x00ff00, 0x0000ff, 0xffffff };
  int i;
  for(i=0; i<RGB_NUM_LEDS; ++i) {
    u32 c = (rgb == SEQ_RGBLED_TEST_PATTERN) ? pattern[i % 4] : rgb;
    WS2812_LED_SetRGB(i, 0, (((c >> 16) & 0xff) * brightness) / 255);
    WS2812_LED_SetRGB(i, 1, (((c >>  8) & 0xff) * brightness) / 255);
    WS2812_LED_SetRGB(i, 2, (( c        & 0xff) * brightness) / 255);
  }
  return 0;
}

// terminal 'ledset': raw colours 0xRRGGBB (no brightness scaling) for n LEDs from 'first' on, so the host can play
// per-LED animations; like 'ledtest' the SEQ stops driving the LEDs until 'ledtest off'
s32 SEQ_RGBLED_Set(int first, const u32 *rgb, int n)
{
  if( !enabled && SEQ_RGBLED_Init(bright) < 0 )
    return -1;
  test_bright = 255;
  int i;
  for(i=0; i<n && first+i < RGB_NUM_LEDS; ++i) {
    if( first + i < 0 )
      continue;
    WS2812_LED_SetRGB(first+i, 0, (rgb[i] >> 16) & 0xff);
    WS2812_LED_SetRGB(first+i, 1, (rgb[i] >>  8) & 0xff);
    WS2812_LED_SetRGB(first+i, 2,  rgb[i]        & 0xff);
  }
  return 0;
}

/////////////////////////////////////////////////////////////////////////////
// Screen saver (same trigger as the LCD/OLED screen saver: "ScreenSaverDelay" minutes without touching a control):
// starry sky, to go with the octopus on the OLEDs. Single keys twinkle in the panel amber (the SEQ's own key colour) (slow fade in/out at random places,
// ~10 at a time), and every 3-8 s an amber shooting star falls diagonally from the GP row over the select row to the
// function row with a fading tail. Quarter of the normal brightness to spare the LEDs.
// (Tried and rejected on 2026-12-20: Knight Rider amber scanner, deep sea in blue/green.)
/////////////////////////////////////////////////////////////////////////////
#define SKY_DIM    4                       // brightness = normal (hwcfg RGBLED_BRIGHTNESS) / SKY_DIM
#define SKY_N      (5 + 48)                // transport LEDs 0-4, then the key LEDs

static u32 sky_seed = 0x2545f491;
static u32 sky_rnd(void) { sky_seed = sky_seed * 1103515245u + 12345u; return sky_seed >> 16; }

static int key_led(int x, int r) { return 5 + 12*(x / 4) + 4*r + (x % 4); }   // column 0-15, row 0 GP / 1 sel / 2 fn

static void sky_frame(void)
{
  static u8 st_ph[SKY_N];                  // star phase: 0 = dark, 1..255 = rising and falling once
  static u8 st_max[SKY_N];                 // peak level of this star
  static u8 st_spd[SKY_N];
  static u8 trail[SKY_N];                  // shooting star level per LED (fading tail)
  static u16 wait = 150;                   // frames until the next shooting star
  static s16 sh_pos = -1;                  // shooting star: position in 1/8 row (0..24), -1 = none
  static s8 sh_x, sh_dir;
  int i;

  // twinkling stars: start at random, fade in and out over 2.5-5 s
  for(i=0; i<SKY_N; ++i) {
    if( st_ph[i] ) {
      u16 n = st_ph[i] + st_spd[i];
      st_ph[i] = (n > 255) ? 0 : n;
    } else if( (sky_rnd() % 900) == 0 ) {
      st_ph[i] = 1;
      st_max[i] = 70 + sky_rnd() % 186;
      st_spd[i] = 1 + sky_rnd() % 2;
    }
  }

  // shooting star: falls one row per 6 frames, moves one column sideways per row
  for(i=0; i<SKY_N; ++i)
    trail[i] = ((u16)trail[i] * 205) >> 8;  // ~0.8 per 20 ms
  if( sh_pos < 0 ) {
    if( wait ) --wait;
    else {
      sh_pos = 0; sh_dir = (sky_rnd() & 1) ? 1 : -1;
      sh_x = (sh_dir > 0) ? sky_rnd() % 13 : 3 + sky_rnd() % 13;
      wait = 150 + sky_rnd() % 250;        // 3..8 s
    }
  } else {
    int r = sh_pos / 6;
    if( r > 2 ) sh_pos = -1;
    else {
      int x = sh_x + sh_dir * r;
      if( x >= 0 && x < 16 ) trail[key_led(x, r)] = 255;
      ++sh_pos;
    }
  }

  u8 b = bright / SKY_DIM;
  if( !b ) b = 1;
  for(i=0; i<SKY_N; ++i) {
    u32 sv = 0;
    if( st_ph[i] ) {
      u32 tri = (st_ph[i] < 128) ? st_ph[i] * 2 : (255 - st_ph[i]) * 2;      // 0..254..0
      sv = (tri * tri / 255) * st_max[i] / 255;
    }
    u32 tv = ((u32)trail[i] * trail[i]) / 255;
    u32 rr = (C_AMBER.r * (sv + tv)) / 255;
    u32 gg = (C_AMBER.g * (sv + tv)) / 255;
    u32 bb = (C_AMBER.b * (sv + tv)) / 255;
    if( rr > 255 ) rr = 255;
    if( gg > 255 ) gg = 255;
    if( bb > 255 ) bb = 255;
    WS2812_LED_SetRGB(i, 0, (rr * b) >> 8);
    WS2812_LED_SetRGB(i, 1, (gg * b) >> 8);
    WS2812_LED_SetRGB(i, 2, (bb * b) >> 8);
  }
}

s32 SEQ_RGBLED_Handler(void)
{
  if( !enabled || test_bright >= 0 || (++ctr % RGB_PERIOD_MS) != 0 )
    return 0;

  if( SEQ_LCD_LOGO_ScreenSaver_IsActive() ) {
    sky_frame();
    return 0;
  }

  // transport (left PCB)
  const u16 tr[5] = { seq_hwcfg_led.rew, seq_hwcfg_led.fwd, seq_hwcfg_led.stop, seq_hwcfg_led.play, seq_hwcfg_led.pause };
  int i;
  for(i=0; i<5; ++i)
    set(i, pin_on(tr[i]) ? (i == 3 ? C_GREEN : C_WHITE) : C_OFF);

  // GP keys: green layer of the SEQ = active (amber), red layer = position marker (warm white)
  u16 gp_g = 0, gp_r = 0;
  if( seq_hwcfg_led.gp_dout_l_sr )  gp_g |= SEQ_LED_SRGet(seq_hwcfg_led.gp_dout_l_sr-1);
  if( seq_hwcfg_led.gp_dout_r_sr )  gp_g |= SEQ_LED_SRGet(seq_hwcfg_led.gp_dout_r_sr-1) << 8;
  if( seq_hwcfg_led.gp_dout_l2_sr ) gp_r |= SEQ_LED_SRGet(seq_hwcfg_led.gp_dout_l2_sr-1);
  if( seq_hwcfg_led.gp_dout_r2_sr ) gp_r |= SEQ_LED_SRGet(seq_hwcfg_led.gp_dout_r2_sr-1) << 8;

  // select keys: as the virtual panel (green = group/selection amber, red = current track warm white)
  u16 sel_g = 0, sel_r = 0;
  SEQ_UI_SelLedsGet(&sel_g, &sel_r);

  // function row Copy..Utility (hwcfg order of the panel)
  const u16 fn[16] = { seq_hwcfg_led.copy, seq_hwcfg_led.paste, seq_hwcfg_led.clear, seq_hwcfg_led.move,
                       seq_hwcfg_led.scroll, seq_hwcfg_led.fast, seq_hwcfg_led.all, seq_hwcfg_led.select,
                       seq_hwcfg_led.down, seq_hwcfg_led.up, seq_hwcfg_led.exit, seq_hwcfg_led.menu,
                       seq_hwcfg_led.edit, seq_hwcfg_led.pattern, seq_hwcfg_led.song, seq_hwcfg_led.utility };

  for(i=0; i<16; ++i) {
    int base = 5 + 12*(i / 4), k = i % 4;
    set(base + k,     ((gp_r >> i) & 1) ? C_WHITE : ((gp_g >> i) & 1) ? C_AMBER : C_OFF);
    set(base + 4 + k, ((sel_r >> i) & 1) ? C_WHITE : ((sel_g >> i) & 1) ? C_AMBER : C_OFF);
    set(base + 8 + k, pin_on(fn[i]) ? C_AMBER : C_OFF);
  }
  return 0;
}
