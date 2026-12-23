# Temporary synth-style stand for the panel (45 degrees, same angle/height as gen_standaard_45.py), built from parts that
# fit the 256 mm bed and drop into each other with vertical dovetails ("klik"):
#   - 2 side cheeks (wedges, 16 mm, window): a slot on the inner face takes the side edge of switch plate + front panel;
#   - front rail in 2 halves: the panel's bottom edge rests on it (gutter profile: lip in front, wall behind the plate);
#   - rear piece in 2 halves: floor plate with posts for the IO board (44 mm, as in the case) + CV board (middle),
#     rear wall 4 mm with the cut-outs of case/rear_layout.json (MIDI, IIC, USB, SD, DC, power, footswitch, reset).
# Nothing touches the back of the PCBs. Assembly: left cheek, drop in left rail + rear halves, drop in the right halves,
# lower the right cheek over the last keys, slide the panel into the slots from above.
# Writes synthstand_45_build.json (SolidCraft steps). World: x = front (+), y = across (left cheek outer face y = 0),
# z = up; panel side edges at y = YP and YP + 478.7 (YP = T - 3). Case X (rear_layout.json) -> y = X + YP - 1.15.
import json, math, os
D = os.path.dirname(os.path.abspath(__file__))
s = math.sqrt(0.5)
def P(u, v): return (-s * (u + v), 30 + s * (u - v))
def sk(pts): return [[round(x, 4), round(-z, 4)] for x, z in pts]          # XZ sketch coords
def skxy(pts): return [[round(x, 4), round(y, 4)] for x, y in pts]
def inter(p1, d1, p2, d2):
    det = d1[0] * (-d2[1]) - d1[1] * (-d2[0])
    t = ((p2[0] - p1[0]) * (-d2[1]) - (p2[1] - p1[1]) * (-d2[0])) / det
    return (p1[0] + t * d1[0], p1[1] + t * d1[1])

T = 16.0                                # cheek thickness
YP = T - 3.0                            # panel left edge (3 mm into the cheek slot)
YC = YP + 478.7 / 2                     # centre plane
YI_L, YI_R = T, 2 * YC - T              # cheek inner faces (10, 482.7)
U0, U_TOP = -17.25, 131.2
V_FRONT, V_PLATE, GAP = -14.7, -6.7, 0.3
# ---- cheek outline (vertical back up to z 85 so the rear piece stays inside it)
V_CF, U_CT, V_CB = V_FRONT - 5.0, U_TOP + 4.0, 8.0
# CV beam (jack board under a 2 mm top plate, like the case's FR4 strip) sits between the cheeks behind the panel top:
# the cheek's back top is raised to z 142 to hold it (was a slope down to z 85 at the back)
outer = [P(V_CF - 30 / s, V_CF), P(U_CT, V_CF), (-134.0, 142.0), (-140.0, 136.0), (-140.0, 0.0)]   # top ~ beam top: >= 3 mm between panel slot and CV groove
offs = [26.0, 12.0, 14.0, 24.0, 18.0]   # front, top, back chamfer, back vertical, bottom
cx = sum(p[0] for p in outer) / len(outer); cz = sum(p[1] for p in outer) / len(outer)
def clip(poly, a, n):                   # keep the part of poly with (p - a) . n >= 0
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        dp = (p[0] - a[0]) * n[0] + (p[1] - a[1]) * n[1]; dq = (q[0] - a[0]) * n[0] + (q[1] - a[1]) * n[1]
        if dp >= 0: out.append(p)
        if (dp >= 0) != (dq >= 0):
            t = dp / (dp - dq); out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out
window = list(outer)
for i in range(len(outer)):             # window = outline with every edge moved inwards by offs[i] (half-plane clip)
    p, q = outer[i], outer[(i + 1) % len(outer)]
    dx, dz = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dz); nx, nz = -dz / L, dx / L
    if (cx - p[0]) * nx + (cz - p[1]) * nz < 0: nx, nz = -nx, -nz
    window = clip(window, (p[0] + nx * offs[i], p[1] + nz * offs[i]), (nx, nz))
