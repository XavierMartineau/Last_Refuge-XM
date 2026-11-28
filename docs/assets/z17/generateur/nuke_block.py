
# =====================================================================================================
#  ZONE 11 — CAVERNE DE L'OGIVE (derrière la porte blindée du sas technique, zone 9)
# =====================================================================================================
print('nuke cavern...')
S_.material('Panneau_Radiation', tex=tex('panneau_radiation', CT.radiation_sign()), rough=.6)
S_.material('Trefle_Radiation', tex=tex('trefle_radiation', CT.radiation_sign(512, False)), rough=.6)
S_.material('Bombe_Marquage', tex=tex('bombe_marquage', TX.stencil_text('W-17  MK.IX', 1024, 192, (235, 230, 215)), 'PNG'), rough=.7, alpha='BLEND')
S_.material('Mot_Silo', tex=tex('mot_silo', CT.wall_words(['SILO', 'W-17'], 1024, 512, (225, 220, 205))), rough=.85, alpha='BLEND')
S_.material('Bombe_Danger', tex=tex('bombe_danger', TX.stencil_text('NE PAS MANIPULER', 1024, 160, (235, 205, 40)), 'PNG'), rough=.7, alpha='BLEND')
pm('Bombe_Peinture', seed=181, paint=(88, 94, 82), under=(55, 52, 46), chip=0.86)
pm('Bombe_Nez', seed=182, paint=(52, 55, 54), under=(40, 38, 35), chip=0.85)
S_.material('Screen_K_armement', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('screen_armement', text_screen(
    ['OGIVE ........ W-17 MK.IX', 'ETAT ......... VERROUILLEE', 'CLE A ........ ABSENTE', 'CLE B ........ ABSENTE', 'SEQUENCE ..... 00:00:00'],
    [(255, 200, 60), (255, 70, 55), (255, 70, 55), (255, 70, 55), (255, 200, 60)], bg=(18, 6, 4), title='CONTROLE ARMEMENT')), emis_strength=1.7, rough=.2)
for nm_ in ('Panneau_Radiation', 'Trefle_Radiation'): TEXT_MATS.add(nm_)

NV = grp('Zone_11_Silo_Ogive', zone=11)

# ---- opening in the sas end wall (replaces the solid wall behind the blast door)
for z0_, z1_ in ((ZL - .3, -9.8), (-7.2, ZR + .3)): box(NV, 'Wall_Dark', I4, (X1 + .45, CH / 2, (z0_ + z1_) / 2), (.3, CH, z1_ - z0_), world=4)
box(NV, 'Wall_Dark', I4, (X1 + .45, (FY + 2.55 + CH) / 2, ZC), (.3, CH - FY - 2.55, 2.6), world=4)

# ---- steel passage from the blast door to the cavern mouth
PX0_, PX1_ = X1 + .6, 37.6
box(NV, 'Grating', I4, ((PX0_ + PX1_) / 2, FY - .02, ZC), (PX1_ - PX0_, .04, ZR - ZL), world=.5)
box(NV, 'Floor_Concrete', I4, ((PX0_ + PX1_) / 2, FY - .3, ZC), (PX1_ - PX0_, .5, ZR - ZL + .6), world=4)
for z_ in (ZL - .15, ZR + .15): box(NV, 'Wall_Plates', I4, ((PX0_ + PX1_) / 2, CH / 2, z_), (PX1_ - PX0_, CH, .3), world=4)
box(NV, 'Wall_Dark', I4, ((PX0_ + PX1_) / 2, CH + .15, ZC), (PX1_ - PX0_, .3, ZR - ZL + .6), world=4)
for x_ in np.arange(PX0_ + .6, PX1_, 1.2):
    S_.add(NV, 'Metal_Dark', torus_geom(1.0, .08, 16, 6, pi), C(T(x_, CH - 1.0, ZC), Ry(pi / 2)))
    for z_ in (ZL + .05, ZR - .05): box(NV, 'Metal_Dark', I4, (x_, CH / 2, z_), (.16, CH, .1))
