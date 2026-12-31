# Drawing of all heat-set inserts in the body halves (case v2) -> inserts_kast_v2.png. Needs the halves in MODEL orientation:
#   solidcraft-cli run (file.save_mesh Body L/R -> /tmp/p2/_tek_body_L/R.stl) --in kast_print2.sc; then python3 gen_inserts_tekening.py
import struct, json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
def load(f):
    d=open(f,"rb").read(); n=struct.unpack("<I",d[80:84])[0]
    return np.frombuffer(d[84:84+50*n],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))['v'].reshape(-1,3,3).astype(float)
L=load("/tmp/p2/_tek_body_L.stl"); R=load("/tmp/p2/_tek_body_R.stl")
B=json.load(open("kast_print2_build.json"))["commands"]
ins=[]
for c in B:
    p=c["params"]; nm=p.get("name") or ""
    if c["command"]=="solid.cylinder" and ("insert" in nm) and p.get("operation")=="cut" and not nm.startswith(("Cheek","Cover")):
        ins.append((nm,[float(v) for v in p["base"]],p.get("axis") or [0,0,1],float(p["diameter"]),float(p["height"])))
XS=239.357
TYP=lambda k: "M3x4x5" if k=="achter" else "M3x6x5"
def lab(ax,x,y,k,dx=5.5,dy=0):
    ax.text(x+dx,y+dy,TYP(k),fontsize=9,weight="bold",color=COL[k],va="center",zorder=7,bbox=dict(boxstyle="round,pad=0.15",fc="white",ec="none",alpha=0.85))
def kind(nm,b):
    if nm.startswith("Floor insert"):
        k=int(nm.split()[-1])
        if k<=3: return "core"
        if k>=10: return "vloer L"
        return "IO"
    if nm.startswith("Jack"): return "jack"
    if nm.startswith("Rear plate"): return "achter"
    return "naad"
COL={"core":"#1f77b4","vloer L":"#2ca02c","IO":"#ff7f0e","jack":"#9467bd","achter":"#17becf","naad":"#d62728"}
TXT={"core":"core (4x, op de 5 mm busjes, van boven)","vloer L":"CV-print op de vloer links (4x, op de 5 mm busjes, van boven)","IO":"IO-printposten (6x, van boven)",
     "jack":"jackboard (5x, in de busjes onder de CV-opening, van ONDER)","achter":"achterplaat (13x, achterwand, van BINNENUIT; staan in het onderste aanzicht)",
     "naad":"naadbouten (4x, in het naadvlak van romp R, langs X)"}
def sil(ax,T,i,j,col):
    P=T[:,:,[i,j]]; a=np.abs(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))>1e-3
    ax.add_collection(PolyCollection(P[a],facecolor=col,edgecolor="none",alpha=0.10))
fig=plt.figure(figsize=(22,17.5))
ax=fig.add_axes([0.03,0.46,0.94,0.51]); ax2=fig.add_axes([0.03,0.05,0.62,0.28]); ax3=fig.add_axes([0.70,0.05,0.27,0.25])
# A: top view, front at the bottom
for T,c in ((L,"#555"),(R,"#555")): sil(ax,T,0,1,c)
ax.axvline(XS,color="k",lw=0.8,ls="--"); ax.text(XS,-14,"naad",ha="center",fontsize=11)
ax.text(110,-14,"ROMP LINKS",ha="center",fontsize=14,weight="bold"); ax.text(360,-14,"ROMP RECHTS",ha="center",fontsize=14,weight="bold")
ax.text(5,-8,"voorkant",fontsize=10); ax.text(5,163,"achterkant",fontsize=10)
num=1; legend_done=set(); tab=[]
for nm,b,axis,d,h in ins:
    k=kind(nm,b); x,y,z=b
    ax.add_patch(plt.Circle((x,y),4.5,color=COL[k],alpha=0.9,zorder=5))
    ax.text(x,y,str(num),color="white",ha="center",va="center",fontsize=8,weight="bold",zorder=6)
    if k!="achter": lab(ax,x,y,k)
    tab.append((num,k,x,y,z)); num+=1