window = clip(window, (0.0, 116.0), (0.0, -1.0))   # window stays below the CV beam's groove + screw (z 124+)
window = [w for k, w in enumerate(window) if math.hypot(w[0] - window[k - 1][0], w[1] - window[k - 1][1]) > 0.5]
U_SLOT = 160.0                          # slot end: above the raised cheek top, so the panel still drops in from above
slot = [P(U0, V_FRONT - GAP), P(U_SLOT, V_FRONT - GAP), P(U_SLOT, V_PLATE + GAP), P(U0, V_PLATE + GAP)]
# ---- front rail profile (goot_45): lip, floor at u = U0, wall behind the plate, solid to the table
UW, LIP_T, LIP_H, FLOOR_T, WALL_T = -1.5, 5.0, 8.0, 8.0, 7.0   # lip 8 mm above the panel edge (was 3; front panel cut-outs start 17.2 mm up)
VL, VB = V_FRONT - 0.5, V_PLATE + 0.5
ruv = [(U0 - FLOOR_T, VL - LIP_T), (U0 + LIP_H, VL - LIP_T), (U0 + LIP_H, VL), (U0, VL), (U0, VB), (UW, VB), (UW, VB + WALL_T)]
rail = [P(u, v) for u, v in ruv]
rail = [(rail[0][0], 0.0)] + rail + [(rail[-1][0], 0.0)]
# ---- rear piece profile: floor 4 mm, rear wall 4 mm (x -135..-131, z 0..82), front rib 16 x 12
# rear wall inner face at the IO board's rear edge + 0.5 (= where the connectors' front faces sit, io/build_io.py EDGE),
# 4 mm thick, but only 2 mm in the connector band (recess from outside = the case's 2 mm rear plate in its window), so
# USB-C mouths are flush, DIN plugs seat fully and the rocker / DC jack get their 2 mm panel
rear = [(-133, 0), (-133, 82), (-129, 82), (-129, 4), (-76, 4), (-76, 12), (-56, 12), (-56, 0)]
HOLE_CL = 0.4                           # printed cut-outs: + 0.4 on the FR4/aluminium plate sizes
YS = YP + 241.8                              # rear split: between the IN2 and OUT1 cut-outs
IO_X_REAR, IO_Y0, IO_TOP = -128.5, YP + 8.85, 45.6
L_ = json.load(open(os.path.join(D, "..", "rear_layout.json")))
io_posts = [(IO_Y0 + hx, IO_X_REAR + hy) for hx, hy in L_["io_holes"]]           # (y, x)
CV_Y0, CV_XR = IO_Y0 + 120.0, IO_X_REAR                                          # CV board in the IO gap 120..227
cv_holes = [(4.0, 4.0), (84.2, 6.5), (14.0, 46.5), (85.0, 46.5)]
cv_posts = [(CV_Y0 + hx, CV_XR + hy) for hx, hy in cv_holes]
# ---- dovetails (key: neck 6 at the face, head 9 at 4 mm; groove +0.15 per side, 4.2 deep); s = +1/-1 direction in y
def key(c, yface, sgn):
    a = 2.0 / 6.0
    return skxy([(c - 4 + a, yface - sgn), (c + 4 - a, yface - sgn), (c + 6, yface + 6 * sgn), (c - 6, yface + 6 * sgn)])
def groove(c, yface, sgn):              # yface = the face the groove opens on, sgn = direction into the material
    a = 2.0 / 6.2
    return skxy([(c - 4.15 + a, yface - sgn), (c + 4.15 - a, yface - sgn), (c + 6.15, yface + 6.2 * sgn), (c - 6.15, yface + 6.2 * sgn)])