box(NV, 'Light_Red', I4, ((PX0_ + PX1_) / 2, CH - .06, ZC), (2.4, .05, .12))
for z_ in (ZL + .2, ZR - .2): pipe_run(NV, 'Pipe_Black', [(PX0_, CH - .35, z_), (PX1_, CH - .35, z_)], .07, 2.0)
for z_ in (ZL + .02, ZR - .02):
    Fw_ = frame((0, 0, z_), (1, 0, 0) if z_ < ZC else (-1, 0, 0), (0, 1, 0), (0, 0, 1) if z_ < ZC else (0, 0, -1))
    quad(NV, 'Panneau_Radiation', C(Fw_, T(35.6 if z_ < ZC else -35.6, 1.9, .01)), (0, 0, 0), .8, .8)
cg_ = grp('Zone11_Col_Passage-colonly', parent=NV, collider=True); box(cg_, 'Collider', I4, ((PX0_ + PX1_) / 2, FY - .1, ZC), (PX1_ - PX0_ + .4, .2, ZR - ZL))


# ---- silo control room (the warhead is only visible through the armoured window)
RX0, RX1, RZ0, RZ1, RH_ = PX1_, 45.0, ZC - 4.1, ZC + 4.1, FY + 3.6
SC = grp('Salle_Controle_Silo', parent=NV)
box(SC, 'Sol_Mouille', I4, ((RX0 + RX1) / 2, FY - .1, ZC), (RX1 - RX0 + .4, .2, RZ1 - RZ0 + .6), world=4)
box(SC, 'Wall_Dark', I4, ((RX0 + RX1) / 2, RH_ + .1, ZC), (RX1 - RX0 + .8, .2, RZ1 - RZ0 + .8), world=4)
WZ(SC, RZ0, 1, RX0, RX1 + .4, y0=FY, y1=RH_); WZ(SC, RZ1, -1, RX0, RX1 + .4, y0=FY, y1=RH_)
WX(SC, RX0, 1, RZ0, RZ1, [(ZL, ZR, FY, CH)], y0=FY, y1=RH_)
WIN_Z0, WIN_Z1, WIN_Y0, WIN_Y1 = ZC - 2.8, ZC + 2.8, FY + .9, FY + 3.0
FEs = WX(SC, RX1, -1, RZ0, RZ1, [(WIN_Z0, WIN_Z1, WIN_Y0, WIN_Y1)], y0=FY, y1=RH_)
cg_ = grp('Zone11_Col_Sol_Controle-colonly', parent=SC, collider=True); box(cg_, 'Collider', I4, ((RX0 + RX1) / 2, FY - .1, ZC), (RX1 - RX0, .2, RZ1 - RZ0))
cg_ = grp('Zone11_Col_Vitre_Silo-colonly', parent=SC, collider=True); box(cg_, 'Collider', I4, (RX1 + .2, (WIN_Y0 + WIN_Y1) / 2, ZC), (.4, WIN_Y1 - WIN_Y0, WIN_Z1 - WIN_Z0))
# armoured window : thick glass, bars, embrasure that closes the gap up to the silo wall
WG = grp('Vitre_Blindee_Silo', parent=SC, interactive='window')
quad(WG, 'Verre_Cellule', C(T(RX1 + .25, (WIN_Y0 + WIN_Y1) / 2, ZC), Ry(-pi / 2)), (0, 0, 0), WIN_Z1 - WIN_Z0, WIN_Y1 - WIN_Y0)
for z_ in np.linspace(WIN_Z0, WIN_Z1, 8): box(WG, 'Metal_Dark', I4, (RX1 + .1, (WIN_Y0 + WIN_Y1) / 2, z_), (.12, WIN_Y1 - WIN_Y0, .08))
for y_ in (WIN_Y0, (WIN_Y0 + WIN_Y1) / 2, WIN_Y1): box(WG, 'Metal_Dark', I4, (RX1 + .1, y_, ZC), (.14, .1, WIN_Z1 - WIN_Z0 + .1))
for k in range(16): sph(WG, 'Chrome', I4, (RX1 + .02, WIN_Y0 - .12 if k < 8 else WIN_Y1 + .12, WIN_Z0 + (k % 8) * (WIN_Z1 - WIN_Z0) / 7), .03, 6, 4)
SCX, SR_, SBOT, STOP = 51.8, 6.0, -16.0, 13.0                     # silo shaft (centre x, radius, bottom, top)
EMB = 47.2
for (a, b_, c_, d_) in ((WIN_Z0 - .3, WIN_Z0, WIN_Y0 - .3, WIN_Y1 + .3), (WIN_Z1, WIN_Z1 + .3, WIN_Y0 - .3, WIN_Y1 + .3),
                        (WIN_Z0, WIN_Z1, WIN_Y0 - .3, WIN_Y0), (WIN_Z0, WIN_Z1, WIN_Y1, WIN_Y1 + .3)):
    box(SC, 'Beton_Barriere', I4, ((RX1 + EMB) / 2, (c_ + d_) / 2, (a + b_) / 2), (EMB - RX1, d_ - c_, b_ - a))
