// $Id$
/*
 * Octopus screen saver for the 4 x OLED (1024 x 64): tentacles in a tattoo / lino print style (bright outline, hatching
 * along the arm, rows of suckers on the inner side of the curl, curled tips) that sway slowly and drift sideways over
 * the 4 screens, so no pixel stays lit (OLED burn-in). Integer maths only (the SEQ is built without FPU).
 * Own extension (branch four-screens-usb), see myproject/oled_gui/DESIGN.md.
 */
#include <mios32.h>
#include <string.h>
#include "seq_octo.h"

static const s16 sin_tab[256] = {
     0,    6,   13,   19,   25,   31,   38,   44,   50,   56,   62,   68,   74,   80,   86,   92,
    98,  104,  109,  115,  121,  126,  132,  137,  142,  147,  152,  157,  162,  167,  172,  177,
   181,  185,  190,  194,  198,  202,  206,  209,  213,  216,  220,  223,  226,  229,  231,  234,
   237,  239,  241,  243,  245,  247,  248,  250,  251,  252,  253,  254,  255,  255,  256,  256,
   256,  256,  256,  255,  255,  254,  253,  252,  251,  250,  248,  247,  245,  243,  241,  239,
   237,  234,  231,  229,  226,  223,  220,  216,  213,  209,  206,  202,  198,  194,  190,  185,
   181,  177,  172,  167,  162,  157,  152,  147,  142,  137,  132,  126,  121,  115,  109,  104,
    98,   92,   86,   80,   74,   68,   62,   56,   50,   44,   38,   31,   25,   19,   13,    6,
     0,   -6,  -13,  -19,  -25,  -31,  -38,  -44,  -50,  -56,  -62,  -68,  -74,  -80,  -86,  -92,
   -98, -104, -109, -115, -121, -126, -132, -137, -142, -147, -152, -157, -162, -167, -172, -177,
  -181, -185, -190, -194, -198, -202, -206, -209, -213, -216, -220, -223, -226, -229, -231, -234,
  -237, -239, -241, -243, -245, -247, -248, -250, -251, -252, -253, -254, -255, -255, -256, -256,
  -256, -256, -256, -255, -255, -254, -253, -252, -251, -250, -248, -247, -245, -243, -241, -239,
  -237, -234, -231, -229, -226, -223, -220, -216, -213, -209, -206, -202, -198, -194, -190, -185,
  -181, -177, -172, -167, -162, -157, -152, -147, -142, -137, -132, -126, -121, -115, -109, -104,
   -98,  -92,  -86,  -80,  -74,  -68,  -62,  -56,  -50,  -44,  -38,  -31,  -25,  -19,  -13,   -6
};
static s32 isin(u32 a) { return sin_tab[(a >> 8) & 0xff]; }          // a: 65536 = full turn, result * 256
static s32 icos(u32 a) { return sin_tab[((a >> 8) + 64) & 0xff]; }
s32 SEQ_OCTO_Sin(u32 a) { return isin(a); }

#define NPT   72                   // spine points per tentacle
#define STEP  62                   // 3.9 px between points (1/16 px units); was 48 until 2026-12-21 (arms 30% bigger)
#define GAP   47                   // px hidden behind the bezel between 2 screens: (91.0 mm pitch - 76.78 mm active) / 0.30 mm
#define SW    (256 + GAP)          // screen pitch in px
#define W     (4 * SW)             // strip width in px: the drawing runs on behind the bezels, so arms line up across screens

typedef struct { s32 x, y; s16 nx, ny; u16 r, p; u32 ph; } sp_t;   // pos/r/p in 1/16 px, normal * 256, sucker phase (256 = 1)

// base x (px), from the bottom (1) or top (0), heading right (1) or left (0), tip curl direction, length (points),
// base radius (1/16 px), sway phase
typedef struct { s16 x; u8 bottom, right; s8 dir; u8 n; u16 r0; u8 sw; } tdef_t;
static const tdef_t tdef[] = {
  {   10,    1,    1,    1,   72,  273,    0 },
  {  150,    0,    1,   -1,   66,  247,   70 },
  {  330,    1,    0,   -1,   70,  260,  140 },
  {  420,    0,    1,    1,   68,  260,  210 },
  {  600,    1,    1,   -1,   72,  280,   30 },
  {  780,    0,    0,    1,   66,  247,  100 },
  {  880,    1,    1,    1,   70,  260,  180 },
};
#define NT (sizeof(tdef)/sizeof(tdef[0]))

static sp_t sp[NPT];