C_RAIL, C_RIB, C_BLK = 15.0, -66.0, -126.0
# ---- CV beam: inverted U channel, top plate 2 mm (jack nuts + 10.5 mm standoffs as with the FR4 strip), front rib clear
# of the PCB top edge (the panel can still be lifted 8 mm over the lip), jacks straight behind their GP keys
CVL = json.load(open(os.path.join(D, "..", "cv_layout.json")))
GP_Y = [x + YP for x in CVL["gp_x"]]                 # case X -> stand y (panel left edge at YP)
SW_Y = [x + YP for x in CVL["switch_x"]]
SO_Y = [x + YP for x in CVL["jack_standoffs_x"]]
JB_Y0, JB_Y1 = CVL["jack_board_x"][0] + YP, CVL["jack_board_x"][1] + YP
B_XF, B_XR, B_ZT, B_ZB, B_PT, B_RT = -103.0, -139.5, 141.0, 124.0, 2.0, 5.0   # front / rear face, top, rib bottom, plate, ribs
B_XS = B_XF - B_RT - 1.0                     # strip front edge (jack board front edge at +0.5)
LED_X, JACK_X = B_XS - 7.0, B_XS - 19.0      # cv_layout: LED / switch row 7 mm, jack row 19 mm behind the strip front
C_CV, CV_SZ = -110.0, 132.5                  # beam <-> cheek dovetail centre (x), screw height
C_MID, M_X0 = -147.5, -155.5                 # middle joint block behind the rear rib: dovetail centre, rear face
END_W = 7.0                                  # solid end block next to each cheek (jack board ends at y 54 / 480.3)

cmds = []
def add(c, p): cmds.append({"command": c, "params": p})
def sketch(name, plane, pts):
    add("sketch.create", {"plane": plane, "name": name})
    add("sketch.line", {"points": pts, "closed": True})
    add("sketch.finish", {})
def ext(name, sk_, dist, op, start=0.0, body=None, targets=None):
    p = {"sketch": sk_, "distance": dist, "operation": op, "name": name}
    if start: p["start_offset"] = start
    if body: p["body_name"] = body
    if targets: p["targets"] = targets
    add("solid.extrude", p)
def xy(name, pts, z0, h, op, target):
    sketch(name + "_s", "XY", pts)
    ext(name, name + "_s", h, op, start=z0, targets=[target])

# ======== left cheek
sketch("Wang_s", "XZ", sk(outer)); ext("Wang", "Wang_s", T, "new", body="Wang_L")
sketch("Venster_s", "XZ", sk(window)); ext("Venster", "Venster_s", T, "cut", targets=["Wang_L"])
sketch("Sleuf_s", "XZ", sk(slot)); ext("Sleuf", "Sleuf_s", 3.3, "cut", start=T - 3.3, targets=["Wang_L"])
xy("Groef_rail", groove(C_RAIL, YI_L, -1), 0, 70, "cut", "Wang_L")
xy("Groef_rib", groove(C_RIB, YI_L, -1), 0, 30, "cut", "Wang_L")
xy("Groef_blok", groove(C_BLK, YI_L, -1), 0, 150, "cut", "Wang_L")
xy("Groef_cv", groove(C_CV, YI_L, -1), B_ZB, 30, "cut", "Wang_L")       # closed at the bottom: the beam rests on it
add("solid.box", {"length": 52, "width": 50, "height": 5, "corner": [-55, YI_L, 0], "operation": "join", "targets": ["Wang_L"], "name": "Voetflens"})
add("solid.fillet", {"edges": [[-55, YI_L + 50, 2.5], [-3, YI_L + 50, 2.5]], "radius": 8, "name": "Flenshoeken"})
add("solid.fillet", {"edges": [[wx, 2.0, wz] for wx, wz in window], "radius": 6, "name": "Vensterhoeken"})
# M3 screw cheek -> rail end (anti-lift): clearance 3.4 + counterbore 6.5 x 3 on the outer face, pilot 2.5 x 15 in the rail
SX, SZ = 27.0, 10.0                     # beside the dovetail (x 9..21), below the window (z 18), outside the slot
add("solid.cylinder", {"radius": 1.7, "height": T, "axis": "Y", "base": [SX, 0, SZ], "operation": "cut", "targets": ["Wang_L"], "name": "Schroefgat_wang"})
add("solid.cylinder", {"radius": 3.25, "height": 3, "axis": "Y", "base": [SX, 0, SZ], "operation": "cut", "targets": ["Wang_L"], "name": "Verzinking_wang"})
# M3 x 20 cheek -> rear piece, straight through the dovetail key (rib key z 0..12, corner block key z 0..40)
RIB_SZ, BLK_SZ = 6.0, 30.0
for nm, cx_, cz_ in (("rib", C_RIB, RIB_SZ), ("blok", C_BLK, BLK_SZ), ("cv", C_CV, CV_SZ)):
    add("solid.cylinder", {"radius": 1.7, "height": T, "axis": "Y", "base": [cx_, 0, cz_], "operation": "cut", "targets": ["Wang_L"], "name": "Schroefgat_wang_" + nm})
    add("solid.cylinder", {"radius": 3.25, "height": 3, "axis": "Y", "base": [cx_, 0, cz_], "operation": "cut", "targets": ["Wang_L"], "name": "Verzinking_wang_" + nm})