quad(SC, 'Mot_Silo', C(FEs, T(WIN_Z0 - .75, FY + 2.4, .02)), (0, 0, 0), 1.0, .5)
quad(SC, 'Panneau_Radiation', C(FEs, T(WIN_Z1 + .75, FY + 2.3, .02)), (0, 0, 0), .7, .7)
for z_ in (WIN_Z0 - .7, WIN_Z1 + .7): sph(SC, 'Light_Red', FEs, (z_, FY + 3.2, .08), .08)
# arming console in front of the window
AC = grp('Console_Armement', (RX1 - 1.6, FY, ZC), SC, interactive='arming_console', state='locked')
Bc = C(T(RX1 - 1.3, FY, ZC), Ry(-pi / 2))
console_row(AC, Bc, 4, 'Console_Armement')
for i, nm in enumerate(('Cle_Armement_A', 'Cle_Armement_B')):
    Bk = C(Bc, T(-1.6 + i * 3.2, .82, .1))
    box(AC, 'Metal_Dark', Bk, (0, .02, 0), (.22, .04, .22))
    kg = grp(nm, tuple(_W(Bk, (0, .05, 0))), AC, interactive='key_switch', state='out', requires='cle_' + nm[-1].lower(), axis_vec=[0, 1, 0])
    cyl(kg, 'Brass', Bk, (0, .04, 0), (0, .14, 0), .02, 8); box(kg, 'Brass', Bk, (0, .17, 0), (.09, .06, .015))
    led(f'LED_{nm}', AC, _W(Bk, (.08, .05, .08)), 'red', .014)
CV = grp('Bouton_Mise_A_Feu_Capot', tuple(_W(Bc, (0, .82, .25))), AC, interactive='cover', state='closed', hinge_axis=[0, 0, 1])
box(CV, 'Glass', Bc, (0, .9, .25), (.26, .14, .26))
button('Bouton_Mise_A_Feu', AC, C(Bc, T(0, .81, .25)), 'red')
for i in range(2): chair(SC, at(RX1 - 2.6, FY, ZC - 1.1 + i * 2.2, pi / 2 + rng.normal(0, .2)))
FWs = FW(RX0)
FSs = FS(RZ0)
screen('Ecran_Armement', SC, C(FSs, T(41.3, FY + 2.0, .1)), 1.8, 1.0, 'armement'); box(SC, 'Metal_Dark', FSs, (41.3, FY + 2.0, .05), (1.95, 1.15, .08))
for i in range(4): cctv_monitor(SC, FN(RZ1), -39.2 - i * .8, FY + 1.8 + (i % 2) * .0, .1, i + 9, .7, .5)
B = C(FN(RZ1), T(-40.3, FY, .45)); desk(SC, B, 3.4, .7)
for i in range(3): box(SC, 'Gris_Radio', B, (-1.2 + i * 1.2, .9, -.1), (.5, .26, .35))
for i in range(2): rack(SC, C(FS(RZ0), T(38.6 + i * .68, FY, .45)), i)
for x_ in (39.5, 43.0): box(SC, 'Light_Red', I4, (x_, RH_ - .05, ZC), (1.2, .04, .14))
beacon('Gyrophare_Salle_Silo', SC, (RX1 - .4, RH_ - .25, RZ1 - .4))
S_.light('Point_Salle_Controle_Silo', 'point', ((RX0 + RX1) / 2, RH_ - .5, ZC), (1, .35, .2), 40, 14)