// local angle (heading right, base at the bottom): rises at -35 deg and levels out over the first half, sways along the
// whole arm (1.2 waves, moving), curls up to ~320 deg towards the tip; then mirrored for left / top
static int spine(const tdef_t *d, u32 t, s32 xoff)
{
  int i, n = d->n;
  s32 rx = d->right ? 1 : -1, ry = d->bottom ? 1 : -1;
  s32 x = ((s32)d->x * W / 1024 + xoff) * 16, y = d->bottom ? 64*16 + d->r0 + 64 : -(s32)d->r0 - 64;   // base fully behind the edge (radius + 4 px)
  u32 ph = 0;
  u8 in = 0;
  for(i=0; i<n; ++i) {
    sp_t *s = &sp[i];
    s32 k = (i * 256) / n;                                    // 0..255 along the arm
    s32 rise = (k < 128) ? (-6400 * (128 - k)) / 128 : 0;
    s32 sway = (isin(t * 200 + d->sw * 256 + i * 1100) * 4200) >> 8;
    s32 k4 = ((k * k) >> 8) * ((k * k) >> 8) >> 8;           // (i/n)^4 * 255
    s32 tip = d->dir * k4 * 230;
    u32 a = (u32)(rise + sway + tip);
    s32 c = icos(a) * rx, sn = isin(a) * ry;                  // screen direction (* 256)
    s->x = x; s->y = y;
    s->nx = -sn; s->ny = c;
    s->r = 16 + ((u32)d->r0 * (n - i)) / n;                   // taper to 1 px
    s->p = (s->r * 3) / 2; if( s->p < 64 ) s->p = 64;         // sucker spacing
    s->ph = ph;
    // an arm that has left the screen over the top/bottom edge ends there (also one that never got fully in by a third
    // of its length): no loose tips poking back in, the arm just goes on behind the edge
    if( y >= (s32)s->r && y <= 64*16 - (s32)s->r ) in = 1;
    else if( (y < -(s32)s->r || y > 64*16 + (s32)s->r) && (in || i > n/3) ) return i + 1;
    ph += (STEP * 256) / s->p;
    x += (c * STEP) >> 8;
    y += (sn * STEP) >> 8;
  }
  return n;
}

// grey level at distance v from the spine (1/16 px), radius r, sucker phase ph, spacing p; side = sucker side (+1/-1)
static u8 shade(s32 v, s32 r, u32 ph, s32 p, s32 side)
{
  if( r < 40 ) return 13;                                     // thin tip: solid line
  s32 w = (v * 64) / r;                                       // -64..64 across the arm
  s32 aw = w < 0 ? -w : w;
  if( aw >= 54 ) return 15;                                   // outline
  if( aw >= 46 ) return 0;
  s32 ws = w * side;
  if( ws > 0 ) {                                              // sucker row on the inner side
    s32 du = ((s32)(ph & 255) - 128) * p / 256;
    s32 dv = (ws - 24) * r / 64;
    s32 rs = (r * 40) / 100;
    s32 d2 = du*du + dv*dv;
    if( d2 < rs*rs ) {
      if( d2 * 100 > rs*rs * 55 ) return 14;                  // rim
      if( d2 * 100 < rs*rs * 9 ) return 9;                    // centre
      return 0;
    }
    return 0;
  }
  return (((w + 64) % 10) < 3) ? 7 : 0;                       // hatching along the arm
}

static void plot(u8 *buf, int x0, s32 px, s32 py, u8 g)
{
  px >>= 4; py >>= 4;
  if( py < 0 || py > 63 ) return;
  px = ((px - x0) % W + W) % W;
  if( px > 63 ) return;
  u8 *b = &buf[py * 32 + px / 2];
  if( px & 1 ) *b = (*b & 0xf0) | g; else *b = (*b & 0x0f) | (g << 4);
}

void SEQ_OCTO_RenderCell(u8 *buf, int c, u32 t, u8 dim)
{
  int k, i, x0 = (c / 4) * SW + (c % 4) * 64;
  s32 xoff = (s32)((t / 100) % W);                            // drift 1 px / 2 s (t = 20 ms steps)
  memset(buf, 0, 2048);
  for(k=0; k<(int)NT; ++k) {
    const tdef_t *d = &tdef[k];
    int n = spine(d, t, xoff);
    s32 side = d->dir * (d->right ? 1 : -1) * (d->bottom ? 1 : -1);   // inner side of the tip curl
    for(i=0; i<n-1; ++i) {
      sp_t *a = &sp[i], *b = &sp[i+1];
      // cull: segment x range (+radius) against the cell, with wrap-around
      s32 xa = a->x < b->x ? a->x : b->x, xb = a->x < b->x ? b->x : a->x;
      xa = (xa - a->r) >> 4; xb = (xb + a->r) >> 4;
      s32 rel = ((xa - x0) % W + W) % W;
      if( rel > 63 && rel + (xb - xa) < W ) continue;
      s32 r = a->r;
      s32 us;
      for(us=0; us<STEP; us+=10) {
        s32 cx = a->x + (b->x - a->x) * us / STEP;
        s32 cy = a->y + (b->y - a->y) * us / STEP;
        s32 nx = a->nx + (b->nx - a->nx) * us / STEP;
        s32 ny = a->ny + (b->ny - a->ny) * us / STEP;
        u32 ph = a->ph + (b->ph - a->ph) * us / STEP;
        s32 v;
        for(v=-r; v<=r; v+=10) {
          u8 g = shade(v, r, ph, a->p, side);
          if( dim ) g = (g + 1) >> 1;
          plot(buf, x0, cx + ((nx * v) >> 8), cy + ((ny * v) >> 8), g);
        }
      }
    }
  }
}