SCR={"core":"schroef M3 x 8 (door de core-print)","vloer L":"1x M3 x 8 + 3x de draadpen van een IO-bus 31,4 (door de CV-print)",
     "IO":"IO-bus M3 35 mm M-F (pen in de insert), boven M3 x 6 door de IO-print","jack":"schroef M3 x 8 van onder door het jackboard",
     "achter":"schroef M3 x 6 door de achterplaat (2,0)","naad":"schroef M3 x 16 + ring DIN 125 (zoals getest)"}
for k in COL: ax.plot([],[],"o",color=COL[k],ms=12,label=TYP(k)+"  -  "+TXT[k]+"\n        -> "+SCR[k])
ax.legend(loc="upper center",bbox_to_anchor=(0.5,-0.02),ncol=2,fontsize=10.5,frameon=False)
ax.set_xlim(-10,490); ax.set_ylim(-20,170); ax.set_aspect("equal"); ax.set_title("Bovenaanzicht: alle 36 inserts M3 (gat 4,6) in de romphelften - nummers = de tabel/onderaanzichten",fontsize=14)
ax.set_xticks([]); ax.set_yticks([])
# B: rear view seen from INSIDE (X to the right as in the top view): rear plate inserts, jack board inserts, height z
for T in (L,R): sil(ax2,T,0,2,"#555")
for n,k,x,y,z in tab:
    if k in ("achter","jack"):
        ax2.add_patch(plt.Circle((x,z),4.5,color=COL[k],zorder=5)); ax2.text(x,z,str(n),color="white",ha="center",va="center",fontsize=8,weight="bold",zorder=6); lab(ax2,x,z,k)
ax2.axvline(XS,color="k",lw=0.8,ls="--")
ax2.set_xlim(-10,490); ax2.set_ylim(-5,150); ax2.set_aspect("equal"); ax2.set_xticks([]); ax2.set_yticks([])
ax2.set_title("Achterwand, van BINNEN gezien (links = romp L): achterplaat-inserts en jackboard-inserts (hoogte)",fontsize=13)
# C: seam face of Body R, seen from the left (Y to the right = front->back)
sel=R[(np.abs(R[:,:,0]-XS)<0.3).all(1)]
ax3.add_collection(PolyCollection(sel[:,:,[1,2]],facecolor="#555",edgecolor="none",alpha=0.25))
for n,k,x,y,z in tab:
    if k=="naad":
        ax3.add_patch(plt.Circle((y,z),4.5,color=COL[k],zorder=5)); ax3.text(y,z,str(n),color="white",ha="center",va="center",fontsize=8,weight="bold",zorder=6); lab(ax3,y,z,k,dx=(-12 if y>140 else (-16 if z>100 else 5.5)),dy=(-9 if z>100 else 0))
ax3.text(0,-12,"voor",fontsize=10); ax3.text(140,-12,"achter",fontsize=10)
ax3.set_xlim(-15,170); ax3.set_ylim(-18,150); ax3.set_aspect("equal"); ax3.set_xticks([]); ax3.set_yticks([])
ax3.set_title("Naadvlak romp R (van links gezien)",fontsize=13)
fig.text(0.03,0.005,"Niet in de romp: wangen 5x M4x8x6-insert per wang (gat 5,6) -> M4 x 10 bolkop van BINNENUIT door de eindwand (3,0) - voorkap 4x M3x6x5 per helft -> M3 x 16 bolkop van ONDER door de vloer (verzonken). \nAchterplaat (24-36): M3x4x5 (gat 4,5 diep). Alle andere: M3x6x5. Gat 4,6; recht en vlak met het oppervlak inzetten. Schroeven: bolkop/cilinderkop inbus, zwart.",fontsize=12)
fig.savefig("inserts_kast_v2.png",dpi=110)
print(len(tab)); [print(t) for t in tab]
