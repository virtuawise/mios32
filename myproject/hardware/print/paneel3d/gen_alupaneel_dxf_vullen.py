# python3 gen_alupaneel_dxf_vullen.py out_alu/alupaneel_opdruk_2kleuren.dxf out_alu/alupaneel_opdruk_2kleuren_gevuld.dxf
# Chains the open outline fragments of the WHITE / AMBER layers into closed loops and adds one solid HATCH per layer
# (odd-parity islands: the counters of O, A, ... stay open). OUTLINE stays as lines (reference).
import sys, math, collections, ezdxf
from ezdxf import path as zpath
src, dst = sys.argv[1], sys.argv[2]
d = ezdxf.readfile(src); msp = d.modelspace()
TOL = float(sys.argv[3]) if len(sys.argv) > 3 else 0.02
K = lambda p: (round(p[0] / TOL), round(p[1] / TOL))
out = ezdxf.new("R2010"); out.units = ezdxf.units.MM; om = out.modelspace()
for L in d.layers:
    if L.dxf.name in ("OUTLINE", "WHITE", "AMBER"):
        nl = out.layers.add(L.dxf.name, color=L.dxf.color)
        if L.rgb: nl.rgb = L.rgb
for e in msp:
    if e.dxf.layer == "OUTLINE":
        om.add_entity(e.copy())
for lay in ("WHITE", "AMBER"):
    segs = [[(v.x, v.y) for v in zpath.make_path(e).flattening(0.005)] for e in msp if e.dxf.layer == lay]
    segs = [s for s in segs if len(s) >= 2]
    ends = collections.defaultdict(list)
    for i, s in enumerate(segs):
        ends[K(s[0])].append(i); ends[K(s[-1])].append(i)
    used = [False] * len(segs); loops = []; open_ = 0
    for i in range(len(segs)):
        if used[i]: continue
        used[i] = True; loop = list(segs[i])
        while K(loop[-1]) != K(loop[0]):
            nxt = [j for j in ends[K(loop[-1])] if not used[j]]
            if not nxt: break
            j = nxt[0]; used[j] = True; s = segs[j]
            loop += (s[1:] if K(s[0]) == K(loop[-1]) else s[::-1][1:])
        if K(loop[-1]) == K(loop[0]) and len(loop) > 3: loops.append(loop[:-1])
        else:
            open_ += 1; print('  open', lay, [round(v,2) for v in loop[0]], [round(v,2) for v in loop[-1]], len(loop))
    h = om.add_hatch(dxfattribs={"layer": lay}); h.set_solid_fill(color=256); h.dxf.hatch_style = 0
    for lp in loops:
        h.paths.add_polyline_path(lp, is_closed=True)
    print(lay, "segments", len(segs), "loops", len(loops), "open", open_)
out.saveas(dst)