add("solid.mirror", {"bodies": ["Wang_L"], "plane": {"origin": [0, YC, 0], "normal": [0, 1, 0]}, "body_name": "Wang_R", "name": "Wang_rechts"})
# ======== front rail
sketch("Rail_s", "XZ", sk(rail))
ext("Rail_links", "Rail_s", YC - YI_L, "new", start=YI_L, body="Rail_L")
ext("Rail_rechts", "Rail_s", YI_R - YC, "new", start=YC, body="Rail_R")
xy("Rail_L_sleutel_wang", key(C_RAIL, YI_L, -1), 0, 20, "join", "Rail_L")
xy("Rail_L_sleutel_mid", key(C_RAIL, YC, +1), 0, 20, "join", "Rail_L")
xy("Rail_R_groef_mid", groove(C_RAIL, YC, +1), 0, 45, "cut", "Rail_R")
xy("Rail_R_sleutel_wang", key(C_RAIL, YI_R, +1), 0, 20, "join", "Rail_R")
add("solid.cylinder", {"radius": 1.25, "height": 15, "axis": "Y", "base": [SX, YI_L, SZ], "operation": "cut", "targets": ["Rail_L"], "name": "Voorgat_rail_L"})
add("solid.cylinder", {"radius": 1.25, "height": 15, "axis": "Y", "base": [SX, YI_R - 15, SZ], "operation": "cut", "targets": ["Rail_R"], "name": "Voorgat_rail_R"})
# M3 x 25 from the front through the middle dovetail (pins it against sliding up), thread in the back wall of Rail_R
YM = YC + 3.0                           # middle of the 6 mm deep key
add("solid.cylinder", {"radius": 1.25, "height": 8.5, "axis": "X", "base": [1.0, YM, SZ], "operation": "cut", "targets": ["Rail_R"], "name": "Voorgat_midden"})
add("solid.cylinder", {"radius": 1.6, "height": 24.5, "axis": "X", "base": [9.0, YM, SZ], "operation": "cut", "targets": ["Rail_L", "Rail_R"], "name": "Schroefgat_midden"})
add("solid.cylinder", {"radius": 3.25, "height": 7, "axis": "X", "base": [26.14, YM, SZ], "operation": "cut", "targets": ["Rail_L", "Rail_R"], "name": "Verzinking_midden"})
# ======== cap strip on the panel's top edge (2 halves, 2026-12-23): the 3 printed panel pieces were loose at the OLED
# row (no support there). Inverted U over the top edge of panel + switch plate: front lip 3 mm presses the pieces flat
# against the plate, rear leg behind the plate keeps them in line. No screws/grooves: it cannot move in v (straddles
# the stack), the 45 deg slope holds it down on the edge, the cheeks / the other half stop it in y. Lowered on after the
# panel; the cheeks need no change.
CAP_G, CAP_T, CAP_LIP, CAP_LEG = 0.2, 3.0, 5.0, 2.9      # clearance, top thickness, lip / rear leg depth below the edge
U_CI = U_TOP + CAP_G; U_CO = U_CI + CAP_T
cap_uv = [(U_CI - CAP_LIP, V_FRONT - CAP_G - 3.0), (U_CO, V_FRONT - CAP_G - 3.0), (U_CO, V_PLATE + CAP_G + 3.0),
          (U_CI - CAP_LEG, V_PLATE + CAP_G + 3.0), (U_CI - CAP_LEG, V_PLATE + CAP_G), (U_CI, V_PLATE + CAP_G),
          (U_CI, V_FRONT - CAP_G), (U_CI - CAP_LIP, V_FRONT - CAP_G)]
