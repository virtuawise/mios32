# Colour options for the aluminium panel (powder coat RAL + silkscreen) -> out_alu/alupaneel_kleuren.png
import struct, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
def load(f):
    d=open(f,"rb").read(); n=struct.unpack("<I",d[80:84])[0]
    return np.frombuffer(d[84:84+50*n],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')])).copy()
P=load("out_alu/alupaneel.stl"); T=load("out_alu/alupaneel_opdruk.stl")
pt=P['v'].reshape(-1,3,3)[P['n'][:,2]>0.9][:,:,:2]; tt=T['v'].reshape(-1,3,3)[T['n'][:,2]>0.9][:,:,:2]
OPT=[("Zwart mat RAL 9005 + wit (huidig, past bij de kast)", "#1d1e20", "#ecebe6"),
     ("Antraciet RAL 7016 + wit", "#383e42", "#ecebe6"),
     ("Grafietgrijs RAL 7024 + oranje RAL 2004", "#474a50", "#e75b12"),
     ("Zwart RAL 9005 + oranje RAL 2004", "#1d1e20", "#e75b12"),
     ("Leigrijs RAL 7015 + geel RAL 1018", "#51565c", "#f3d33b"),
     ("Staalblauw RAL 5011 + wit", "#232c3f", "#ecebe6"),
     ("Wit RAL 9016 + zwart", "#f1f0ea", "#1d1e20"),
     ("Lichtgrijs RAL 7035 + zwart", "#c5c7c4", "#1d1e20")]
fig,axs=plt.subplots(4,2,figsize=(22,17))
for ax,(nm,bg,fg) in zip(axs.flat,OPT):
    ax.add_collection(PolyCollection(pt,facecolor=bg,edgecolor=bg,linewidths=0.4))
    ax.add_collection(PolyCollection(tt,facecolor=fg,edgecolor=fg,linewidths=0.3))
    ax.set_xlim(-6,481); ax.set_ylim(-150,6); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(nm,fontsize=14)
fig.tight_layout(); fig.savefig("out_alu/alupaneel_kleuren.png",dpi=90)
