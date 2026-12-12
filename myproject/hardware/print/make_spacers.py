# 25 spacer tubes (PCB -> switch plate at the stack holes): OD 5.0, hole 3.0 (prints ~2.8, M2.5), height 3.5 mm, plus
# 6 rings 1.6 mm (OD 5.5, hole 3.0) under the M2.5x10 heads at the 4 left stack points without an LED board.
# 18 OLED spacers M2.5 x 4.5 mm (OD 5.0, hole 3.0) under the Newhaven module corners: the module is 6.0 mm incl. the
# folded glass ribbon (2 mm below its PCB), so the ribbon clears the SOIC 74HC165s (1.75 mm) by 0.75 mm, glass top at 8.5.
# Writes print/spacers_25x_3.5mm.stl (binary STL, mm). Run: python3 make_spacers.py
import math, os, struct
OD, ID, H, N, SEG, PITCH = 5.0, 3.0, 3.5, 25, 64, 8.0

def tube(cx, cy, OD=OD, ID=ID, H=H):
    ro, ri, t = OD / 2, ID / 2, []
    for k in range(SEG):
        a0, a1 = 2 * math.pi * k / SEG, 2 * math.pi * (k + 1) / SEG
        o0 = (cx + ro * math.cos(a0), cy + ro * math.sin(a0)); o1 = (cx + ro * math.cos(a1), cy + ro * math.sin(a1))
        i0 = (cx + ri * math.cos(a0), cy + ri * math.sin(a0)); i1 = (cx + ri * math.cos(a1), cy + ri * math.sin(a1))
        P = lambda p, z: (p[0], p[1], z)
        t += [(P(o0, 0), P(o1, 0), P(o1, H)), (P(o0, 0), P(o1, H), P(o0, H))]          # outer wall
        t += [(P(i0, 0), P(i1, H), P(i1, 0)), (P(i0, 0), P(i0, H), P(i1, H))]          # inner wall (normal inward)
        t += [(P(o0, H), P(o1, H), P(i1, H)), (P(o0, H), P(i1, H), P(i0, H))]          # top ring
        t += [(P(o0, 0), P(i1, 0), P(o1, 0)), (P(o0, 0), P(i0, 0), P(i1, 0))]          # bottom ring
    return t

def normal(a, b, c):
    u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    l = math.sqrt(sum(x * x for x in n)) or 1
    return tuple(x / l for x in n)

tris = []
for k in range(N):
    tris += tube((k % 5) * PITCH, (k // 5) * PITCH)
for k in range(6):                                   # 1.6 mm rings in an extra row
    tris += tube(k * PITCH, 5 * PITCH, OD=5.5, ID=3.0, H=1.6)
for k in range(18):                                  # OLED module spacers M2.5: 16 + 2, OD 5.0, hole 3.0 (prints ~2.8), 4.5 mm
    tris += tube((k % 6) * PITCH, (6 + k // 6) * PITCH, OD=5.0, ID=3.0, H=4.5)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "spacers_25x_3.5mm.stl")
with open(out, "wb") as f:
    f.write(b"spacers 25x OD5 ID3.0 H3.5".ljust(80, b" ")); f.write(struct.pack("<I", len(tris)))
    for a, b, c in tris:
        f.write(struct.pack("<12fH", *normal(a, b, c), *a, *b, *c, 0))
print(out, len(tris), "triangles")

# the 18 OLED spacers (M2.5 x 4.5 mm) also as a separate file
tris = []
for k in range(18):
    tris += tube((k % 6) * PITCH, (k // 6) * PITCH, OD=5.0, ID=3.0, H=4.5)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "oled_spacers_18x_4.5mm.stl")
with open(out, "wb") as f:
    f.write(b"OLED spacers 18x OD5 ID3 H4.5".ljust(80, b" ")); f.write(struct.pack("<I", len(tris)))
    for a, b, c in tris:
        f.write(struct.pack("<12fH", *normal(a, b, c), *a, *b, *c, 0))
print(out, len(tris), "triangles")

# only the 25 stack spacer tubes (M2.5, PCB -> switch plate, 3.5 mm) as a separate file
tris = []
for k in range(N):
    tris += tube((k % 5) * PITCH, (k // 5) * PITCH)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stack_tubes_25x_3.5mm_M2.5.stl")
with open(out, "wb") as f:
    f.write(b"stack tubes 25x OD5 ID3 H3.5 (M2.5)".ljust(80, b" ")); f.write(struct.pack("<I", len(tris)))
    for a, b, c in tris:
        f.write(struct.pack("<12fH", *normal(a, b, c), *a, *b, *c, 0))
print(out, len(tris), "triangles")