sketch("Kap_s", "XZ", sk([P(u, v) for u, v in cap_uv]))
ext("Kap_links", "Kap_s", (YC - 0.15) - (YI_L + 0.3), "new", start=YI_L + 0.3, body="Kap_L")
ext("Kap_rechts", "Kap_s", (YI_R - 0.3) - (YC + 0.15), "new", start=YC + 0.15, body="Kap_R")
# ======== CV beam (2 halves, split at YC; the jack board spans the split and is screwed to both)
beam = [(B_XF, B_ZB), (B_XF, B_ZT), (B_XR, B_ZT), (B_XR, B_ZB), (B_XR + B_RT, B_ZB), (B_XR + B_RT, B_ZT - B_PT),
        (B_XF - B_RT, B_ZT - B_PT), (B_XF - B_RT, B_ZB)]
sketch("CV_balk_s", "XZ", sk(beam))
ext("CV_balk_links", "CV_balk_s", YC - YI_L, "new", start=YI_L, body="CV_L")
ext("CV_balk_rechts", "CV_balk_s", YI_R - YC, "new", start=YC, body="CV_R")
BH = B_ZT - B_ZB
add("solid.box", {"length": B_XF - B_XR, "width": END_W, "height": BH, "corner": [B_XR, YI_L, B_ZB], "operation": "join", "targets": ["CV_L"], "name": "CV_eindblok_L"})
add("solid.box", {"length": B_XF - B_XR, "width": END_W, "height": BH, "corner": [B_XR, YI_R - END_W, B_ZB], "operation": "join", "targets": ["CV_R"], "name": "CV_eindblok_R"})
add("solid.box", {"length": B_XR - M_X0, "width": 10, "height": BH, "corner": [M_X0, YC - 10, B_ZB], "operation": "join", "targets": ["CV_L"], "name": "CV_midblok_L"})
add("solid.box", {"length": B_XR - M_X0, "width": 10, "height": BH, "corner": [M_X0, YC, B_ZB], "operation": "join", "targets": ["CV_R"], "name": "CV_midblok_R"})
xy("CV_L_sleutel_wang", key(C_CV, YI_L, -1), B_ZB, BH, "join", "CV_L")
xy("CV_R_sleutel_wang", key(C_CV, YI_R, +1), B_ZB, BH, "join", "CV_R")
xy("CV_L_sleutel_mid", key(C_MID, YC, +1), B_ZB, BH, "join", "CV_L")
xy("CV_R_groef_mid", groove(C_MID, YC, +1), B_ZB, BH, "cut", "CV_R")
def half_cv(y): return "CV_L" if y < YC else "CV_R"
for k, y in enumerate(GP_Y):                 # jacks 6.4 / LEDs 3.3 through the top plate (FR4 strip 6.2 / 3.1 + 0.2 for printed holes)
    add("solid.cylinder", {"radius": 3.2, "height": 4, "base": [JACK_X, y, B_ZT - 3], "operation": "cut", "targets": [half_cv(y)], "name": "CV_jack%d" % (k + 1)})
    add("solid.cylinder", {"radius": 1.65, "height": 4, "base": [LED_X, y, B_ZT - 3], "operation": "cut", "targets": [half_cv(y)], "name": "CV_led%d" % (k + 1)})
for k, y in enumerate(SW_Y):                 # uni/bipolar slide switch knob slots (as the strip: 4.6 along the row x 4.2)
    add("solid.box", {"length": 4.4, "width": 4.8, "height": 4, "corner": [LED_X - 2.2, y - 2.4, B_ZT - 3], "operation": "cut", "targets": [half_cv(y)], "name": "CV_schuif%d" % (k + 1)})