# ---- silo shaft : closed concrete cylinder (inward faces), window hole only
def silo_fn(s, t):
    ph = -2 * pi * s; y = SBOT + (STOP - SBOT) * t
    return (SCX + SR_ * math.cos(ph), y, ZC + SR_ * math.sin(ph)), (s * 2 * pi * SR_ / 4.0, y / 4.0)
SNU, SNV = 64, 30
def silo_skip(i, j):
    (x, y, z), _ = silo_fn((i + .5) / SNU, (j + .5) / SNV)
    return x < SCX - 3 and abs(z - ZC) < WIN_Z1 - ZC + .1 and WIN_Y0 - .2 < y < WIN_Y1 + .2
SL = grp('Silo_Puits', parent=NV)
S_.add(SL, 'Floor_Concrete', grid_geom(SNU, SNV, silo_fn, 4.0, silo_skip))
S_.add(SL, 'Floor_Concrete', cyl_geom(SR_ + .05, SR_ + .05, .4, 48, True, 4.0), T(SCX, SBOT - .2, ZC))                 # floor
for y_ in np.arange(SBOT + 2.0, STOP, 3.0):                                                                           # ribs + lamp ring
    if WIN_Y0 - .6 < y_ < WIN_Y1 + .6: continue
    S_.add(SL, 'Metal_Dark', torus_geom(SR_ - .08, .09, 48, 6), C(T(SCX, y_, ZC), Rx(pi / 2)))
for k in range(8):                                                                                                     # vertical guide rails
    a = k * pi / 4 + pi / 8; x_, z_ = SCX + (SR_ - .15) * math.cos(a), ZC + (SR_ - .15) * math.sin(a)
    if x_ < SCX - 3 and abs(z_ - ZC) < 3.2: continue
    box(SL, 'Metal_Steel', I4, (x_, (SBOT + STOP) / 2, z_), (.2, STOP - SBOT, .2), Ry(-a))
for y_ in (-9.5, 7.5):
    for k in range(10):
        a = k * 2 * pi / 10; x_, z_ = SCX + (SR_ - .25) * math.cos(a), ZC + (SR_ - .25) * math.sin(a)
        S_.add(SL, 'Light_Warm', cyl_geom(.12, .12, .2, 10), C(T(x_, y_, z_), Ry(-a), Rz(pi / 2)))
# closed blast lid at the top (two halves) + hazard underside
for s_ in (-1, 1):
    box(SL, 'Door_Blast', I4, (SCX, STOP + .4, ZC + s_ * SR_ / 2), (2 * SR_ + .6, .8, SR_ + .3))
    box(SL, 'Hazard_Stripes', I4, (SCX, STOP - .01, ZC + s_ * SR_ / 2), (2 * SR_, .02, SR_), world=1)
for k in range(4): sph(SL, 'Light_Red', I4, (SCX + (SR_ - .4) * math.cos(k * pi / 2 + .4), STOP - .3, ZC + (SR_ - .4) * math.sin(k * pi / 2 + .4)), .14)
# service platforms (rings) + umbilical arms
for y_ in (-4.0, -10.0):
    S_.add(SL, 'Grating', annulus_geom(2.6, SR_ - .1, 48, 10), C(T(SCX, y_, ZC), Rx(-pi / 2)))
    S_.add(SL, 'Yellow_Paint', torus_geom(2.65, .03, 48, 6), C(T(SCX, y_ + 1.0, ZC), Rx(pi / 2)))
    for k in range(12):
        a = k * pi / 6; cyl(SL, 'Yellow_Paint', I4, (SCX + 2.65 * math.cos(a), y_, ZC + 2.65 * math.sin(a)), (SCX + 2.65 * math.cos(a), y_ + 1.0, ZC + 2.65 * math.sin(a)), .02, 4)
        cyl(SL, 'Metal_Dark', I4, (SCX + 2.8 * math.cos(a), y_ - .05, ZC + 2.8 * math.sin(a)), (SCX + (SR_ - .1) * math.cos(a), y_ - 1.2, ZC + (SR_ - .1) * math.sin(a)), .05, 6)
