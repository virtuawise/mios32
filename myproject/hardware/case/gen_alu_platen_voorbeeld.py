# Preview + mock-up of the aluminium CV plate (top) and rear plate (seen from behind) -> kast_print2/alu_platen/*.png
import struct, json, sys, numpy as np, matplotlib
MOCK = len(sys.argv) > 1 and sys.argv[1] == "mock"      # default: the plates as they will be made (no jacks / LEDs / switches)
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Circle, RegularPolygon
O = "kast_print2/alu_platen/"
def load(f):
    d=open(f,"rb").read(); n=struct.unpack("<I",d[80:84])[0]
    return np.frombuffer(d[84:84+50*n],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')])).copy()
def face(S, axis, sign, cols):
    v=S['v'].reshape(-1,3,3); m=S['n'][:,axis]*sign>0.9; return v[m][:,:,cols]
CV=json.load(open("cvplaat_layout_print2.json"))
fig,(a1,a2)=plt.subplots(2,1,figsize=(22,7.5),gridspec_kw={"height_ratios":[35,48]}); fig.patch.set_facecolor("white")
# CV plate from above (front = bottom)
P=load(O+"cvplaat_alu_2mm.stl"); T=load(O+"cvplaat_alu_tekst.stl"); A=load(O+"cvplaat_alu_accent.stl")
a1.add_collection(PolyCollection(face(P,2,1,[0,1]),fc="#1f2022",ec="#1f2022",lw=0.3))
a1.add_collection(PolyCollection(face(T,2,1,[0,1]),fc="#ecebe6",ec="#ecebe6",lw=0.2))
a1.add_collection(PolyCollection(face(A,2,1,[0,1]),fc="#e8a33a",ec="#e8a33a",lw=0.2))
for x in (CV["gp_x"] if MOCK else []):                 # Thonkiconn jack: knurled nut + barrel (mock-up)
    a1.add_patch(Circle((x,CV["jack_y"]),4.2,fc="#9a9ca0",ec="#5f6166",lw=0.8,zorder=5)); a1.add_patch(Circle((x,CV["jack_y"]),2.9,fc="#2a2b2e",zorder=5.1)); a1.add_patch(Circle((x,CV["jack_y"]),1.8,fc="#050505",zorder=5.2))
for sx in (CV["switch_x"] if MOCK else []):
    a1.add_patch(plt.Rectangle((sx-2.3,117.64),4.6,4.2,fc="#0a0a0a",zorder=5)); a1.add_patch(plt.Rectangle((sx-2.0,118.3),1.6,2.9,fc="#bfc1c4",zorder=5.1))
for k,x in enumerate(CV["gp_x"] if MOCK else []):
    a1.add_patch(Circle((x,119.74),1.4,fc=("#ff3b30" if k%2==0 else "#ffd23a"),alpha=0.85,zorder=5))
a1.set_xlim(95,480); a1.set_ylim(110,150); a1.set_aspect("equal"); a1.axis("off"); a1.set_title("CV-plaat alu 376 x 35 x 2 mm (bovenaanzicht, voorkant onder)",color="k",fontsize=13)
# rear plate seen from behind: x runs to the left -> plot -x
P=load(O+"achterplaat_alu_2mm.stl"); T=load(O+"achterplaat_alu_tekst.stl"); A2=load(O+"achterplaat_alu_accent.stl")
fp=face(P,1,1,[0,2]); fp[:,:,0]*=-1; ft=face(T,1,1,[0,2]); ft[:,:,0]*=-1
fa=face(A2,1,1,[0,2]); fa[:,:,0]*=-1
a2.add_collection(PolyCollection(fp,fc="#1f2022",ec="#1f2022",lw=0.3)); a2.add_collection(PolyCollection(ft,fc="#ecebe6",ec="#ecebe6",lw=0.2)); a2.add_collection(PolyCollection(fa,fc="#e8a33a",ec="#e8a33a",lw=0.2))
# the visible part = the rear window (the rest lies behind the case wall)
import matplotlib.patches as mp; RW=json.load(open("achterplaat_layout_print2.json"))["rwin"]
a2.add_patch(mp.Rectangle((-RW[2],RW[1]),RW[2]-RW[0],RW[3]-RW[1],fill=False,ec="#8a8d92",lw=0.8,ls="--",zorder=6))
a2.set_xlim(-480,0); a2.set_ylim(28,83); a2.set_aspect("equal"); a2.axis("off"); a2.set_title("Achterplaat MIDI/IO alu 473 x 48 x 2 mm (achteraanzicht)",color="k",fontsize=13)
fig.tight_layout(); fig.savefig(O+"alu_platen_voorbeeld.png",dpi=200,facecolor=fig.get_facecolor())