for k, y in enumerate(SO_Y):                 # M3 to the jack board's standoffs
    add("solid.cylinder", {"radius": 1.7, "height": 4, "base": [JACK_X, y, B_ZT - 3], "operation": "cut", "targets": [half_cv(y)], "name": "CV_bus%d" % (k + 1)})
# M3 x 20 pilots: cheek screws into the end blocks, middle screw from the rear through the middle dovetail
add("solid.cylinder", {"radius": 1.25, "height": 13, "axis": "Y", "base": [C_CV, YI_L - 6, CV_SZ], "operation": "cut", "targets": ["CV_L"], "name": "Voorgat_cv_L"})
add("solid.cylinder", {"radius": 1.25, "height": 13, "axis": "Y", "base": [C_CV, YI_R + 6 - 13, CV_SZ], "operation": "cut", "targets": ["CV_R"], "name": "Voorgat_cv_R"})
add("solid.cylinder", {"radius": 1.6, "height": 15, "axis": "X", "base": [M_X0 - 0.5, YC + 3, CV_SZ], "operation": "cut", "targets": ["CV_L", "CV_R"], "name": "Schroefgat_cv_midden"})
add("solid.cylinder", {"radius": 1.25, "height": 6.5, "axis": "X", "base": [C_MID + 6, YC + 3, CV_SZ], "operation": "cut", "targets": ["CV_R"], "name": "Voorgat_cv_midden"})
# ======== rear piece
sketch("Achter_s", "XZ", sk(rear))
ext("Achter_links", "Achter_s", YS - YI_L, "new", start=YI_L, body="Achter_L")
ext("Achter_rechts", "Achter_s", YI_R - YS, "new", start=YS, body="Achter_R")
BLK_T = 9.0                             # corner block thickness (was 5): room for the M3 x 20 thread
add("solid.box", {"length": 14, "width": BLK_T, "height": 40, "corner": [-133, YI_L, 0], "operation": "join", "targets": ["Achter_L"], "name": "Blok_L"})
add("solid.box", {"length": 14, "width": BLK_T, "height": 40, "corner": [-133, YI_R - BLK_T, 0], "operation": "join", "targets": ["Achter_R"], "name": "Blok_R"})
xy("Achter_L_sleutel_blok", key(C_BLK, YI_L, -1), 0, 40, "join", "Achter_L")
xy("Achter_L_sleutel_rib", key(C_RIB, YI_L, -1), 0, 12, "join", "Achter_L")
xy("Achter_L_sleutel_mid", key(C_RIB, YS, +1), 0, 12, "join", "Achter_L")
xy("Achter_R_groef_mid", groove(C_RIB, YS, +1), 0, 20, "cut", "Achter_R")
xy("Achter_R_sleutel_blok", key(C_BLK, YI_R, +1), 0, 40, "join", "Achter_R")
xy("Achter_R_sleutel_rib", key(C_RIB, YI_R, +1), 0, 12, "join", "Achter_R")
# pilots 2.5 for the cheek screws (key + rib 16 deep, key + block 14 deep, blind)
for nm, cx_, cz_, h in (("rib", C_RIB, RIB_SZ, 16.0), ("blok", C_BLK, BLK_SZ, 14.0)):
    add("solid.cylinder", {"radius": 1.25, "height": h, "axis": "Y", "base": [cx_, YI_L - 6, cz_], "operation": "cut", "targets": ["Achter_L"], "name": "Voorgat_achter_L_" + nm})
    add("solid.cylinder", {"radius": 1.25, "height": h, "axis": "Y", "base": [cx_, YI_R + 6 - h, cz_], "operation": "cut", "targets": ["Achter_R"], "name": "Voorgat_achter_R_" + nm})
