// $Id$
/*
 * SK6812 (WS2812 compatible) key LEDs of the 4-OLED front panel, data on core J4B.SC (PB6), modules/ws2812.
 * Enabled with "RGBLED_ENABLED 1" in MBSEQ_HW.V4. Own extension (branch four-screens-usb).
 */
#ifndef _SEQ_RGBLED_H
#define _SEQ_RGBLED_H

extern s32 SEQ_RGBLED_Init(u8 brightness);
extern s32 SEQ_RGBLED_Handler(void);     // call every ms (low prio); updates every 20 ms

#define SEQ_RGBLED_TEST_PATTERN 0xffffffff  // red, green, blue, white along the chain
extern s32 SEQ_RGBLED_Test(s16 brightness, u32 rgb); // terminal 'ledtest': all LEDs in colour 0xRRGGBB (<0 = off)
extern s32 SEQ_RGBLED_Set(int first, const u32 *rgb, int n); // terminal 'ledset': raw colours per LED (host animations)

#endif /* _SEQ_RGBLED_H */