for k, (a, y_) in enumerate(((pi * .3, 0.0), (pi * 1.25, -2.5), (pi * .75, -7.0))):
    p_ = (SCX + (SR_ - .2) * math.cos(a), y_, ZC + (SR_ - .2) * math.sin(a)); q_ = (SCX + 1.9 * math.cos(a), y_ - .5, ZC + 1.9 * math.sin(a))
    box(SL, 'Metal_Dark', I4, tuple((np.array(p_) + np.array(q_)) / 2), (np.linalg.norm(np.array(p_) - np.array(q_)), .3, .4), Ry(-a))
    for j in range(3): catenary(SL, (p_[0], p_[1] + .3 - j * .1, p_[2]), (q_[0], q_[1] - .1, q_[2]), .5, 'Cable_Rouge' if j == 1 else 'Rubber_Black', .04)
for y_ in np.arange(SBOT + .5, STOP - .5, .4):                                                                         # wall ladder
    a = pi * .5; cyl(SL, 'Metal_Steel', I4, (SCX - .25, y_, ZC + SR_ - .25), (SCX + .25, y_, ZC + SR_ - .25), .02, 4)
for dx in (-.25, .25): cyl(SL, 'Metal_Steel', I4, (SCX + dx, SBOT, ZC + SR_ - .25), (SCX + dx, STOP, ZC + SR_ - .25), .03, 6)
box(SL, 'Grating', I4, (SCX, SBOT + .03, ZC), (5.0, .06, 5.0), world=.5)
S_.light('Spot_Silo_1', 'spot', (SCX - 4.5, 9.0, ZC - 2.5), (1, .9, .75), 420, 34, (SCX, -2.0, ZC), .35, .8)
S_.light('Spot_Silo_2', 'spot', (SCX + 4.5, -12.0, ZC + 2.5), (1, .35, .2), 300, 30, (SCX, -2.0, ZC), .4, .9)

# ---- the warhead, standing vertical (nose up, visible through the window)
print('  warhead...')
BL, BR_ = 15.0, 1.9
NOSE_Y = FY + 3.6
def lathe_x(prof, seg=40):
    P, N, U, I = [], [], [], []
    for j, (x, r) in enumerate(prof):
        xa, ra = prof[max(0, j - 1)]; xb, rb = prof[min(len(prof) - 1, j + 1)]
        dx, dr = xb - xa, rb - ra; nl = math.hypot(dx, dr) + 1e-9
        for i in range(seg + 1):
            a = 2 * pi * i / seg; ca, sa = math.cos(a), math.sin(a)
            P.append((x, r * ca, r * sa)); N.append((-dr / nl, dx / nl * ca, dx / nl * sa)); U.append((i / seg * 2 * pi * BR_ / 2, x / 2))
    for j in range(len(prof) - 1):
        for i in range(seg):
            a_ = j * (seg + 1) + i; b_ = a_ + seg + 1; I += [a_, a_ + 1, b_, a_ + 1, b_ + 1, b_]
    return Geom(P, N, U, I)
nose = [(0, .0), (.08, .35), (.4, .8), (1.0, 1.2), (1.8, 1.52), (2.8, 1.76), (3.8, 1.88), (4.6, BR_)]
body = [(4.6, BR_), (11.6, BR_)]
tail = [(11.6, BR_), (12.6, 1.75), (13.6, 1.35), (14.4, 1.0), (BL, .85)]
BM = grp('Ogive_Nucleaire_W17', (SCX, NOSE_Y - BL / 2, ZC), NV, interactive='nuke', state='verrouillee', armed=False)
Mb = C(T(SCX, NOSE_Y, ZC), Rz(-pi / 2), Rx(pi))               # local x = down the axis, local +z faces the window (-x world)
S_.add(BM, 'Bombe_Nez', lathe_x(nose, 40), Mb); S_.add(BM, 'Bombe_Peinture', lathe_x(body, 40), Mb); S_.add(BM, 'Bombe_Peinture', lathe_x(tail, 40), Mb)
S_.add(BM, 'Metal_Dark', cyl_geom(.85, .85, .06, 32), C(Mb, T(BL + .03, 0, 0), Rz(pi / 2)))
for xb in (4.65, 7.2, 9.6, 11.55):
    S_.add(BM, 'Metal_Dark', torus_geom(BR_ + .01, .035, 48, 6), C(Mb, T(xb, 0, 0), Ry(pi / 2)))
    for k in range(24): a = k * pi / 12; sph(BM, 'Chrome', Mb, (xb + .1, (BR_ + .01) * math.sin(a), (BR_ + .01) * math.cos(a)), .028, 6, 4)
