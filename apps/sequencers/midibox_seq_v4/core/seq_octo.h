// $Id$
/*
 * Octopus screen saver for the 4 x OLED (see seq_octo.c). Own extension (branch four-screens-usb).
 */
#ifndef _SEQ_OCTO_H
#define _SEQ_OCTO_H

// renders cell c (0..15, 64 x 64, 4 bit, high nibble = left pixel) at animation step t (20 ms steps); dim = half grey
extern void SEQ_OCTO_RenderCell(u8 *buf, int c, u32 t, u8 dim);

// sine for the LED screen saver (seq_rgbled.c): a = 65536 per turn, result -256..256
extern s32 SEQ_OCTO_Sin(u32 a);

#endif /* _SEQ_OCTO_H */
