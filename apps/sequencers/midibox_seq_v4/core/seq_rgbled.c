// $Id$
/*
 * SK6812 key LEDs (see seq_rgbled.h). The SEQ logic keeps switching its LEDs as usual: in MBSEQ_HW.V4 the LEDs of the big
 * keys are assigned to DOUT shift registers that do not exist physically (above the 2 real DOUT registers of the left PCB).
 * This module reads those virtual DOUT bits back and shows them on the RGB chain in the panel palette.
 *
 * Chain order (hardware/README.md): left PCB D1..D5 = Rew, Fwd, Stop, Play, Pause; then column 1..4, each 12 LEDs:
 * GP 1-4, select 1-4, function key 1-4 of that column.
 * Palette (front panel rules): amber #FFB547 = active/selection and the Play key while running (sage green dropped 2026-12-20),
 * warm white #FFF0DA = current track / play position / menu key. These are the colours as SEEN; the LED drive values are calibrated by eye
 * through the smoked keycaps with 'ledtest' (amber = 0xFF6000 at brightness 16). Own extension (branch four-screens-usb).
 */
#include <mios32.h>
#include <ws2812.h>
#include "seq_rgbled.h"
#include "seq_hwcfg.h"
#include "seq_led.h"
#include "seq_lcd_logo.h"
#include "seq_octo.h"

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
// tentacles with suckers, to go with the octopus on the OLEDs. Two tentacles take turns: one grows out of the transport
// keys to the right, one from the right edge to the left, and they slowly pull back again. A wave runs from the base to
// the tip over the 3 key rows; the body glows faintly and gets thinner towards the tip. On it sits a row of gold suckers
// (one key each) that stick to the tentacle as it slides, get smaller towards the tip, and "suck" one after another.
// Quarter of the normal brightness to spare the LEDs.
// (Tried and rejected on 2026-12-20: Knight Rider scanner, deep sea in blue/green, starry sky, loose glowing patches.)
/////////////////////////////////////////////////////////////////////////////
#define TENT_DIM   4                       // brightness = normal (hwcfg RGBLED_BRIGHTNESS) / TENT_DIM
#define TENT_N     2
#define TENT_SUCK  448                     // sucker spacing along the tentacle (1/256 key)

// all positions in 1/256 key (x = key column, -5..-1 = transport keys; y = row 0..2); speeds 65536 = 1 turn per 20 ms frame
typedef struct { s16 bx, by; s8 dir; u16 lmin, lmax; u16 sp; u16 ph; } tent_t;
static const tent_t tent[TENT_N] = {
  {  -5*256 - 128, 2*256,  1, 1*256, 15*256, 61,     0 },   // from the transport keys (bottom row), reaching right
  {  16*256 + 128, 1*256, -1, 0,     11*256, 61, 32768 },   // from the right edge, reaching left, in turn
};

static void suck_frame(void)
{
  static u32 t = 0;
  int k, pos, r;
  ++t;
  u8 b = bright / TENT_DIM;
  if( !b ) b = 1;
  s32 len[TENT_N];
  for(k=0; k<TENT_N; ++k)                                                       // reach out and pull back (eased)
    len[k] = tent[k].lmin + (((s32)(tent[k].lmax - tent[k].lmin) * (256 - SEQ_OCTO_Sin(t * tent[k].sp + tent[k].ph + 16384))) >> 9);

  for(pos=-5; pos<16; ++pos) {
    for(r=0; r<3; ++r) {
      int led;
      if( pos < 0 ) { if( r != 2 ) continue; led = pos + 5; }
      else led = 5 + 12*(pos / 4) + 4*r + (pos % 4);
      s32 lv = 0;
      for(k=0; k<TENT_N; ++k) {
        const tent_t *tn = &tent[k];
        s32 s = (pos*256 - tn->bx) * tn->dir;                                   // distance from the base
        if( s < 0 || s > len[k] + 128 || len[k] < 64 )
          continue;
        s32 u = len[k] - s;                                                     // distance from the tip (moves with the flesh)
        s32 grow = (s * 256) / (len[k] + 1); if( grow > 256 ) grow = 256;       // 0 at the base .. 256 at the tip
        // spine: leaves the base row within 2 keys, then waves (base -> tip) up to +-1.1 rows at the tip
        s32 y = tn->by + (((256 - tn->by) * (s < 512 ? s : 512)) >> 9);
        y += (SEQ_OCTO_Sin(t * 420 - s * 30 + tn->ph) * (60 + ((220 * grow) >> 8))) >> 8;
        s32 dy = r*256 - y; if( dy < 0 ) dy = -dy;
        // body: faint glow, half width 0.85 -> 0.4 rows towards the tip, soft tip
        s32 w = 220 - ((115 * grow) >> 8);
        s32 body = dy < w ? 256 - (dy * 256) / w : 0;
        if( u < 0 ) body = (body * (128 + u)) >> 7;
        else if( u < 128 ) body = (body * (128 + u)) >> 8;
        lv += (body * 110) >> 8;
        // nearest sucker (fixed to the flesh: counted from the tip), radius 0.7 key at the tip .. 1.2 keys at the base
        if( u < 96 )
          continue;
        s32 j = (u - 96) / TENT_SUCK;
        s32 dx = (u - 96) - j*TENT_SUCK - TENT_SUCK/2;
        s32 rad = 175 + ((u < 9*256 ? u : 9*256) * 130) / (9*256);
        s32 q = ((dx*dx + dy*dy) / rad) * 256 / rad;
        if( q < 256 ) {
          s32 pw = 150 + ((SEQ_OCTO_Sin(t * 300 - j * 11000 + tn->ph) * 106) >> 8);   // sucking pulse runs along the row
          lv += ((256 - q) * pw) >> 8;
        }
      }
      if( lv > 255 ) lv = 255;
      lv = (lv * lv) / 255;                                                     // gamma ~2
      // keep the gold hue at low levels: green follows red in the C_AMBER ratio (rounded), and a LED whose green would
      // round to 0 stays off - otherwise the faint edges glow pure red
      u32 rr = (((u32)C_AMBER.r * lv) / 255 * b) >> 8;
      u32 gg = (rr * C_AMBER.g + C_AMBER.r / 2) / C_AMBER.r;
      if( !gg ) rr = 0;
      WS2812_LED_SetRGB(led, 0, (u8)rr);
      WS2812_LED_SetRGB(led, 1, (u8)gg);
      WS2812_LED_SetRGB(led, 2, 0);
    }
  }
}

s32 SEQ_RGBLED_Handler(void)
{
  if( !enabled || test_bright >= 0 || (++ctr % RGB_PERIOD_MS) != 0 )
    return 0;

  if( SEQ_LCD_LOGO_ScreenSaver_IsActive() ) {
    suck_frame();
    return 0;
  }

  // transport (left PCB)
  const u16 tr[5] = { seq_hwcfg_led.rew, seq_hwcfg_led.fwd, seq_hwcfg_led.stop, seq_hwcfg_led.play, seq_hwcfg_led.pause };
  int i;
  for(i=0; i<5; ++i)
    set(i, pin_on(tr[i]) ? (i == 3 ? C_AMBER : C_WHITE) : C_OFF);   // Play: gold/amber while running (was sage green until 2026-12-20)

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