for xb, w in ((5.4, .5), (10.8, .5)):
    S_.add(BM, 'Hazard_Stripes', cyl_geom(BR_ + .012, BR_ + .012, w, 48, False, .6), C(Mb, T(xb, 0, 0), Rz(pi / 2)))
for k in range(4):
    a = k * pi / 2 + pi / 4; Mf = C(Mb, T(12.2, 0, 0), Rx(a))
    S_.add(BM, 'Bombe_Peinture', extrude_geom([(0, 1.6), (3.1, 1.0), (3.1, 3.4), (1.6, 3.4)], .12), C(Mf, T(0, 0, -.06)))
S_.add(BM, 'Bombe_Peinture', cyl_geom(3.15, 3.15, .55, 48, False, 1.0), C(Mb, T(14.6, 0, 0), Rz(pi / 2)))
S_.add(BM, 'Bombe_Peinture', cyl_geom(3.0, 3.0, .55, 48, False, 1.0, inside=True), C(Mb, T(14.6, 0, 0), Rz(pi / 2)))
for xb, sd in ((8.2, 1), (6.0, -1)):
    box(BM, 'Bombe_Nez', C(Mb, Rx(sd * .9)), (xb, BR_ + .005, 0), (1.1, .03, .7))
# markings facing the window : text runs along the axis (vertical)
for xb, mat, w, h in ((7.6, 'Bombe_Marquage', 4.0, .75), (7.6, 'Bombe_Danger', 3.6, .56)):
    yy = .45 if mat == 'Bombe_Marquage' else -.35
    zz = math.sqrt(BR_ ** 2 - yy ** 2) + .012; tilt = math.asin(yy / BR_)
    quad(BM, mat, C(Mb, T(xb, yy, zz), Rx(-tilt)), (0, 0, 0), w, h)
quad(BM, 'Trefle_Radiation', C(Mb, T(2.9, 0, 1.68)), (0, 0, 0), .9, .9)
quad(BM, 'Trefle_Radiation', C(Mb, T(10.0, 0, BR_ + .02)), (0, 0, 0), 1.2, 1.2)
# launch ring / support at the base
TAIL_Y = NOSE_Y - BL
S_.add(NV, 'Metal_Dark', cyl_geom(3.6, 3.6, 1.2, 40, True, 1.0), T(SCX, TAIL_Y - .6, ZC))
for k in range(6):
    a = k * pi / 3; cyl(NV, 'Yellow_Paint', I4, (SCX + 3.3 * math.cos(a), SBOT, ZC + 3.3 * math.sin(a)), (SCX + 3.3 * math.cos(a), TAIL_Y - 1.2, ZC + 3.3 * math.sin(a)), .25, 8)
beacon('Gyrophare_Ogive', NV, (SCX - 3.0, STOP - .6, ZC + 3.5))

S_.camera('Vue_37_Salle_Controle_Silo', (RX0 + .8, FY + 1.75, ZC + 3.2), (RX1 + 4.0, FY + 1.6, ZC - .5))
S_.camera('Vue_38_Silo_Vue_Fenetre', (RX1 - .6, FY + 1.75, ZC + .6), (SCX, FY + 1.0, ZC))
S_.camera('Vue_39_Console_Armement', (RX1 - 3.0, FY + 1.8, ZC), (RX1 - 1.0, FY + .9, ZC))
S_.camera('Vue_40_Silo_Interieur', (SCX + 4.8, -4.0 + 1.7, ZC - 2.6), (SCX, NOSE_Y - 4.0, ZC))
grp('Spawn_Zone11_Salle_Silo', (RX0 + 1.5, FY, ZC), NV, spawn=True)