# M3 x 20 from the front face of the rib (x -56) through the middle dovetail key, thread in the rib's back wall
YSM = YS + 3.0
add("solid.cylinder", {"radius": 1.6, "height": 17, "axis": "X", "base": [-72, YSM, RIB_SZ], "operation": "cut", "targets": ["Achter_L", "Achter_R"], "name": "Schroefgat_achter_midden"})
add("solid.cylinder", {"radius": 1.25, "height": 5, "axis": "X", "base": [-76.5, YSM, RIB_SZ], "operation": "cut", "targets": ["Achter_R"], "name": "Voorgat_achter_midden"})
def half(y): return "Achter_L" if y < YS else "Achter_R"
for i, (y, x) in enumerate(io_posts):
    add("solid.cylinder", {"radius": 3.5, "height": 40, "base": [x, y, 4], "operation": "join", "targets": [half(y)], "name": "IO_paal%d" % (i + 1)})
    add("solid.cylinder", {"radius": 1.25, "height": 12.5, "base": [x, y, 31.6], "operation": "cut", "targets": [half(y)], "name": "IO_gat%d" % (i + 1)})
for i, (y, x) in enumerate(cv_posts):
    add("solid.cylinder", {"radius": 3.5, "height": 10, "base": [x, y, 4], "operation": "join", "targets": [half(y)], "name": "CV_paal%d" % (i + 1)})
    add("solid.cylinder", {"radius": 1.25, "height": 9.5, "base": [x, y, 4.6], "operation": "cut", "targets": [half(y)], "name": "CV_gat%d" % (i + 1)})
for it in L_["items"]:
    y, z, h = it["x"] + YP - 1.15, it["z"], it["hole"]
    nm = "Gat_" + it["name"].replace(" ", "_")
    if "d" in h:
        add("solid.cylinder", {"radius": (h["d"] + HOLE_CL) / 2, "height": 8, "axis": "X", "base": [-137, y, z], "operation": "cut", "targets": [half(y)], "name": nm})
    else:
        add("solid.box", {"length": 8, "width": h["w"] + HOLE_CL, "height": h["h"] + HOLE_CL, "corner": [-137, y - (h["w"] + HOLE_CL) / 2, z - (h["h"] + HOLE_CL) / 2], "operation": "cut", "targets": [half(y)], "name": nm})
RW = L_["rear_window"]                  # case X0, Z0, X1, Z1 of the rear plate window -> recess 2 mm deep from outside
for nm, y0, y1 in (("L", RW[0] + YP - 1.15, YS), ("R", YS, RW[2] + YP - 1.15)):
    add("solid.box", {"length": 2.5, "width": y1 - y0, "height": RW[3] - RW[1], "corner": [-133.5, y0, RW[1]], "operation": "cut", "targets": ["Achter_" + nm], "name": "Achterwand_venster_" + nm})
# ======== reference bodies (not printed): panel + plate strip, PCBs, IO board
ref_p = [P(-17.25, -14.7), P(131.2, -14.7), P(131.2, -6.7), P(-17.25, -6.7)]
ref_b = [P(0, -6.7), P(126, -6.7), P(126, 0), P(0, 0)]
sketch("Ref_paneel_s", "XZ", sk(ref_p)); ext("Ref_paneel", "Ref_paneel_s", 478.7, "new", start=YP, body="Ref_paneel")
sketch("Ref_pcb_s", "XZ", sk(ref_b)); ext("Ref_pcbs", "Ref_pcb_s", 464.3, "new", start=YP + 4.67, body="Ref_pcbs")
add("solid.box", {"length": 24, "width": JB_Y1 - JB_Y0, "height": 1.6, "corner": [B_XS - 24.5, JB_Y0, B_ZT - B_PT - 10.5 - 1.6], "operation": "new", "body_name": "Ref_cvjack", "name": "Ref_cvjack"})
add("solid.box", {"length": 62, "width": 462.714, "height": 1.6, "corner": [IO_X_REAR, IO_Y0, 44.0], "operation": "new", "body_name": "Ref_io", "name": "Ref_io"})
json.dump({"commands": cmds}, open(os.path.join(D, "synthstand_45_build.json"), "w"), indent=1)
print("window", [(round(a, 1), round(b, 1)) for a, b in window])
print("steps", len(cmds), "io posts", [(round(y, 1), round(x, 1)) for y, x in io_posts])
