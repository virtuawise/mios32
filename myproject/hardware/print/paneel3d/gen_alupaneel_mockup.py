# Mock-up of the aluminium panel with OLED pictures (raw framebuffers from the emulator: /oled_raw?d=0..3, saved as
# /tmp/mock/oled<d>.bin), MX key caps, small MEC keys with 1T16 caps, encoder knobs, datawheel and beat LED
# -> out_alu/alupaneel_mockup.png
import struct, sys, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
src = open("gen_paneel3d.py").read()
exec(src[src.index("MM = 62 / 19.05"):src.index("# ---- print adaptations ----")])      # panel geometry constants
OLED_W, OLED_H, OLED_DY, CAP = 80.0, 24.0, 1.5, 18.0
def load(f):
    d=open(f,"rb").read(); n=struct.unpack("<I",d[80:84])[0]
    return np.frombuffer(d[84:84+50*n],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')])).copy()
P=load("out_alu/alupaneel.stl"); T=load("out_alu/alupaneel_opdruk.stl"); A=load("out_alu/alupaneel_accent.stl")
fig,ax=plt.subplots(figsize=(24,8)); fig.patch.set_facecolor("#0d0d0e")
def up(S): v=S['v'].reshape(-1,3,3); return v[S['n'][:,2]>0.9][:,:,:2]
Y = lambda y: -y                                     # design y (down) -> plot y
# OLED glass behind the windows (black), then the panel on top
for d in range(4):
    ax.add_patch(Rectangle((OLED_C[d][0]-44, Y(OLED_C[d][1]+OLED_DY+14)), 88, 28, color="#050506", zorder=0))
ax.add_collection(PolyCollection(up(P),facecolor="#1f2022",edgecolor="#1f2022",linewidths=0.3,zorder=2))
ax.add_collection(PolyCollection(up(T),facecolor="#ecebe6",edgecolor="#ecebe6",linewidths=0.2,zorder=3))
ax.add_collection(PolyCollection(up(A),facecolor="#e8a33a",edgecolor="#e8a33a",linewidths=0.2,zorder=3))
# OLED pictures: 256 x 64, 4 bit, yellow (NHD-3.12-25664UCY2), active area 76.78 x 19.18 mm, centred OLED_DY above the window centre
for d in range(4):
    raw=np.frombuffer(open("/tmp/mock/oled%d.bin"%d,"rb").read(),np.uint8)
    px=np.empty(raw.size*2); px[0::2]=raw>>4; px[1::2]=raw&15; im=px.reshape(64,256)/15.0
    rgb=np.zeros((64,256,4)); rgb[...,0]=1.0; rgb[...,1]=0.78; rgb[...,2]=0.12; rgb[...,3]=np.clip(im*1.15,0,1)
    cx, cy = OLED_C[d]
    ax.imshow(rgb, extent=(cx-76.78/2, cx+76.78/2, Y(cy+19.18/2), Y(cy-19.18/2)), zorder=1, interpolation="nearest")
def cap(x, y, s, col, glow=None, r=1.6, z=5):
    if glow:
        for k, a in ((3.0, 0.10), (1.8, 0.18)):
            ax.add_patch(FancyBboxPatch((x-s/2-k, Y(y)-s/2-k), s+2*k, s+2*k, boxstyle="round,pad=0,rounding_size=%g"%(r+k), color=glow, alpha=a, zorder=z-1, lw=0))
    ax.add_patch(FancyBboxPatch((x-s/2, Y(y)-s/2), s, s, boxstyle="round,pad=0,rounding_size=%g"%r, fc=col, ec="#0c0c0c", lw=0.6, zorder=z))
    ax.add_patch(FancyBboxPatch((x-s/2+1.6, Y(y)-s/2+1.6), s-3.2, s-3.0, boxstyle="round,pad=0,rounding_size=%g"%(r*0.7), fc=col, ec=(1,1,1,0.07), lw=0.8, zorder=z+0.1))
AMBER, AMBER_L, KEY = "#f3a53a", "#ffd9a0", "#34373c"
lit = {(0,0),(0,2),(0,3),(1,1),(1,2),(1,3),(4,0),(4,2),(8,0),(8,1),(12,0),(12,2),(12,3),(14,2)}
for d in range(4):
    for r, y in enumerate(ROWS):
        for k in range(4):
            on = (4*d+k - 4*d + d*4, r) in lit or ((4*d+k)%5==r and d%2==0)
            cap(CX[4*d+k], y, 17.2, AMBER_L if on else KEY, glow=AMBER if on else None, r=2.0)
for k, x in enumerate(LXc):
    cap(x, TR_Y, 17.2, "#2b6f6a" if k==3 else KEY, glow="#3fd0c0" if k==3 else None, r=2.0)
for r, row in enumerate(SMALL):                       # MEC 3FTH9 + frosted 1T16 caps (9.5 mm), warm white / amber LEDs
    for k in range(len(row)):
        on = (r, k) in ((0,0),(1,3),(2,1))
        cap(LXc[k], SROW[r], 9.5, "#fff1d6" if on else "#d9d7d1", glow=("#ffb347" if (r,k)==(2,1) else "#ffe2a8") if on else None, r=1.0)
def knob(x, y, dia, ring=None):
    ax.add_patch(Circle((x, Y(y)), dia/2+0.6, color="#050505", zorder=5))
    ax.add_patch(Circle((x, Y(y)), dia/2, color="#16171a", zorder=5.1))
    ax.add_patch(Circle((x, Y(y)), dia/2*0.82, color="#24262a", zorder=5.2))
    if ring: ax.add_patch(Circle((x, Y(y)), dia/2*0.98, fill=False, ec=ring, lw=1.6, zorder=5.3))
    ax.plot([x, x], [Y(y)+dia*0.12, Y(y)+dia*0.40], color="#e8e8e8", lw=1.6, zorder=5.4, solid_capstyle="round")
for x in CX: knob(x, ENC_Y, 13.0)
knob(DW[0], DW[1], 30.0); ax.add_patch(Circle((DW[0], Y(DW[1])), 17.5, fill=False, ec="#2c2e33", lw=2.2, zorder=4.9))
ax.add_patch(Circle((BEAT[0], Y(BEAT[1])), 3.0, color=AMBER, alpha=0.25, zorder=5)); ax.add_patch(Circle((BEAT[0], Y(BEAT[1])), 1.6, color="#ffcf7a", zorder=5.1))
ax.set_xlim(-8,483); ax.set_ylim(-152,8); ax.set_aspect("equal"); ax.axis("off")
fig.savefig("out_alu/alupaneel_mockup.png", dpi=220, bbox_inches="tight", facecolor=fig.get_facecolor())
