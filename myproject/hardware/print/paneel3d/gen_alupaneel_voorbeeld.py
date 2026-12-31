# Preview of the aluminium panel (gen_paneel3d.py alu -> out_alu/*.stl) -> out_alu/alupaneel_voorbeeld.png
import struct, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
def load(f):
    d=open(f,"rb").read(); n=struct.unpack("<I",d[80:84])[0]
    return np.frombuffer(d[84:84+50*n],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')])).copy()
P=load("out_alu/alupaneel.stl"); T=load("out_alu/alupaneel_opdruk.stl"); A=load("out_alu/alupaneel_accent.stl")
fig,ax=plt.subplots(figsize=(24,8.2)); fig.patch.set_facecolor("white")
top=P['v'].reshape(-1,3,3); up=P['n'][:,2]>0.9
ax.add_collection(PolyCollection(top[up][:,:,:2],facecolor="#2a2b2e",edgecolor="#2a2b2e",linewidths=0.4))
tt=T['v'].reshape(-1,3,3); tu=T['n'][:,2]>0.9
ax.add_collection(PolyCollection(tt[tu][:,:,:2],facecolor="#ece9e2",edgecolor="#ece9e2",linewidths=0.3))
aa=A["v"].reshape(-1,3,3); au=A["n"][:,2]>0.9
ax.add_collection(PolyCollection(aa[au][:,:,:2],facecolor="#e8a33a",edgecolor="#e8a33a",linewidths=0.2))
ax.set_xlim(-6,481); ax.set_ylim(-150,6); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Alu frontpaneel 478,7 x 148,4 x 1,5 mm (AL5052) - zwart poedercoat + zeefdruk wit en amber - voor JLCCNC",fontsize=15)
fig.savefig("out_alu/alupaneel_voorbeeld.png",dpi=330,bbox_inches="tight")
